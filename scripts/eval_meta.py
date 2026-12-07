import argparse
import csv
import logging
from collections import Counter
from pathlib import Path

import httpx
import ollama
from compare_methods import fetch_postings
from pydantic import ValidationError

from skill_radar import config
from skill_radar.enrich import _check_ollama, enrich_with_llm

log = logging.getLogger("eval_meta")
FIELDS = ("role_family", "seniority", "german_required")


def load_meta(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return {row["slug"]: {k: row[k].strip() for k in FIELDS} for row in csv.DictReader(f)}


def predict(model: str, postings: dict) -> tuple[dict[str, dict[str, str]], int]:
    client = ollama.Client(host=config.OLLAMA_HOST, timeout=120)
    _check_ollama(client, model)
    predicted, failed = {}, 0
    for slug, (title, text) in postings.items():
        try:
            result = enrich_with_llm(client, model, title, text)
        except (ValidationError, ollama.ResponseError, httpx.HTTPError, ConnectionError) as exc:
            failed += 1
            log.warning("%s: %s", slug, exc)
            predicted[slug] = {field: "(failed)" for field in FIELDS}
            continue
        predicted[slug] = {field: getattr(result, field) for field in FIELDS}
    return predicted, failed


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the LLM's categorical labels")
    parser.add_argument("labels", type=Path, help="CSV with slug, role_family, seniority, ...")
    parser.add_argument("--model", default="qwen2.5:7b")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    gold = load_meta(args.labels)
    postings = fetch_postings(set(gold))
    missing = sorted(set(gold) - set(postings))
    if missing:
        raise SystemExit(f"{len(missing)} slugs are not in staging.stg_jobs: {missing[:3]}")
    predicted, failed = predict(args.model, postings)

    print(f"\nModel: {args.model} | postings: {len(gold)} | failed: {failed}\n")
    print("| field | scored | accuracy | baseline |")
    print("| --- | --- | --- | --- |")
    details, disagreements = [], []
    for field in FIELDS:
        scored = {slug: g[field] for slug, g in gold.items() if g[field]}
        if not scored:
            continue
        wrong = {slug: label for slug, label in scored.items() if predicted[slug][field] != label}
        top, top_n = Counter(scored.values()).most_common(1)[0]
        accuracy = (len(scored) - len(wrong)) / len(scored)
        print(f"| {field} | {len(scored)} | {accuracy:.2f} | {top_n / len(scored):.2f} ({top}) |")
        totals = Counter(scored.values())
        hits = totals - Counter(wrong.values())
        classes = ", ".join(f"{label} {hits[label]}/{n}" for label, n in totals.most_common())
        kinds = Counter(f"{label} -> {predicted[slug][field]}" for slug, label in wrong.items())
        details.append((field, classes, kinds))
        disagreements += [
            (slug, field, label, predicted[slug][field]) for slug, label in wrong.items()
        ]
    for field, classes, kinds in details:
        print(f"\n{field}\n  right per class: {classes}")
        print("  wrong: " + (", ".join(f"{k} ({v})" for k, v in kinds.most_common()) or "none"))
    print("\ndisagreements (gold -> model):")
    for slug, field, label, got in sorted(disagreements):
        print(f"  {slug[:50]:50} {field}: {label} -> {got}")


if __name__ == "__main__":
    main()

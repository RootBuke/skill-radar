import argparse
import csv
import logging
import statistics
import time
from collections import Counter
from pathlib import Path

import httpx
import ollama
from pydantic import ValidationError

from skill_radar import config
from skill_radar.db import connect
from skill_radar.enrich import _check_ollama, enrich_with_llm
from skill_radar.evaluate import load_labels, score
from skill_radar.skills import extract_skills

log = logging.getLogger("compare")
ALIASES_CSV = Path("dbt/seeds/marts/skill_aliases.csv")


def load_aliases(path: Path = ALIASES_CSV) -> dict[str, str]:
    with path.open(encoding="utf-8", newline="") as f:
        return {row["alias"]: row["canonical_skill"] for row in csv.DictReader(f)}


def normalise(skills, aliases: dict[str, str]) -> set[str]:
    return {aliases.get(s, s) for s in skills}


def fetch_postings(slugs: set[str]) -> dict[str, tuple[str, str]]:
    with connect() as conn:
        rows = conn.execute(
            "select slug, title, description_text from staging.stg_jobs where slug = any(%s)",
            (list(slugs),),
        ).fetchall()
    return {slug: (title, text) for slug, title, text in rows}


def predict_llm(model: str, postings: dict, aliases: dict[str, str]) -> tuple[dict, int, float]:
    client = ollama.Client(host=config.OLLAMA_HOST, timeout=120)
    _check_ollama(client, model)
    predicted, failed, durations = {}, 0, []
    for slug, (title, text) in postings.items():
        started = time.perf_counter()
        try:
            skills = enrich_with_llm(client, model, title, text).skills
        except (ValidationError, ollama.ResponseError, httpx.HTTPError, ConnectionError) as exc:
            failed += 1
            log.warning("%s: %s", slug, exc)
            skills = []
        durations.append(time.perf_counter() - started)
        predicted[slug] = normalise(skills, aliases)
    return predicted, failed, statistics.median(durations)


def error_counts(truth: dict, predicted: dict) -> tuple[Counter, Counter]:
    false_pos, missed = Counter(), Counter()
    for slug, wanted in truth.items():
        got = predicted.get(slug, set())
        false_pos.update(got - wanted)
        missed.update(wanted - got)
    return false_pos, missed


def format_counts(counts: Counter, top: int) -> str:
    return ", ".join(f"{skill} ({n})" for skill, n in counts.most_common(top)) or "-"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare skill extraction methods")
    parser.add_argument("labels", type=Path)
    parser.add_argument("--models", nargs="*", default=[])
    parser.add_argument("--top", type=int, default=12)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    aliases = load_aliases()
    truth = {slug: normalise(s, aliases) for slug, s in load_labels(args.labels).items()}
    postings = fetch_postings(set(truth))
    missing = sorted(set(truth) - set(postings))
    if missing:
        raise SystemExit(
            f"{len(missing)} labelled slugs are not in staging.stg_jobs: {missing[:3]}"
        )

    rules = {
        slug: normalise(extract_skills(f"{title}\n{text}"), aliases)
        for slug, (title, text) in postings.items()
    }
    results = [("rules", rules, 0, "-")]
    for model in args.models:
        predicted, failed, median_seconds = predict_llm(model, postings, aliases)
        results.append((f"llm:{model}", predicted, failed, f"{median_seconds:.1f}"))

    print(f"\nLabelled postings: {len(truth)}\n")
    print("| method | precision | recall | f1 | failed | s/posting |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name, predicted, failed, seconds in results:
        s = score(truth, predicted)
        print(f"| {name} | {s['precision']} | {s['recall']} | {s['f1']} | {failed} | {seconds} |")
    for name, predicted, _, _ in results:
        false_pos, missed = error_counts(truth, predicted)
        print(f"\n{name}")
        print("  reported, not in labels:", format_counts(false_pos, args.top))
        print("  in labels, missed:      ", format_counts(missed, args.top))


if __name__ == "__main__":
    main()

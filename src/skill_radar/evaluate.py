import csv
from pathlib import Path


def load_labels(path: Path) -> dict[str, set[str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return {
            row["slug"]: {s.strip().lower() for s in row["skills"].split(";") if s.strip()}
            for row in csv.DictReader(f)
        }


def score(truth: dict[str, set[str]], predicted: dict[str, set[str]]) -> dict[str, float]:
    tp = fp = fn = 0
    for slug, wanted in truth.items():
        got = predicted.get(slug, set())
        tp += len(wanted & got)
        fp += len(got - wanted)
        fn += len(wanted - got)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}

import csv
import re
from pathlib import Path

SAMPLE = Path("data/label_sample.txt")
LABELS = Path("data/labels.csv")


def sections(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"^=== \d+ \| (\S+)\n", text, flags=re.MULTILINE)
    return list(zip(parts[1::2], parts[2::2], strict=True))


def done_slugs() -> set[str]:
    with LABELS.open(encoding="utf-8", newline="") as f:
        return {row["slug"] for row in csv.DictReader(f)}


def main() -> None:
    postings = sections(SAMPLE.read_text(encoding="utf-8"))
    done = done_slugs()
    todo = [(slug, body) for slug, body in postings if slug not in done]
    print(f"{len(done)} labelled, {len(todo)} to go. Empty answer = no skills named. q = quit.")
    for slug, body in todo:
        print("\n" + "=" * 100)
        print(body.strip())
        answer = input("\nskills (separated by ;) > ").strip()
        if answer.lower() == "q":
            break
        with LABELS.open("a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([slug, answer])


if __name__ == "__main__":
    main()

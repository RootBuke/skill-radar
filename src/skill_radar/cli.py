import argparse
import logging
import os
import subprocess
from pathlib import Path

from skill_radar import config

DBT_DIR = os.getenv("DBT_DIR", "dbt")


def dbt_build(select: str) -> None:
    cmd = ["dbt", "build", "--project-dir", DBT_DIR, "--profiles-dir", DBT_DIR, "--select", select]
    subprocess.run(cmd, check=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="skill-radar", description="Skill Radar pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("extract", help="download postings from the API into data/raw")
    p.add_argument("--max-pages", type=int, default=3)

    p = sub.add_parser("load", help="load raw files into Postgres")
    p.add_argument("--raw-dir", type=Path, default=None)

    p = sub.add_parser("enrich", help="extract skills and labels")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--method", choices=["llm", "rules", "hybrid"], default="hybrid")

    p = sub.add_parser("transform", help="run dbt for a selection (staging or marts)")
    p.add_argument("--select", default="staging marts")

    p = sub.add_parser("run", help="the whole pipeline, in order")
    p.add_argument("--max-pages", type=int, default=3)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--method", choices=["llm", "rules", "hybrid"], default="hybrid")
    return parser


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    args = build_parser().parse_args(argv)

    if args.command == "extract":
        from skill_radar.extract import extract

        extract(max_pages=args.max_pages)
    elif args.command == "load":
        from skill_radar.load import load

        load(args.raw_dir)
    elif args.command == "enrich":
        from skill_radar.enrich import enrich

        enrich(limit=args.limit, method=args.method)
    elif args.command == "transform":
        dbt_build(args.select)
    elif args.command == "run":
        from skill_radar.enrich import enrich
        from skill_radar.extract import extract
        from skill_radar.load import load

        extract(max_pages=args.max_pages)
        load(config.RAW_DIR)
        dbt_build("staging")
        enrich(limit=args.limit, method=args.method)
        dbt_build("marts")


if __name__ == "__main__":
    main()

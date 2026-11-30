"""LOAD: read the raw JSON files and upsert them into Postgres (raw.arbeitnow_jobs).

The load is idempotent: running it twice gives the same table. A posting that shows up
again only moves its last_seen_at forward, so we can later tell how long it stayed open.
"""

import json
import logging
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from psycopg.types.json import Jsonb

from skill_radar import config
from skill_radar.db import connect, init_db

log = logging.getLogger(__name__)

BATCH_ID = re.compile(r"^\d{8}T\d{6}Z$")

UPSERT = """
insert into raw.arbeitnow_jobs (slug, payload, first_seen_at, last_seen_at)
values (%s, %s, %s, %s)
on conflict (slug) do update set
    payload       = excluded.payload,
    first_seen_at = least(raw.arbeitnow_jobs.first_seen_at, excluded.first_seen_at),
    last_seen_at  = greatest(raw.arbeitnow_jobs.last_seen_at, excluded.last_seen_at)
"""


def _read_jobs(batch_dir: Path) -> Iterator[dict]:
    for page_file in sorted(batch_dir.glob("page_*.json")):
        body = json.loads(page_file.read_text(encoding="utf-8"))
        yield from body.get("data", [])


def load(raw_dir: Path | None = None) -> int:
    """Load every batch folder that is not in raw.load_log yet. Returns postings loaded."""
    raw_dir = raw_dir or config.RAW_DIR
    batches = sorted(p for p in raw_dir.glob("*") if p.is_dir() and BATCH_ID.match(p.name))
    loaded = 0
    with connect() as conn:
        init_db(conn)
        done = {row[0] for row in conn.execute("select batch_id from raw.load_log")}
        for batch_dir in batches:
            if batch_dir.name in done:
                log.info("skip %s (already loaded)", batch_dir.name)
                continue
            seen_at = datetime.strptime(batch_dir.name, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
            rows = [(job["slug"], Jsonb(job), seen_at, seen_at) for job in _read_jobs(batch_dir)]
            # One transaction per batch: either the whole batch and its log entry, or nothing.
            with conn.transaction(), conn.cursor() as cur:
                cur.executemany(UPSERT, rows)
                cur.execute(
                    "insert into raw.load_log (batch_id, n_jobs) values (%s, %s)",
                    (batch_dir.name, len(rows)),
                )
            log.info("loaded %s: %d postings", batch_dir.name, len(rows))
            loaded += len(rows)
    return loaded

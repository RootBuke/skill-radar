import json
import shutil

from skill_radar.db import connect
from skill_radar.load import load


def count_rows(table: str) -> int:
    with connect() as conn:
        return conn.execute(f"select count(*) from {table}").fetchone()[0]


def test_load_is_idempotent(test_db, raw_fixture):
    first = load(raw_fixture)
    second = load(raw_fixture)
    assert first == 14
    assert second == 0
    assert count_rows("raw.arbeitnow_jobs") == 13


def test_seen_again_moves_last_seen_only(test_db, raw_fixture, tmp_path):
    for batch in ("20260101T000000Z", "20260102T000000Z"):
        shutil.copytree(raw_fixture / "20260101T000000Z", tmp_path / batch)
    load(tmp_path)
    with connect() as conn:
        first, last = conn.execute(
            "select min(first_seen_at), max(last_seen_at) from raw.arbeitnow_jobs"
        ).fetchone()
    assert (last - first).days == 1


def test_payload_is_stored_untouched(test_db, raw_fixture):
    load(raw_fixture)
    page = json.loads((raw_fixture / "20260101T000000Z" / "page_0001.json").read_text())
    expected = page["data"][0]
    with connect() as conn:
        (payload,) = conn.execute(
            "select payload from raw.arbeitnow_jobs where slug = %s", (expected["slug"],)
        ).fetchone()
    assert payload == expected

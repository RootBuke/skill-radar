import uuid
from pathlib import Path

import psycopg
import pytest
from psycopg import sql

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def raw_fixture() -> Path:
    return FIXTURES / "raw"


@pytest.fixture
def test_db(monkeypatch):
    name = f"skillradar_test_{uuid.uuid4().hex[:8]}"
    try:
        admin = psycopg.connect(dbname="postgres", autocommit=True, connect_timeout=2)
    except psycopg.OperationalError:
        pytest.skip("no Postgres reachable (set PG* variables or run: docker compose up -d db)")
    admin.execute(sql.SQL("create database {}").format(sql.Identifier(name)))
    monkeypatch.setenv("PGDATABASE", name)
    try:
        yield name
    finally:
        admin.execute(sql.SQL("drop database {} with (force)").format(sql.Identifier(name)))
        admin.close()

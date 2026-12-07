import json
from types import SimpleNamespace

from skill_radar.db import connect, init_db
from skill_radar.enrich import enrich


class FakeOllama:
    def __init__(self, answer: dict):
        self.content = json.dumps(answer)

    def show(self, model):
        return {}

    def chat(self, **kwargs):
        return SimpleNamespace(message=SimpleNamespace(content=self.content))


ANSWER = {
    "skills": ["invented tool"],
    "role_family": "data_engineering",
    "seniority": "intern_or_working_student",
    "german_required": "none",
}


def seed(conn, rows):
    init_db(conn)
    conn.execute("create schema staging")
    conn.execute(
        "create table staging.stg_jobs (slug text, title text, description_text text,"
        " posted_at timestamptz, is_tech_role boolean)"
    )
    for slug, title, text in rows:
        conn.execute(
            "insert into staging.stg_jobs values (%s, %s, %s, now(), true)", (slug, title, text)
        )
    conn.commit()


def test_hybrid_uses_rules_for_skills_and_seniority_and_checks_german(test_db, monkeypatch):
    monkeypatch.setattr("skill_radar.enrich.ollama.Client", lambda **kw: FakeOllama(ANSWER))
    with connect() as conn:
        seed(
            conn,
            [
                ("a", "Senior Data Engineer", "We use Python and SQL. No German required."),
                ("b", "Data Engineer", "We use Python and SQL."),
            ],
        )
    assert enrich(limit=10, method="hybrid") == {"done": 2, "failed": 0}
    with connect() as conn:
        rows = conn.execute(
            "select skills, role_family, seniority, german_required, method"
            " from enriched.job_enrichment order by slug"
        ).fetchall()
    assert sorted(rows[0][0]) == ["python", "sql"]
    assert rows[0][1:4] == ("data_engineering", "senior", "none")
    assert rows[1][1:4] == ("data_engineering", "unknown", "unknown")
    assert rows[0][4].startswith("hybrid:")

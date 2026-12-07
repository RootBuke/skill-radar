import logging
from typing import Literal

import httpx
import ollama
from pydantic import BaseModel, Field, ValidationError, field_validator

from skill_radar import config
from skill_radar.db import connect, init_db
from skill_radar.labels import confirm_german, seniority_from_title
from skill_radar.skills import extract_skills

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You extract structured data from job postings written in German or English.
- skills: only technical skills, tools, programming languages and frameworks that are
  explicitly named in the text. No soft skills. Lowercase.
- role_family: the closest category. Use "other" if the job is not a tech job.
- seniority: "intern_or_working_student" for Praktikum, internship, Werkstudent, working
  student or thesis. Otherwise judge from the experience asked for.
- german_required: "none" only if the posting says German is NOT needed. "basic" for basic
  German, "fluent" for fluent or native German. "unknown" if the posting does not say.
Answer with JSON only."""


class JobEnrichment(BaseModel):
    skills: list[str] = Field(description="Explicitly named technical skills, lowercase")
    role_family: Literal[
        "data_engineering",
        "data_analytics",
        "data_science_ml",
        "software_dev",
        "it_ops_security",
        "other",
    ]
    seniority: Literal["intern_or_working_student", "junior", "mid", "senior", "unknown"]
    german_required: Literal["none", "basic", "fluent", "unknown"]

    @field_validator("skills")
    @classmethod
    def clean_skills(cls, value: list[str]) -> list[str]:
        cleaned = (s.strip().lower() for s in value)
        return list(dict.fromkeys(s for s in cleaned if s))[:25]


def _think() -> bool | None:
    return {"true": True, "false": False}.get(config.OLLAMA_THINK)


def enrich_with_llm(client: ollama.Client, model: str, title: str, text: str) -> JobEnrichment:
    response = client.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Title: {title}\n\n{text[:6000]}"},
        ],
        format=JobEnrichment.model_json_schema(),
        options={"temperature": 0, "num_ctx": 4096},
        think=_think(),
    )
    return JobEnrichment.model_validate_json(response.message.content)


def _check_ollama(client: ollama.Client, model: str) -> None:
    try:
        client.show(model)
    except ollama.ResponseError as exc:
        raise SystemExit(f"Model '{model}' is not available. Run: ollama pull {model}") from exc
    except ConnectionError as exc:
        raise SystemExit(f"Cannot reach Ollama at {config.OLLAMA_HOST}. Is it running?") from exc


SELECT_TODO = """
    select s.slug, s.title, s.description_text
    from staging.stg_jobs s
    left join enriched.job_enrichment e on e.slug = s.slug
    where e.slug is null and s.is_tech_role
    order by s.posted_at desc
    limit %s
"""

UPSERT = """
    insert into enriched.job_enrichment
        (slug, skills, role_family, seniority, german_required, method)
    values (%s, %s::text[], %s, %s, %s, %s)
    on conflict (slug) do update set
        skills = excluded.skills, role_family = excluded.role_family,
        seniority = excluded.seniority, german_required = excluded.german_required,
        method = excluded.method, enriched_at = now()
"""


def enrich(limit: int | None = 50, method: str = "hybrid") -> dict[str, int]:
    model = config.OLLAMA_MODEL
    client = None
    if method in ("llm", "hybrid"):
        client = ollama.Client(host=config.OLLAMA_HOST, timeout=120)
        _check_ollama(client, model)

    done = failed = 0
    with connect() as conn:
        init_db(conn)
        todo = conn.execute(SELECT_TODO, (limit,)).fetchall()
        log.info("%d postings to enrich with method=%s", len(todo), method)
        for slug, title, text in todo:
            try:
                if method == "hybrid":
                    result = enrich_with_llm(client, model, title, text)
                    row = (
                        slug,
                        extract_skills(f"{title}\n{text}"),
                        result.role_family,
                        seniority_from_title(title),
                        confirm_german(result.german_required, text),
                        f"hybrid:{model}",
                    )
                elif client is not None:
                    result = enrich_with_llm(client, model, title, text)
                    row = (
                        slug,
                        result.skills,
                        result.role_family,
                        result.seniority,
                        result.german_required,
                        f"llm:{model}",
                    )
                else:
                    row = (slug, extract_skills(f"{title}\n{text}"), None, None, None, "rules")
            except (ValidationError, ollama.ResponseError, httpx.HTTPError, ConnectionError) as exc:
                failed += 1
                log.warning("skipping %s: %s", slug, exc)
                continue
            conn.execute(UPSERT, row)
            conn.commit()
            done += 1
    log.info("enriched %d, failed %d", done, failed)
    return {"done": done, "failed": failed}

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from skill_radar.enrich import JobEnrichment, enrich_with_llm


class FakeOllama:
    def __init__(self, content: str):
        self.content = content
        self.kwargs = None

    def chat(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(message=SimpleNamespace(content=self.content))


GOOD = (
    '{"skills": [" Python ", "python", "SQL", ""], "role_family": "data_engineering",'
    ' "seniority": "junior", "german_required": "basic"}'
)


def test_valid_answer_is_cleaned():
    client = FakeOllama(GOOD)
    result = enrich_with_llm(client, "any-model", "Data Engineer", "text")
    assert result.skills == ["python", "sql"]
    assert result.role_family == "data_engineering"


def test_request_sends_schema_and_context_window():
    client = FakeOllama(GOOD)
    enrich_with_llm(client, "any-model", "t", "x" * 10_000)
    assert client.kwargs["format"]["properties"]["skills"]
    assert client.kwargs["options"]["num_ctx"] == 4096
    assert len(client.kwargs["messages"][1]["content"]) < 6100


def test_invalid_label_is_rejected():
    bad = GOOD.replace("data_engineering", "wizard")
    with pytest.raises(ValidationError):
        enrich_with_llm(FakeOllama(bad), "any-model", "t", "text")


def test_not_json_is_rejected():
    with pytest.raises(ValidationError):
        JobEnrichment.model_validate_json("Sure! Here is the JSON: {...}")

import pytest

from skill_radar.skills import extract_skills


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Konzepte wie REST, Dependency Injection", ["rest api"]),
        ("Du integrierst RESTful- oder GraphQL-APIs", ["graphql", "rest api"]),
        ("Hands-on familiarity with REST APIs", ["rest api"]),
        ("Interfaces (UI or REST API)", ["rest api"]),
    ],
)
def test_rest_is_found(text, expected):
    assert extract_skills(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "the rest of the team",
        "Rest der Aufgaben",
        "RESTART the server",
        "a restful sleep",
    ],
)
def test_rest_lookalikes_are_not_skills(text):
    assert extract_skills(text) == []

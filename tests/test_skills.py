import pytest

from skill_radar.skills import extract_skills


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Experience with Python and SQL", ["python", "sql"]),
        ("We use PostgreSQL daily", ["postgresql"]),
        ("NoSQL databases such as MongoDB", ["mongodb"]),
        ("Kenntnisse in C++ oder C#.", ["c#", "c++"]),
        ("Power BI, PowerBI und Tableau", ["power bi", "tableau"]),
        ("JavaScript and TypeScript", ["javascript", "typescript"]),
        ("Docker, K8s and CI/CD", ["ci/cd", "docker", "kubernetes"]),
        ("Gute Kommunikation und Teamgeist", []),
    ],
)
def test_extract_skills(text, expected):
    assert extract_skills(text) == expected

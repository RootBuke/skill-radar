import re
from pathlib import Path

import pytest

DBT_PROJECT = Path(__file__).parent.parent / "dbt" / "dbt_project.yml"


@pytest.fixture(scope="module")
def tech_flag():
    match = re.search(r"tech_role_regex: '(.*)'", DBT_PROJECT.read_text(encoding="utf-8"))
    assert match, "tech_role_regex not found in dbt_project.yml"
    return re.compile(match.group(1).replace(r"\y", r"\b"), re.IGNORECASE)


@pytest.mark.parametrize(
    "title",
    [
        "Data Engineer (m/w/d)",
        "Senior Software Developer",
        "Développeur Nouveaux Projets (F/H/X)",
        "DÉVELOPPEUR Junior (H/F)",
        "Ontwikkelaar Webshop",
        "IT-Systemadministrator (m/w/d)",
    ],
)
def test_tech_titles_are_flagged(tech_flag, title):
    assert tech_flag.search(title)


@pytest.mark.parametrize(
    "title",
    [
        "Verkäufer (m/w/d)",
        "Bürokaufmann",
        "Développement commercial",
        "Account Payable Specialist",
    ],
)
def test_other_titles_are_not_flagged(tech_flag, title):
    assert not tech_flag.search(title)

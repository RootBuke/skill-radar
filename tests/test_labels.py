import pytest

from skill_radar.labels import confirm_german, seniority_from_title


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Praktikum Data Analytics (m/w/d)", "intern_or_working_student"),
        ("Werkstudent Software Developer (Python)", "intern_or_working_student"),
        ("BI Analyst Intern", "intern_or_working_student"),
        ("Working Student Data Engineering", "intern_or_working_student"),
        ("Master's thesis: anomaly detection", "intern_or_working_student"),
        ("Junior Consultant Softwareentwicklung – Java, Spring*", "junior"),
        ("Analytics - Future Leaders Graduate Program", "junior"),
        ("Senior Data Engineer (m/w/d)", "senior"),
        ("Staff Software Engineer - Revenue Intelligence", "senior"),
        ("Director of Engineering, KYX", "senior"),
        ("[ VO2 FORCE ] - Business Analyst Senior – Salesforce", "senior"),
        ("Data Engineer (m/w/d)", "unknown"),
        ("International Sales Engineer", "unknown"),
        ("Junior/Senior Developer", "unknown"),
        ("Praktikant Senior Berater", "intern_or_working_student"),
    ],
)
def test_seniority_from_title(title, expected):
    assert seniority_from_title(title) == expected


@pytest.mark.parametrize(
    ("value", "text", "expected"),
    [
        ("fluent", "Fluent German and English required", "fluent"),
        ("fluent", "Verhandlungssicheres Deutsch (C1+) erforderlich", "fluent"),
        ("fluent", "Remote role. French and English required", "unknown"),
        ("fluent", "Wir leben in Deutschland", "unknown"),
        ("none", "No German required, English is our working language", "none"),
        ("none", "German is not required for this role", "none"),
        ("none", "Keine Deutschkenntnisse erforderlich", "none"),
        ("none", "Deutschkenntnisse sind nicht erforderlich", "none"),
        ("none", "Remote role based in Amsterdam", "unknown"),
        ("basic", "Basic German skills required", "basic"),
        ("basic", "Grundkenntnisse in Deutsch", "basic"),
        ("basic", "German is a plus", "unknown"),
        ("unknown", "Fluent German required", "unknown"),
    ],
)
def test_confirm_german(value, text, expected):
    assert confirm_german(value, text) == expected

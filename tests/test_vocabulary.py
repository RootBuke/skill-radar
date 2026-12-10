import pytest

from skill_radar.skills import extract_skills


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Erfahrung mit HTML5 und CSS3", ["css", "html"]),
        ("React, Redux and GraphQL", ["graphql", "react", "redux"]),
        ("Java mit Spring Boot", ["java", "spring boot"]),
        ("GitHub Actions and Git", ["git", "github"]),
        ("Helm charts on Amazon EKS", ["eks", "helm"]),
        ("We run EKS and ArgoCD with Datadog", ["argo cd", "datadog", "eks"]),
        ("Infrastructure as Code (IaC)", ["iac"]),
        ("LangChain and LangGraph agents", ["langchain", "langgraph"]),
        ("Building RAG pipelines", ["rag"]),
        ("Retrieval-Augmented Generation", ["rag"]),
        ("Salesforce Marketing Cloud", ["salesforce"]),
    ],
)
def test_new_skills_are_found(text, expected):
    assert extract_skills(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Weekly RAG status report to the steering committee",
        "RAG-Status pflegen",
        "a rag and a bucket",
        "Schutzhelm und Helm tragen",
        "Der eks Wert",
        "Styling with SCSS",
        "Praktikum im Frühling, spring is here",
        "We use GitLab",
    ],
)
def test_ambiguous_words_are_not_skills(text):
    assert extract_skills(text) == []

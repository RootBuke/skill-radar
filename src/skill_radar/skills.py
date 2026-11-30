import re

SKILLS: dict[str, list[str]] = {
    "python": [r"python ?3?"],
    "sql": [r"sql"],
    "postgresql": [r"postgres(?:ql)?"],
    "mysql": [r"mysql"],
    "mongodb": [r"mongo(?:db)?"],
    "redis": [r"redis"],
    "elasticsearch": [r"elasticsearch"],
    "dbt": [r"dbt"],
    "airflow": [r"airflow"],
    "dagster": [r"dagster"],
    "spark": [r"(?:py)?spark"],
    "kafka": [r"kafka"],
    "docker": [r"docker"],
    "kubernetes": [r"kubernetes", r"k8s"],
    "terraform": [r"terraform"],
    "ansible": [r"ansible"],
    "linux": [r"linux"],
    "git": [r"git"],
    "ci/cd": [r"ci ?/ ?cd"],
    "aws": [r"aws", r"amazon web services"],
    "azure": [r"azure"],
    "gcp": [r"gcp", r"google cloud(?: platform)?"],
    "snowflake": [r"snowflake"],
    "bigquery": [r"bigquery"],
    "databricks": [r"databricks"],
    "power bi": [r"power ?bi"],
    "tableau": [r"tableau"],
    "looker": [r"looker"],
    "excel": [r"excel"],
    "grafana": [r"grafana"],
    "sap": [r"sap"],
    "java": [r"java"],
    "javascript": [r"javascript"],
    "typescript": [r"typescript"],
    "react": [r"react(?:\.js)?"],
    "node.js": [r"node\.?js"],
    "c#": [r"c#"],
    "c++": [r"c\+\+"],
    ".net": [r"\.net", r"dotnet", r"asp\.net"],
    "rust": [r"rust"],
    "scala": [r"scala"],
    "kotlin": [r"kotlin"],
    "php": [r"php"],
    "powershell": [r"powershell"],
    "bash": [r"bash"],
    "pandas": [r"pandas"],
    "numpy": [r"numpy"],
    "scikit-learn": [r"scikit[- ]?learn", r"sklearn"],
    "pytorch": [r"pytorch"],
    "tensorflow": [r"tensorflow"],
    "machine learning": [r"machine learning", r"maschinelles lernen"],
    "llm": [r"llms?", r"large language models?"],
    "rest api": [r"rest(?:ful)?[- ]?apis?"],
    "fastapi": [r"fastapi"],
    "django": [r"django"],
    "flask": [r"flask"],
    "jira": [r"jira"],
}

_PATTERNS = {
    skill: re.compile(
        r"(?<![\w+#])(?:" + "|".join(alts) + r")(?![\w+#])",
        re.IGNORECASE,
    )
    for skill, alts in SKILLS.items()
}


def extract_skills(text: str) -> list[str]:
    return sorted(skill for skill, pattern in _PATTERNS.items() if pattern.search(text))

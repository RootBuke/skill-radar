import re

GERMAN_MENTION = re.compile(r"deutsch(?!land)|\bgerman\b", re.IGNORECASE)

NO_GERMAN = re.compile(
    r"\bno (?:knowledge of |prior |previous )?german\b"
    r"|\bgerman\b[^.]{0,30}\b(?:not|isn't)\s+(?:required|needed|necessary)"
    r"|\bwithout german\b"
    r"|\bkein\w*\s+deutsch\w*"
    r"|\bohne\s+deutsch\w*"
    r"|\bdeutsch\w*\s+(?:ist\s+|sind\s+)?nicht\s+(?:erforderlich|notwendig|nötig|zwingend)",
    re.IGNORECASE,
)

BASIC_GERMAN = re.compile(
    r"\bbasic\s+(?:knowledge\s+of\s+)?german\b"
    r"|\bgerman\s+basics\b"
    r"|\bgrundkenntnisse\s+(?:in\s+(?:der\s+)?|der\s+)?deutsch\w*"
    r"|\bdeutsch\w*\s+grundkenntnisse",
    re.IGNORECASE,
)

LEVEL_PATTERNS = {
    "intern_or_working_student": re.compile(
        r"praktikum\w*|praktikant\w*|werkstudent\w*|working student|\bintern(?:ship)?\b"
        r"|abschlussarbeit|bachelorarbeit|masterarbeit|\b(?:bachelor|master)'?s? thesis\b",
        re.IGNORECASE,
    ),
    "junior": re.compile(
        r"\bjunior\b|\bjr\.?(?=\s)|entry[- ]level|\bgraduate\b|berufseinsteiger\w*",
        re.IGNORECASE,
    ),
    "senior": re.compile(
        r"\bsenior\b|\bsr\.?(?=\s)|\blead\b|\bprincipal\b|\bstaff\b|\bhead of\b|\bdirector\b",
        re.IGNORECASE,
    ),
}


def seniority_from_title(title: str) -> str:
    found = {level for level, pattern in LEVEL_PATTERNS.items() if pattern.search(title)}
    if "intern_or_working_student" in found:
        return "intern_or_working_student"
    if len(found) == 1:
        return found.pop()
    return "unknown"


def confirm_german(value: str, text: str) -> str:
    evidence = {"fluent": GERMAN_MENTION, "none": NO_GERMAN, "basic": BASIC_GERMAN}
    pattern = evidence.get(value)
    if pattern is not None and pattern.search(text):
        return value
    return "unknown"

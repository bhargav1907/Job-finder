"""Remove direct contact identifiers before resume text leaves the machine.

Parsing is local by default, so this only runs when the configured provider is
remote. The name is kept because the UI shows it; email, phone, profile links,
and labelled address lines are not needed to score fit.
"""

import re

_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")

_URL = re.compile(r"\b(?:https?://|www\.)\S+", re.IGNORECASE)
_PROFILE_URL = re.compile(
    r"\b(?:linkedin\.com|github\.com|gitlab\.com|bitbucket\.org|behance\.net|"
    r"dribbble\.com|twitter\.com|x\.com|t\.me|medium\.com|stackoverflow\.com|"
    r"kaggle\.com|huggingface\.co|about\.me|orcid\.org|researchgate\.net)/\S+",
    re.IGNORECASE,
)
# Candidate contact blocks start and end with a digit and allow the separators
# people actually use: space, dot, slash, hyphen, en/em dash, parentheses.
_PHONE = re.compile(r"(?<![\d(])\(?\+?\d[\d\s()./\-–—]{7,}\d\)?(?![\d)])")
# Years and year ranges are not contact information. They are removed only to
# decide whether a digit block is a phone; the original text is left untouched.
_YEAR = re.compile(
    r"\b(?:19|20)\d{2}\s*[-–—/]\s*(?:19|20)\d{2}\b|\b(?:19|20)\d{2}\b"
)
_ADDRESS = re.compile(
    r"(?im)^[ \t]*(?:permanent|current|home|residential|postal)?[ \t]*"
    r"address[ \t]*[:\-—].*$"
)


def _redact_phone(match: re.Match) -> str:
    candidate = match.group()
    digits = re.sub(r"\D", "", candidate)
    if not 10 <= len(digits) <= 14:
        return candidate
    # A date range plus a nearby number (for example "2019-2023 40 hours") has
    # enough digits to look like a phone. Require enough digits outside years.
    outside_years = re.sub(r"\D", "", _YEAR.sub("", candidate))
    if len(outside_years) < 7:
        return candidate
    return "[phone]"


def redact_contact_details(text: str) -> str:
    """Replace direct contact identifiers with stable placeholders."""
    text = _EMAIL.sub("[email]", text)
    text = _URL.sub("[link]", text)
    text = _PROFILE_URL.sub("[link]", text)
    text = _PHONE.sub(_redact_phone, text)
    return _ADDRESS.sub("[address]", text)

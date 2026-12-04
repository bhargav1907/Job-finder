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
    r"kaggle\.com|huggingface\.co|about\.me|orcid\.org|researchgate\.net|"
    r"instagram\.com|facebook\.com|youtube\.com|dev\.to|codepen\.io|linktr\.ee|"
    r"(?:[\w-]+\.)*github\.io)(?:/\S+)?",
    re.IGNORECASE,
)
# Candidate contact blocks start and end with a digit and allow the separators
# people actually use: space, tab, dot, slash, hyphen, en/em dash, parentheses.
# Newlines are deliberately excluded so two numbers on separate lines stay
# separate.
_PHONE = re.compile(r"(?<![\d(])\(?\+?\d[ \t\d()./\-–—]{7,}\d\)?(?![\d)])")
_GROUPS = re.compile(r"\d+")
# Years and year ranges are not contact information. They are removed only to
# decide whether a digit block is a phone; the original text is left untouched.
_YEAR = re.compile(
    r"\b(?:19|20)\d{2}\s*[-–—/]\s*(?:19|20)\d{2}\b"
    r"|\b(?:19|20)\d{2}\s*[-–—/]\s*\d{2}\b"
    r"|\b(?:19|20)\d{2}\b"
)
_ADDRESS = re.compile(
    r"(?im)^[ \t]*(?:permanent|current|home|residential|postal)?[ \t]*"
    r"address[ \t]*[:\-—].*$"
)


def _redact_candidate(candidate: str) -> str:
    groups = _GROUPS.findall(candidate)
    total = sum(len(group) for group in groups)
    if not 10 <= total <= 14:
        return candidate
    # Salary ranges have two six-or-seven digit components (1200000-1800000);
    # a phone has at most one long group (an area code or a contiguous number).
    if sum(1 for group in groups if len(group) >= 6) >= 2:
        return candidate
    # Grade and other short-number lists (90 85 78 92 88 95) have no long group.
    if len(groups) >= 3 and all(len(group) <= 2 for group in groups):
        return candidate
    # A date range plus a nearby number can reach ten digits; ignore years.
    outside_years = re.sub(r"\D", "", _YEAR.sub("", candidate))
    if len(outside_years) < 7:
        return candidate
    return "[phone]"


def _redact_phone(match: re.Match) -> str:
    candidate = match.group()
    total = sum(len(group) for group in _GROUPS.findall(candidate))
    if total > 14:
        # Two numbers joined by a slash or a wide gap ("primary / alternate")
        # arrive as one block; redact each side instead of rejecting the span.
        parts = re.split(r"[ \t]*/[ \t]*|[ \t]{2,}", candidate)
        if len(parts) > 1:
            return " / ".join(_redact_candidate(part) for part in parts)
    return _redact_candidate(candidate)


def redact_contact_details(text: str) -> str:
    """Replace direct contact identifiers with stable placeholders."""
    text = _EMAIL.sub("[email]", text)
    text = _URL.sub("[link]", text)
    text = _PROFILE_URL.sub("[link]", text)
    text = _PHONE.sub(_redact_phone, text)
    return _ADDRESS.sub("[address]", text)

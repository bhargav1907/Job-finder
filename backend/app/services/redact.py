"""Remove direct contact identifiers before resume text leaves the machine.

Parsing is local by default, so this only runs when the configured provider is
remote. The name is kept because the UI shows it; email, phone, profile links,
and labelled address lines are not needed to score fit.
"""

import re

_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")

_URL = re.compile(r"\b(?:https?://|www\.)\S+", re.IGNORECASE)
_PROFILE_URL = re.compile(
    r"\b(?:linkedin\.com|github\.com|gitlab\.com|behance\.net|dribbble\.com)/\S+",
    re.IGNORECASE,
)
# Separated or contiguous digit runs. The digit count is checked below so date
# ranges (2019-2023), salaries (12,00,000), and scores (8.5/10) survive.
_PHONE = re.compile(
    r"(?<![\d.])(?:\+\d{1,3}[\s.\-]?)?(?:\(?\d{2,5}\)?[\s.\-]?)?"
    r"\d{3,5}[\s.\-]?\d{3,5}(?:[\s.\-]?\d{2,4})?(?![\d.])"
)
_ADDRESS = re.compile(
    r"(?im)^[ \t]*(?:permanent|current|home|residential|postal)?[ \t]*"
    r"address[ \t]*[:\-—].*$"
)


def _redact_phone(match: re.Match) -> str:
    digits = re.sub(r"\D", "", match.group())
    return "[phone]" if 10 <= len(digits) <= 13 else match.group()


def redact_contact_details(text: str) -> str:
    """Replace direct contact identifiers with stable placeholders."""
    text = _EMAIL.sub("[email]", text)
    text = _URL.sub("[link]", text)
    text = _PROFILE_URL.sub("[link]", text)
    text = _PHONE.sub(_redact_phone, text)
    return _ADDRESS.sub("[address]", text)

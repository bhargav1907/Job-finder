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
# A run of digits and the separators people use in contact numbers. Newlines
# are excluded so two numbers on separate lines stay separate.
_RUN = re.compile(r"(?<![\d])\+?[ \t\d()./\-–—]{7,}\d(?![\d])")
_GROUPS = re.compile(r"\d+")
# Years and year ranges are not contact information. They are removed only to
# decide whether a run is a phone; the original text is left untouched.
_YEAR = re.compile(
    r"\b(?:19|20)\d{2}\s*[-–—/]\s*(?:19|20)\d{2}\b"
    r"|\b(?:19|20)\d{2}\s*[-–—/]\s*\d{2}\b"
    r"|\b(?:19|20)\d{2}\b"
)
_YEAR_SPLIT = re.compile(f"({_YEAR.pattern})")
# Numeric runs on a line with these words are pay or academic data. The check
# is line-local so a phone on the next line is never suppressed. Academic
# labels also count on the previous line, because a score list often wraps.
_PAY = re.compile(
    r"(?i)\b(?:salary|pay|ctc|compensation|stipend|expected|expecting|lpa|"
    r"inr|usd)\b|[₹$]"
)
_ACADEMIC = re.compile(
    r"(?i)\b(?:marks|scores?|cgpa|gpa|sat|gre|percentage|percent)\b"
    r"|\bmarks?\s*:|%"
)
# An explicit contact label outranks a pay/academic cue on the same line. The
# label must sit close to a number, so "cell biology lab" is not a contact cue.
# `ph` also excludes the degree abbreviation "Ph.D.".
_CONTACT = re.compile(
    r"(?i)\b(?:phone|mobile|mob|cell|landline|tel|telephone|contact|whatsapp)\b"
    r"[^0-9\n]{0,10}(?=\+?\d)"
    r"|\bph\b(?!\.?\s*d\b)[^0-9\n]{0,10}(?=\+?\d)"
)
_ADDRESS = re.compile(
    r"(?im)^[ \t]*(?:permanent|current|home|residential|postal)?[ \t]*"
    r"address[ \t]*[:\-—].*$"
)


def _phone_like(sizes: list[int]) -> bool:
    total = sum(sizes)
    if not 10 <= total <= 14:
        return False
    # A salary range has two six-or-more digit components; a phone has at most
    # one long group (an area code or a contiguous number).
    if sum(1 for size in sizes if size >= 6) >= 2:
        return False
    # Grade and other short-number lists have no long group.
    if len(sizes) >= 3 and all(size <= 3 for size in sizes):
        return False
    return True


def _redact_segment(segment: str) -> str:
    groups = list(_GROUPS.finditer(segment))
    if not groups:
        return segment

    out: list[str] = []
    cursor = 0
    index = 0
    while index < len(groups):
        found = None
        total = 0
        for end in range(index, len(groups)):
            total += len(groups[end].group())
            if total > 14:
                break
            sizes = [len(group.group()) for group in groups[index : end + 1]]
            if 10 <= total <= 14 and _phone_like(sizes):
                found = end
                break
        if found is None:
            index += 1
            continue
        out.append(segment[cursor : groups[index].start()])
        out.append("[phone]")
        cursor = groups[found].end()
        index = found + 1
    out.append(segment[cursor:])
    return "".join(out)


def _is_strong(run: str) -> bool:
    """A contiguous 10-14 digit number or a leading + is unambiguous."""
    if run.lstrip().startswith("+"):
        return True
    return any(10 <= len(group) <= 14 for group in _GROUPS.findall(run))


def _line_text(match: re.Match) -> str:
    start = match.string.rfind("\n", 0, match.start()) + 1
    end = match.string.find("\n", match.end())
    if end == -1:
        end = len(match.string)
    return match.string[start:end]


def _previous_line(match: re.Match) -> str:
    end = match.string.rfind("\n", 0, match.start())
    if end == -1:
        return ""
    start = match.string.rfind("\n", 0, end) + 1
    return match.string[start:end]


def _has_small_groups(run: str) -> bool:
    """True for grade-style lists (no group five digits or longer)."""
    return all(len(group) < 5 for group in _GROUPS.findall(run))


def _redact_run(match: re.Match) -> str:
    run = match.group()
    line = _line_text(match)
    if not _is_strong(run) and not _CONTACT.search(line):
        wrapped_scores = (
            _has_small_groups(run) and _ACADEMIC.search(_previous_line(match))
        )
        if _PAY.search(line) or _ACADEMIC.search(line) or wrapped_scores:
            return run
    parts = _YEAR_SPLIT.split(run)
    for index in range(0, len(parts), 2):
        parts[index] = _redact_segment(parts[index])
    return "".join(parts)


def redact_contact_details(text: str) -> str:
    """Replace direct contact identifiers with stable placeholders."""
    text = _EMAIL.sub("[email]", text)
    text = _URL.sub("[link]", text)
    text = _PROFILE_URL.sub("[link]", text)
    text = _RUN.sub(_redact_run, text)
    return _ADDRESS.sub("[address]", text)

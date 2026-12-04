from app.services.redact import redact_contact_details


def test_redacts_direct_contact_details():
    text = (
        "Priya Sharma\n"
        "priya.sharma@example.com\n"
        "+91 98765 43210\n"
        "linkedin.com/in/priyasharma\n"
        "Address: 12 MG Road, Bengaluru 560001\n"
        "Skills: Python, SQL"
    )
    out = redact_contact_details(text)
    assert "priya.sharma@example.com" not in out
    assert "98765" not in out
    assert "linkedin.com/in" not in out
    assert "MG Road" not in out
    assert "[email]" in out
    assert "[phone]" in out
    assert "[link]" in out
    assert "[address]" in out
    assert "Priya Sharma" in out
    assert "Python, SQL" in out


def test_leaves_dates_salaries_and_durations_alone():
    text = (
        "Experience: 2019-2023 at Acme; 3.5 years total. "
        "Expected 14-18 LPA, current 12,00,000 INR. CGPA 8.5/10."
    )
    assert redact_contact_details(text) == text


def test_redacts_contiguous_and_parenthesised_numbers():
    assert "[phone]" in redact_contact_details("Call 9876543210")
    assert "[phone]" in redact_contact_details("Call (080) 1234 5678")
    assert redact_contact_details("Year 2019 2023") == "Year 2019 2023"


def test_redacts_spaced_and_dashed_phone_formats():
    for phone in (
        "98765 - 43210",
        "98765  43210",
        "98765 / 43210",
        "98765 – 43210",
        "98765—43210",
        "+91 98765 43210",
        "+91-98765-43210",
    ):
        out = redact_contact_details(f"Mobile: {phone}")
        assert "[phone]" in out, phone
        assert "98765" not in out


def test_leaves_dates_and_year_lists_alone():
    for text in (
        "worked 2019-2023 40 hours",
        "2019-2023 95%",
        "Certifications: 2020 2021 2022",
        "Timeline\n2020\n2021\n2022",
        "Top 10 2020 2021",
    ):
        assert redact_contact_details(text) == text, text


def test_redacts_bare_profile_links():
    for text in (
        "twitter.com/priya",
        "x.com/priya",
        "t.me/priya",
        "medium.com/@priya",
        "kaggle.com/priya",
    ):
        assert "[link]" in redact_contact_details(text), text

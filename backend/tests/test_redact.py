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
        out = redact_contact_details(text)
        assert "[link]" in out, text
        assert "priya" not in out


def test_leaves_numeric_salary_ranges_alone():
    for text in (
        "Expected 1200000 - 1800000 INR",
        "Salary: 500000-800000",
        "Stipend 300000-420000",
        "Salary: 50000-80000 INR",
        "Pay: 80000-120000",
        "Salary: USD 60000-90000",
    ):
        assert redact_contact_details(text) == text, text


def test_redacts_adjacent_phone_numbers():
    for text in (
        "Mobile: 98765 43210 / 98765 43211",
        "Ph: 9876543210 / 9876543211",
        "Phone: (+91 98765 43210) / (080 1234 5678)",
        "Mobile: 9876543210 9876543211",
        "Mobile: 98765 43210  98765 43211",
    ):
        out = redact_contact_details(text)
        assert "98765" not in out, text
        assert out.count("[phone]") == 2, text


def test_keeps_dates_beside_a_phone():
    out = redact_contact_details("2019-2023 9876543210")
    assert "2019-2023" in out
    assert "9876543210" not in out
    assert "[phone]" in out


def test_leaves_short_number_lists_alone():
    for text in (
        "Marks: 90 85 78 92 88 95",
        "Marks: 90 85 78 92 88 100",
        "SAT 1450 1500 1380",
        "10 20 30 40 50",
        "1 2 3 4 5 6 7 8 9 0",
    ):
        assert redact_contact_details(text) == text, text


def test_leaves_abbreviated_date_range_and_salary_alone():
    assert redact_contact_details("2019-22 600000") == "2019-22 600000"


def test_redacts_phones_next_to_salary_or_score_text():
    for text in (
        "Expected CTC: 12 LPA. Phone: 9876543210",
        "9876543210\nExpected CTC: 15 LPA",
        "Attendance: 95%\nPhone: 9876543210",
        "Mobile: 9876543210; Salary: 12 LPA",
        "Mark Thomas\n+91 98765 43210",
        "Name: Mark; Mobile: 9876543210",
    ):
        out = redact_contact_details(text)
        assert "[phone]" in out, text
        assert "9876543210" not in out, text
        assert "98765 43210" not in out, text


def test_leaves_prose_salary_ranges_alone():
    for text in (
        "My expected compensation for the role on a monthly basis is roughly 50000-80000",
        "Annual fixed pay as discussed with HR during the call: 50000-80000",
        "Expected salary (annual, in hand, after taxes): 50000-80000",
    ):
        assert redact_contact_details(text) == text, text


def test_redacts_common_indian_phone_labels():
    for text, number in (
        ("Mob: 98765 43210, Expected CTC 12 LPA", "98765 43210"),
        ("Cell: 98765 43210; Expected CTC 12 LPA", "98765 43210"),
        ("Landline: 040-23456789, Expected CTC 12 LPA", "040-23456789"),
    ):
        out = redact_contact_details(text)
        assert "[phone]" in out, text
        assert number not in out, text


def test_keeps_wrapped_score_labels():
    for text in ("SAT\n1450 1500 1380", "Marks\n1234 5678 90"):
        assert redact_contact_details(text) == text, text


def test_phd_does_not_count_as_a_phone_label():
    text = "Ph.D., 2018-2022, expected 50000-80000"
    assert redact_contact_details(text) == text


def test_redacts_ph_label_variants():
    for text, number in (
        ("Ph No: 98765 43210, Salary 12 LPA", "98765 43210"),
        ("Ph: (080) 1234 5678, Expected CTC 12 LPA", "080"),
        ("Ph – 98765 43210, Expected CTC 12 LPA", "98765 43210"),
        ("Ph.: 98765 43210, Expected CTC 12 LPA", "98765 43210"),
    ):
        out = redact_contact_details(text)
        assert "[phone]" in out, text
        assert number not in out, text


def test_cell_and_mob_as_ordinary_words_do_not_override_pay_cues():
    for text in (
        "Research assistant, cell biology lab, stipend 30000-40000",
        "Cell culture work; expected 50000-80000",
        "Mob programming, expected 50000-80000",
    ):
        assert redact_contact_details(text) == text, text


def test_previous_line_academic_cue_does_not_hide_a_phone():
    for text in (
        "Attendance: 95%\n98765 43210",
        "I sat the exam\n98765 43210",
        "Mark: Thomas\n98765 43210",
    ):
        out = redact_contact_details(text)
        assert "[phone]" in out, text
        assert "98765 43210" not in out, text


def test_phone_does_not_span_lines():
    out = redact_contact_details("9876543210\n2019")
    assert "[phone]" in out
    assert "2019" in out


def test_redacts_landline_with_a_long_local_number():
    assert "[phone]" in redact_contact_details("040-23456789")


def test_redacts_adjacent_phones_separated_by_a_wide_gap():
    out = redact_contact_details("98765 43210  98765 43211")
    assert "98765" not in out
    assert out.count("[phone]") == 2


def test_redacts_personal_pages_and_social_links():
    for text in (
        "priya.github.io",
        "instagram.com/priya",
        "youtube.com/@priya",
    ):
        out = redact_contact_details(text)
        assert "[link]" in out, text
        assert "priya" not in out

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.schemas import LLMParsedProfile
from app.services.resume_parse import _leaves_machine, parse_resume_text
from tests.factories import FULL_PROFILE


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.users = []

    def complete_json(self, system, user, *, model, max_tokens, json_schema=None,
                      purpose=""):
        self.calls.append((model, json_schema))
        self.users.append(user)
        if not self.responses:
            raise AssertionError("unexpected extra LLM call")
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def test_returns_validated_profile_and_model():
    client = FakeClient([FULL_PROFILE])
    profile, model = parse_resume_text("Expected 14-18 LPA", client=client)
    assert model == "qwen3:4b"
    assert profile.name == "Priya Sharma"
    assert profile.experience[0].company == "Acme"
    assert client.calls[0][0] == "qwen3:4b"
    assert client.calls[0][1]["required"]


def test_remote_parse_redacts_contact_details_before_the_call():
    client = FakeClient([FULL_PROFILE])
    client.protocol = "openai"
    client.base_url = "https://api.groq.com/openai/v1"
    text = "Priya\npriya@example.com\n+91 98765 43210\nSkills: Python"
    parse_resume_text(text, client=client)
    sent = client.users[0]
    assert "priya@example.com" not in sent
    assert "98765" not in sent
    assert "[email]" in sent
    assert "[phone]" in sent


def test_remote_retry_and_fallback_keep_contact_details_redacted():
    partial = {k: v for k, v in FULL_PROFILE.items() if k != "summary"}
    client = FakeClient([partial, partial, FULL_PROFILE])
    client.protocol = "openai"
    client.base_url = "https://api.groq.com/openai/v1"
    parse_resume_text("priya@example.com", client=client)
    assert len(client.users) == 3  # primary, retry, fallback
    assert all("priya@example.com" not in user for user in client.users)


def test_remote_ollama_host_redacts_too():
    client = FakeClient([FULL_PROFILE])
    client.protocol = "ollama"
    client.base_url = "http://192.168.1.20:11434"
    parse_resume_text("priya@example.com", client=client)
    assert "priya@example.com" not in client.users[0]


def test_local_parse_sends_the_text_unredacted():
    client = FakeClient([FULL_PROFILE])
    client.protocol = "ollama"
    client.base_url = "http://localhost:11434"
    parse_resume_text("priya@example.com", client=client)
    assert "priya@example.com" in client.users[0]


def test_leaves_machine_fails_closed():
    def client(protocol, base_url):
        return SimpleNamespace(protocol=protocol, base_url=base_url)

    assert _leaves_machine(client("ollama", "http://localhost:11434")) is False
    assert _leaves_machine(client("ollama", "http://127.0.0.1:11434")) is False
    assert _leaves_machine(client("ollama", "http://[::1]:11434")) is False
    assert _leaves_machine(client("ollama", "http://192.168.1.20:11434")) is True
    assert _leaves_machine(client("ollama", "localhost:11434")) is True
    assert _leaves_machine(client("ollama", "")) is True
    assert _leaves_machine(client("openai", "https://api.groq.com/openai/v1")) is True


def test_lpa_is_reconciled_deterministically():
    profile, _ = parse_resume_text("Expected 14-18 LPA", client=FakeClient([FULL_PROFILE]))
    assert (profile.salary_min, profile.salary_max, profile.currency) == (
        1_400_000,
        1_800_000,
        "INR",
    )


def test_monthly_stipend_is_annualized():
    monthly = dict(FULL_PROFILE, salary_min=25_000, salary_max=35_000)
    profile, _ = parse_resume_text(
        "Stipend 25,000-35,000 per month", client=FakeClient([monthly])
    )
    assert (profile.salary_min, profile.salary_max) == (300_000, 420_000)


def test_inverted_salary_is_discarded():
    inverted = dict(FULL_PROFILE, salary_min=900_000, salary_max=500_000)
    profile, _ = parse_resume_text("No salary stated", client=FakeClient([inverted]))
    assert profile.salary_min is None and profile.salary_max is None


def test_canonical_skills_come_from_the_text():
    text = "Skills: Python, SQL, pandas, LangChain, Docker"
    profile, _ = parse_resume_text(text, client=FakeClient([dict(FULL_PROFILE, skills=[])]))
    assert set(profile.canonical_skills) >= {"python", "sql", "pandas", "langchain", "docker"}


def test_all_profile_fields_are_required():
    partial = {k: v for k, v in FULL_PROFILE.items() if k != "summary"}
    with pytest.raises(ValidationError):
        LLMParsedProfile.model_validate(partial)


def test_invalid_then_valid_retries_primary():
    partial = {k: v for k, v in FULL_PROFILE.items() if k != "summary"}
    client = FakeClient([partial, FULL_PROFILE])
    profile, model = parse_resume_text("Python", client=client)
    assert profile.summary == "Junior data scientist."
    assert model == "qwen3:4b"
    assert [call[0] for call in client.calls] == ["qwen3:4b", "qwen3:4b"]


def test_invalid_primary_twice_uses_fallback():
    partial = {k: v for k, v in FULL_PROFILE.items() if k != "summary"}
    client = FakeClient([partial, partial, FULL_PROFILE])
    profile, model = parse_resume_text("Python", client=client)
    assert profile.summary == "Junior data scientist."
    assert model == "llama3.2:3b"


def test_all_invalid_returns_heuristic_profile():
    partial = {k: v for k, v in FULL_PROFILE.items() if k != "summary"}
    client = FakeClient([partial, partial, partial])
    profile, model = parse_resume_text("Expected 8-10 LPA. Skills: Python, SQL", client=client)
    assert model == "heuristic-v1"
    assert profile.name == ""
    assert (profile.salary_min, profile.salary_max) == (800_000, 1_000_000)
    assert set(profile.canonical_skills) >= {"python", "sql"}


def test_transport_error_uses_fallback_then_heuristic():
    from app.llm.client import LLMError

    client = FakeClient([LLMError("down"), LLMError("down")])
    profile, model = parse_resume_text("Skills: Python", client=client)
    assert model == "heuristic-v1"
    assert "python" in profile.canonical_skills

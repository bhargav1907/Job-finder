from app.config import Settings
from app.services.rerank import (
    _job_card,
    _resume_card,
    prompt_version,
    provider_label,
    rerank_timeout,
)
from tests.factories import make_job, make_profile


def test_prompt_version_includes_provider_model_and_card_length():
    assert (
        prompt_version("lfm3:1.7b", provider="ollama", description_chars=200)
        == "rerank-v1@ollama/lfm3:1.7b#200"
    )
    assert (
        prompt_version(
            "openai/gpt-oss-120b",
            provider="openai:api.groq.com",
            description_chars=200,
        )
        == "rerank-v1@openai:api.groq.com/openai/gpt-oss-120b#200"
    )
    assert (
        prompt_version("lfm3:1.7b", provider="ollama", description_chars=120)
        != prompt_version("lfm3:1.7b", provider="ollama", description_chars=200)
    )


def test_provider_label_keeps_ollama_short_and_names_hosts():
    assert provider_label("ollama", "http://localhost:11434") == "ollama"
    assert provider_label("ollama", "http://127.0.0.1:11434") == "ollama"
    assert (
        provider_label("ollama", "http://192.168.1.20:11434") == "ollama:192.168.1.20"
    )
    assert (
        provider_label("openai", "https://api.groq.com/openai/v1")
        == "openai:api.groq.com"
    )


def test_rerank_timeout_only_applies_to_a_rerank_override():
    local = Settings(
        _env_file=None,
        llm_rerank_protocol="",
        llm_rerank_base_url="",
        llm_rerank_api_key="",
        llm_rerank_timeout=30.0,
    )
    assert rerank_timeout(local) is None
    key_only = Settings(
        _env_file=None,
        llm_rerank_protocol="",
        llm_rerank_base_url="",
        llm_rerank_api_key="leftover-key",
        llm_rerank_timeout=30.0,
    )
    assert rerank_timeout(key_only) is None
    hosted = Settings(
        _env_file=None,
        llm_rerank_base_url="https://api.groq.com/openai/v1",
        llm_rerank_timeout=30.0,
    )
    assert rerank_timeout(hosted) == 30.0


def test_job_card_is_compact_and_marks_salary():
    job = make_job(id=7, description="y" * 600)
    card = _job_card(job)
    assert card.startswith("JOB 7")
    assert "y" * 200 in card
    assert "y" * 201 not in card
    assert "Salary: 1200000-1800000 INR" in card


def test_job_card_marks_missing_salary():
    job = make_job(id=8, salary_min=None, salary_max=None)
    assert "Salary: not stated" in _job_card(job)


def test_resume_card_is_bounded():
    card = _resume_card(make_profile())
    assert len(card) <= 800
    assert "1.5 years" in card
    assert "python" in card


def test_resume_card_keeps_the_salary_field():
    profile = make_profile().model_copy(
        update={"salary_min": 1_200_000, "salary_max": 1_800_000}
    )
    card = _resume_card(profile)
    assert "Salary expectation: 1200000-1800000 INR" in card
    assert "[phone]" not in card


def test_resume_card_handles_name_variants_without_mangling_words():
    upper = make_profile().model_copy(
        update={"summary": "PRIYA SHARMA is a data scientist."}
    )
    assert "PRIYA" not in _resume_card(upper)

    first = make_profile().model_copy(
        update={"summary": "Priya is a data scientist."}
    )
    assert "Priya" not in _resume_card(first)

    short = make_profile().model_copy(
        update={"name": "Bo", "summary": "Bootstrap and algorithms engineer."}
    )
    card = _resume_card(short)
    assert "Bootstrap" in card
    assert "algorithms" in card


def test_resume_card_redacts_contact_details_in_the_summary():
    profile = make_profile().model_copy(
        update={
            "summary": (
                "Priya Sharma | priya@example.com | +91 98765 43210 | "
                "linkedin.com/in/priya"
            )
        }
    )
    card = _resume_card(profile)
    assert "Priya Sharma" not in card
    assert "priya@example.com" not in card
    assert "98765" not in card
    assert "linkedin.com/in" not in card
    assert "[name]" in card
    assert "[email]" in card
    assert "[phone]" in card
    assert "[link]" in card


import re

import httpx
import numpy as np
from sqlmodel import select

from app.config import get_settings
from app.embeddings import to_bytes
from app.llm.client import LLMError, LLMResponseError
from app.models import Match, Resume
from app.services.rerank import RerankOutcome, rerank_jobs


class FakeClient:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def complete_json(self, system, user, *, model, max_tokens=1024,
                      json_schema=None, purpose=""):
        self.calls.append(user)
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def add_resume(session):
    profile = make_profile()
    resume = Resume(filename="priya.txt", text="Priya", profile=profile.model_dump(),
                    embedding=to_bytes(np.array([1.0, 0.0], dtype=np.float32)),
                    content_hash="rerank-resume")
    session.add(resume)
    session.commit()
    session.refresh(resume)
    return resume


def add_jobs(session, count, **overrides):
    jobs = []
    for index in range(count):
        job = make_job(title=f"AI Engineer {index}", **overrides)
        session.add(job)
        jobs.append(job)
    session.commit()
    for job in jobs:
        session.refresh(job)
    return jobs


def valid_response(ids):
    return {"results": [
        {"job_id": job_id, "score": 80, "reasons": ["Fits the role."],
         "gaps": ["Add testing depth."]}
        for job_id in ids
    ]}


def batch_ids(prompt):
    return sorted(int(value) for value in re.findall(r"JOB (\d+)", prompt))


def test_batches_ten_jobs_and_covers_every_id(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 23)
    client = FakeClient(*(
        valid_response([job.id for job in jobs[start:start + 10]])
        for start in range(0, 23, 10)
    ))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert [len(batch_ids(call)) for call in client.calls] == [10, 10, 3]
    assert set(outcome.results) == {job.id for job in jobs}
    assert all(result.reranked for result in outcome.results.values())
    assert outcome.status == "ok"


def test_missing_id_retries_once_then_succeeds(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 2)
    ids = [job.id for job in jobs]
    client = FakeClient(valid_response(ids[:1]), valid_response(ids))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 2
    assert set(outcome.results) == set(ids)
    assert outcome.status == "ok"


def test_duplicate_or_unknown_id_rejects_and_degrades_after_retry(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 2)
    ids = [job.id for job in jobs]
    bad = {"results": [
        {"job_id": ids[0], "score": 80, "reasons": ["a"], "gaps": ["b"]},
        {"job_id": ids[0], "score": 90, "reasons": ["a"], "gaps": ["b"]},
    ]}
    client = FakeClient(bad, bad)
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 2
    assert all(not result.reranked for result in outcome.results.values())
    assert outcome.status == "unavailable"


def test_string_score_rejects_batch(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    bad = {"results": [{"job_id": jobs[0].id, "score": "82",
                        "reasons": ["a"], "gaps": ["b"]}]}
    client = FakeClient(bad, bad)
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert outcome.results[jobs[0].id].reranked is False


def test_empty_reasons_rejects_batch(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    bad = {"results": [{"job_id": jobs[0].id, "score": 82,
                        "reasons": [], "gaps": ["b"]}]}
    client = FakeClient(bad, bad)
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert outcome.results[jobs[0].id].reranked is False


def test_long_lists_are_truncated_to_three(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    response = {"results": [{
        "job_id": jobs[0].id, "score": 82,
        "reasons": ["r1", "r2", "r3", "r4", "r5"],
        "gaps": ["g1", "g2", "g3", "g4"],
    }]}
    outcome = rerank_jobs(session, resume, jobs, client=FakeClient(response))
    result = outcome.results[jobs[0].id]
    assert result.reranked is True
    assert result.reasons == ["r1", "r2", "r3"]
    assert result.gaps == ["g1", "g2", "g3"]


def test_http_error_degrades_all_and_stops_calling(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 12)
    client = FakeClient(httpx.ConnectError("down"))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 1
    assert len(outcome.results) == 12
    assert outcome.status == "unavailable"


def test_llm_error_degrades_all_and_stops_without_retrying(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 12)
    client = FakeClient(LLMError("rate limited"))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 1
    assert len(outcome.results) == 12
    assert outcome.status == "unavailable"


def test_unusable_content_retries_that_batch_and_keeps_going(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 12)
    ids = [job.id for job in jobs]
    client = FakeClient(
        LLMResponseError("prose, not JSON"),
        LLMResponseError("prose again"),
        valid_response(ids[10:]),
    )
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 3
    assert all(not outcome.results[job.id].reranked for job in jobs[:10])
    assert all(outcome.results[job.id].reranked for job in jobs[10:])
    assert outcome.status == "partial"


def test_partial_status_when_one_batch_fails(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 12)
    ids = [job.id for job in jobs]
    client = FakeClient(valid_response(ids[:10]), httpx.ConnectError("down"))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert outcome.status == "partial"
    assert sum(result.reranked for result in outcome.results.values()) == 10


def test_empty_job_list_is_ok(session):
    resume = add_resume(session)
    client = FakeClient()
    outcome = rerank_jobs(session, resume, [], client=client)
    assert outcome.results == {}
    assert outcome.status == "ok"
    assert client.calls == []


def cache_match(session, resume, job, *, version, score=91):
    row = Match(resume_id=resume.id, job_id=job.id, score=score,
                reasons=["cached reason"], gaps=["cached gap"],
                model="lfm3:1.7b", prompt_version=version)
    session.add(row)
    session.commit()
    return row


def test_cached_match_skips_the_model(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 2)
    version = prompt_version(get_settings().llm_rerank_model)
    cache_match(session, resume, jobs[0], version=version)
    client = FakeClient(valid_response([jobs[1].id]))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 1
    assert batch_ids(client.calls[0]) == [jobs[1].id]
    assert outcome.results[jobs[0].id].score == 91
    assert outcome.results[jobs[0].id].reasons == ["cached reason"]
    assert outcome.results[jobs[0].id].reranked is True


def test_successful_batch_is_cached(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    outcome = rerank_jobs(session, resume, jobs,
                          client=FakeClient(valid_response([jobs[0].id])))
    stored = session.exec(
        select(Match).where(Match.resume_id == resume.id, Match.job_id == jobs[0].id)
    ).one()
    assert stored.score == 80
    assert stored.reasons == ["Fits the role."]
    assert stored.prompt_version == prompt_version(get_settings().llm_rerank_model)
    assert outcome.results[jobs[0].id].reranked is True


def test_other_model_version_is_a_miss(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    cache_match(session, resume, jobs[0], version="rerank-v1@other:1b", score=12)
    client = FakeClient(valid_response([jobs[0].id]))
    outcome = rerank_jobs(session, resume, jobs, client=client)
    assert len(client.calls) == 1
    assert outcome.results[jobs[0].id].score == 80


def test_degraded_items_are_not_cached(session):
    resume = add_resume(session)
    jobs = add_jobs(session, 1)
    rerank_jobs(session, resume, jobs,
                client=FakeClient(httpx.ConnectError("down")))
    assert session.exec(select(Match)).all() == []

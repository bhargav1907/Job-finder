# FLA Job Finder

A job finder for Forward Learning Academy students: upload a resume, set your
preferences, and get ranked roles with a fit score, reasons, and skill gaps.

> **v1 status:** internal demo. Seed data only, no login, no live job feeds.

## Prerequisites

- Python 3.14 and Node 20+
- [Ollama](https://ollama.com) with the parse model pulled: `ollama pull qwen3:4b`
- For local reranking (the default): `ollama pull lfm3:1.7b`

Parsing runs on the local Ollama model. Reranking is local by default, but can
use any OpenAI-compatible provider; the commented `LLM_RERANK_*` block in
`env.example` shows a Groq configuration. When it is set, only a bounded card
of structured fit signals (roles, skills, locations, pay, recent titles) and
short job cards leaves the machine. The card omits the free-text summary and
has no name, email, or phone fields. If parsing is ever pointed at a remote
provider, contact details are redacted first. No cloud key is required for the
default local setup.

## Quickstart

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp env.example .env              # defaults target local Ollama
# To use hosted reranking, uncomment the LLM_RERANK_* block in .env
python -m app.cli ingest         # load ~100 seed listings
uvicorn app.main:app --reload    # http://localhost:8000/docs

# Frontend (second terminal)
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

Both servers at once: `./scripts/dev.sh`

## How matching works

Three bounded stages, so cost stays flat as the corpus grows:

1. **Retrieve** — SQL filters plus local embedding similarity select up to 40
   candidates; with a salary floor, up to 40 paid and 40 unstated are kept
   separately. No LLM involved.
2. **Rerank** — the model scores exactly the roles that will be shown (target
   20 with listed pay and 10 with pay not stated, backfilled from the other
   bucket), returning a fit score, reasons, and missing skills. Results are
   cached per resume, job, provider, and model, so repeat searches are free.
3. **Return** — up to 30 roles. A role whose rerank result is missing or
   unusable is ranked by retrieval only and reports `partial`.

## Data handling

- Parsing is local (`qwen3:4b`).
- Reranking is local by default. With `LLM_RERANK_*` set, only structured fit
  signals (roles, skills, locations, pay, recent titles) and short job cards are
  sent. The free-text summary and identity fields are omitted.
- Before any remote parse, `backend/app/services/redact.py` removes email,
  phone, profile links, and labelled address lines. Phone detection is
  best-effort for ambiguous unlabelled numeric formats; review the residual
  cases before enabling hosted parsing. Parsing is local in v1.
- Seed jobs are demo data and the UI carries a "Demo data" badge; the API never
  fetches live jobs at request time.
- v1 has no login. Run it locally or on a trusted internal network.

## Layout

```
backend/    FastAPI + SQLModel
frontend/   React + Vite + TypeScript + Tailwind
data/       committed seed corpus
scripts/    seed builder and dev runner
```

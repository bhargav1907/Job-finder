# Progress — FLA Job Finder

> Single source of active state. Read at session start; update after each finished step.
> Keep under ~60 lines. History belongs in `git log`, not here.

## Current focus

- **Last done:** Quiet Signal UI redesign (2026-12-02, visual-only; no behavior change).
  New dark/light token set, shell, two-column upload, dossier rail and strip filters,
  ranked shortlist rows, and a case file built around a 92px SVG fit seal. Header uses
  the real FLA mark (mono crop until the official SVG arrives). Detail facts
  are 4 columns ≥1024, 2 below; 768 keeps strip+list+detail; 390 switches list↔detail.
  Verified: `npm --prefix frontend test` (41), `build`, `test:visual` (8, axe
  serious/critical clean, no horizontal overflow), contrast script (all pairs ≥4.5:1,
  lowest 4.81:1), manual state/keyboard/motion pass. Design:
  `docs/superpowers/specs/2026-11-30-ui-redesign-design.md`.
- **Also done:** M5.5 rerank — pluggable `LLM_RERANK_*`, reranks the visible target
  pool, live ranking status, retrieval-only backfill reports `partial`. Live Groq call
  verified 2026-12-03 with `openai/gpt-oss-120b`; the OpenAI-compatible path now requests
  `json_schema`, because plain JSON mode let Groq invent `JOB N` keys and every batch
  degraded. Remote parsing now redacts email, phone, profile links, and labelled
  address lines before the call (verified on a real resume: 7,047→6,589 chars, both
  contact fields gone). The rerank card carries structured fit signals only; the
  free-text summary and identity fields are omitted. Backend `pytest` (179 passed,
  3 skipped).
- **Next:** M6 — tests/docs. Source expansion and multi-country support are post-V1;
  see `docs/FUTURE.md`.
- **Then:** Postgres + pgvector migration.

## Decisions & invariants

1. **Local by default; rerank may be hosted.** Parse uses `qwen3:4b` (~3.9 GB at 8K) and
   stays local. Rerank uses `lfm3:1.7b` unless `LLM_RERANK_*` names an OpenAI-compatible
   provider. Fallback `llama3.2:3b` on invalid JSON. `gemma4:12b` thrashed this 16 GB
   machine. Never point any base URL at a hosted or coding-plan harness endpoint.
   If parsing is pointed at a non-local provider, `services/redact.py` strips email,
   phone, profile links, and labelled address lines first; the name stays for the UI.
2. **Salary is reconciled deterministically.** `parse_salary()` is authoritative for LPA;
   a monthly stipend is multiplied by 12; inverted ranges become null. Never trust the
   model's units.
3. **Cache before tokens.** Every LLM call checks the `matches` table first; resume
   dedupe by content hash happens before any parse call.
4. **Validate batch output and rerank what will be shown.** A rerank response is
   untrusted until every requested `job_id` is present; small models silently drop
   items. The pool is the visible target split (20 listed pay + 10 not stated,
   backfilled), computed after retrieval because an unfiltered request returns one
   bucket; every visible role gets an explanation when the provider succeeds. Unusable
   content retries that batch once, then degrades it; a provider error stops the loop
   and degrades everything — never a retry per batch or a local fallback mid-request.
   Retrieval-only items always rank below reranked ones and make the visible status
   `partial`. When a schema is known, the OpenAI-compatible path requests structured
   output (`json_schema`); plain JSON mode only guarantees parseable JSON, not the
   required shape.
5. **The API never fetches jobs at runtime.** The demo DB uses seed data; live ingest is
   CLI-only and the UI carries the demo badge.
6. **Tavily is the only web path**, and it is budgeted at 1,000 requests/month.
7. **Top-level split by runtime:** `backend/` and `frontend/` (source in `frontend/src/`).
   No root `src/`.
8. **Retrieval is deterministic and LLM-free.** Explicit hard filters only, score =
   `0.85 × cosine + 0.15 × skill share`, up to 40 candidates per bucket. No filter is
   inferred from the resume.
9. **A salary floor never hides unstated salaries.** Same-currency jobs below the floor
   are excluded; missing or non-comparable salaries return in `items_without_salary`.
10. **M4 returns up to 30 results.** Target 20 salary-known + 10 salary-unstated,
    backfilling unused slots from the other list. Only that visible pool is reranked.
    Scores blend 0.7 × LLM fit with 0.3 × retrieval.
11. **Rerank cache keys include provider and model.** `prompt_version` is
    `rerank-v2@<provider>/<model>` (for example `rerank-v2@openai:api.groq.com/gpt-oss-120b`);
    change it with the provider, model, or prompt. SQLite BLOBs and in-memory numpy are
    enough until the Postgres + pgvector migration.
12. **`data/boards.json` is the only live board list.** Adapters never invent a host;
    Darwinbox boards must match `<tenant>.darwinbox.(in|com)`.
13. **Live ingest is CLI-only** (`python -m app.cli ingest --live`). API requests never fetch.
14. **Jobs are identified by `(source, external_id)`**; adapters namespace the provider's
    id with the board (`softobiz:7`) because ATS ids repeat across tenants. Fingerprint
    dedupes the same job across sources and covers rows with no external id.
15. **No posting lifecycle yet.** `last_seen_at` / `closed_at` need a schema change, so a
    vanished live posting stays in the DB until that is approved.
16. **Live salaries stay unstated.** Adapters do not guess currency or period; structured
    pay parsing is deferred.
17. **Dark is the default; light is opt-in.** `fla.theme` is applied before paint and
    persists. The demo badge stays visible at every width.
18. **The UI reports only what the API returned.** Missing pay says "Pay not stated";
    `remote: false` is never relabelled; retrieval-only results say so. Scores are 0–100
    and INR pay is displayed as LPA.

## Open questions

- None.

## Maintenance

- Update "Current focus" and add new invariants after each finished step.
- Move completed milestone detail to the commit message and delete it here.
- Longer-term ideas belong in `docs/FUTURE.md`; this file tracks only the active milestone.

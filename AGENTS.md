<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

# Football Scouting Platform

## Project

A web platform that allows coaching staff and head of recruitment to search for any professional footballer and receive a structured, AI-generated scouting report. The MVP targets players from the top 5 European leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1).

**Target users:** Head of Recruitment (rapid first-pass assessments on longlists), Coaching Staff (tactical detail, playing style, positional fit).

**Core constraint:** Reports must be grounded in real, verifiable data via RAG — zero hallucinated statistics.

## Architecture

```
User → Next.js UI → FastAPI API → RAG pipeline (vector search + Claude) → Stats & text sources
```

1. User searches for a player in the frontend.
2. FastAPI resolves the player and triggers report generation.
3. Vector search retrieves relevant chunks (match reports, stats, news) from pgvector.
4. Claude generates each report section from retrieved context only.
5. Each claim is tagged with a source citation; stats sections come directly from the API.

## Tech stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js (React), TypeScript, Tailwind CSS |
| Backend / API | Python (FastAPI) |
| LLM | Claude API (Anthropic) |
| Embeddings | OpenAI text-embedding-3-small |
| Vector DB | pgvector (Postgres) |
| Stats data | FBref / Sofascore API |
| Orchestration | LangChain |
| Hosting | Railway or Render |

## Repo layout

| Path | Purpose |
|------|---------|
| [frontend/](frontend/) | Next.js web UI — see [frontend/AGENTS.md](frontend/AGENTS.md) |
| [backend/](backend/) | FastAPI service — see [backend/AGENTS.md](backend/AGENTS.md) |
| [skills/](skills/) | Domain-specific agent guidance (read before working in that area) |
| [PRD.md](PRD.md) | Product requirements — source of truth for product behavior |

## Conventions

- **TypeScript** in `frontend/`; **Python 3.11+** in `backend/`.
- Never hallucinate player statistics — RAG + source citations are mandatory for all AI-generated claims.
- Stats API data (Player Information, Statistical Profile) must be passed through unchanged; the LLM must not invent those fields.
- Follow the 7-section scouting report format defined in [skills/scouting-domain.md](skills/scouting-domain.md).
- [PRD.md](PRD.md) is the source of truth for product scope and behavior.

## Skills index

Read the relevant skill file before working in that domain:

| Skill | When to read |
|-------|-------------|
| [skills/scouting-domain.md](skills/scouting-domain.md) | Report format, section requirements, tone, examples |
| [skills/frontend.md](skills/frontend.md) | Next.js UI, search, report rendering, citations |
| [skills/backend.md](skills/backend.md) | FastAPI endpoints, schemas, API design |
| [skills/rag-pipeline.md](skills/rag-pipeline.md) | Vector search, embeddings, context assembly, citations |
| [skills/langchain.md](skills/langchain.md) | LangChain orchestration, prompt chaining, structured output |
| [skills/football-data.md](skills/football-data.md) | Data sources, leagues, player disambiguation, stats APIs |

## MVP scope

**In scope:**
- Player search by name (with autocomplete)
- Disambiguation UI for name collisions
- AI-generated scouting report in the 6-section format (Recommendation deferred)
- RAG pipeline with source citations
- Web UI for non-technical users
- Top 5 European leagues only

**Out of scope (post-MVP):**
- Recommendation engine (Sign / Monitor / Pass)
- Lower-league and international player coverage
- PDF export / shareable report links
- User accounts, saved reports, history
- Video integration
- Mobile app

## Development

```bash
# Frontend
cd frontend && npm install && npm run dev

# Backend (when scaffolded)
cd backend && ...
```

Environment variables (`.env` — never commit):
- `ANTHROPIC_API_KEY` — Claude API
- `OPENAI_API_KEY` — embeddings
- `DATABASE_URL` — Postgres with pgvector
- Stats API keys as needed (FBref, Sofascore, etc.)

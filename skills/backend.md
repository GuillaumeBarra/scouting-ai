# Backend Skill

Guidance for building the FastAPI service.

## When to use

- Creating API endpoints, services, or data models in `backend/`
- Designing request/response schemas for player search and report generation
- Integrating stats APIs or orchestrating the RAG pipeline from the API layer

## Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Async for I/O-bound operations (API calls, DB queries, LLM requests)

## Planned service layout

```
backend/
├── app/
│   ├── main.py           # FastAPI app, CORS, lifespan
│   ├── routers/
│   │   ├── players.py    # Search, lookup
│   │   └── reports.py    # Report generation
│   ├── services/
│   │   ├── stats.py      # Stats API integration
│   │   ├── rag.py        # Retrieval and context assembly
│   │   └── report.py     # Report generation orchestration
│   ├── models/           # Pydantic schemas
│   └── db/               # Postgres + pgvector
├── requirements.txt
└── AGENTS.md
```

## MVP endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/players/search?q={query}` | Autocomplete player search |
| `GET` | `/players/{id}` | Player details for disambiguation |
| `POST` | `/reports/generate` | Generate scouting report for a player |

Alternative: `GET /reports/{player_id}` if generation is always synchronous.

## Request/response schemas

Pydantic models must mirror the 7-section report format from [scouting-domain.md](scouting-domain.md):

```python
class ScoutingReport(BaseModel):
    player_info: PlayerInfo          # Section 1 — from stats API
    executive_summary: str           # Section 2 — AI-generated
    playing_style: CitedContent      # Section 3 — AI-generated with citations
    strengths: list[CitedContent]    # Section 4
    development_areas: list[CitedContent]  # Section 5
    statistical_profile: StatsTable  # Section 6 — from stats API
    comparisons: list[CitedContent]  # Section 7 — AI-generated
    # recommendation: deferred
```

`CitedContent` wraps text with `source_ids: list[str]` for traceability.

## Critical rules

- **Section 1 (Player Information) and Section 6 (Statistical Profile):** Pass stats API data through unchanged. Never let the LLM generate or modify these fields.
- **AI sections (2–5, 7):** Generated via RAG pipeline only. Validate that cited `source_ids` exist in retrieved context before returning.
- **Zero hallucinated statistics:** Post-generation validation must catch claims not grounded in sources.

## Error handling

- Return structured error responses with appropriate HTTP status codes
- Timeout report generation at 30 seconds (MVP target)
- Log retrieval and generation failures for debugging

## CORS

Allow the Next.js frontend origin. Configure via environment variable:

```
CORS_ORIGINS=http://localhost:3000
```

## Environment variables

```
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
DATABASE_URL=
CORS_ORIGINS=
STATS_API_KEY=
```

Never commit `.env` files.

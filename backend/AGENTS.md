# Backend Agent Instructions

Scoped guidance for work under `backend/`.

## Read first

1. [AGENTS.md](../AGENTS.md) — project overview and conventions
2. [skills/backend.md](../skills/backend.md) — API design and service layout
3. [skills/rag-pipeline.md](../skills/rag-pipeline.md) — retrieval, embeddings, citations
4. [skills/langchain.md](../skills/langchain.md) — orchestration, prompt chaining
5. [skills/football-data.md](../skills/football-data.md) — data sources, disambiguation
6. [skills/scouting-domain.md](../skills/scouting-domain.md) — report format rules

## Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Async for I/O-bound operations

## Planned layout

```
backend/
├── app/
│   ├── main.py              # FastAPI app, CORS, lifespan
│   ├── routers/
│   │   ├── players.py       # Search, lookup
│   │   └── reports.py       # Report generation
│   ├── services/
│   │   ├── stats.py         # Stats API integration
│   │   ├── rag.py           # Retrieval and context assembly
│   │   ├── report.py        # Report generation orchestration
│   │   └── chains/          # LangChain section chains
│   ├── models/              # Pydantic schemas
│   └── db/                  # Postgres + pgvector
├── requirements.txt
└── AGENTS.md
```

## Service separation

Keep these concerns in distinct services:

| Service | Responsibility |
|---------|---------------|
| `stats.py` | Fetch and normalise data from FBref/Sofascore APIs |
| `rag.py` | Embed queries, vector search, context assembly |
| `report.py` | Orchestrate per-section LLM generation |
| `chains/` | Individual LangChain chains per report section |

## Quality bar

- **Zero hallucinated statistics.** Stats API data (Player Information, Statistical Profile) passes through unchanged — the LLM never generates or modifies these fields.
- **Citation validation.** Every `source_id` cited in AI-generated output must exist in the retrieved context set.
- **Structured output.** Each report section returns typed Pydantic models, not free-form prose.
- **Timeout.** Report generation must complete within 30 seconds.

## MVP endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/players/search?q={query}` | Autocomplete player search |
| `GET` | `/players/{id}` | Player details |
| `POST` | `/reports/generate` | Generate scouting report |

## Environment variables

```
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
DATABASE_URL=
CORS_ORIGINS=http://localhost:3000
STATS_API_KEY=
```

Never commit `.env` files.

## Note

This directory is documentation-only until the FastAPI service is scaffolded in Phase 1.

# Frontend Agent Instructions

Scoped guidance for work under `frontend/`.

## Read first

1. [AGENTS.md](../AGENTS.md) — project overview and conventions
2. [skills/frontend.md](../skills/frontend.md) — UI requirements and component patterns
3. [skills/scouting-domain.md](../skills/scouting-domain.md) — report format and section rules

## Stack

- Next.js 16 (App Router)
- React 19
- Tailwind CSS 4
- TypeScript (strict)

**Next.js 16 has breaking changes.** Read `node_modules/next/dist/docs/` before writing any framework code.

## Directory conventions

```
frontend/
├── app/                  # App Router pages and layouts
├── components/
│   ├── search/           # Search bar, autocomplete dropdown
│   ├── disambiguation/   # Player selection for name collisions
│   ├── report/           # One component per scouting report section
│   └── citations/        # Source citation display
├── lib/                  # API client, shared utilities
└── types/                # TypeScript types matching backend report schemas
```

## Report UI

Render all 6 active report sections in the order defined in [scouting-domain.md](../skills/scouting-domain.md):

| Section | Component style |
|---------|----------------|
| Player Information | Structured key-value display (from API) |
| Executive Summary | Short prose block |
| Playing Style & Role | Prose with inline citations |
| Key Strengths | Bulleted list with citations |
| Areas for Development | Bulleted list with citations |
| Statistical Profile | Data table with percentile rankings (from API) |
| Comparison Players | Prose with citations |

Citations must be rendered adjacent to the claims they support.

## API integration

- Backend URL via `NEXT_PUBLIC_API_URL` environment variable
- Typed API client in `lib/` — no raw fetch calls scattered in components
- Handle loading, error, and empty states for all API interactions
- Never call LLM, embedding, or stats APIs directly from the frontend

## UX

- Clean, readable design for non-technical coaching/recruitment staff
- Target < 30 seconds perceived report generation time
- Accessible: semantic HTML, keyboard navigation for search/disambiguation

## Do not

- Put RAG, LLM, or embedding logic in the frontend
- Fabricate or hardcode player data
- Generate report content client-side
- Skip citation rendering for AI-generated claims

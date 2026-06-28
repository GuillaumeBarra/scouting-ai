# Frontend Skill

Guidance for building the Next.js web UI.

## When to use

- Building or modifying UI components, pages, or API client code in `frontend/`
- Implementing player search, disambiguation, or report rendering
- Styling and UX decisions for the scouting platform

## Stack

- Next.js 16 (App Router)
- React 19
- Tailwind CSS 4
- TypeScript (strict)

**Important:** Next.js 16 has breaking changes. Read `node_modules/next/dist/docs/` before writing framework code.

## MVP UI requirements

### Player search
- Search by name with autocomplete
- Debounced input to reduce API calls
- Clear loading and empty states

### Disambiguation
- When multiple players match a query, show a disambiguation UI
- Display distinguishing metadata: club, league, position, age
- User selects the correct player before report generation

### Report rendering
- Render all 6 active report sections in order (see [scouting-domain.md](scouting-domain.md))
- One component per section for maintainability
- Inline source citations adjacent to AI-generated claims
- Statistical Profile rendered as a data table (not prose)
- Player Information rendered as structured facts (not prose)

### UX principles
- Clean, readable design for non-technical coaching/recruitment staff
- Target < 30 seconds perceived report generation time
- Clear loading states during report generation
- Graceful error handling with actionable messages

## Directory conventions

```
frontend/
├── app/              # App Router pages and layouts
├── components/
│   ├── search/       # Search bar, autocomplete
│   ├── disambiguation/
│   ├── report/       # One component per report section
│   └── citations/    # Citation display
├── lib/              # API client, utilities
└── types/            # TypeScript types matching backend schemas
```

## API integration

- All data comes from the FastAPI backend — never call LLM or stats APIs directly from the frontend
- API client in `lib/api.ts` (or similar) with typed request/response
- Handle states: loading, error, empty, success
- Environment variable for backend URL: `NEXT_PUBLIC_API_URL`

## Component mapping

| Report section | Component |
|---------------|-----------|
| Player Information | `PlayerInfoSection` — structured key-value display |
| Executive Summary | `ExecutiveSummarySection` — short prose block |
| Playing Style & Role | `PlayingStyleSection` — prose with citations |
| Key Strengths | `StrengthsSection` — bulleted list with citations |
| Areas for Development | `DevelopmentAreasSection` — bulleted list with citations |
| Statistical Profile | `StatsProfileSection` — data table with percentiles |
| Comparison Players | `ComparisonSection` — prose with citations |

## Do not

- Put RAG, LLM, or embedding logic in the frontend
- Fabricate or hardcode player data
- Generate report content client-side
- Skip citation rendering for AI-generated claims

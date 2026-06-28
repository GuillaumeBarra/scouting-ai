# Football Scouting Platform

AI-generated, RAG-grounded scouting reports for professional footballers in the top 5 European leagues.

See [PRD.md](PRD.md) for product requirements and [AGENTS.md](AGENTS.md) for development conventions.

## Project structure

```
scouting-ai/
├── frontend/     # Next.js web UI
├── backend/      # FastAPI service (planned)
├── skills/       # Domain-specific agent guidance
└── PRD.md        # Product requirements
```

## Getting started

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the app.

### Backend

The FastAPI backend is not yet scaffolded. See [backend/AGENTS.md](backend/AGENTS.md) for planned conventions.

# Football Scouting Platform — PRD

**Version:** 1.0 — MVP  
**Status:** Draft  
**Target Users:** Coaching staff, Head of Recruitment

---

## 1. Product Overview

A web platform that allows coaching staff and head of recruitment to search for any professional footballer and receive a structured, AI-generated scouting report. The goal is to reduce the time required to produce an initial player assessment — from hours of manual research to seconds — while maintaining the structure and credibility expected of a professional scouting document.

The MVP targets players from the top 5 European leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1). The system uses a Retrieval-Augmented Generation (RAG) pipeline to ground the AI's output in real, verifiable data — preventing hallucination and ensuring every claim in the report is traceable to a source.

---

## 2. Problem Statement

Traditional scouting requires analysts to manually aggregate data from multiple sources — stats platforms, video tools, news archives — before writing a report. This is time-consuming, inconsistent in quality, and difficult to scale.

**Core pain points:**
- Manual aggregation from disparate sources takes 2–4 hours per report
- Report quality varies by analyst — no consistent structure or depth
- Difficult to cover a large longlist quickly; scouting is bottlenecked by human bandwidth
- Generic LLMs (ChatGPT etc.) hallucinate player stats and confabulate career history

---

## 3. Goals & Success Metrics

### MVP Goals
- User can search for any top-5 league player and receive a structured scouting report within 30 seconds
- Report follows the agreed 7-section format with accurate, grounded data
- AI accuracy: zero hallucinated statistics (enforced via RAG + source citations)
- System is usable by a non-technical coaching/recruitment audience

### Key Metrics

| Metric | MVP Target | Future Target |
|--------|-----------|---------------|
| Report generation time | < 30 seconds | < 10 seconds |
| Stat accuracy (vs source data) | 100% — RAG enforced | 100% |
| Player coverage (top 5 leagues) | > 500 players | All professional levels |
| Report sections populated | 6 of 7 (Recommendation deferred) | All 7 sections |

---

## 4. Target Users

**Primary — Head of Recruitment**  
Needs rapid first-pass assessments on longlists of players. Values speed, accuracy, and consistency of format. Not necessarily technical — expects a clean, readable UI.

**Primary — Coaching Staff**  
Wants tactical detail — playing style, positional fit, system compatibility. Cares about the qualitative sections (playing style, strengths/development areas) as much as raw stats.

**Secondary (Future)**  
Player agents, sports journalists, football data analysts, fans wanting deep player intelligence.

---

## 5. MVP Scope

### In Scope
- Player search by name (with autocomplete)
- Disambiguation UI if multiple players match the search query
- AI-generated scouting report in the defined 7-section format
- RAG pipeline pulling from structured stats + news/editorial sources
- Source citations displayed alongside report claims
- Web UI — clean, readable, suitable for non-technical users
- Coverage: top 5 European leagues only

### Out of Scope (Post-MVP)
- Recommendation engine (Sign / Monitor / Pass)
- Lower-league and international player coverage
- PDF export / shareable report links
- User accounts, saved reports, history
- Video integration
- Mobile app

---

## 6. Scouting Report Format

Every AI-generated report must follow this 7-section structure in this exact order.

### Section 1 — Player Information
**Content:** Name, age, date of birth, nationality, position(s), current club, contract expiry, estimated market value. Factual only — no opinion.  
**Source:** Stats API. Do not generate.  
**Notes:** A 22-year-old out of contract is a completely different proposition to a 29-year-old with three years remaining. These details shape how the rest of the report is interpreted.

### Section 2 — Executive Summary
**Content:** 2–3 sentences maximum. States player type, standout quality, and a read on the player. No recommendation in MVP (Recommendation section is deferred).  
**Source:** AI-generated. Summarises sections 3–6.  
**Notes:** This is what someone reads if they only have 30 seconds. Put the most important judgement here, upfront. Most reports bury this — don't.

### Section 3 — Playing Style & Role
**Content:** Describes how the player plays, what system they suit, and their positional role. Must be specific — "progressive ball-carrying centre-back who steps into midfield" is useful. "Good defender" is not.  
**Source:** AI-generated, grounded in retrieved match reports and editorial.  
**Notes:** If writing for a specific club, mention how this player would fit their system. This section bridges the executive summary and the detailed analysis below.

### Section 4 — Key Strengths
**Content:** 3–5 strengths, each backed by evidence from matches or data. Do not make unsupported claims.  
**Source:** AI-generated. Each claim must cite a RAG-retrieved source or stat.  
**Example:** "Won 72% of aerial duels this season and consistently attacks the near post from set pieces" — not "good in the air."

### Section 5 — Areas for Development
**Content:** Honest assessment of 2+ development areas with context. Must be specific and constructive.  
**Source:** AI-generated. Must not be omitted or generic.  
**Example:** "Struggles under high press in wide areas" — not "can improve under pressure."  
**Notes:** This is where credibility lives. A report that is only positive reads as if you haven't watched enough. The most common mistake in reports is skipping this section or being so vague it's meaningless.

### Section 6 — Statistical Profile
**Content:** 4–6 metrics relevant to the player's position, with percentile rankings and comparison context.  
**Source:** Stats API. Rendered as a data table.  
**Example:** "88th percentile for progressive carries among centre-backs in the Championship."  
**Notes:** Don't overload with numbers. Pick metrics that tell the story. Raw numbers without comparison are useless.

### Section 7 — Comparison Players
**Content:** 1–2 players with similar profiles. One aspirational (higher level), one peer comparison.  
**Source:** AI-generated, cross-referenced against stats API data.  
**Notes:** Not "this League One midfielder is the next Modric." Use data-driven comparisons. "Similar profile to [Player X] in terms of progressive passing range and defensive positioning" gives the reader a reference point for the type of player.

### Section 8 — Recommendation *(deferred — post-MVP)*
**Content:** Sign, monitor, or pass. Decisive. Include reasoning: why this player, why now, what's the risk.  
**Notes:** A report without a clear recommendation is just a description. Deferred because the AI confidence without user squad/budget context is too low for MVP.

---

## 7. AI Architecture

### 7.1 RAG Pipeline (Core System)

Instead of asking an LLM to generate a report from memory (which produces hallucinations), we first retrieve relevant factual documents about the player, then ask the LLM to synthesise only from those documents.

**RAG flow:**
1. User searches for player → query sent to data retrieval layer
2. Vector search retrieves relevant chunks (match reports, stats, news) from knowledge base
3. Retrieved chunks injected into the LLM prompt as context
4. LLM generates report sections using only the provided context
5. Each claim in the output is tagged with its source chunk (citations)

### 7.2 Data Sources & Ingestion

| Category | Examples | Used For |
|----------|---------|----------|
| Structured Stats | FBref, Sofascore, Opta (via API) | Statistical Profile, Key Strengths, Player Info |
| Unstructured Text | Match reports, press conferences, editorial analysis | Playing Style, Strengths, Development Areas |
| Transfer Data | Transfermarkt (scrape/API) | Player Info (value, contract expiry) |
| Comparative Data | League percentile tables | Statistical Profile (percentile rankings) |

### 7.3 Vector Database

Ingested text documents are chunked, embedded, and stored in a vector database. At query time, the player search is embedded and nearest matching chunks are retrieved via semantic search.

**Key concepts:**
- **Embeddings:** numerical representations of text that capture semantic meaning
- **Chunking strategy:** how documents are split — chunk size affects retrieval quality
- **Cosine similarity:** how vector distance is used to rank retrieved chunks
- **Recommended tools:** pgvector (Postgres — simplest for MVP), Pinecone, or Weaviate

### 7.4 LLM Layer

The LLM receives retrieved context + a structured prompt and generates each section of the report. Prompt engineering is critical — it must enforce report format, tone, and source-grounding rules.

**Approach:**
- Use Claude API (Anthropic) as the generation model
- Use structured output (JSON mode) to enforce section-by-section generation
- Each section is a separate LLM call with its own context and instructions
- System prompt enforces: *"Only use facts from the provided context. If a fact is not in context, do not include it."*
- Citations: instruct model to tag each claim with `[source_id]` from the retrieved chunks

### 7.5 Additional AI Techniques

| Technique | What it does | Value for this project |
|-----------|-------------|----------------------|
| Structured Output / Function Calling | Forces LLM to respond in a defined JSON schema | Enforces report section format; easier to render in UI |
| Prompt Chaining | Breaking complex tasks into sequential LLM calls | Generate each report section independently for better quality |
| Re-ranking | After vector retrieval, a second model re-ranks chunks by relevance | Improves retrieval quality; reduces noise passed to LLM |
| Guardrails / Output Validation | Post-generation checks that verify claims are grounded in sources | Catches hallucinations before they reach the user |
| Hybrid Search | Combines vector search (semantic) with keyword search (BM25) | Better recall — some player stats match better by exact keyword |
| Agentic Search | LLM decides what to search for rather than a fixed pipeline | Future: LLM queries multiple sources autonomously to fill gaps |

---

## 8. Tech Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Frontend | Next.js (React) | Simple search UI; SSR for fast initial load |
| Backend / API | Python (FastAPI) | Best ecosystem for AI/ML libraries |
| LLM | Claude API (Anthropic) | Strong instruction following; structured output |
| Embeddings | OpenAI text-embedding-3-small | High quality, cheap, widely documented |
| Vector DB | pgvector (Postgres) | Simplest MVP setup; no extra infrastructure |
| Stats Data | FBref / Sofascore API | Comprehensive top-league coverage |
| Orchestration | LangChain or LlamaIndex | RAG pipeline frameworks; great for learning |
| Hosting | Railway or Render | Low-friction deployment for side projects |

---

## 9. Phased Roadmap

### Phase 1 — MVP (Weeks 1–8)
- [ ] Player search UI with autocomplete
- [ ] Stats API integration (player info + statistical profile)
- [ ] Data ingestion pipeline — crawl and embed match reports for top-league players
- [ ] RAG pipeline: vector search → context assembly → LLM generation
- [ ] Report rendering in structured 6-section format with source citations
- [ ] Basic deployment (web-accessible URL)

### Phase 2 — Quality & Coverage (Weeks 9–16)
- [ ] Re-ranking layer to improve retrieval quality
- [ ] Output validation / guardrails to catch hallucinations
- [ ] Hybrid search (semantic + keyword)
- [ ] Expand to Championship, Eredivisie, and other major second tiers
- [ ] PDF export and shareable report links

### Phase 3 — Intelligence Layer
- [ ] Recommendation engine (Sign / Monitor / Pass) — requires user-context input (formation, budget, squad)
- [ ] Agentic pipeline: LLM autonomously queries sources to fill coverage gaps
- [ ] User accounts, saved reports, comparison views
- [ ] Video clip integration (Wyscout / Hudl API)

---

## 10. Open Questions

- **Data licensing:** Can FBref / Sofascore data be used commercially, or only for personal projects?
- **Refresh cadence:** How often is the knowledge base re-indexed? Daily? After each matchday?
- **Disambiguation:** How do we handle players with the same name (e.g. two players called "Luis Garcia")?
- **Staleness:** How do we handle players who have moved clubs since the last ingestion?
- **Report tone:** Should the AI write in first person ("I assess...") or third person ("The player demonstrates...")?

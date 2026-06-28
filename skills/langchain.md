# LangChain Skill

Guidance for using LangChain as the RAG pipeline orchestration layer.

## When to use

- Wiring retrieval chains, prompt templates, or LLM calls
- Implementing per-section report generation
- Structuring LangChain components for testability

## Stack

- LangChain (Python)
- Claude API (Anthropic) as the generation model
- OpenAI embeddings (`text-embedding-3-small`)
- pgvector as the vector store backend

## Architecture patterns

### Prompt chaining (required)

Generate each report section independently via a separate LLM call. Do not use a single monolithic prompt for the entire report.

```
retrieve_context(player_id)
  → generate_executive_summary(context)
  → generate_playing_style(context)
  → generate_strengths(context)
  → generate_development_areas(context)
  → generate_comparisons(context, stats_data)
assemble_report(sections, api_data)
```

Benefits: better quality per section, easier debugging, independent retry per section.

### Structured output

Use JSON mode / structured output to enforce section schemas:

```python
class StrengthItem(BaseModel):
    text: str
    source_ids: list[str]

class StrengthsSection(BaseModel):
    strengths: list[StrengthItem]  # 3–5 items
```

Each section has its own Pydantic schema matching [scouting-domain.md](scouting-domain.md) requirements.

### System prompt template

Every section prompt must include:

```
You are a professional football scout writing a scouting report.

RULES:
- Only use facts from the provided context.
- If a fact is not in the context, do not include it.
- Tag every claim with [source_id] from the provided context.
- Write in third person.
- Be specific and evidence-backed. No generic statements.
```

Section-specific instructions are appended (e.g. "Write 2–3 sentences maximum" for executive summary).

## Retrieval chain wiring

```
1. EmbedQuery(player_name + club + position)
2. VectorStoreRetriever(pgvector, top_k=15)
3. FormatDocs(docs) → context string with [source_id] tags
4. SectionPromptTemplate(system + section_instructions + context)
5. ChatAnthropic(model) → structured JSON output
```

### Per-section context filtering

Not all retrieved chunks are relevant to every section. Filter or re-rank:

| Section | Prefer chunks from |
|---------|-------------------|
| Playing Style | Match reports, tactical analysis |
| Strengths | Match reports, stats commentary |
| Development Areas | Match reports, critical analysis |
| Comparisons | Stats data + editorial comparisons |

Start simple (same retrieval for all sections), optimise later with re-ranking.

## LangChain component layout

```
backend/app/services/
├── chains/
│   ├── retrieval.py      # Embed + retrieve + format
│   ├── executive_summary.py
│   ├── playing_style.py
│   ├── strengths.py
│   ├── development.py
│   └── comparisons.py
├── prompts/
│   ├── system.py         # Shared system prompt
│   └── sections.py       # Per-section instructions
└── report.py             # Orchestrates all chains
```

## Testing

- Keep chains testable: inject mock retrievers and LLMs
- Test each section chain independently with fixture context
- Validate structured output against Pydantic schemas
- Test citation validation: reject output with unknown `source_ids`

## Do not

- Use a single LLM call for the entire report
- Let the LLM generate stats or player info (those come from the API)
- Skip structured output — free-form prose is harder to validate and render
- Hardcode player data in prompts

# RAG Pipeline Skill

Guidance for the Retrieval-Augmented Generation pipeline that grounds report content in real data.

## When to use

- Implementing document ingestion, embedding, or vector search
- Assembling context for LLM report generation
- Designing chunking strategies or citation tracking

## Core principle

Instead of asking an LLM to generate a report from memory (which produces hallucinations), first retrieve relevant factual documents about the player, then ask the LLM to synthesise only from those documents.

**Hard rule:** *"Only use facts from the provided context. If a fact is not in context, do not include it."*

## RAG flow

```
1. User searches for player
2. Query sent to data retrieval layer
3. Vector search retrieves relevant chunks (match reports, stats, news)
4. Retrieved chunks injected into LLM prompt as context
5. LLM generates report sections using only the provided context
6. Each claim tagged with its source chunk ID (citations)
```

## Components

### Embeddings
- Model: OpenAI `text-embedding-3-small`
- Embed both documents (at ingestion) and queries (at retrieval)
- Store embedding vectors in pgvector (Postgres extension)

### Vector database
- **MVP:** pgvector on Postgres — simplest setup, no extra infrastructure
- Alternatives (post-MVP): Pinecone, Weaviate

### Chunking strategy
- Split ingested documents into chunks before embedding
- Chunk size affects retrieval quality — tune based on source type:
  - Match reports: ~500–1000 tokens per chunk
  - News/editorial: ~300–500 tokens per chunk
  - Stats summaries: smaller chunks or structured data (not embedded)
- Preserve metadata: `player_id`, `source_type`, `source_url`, `date`

### Retrieval
- Embed the player query (name + context like club/position)
- Nearest-neighbour search via cosine similarity
- Retrieve top-k chunks (start with k=10–20, tune per section)
- Budget context window: fit retrieved chunks within model limits

### Context assembly
- Format retrieved chunks with source IDs for citation:
  ```
  [source_abc123] "Player completed 8 progressive carries against Arsenal..."
  [source_def456] "Described as a 'modern sweeper-keeper' in match analysis..."
  ```
- Pass different context subsets to different section prompts (e.g. stats-heavy chunks for strengths, tactical chunks for playing style)

### Citations
- Each retrieved chunk gets a unique `source_id`
- Instruct the LLM to tag claims with `[source_id]`
- Post-generation: validate that every cited `source_id` exists in the retrieved set

## Data sources for retrieval

| Category | Examples | Used for |
|----------|---------|----------|
| Structured stats | FBref, Sofascore, Opta | Statistical Profile, Key Strengths (via stats, not RAG) |
| Unstructured text | Match reports, press conferences, editorial | Playing Style, Strengths, Development Areas |
| Transfer data | Transfermarkt | Player Info (value, contract — via API, not RAG) |
| Comparative data | League percentile tables | Statistical Profile (via API, not RAG) |

Only unstructured text goes through the RAG pipeline. Structured stats are served directly from the stats API.

## Phase 2 enhancements (document only — not MVP)

| Technique | Purpose |
|-----------|---------|
| Re-ranking | Second model re-ranks retrieved chunks by relevance |
| Hybrid search | Combine vector search (semantic) with keyword search (BM25) |
| Output validation | Post-generation checks that claims are grounded in sources |
| Agentic search | LLM autonomously queries sources to fill gaps |

## Ingestion pipeline

1. Crawl/fetch documents for top-league players
2. Chunk documents with metadata
3. Embed chunks via OpenAI API
4. Store in pgvector with `player_id`, `source_type`, `source_url`, `date`
5. Re-index on a defined cadence (open question — daily or post-matchday)

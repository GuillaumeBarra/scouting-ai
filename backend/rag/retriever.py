"""Vector retrieval for RAG report generation."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TypedDict

import psycopg
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from pgvector.psycopg import register_vector

EMBEDDING_MODEL = "text-embedding-3-small"
TOP_K = 5


class RetrievedChunk(TypedDict):
    content: str
    source: str
    similarity_score: float


def _load_environment() -> tuple[str, str]:
    backend_dir = Path(__file__).resolve().parents[1]
    project_root = backend_dir.parent
    load_dotenv(backend_dir / ".env")
    load_dotenv(project_root / ".env")

    database_url = os.getenv("DATABASE_URL")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set")
    if not openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return database_url, openai_api_key


def _embed_query(section_query: str) -> list[float]:
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    return embeddings.embed_query(section_query)


def retrieve_chunks(
    player_name: str,
    section_query: str,
    *,
    top_k: int = TOP_K,
    source_filter: list[str] | None = None,
    database_url: str | None = None,
) -> list[RetrievedChunk]:
    """Retrieve the most similar document chunks for a player and section query."""
    if database_url is None:
        database_url, _ = _load_environment()

    query_embedding = _embed_query(section_query)

    where_clauses = ["LOWER(metadata ->> 'player_name') = LOWER(%s)"]
    params: list[object] = [query_embedding, player_name.strip()]

    if source_filter:
        where_clauses.append("metadata ->> 'source_filename' = ANY(%s)")
        params.append(source_filter)

    params.extend([query_embedding, top_k])
    where_sql = " AND ".join(where_clauses)

    with psycopg.connect(database_url) as conn:
        register_vector(conn)
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT
                    content,
                    metadata,
                    1 - (embedding <=> %s::vector) AS similarity_score
                FROM documents
                WHERE {where_sql}
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                params,
            )
            rows = cur.fetchall()

    results: list[RetrievedChunk] = []
    for content, metadata, similarity_score in rows:
        if isinstance(metadata, str):
            metadata = json.loads(metadata)
        source = metadata.get("source_filename", "unknown")
        results.append(
            {
                "content": content,
                "source": source,
                "similarity_score": float(similarity_score),
            }
        )
    return results


def _print_results(chunks: list[RetrievedChunk]) -> None:
    for index, chunk in enumerate(chunks, start=1):
        print(f"\n--- Result {index} (score={chunk['similarity_score']:.4f}) ---")
        print(f"Source: {chunk['source']}")
        print(chunk["content"])


if __name__ == "__main__":
    player = "Mbappe"
    query = "playing style and positional role"
    source_filter = ["mbappe-match-reports.txt"]
    print(f"Retrieving chunks for {player!r} with query: {query!r}")
    print(f"Source filter: {source_filter}")
    retrieved = retrieve_chunks(player, query, source_filter=source_filter)
    print(f"\nFound {len(retrieved)} chunks")
    _print_results(retrieved)

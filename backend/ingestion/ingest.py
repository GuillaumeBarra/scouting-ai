#!/usr/bin/env python3
"""Ingest raw text files into pgvector for RAG retrieval."""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pgvector.psycopg import register_vector

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536
CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def load_environment() -> tuple[str, Path]:
    backend_dir = Path(__file__).resolve().parents[1]
    project_root = backend_dir.parent
    load_dotenv(backend_dir / ".env")
    load_dotenv(project_root / ".env")

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        logger.error("DATABASE_URL is not set")
        sys.exit(1)

    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY is not set")
        sys.exit(1)

    default_raw_data_dir = project_root / "data" / "raw"
    raw_data_dir = Path(os.getenv("RAW_DATA_DIR", str(default_raw_data_dir)))
    return database_url, raw_data_dir


def player_name_from_filename(filename: str) -> str:
    """Derive player name from filenames like mbappe-match-reports.txt."""
    slug = filename.removesuffix(".txt").split("-", maxsplit=1)[0]
    return slug.replace("_", " ").title()


def build_text_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        model_name="gpt-4",
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""],
    )


def ensure_documents_table(conn: psycopg.Connection) -> None:
    schema_path = Path(__file__).with_name("schema.sql")
    conn.execute(schema_path.read_text(encoding="utf-8"))
    conn.commit()


def ingest_file(
    file_path: Path,
    splitter: RecursiveCharacterTextSplitter,
    embeddings: OpenAIEmbeddings,
    conn: psycopg.Connection,
) -> int:
    text = file_path.read_text(encoding="utf-8")
    chunks = splitter.split_text(text)
    if not chunks:
        logger.warning("No chunks created for %s", file_path.name)
        return 0

    source_filename = file_path.name
    player_name = player_name_from_filename(source_filename)
    vectors = embeddings.embed_documents(chunks)

    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM documents WHERE metadata ->> 'source_filename' = %s",
            (source_filename,),
        )
        for chunk_index, (content, embedding) in enumerate(zip(chunks, vectors)):
            metadata = {
                "source_filename": source_filename,
                "chunk_index": chunk_index,
                "player_name": player_name,
            }
            cur.execute(
                """
                INSERT INTO documents (content, embedding, metadata)
                VALUES (%s, %s, %s::jsonb)
                """,
                (content, embedding, json.dumps(metadata)),
            )

    conn.commit()
    return len(chunks)


def main() -> None:
    database_url, raw_data_dir = load_environment()

    if not raw_data_dir.is_dir():
        logger.error("Raw data directory does not exist: %s", raw_data_dir)
        sys.exit(1)

    txt_files = sorted(raw_data_dir.glob("*.txt"))
    if not txt_files:
        logger.warning("No .txt files found in %s", raw_data_dir)
        return

    splitter = build_text_splitter()
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)

    total_chunks = 0
    with psycopg.connect(database_url) as conn:
        register_vector(conn)
        ensure_documents_table(conn)

        for file_path in txt_files:
            chunk_count = ingest_file(file_path, splitter, embeddings, conn)
            total_chunks += chunk_count
            logger.info("Created %d chunks from %s", chunk_count, file_path.name)

    logger.info(
        "Ingestion complete: %d files, %d total chunks",
        len(txt_files),
        total_chunks,
    )


if __name__ == "__main__":
    main()

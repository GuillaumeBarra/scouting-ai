"""Generate scouting report sections via RAG + OpenAI."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI

from rag.retriever import RetrievedChunk, retrieve_chunks

PLAYING_STYLE_QUERY = "playing style positional role tactical system"
MODEL = "gpt-4o"
TOP_K = 5

SYSTEM_PROMPT = """You are a professional football scout writing a scouting report. 
You must only use facts from the provided context documents. 
If a fact is not present in the context, do not include it. 
Be specific and tactical — avoid generic descriptions.
Write in third person. Do not use the word 'showcases'.
Do not reference raw statistics like shot counts or appearance numbers in this section. Focus on tactical description, movement, positioning, and style only. Every claim must be grounded in the provided context."""


class SectionResult(TypedDict):
    section: str
    content: str
    sources: list[str]


def _load_environment() -> str:
    backend_dir = Path(__file__).resolve().parents[1]
    project_root = backend_dir.parent
    load_dotenv(backend_dir / ".env")
    load_dotenv(project_root / ".env")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return api_key


def _format_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for chunk in chunks:
        parts.append(f"[{chunk['source']}]\n{chunk['content']}")
    return "\n\n".join(parts)


def generate_playing_style(player_name: str) -> SectionResult:
    """Generate Section 3 (Playing Style & Role) for a player."""
    chunks = retrieve_chunks(
        player_name,
        PLAYING_STYLE_QUERY,
        top_k=TOP_K,
        source_filter=["mbappe-match-reports.txt"],
    )

    if not chunks:
        return {
            "section": "playing_style",
            "content": "",
            "sources": [],
        }

    context = _format_context(chunks)
    sources = sorted({chunk["source"] for chunk in chunks})

    client = OpenAI(api_key=_load_environment())

    user_message = f"""Write Section 3 (Playing Style & Role) of a scouting report for {player_name}.

Use only the following context documents:

{context}

Write 1–2 paragraphs describing how the player plays, what system they suit, and their positional role."""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )

    content = response.choices[0].message.content or ""

    return {
        "section": "playing_style",
        "content": content,
        "sources": sources,
    }


if __name__ == "__main__":
    import json

    player = "Mbappe"
    result = generate_playing_style(player)
    print(json.dumps(result, indent=2))

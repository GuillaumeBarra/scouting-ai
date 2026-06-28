"""Generate scouting report sections via RAG + OpenAI."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import NotRequired, TypedDict

from dotenv import load_dotenv
from openai import OpenAI

from rag.retriever import RetrievedChunk, retrieve_chunks

MODEL = "gpt-4o"
TOP_K = 5

GLOBAL_SYSTEM_PROMPT = """You are a professional football scout writing a scouting report.
Only use facts explicitly stated in the provided context.
If a fact is not in the context, omit it entirely — do not infer or invent.
Write in third person, present tense.
Do not use the words: showcases, demonstrates, undeniably, talent, world-class."""


class SectionConfig(TypedDict):
    query: str
    source_filter: list[str]
    system_addition: str
    user_instruction: str


class SectionResult(TypedDict):
    section: str
    content: str
    sources: list[str]
    error: NotRequired[str]


class ReportResult(TypedDict):
    player_name: str
    sections: list[SectionResult]


SECTION_CONFIGS: dict[str, SectionConfig] = {
    "player_info": {
        "query": "name age nationality position current club contract market value",
        "source_filter": [
            "mbappe-transfermarkt-valuations.txt",
            "mbappe-fbref-stats.txt",
        ],
        "system_addition": (
            "Return factual information only. No opinion or analysis. "
            "Extract: full name, age, date of birth, nationality, position(s), "
            "current club, contract expiry, estimated market value. "
            "If a field is not in the context, write 'Not available'."
        ),
        "user_instruction": (
            "Write Section 1 (Player Information) for {player_name}. "
            "Present the extracted fields as a clean list."
        ),
    },
    "playing_style": {
        "query": "playing style positional role tactical system",
        "source_filter": ["mbappe-match-reports.txt"],
        "system_addition": (
            "Do not reference raw statistics like shot counts or appearance numbers "
            "in this section. Focus on tactical description, movement, positioning, "
            "and style only. Every claim must be grounded in the provided context."
        ),
        "user_instruction": (
            "Write Section 3 (Playing Style & Role) for {player_name}. "
            "Write 1–2 paragraphs describing how the player plays, what system "
            "they suit, and their positional role."
        ),
    },
    "key_strengths": {
        "query": "strengths goals finishing dribbling pace clinical decisive moments",
        "source_filter": ["mbappe-match-reports.txt"],
        "system_addition": (
            "List exactly 3-5 strengths. Each strength must be a short bold heading "
            "followed by one sentence of evidence referencing a specific match or "
            "moment from the context. Do not make unsupported claims."
        ),
        "user_instruction": (
            "Write Section 4 (Key Strengths) for {player_name}."
        ),
    },
    "areas_for_development": {
        "query": "weakness struggle inconsistency slow start adaptation criticism",
        "source_filter": ["mbappe-match-reports.txt"],
        "system_addition": (
            "List 2-3 development areas framed constructively. Be honest — do not "
            "skip this section or make it generic. If the context only shows positive "
            "performances, note what situations or opponents exposed limitations. "
            "Frame as 'Areas for Development' not weaknesses."
        ),
        "user_instruction": (
            "Write Section 5 (Areas for Development) for {player_name}."
        ),
    },
    "statistical_profile": {
        "query": "goals assists progressive carries shots statistics 2024 2025",
        "source_filter": ["mbappe-fbref-stats.txt"],
        "system_addition": (
            "Select 4-6 key metrics relevant to a forward. Present as a clean list "
            "with the metric name, value, and season context. Only use the most "
            "recent season's data. Do not invent percentile rankings — only include "
            "percentiles if they are explicitly stated in the context."
        ),
        "user_instruction": (
            "Write Section 6 (Statistical Profile) for {player_name}."
        ),
    },
    "comparison_players": {
        "query": "similar player comparison style profile",
        "source_filter": ["mbappe-match-reports.txt", "mbappe-fbref-stats.txt"],
        "system_addition": (
            "Suggest 1-2 comparison players — one aspirational (higher level or "
            "legendary), one peer. Base comparisons on playing style described in "
            "the context, not general football knowledge. Keep it brief — one "
            "sentence per comparison explaining the similarity."
        ),
        "user_instruction": (
            "Write Section 7 (Comparison Players) for {player_name}."
        ),
    },
}

EXECUTIVE_SUMMARY_SYSTEM_ADDITION = (
    "Write 2-3 sentences maximum. State the player type, their standout quality, "
    "and a brief overall read on the player. No recommendation. No statistics."
)


def _load_environment() -> str:
    backend_dir = Path(__file__).resolve().parents[1]
    project_root = backend_dir.parent
    load_dotenv(backend_dir / ".env")
    load_dotenv(project_root / ".env")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return api_key


def _get_client() -> OpenAI:
    return OpenAI(api_key=_load_environment())


def _format_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for chunk in chunks:
        parts.append(f"[{chunk['source']}]\n{chunk['content']}")
    return "\n\n".join(parts)


def _build_system_prompt(section_addition: str) -> str:
    return f"{GLOBAL_SYSTEM_PROMPT}\n{section_addition}"


def _call_llm(client: OpenAI, system_prompt: str, user_message: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content or ""


def _generate_section(
    section_key: str,
    player_name: str,
    client: OpenAI,
) -> SectionResult:
    config = SECTION_CONFIGS[section_key]
    chunks = retrieve_chunks(
        player_name,
        config["query"],
        top_k=TOP_K,
        source_filter=config["source_filter"],
    )

    if not chunks:
        return {"section": section_key, "content": "", "sources": []}

    context = _format_context(chunks)
    sources = sorted({chunk["source"] for chunk in chunks})
    system_prompt = _build_system_prompt(config["system_addition"])
    user_message = (
        f"{config['user_instruction'].format(player_name=player_name)}\n\n"
        f"Use only the following context documents:\n\n{context}"
    )

    content = _call_llm(client, system_prompt, user_message)
    return {"section": section_key, "content": content, "sources": sources}


def _generate_executive_summary(
    player_name: str,
    playing_style: SectionResult,
    key_strengths: SectionResult,
    areas_for_development: SectionResult,
    client: OpenAI,
) -> SectionResult:
    context = (
        f"Playing Style & Role:\n{playing_style['content']}\n\n"
        f"Key Strengths:\n{key_strengths['content']}\n\n"
        f"Areas for Development:\n{areas_for_development['content']}"
    )
    system_prompt = _build_system_prompt(EXECUTIVE_SUMMARY_SYSTEM_ADDITION)
    user_message = (
        f"Write Section 2 (Executive Summary) for {player_name}.\n\n"
        f"Base your summary only on the following completed report sections:\n\n"
        f"{context}"
    )

    content = _call_llm(client, system_prompt, user_message)
    return {"section": "executive_summary", "content": content, "sources": []}


def generate_playing_style(player_name: str) -> SectionResult:
    """Generate Section 3 (Playing Style & Role) for a player."""
    return _generate_section("playing_style", player_name, _get_client())


def _safe_generate_section(
    section_key: str,
    player_name: str,
    client: OpenAI,
) -> SectionResult:
    try:
        return _generate_section(section_key, player_name, client)
    except Exception as exc:
        return {
            "section": section_key,
            "content": "",
            "sources": [],
            "error": str(exc),
        }


def _safe_generate_executive_summary(
    player_name: str,
    playing_style: SectionResult,
    key_strengths: SectionResult,
    areas_for_development: SectionResult,
    client: OpenAI,
) -> SectionResult:
    try:
        return _generate_executive_summary(
            player_name,
            playing_style,
            key_strengths,
            areas_for_development,
            client,
        )
    except Exception as exc:
        return {
            "section": "executive_summary",
            "content": "",
            "sources": [],
            "error": str(exc),
        }


def generate_report(player_name: str) -> ReportResult:
    """Generate a complete MVP scouting report for a player."""
    client = _get_client()

    player_info = _safe_generate_section("player_info", player_name, client)
    playing_style = _safe_generate_section("playing_style", player_name, client)
    key_strengths = _safe_generate_section("key_strengths", player_name, client)
    areas_for_development = _safe_generate_section(
        "areas_for_development", player_name, client
    )
    statistical_profile = _safe_generate_section(
        "statistical_profile", player_name, client
    )
    comparison_players = _safe_generate_section(
        "comparison_players", player_name, client
    )
    executive_summary = _safe_generate_executive_summary(
        player_name,
        playing_style,
        key_strengths,
        areas_for_development,
        client,
    )

    return {
        "player_name": player_name,
        "sections": [
            player_info,
            executive_summary,
            playing_style,
            key_strengths,
            areas_for_development,
            statistical_profile,
            comparison_players,
        ],
    }


def run_report() -> None:
    report = generate_report("Mbappe")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_report()

# Scouting Domain — Report Format Rules

Canonical rules for AI-generated scouting reports. Every report must follow this structure.

## When to use

- Generating, validating, or rendering scouting report content
- Writing prompts for report sections
- Designing report UI components or API schemas

## Mandatory section order

Reports contain 6 active sections in this exact order. Section 7 (Recommendation) is deferred post-MVP.

1. Player Information
2. Executive Summary
3. Playing Style & Role
4. Key Strengths
5. Areas for Development
6. Statistical Profile
7. Comparison Players
8. Recommendation *(deferred — post-MVP)*

## Global rules

- **Tone:** Third person ("The player demonstrates…"). Do not use first person ("I assess…").
- **Grounding:** Every AI-generated claim must cite a RAG-retrieved source or stat. If a fact is not in context, omit it.
- **No generic filler:** Specific and evidence-backed statements only.
- **MVP target:** 6 of 7 sections populated (Recommendation deferred).

---

## Section 1 — Player Information

**Source:** Stats API. Do not generate.

**Content:** Name, age, date of birth, nationality, position(s), current club, contract expiry, estimated market value. Factual only — no opinion.

**Why it matters:** A 22-year-old out of contract is a completely different proposition to a 29-year-old with three years remaining. These details shape how the rest of the report is interpreted.

---

## Section 2 — Executive Summary

**Source:** AI-generated. Summarises sections 3–6.

**Content:** 2–3 sentences maximum. States player type, standout quality, and a read on the player. No recommendation in MVP.

**Why it matters:** This is what someone reads if they only have 30 seconds. Put the most important judgement here, upfront.

---

## Section 3 — Playing Style & Role

**Source:** AI-generated, grounded in retrieved match reports and editorial.

**Content:** Describes how the player plays, what system they suit, and their positional role. Must be specific.

- Good: "Progressive ball-carrying centre-back who steps into midfield"
- Bad: "Good defender"

**Notes:** If writing for a specific club, mention how this player would fit their system. This section bridges the executive summary and the detailed analysis below.

---

## Section 4 — Key Strengths

**Source:** AI-generated. Each claim must cite a RAG-retrieved source or stat.

**Content:** 3–5 strengths, each backed by evidence from matches or data. Do not make unsupported claims.

- Good: "Won 72% of aerial duels this season and consistently attacks the near post from set pieces"
- Bad: "Good in the air"

---

## Section 5 — Areas for Development

**Source:** AI-generated. Must not be omitted or generic.

**Content:** Honest assessment of 2+ development areas with context. Must be specific and constructive.

- Good: "Struggles under high press in wide areas"
- Bad: "Can improve under pressure"

**Why it matters:** This is where credibility lives. A report that is only positive reads as if you haven't watched enough. The most common mistake is skipping this section or being so vague it's meaningless.

---

## Section 6 — Statistical Profile

**Source:** Stats API. Rendered as a data table. Do not generate.

**Content:** 4–6 metrics relevant to the player's position, with percentile rankings and comparison context.

- Good: "88th percentile for progressive carries among centre-backs in the Championship"
- Bad: Raw numbers without comparison context

**Notes:** Don't overload with numbers. Pick metrics that tell the story.

---

## Section 7 — Comparison Players

**Source:** AI-generated, cross-referenced against stats API data.

**Content:** 1–2 players with similar profiles:
- One aspirational (higher level)
- One peer comparison

- Good: "Similar profile to [Player X] in terms of progressive passing range and defensive positioning"
- Bad: "This League One midfielder is the next Modrić"

Use data-driven comparisons that give the reader a reference point for the type of player.

---

## Section 8 — Recommendation *(deferred — post-MVP)*

**Content:** Sign, monitor, or pass. Decisive. Include reasoning: why this player, why now, what's the risk.

Deferred because AI confidence without user squad/budget context is too low for MVP.

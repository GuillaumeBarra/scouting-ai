# Football Data Skill

Guidance for football data sources, league coverage, and player identity resolution.

## When to use

- Integrating stats APIs or scraping data sources
- Handling player search and disambiguation
- Selecting metrics for the Statistical Profile section
- Designing the data ingestion pipeline

## MVP league coverage

Top 5 European leagues only:

| League | Country |
|--------|---------|
| Premier League | England |
| La Liga | Spain |
| Bundesliga | Germany |
| Serie A | Italy |
| Ligue 1 | France |

Post-MVP: Championship, Eredivisie, and other second tiers.

**MVP target:** > 500 players across these leagues.

## Data sources

| Category | Source | Used for | Integration |
|----------|--------|----------|-------------|
| Structured stats | FBref, Sofascore, Opta (via API) | Player Info, Statistical Profile, Key Strengths evidence | API |
| Unstructured text | Match reports, press conferences, editorial analysis | Playing Style, Strengths, Development Areas | Crawl → embed → pgvector |
| Transfer data | Transfermarkt (scrape/API) | Player Info (market value, contract expiry) | Scrape or API |
| Comparative data | League percentile tables | Statistical Profile (percentile rankings) | Derived from stats API |

## Player disambiguation

Common problem: multiple players share the same name (e.g. two players called "Luis Garcia").

**Strategy:**
1. Search returns all matching players with distinguishing metadata
2. Frontend shows disambiguation UI with: name, club, league, position, age
3. User selects the correct player
4. All subsequent queries use the unique `player_id`

**Backend requirements:**
- `player_id` is the canonical identifier across all systems (stats API, vector DB, report cache)
- Search endpoint returns enough metadata for disambiguation without a second API call
- Store mapping between external API IDs and internal `player_id`

## Statistical Profile — metric selection

Pick 4–6 position-relevant metrics with percentile rankings:

| Position | Example metrics |
|----------|----------------|
| Centre-back | Aerial duel %, progressive carries, pass completion under pressure, interceptions |
| Midfielder | Progressive passes, pass completion, tackles, carries into final third |
| Winger | Successful dribbles, crosses, key passes, goals + assists |
| Striker | Goals, xG, shots on target %, aerial duels won, link-up passes |

Always include percentile context: "88th percentile for progressive carries among centre-backs in the Premier League."

Raw numbers without comparison are useless.

## Data freshness

Open questions (document as constraints, not blockers):

| Question | Default assumption |
|----------|-------------------|
| Refresh cadence | Re-index after each matchday for active leagues |
| Staleness | Display "last updated" on reports; flag if player changed clubs since last ingestion |
| Data licensing | Personal project use; verify commercial licensing before production deployment |

## Ingestion pipeline

```
1. Fetch player roster from stats API (top 5 leagues)
2. For each player:
   a. Store structured stats in Postgres
   b. Fetch/crawl unstructured sources (match reports, news)
   c. Chunk and embed unstructured text → pgvector
3. Build percentile tables from league-wide stats
4. Schedule re-ingestion post-matchday
```

## API integration notes

- Abstract stats API behind a service layer (`services/stats.py`) so the source can be swapped
- Cache frequently accessed player data to reduce API calls
- Rate-limit external API requests
- Handle API downtime gracefully — return partial reports or clear error messages

## Do not

- Expand beyond top 5 leagues in MVP
- Invent stats when the API doesn't have data for a player
- Mix up players with the same name — always resolve via `player_id`
- Store raw API responses without normalising to internal schemas

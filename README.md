# World Headlines

A self-hosted world-news aggregator with an interactive map filter.

Pulls RSS from 50+ major publishers (BBC, NYT, WSJ, FT, The Economist, Al
Jazeera, NHK World, CGTN, DW, Le Monde, El País, SCMP, Korea Herald, …),
classifies each headline by region, topic, sector, religion and political
lean, and serves a single-page UI that lets you slice the feed by outlet
origin, mentioned country, language, continent, or any combination. Ships
as one Python process plus a SQLite file — no containers, no database
server.

---

## Quick start

```bash
# Windows
run.bat

# macOS / Linux
./run.sh
```

Then open <http://127.0.0.1:8000>.

The first launch creates a virtual environment, installs dependencies and
pulls every feed before the UI has content — allow about a minute. Later
launches start in seconds.

### Manual launch

```bash
python -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

---

## Configuration

Copy `.env.example` to `.env` and fill in only the keys you want. All
fields are optional — the aggregator works offline of every external
service.

| Key | Purpose |
| --- | --- |
| `ANTHROPIC_API_KEY` | Enables Claude-based classification for headlines the keyword rules could not tag. |
| `ANTHROPIC_MODEL` | Claude model name. Default `claude-haiku-4-5-20251001`. |
| `NEWSAPI_KEY` | Enables NewsAPI.org gap-fill for outlets with weak RSS (Barron's, Reuters, Bloomberg). |
| `REFRESH_MINUTES` | Refetch interval. Default `30`. |
| `PRUNE_DAYS` | Headlines older than this are deleted on each refresh. Default `30`. |
| `LOG_LEVEL` | `DEBUG` / `INFO` / `WARNING` / `ERROR`. |

---

## How it works

```
  RSS feeds (95 URLs)          SQLite (WAL)            FastAPI + static SPA
  ──────────────────           ────────────            ────────────────────
     fetcher.py       ─►        headlines.db    ─►         main.py
     classifier.py                                         frontend/
```

- `backend/sources.py` — curated outlet list with RSS URLs, country of
  origin, language, political-lean metadata.
- `backend/fetcher.py` — async RSS fetcher with optional NewsAPI gap-fill.
- `backend/classifier.py` — rule-based tagger for region, topic, sector,
  religion, with optional LLM fallback.
- `backend/db.py` — SQLite in WAL mode, URL-deduplicated.
- `backend/main.py` — FastAPI endpoints plus the background refresh loop.
- `frontend/` — vanilla HTML / CSS / ES modules with a D3 + TopoJSON
  world map, served as static files. UI languages: English, 한국어,
  简体中文, 廣東話, 日本語.

---

## HTTP endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/headlines` | Filtered list of headlines. |
| `GET` | `/api/filters` | Distinct values for dropdowns. |
| `GET` | `/api/stats` | Item counts and last-refresh diagnostics. |
| `POST` | `/api/refresh` | Trigger an immediate refetch. |
| `GET` | `/` | The SPA. |

Query parameters accepted by `/api/headlines`: `outlet`, `country`
(mentioned), `outlet_country` (origin), `language`, `region`, `topic`,
`sector`, `religion`, `political_lean`, `q` (title search), `sort`
(`published_at` / `fetched_at` / `outlet_name`), `order` (`asc` / `desc`),
`limit` (1–500, default 100), `offset`. Multi-value filters are passed as
CSV.

---

## Adding an outlet

Add an `Outlet(...)` entry to `backend/sources.py` with its RSS URL(s),
country of origin, language and (optionally) political-lean tag. The
next refresh cycle picks it up automatically. If an existing outlet
stops returning results, its feed URL has probably changed — check the
publisher's RSS index page.

---

## Deployment

A single-process FastAPI app with a SQLite file deploys unchanged to:

- **Fly.io** — `fly launch`, then mount a volume at `/app/backend` so
  `headlines.db` survives redeploys.
- **Render / Railway** — start command `python -m uvicorn backend.main:app
  --host 0.0.0.0 --port $PORT`.
- **A VPS** — `pip install -r requirements.txt`, then run uvicorn behind
  nginx. Bind to 127.0.0.1 and let nginx terminate TLS.

Public deployments: redistributing RSS *titles and links* is permitted by
every outlet's ToS included here. Do not scrape article bodies, do not
remove outlet attribution, and do not monetise the feed as if it were
your own editorial product.

---

## What this does not do

- Does not fetch or store article bodies. Titles, URLs and the short
  summaries shipped inside RSS only.
- Does not bypass paywalls.
- Does not deduplicate the same story across outlets.
- Does not support user accounts, personalisation or bookmarks.

---

## Licence

Released under the [MIT Licence](LICENSE). Outlet names, feed contents
and logos remain the property of their respective publishers.

# World Headlines

A personal news aggregator. Pulls RSS feeds from major publishers (BBC,
NYT, WSJ, FT, The Economist, Barron's, Al Jazeera, NHK World, CGTN, The
Guardian, DW, France 24, Le Monde, Reuters via Google News, The Hindu,
Korea Herald) and lets you filter by outlet, country, region, topic,
sector, religion, language, and political lean.

## Quick start (Windows)

```
cd <this folder>
run.bat
```

Then open <http://127.0.0.1:8000>.

First launch takes a minute: it creates a virtual environment, installs
dependencies, and pulls all feeds before the UI has anything to show.
Subsequent launches start in seconds.

On macOS/Linux, use `./run.sh` instead.

## How it works

```
+-------------------+     +-------------------+     +------------------+
|   RSS feeds (x40) | --> |   fetcher.py      | --> |  SQLite DB       |
|   NewsAPI (opt.)  |     |   classifier.py   |     |  headlines.db    |
+-------------------+     +-------------------+     +--------+---------+
                                                             |
                                                             v
                                                      +-------------+
                                                      |  FastAPI    |
                                                      |  /api/*     |
                                                      +------+------+
                                                             |
                                                             v
                                                      +-------------+
                                                      |  index.html |
                                                      |  app.js     |
                                                      +-------------+
```

- `backend/sources.py` — curated list of outlets and their RSS feeds.
- `backend/fetcher.py` — async RSS fetch + NewsAPI gap-fill.
- `backend/classifier.py` — rule-based tagging, with optional LLM pass.
- `backend/db.py` — SQLite, WAL mode, deduped by URL.
- `backend/main.py` — FastAPI endpoints and the background refresh loop.
- `frontend/` — vanilla HTML/CSS/JS, served as static files.

Headlines are refetched on startup and every `REFRESH_MINUTES` (default
30). Old headlines are pruned after `PRUNE_DAYS` (default 30).

## Optional enrichment

Copy `.env.example` to `.env`. You can add:

- `ANTHROPIC_API_KEY` — enables LLM classification for headlines the
  keyword rules could not tag. Uses Claude Haiku by default (cheap,
  fast). Each headline is tagged once and cached in the DB.
- `NEWSAPI_KEY` — enables gap-fill from [NewsAPI.org](https://newsapi.org/),
  useful for Barron's / Reuters / Bloomberg which have weak or no RSS.
  Free tier is enough for personal use.

Neither is required. The app works fully offline of these services,
just with narrower coverage and cruder categorisation.

## Endpoints

| Method | Path              | Purpose                                |
| ------ | ----------------- | -------------------------------------- |
| GET    | `/api/headlines`  | filtered list (see query params below) |
| GET    | `/api/filters`    | distinct values for dropdowns          |
| GET    | `/api/stats`      | counts + last refresh diagnostics      |
| POST   | `/api/refresh`    | trigger immediate refetch              |
| GET    | `/`               | the SPA                                |

Query parameters for `/api/headlines`: `outlet`, `country`, `language`,
`region`, `topic`, `sector`, `religion`, `political_lean`, `q` (title
search), `sort` (`published_at` / `fetched_at` / `outlet_name`), `order`
(`asc` / `desc`), `limit` (1–500, default 100), `offset`.

## Adding an outlet

Open `backend/sources.py` and add an `Outlet(...)` entry. You need
the RSS URLs — most publishers have a "/rss" or "/feeds" page listing
them. The app will pick up new entries on its next refresh. If an outlet
stops producing results, its feed URL has probably changed; check the
publisher's RSS page.

## Deploying publicly

The app is a single Python process + a SQLite file. It runs unchanged on:

- **Fly.io** — `fly launch`, accept defaults. Mount a volume at
  `/app/backend` so `headlines.db` survives deploys.
- **Render / Railway** — point at `python -m uvicorn backend.main:app
  --host 0.0.0.0 --port $PORT`.
- **A VPS** — `pip install -r requirements.txt`, then run uvicorn behind
  nginx.

If you deploy publicly: the outlets' ToS permit redistributing their
RSS *headlines and links*, which is what this app does. Do not scrape
their article bodies, and do not remove the outlet name from displayed
results.

## What this does not do

- Does not fetch or store article bodies — only titles, URLs, and the
  short summaries that come through RSS.
- Does not bypass paywalls.
- Does not deduplicate the same story across outlets (that would need
  fuzzy matching on titles; deferred until needed).
- Does not do personalisation, accounts, or bookmarks.

## Known feed caveats

A handful of feed URLs are known to rotate. If a specific outlet stops
showing up, check that publisher's RSS index and update the URL in
`backend/sources.py`:

- **NHK World** — occasionally moves its English feed endpoint.
- **Barron's** — Dow Jones rotates their RSS section IDs.
- **Reuters** — its own RSS is defunct; we use a Google News proxy.
- **Korea Herald** — substitute used for Chosun Ilbo; swap in any other
  Korean English outlet you prefer.

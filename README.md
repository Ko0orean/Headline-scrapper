# World Headlines

**A self-hosted world-news aggregator with an interactive map filter.**
**세계 뉴스 수집기 — 지도 기반 필터가 포함된 자가 호스팅 대시보드.**

Pulls RSS from 50+ major publishers (BBC, NYT, WSJ, FT, The Economist, Al
Jazeera, NHK World, CGTN, DW, Le Monde, El País, SCMP, Korea Herald, …),
classifies each headline by region, topic, sector, religion and political
lean, and serves a single-page UI that lets you slice the feed by outlet
origin, mentioned country, language, continent, or any combination. Ships
as one Python process plus a SQLite file — no containers, no database server.

50여 개 주요 매체(BBC, NYT, WSJ, FT, The Economist, Al Jazeera, NHK World,
CGTN, DW, Le Monde, El País, SCMP, 한국일보 등)의 RSS를 수집해 지역·주제·산업·
종교·정치 성향으로 자동 분류하고, 매체 소속국·기사 언급국·언어·대륙 등 다양한 조합으로
필터링할 수 있는 단일 페이지 UI를 제공합니다. 구성 요소는 Python 프로세스 하나와
SQLite 파일 하나뿐이며 별도의 컨테이너나 DB 서버가 필요 없습니다.

---

## Quick start · 시작하기

```bash
# Windows
run.bat

# macOS / Linux
./run.sh
```

Then open <http://127.0.0.1:8000>.
이후 <http://127.0.0.1:8000> 을 여세요.

The first launch creates a virtual environment, installs dependencies and
pulls every feed before the UI has content — allow about a minute. Later
launches start in seconds.

최초 실행 시 가상 환경 생성, 의존성 설치, 전체 피드 초기 수집까지 약 1분이
소요됩니다. 이후 실행은 몇 초 안에 시작됩니다.

### Manual launch · 수동 실행

```bash
python -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

---

## Configuration · 설정

Copy `.env.example` to `.env` and fill in only the keys you want. All
fields are optional — the aggregator works offline of every external
service.

`.env.example`을 `.env`로 복사한 뒤 필요한 항목만 채우면 됩니다. 모든 값은
선택사항이며, 외부 서비스 없이도 기본 기능은 정상 동작합니다.

| Key | Purpose |
| --- | --- |
| `ANTHROPIC_API_KEY` | Enables Claude-based classification for headlines the keyword rules could not tag. |
| `ANTHROPIC_MODEL` | Claude model name. Default `claude-haiku-4-5-20251001`. |
| `NEWSAPI_KEY` | Enables NewsAPI.org gap-fill for outlets with weak RSS (Barron's, Reuters, Bloomberg). |
| `REFRESH_MINUTES` | Refetch interval. Default `30`. |
| `PRUNE_DAYS` | Headlines older than this are deleted on each refresh. Default `30`. |
| `LOG_LEVEL` | `DEBUG` / `INFO` / `WARNING` / `ERROR`. |

---

## How it works · 동작 방식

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

## HTTP endpoints · API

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
`limit` (1–500, default 100), `offset`. Multi-value filters are passed
as CSV.

`/api/headlines`는 위 쿼리 파라미터를 지원하며, 다중 값 필터는 CSV로 전달합니다.

---

## Adding an outlet · 매체 추가

Add an `Outlet(...)` entry to `backend/sources.py` with its RSS URL(s),
country of origin, language and (optionally) political-lean tag. The
next refresh cycle picks it up automatically. If an existing outlet
stops returning results, its feed URL has probably changed — check the
publisher's RSS index page.

`backend/sources.py`에 RSS URL, 소속국, 언어, 정치 성향 태그를 포함한
`Outlet(...)` 항목을 추가하면 다음 수집 주기에 자동으로 반영됩니다. 기존 매체
결과가 사라졌다면 피드 URL이 변경된 것이므로 해당 매체의 RSS 색인을
확인하세요.

---

## Deployment · 배포

A single-process FastAPI app with a SQLite file deploys unchanged to:

단일 FastAPI 프로세스와 SQLite 파일 하나면 다음 환경에 그대로 배포할 수 있습니다.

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

공개 배포 시: 포함된 매체들은 RSS 제목과 링크 재배포를 약관에서 허용하고
있습니다. 본문을 스크래핑하거나 매체 표기를 제거하거나 자체 편집물처럼
수익화해서는 안 됩니다.

---

## What this does not do · 하지 않는 것

- Does not fetch or store article bodies. Titles, URLs and the short
  summaries shipped inside RSS only.
- Does not bypass paywalls.
- Does not deduplicate the same story across outlets.
- Does not support user accounts, personalisation or bookmarks.

---

## Licence · 라이선스

Released under the [MIT Licence](LICENSE). Outlet names, feed contents
and logos remain the property of their respective publishers.

[MIT 라이선스](LICENSE)로 공개됩니다. 각 매체명·피드 콘텐츠·로고는 해당
발행사의 소유입니다.

"""
FastAPI entry point.

Endpoints
---------
GET  /api/headlines   filtered, paginated list of stored headlines
GET  /api/filters     current filter dimensions (outlets, countries, ...)
POST /api/refresh     trigger an immediate fetch (async, fire-and-forget)
GET  /api/stats       quick health / count view
GET  /                serves the frontend SPA

A background task refreshes feeds on startup and then on a fixed interval
(default 30 minutes, override via REFRESH_MINUTES).

Filter semantics
----------------
Most filter params accept a comma-separated list (e.g. `topic=Politics,Business`),
which is treated as OR inside a dimension and AND across dimensions.

`country` / `countries`
    Filters by countries *mentioned in the article* (classifier output).
    Uses the pipe-delimited `mentioned_countries` column: a row matches
    "Japan" if `mentioned_countries LIKE '%|Japan|%'`.

`outlet_country` / `outlet_countries`
    Filters by the publishing outlet's home country. A row from The Guardian
    will always have `outlet_country = "United Kingdom"` regardless of what
    the article is about.
"""

from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import classifier, db, fetcher, groups, sources

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("headlines")

REFRESH_MINUTES = int(os.environ.get("REFRESH_MINUTES", "30"))
PRUNE_DAYS = int(os.environ.get("PRUNE_DAYS", "30"))

_refresh_lock = asyncio.Lock()
_last_stats: dict = {}


async def _periodic_refresh() -> None:
    """Loop forever, refreshing at REFRESH_MINUTES intervals."""
    global _last_stats
    while True:
        try:
            async with _refresh_lock:
                _last_stats = await fetcher.refresh_all()
                db.prune_older_than(PRUNE_DAYS)
                log.info("Refresh stored %d headlines",
                         _last_stats.get("total_stored", 0))
        except Exception as exc:  # noqa: BLE001 - background task must not die
            log.exception("Refresh loop error: %s", exc)
        await asyncio.sleep(REFRESH_MINUTES * 60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    task = asyncio.create_task(_periodic_refresh())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="Headlines Aggregator", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------

def _csv(value: Optional[str]) -> list[str]:
    """Split a comma-separated query string into a de-duplicated list."""
    if not value:
        return []
    seen: dict[str, None] = {}
    for part in value.split(","):
        p = part.strip()
        if p and p not in seen:
            seen[p] = None
    return list(seen.keys())


def _in_clause(col: str, values: list[str], where: list[str], params: list) -> None:
    if not values:
        return
    placeholders = ",".join("?" * len(values))
    where.append(f"{col} IN ({placeholders})")
    params.extend(values)


@app.get("/api/headlines")
def list_headlines(
    # -- article-mention country filter (primary)
    country: Optional[str] = Query(
        None,
        description="Country mentioned in the article. Comma-separated for OR.",
    ),
    countries: Optional[str] = Query(
        None,
        description="Alias for `country`. Comma-separated. Takes precedence.",
    ),
    # -- outlet-origin country filter (secondary)
    outlet_country: Optional[str] = Query(
        None,
        description="Outlet's home country. Comma-separated for OR.",
    ),
    outlet_countries: Optional[str] = Query(
        None,
        description="Alias for `outlet_country`. Takes precedence.",
    ),
    # -- all other dimensions accept CSV for multi-select
    outlet: Optional[str] = Query(None, description="Outlet id(s), comma-separated."),
    language: Optional[str] = None,
    region: Optional[str] = None,
    topic: Optional[str] = None,
    sector: Optional[str] = None,
    religion: Optional[str] = None,
    political_lean: Optional[str] = None,
    q: Optional[str] = Query(None, description="Free-text search on title"),
    sort: str = Query("published_at", pattern="^(published_at|fetched_at|outlet_name)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    where: list[str] = []
    params: list = []

    # Article-mention country filter → pipe-delimited LIKE on mentioned_countries.
    mention_list = _csv(countries) or _csv(country)
    if mention_list:
        clauses = []
        for name in mention_list:
            clauses.append("mentioned_countries LIKE ?")
            params.append(f"%|{name}|%")
        where.append("(" + " OR ".join(clauses) + ")")

    # Outlet origin filter
    origin_list = _csv(outlet_countries) or _csv(outlet_country)
    _in_clause("outlet_country", origin_list, where, params)

    _in_clause("outlet_id",      _csv(outlet),         where, params)
    _in_clause("language",       _csv(language),       where, params)
    _in_clause("region",         _csv(region),         where, params)
    _in_clause("topic",          _csv(topic),          where, params)
    _in_clause("sector",         _csv(sector),         where, params)
    _in_clause("religion",       _csv(religion),       where, params)
    _in_clause("political_lean", _csv(political_lean), where, params)

    if q:
        where.append("LOWER(title) LIKE ?")
        params.append(f"%{q.lower()}%")

    sql = "SELECT * FROM headlines"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += f" ORDER BY {sort} {order.upper()}"
    sql += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with db.connect() as conn:
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]

    return JSONResponse({"count": len(rows), "results": rows})


@app.get("/api/filters")
def list_filters():
    """Distinct values currently in the DB, for populating dropdowns.

    `countries` lists every canonical country the classifier can detect,
    independent of what's currently in the DB — so the country filter stays
    stable even on a freshly-pruned cache. `outlet_countries` lists the home
    countries of the configured outlets.
    """
    with db.connect() as conn:
        def distinct(col: str) -> list[str]:
            rows = conn.execute(
                f"SELECT DISTINCT {col} FROM headlines "
                f"WHERE {col} IS NOT NULL AND {col} != '' ORDER BY {col}"
            ).fetchall()
            return [r[0] for r in rows]

        outlet_country_set = sorted({o.country for o in sources.OUTLETS})

        return {
            "outlets": [
                {"id": o.id, "name": o.name, "country": o.country,
                 "language": o.language, "lean": o.political_lean,
                 "domain": o.domain}
                for o in sources.OUTLETS
            ],
            "countries":        classifier.canonical_countries(),
            "outlet_countries": outlet_country_set,
            "languages":        distinct("language"),
            "regions":          distinct("region"),
            "topics":           distinct("topic"),
            "sectors":          distinct("sector"),
            "religions":        distinct("religion"),
            "political_leans":  distinct("political_lean"),
        }


@app.get("/api/groups")
def list_groups():
    """Country-group memberships (G7, G20, OECD, EU, AU, APAC, OPEC, BRICS, ASEAN)."""
    return {
        "groups": [
            {"id": gid, "label": groups.GROUP_LABELS.get(gid, gid), "countries": members}
            for gid, members in groups.GROUPS.items()
        ]
    }


@app.post("/api/refresh")
async def trigger_refresh():
    if _refresh_lock.locked():
        raise HTTPException(status_code=409, detail="Refresh already running")
    global _last_stats
    async with _refresh_lock:
        _last_stats = await fetcher.refresh_all()
    return _last_stats


@app.get("/api/stats")
def stats():
    with db.connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM headlines").fetchone()[0]
        latest = conn.execute(
            "SELECT MAX(COALESCE(published_at, fetched_at)) FROM headlines"
        ).fetchone()[0]
    return {
        "total_headlines": total,
        "latest": latest,
        "last_refresh": _last_stats,
        "refresh_minutes": REFRESH_MINUTES,
    }


# ---- Static frontend --------------------------------------------------------

_frontend_dir = Path(__file__).parent.parent / "frontend"
if _frontend_dir.exists():
    app.mount("/", StaticFiles(directory=_frontend_dir, html=True), name="frontend")

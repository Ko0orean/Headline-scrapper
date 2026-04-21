"""
Fetch headlines from the configured outlets.

Strategy:
    1. RSS  - primary, used for every outlet. ``feedparser`` handles weird
              encodings and malformed feeds gracefully.
    2. NewsAPI - optional, filling gaps (Barron's, Reuters). Activated only if
                 NEWSAPI_KEY is set in the environment.
    3. Scrape - explicit opt-in per outlet. Disabled by default; the user has
                to set ENABLE_SCRAPING=1 and an outlet needs a scraper_id
                entry in ``_SCRAPERS``. Publisher terms of service remain the
                user's responsibility.

Each headline flows through the classifier and is upserted into SQLite.
"""

from __future__ import annotations

import asyncio
import logging
import os
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Iterable

import feedparser
import httpx

from . import classifier, db, sources

log = logging.getLogger(__name__)

USER_AGENT = "HeadlinesAggregator/0.1 (+https://github.com/; personal use)"
HTTP_TIMEOUT = 20.0


# ---- Public entry point -----------------------------------------------------

async def refresh_all() -> dict:
    """Fetch every configured outlet concurrently and persist results."""
    start = datetime.now(timezone.utc)
    async with httpx.AsyncClient(
        timeout=HTTP_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
    ) as client:
        tasks = [_fetch_outlet(client, o) for o in sources.OUTLETS]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    stats = {
        "started_at": start.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "per_outlet": {},
        "total_stored": 0,
        "errors": [],
    }

    for outlet, result in zip(sources.OUTLETS, results):
        if isinstance(result, Exception):
            stats["errors"].append({"outlet": outlet.id, "error": str(result)})
            stats["per_outlet"][outlet.id] = 0
            log.warning("Fetch failed for %s: %s", outlet.id, result)
            continue
        rows = list(result)
        if rows:
            db.upsert_many(rows)
        stats["per_outlet"][outlet.id] = len(rows)
        stats["total_stored"] += len(rows)

    # Opportunistic NewsAPI gap-fill (synchronous, quick on an empty key).
    newsapi_count = await _fetch_newsapi(client_cls=httpx.AsyncClient)
    if newsapi_count:
        stats["per_outlet"]["newsapi"] = newsapi_count
        stats["total_stored"] += newsapi_count

    return stats


# ---- Per-outlet RSS ---------------------------------------------------------

async def _fetch_outlet(client: httpx.AsyncClient, outlet: sources.Outlet) -> list[dict]:
    """Pull every RSS feed for one outlet, in parallel."""
    tasks = [_fetch_feed(client, outlet, f) for f in outlet.feeds]
    parts = await asyncio.gather(*tasks, return_exceptions=True)

    rows: list[dict] = []
    for part in parts:
        if isinstance(part, Exception):
            log.warning("Feed error (%s): %s", outlet.id, part)
            continue
        rows.extend(part)
    return rows


def _encode_mentioned(countries: list[str]) -> str:
    """Encode a list of country names with |delim| sentinels for LIKE lookup.

    Empty list → empty string (distinguishable from "no match yet").
    Non-empty → "|CountryA|CountryB|" — every match is framed by pipes so a
    `LIKE '%|X|%'` query on a country name never catches substrings of a
    different country (e.g. "Congo" inside "Democratic Republic of the Congo").
    """
    if not countries:
        return ""
    # Deduplicate while preserving order.
    seen: dict[str, None] = {}
    for c in countries:
        if c and c not in seen:
            seen[c] = None
    return "|" + "|".join(seen.keys()) + "|"


async def _fetch_feed(
    client: httpx.AsyncClient,
    outlet: sources.Outlet,
    feed: sources.Feed,
) -> list[dict]:
    resp = await client.get(feed.url)
    resp.raise_for_status()
    parsed = feedparser.parse(resp.content)

    rows: list[dict] = []
    for entry in parsed.entries:
        title = _clean(getattr(entry, "title", ""))
        link = _clean(getattr(entry, "link", ""))
        if not title or not link:
            continue
        summary = _clean(getattr(entry, "summary", ""))[:600]
        published = _entry_datetime(entry)

        cls = classifier.classify_rules(
            title=title,
            summary=summary,
            outlet_country=outlet.country,
        )

        rows.append({
            "url": link,
            "title": title,
            "summary": summary,
            "outlet_id": outlet.id,
            "outlet_name": outlet.name,
            # `country` is kept for backwards compatibility and still holds
            # the outlet's country. New code should use `outlet_country` or
            # `mentioned_countries` depending on whether it wants origin-
            # or subject-based filtering.
            "country": outlet.country,
            "outlet_country": outlet.country,
            "mentioned_countries": _encode_mentioned(cls.mentioned_countries),
            "language": outlet.language,
            "political_lean": outlet.political_lean,
            "feed_category": feed.category,
            "published_at": published,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "topic": cls.topic,
            "region": cls.region,
            "sector": cls.sector,
            "religion": cls.religion,
            "classified_by": cls.method,
        })
    return rows


# ---- NewsAPI gap-fill -------------------------------------------------------

_NEWSAPI_DOMAINS = [
    "barrons.com", "reuters.com", "economist.com", "bloomberg.com",
    "apnews.com", "ft.com",
]


async def _fetch_newsapi(client_cls) -> int:
    key = os.environ.get("NEWSAPI_KEY")
    if not key:
        return 0

    async with client_cls(
        timeout=HTTP_TIMEOUT,
        headers={"User-Agent": USER_AGENT, "X-Api-Key": key},
    ) as client:
        resp = await client.get(
            "https://newsapi.org/v2/everything",
            params={
                "domains": ",".join(_NEWSAPI_DOMAINS),
                "sortBy": "publishedAt",
                "pageSize": 100,
                "language": "en",
            },
        )
        if resp.status_code != 200:
            log.warning("NewsAPI responded %s: %s", resp.status_code, resp.text[:200])
            return 0
        data = resp.json()

    rows: list[dict] = []
    for article in data.get("articles", []):
        url = article.get("url")
        title = _clean(article.get("title") or "")
        if not url or not title:
            continue
        source_name = (article.get("source") or {}).get("name") or "NewsAPI"
        country = _country_from_domain(url)
        summary = _clean(article.get("description") or "")[:600]
        cls = classifier.classify_rules(title=title, summary=summary,
                                        outlet_country=country)
        rows.append({
            "url": url,
            "title": title,
            "summary": summary,
            "outlet_id": f"newsapi:{_domain(url)}",
            "outlet_name": source_name,
            "country": country or "Unknown",
            "outlet_country": country or "Unknown",
            "mentioned_countries": _encode_mentioned(cls.mentioned_countries),
            "language": "en",
            "political_lean": "Unknown",
            "feed_category": "NewsAPI",
            "published_at": _parse_iso(article.get("publishedAt")),
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "topic": cls.topic,
            "region": cls.region,
            "sector": cls.sector,
            "religion": cls.religion,
            "classified_by": cls.method,
        })

    if rows:
        db.upsert_many(rows)
    return len(rows)


# ---- Helpers ---------------------------------------------------------------

def _clean(text: str) -> str:
    if not text:
        return ""
    # Strip HTML tags that sometimes appear in summaries without pulling in
    # a full HTML parser for the hot path.
    import re
    return re.sub(r"<[^>]+>", "", text).strip()


def _entry_datetime(entry) -> str | None:
    for key in ("published", "updated", "created"):
        val = getattr(entry, key, None)
        if val:
            try:
                dt = parsedate_to_datetime(val)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc).isoformat()
            except (TypeError, ValueError):
                continue
    # Some feeds expose parsed structs instead of strings.
    for key in ("published_parsed", "updated_parsed"):
        val = getattr(entry, key, None)
        if val:
            try:
                return datetime(*val[:6], tzinfo=timezone.utc).isoformat()
            except (TypeError, ValueError):
                continue
    return None


def _parse_iso(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(
            timezone.utc).isoformat()
    except ValueError:
        return None


def _domain(url: str) -> str:
    from urllib.parse import urlparse
    return (urlparse(url).hostname or "").lower().lstrip("www.")


def _country_from_domain(url: str) -> str:
    dom = _domain(url)
    if dom.endswith(".co.uk") or dom.endswith(".uk"):
        return "United Kingdom"
    if "barrons" in dom or "wsj" in dom or "nytimes" in dom or "apnews" in dom:
        return "United States"
    if "reuters" in dom:
        return "United Kingdom"
    if "economist" in dom or "ft.com" in dom:
        return "United Kingdom"
    return "Unknown"

"""SQLite persistence. Single file, no ORM — keeps the stack light."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, Iterator

DB_PATH = Path(os.environ.get("HEADLINES_DB", Path(__file__).parent / "headlines.db"))


SCHEMA = """
CREATE TABLE IF NOT EXISTS headlines (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    url                 TEXT    NOT NULL UNIQUE,
    title               TEXT    NOT NULL,
    summary             TEXT,
    outlet_id           TEXT    NOT NULL,
    outlet_name         TEXT    NOT NULL,
    country             TEXT    NOT NULL,              -- legacy: outlet's country (kept for back-compat)
    outlet_country      TEXT,                          -- canonical outlet origin
    mentioned_countries TEXT,                          -- CSV with |delim| sentinels (e.g. "|Japan|China|")
    language            TEXT    NOT NULL,
    political_lean      TEXT,
    feed_category       TEXT,
    published_at        TEXT,                          -- ISO 8601 UTC
    fetched_at          TEXT    NOT NULL,              -- ISO 8601 UTC
    topic               TEXT,                          -- derived
    region              TEXT,                          -- derived
    sector              TEXT,                          -- derived
    religion            TEXT,                          -- derived
    classified_by       TEXT                           -- 'rules' | 'llm' | NULL
);

CREATE INDEX IF NOT EXISTS idx_published_at    ON headlines(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_outlet          ON headlines(outlet_id);
CREATE INDEX IF NOT EXISTS idx_country         ON headlines(country);
CREATE INDEX IF NOT EXISTS idx_outlet_country  ON headlines(outlet_country);
CREATE INDEX IF NOT EXISTS idx_topic           ON headlines(topic);
CREATE INDEX IF NOT EXISTS idx_sector          ON headlines(sector);
CREATE INDEX IF NOT EXISTS idx_region          ON headlines(region);
CREATE INDEX IF NOT EXISTS idx_religion        ON headlines(religion);
"""


# Columns expected post-migration. Keeps init_db idempotent for existing DBs
# that were created before `outlet_country` / `mentioned_countries` existed.
_EXPECTED_COLUMNS = {
    "outlet_country":      "TEXT",
    "mentioned_countries": "TEXT",
}


def init_db() -> None:
    """Create the schema and run lightweight migrations.

    The first `executescript` creates the table when it does not exist. When
    the table was created by an earlier version of the app, we patch missing
    columns in-place — SQLite's `ALTER TABLE ADD COLUMN` is fast and safe.
    """
    with connect() as conn:
        conn.executescript(SCHEMA)
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(headlines)")}
        for col, decl in _EXPECTED_COLUMNS.items():
            if col not in existing:
                conn.execute(f"ALTER TABLE headlines ADD COLUMN {col} {decl}")
        # Back-fill `outlet_country` from the legacy `country` column for rows
        # that predate the migration. The legacy column always held the
        # outlet's country, so this is a lossless rename-in-place.
        conn.execute(
            "UPDATE headlines "
            "SET outlet_country = country "
            "WHERE outlet_country IS NULL OR outlet_country = ''"
        )
        # Indexes declared in SCHEMA only run on CREATE TABLE above; ensure
        # the new column index exists for legacy DBs too.
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_outlet_country ON headlines(outlet_country)"
        )


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """Open a connection with sensible defaults and row access by name."""
    conn = sqlite3.connect(DB_PATH, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    try:
        yield conn
    finally:
        conn.close()


UPSERT_SQL = """
INSERT INTO headlines
    (url, title, summary, outlet_id, outlet_name, country, outlet_country,
     mentioned_countries, language, political_lean, feed_category,
     published_at, fetched_at,
     topic, region, sector, religion, classified_by)
VALUES
    (:url, :title, :summary, :outlet_id, :outlet_name, :country, :outlet_country,
     :mentioned_countries, :language, :political_lean, :feed_category,
     :published_at, :fetched_at,
     :topic, :region, :sector, :religion, :classified_by)
ON CONFLICT(url) DO UPDATE SET
    title               = excluded.title,
    summary             = excluded.summary,
    feed_category       = excluded.feed_category,
    outlet_country      = COALESCE(excluded.outlet_country, headlines.outlet_country),
    mentioned_countries = COALESCE(NULLIF(excluded.mentioned_countries, ''), headlines.mentioned_countries),
    published_at        = COALESCE(excluded.published_at, headlines.published_at),
    topic               = COALESCE(excluded.topic, headlines.topic),
    region              = COALESCE(excluded.region, headlines.region),
    sector              = COALESCE(excluded.sector, headlines.sector),
    religion            = COALESCE(excluded.religion, headlines.religion),
    classified_by       = COALESCE(excluded.classified_by, headlines.classified_by);
"""


def upsert_many(rows: Iterable[dict]) -> int:
    """Insert or update a batch of headlines. Returns count processed."""
    count = 0
    with connect() as conn:
        with conn:  # transaction
            for row in rows:
                conn.execute(UPSERT_SQL, row)
                count += 1
    return count


def prune_older_than(days: int) -> int:
    """Drop headlines older than N days to keep the DB tidy."""
    with connect() as conn:
        cur = conn.execute(
            "DELETE FROM headlines "
            "WHERE COALESCE(published_at, fetched_at) < datetime('now', ?)",
            (f"-{int(days)} days",),
        )
        return cur.rowcount or 0

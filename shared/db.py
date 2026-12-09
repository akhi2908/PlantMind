"""Postgres connections and migrations. One database holds time series, graph and text chunks.

    python -m shared.db migrate      # create the database if needed, apply shared/migrations/*.sql in order
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

DEFAULT_URL = "postgresql://plantmind:plantmind@localhost:5433/plantmind"
MIGRATIONS = Path(__file__).parent / "migrations"


def database_url() -> str:
    return os.environ.get("PLANTMIND_DATABASE_URL", DEFAULT_URL)


def connect(url: str | None = None, autocommit: bool = True) -> psycopg.Connection:
    return psycopg.connect(url or database_url(), autocommit=autocommit, row_factory=dict_row)


def ensure_database(url: str | None = None) -> None:
    """Create the database named in the URL if it doesn't exist (each parallel track uses its own)."""
    url = url or database_url()
    base, name = url.rsplit("/", 1)
    with psycopg.connect(f"{base}/postgres", autocommit=True) as c:
        if not c.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,)).fetchone():
            c.execute(f'CREATE DATABASE "{name}"')


def migrate(conn: psycopg.Connection) -> list[str]:
    """Apply migrations not yet applied. Returns the names applied."""
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name text PRIMARY KEY, "
                 "applied_at timestamptz NOT NULL DEFAULT now())")
    done = {r["name"] for r in conn.execute("SELECT name FROM schema_migrations")}
    applied = []
    for path in sorted(MIGRATIONS.glob("*.sql")):
        if path.name in done:
            continue
        with conn.transaction():
            conn.execute(path.read_text())
            conn.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,))
        applied.append(path.name)
    return applied


def apply_live_policies(conn: psycopg.Connection) -> None:
    """A live database: compression, hourly means and retention (shared/migrations/live/). Idempotent."""
    conn.execute((MIGRATIONS / "live" / "retention.sql").read_text())


def reset(conn: psycopg.Connection) -> None:
    """Drop everything (tests and local development only)."""
    conn.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "migrate"
    ensure_database()
    with connect() as c:
        if cmd == "reset":
            reset(c)
        print("applied:", migrate(c) or "nothing new")

"""SQL tools.

``run_sql`` executes a read-only query against the staging DuckDB and
returns rows as a list of dicts (truncated to a sane row cap so the
agent doesn't burn context on a 10k-row dump). ``get_schema`` returns
the column-and-type list for a single table. Queries can't reach other
files, the network or extensions.
"""

from __future__ import annotations

import threading
from typing import Any

import duckdb

from src.config import load_settings

QUERY_TIMEOUT_SECONDS = 15


def _connect() -> duckdb.DuckDBPyConnection:
    settings = load_settings()
    if not settings.duckdb_path.exists():
        raise FileNotFoundError(
            f"DuckDB at {settings.duckdb_path} does not exist. "
            "Run scripts/run_full_pipeline.py first."
        )
    # read_only only protects the database itself. Without these, a query can
    # still read and write any file the server can.
    # The memory limit makes a huge query fail on its own instead of taking down
    # the 1 GB demo server.
    return duckdb.connect(
        str(settings.duckdb_path),
        read_only=True,
        config={"enable_external_access": False, "lock_configuration": True, "memory_limit": "400MB"},
    )


def run_sql(query: str, max_rows: int = 200) -> list[dict[str, Any]]:
    conn = _connect()
    # Stops an accidental cross join from holding the CPU. DuckDB raises
    # InterruptException, which the agent sees as a failed tool call.
    timer = threading.Timer(QUERY_TIMEOUT_SECONDS, conn.interrupt)
    timer.start()
    try:
        cursor = conn.execute(query)
        cols = [d[0] for d in cursor.description] if cursor.description else []
        rows = cursor.fetchmany(max_rows)
        return [dict(zip(cols, r)) for r in rows]
    finally:
        timer.cancel()
        conn.close()


def get_schema(table: str) -> list[dict[str, str]]:
    conn = _connect()
    try:
        cursor = conn.execute(f"DESCRIBE {table}")
        cols = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        return [dict(zip(cols, r)) for r in rows]
    finally:
        conn.close()

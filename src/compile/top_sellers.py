"""Which SKUs and customers get their own wiki page.

The ERP has far more of both than anyone would browse, and ``search_wiki``
reads every page on each call. The best sellers of the last 24 months get a
page; the rest are only in SQL.
"""

from __future__ import annotations

import duckdb

MAX_SKU_PAGES = 2000
MAX_CUSTOMER_PAGES = 500


def _top(conn: duckdb.DuckDBPyConnection, table: str, order_column: str, limit: int) -> list[str]:
    rows = conn.execute(
        f"""
        SELECT t.id FROM {table} t LEFT JOIN orders_24mo o ON o.{order_column} = t.id
        GROUP BY 1 ORDER BY COALESCE(SUM(o.extended_price), 0) DESC, 1 LIMIT {limit}
        """
    ).fetchall()
    return [r[0] for r in rows]


def top_sku_ids(conn: duckdb.DuckDBPyConnection) -> list[str]:
    return _top(conn, "skus", "sku_id", MAX_SKU_PAGES)


def top_customer_ids(conn: duckdb.DuckDBPyConnection) -> list[str]:
    return _top(conn, "customers", "customer_id", MAX_CUSTOMER_PAGES)


def link(section: str, entity_id: str, page_ids: set[str]) -> str:
    """A wikilink if the entity has a page, otherwise just its ID."""
    return f"[[{section}/{entity_id}]]" if entity_id in page_ids else entity_id

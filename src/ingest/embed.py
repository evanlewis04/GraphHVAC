"""Embedding generation with a content-hash cache.

Primary path: Voyage embeddings (``voyage-3`` by default, configurable
via ``GRAPH_EMBED_MODEL``). Requires ``VOYAGE_API_KEY`` in the env
and the optional ``voyageai`` package installed
(``pip install -e .[voyage]``).

Fallback: when no Voyage key is available, returns all-zero vectors.
They keep the LanceDB schema consistent so a reviewer can clone-and-run
the project without a Voyage account. A zero vector has cosine 0 with
everything, so it adds nothing to the ranking and hybrid retrieval is
BM25-only. A loud warning is printed once per process.

Cache: SQLite at ``data/embed_cache.sqlite``, keyed by
``(model, sha256(content))``. Re-embedding is free until content
changes. Only real embeddings are cached, so adding a key later and
re-ingesting replaces every zero vector.
"""

from __future__ import annotations

import hashlib
import os
import pickle
import sqlite3
import sys
import threading
from pathlib import Path
from typing import Sequence

from src.ingest.chunking import Chunk

DEFAULT_MODEL = os.environ.get("GRAPH_EMBED_MODEL", "voyage-3")
EMBED_DIM = 1024  # voyage-3 dimension; fallback matches for schema compat
DEFAULT_CACHE_PATH = Path(os.environ.get("GRAPH_DATA_DIR", "./data")) / "embed_cache.sqlite"
_BATCH_SIZE = 64
# Not "embeddings": that table, from earlier versions, can hold placeholder
# vectors saved under a real model name.
_CACHE_TABLE = "real_embeddings"

_fallback_warned = False
_lock = threading.Lock()


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _open_cache(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(
        f"CREATE TABLE IF NOT EXISTS {_CACHE_TABLE} ("
        "model TEXT NOT NULL, content_hash TEXT NOT NULL, vector BLOB NOT NULL, "
        "PRIMARY KEY (model, content_hash))"
    )
    return conn


def _cache_get(conn: sqlite3.Connection, model: str, h: str) -> list[float] | None:
    row = conn.execute(
        f"SELECT vector FROM {_CACHE_TABLE} WHERE model = ? AND content_hash = ?",
        (model, h),
    ).fetchone()
    return pickle.loads(row[0]) if row else None


def _cache_put(conn: sqlite3.Connection, model: str, h: str, vec: list[float]) -> None:
    conn.execute(
        f"INSERT OR REPLACE INTO {_CACHE_TABLE} (model, content_hash, vector) "
        "VALUES (?, ?, ?)",
        (model, h, pickle.dumps(vec)),
    )


def _voyage_available() -> bool:
    if not os.environ.get("VOYAGE_API_KEY"):
        return False
    try:
        import voyageai  # noqa: F401
        return True
    except ImportError:
        return False


def _warn_fallback_once() -> None:
    global _fallback_warned
    with _lock:
        if _fallback_warned:
            return
        print(
            "[embed] WARNING: VOYAGE_API_KEY not set (or voyageai not installed). "
            "Retrieval is BM25-only. To enable real embeddings, run "
            "pip install -e '.[voyage]', set VOYAGE_API_KEY in .env and re-run "
            "scripts/ingest.py.",
            file=sys.stderr,
        )
        _fallback_warned = True


def _voyage_embed(texts: list[str], model: str) -> list[list[float]]:
    import voyageai
    client = voyageai.Client(api_key=os.environ["VOYAGE_API_KEY"])
    # input_type="document" for the corpus side, "query" for queries
    result = client.embed(texts=texts, model=model, input_type="document")
    return [list(v) for v in result.embeddings]


def embed_chunks(
    chunks: Sequence[Chunk],
    *,
    model: str | None = None,
    cache_path: Path | None = None,
) -> list[list[float]]:
    """Return one embedding vector per chunk, in input order."""
    if not chunks:
        return []
    model = model or DEFAULT_MODEL
    cache_path = cache_path or DEFAULT_CACHE_PATH

    use_voyage = _voyage_available()
    if not use_voyage:
        _warn_fallback_once()

    conn = _open_cache(cache_path)
    try:
        hashes = [_sha(c.content) for c in chunks]
        cached = [_cache_get(conn, model, h) for h in hashes]
        miss_idx = [i for i, v in enumerate(cached) if v is None]

        if miss_idx and not use_voyage:
            for i in miss_idx:
                cached[i] = [0.0] * EMBED_DIM
        elif miss_idx:
            miss_texts = [chunks[i].content for i in miss_idx]
            miss_vecs: list[list[float]] = []
            for batch_start in range(0, len(miss_texts), _BATCH_SIZE):
                batch = miss_texts[batch_start : batch_start + _BATCH_SIZE]
                miss_vecs.extend(_voyage_embed(batch, model))

            for i, vec in zip(miss_idx, miss_vecs):
                cached[i] = vec
                _cache_put(conn, model, hashes[i], vec)
            conn.commit()

        # mypy: cached now has no Nones
        return [v for v in cached if v is not None]
    finally:
        conn.close()


def embed_query(query: str, *, model: str | None = None) -> list[float]:
    """Embed a single query string for retrieval.

    Queries are not cached. With the fallback path, returns a zero vector,
    which leaves the ranking to BM25.
    """
    model = model or DEFAULT_MODEL
    if not _voyage_available():
        _warn_fallback_once()
        return [0.0] * EMBED_DIM
    import voyageai
    client = voyageai.Client(api_key=os.environ["VOYAGE_API_KEY"])
    result = client.embed(texts=[query], model=model, input_type="query")
    return list(result.embeddings[0])

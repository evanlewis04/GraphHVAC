"""Write path for retrieval.

Persists ``Chunk`` records (with embeddings + metadata) to LanceDB and
rebuilds an in-process BM25 index over the same chunks. Both stores live
under ``data/`` by default.

LanceDB is chosen for embedded operation (no server), fast local-SSD
performance, and native support for filters on metadata columns. BM25
is built via ``rank_bm25`` and pickled to disk for fast cold-start.

The store is **whole-source idempotent**: when chunks for a given
``source_id`` are passed in, a single merge replaces existing chunks and
deletes members of that source missing from the new set. File replacement
of BM25 is atomic on the same filesystem, but LanceDB and BM25 are separate
artifacts; bulk writes belong in an unpublished index, not behind live readers.
"""

from __future__ import annotations

import json
import os
import pickle
import shutil
import tempfile
from pathlib import Path
from typing import Any, Sequence

import lancedb
import pyarrow as pa
from rank_bm25 import BM25Okapi

from src.ingest.chunking import Chunk

DEFAULT_LANCEDB_PATH = Path(os.environ.get("GRAPH_DATA_DIR", "./data")) / "retrieval.lancedb"
DEFAULT_BM25_PATH = Path(os.environ.get("GRAPH_DATA_DIR", "./data")) / "bm25.pkl"
TABLE_NAME = "chunks"
EMBED_DIM = 1024


def _schema() -> pa.Schema:
    return pa.schema([
        pa.field("chunk_id", pa.string()),
        pa.field("source_id", pa.string()),
        pa.field("ordinal", pa.int32()),
        pa.field("content", pa.string()),
        pa.field("heading_path", pa.list_(pa.string())),
        pa.field("page_start", pa.int32()),
        pa.field("page_end", pa.int32()),
        pa.field("char_start", pa.int32()),
        pa.field("char_end", pa.int32()),
        pa.field("metadata_json", pa.string()),
        # Filterable columns lifted out of metadata for fast WHERE clauses.
        pa.field("bucket", pa.string()),
        pa.field("source_type", pa.string()),
        pa.field("manufacturer", pa.string()),
        pa.field("vector", pa.list_(pa.float32(), EMBED_DIM)),
    ])


def _to_row(chunk: Chunk, embedding: list[float]) -> dict[str, Any]:
    page_start = chunk.page_range[0] if chunk.page_range else -1
    page_end = chunk.page_range[1] if chunk.page_range else -1
    char_start = chunk.char_range[0] if chunk.char_range else -1
    char_end = chunk.char_range[1] if chunk.char_range else -1
    # First-class manufacturer/source_type columns for filtering speed.
    manufacturer = ""
    if isinstance(chunk.metadata.get("manufacturer"), str):
        manufacturer = chunk.metadata["manufacturer"]
    elif chunk.metadata.get("mentioned_manufacturers"):
        manufacturer = ", ".join(chunk.metadata["mentioned_manufacturers"])
    return {
        "chunk_id": chunk.chunk_id,
        "source_id": chunk.source_id,
        "ordinal": chunk.ordinal,
        "content": chunk.content,
        "heading_path": chunk.heading_path or [],
        "page_start": page_start,
        "page_end": page_end,
        "char_start": char_start,
        "char_end": char_end,
        "metadata_json": json.dumps(chunk.metadata, default=str),
        "bucket": str(chunk.metadata.get("bucket") or ""),
        "source_type": str(chunk.metadata.get("source_type") or ""),
        "manufacturer": manufacturer,
        "vector": [float(x) for x in embedding],
    }


def _open_table(lancedb_path: Path):
    lancedb_path.mkdir(parents=True, exist_ok=True)
    db = lancedb.connect(str(lancedb_path))
    if TABLE_NAME in db.table_names():
        return db, db.open_table(TABLE_NAME)
    table = db.create_table(TABLE_NAME, schema=_schema())
    return db, table


def _rebuild_bm25(bm25_path: Path, *, lancedb_path: Path) -> int:
    """Pull every chunk from LanceDB and rebuild the BM25 index."""
    db = lancedb.connect(str(lancedb_path))
    if TABLE_NAME not in db.table_names():
        if bm25_path.exists():
            bm25_path.unlink()
        return 0
    table = db.open_table(TABLE_NAME)
    row_count = table.count_rows()
    rows = (
        table.search().select(["chunk_id", "content"]).limit(row_count).to_arrow().to_pylist()
        if row_count else []
    )
    if not rows:
        if bm25_path.exists():
            bm25_path.unlink()
        return 0
    corpus_ids = [r["chunk_id"] for r in rows]
    tokenized = [_tokenize(r["content"]) for r in rows]
    bm25 = BM25Okapi(tokenized)
    bm25_path.parent.mkdir(parents=True, exist_ok=True)
    staged = None
    try:
        with tempfile.NamedTemporaryFile(dir=bm25_path.parent, prefix=".bm25-",
                                         suffix=".tmp", delete=False) as f:
            staged = Path(f.name)
            pickle.dump({"bm25": bm25, "chunk_ids": corpus_ids,
                         "lance_version": table.version}, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(staged, bm25_path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
    return len(rows)


def _tokenize(text: str) -> list[str]:
    """Cheap tokenizer for BM25 — lowercased word characters."""
    import re
    return re.findall(r"\w+", text.lower())


def publish_bm25(
    *, lancedb_path: Path | None = None, bm25_path: Path | None = None,
) -> int:
    """Rebuild the lexical counterpart once after a staged Lance write batch."""
    return _rebuild_bm25(bm25_path or DEFAULT_BM25_PATH,
                         lancedb_path=lancedb_path or DEFAULT_LANCEDB_PATH)


def _source_predicate(source_ids: list[str]) -> str:
    escaped = [chr(39) + sid.replace(chr(39), chr(39) * 2) + chr(39)
               for sid in source_ids]
    return "source_id IN (" + ", ".join(escaped) + ")"


def index_chunks(
    chunks: Sequence[Chunk],
    embeddings: Sequence[list[float]],
    *,
    lancedb_path: Path | None = None,
    bm25_path: Path | None = None,
    rebuild_bm25: bool = True,
) -> dict[str, int]:
    """Replace touched sources, leaving unrelated source rows intact.

    Use ``rebuild_bm25=False`` only in a staged store or offline writer and run
    ``publish_bm25`` afterward. No BM25 size is returned for a deferred rebuild.
    ``deleted`` counts existing rows replaced, including unchanged chunk IDs,
    retaining the historical CLI metric. This is a single-writer API.
    """
    if len(chunks) != len(embeddings):
        raise ValueError(f"chunks ({len(chunks)}) and embeddings ({len(embeddings)}) length mismatch")
    if len({c.chunk_id for c in chunks}) != len(chunks):
        raise ValueError("duplicate chunk IDs in index batch")

    lancedb_path = lancedb_path or DEFAULT_LANCEDB_PATH
    bm25_path = bm25_path or DEFAULT_BM25_PATH
    _, table = _open_table(lancedb_path)
    source_ids = sorted({c.source_id for c in chunks})
    deleted = 0
    if chunks:
        # Build the entire typed replacement before any source rows are removed.
        rows = pa.Table.from_pylist([_to_row(c, e) for c, e in zip(chunks, embeddings)],
                                    schema=_schema())
        if not table.count_rows():
            table.add(rows)
        else:
            scope = _source_predicate(source_ids)
            deleted = table.count_rows(scope)
            if not deleted:
                table.add(rows)
            else:
                (table.merge_insert("chunk_id").when_matched_update_all()
                 .when_not_matched_insert_all()
                 .when_not_matched_by_source_delete(scope).execute(rows))

    result = {"inserted": len(chunks), "deleted": deleted, "sources_touched": len(source_ids)}
    if rebuild_bm25:
        result["bm25_corpus_size"] = publish_bm25(
            lancedb_path=lancedb_path, bm25_path=bm25_path)
    return result


def drop_index(
    *,
    lancedb_path: Path | None = None,
    bm25_path: Path | None = None,
) -> None:
    """Delete the LanceDB store and BM25 index. Used by tests and reset scripts."""
    lancedb_path = lancedb_path or DEFAULT_LANCEDB_PATH
    bm25_path = bm25_path or DEFAULT_BM25_PATH
    if lancedb_path.exists():
        shutil.rmtree(lancedb_path)
    if bm25_path.exists():
        bm25_path.unlink()


def index_stats(*, lancedb_path: Path | None = None) -> dict[str, Any]:
    """Quick stats for the Ingest UI / debugging."""
    lancedb_path = lancedb_path or DEFAULT_LANCEDB_PATH
    if not lancedb_path.exists():
        return {"exists": False, "chunks": 0, "sources": 0}
    db = lancedb.connect(str(lancedb_path))
    if TABLE_NAME not in db.table_names():
        return {"exists": False, "chunks": 0, "sources": 0}
    table = db.open_table(TABLE_NAME)
    count = table.count_rows()
    rows = (table.search().select(["source_id"]).limit(count).to_arrow().to_pylist()
            if count else [])
    sources = {r["source_id"].split("#", 1)[0] for r in rows}
    return {"exists": True, "chunks": count, "sources": len(sources)}

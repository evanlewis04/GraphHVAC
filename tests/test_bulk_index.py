"""Bulk index updates preserve whole-source replacement and lexical publish boundaries."""
from __future__ import annotations

import pickle

import lancedb
import pytest

from scripts import ingest
from src.ingest.chunking import Chunk
from src.retrieval import index

VECTOR = [1.] + [0.] * (index.EMBED_DIM - 1)


def chunk(chunk_id, source_id, text):
    return Chunk(chunk_id, source_id, 0, text)


def test_bulk_update_keeps_untouched_sources_and_publishes_once(tmp_path):
    db = tmp_path / "lance"
    lex = tmp_path / "bm25.pkl"
    kwargs = {"lancedb_path": db, "bm25_path": lex}
    scope = "vendor's exhibit"
    initial = [chunk("retire", scope, "old data"), chunk("change", scope, "old content"),
               chunk("untouched", "peer", "peer value")]
    assert index.index_chunks(initial, [VECTOR] * 3, **kwargs)["bm25_corpus_size"] == 3
    old_payload = lex.read_bytes()

    new = [chunk("change", scope, "replacement content"), chunk("add", "fresh", "new value")]
    result = index.index_chunks(new, [VECTOR] * 2, **kwargs, rebuild_bm25=False)
    assert result == {"inserted": 2, "deleted": 2, "sources_touched": 2}
    assert lex.read_bytes() == old_payload
    assert index.publish_bm25(**kwargs) == 3

    table = lancedb.connect(str(db)).open_table(index.TABLE_NAME)
    rows = {r["chunk_id"]: r["content"] for r in table.to_arrow().to_pylist()}
    assert rows == {"change": "replacement content", "add": "new value", "untouched": "peer value"}
    payload = pickle.loads(lex.read_bytes())
    assert set(payload["chunk_ids"]) == set(rows)
    assert payload["lance_version"] == table.version


def test_failed_lexical_file_build_does_not_truncate_old_snapshot(tmp_path, monkeypatch):
    kwargs = {"lancedb_path": tmp_path / "lance", "bm25_path": tmp_path / "bm25.pkl"}
    index.index_chunks([chunk("a", "source", "real content")], [VECTOR], **kwargs)
    previous = kwargs["bm25_path"].read_bytes()

    def fail_after_writing(_payload, f):
        f.write(b"partial write")
        raise OSError("disk full")

    monkeypatch.setattr(index.pickle, "dump", fail_after_writing)
    with pytest.raises(OSError, match="disk full"):
        index.publish_bm25(**kwargs)
    assert kwargs["bm25_path"].read_bytes() == previous
    assert not list(tmp_path.glob(".bm25-*.tmp"))


def test_cli_defers_rebuild_until_all_batches_are_written(monkeypatch):
    calls = []
    embedded = []
    monkeypatch.setattr("sys.argv", ["ingest", "--batch-sources", "2", "--quiet"])
    monkeypatch.setattr(ingest, "_load_manifest", lambda _: [
        {"source_id": sid} for sid in ("a", "b", "c")
    ])
    monkeypatch.setattr(ingest, "load_for_entry", lambda entry, _: [entry["source_id"]])
    monkeypatch.setattr(ingest, "chunk_document", lambda sid: [chunk(sid, sid, "test")])
    monkeypatch.setattr(ingest, "enrich_chunks", lambda chunks, **kwargs: chunks)
    def embed_batch(chunks):
        embedded.append(tuple(c.source_id for c in chunks))
        return [VECTOR] * len(chunks)

    monkeypatch.setattr(ingest, "embed_chunks", embed_batch)
    monkeypatch.setattr(ingest, "log_step", lambda *args: None)
    monkeypatch.setattr(ingest, "index_stats", lambda: {"chunks": 3, "sources": 3})
    monkeypatch.setattr(ingest, "publish_bm25", lambda: calls.append("publish"))

    def index_batch(chunks, vectors, *, rebuild_bm25):
        assert not rebuild_bm25
        assert len(chunks) == len(vectors)
        calls.append(tuple(c.source_id for c in chunks))
        return {"inserted": len(chunks), "deleted": 0}

    monkeypatch.setattr(ingest, "index_chunks", index_batch)
    ingest.main()
    assert calls == [("a", "b"), ("c",), "publish"]
    assert embedded == [("a", "b"), ("c",)]

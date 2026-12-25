"""Embedding fallback tests: without a Voyage key, retrieval is exactly BM25,
and placeholder vectors never pass for real ones."""

from __future__ import annotations

import pickle
import random
import sqlite3

import pytest

from src.ingest import embed
from src.ingest.chunking import Chunk
from src.retrieval.index import index_chunks
from src.retrieval.search import retrieve

TEXTS = [
    "supplier price increase notice for condenser coils",
    "supplier lead time update for compressors and coils",
    "supplier supplier supplier coils coils quarterly coils review",
    "warranty return procedure for the zephyrine compressor",
    "technician onboarding checklist and safety training",
    "warehouse receiving steps for flammable refrigerant cylinders",
    "customer credit terms and collections policy",
    "branch opening hours during the holiday season",
]
CHUNKS = [
    Chunk(chunk_id=f"doc{i}:0000:x", source_id=f"doc{i}", ordinal=0, content=t)
    for i, t in enumerate(TEXTS)
]


@pytest.fixture(autouse=True)
def no_voyage(monkeypatch):
    monkeypatch.setenv("VOYAGE_API_KEY", "")


def _noise(seed: int) -> list[float]:
    rng = random.Random(seed)
    return [rng.uniform(-1, 1) for _ in range(embed.EMBED_DIM)]


def _search(tmp_path, vectors, query, k):
    paths = {"lancedb_path": tmp_path / "index.lancedb", "bm25_path": tmp_path / "bm25.pkl"}
    index_chunks(CHUNKS, vectors, **paths)
    return retrieve(query, k=k, **paths)


def test_adding_a_key_replaces_fallback_vectors(tmp_path, monkeypatch):
    cache = tmp_path / "cache.sqlite"
    zeros = [[0.0] * embed.EMBED_DIM] * len(CHUNKS)
    assert embed.embed_chunks(CHUNKS, cache_path=cache) == zeros

    sent = []

    def fake_voyage(texts, model):
        sent.extend(texts)
        return [[1.0] * embed.EMBED_DIM for _ in texts]

    monkeypatch.setattr(embed, "_voyage_available", lambda: True)
    monkeypatch.setattr(embed, "_voyage_embed", fake_voyage)
    real = [[1.0] * embed.EMBED_DIM] * len(CHUNKS)
    assert embed.embed_chunks(CHUNKS, cache_path=cache) == real
    assert sent == TEXTS
    # Real vectors are cached: a second run sends nothing.
    assert embed.embed_chunks(CHUNKS, cache_path=cache) == real
    assert sent == TEXTS


def test_placeholders_cached_by_earlier_versions_are_ignored(tmp_path):
    cache = tmp_path / "cache.sqlite"
    conn = sqlite3.connect(cache)
    conn.execute("CREATE TABLE embeddings (model TEXT, content_hash TEXT, vector BLOB)")
    conn.execute(
        "INSERT INTO embeddings VALUES (?, ?, ?)",
        (embed.DEFAULT_MODEL, embed._sha(TEXTS[0]), pickle.dumps(_noise(0))),
    )
    conn.commit()
    conn.close()
    assert embed.embed_chunks(CHUNKS[:1], cache_path=cache) == [[0.0] * embed.EMBED_DIM]


@pytest.mark.parametrize("index", ["fallback", "noise"])
def test_without_a_key_ranking_is_bm25(tmp_path, index):
    """Also holds for an index still full of an earlier version's placeholders."""
    if index == "fallback":
        vectors = embed.embed_chunks(CHUNKS, cache_path=tmp_path / "cache.sqlite")
    else:
        vectors = [_noise(i) for i in range(len(CHUNKS))]
    hits = _search(tmp_path, vectors, "supplier coils", k=len(CHUNKS))
    scores = [h.bm25_score for h in hits]
    assert scores == sorted(scores, reverse=True)
    assert {h.source_id for h in hits[:3]} == {"doc0", "doc1", "doc2"}


@pytest.mark.parametrize("term, source_id", [
    ("quarterly", "doc2"), ("zephyrine", "doc3"), ("onboarding", "doc4"),
    ("cylinders", "doc5"), ("credit", "doc6"), ("holiday", "doc7"),
])
def test_term_found_in_one_chunk_ranks_first(tmp_path, term, source_id):
    vectors = embed.embed_chunks(CHUNKS, cache_path=tmp_path / "cache.sqlite")
    hits = _search(tmp_path, vectors, term, k=1)
    assert hits[0].source_id == source_id

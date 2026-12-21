"""Local page index and bounded graph expansion for the two matched parts modes."""

from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from time import perf_counter

import numpy as np
from rank_bm25 import BM25Okapi

from src.retrieval.search import _tokenize, rank_hybrid

from . import store
from .model import PAGE_BUDGET, Request, Row


def _terms(text: str) -> Counter:
    # Keep hyphenated identifiers intact in the vector channel as well as their tokens.
    low = text.lower()
    return Counter(_tokenize(low) + re.findall(r"\b\w+(?:[./-]\w+)+\b", low))


class PageIndex:
    """Corpus-fitted latent semantic analysis. No network, weights or API keys.

    Use the eigendecomposition of the page Gram matrix to avoid a large term-by-term
    matrix. A small local collection can be rebuilt after an upload, once per snapshot.
    """

    def __init__(self, pages):
        self.ids = [f"{r['hash']}:{r['page']}" for r in pages]
        self.bm25 = BM25Okapi([_tokenize(r["content"]) for r in pages])
        counts = [_terms(r["content"]) for r in pages]
        self.vocab = {t: i for i, t in enumerate(sorted(set().union(*counts)))}
        matrix = np.stack([self._tf(row) for row in counts])
        self.idf = 1 + np.log((1 + len(pages)) / (1 + (matrix > 0).sum(axis=0)))
        matrix *= self.idf
        matrix /= np.maximum(1e-12, np.linalg.norm(matrix, axis=1, keepdims=True))
        values, vectors = np.linalg.eigh(matrix @ matrix.T)
        keep = np.flatnonzero(values > 1e-10)[-96:]
        self.space = matrix.T @ vectors[:, keep] / np.sqrt(values[keep])
        projected = matrix @ self.space
        self.chunks = {}
        for i, page in enumerate(pages):
            key = self.ids[i]
            self.chunks[key] = {
                "chunk_id": key,
                "source_id": page["hash"],
                "page_start": page["page"],
                "page_end": page["page"],
                "content": page["content"],
                "heading_path": [],
                "vector": projected[i].tolist(),
                "metadata_json": "{}",
            }

    def _tf(self, counts: Counter):
        vec = np.zeros(len(self.vocab))
        for term, freq in counts.items():
            if term in self.vocab:
                vec[self.vocab[term]] = 1 + np.log(freq)
        return vec

    def encode(self, query: str) -> list[float]:
        return ((self._tf(_terms(query)) * self.idf) @ self.space).tolist()

    def rank(self, text, live):
        allowed = dict.fromkeys(k for k in self.ids if self.chunks[k]["source_id"] in live)
        if not allowed:
            return []
        hits = rank_hybrid(
            text,
            self.chunks,
            self.bm25,
            self.ids,
            allowed.keys(),
            self.encode,
            k=PAGE_BUDGET,
            rerank=False,
        )
        return [hit.chunk_id for hit in hits]


@lru_cache(maxsize=2)
def _build(db_path: str, hashes: tuple[str, ...]):
    # Include the workspace and the full set of immutable versions in the cache key.
    # A database reconstructed with the same bytes has precisely the same pages.
    with store.connect() as db:
        pages = [
            r
            for r in db.execute("SELECT * FROM pages ORDER BY hash,page")
            if r["hash"] in hashes and _tokenize(r["content"])
        ]
    return PageIndex(pages) if pages else None


def warm() -> dict:
    start = perf_counter()
    with store.connect() as db:
        index = _build(str(store.path().resolve()), tuple(store.documents(db)))
    return {"pages": len(index.ids) if index else 0, "build_ms": (perf_counter() - start) * 1000}


def _read(db, sources, ids) -> list[Row]:
    if not ids:
        return []
    params = [piece for key in ids for piece in key.split(":")]
    clauses = " OR ".join("(hash=? AND page=?)" for _ in ids)
    return store.load_rows(db, sources, clauses, params)


def _direct(db, sources, live, req: Request) -> list[str]:
    """One reverse REPLACES lookup, then only FITS, APPROVED_FOR and STOCK on those parts."""
    root = store.load_rows(
        db, sources, "maker=? AND original=? AND relation='replaces'", (req.manufacturer, req.part)
    )
    root = [r for r in root if r.source.sha256 in live]
    candidates = sorted({r.part for r in root if r.applies(req.day) and r.value == "YES"})
    relevant = list(root)
    for part in candidates:
        neighbors = store.load_rows(
            db,
            sources,
            "maker=? AND part=? AND ((relation='fits' AND model=?) OR "
            "(relation IN ('approved_for','stock') AND branch=? AND (?='' OR supplier=?)))",
            (req.manufacturer, part, req.model, req.branch, req.supplier, req.supplier),
        )
        visible = [r for r in neighbors if r.source.sha256 in live]
        # A daily count cannot contradict a different day. Keep the nearest prior
        # observation per supplier only when no same-day count exists. Retain every
        # tied count and unresolved entry, so conflicting values remain visible.
        latest = {}
        for r in visible:
            if r.relation == "stock" and r.accepted and r.start <= req.day:
                latest[r.supplier] = max(r.start, latest.get(r.supplier, ""))
        relevant.extend(
            r
            for r in visible
            if r.relation != "stock" or r.issue or r.start == latest.get(r.supplier)
        )
    # Include unparsable rows which mention an exact requested identifier.
    uncertain = store.load_rows(
        db, sources, "maker=? AND issue<>'' AND relation=''", (req.manufacturer,)
    )
    keys = {req.part, *candidates}
    relevant.extend(
        r for r in uncertain if r.source.sha256 in live and keys.intersection(r.excerpt.split())
    )
    return list(dict.fromkeys(r.page_id for r in relevant))


def select(question: str, req: Request, graph: bool) -> tuple[list[Row], set[str], dict]:
    with store.connect() as db:
        sources = store.documents(db)
        live, disputed = store.current(db, sources, req.day)
        # Both modes receive the explicit manufacturer as a metadata filter.
        live = {sha for sha in live if sources[sha].manufacturer == req.manufacturer}
        index = _build(str(store.path().resolve()), tuple(sources))
        first = index.rank(question, live) if index else []
        second = []
        anchors = []
        use_graph = graph and req.task == "buy"
        if first and req.task == "buy":
            # Both arms can read the first-pass schedule and ask the same follow-up
            # about an exact candidate. Don't let broad wording bury that bulletin.
            roots = [
                r
                for r in _read(db, sources, first)
                if r.relation == "replaces" and r.original == req.part
            ]
            anchors = [r.page_id for r in roots]
            found = sorted({r.part for r in roots if r.applies(req.day) and r.value == "YES"})
            followup = " ".join(found[:3]) if found else f"{req.part} service bulletin replacement"
            second = index.rank(followup, live)
        # Reserve the first hit and discovered source pages, then fill from the
        # focused second pass. Both modes have the same final page limit.
        hybrid = list(dict.fromkeys(anchors + first[:1] + second + first))[:PAGE_BUDGET]
        direct = _direct(db, sources, live, req) if use_graph else []
        ids = list(dict.fromkeys(direct + hybrid))[:PAGE_BUDGET]
        info = {
            "hybrid_pages": hybrid,
            "direct_pages": direct,
            "selected_pages": ids,
            "passes": int(bool(first)) + int(bool(second)),
            "traversed": use_graph,
            "overflow": len(direct) > PAGE_BUDGET,
        }
        # Only the selected pages are passed on to the shared decision function.
        rows = [r for r in _read(db, sources, ids) if r.source.manufacturer == req.manufacturer]
        return rows, disputed, info

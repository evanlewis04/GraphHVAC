"""Benchmark real PDF extraction, staged indexing, and lexical scoring without API calls.

Run from the repository root:
  python -m scripts.benchmark_pdf_scale /path/to/generated/pdfs --sizes 120 1200 12000
Only run the benchmark against trusted locally generated PDFs.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from src.ingest.chunking import chunk_document
from src.ingest.loaders.pdf import load
from src.retrieval.index import EMBED_DIM, _tokenize, index_chunks, index_stats, publish_bm25


def _percentiles(values):
    ordered = sorted(values)
    return {
        name: round(ordered[math.ceil(n * len(ordered)) - 1] * 1000, 3)
        for name, n in [("p50_ms", 0.5), ("p95_ms", 0.95)]
    }


def _lexical(path):
    # Measure cold Python object deserialization, not OS disk-cache eviction.
    query = _tokenize("MER-0001-080A 208/230 V payment net unit purchase price")
    cold = []
    indexed = None
    timed = 30
    count = 5
    for _ in range(count):
        start = perf_counter()
        with path.open("rb") as f:
            indexed = pickle.load(f)["bm25"]
        scores = indexed.get_scores(query)
        scores.argmax()
        cold.append(perf_counter() - start)
    warm = []
    for _ in range(timed):
        start = perf_counter()
        indexed.get_scores(query).argmax()
        warm.append(perf_counter() - start)
    return {"cold_load_and_top1": {"observations": count, **_percentiles(cold)},
            "warm_top1": {"observations": timed, **_percentiles(warm)}}


def measure(files, batch_sources):
    # Fixed placeholder vector; this benchmark reports no vector quality or latency.
    vector = [1.] + [0.] * (EMBED_DIM - 1)
    parse_elapsed = 0.
    write_elapsed = 0.
    chunks_count = 0
    first_batch = None
    with TemporaryDirectory(prefix="graphhvac-scale-") as tmp:
        index = Path(tmp) / "lance"
        bm25 = Path(tmp) / "bm25.pkl"
        for offset in range(0, len(files), batch_sources):
            start = perf_counter()
            chunks = [
                c
                for p in files[offset:offset + batch_sources]
                for c in chunk_document(load(p, p.stem, {"bucket": "lab"})[0])
            ]
            parse_elapsed += perf_counter() - start
            if first_batch is None:
                touched = {p.stem for p in files[:10]}
                first_batch = [c for c in chunks if c.source_id in touched]
            start = perf_counter()
            result = index_chunks(chunks, [vector] * len(chunks), lancedb_path=index,
                                  bm25_path=bm25, rebuild_bm25=False)
            write_elapsed += perf_counter() - start
            assert result["deleted"] == 0
            chunks_count += len(chunks)
        start = perf_counter()
        assert publish_bm25(lancedb_path=index, bm25_path=bm25) == chunks_count
        publish_elapsed = perf_counter() - start
        changed = [replace(c, chunk_id=c.chunk_id + "-revision",
                           content=c.content + "\nSynthetic revision.") for c in first_batch]
        start = perf_counter()
        result = index_chunks(changed, [vector] * len(changed), lancedb_path=index,
                              bm25_path=bm25, rebuild_bm25=False)
        update_elapsed = perf_counter() - start
        assert result["deleted"] == len(changed)
        start = perf_counter()
        assert publish_bm25(lancedb_path=index, bm25_path=bm25) == chunks_count
        republish_elapsed = perf_counter() - start
        assert index_stats(lancedb_path=index)["sources"] == len(files)
        with bm25.open("rb") as f:
            final_ids = set(pickle.load(f)["chunk_ids"])
        assert all(c.chunk_id not in final_ids for c in first_batch)
        assert all(c.chunk_id in final_ids for c in changed)
        return {"pdfs": len(files), "chunks": chunks_count, "batch_sources": batch_sources,
                "extract_chunk_s": round(parse_elapsed, 3),
                "lance_write_s": round(write_elapsed, 3),
                "lexical_publish_s": round(publish_elapsed, 3),
                "changed_sources": result["sources_touched"],
                "incremental_lance_s": round(update_elapsed, 3),
                "lexical_republish_s": round(republish_elapsed, 3),
                **_lexical(bm25)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf_dir", type=Path)
    p.add_argument("--sizes", type=int, nargs="+", default=[120, 1200, 12000])
    p.add_argument("--batch-sources", type=int, default=128)
    args = p.parse_args()
    if args.batch_sources < 10 or min(args.sizes) < 10:
        p.error("sizes and batches must be >=10 for the replacement benchmark")
    files = sorted(args.pdf_dir.glob("*.pdf"))
    if len(files) < max(args.sizes):
        p.error(f"need {max(args.sizes)} PDFs; found {len(files)}")
    for n in args.sizes:
        print(json.dumps(measure(files[:n], args.batch_sources)), flush=True)


if __name__ == "__main__":
    main()

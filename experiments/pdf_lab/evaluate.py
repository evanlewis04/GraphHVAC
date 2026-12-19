"""Offline, page-level assessment of retrieval on synthetic PDF fixtures."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path
from statistics import mean
from time import perf_counter

MODES = ("lexical", "hybrid", "graph")


def load_gold(path: Path, overlay: Path | None = None):
    raw = path.read_bytes()
    manifest = json.loads(raw)
    if manifest.get("synthetic") is not True:
        raise ValueError("Only explicitly synthetic gold manifests are permitted")
    docs = {doc["document_id"]: doc["pages"] for doc in manifest["documents"]}
    corpus_fingerprint = hashlib.sha256(json.dumps(
        manifest["documents"], sort_keys=True, separators=(",", ":")
    ).encode()).hexdigest()
    cases = manifest["questions"]
    if overlay is not None:
        overlay_raw = overlay.read_bytes()
        fold = json.loads(overlay_raw)
        if fold["fixture_sha256"] != corpus_fingerprint:
            raise ValueError("Stress fold does not match the PDF fixture fingerprint")
        cases = fold["questions"]
        raw += b"\x00" + overlay_raw
    if not cases or len({case["id"] for case in cases}) != len(cases):
        raise ValueError("Gold cases must be nonempty with unique IDs")
    for case in cases:
        pages = [(e["document_id"], e["page"]) for e in case["evidence"]]
        if not pages or any(
            not isinstance(page, int) or isinstance(page, bool)
            or not 1 <= page <= docs.get(doc_id, 0)
            for doc_id, page in pages
        ):
            raise ValueError(f"Invalid evidence pages in {case['id']}")
        explicit_cutoff(case)
    return cases, hashlib.sha256(raw).hexdigest()


def explicit_cutoff(case):
    value = case.get("as_of")
    if value is None:
        # The fixture drafts use two unambiguous phrasings; no fuzzy date parsing.
        match = re.match(r"(?:as of|on) (\d{4}-\d{2}-\d{2})(?:[^0-9]|$)",
                         case["question"], re.IGNORECASE)
        value = match.group(1) if match else None
    if value is not None:
        if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError(f"Invalid as_of for {case['id']}")
        date.fromisoformat(value)
    return value


def score(case, hits, abstained=None):
    """Abstained=None means the policy is not available; absence of hits is separate."""
    gold = {(e["document_id"], e["page"]) for e in case["evidence"]}
    required_sources = {doc for doc, _ in gold}
    covered = set()
    reciprocal_rank = 0.0
    for rank, hit in enumerate(hits, 1):
        if hit.page_range is None:
            continue
        start, end = hit.page_range
        matching = {(doc, page) for doc, page in gold
                    if doc == hit.source_id and start <= page <= end}
        if matching and not reciprocal_rank:
            reciprocal_rank = 1 / rank
        covered.update(matching)
    returned = {hit.source_id for hit in hits}
    expected_abstention = case["kind"] == "abstain"
    return {
        "source_recall": len(required_sources & returned) / len(required_sources),
        "all_sources": required_sources <= returned,
        "page_recall": len(covered) / len(gold),
        "all_pages": covered == gold,
        "reciprocal_rank": reciprocal_rank,
        "no_hits": not hits,
        "expected_abstention": expected_abstention,
        "abstained": abstained,
        "abstention_correct": None if abstained is None else abstained == expected_abstention,
    }


def summarize(rows):
    if not rows:
        return {}
    latencies = sorted(row["latency_ms"] for row in rows)
    answerable = [r for r in rows if not r["expected_abstention"]]
    no_answer = [r for r in rows if r["expected_abstention"]]
    def fraction(group, key):
        values = [r[key] for r in group if r[key] is not None]
        return mean(values) if values else None

    return {
        "n": len(rows), "n_answerable": len(answerable), "n_unanswerable": len(no_answer),
        "source_recall": fraction(rows, "source_recall"),
        "all_sources_rate": fraction(rows, "all_sources"),
        "page_recall": fraction(rows, "page_recall"),
        "all_pages_rate": fraction(rows, "all_pages"),
        "all_pages_answerable_rate": fraction(answerable, "all_pages"),
        "mrr_first_evidence_page": fraction(rows, "reciprocal_rank"),
        "no_hit_unanswerable_rate": fraction(no_answer, "no_hits"),
        "abstention_unanswerable_rate": fraction(no_answer, "abstained"),
        "false_abstention_answerable_rate": fraction(answerable, "abstained"),
        "latency_p50_ms": latencies[math.ceil(.50 * len(latencies)) - 1],
        "latency_p95_ms": latencies[math.ceil(.95 * len(latencies)) - 1],
    }


def run(cases, search, *, k=5, modes=MODES, abstain=None):
    """Time indexed search only. One unmeasured query per mode warms caches."""
    for mode in modes:
        search(cases[0]["question"], mode, k + 1, explicit_cutoff(cases[0]))
    rows = []
    for case in cases:
        cutoff = explicit_cutoff(case)
        for mode in modes:
            start = perf_counter()
            found = search(case["question"], mode, k, cutoff)
            ms = (perf_counter() - start) * 1000
            abstained = abstain(case["question"], found) if abstain is not None else None
            rows.append({"id": case["id"], "slice": case["kind"], "mode": mode,
                         "as_of": cutoff, "latency_ms": ms, **score(case, found, abstained)})
    groups = {}
    for mode in modes:
        group = [r for r in rows if r["mode"] == mode]
        groups[mode] = {"overall": summarize(group), "slices": {
            kind: summarize([r for r in group if r["slice"] == kind])
            for kind in sorted({r["slice"] for r in group})
        }}
    return rows, groups


def main():
    from src.retrieval.search import retrieve

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gold", type=Path)
    parser.add_argument("--stress-fold", type=Path,
                        help="Use only separately authored questions for this exact fixture.")
    parser.add_argument("--index-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True,
                        help="Output base without extension; writes JSON and per-case CSV.")
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    if not 1 <= args.k <= 20:
        parser.error("--k must be between 1 and 20")
    from src.retrieval.index import DEFAULT_BM25_PATH, DEFAULT_LANCEDB_PATH
    bm25 = args.index_dir / DEFAULT_BM25_PATH.name
    lance = args.index_dir / DEFAULT_LANCEDB_PATH.name
    if not bm25.is_file() or not lance.is_dir():
        parser.error(f"Expected isolated index paths: {bm25} and {lance}")
    cases, gold_digest = load_gold(args.gold, args.stress_fold)
    corpus = json.loads(args.gold.read_bytes())
    def search(q, mode, k, cutoff):
        return retrieve(q, strategy=mode, k=k, rerank=False, as_of=cutoff,
                        lancedb_path=lance, bm25_path=bm25)
    rows, groups = run(cases, search, k=args.k)
    report = {"gold_sha256": gold_digest, "k": args.k, "n_cases": len(cases),
              "corpus_documents": len(corpus["documents"]),
              "corpus_pages": sum(doc["pages"] for doc in corpus["documents"]),
              "n_cutoff_cases": sum(explicit_cutoff(case) is not None for case in cases),
              "case_origin": ("separately authored questions, same synthetic PDFs"
                              if args.stress_fold else "generator-supplied synthetic questions"),
              "limitations": [
                  "Synthetic fixture benchmark, not independent production accuracy.",
                  "Latency is nearest-rank warm indexed retrieval only, no API or LLM generation.",
                  "Page coverage is not factual correctness or citation entailment.",
                  "Abstention is unmeasured without a shared answer policy; no-hit is not abstention.",
              ], "modes": groups}
    json_path = args.output.with_suffix(".json")
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with args.output.with_suffix(".csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(json_path)


if __name__ == "__main__":
    main()

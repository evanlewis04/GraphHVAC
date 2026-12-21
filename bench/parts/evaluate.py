"""Run a paired, offline evaluation against the normal HTTP endpoints."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import tempfile
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

from .corpus import SPLITS, families
from .fixtures import ROOT, fingerprint, verified
from .offline import isolate, upload
from .questions import questions


def code_hash():
    paths = [*Path("src").rglob("*.py"), *Path("bench/parts").glob("*.py")]
    digest = hashlib.sha256()
    for p in sorted(paths):
        digest.update(p.as_posix().encode())
        digest.update(p.read_text(encoding="utf-8").encode())
    return digest.hexdigest()


def evaluate(split, root):
    isolate(root)
    from fastapi.testclient import TestClient

    from bench.parts.offline import evaluation_app
    from src.parts.search import warm
    from src.parts import store

    from .score import MODES, independent_lines, score, summarize, times

    pack = verified(split)
    expected = [q for f in families(split) for q in questions(f)]
    assert len(expected) == len({q["question"] for q in expected})
    evidence = independent_lines(pack)
    for q in expected:
        missing = set(q["required"]) - evidence.keys()
        if missing:
            raise ValueError(f"Printed evidence absent for {q['id']}: {missing}")
    print(
        f"Verified {len(pack)} PDFs and {len(evidence)} printed rows with pdfplumber.", flush=True
    )
    ingestion = Counter()
    imports = []
    results = []
    with TestClient(evaluation_app()) as client:
        for name, data in sorted(pack.items()):
            start = perf_counter()
            record = upload(client, data)
            imports.append((perf_counter() - start) * 1000)
            assert (
                record["state"] == "imported"
                and record["source"]["sha256"] == hashlib.sha256(data).hexdigest()
            )
            ingestion.update(record["timing_ms"])
            ingestion.update(
                documents=1,
                pages=record["pages"],
                assertions=record["added"],
                review_rows=len(record["issues"]),
            )
        index = warm()
        index_bytes = store.path().stat().st_size
        print(
            f"Indexed {index['pages']} pages. Comparing {len(expected)} paired questions.",
            flush=True,
        )
        for i, case in enumerate(expected):
            pair = {"expected": case}
            for mode in MODES[:: (-1 if i % 2 else 1)]:
                payload = {"mode": mode, "question": case["question"]}
                start = perf_counter()
                result = client.post("/chat", json=payload)
                took = 1000 * (perf_counter() - start)
                result.raise_for_status()
                response = result.json()
                trace = response["evidence"]["retrieval"]
                assert len(trace.get("selected_pages", [])) <= 8 and trace.get("passes", 0) <= 2
                pair[mode] = score(case, response, evidence, took)
            results.append(pair)
    summary = summarize(results)
    summary.update(
        split=split,
        pdf_set_sha256=fingerprint(pack),
        code_sha256=code_hash(),
        runtime={
            "python": platform.python_version(),
            "os": platform.system(),
            **{x: version(x) for x in ("numpy", "pymupdf", "pdfplumber", "reportlab", "rank-bm25")},
        },
        index={
            **{k: round(v, 3) for k, v in ingestion.items()},
            "hybrid_build_ms": round(index["build_ms"], 3),
            "input_pdf_bytes": sum(map(len, pack.values())),
            "workspace_sqlite_bytes": index_bytes,
            "total_upload_ms": round(sum(imports), 3),
            "per_upload": times(imports),
        },
    )
    return summary, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="graph-parts-") as root:
        summary, results = evaluate(args.split, Path(root))
    args.out.mkdir(exist_ok=True, parents=True)
    target = args.out / args.split
    target.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    target.with_suffix(".jsonl").write_text(
        "".join(json.dumps(pair) + "\n" for pair in results), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if not k.startswith("by_")}, indent=2))
    print(f"Full results: {target.with_suffix('.jsonl')}")


if __name__ == "__main__":
    main()

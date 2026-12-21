"""Exploratory diagnostic after the primary results were locked. Re-rank the same pool using literal ID matches.

Run as python -m scripts.parts_exact_probe. The primary comparison stays unchanged.
No graph traversal, extra document reads or labels are used to rank pages.
"""

from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path
from unittest.mock import patch

from bench.parts.offline import isolate, upload


def literal_rank(self, text, live):
    """Promote exact hyphenated identifiers, ignoring dates. Preserve hybrid tie order."""
    from src.retrieval.search import rank_hybrid

    allowed = dict.fromkeys(k for k in self.ids if self.chunks[k]["source_id"] in live)
    if not allowed:
        return []
    hits = rank_hybrid(
        text, self.chunks, self.bm25, self.ids, allowed.keys(), self.encode, k=25, rerank=False
    )

    def codes(s):
        return {
            t
            for t in re.findall(r"\b[A-Z0-9]+(?:-[A-Z0-9]+)+\b", s.upper())
            if re.search("[A-Z]", t)
        }

    terms = codes(text)
    ranked = sorted(hits, key=lambda hit: -len(terms & codes(self.chunks[hit.chunk_id]["content"])))
    return [hit.chunk_id for hit in ranked[:8]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "vault"), nargs="?", default="dev")
    parser.add_argument("--out", type=Path, default=Path(".graph-local/review"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="parts-literal-") as root:
        isolate(Path(root))
        from fastapi.testclient import TestClient

        from bench.parts.corpus import families
        from bench.parts.fixtures import verified
        from bench.parts.questions import questions
        from bench.parts.score import independent_lines, score
        from bench.parts.offline import evaluation_app
        from src.parts.search import PageIndex

        pack = verified(args.split)
        truth = independent_lines(pack)
        cases = [
            q for family in families(args.split) for q in questions(family) if q["task"] == "buy"
        ]
        rows = []
        # The patch is scoped to this one diagnostic process, with no change to src/.
        with TestClient(evaluation_app()) as client, patch.object(PageIndex, "rank", literal_rank):
            for _, data in sorted(pack.items()):
                upload(client, data)
            for case in cases:
                result = client.post(
                    "/chat", json={"mode": "parts_hybrid", "question": case["question"]}
                )
                result.raise_for_status()
                assert not result.json()["evidence"]["retrieval"].get("traversed", False)
                rows.append(score(case, result.json(), truth, 0))
        summary = {
            "split": args.split,
            "exploratory": True,
            "matched": [sum(r["correct"] for r in rows), len(rows)],
            "all_required": [
                sum(r["complete"] for r in rows),
                sum(bool(q["required"]) for q in cases),
            ],
            "unsupported": [sum(r["unsupported"] for r in rows), len(rows)],
            "recommendations": sum(r["recommended"] for r in rows),
            "correct_review": [
                sum(r["correct"] for q, r in zip(cases, rows) if q["status"] == "review"),
                sum(q["status"] == "review" for q in cases),
            ],
            "misses": [
                {
                    "id": q["id"],
                    "expected": q["reason"],
                    "returned": r["reason"],
                    "missing": r["missing"],
                }
                for q, r in zip(cases, rows)
                if not r["correct"] or r["missing"]
            ],
        }
        args.out.mkdir(exist_ok=True, parents=True)
        (args.out / f"exact-{args.split}.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )
        print({k: v for k, v in summary.items() if k != "misses"})


if __name__ == "__main__":
    main()

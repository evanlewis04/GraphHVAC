"""Measure maintaining just the three SQLite relationship indexes on identical uploads.

Fresh temporary stores only. The no-index schema still retains all assertions, the page
index and conflict checking. No questions, model calls, changes to product code or labels.
"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

from bench.parts.fixtures import ROOT, fingerprint, verified
from bench.parts.offline import isolate, upload

KEYS = {"old_part", "new_part", "uncertain"}


def measure(pack, indexed):
    with tempfile.TemporaryDirectory(prefix="parts-index-") as root:
        isolate(Path(root))
        from fastapi.testclient import TestClient

        from src.api.main import app
        from src.config import load_settings
        from src.parts import store

        load_settings.cache_clear()
        schema = store._SCHEMA
        if not indexed:
            schema, removed = re.subn(
                r"(?m)^CREATE INDEX IF NOT EXISTS (old_part|new_part|uncertain) .+;$", "", schema
            )
            assert removed == len(KEYS)
        digest = hashlib.sha256()
        elapsed = writes = 0.0
        with patch.object(store, "_SCHEMA", schema), TestClient(app) as client:
            for _, data in sorted(pack.items()):
                before = perf_counter()
                record = upload(client, data)
                elapsed += 1000 * (perf_counter() - before)
                writes += record.pop("timing_ms")["graph_write"]
                digest.update(json.dumps(record, sort_keys=True).encode())
            with store.connect() as db:
                keys = {row[1] for row in db.execute("PRAGMA index_list(assertions)")}
                assert keys == (KEYS | {"evidence"} if indexed else {"evidence"})
        return {
            "upload_ms": round(elapsed, 3),
            "write_checks_ms": round(writes, 3),
            "sqlite_bytes": store.path().stat().st_size,
            "records_sha256": digest.hexdigest(),
        }


def main():
    pack = verified("test")
    pairs = []
    for i in range(4):
        arms = ["page_only", "indexed"]
        if i % 2:
            arms.reverse()
        pair = {name: measure(pack, name == "indexed") for name in arms}
        pairs.append(pair)
        print(f"Completed pair {i + 1} of 4 ({', '.join(arms)}).", flush=True)
    digests = {r["records_sha256"] for pair in pairs for r in pair.values()}
    if len(digests) != 1:
        raise ValueError("Upload results differ between runs.")
    deltas = {}
    for key in ("upload_ms", "write_checks_ms", "sqlite_bytes"):
        diff = [p["indexed"][key] - p["page_only"][key] for p in pairs]
        deltas[key] = {
            "min": round(min(diff), 3),
            "median": round(median(diff), 3),
            "max": round(max(diff), 3),
        }
    output = {
        "split": "test",
        "exploratory": True,
        "pdf_set_sha256": fingerprint(pack),
        "documents_per_store": len(pack),
        "compared_indexes": sorted(KEYS),
        "paired_difference_indexed_minus_page_only": deltas,
        "pairs_in_run_order": pairs,
    }
    target = ROOT / "review" / "index-probe.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(deltas)


if __name__ == "__main__":
    main()

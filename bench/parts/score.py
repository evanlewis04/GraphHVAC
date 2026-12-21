"""Scoring has no dependency on the production parser, traversal or decision code."""

from __future__ import annotations

import hashlib
import math
from collections import Counter
from io import BytesIO
from statistics import median

import pdfplumber

MODES = ("parts_hybrid", "parts_graph")


def independent_lines(pack: dict[str, bytes]) -> dict[tuple, tuple]:
    """Read the original bytes with pdfplumber, independently of the MuPDF product reader."""
    evidence = {}
    for content in pack.values():
        digest = hashlib.sha256(content).hexdigest()
        with pdfplumber.open(BytesIO(content)) as doc:
            for n, page in enumerate(doc.pages, 1):
                lines = [line.split() for line in page.extract_text().splitlines()]
                (meta,) = [row for row in lines if row[0] == "Document"]
                (headings,) = [row for row in lines if row[0] == "Line"]
                (auth,) = [row for row in lines if row[0] == "Manufacturer" and row[2] == "Issuer"]
                for row in lines:
                    if not row[0].isdecimal():
                        continue
                    key = (meta[1], int(meta[3]), n, row[0])
                    if key in evidence:
                        raise ValueError(f"Ambiguous printed reference {key}")
                    values = [row[0], " ".join(row[1:])] if headings == ["Line", "Notice"] else row
                    evidence[key] = (
                        digest,
                        " ".join(row),
                        dict(zip(headings, values, strict=True)),
                        auth[1],
                        auth[3],
                        auth[5],
                    )
    return evidence


def score(case, response, evidence, latency_ms):
    answer = response["evidence"]
    actual = {k: answer[k] for k in ("status", "reason", "part", "supplier", "units")}
    correct = all(case[k] == v for k, v in actual.items())
    recommends = actual["status"] == "supported"
    unsupported = recommends and (
        case["status"] != "supported" or any(case[k] != actual[k] for k in ("part", "supplier"))
    )
    cited = set()
    bad = []
    for c in response["citations"]:
        r = c["record"]
        s = r["source"]
        key = (s["doc_id"], s["revision"], r["page"], r["line"])
        verified = (
            c["source_id"] == s["doc_id"]
            and c["page_range"] == [r["page"]] * 2
            and c["snippet"] == r["excerpt"]
            and f"[{c['id']}]" in response["answer"]
            and f"{s['sha256']}:{r['page']}" in answer["retrieval"]["selected_pages"]
            and evidence.get(key)
            == (
                s["sha256"],
                " ".join(r["excerpt"].split()),
                r["cells"],
                s["manufacturer"],
                s["issuer"],
                s["effective"],
            )
        )
        if verified:
            cited.add(key)
        else:
            bad.append(key)
    required = set(case["required"])
    missing = sorted(required - cited)
    return {
        **actual,
        "correct": correct,
        "complete": bool(required) and not missing and not bad,
        "recommended": recommends,
        "unsupported": unsupported,
        "cited": sorted(cited),
        "missing": missing,
        "invalid": bad,
        "latency_ms": round(latency_ms, 3),
        "selected_pages": answer["retrieval"].get("selected_pages", []),
    }


def _paired(rows):
    h, g = MODES
    verdicts = Counter((r[h]["correct"], r[g]["correct"]) for r in rows)
    return {
        "both_right": verdicts[True, True],
        "graph_only": verdicts[False, True],
        "hybrid_only": verdicts[True, False],
        "both_wrong": verdicts[False, False],
    }


def _counts(rows, mode):
    cited = [r for r in rows if r["expected"]["required"]]
    reviews = [r for r in rows if r["expected"]["status"] == "review"]
    rec = [r for r in rows if r[mode]["recommended"]]
    return {
        "matched": [sum(r[mode]["correct"] for r in rows), len(rows)],
        "all_required": [sum(r[mode]["complete"] for r in cited), len(cited)],
        "correct_review": [sum(r[mode]["correct"] for r in reviews), len(reviews)],
        "unsupported": [sum(r[mode]["unsupported"] for r in rows), len(rows)],
        "wrong_per_recommendation": [sum(r[mode]["unsupported"] for r in rec), len(rec)],
        "without_full_proof": [sum(not r[mode]["complete"] for r in rec), len(rec)],
        "invalid_citations": sum(len(r[mode]["invalid"]) for r in rows),
    }


def _summary(rows):
    return {"paired": _paired(rows), **{m: _counts(rows, m) for m in MODES}}


def times(samples):
    return {
        "p50_ms": round(median(samples), 3),
        "p95_ms": round(sorted(samples)[math.ceil(len(samples) * 0.95) - 1], 3),
    }


def summarize(rows):
    h, g = MODES
    buy = [r for r in rows if r["expected"]["task"] == "buy"]
    other = [r for r in rows if r["expected"]["task"] != "buy"]
    decisions, lookups = _summary(buy), _summary(other)
    latency = {m: times([r[m]["latency_ms"] for r in rows]) for m in MODES}

    def rate(mode, key):
        n, d = decisions[mode][key]
        return n / d

    def breakdown(key):
        return {
            val: _summary([r for r in rows if r["expected"][key] == val])
            for val in sorted({r["expected"][key] for r in rows})
        }

    gates = {
        "no_unsupported": decisions[g]["unsupported"][0] == 0,
        "no_lookup_regressions": lookups["paired"]["hybrid_only"] == 0,
        "appropriate_abstention_ge_90": rate(g, "correct_review") >= 0.9,
        "accuracy_gain_ge_10pp": rate(g, "matched") - rate(h, "matched") >= 0.1,
        "citation_gain_ge_10pp": rate(g, "all_required") - rate(h, "all_required") >= 0.1,
        "graph_p95_lt_1s": latency[g]["p95_ms"] < 1000,
    }
    return {
        "all": _summary(rows),
        "substitutions": decisions,
        "ordinary": lookups,
        "latency": latency,
        "gates": gates,
        "by_status": breakdown("status"),
        "by_scenario": breakdown("scenario"),
        "by_family": breakdown("family"),
    }

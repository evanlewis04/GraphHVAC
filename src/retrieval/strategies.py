"""Deterministic comparison strategies. These paths never call a model."""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import date

_LABELS = {
    "legacy": "Legacy retrieval",
    "lexical": "BM25 + exact identifiers",
    "hybrid": "Offline hybrid (BM25 + character similarity)",
    "graph": "Offline hybrid + typed document links",
}
_ID = re.compile(r"\b[A-Z][A-Z0-9]*-[A-Z0-9]+(?:-[A-Z0-9]+)+\b", re.I)
_DATE = r"(\d{4}-\d{2}-\d{2})"
_PUB = re.compile(r"(?im)^\s*(?:signed|snapshot|draft dated|issued|published)\s+" + _DATE)
_AMENDS = re.compile(r"(?im)^\s*amends executed agreement\s+([A-Z0-9-]+)\b")
_DRAFT = re.compile(r"(?im)^\s*(?:draft proposal|draft only)\b")


def retrieval_strategy_label(strategy: str) -> str:
    if strategy not in _LABELS:
        raise ValueError(f"unsupported retrieval strategy: {strategy}")
    return _LABELS[strategy]


def _ids(text):
    return {s.upper() for s in _ID.findall(text)}


def _grams(text):
    words = re.findall(r"[a-z0-9]+", text.casefold())
    return Counter(w[i:i+3] for w in words for i in range(len(w)-2))


def _dated(row):
    meta = json.loads(row["metadata_json"])
    raw = meta.get("observed_at") or meta.get("doc_date")
    if not raw:
        m = _PUB.search(row["content"])
        raw = m.group(1) if m else None
    try:
        return date.fromisoformat(str(raw)[:10]) if raw else None
    except ValueError:
        return None


def rank_comparison(query, chunks, allowed, bm_scores, strategy, as_of, k):
    """Return ranked IDs, score map, and explicit expansion evidence."""
    cutoff = date.fromisoformat(as_of) if as_of else None
    q_ids = _ids(query)
    qgrams = _grams(query) if strategy != "lexical" else Counter()
    qnorm = math.sqrt(sum(v*v for v in qgrams.values()))
    lexical, chars, exact, eligible = {}, {}, {}, {}
    for cid in sorted(allowed):
        row = chunks[cid]
        if cutoff:
            published = _dated(row)
            if published is None or published > cutoff:
                continue
        if strategy == "graph" and _DRAFT.search(row["content"]):
            continue
        eligible[cid] = row
        exact[cid] = len(q_ids & _ids(row["content"] + " " + row["source_id"]))
        sc = bm_scores.get(cid, 0)
        if sc > 0 or exact[cid]:
            lexical[cid] = sc
        if qnorm:
            cg = _grams(row["content"])
            dot = sum(v*cg[g] for g, v in qgrams.items())
            if dot:
                chars[cid] = dot / (qnorm * math.sqrt(sum(v*v for v in cg.values())))
    lex = sorted(lexical, key=lambda c: (-exact[c], -lexical[c], c))
    if strategy == "lexical":
        if q_ids and lex and exact[lex[0]]:
            lex = [c for c in lex if exact[c]]
        return lex[:k], lexical, {}
    ranked_chars = sorted(chars, key=lambda c: (-chars[c], c))
    score = defaultdict(float)
    for rank in (lex[:50], ranked_chars[:50]):
        for i,cid in enumerate(rank, 1):
            score[cid] += 1/(60+i)
    ranked = sorted(score, key=lambda c: (-exact[c], -score[c], c))
    if q_ids and ranked and exact[ranked[0]]:
        # Named SKU queries should not fall through to another branch's SKU
        # merely to fill k. Explicit graph joins still work below.
        ranked = [c for c in ranked if exact[c]]
    if strategy != "graph":
        return ranked[:k], score, {}
    sources = defaultdict(list)
    reverse = defaultdict(list)
    explicit = {}
    for cid, row in eligible.items():
        sid = row["source_id"].upper()
        sources[sid].append(cid)
        target = _AMENDS.search(row["content"])
        if target:
            explicit[cid] = target.group(1).upper()
            reverse[explicit[cid]].append(cid)
    output, edges = [], {}
    for rank, seed in enumerate(ranked):
        if seed in output:
            continue
        output.append(seed)
        src = eligible[seed]["source_id"].upper()
        additions = [(c, "AMENDED_BY") for c in reverse.get(src, ())]
        if seed in explicit:
            linked = sorted(sources.get(explicit[seed], ()), key=lambda c: (-score.get(c, 0), c))
            additions += [(c, "AMENDS") for c in linked[:1]]
        # Only explicit links, from top two seed candidates, one added per seed.
        if rank < 2:
            for candidate, relation in additions:
                if candidate not in output and len(output) < k:
                    output.append(candidate)
                    score.setdefault(candidate, 0.0)
                    edges[candidate] = {"graph_relation": relation, "graph_seed_source_id": eligible[seed]["source_id"]}
                    break
        if len(output) >= k:
            break
    return output[:k], score, edges

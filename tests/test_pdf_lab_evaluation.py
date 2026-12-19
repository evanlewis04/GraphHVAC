import json
from types import SimpleNamespace

import pytest

from experiments.pdf_lab.evaluate import explicit_cutoff, load_gold, run, score


def hit(doc, pages):
    return SimpleNamespace(source_id=doc, page_range=pages)


def cases():
    return [{"id": "multi", "kind": "cross-document", "question": "test",
             "evidence": [{"document_id": "CAT", "page": 2},
                          {"document_id": "INV", "page": 1}]},
            {"id": "unknown", "kind": "abstain", "question": "unknown",
             "evidence": [{"document_id": "SOP", "page": 1}]}]


def test_page_metric_does_not_confuse_correct_source_with_correct_page():
    record = score(cases()[0], [hit("CAT", (1, 1)), hit("INV", (1, 2))])
    assert record["all_sources"] and not record["all_pages"]
    assert record["page_recall"] == record["reciprocal_rank"] == .5
    assert record["abstention_correct"] is None


def test_unanswerable_separates_abstention_from_retrieval():
    rows, groups = run(cases(), lambda q, m, k, cutoff: [hit("SOP", (1, 1))],
                       modes=("graph",), abstain=lambda q, hits: q == "unknown")
    s = groups["graph"]["overall"]
    assert s["n_answerable"] == s["n_unanswerable"] == 1
    assert s["no_hit_unanswerable_rate"] == 0
    assert s["abstention_unanswerable_rate"] == 1
    assert s["false_abstention_answerable_rate"] == 0
    assert all(r["abstention_correct"] for r in rows)


def test_reject_non_synthetic_invalid_pages(tmp_path):
    p = tmp_path / "gold.json"
    p.write_text(json.dumps({"synthetic": False}))
    with pytest.raises(ValueError, match="synthetic"):
        load_gold(p)
    p.write_text(json.dumps({"synthetic": True, "documents": [
        {"document_id": "CAT", "pages": 1}, {"document_id": "INV", "pages": 1}
    ], "questions": [cases()[0]]}))
    with pytest.raises(ValueError, match="Invalid evidence"):
        load_gold(p)


def test_as_of_is_applied_identically_across_strategies():
    saw = []
    sample = cases()[0] | {'question': 'As of 2026-05-28, what is the price?'}
    rows, _ = run([sample], lambda q, m, k, cutoff: saw.append((m, cutoff)) or [])
    assert {mode for mode, as_of in saw} == {'lexical', 'hybrid', 'graph'}
    assert {as_of for mode, as_of in saw} == {'2026-05-28'}
    assert all(row['as_of'] == '2026-05-28' for row in rows)
    assert explicit_cutoff(sample | {'as_of': '2026-04-02'}) == '2026-04-02'
    with pytest.raises(ValueError):
        explicit_cutoff(sample | {'as_of': '2026-02-29'})

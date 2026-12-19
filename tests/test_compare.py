"""Verify the comparison entry point without network or model calls."""
import hashlib
from types import SimpleNamespace

from fastapi.testclient import TestClient

from src.api.main import create_app
from src.retrieval import search


def test_compare_uses_same_inputs_for_three_strategies(monkeypatch, tmp_path):
    root = tmp_path / "synthetic"
    root.mkdir()
    source = root / "M-0001-CAT.pdf"
    source.write_bytes(b"%PDF-1.4 fixture")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    monkeypatch.setenv("GRAPH_COMPARE_PDF_ROOT", str(root))
    calls = []
    snapshot = SimpleNamespace(generation="test-v1")
    monkeypatch.setattr(search, "comparison_snapshot", lambda: snapshot)

    def retrieve(question, **opts):
        calls.append((question, opts))
        if opts["strategy"] == "hybrid":
            return []
        return [SimpleNamespace(
            source_id="M-0001-CAT", page_range=(2, 2), snippet="Example evidence.",
            metadata={"source_sha256": digest, "graph_relation":
                      "AMENDS" if opts["strategy"] == "graph" else None},
        )]

    monkeypatch.setattr(search, "retrieve", retrieve)
    monkeypatch.setattr(search, "retrieval_strategy_label", lambda mode: f"label: {mode}", raising=False)
    client = TestClient(create_app())
    response = client.post("/compare", json={"question": "  part test  ", "as_of": "2026-06-15"})
    assert response.status_code == 200
    data = response.json()
    assert data["kind"] == "retrieval_only"
    assert data["index_generation"] == "test-v1"
    assert calls == [("part test", {"k": 5, "rerank": False, "strategy": mode, "as_of": "2026-06-15", "snapshot": snapshot})
                     for mode in ("lexical", "hybrid", "graph")]
    assert [r["status"] for r in data["results"]] == ["found", "no_evidence", "found"]
    assert data["results"][0]["hits"][0]["pdf_url"] == f"/compare/source/M-0001-CAT?sha={digest}#page=2"
    assert data["results"][2]["hits"][0]["relationship"] == "AMENDS"
    assert client.get(f"/compare/source/M-0001-CAT?sha={digest}").headers["content-type"] == "application/pdf"
    assert client.get("/compare/source/M-0002-CAT").status_code == 404
    assert client.get("/compare/source/other").status_code == 404
    source.write_bytes(b"%PDF-1.4 changed")
    assert client.get(f"/compare/source/M-0001-CAT?sha={digest}").status_code == 409


def test_compare_keeps_other_results_when_a_mode_fails(monkeypatch):
    monkeypatch.setattr(search, "comparison_snapshot", lambda: SimpleNamespace(generation="test"))

    def retrieve(question, **opts):
        if opts["strategy"] == "graph":
            raise RuntimeError("private details")
        return []

    monkeypatch.setattr(search, "retrieve", retrieve)
    monkeypatch.setattr(search, "retrieval_strategy_label", lambda mode: mode, raising=False)
    client = TestClient(create_app())
    response = client.post("/compare", json={"question": "test"})
    assert [r["status"] for r in response.json()["results"]] == ["no_evidence", "no_evidence", "error"]
    assert "private details" not in response.text
    assert client.post("/compare", json={"question": "   "}).status_code == 422
    assert client.post("/compare", json={"question": "test", "as_of": "bad"}).status_code == 422
    assert client.post("/compare", json={"question": "test", "mode": "legacy"}).status_code == 422
    assert 'id="compare-dialog"' in client.get("/").text
    assert "showModal" in client.get("/compare.js").text

def test_compare_never_mixes_unpublished_indexes(monkeypatch):
    def fail():
        raise search.ComparisonSnapshotError("private disk details")
    monkeypatch.setattr(search, "comparison_snapshot", fail)
    response = TestClient(create_app()).post("/compare", json={"question": "test"})
    assert response.status_code == 503
    assert "private disk details" not in response.text

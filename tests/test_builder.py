"""Wiki builder: citation validation and the page cache."""

from __future__ import annotations

from src.structure import builder

TICKET = "ticket-counter-notes-2026-q4#CN-2026Q4-014:0000:edeb7f9038"


def test_validation_covers_ids_with_a_hash():
    assert builder._validate(f"Text [{TICKET}]", {TICKET}) == []
    warnings = builder._validate(f"Text [{TICKET}]", {"other:0000:aaaaaaaaaa"})
    assert any("invented_chunk_ids" in w for w in warnings)


def test_placeholder_page_is_rebuilt_once_a_key_is_set(monkeypatch, tmp_path):
    monkeypatch.setattr(builder, "CACHE_PATH", tmp_path / "cache.sqlite")
    monkeypatch.setattr(builder, "WIKI_DIR", tmp_path / "wiki")
    monkeypatch.setattr(builder, "retrieve", lambda *a, **k: [])
    calls = []
    monkeypatch.setattr(
        builder, "_synthesize_llm", lambda *a: calls.append(1) or "Written by the model."
    )

    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert builder.build_entity("refrigerants", "R-32").synthesizer == "deterministic"

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    assert builder.build_entity("refrigerants", "R-32").synthesizer == "llm"
    assert builder.build_entity("refrigerants", "R-32").cached
    assert len(calls) == 1

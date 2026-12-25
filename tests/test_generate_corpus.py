"""Regenerating the synthetic corpus must not lose the real EPA/DOE PDFs."""

from __future__ import annotations

import sys

from scripts import generate_corpus


def test_regenerating_keeps_the_real_anchor_pdfs(tmp_path, monkeypatch):
    monkeypatch.setattr(generate_corpus, "SOURCES_DIR", tmp_path)
    monkeypatch.setattr(sys, "argv", ["generate_corpus.py", "--quiet"])
    stale = tmp_path / "bulletins" / "stale-generated.md"
    stale.parent.mkdir()
    stale.write_text("old", encoding="utf-8")
    pdfs = [tmp_path / a["path"] for a in generate_corpus.REAL_ANCHORS]
    for pdf in pdfs:
        pdf.write_bytes(b"%PDF real")

    generate_corpus.main()

    assert [pdf.read_bytes() for pdf in pdfs] == [b"%PDF real"] * 3
    assert not stale.exists()

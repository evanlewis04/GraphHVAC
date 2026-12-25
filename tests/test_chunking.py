"""Page ranges on chunks must match the pages their text came from."""

from __future__ import annotations

import re

import pytest

from src.ingest.chunking import chunk_document
from src.ingest.loaders.base import Document


def _pdf_document(pages: list[str]) -> Document:
    offsets, running = [], 0
    for number, text in enumerate(pages, start=1):
        offsets.append((number, running))
        running += len(text) + 2
    return Document(
        source_id="rule", content="\n\n".join(pages), metadata={"page_offsets": offsets}
    )


def _page(number: int, joiner: str) -> str:
    # One capital letter per page, so even a word cut by the overlap shows its page.
    letter = chr(ord("A") + number - 1)
    return joiner.join([" ".join([letter * 3] * 8) + "."] * 40)


@pytest.mark.parametrize("joiner", ["\n\n", " "], ids=["paragraphs", "sentences"])
@pytest.mark.parametrize("heading", ["", "# final rule\n\n"], ids=["no-heading", "heading"])
def test_split_chunks_cite_the_pages_they_came_from(joiner, heading):
    pages = [_page(n, joiner) for n in range(1, 13)]
    pages[0] = heading + pages[0]

    chunks = chunk_document(_pdf_document(pages))

    assert len(chunks) > 3
    for chunk in chunks:
        found = {ord(c) - ord("A") + 1 for c in re.findall(r"[A-Z]", chunk.content)}
        assert chunk.page_range == (min(found), max(found))


def test_section_with_children_cites_through_its_last_child():
    pages = ["# Scope\n\nPage one.", "## Limits\n\nPage two.", "# Next\n\n" + _page(3, " ") * 3]

    first = chunk_document(_pdf_document(pages))[0]

    assert "Page two." in first.content and "CCC" not in first.content
    assert first.page_range == (1, 2)

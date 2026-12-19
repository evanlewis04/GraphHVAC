"""Real PDF provenance checks for the default loader/chunker path."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf

from src.ingest.chunking import _ntokens, chunk_document
from src.ingest.loaders.base import Document
from src.ingest.loaders.pdf import load


class PdfPageProvenanceTests(unittest.TestCase):
    def test_exact_spans_across_split_and_blank_page(self):
        with TemporaryDirectory() as root, pymupdf.open() as pdf:
            p = Path(root) / "three-pages.pdf"
            page = pdf.new_page()
            page.insert_text((50, 50), "PAGE_ONE_START " + "filter " * 28)
            page.insert_text((50, 80), "PAGE_ONE_END")
            pdf.new_page()
            page = pdf.new_page()
            page.insert_text((50, 50), "PAGE_THREE_START " + "duct " * 24)
            page.insert_text((50, 80), "PAGE_THREE_END")
            pdf.save(p)
            doc = load(p, "spec", {"bucket": "test"})[0]

        chunks = chunk_document(doc, max_tokens=12, target_tokens=8, overlap_tokens=3)
        self.assertGreater(len(chunks), 3)
        self.assertEqual([c.ordinal for c in chunks], list(range(len(chunks))))
        self.assertEqual({c.page_range for c in chunks}, {(1, 1), (3, 3)})
        self.assertEqual(chunks, chunk_document(
            doc, max_tokens=12, target_tokens=8, overlap_tokens=3))
        covered = set()
        for item in chunks:
            start, end = item.char_range
            page = item.page_range[0]
            self.assertLess(start, end)
            page_start = doc.metadata["page_offsets"][page - 1][1]
            page_end = (doc.metadata["page_offsets"][page][1]
                        if page < doc.metadata["page_count"] else len(doc.content))
            self.assertTrue(page_start <= start < end <= page_end)
            self.assertEqual(doc.content[start:end], item.content)
            self.assertLessEqual(_ntokens(item.content), 12)
            self.assertNotIn("page_offsets", item.metadata)
            self.assertNotIn("PAGE_THREE" if page == 1 else "PAGE_ONE", item.content)
            covered.update(range(start, end))
        self.assertFalse(
            {i for i, c in enumerate(doc.content) if not c.isspace()} - covered)

        # Under the normal ceiling, each short page emits one exact page citation.
        default = chunk_document(doc)
        self.assertEqual([c.page_range for c in default], [(1, 1), (3, 3)])
        self.assertTrue(default[0].content.endswith("PAGE_ONE_END"))
        self.assertTrue(default[1].content.startswith("PAGE_THREE_START"))

    def test_markdown_is_still_heading_aware(self):
        chunks = chunk_document(Document("markdown", "# Parent\nHello\n\n## Child\nWorld"))
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].heading_path, ["Parent"])
        self.assertIn("## Child", chunks[0].content)
        self.assertIsNone(chunks[0].page_range)

    def test_malformed_offsets_are_not_used_as_citations(self):
        bad = Document("bad", "any text", {"page_offsets": [(1, 0), (2, 100)]})
        with self.assertRaisesRegex(ValueError, "invalid PDF page offsets"):
            chunk_document(bad)


if __name__ == "__main__":
    unittest.main()

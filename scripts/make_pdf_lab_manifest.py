"""Build a GraphHVAC manifest from the lab's PDFs, never from answer labels."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def build_manifest(pdf_dir: Path) -> dict:
    if not pdf_dir.is_dir() or pdf_dir.is_symlink():
        raise ValueError("pass the generated pdfs directory")
    files = sorted(
        p for p in pdf_dir.iterdir()
        if p.suffix.casefold() == ".pdf" and p.is_file() and not p.is_symlink()
    )
    if not files:
        raise ValueError("no regular PDF files found")
    ids = [p.stem.casefold() for p in files]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case-insensitive PDF source IDs")
    return {"sources": [{
        "source_id": p.stem,
        "path": p.name,
        "type": "pdf",
        "title": p.stem,
        "bucket": "synthetic-pdf-lab",
        "license": "synthetic",
    } for p in files]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf_dir", type=Path)
    args = parser.parse_args()
    # JSON is accepted by the YAML reader and keeps the adapter stdlib-only.
    print(json.dumps(build_manifest(args.pdf_dir), indent=2))


if __name__ == "__main__":
    main()

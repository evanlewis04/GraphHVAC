"""Render the fictional records as real, text-layer PDFs with aligned columns."""

from __future__ import annotations

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from .corpus import HEADERS, HERE, SPLITS, Document, demo_documents, documents, families

ROOT = Path(".graph-local")
LOCK = HERE / "freeze.json"
INPUTS = (
    "corpus.py",
    "fixtures.py",
    "families.csv",
    "cases.csv",
    "questions.py",
    "PROTOCOL.md",
    "shared.csv",
)
NOTES = {
    "Field service notice": (
        "Product engineering",
        "Field corrections apply only to the manufacturer named above.",
        "The same legacy number can denote different assemblies across product lines.",
    ),
    "Manufacturer service bulletin": (
        "Service parts release",
        "This release lists direct replacements by original part number.",
        "Check equipment fit and branch purchasing terms separately.",
    ),
    "Supplier service bulletin": (
        "Factory release via distribution",
        "The manufacturer issued the replacement schedule below.",
        "Check equipment fit and branch purchasing terms separately.",
    ),
    "Equipment compatibility": (
        "Application register",
        "Use the complete equipment model, including the final suffix.",
        "A listed fit does not establish a replacement or a purchasing route.",
    ),
    "Branch purchasing policy": (
        "Procurement controls",
        "Each authorization applies only to the stated part, branch and supplier.",
        "Use the applicable revision for the requested purchase date.",
    ),
    "Availability snapshot": (
        "Supplier desk",
        "Units represent reported stock at the branch on the printed date only.",
        "Confirm availability before placing an order. This sheet reserves no inventory.",
    ),
    "Supplier cross reference": (
        "Catalog desk",
        "For a backordered part, search these alternatives by branch and model.",
        "Catalog suggestions only. Consult the manufacturer and purchasing office before use.",
    ),
    "Service desk memo": (
        "Open requests",
        "Can the branch buy an approved substitute for a backordered part?",
        "These are open customer questions. No decisions are recorded here.",
    ),
}


def pdf(doc: Document) -> bytes:
    out = BytesIO()
    c = canvas.Canvas(out, pagesize=(612, 792), invariant=1, pageCompression=0)
    c.setTitle(f"FICTIONAL - {doc.doc_id} revision {doc.revision}")
    c.setAuthor("GraphHVAC / synthetic case lab")
    f = doc.family
    navy, muted, soft = "#14293D", "#445E71", "#EFF4F7"
    accent = ("#076E68", "#23599C", "#794626", "#5D438A")[int(f.layout)]
    prose = doc.kind == "Field service notice"
    columns = HEADERS.get(doc.kind, "Line Notice").split()
    order = list(range(len(columns)))
    if f.layout == "1" and not prose:
        order[1], order[2] = order[2], order[1]
    if f.layout == "2":
        order[1:] = order[2:] + [1]
    if f.layout == "3":
        order[1:] = reversed(order[1:])

    def label(x, y, text, size=10, color=navy, font="Helvetica"):
        assert x + stringWidth(text, font, size) < 600, (doc.name, text)
        c.setFillColor(HexColor(color))
        c.setFont(font, size)
        c.drawString(x, y, text)

    def box(x, y, w, h, color):
        c.setFillColor(HexColor(color))
        c.rect(x, y, w, h, fill=1, stroke=0)

    for page, rows in enumerate(doc.pages, start=1):
        desk, note, detail = NOTES[doc.kind]
        box(0, 784, 612, 8, accent)
        label(38, 744, "FICTIONAL  /  TRAINING ONLY", 10, accent, "Helvetica-Bold")
        label(389, 744, desk.upper(), 9, muted, "Helvetica-Bold")
        label(38, 694, doc.kind, 25, navy, "Helvetica-Bold")
        label(38, 668, f"{f.maker}   /   {f.equipment.title()}   /   Service parts", 12, muted)
        box(38, 641, 536, 1, "#B5C6CE")
        label(
            38,
            618,
            f"Document {doc.doc_id}    Revision {doc.revision}    Supersedes {doc.supersedes}",
            11,
            navy,
            "Helvetica-Bold",
        )
        label(
            38,
            596,
            f"Manufacturer {f.maker}    Issuer {doc.issuer}    Effective {doc.effective}",
            11,
        )
        if doc.kind == "Supplier service bulletin":
            label(38, 575, f"Distributed by {f.vendor}", 10, accent, "Helvetica-Bold")
        label(38, 544, note, 11)
        label(38, 525, detail, 10, muted)
        y = 484
        data = [columns] + [r.split(maxsplit=1) if prose else r.split() for r in rows]
        assert len(rows) <= 11 and all(len(row) == len(columns) for row in data)
        widths = [max(stringWidth(row[i], "Courier-Bold", 9.5) for row in data) for i in order]
        gap = (516 - sum(widths)) / (len(widths) - 1)
        assert gap > 7, (doc.name, widths)
        for j, row in enumerate(data):
            box(38, y - 9, 536, 26, navy if j == 0 else soft if j % 2 == 1 else "#FFFFFF")
            x = 48
            for i, width in zip(order, widths):
                label(x, y, row[i], 9.5, "#FFFFFF" if j == 0 else navy, "Courier-Bold")
                x += width + gap
            y -= 26
        box(38, y + 17, 536, 1, "#B5C6CE")
        label(38, 128, "END OF SCHEDULE", 9, accent, "Helvetica-Bold")
        scope = "Dates are inclusive. OPEN means no stated end. Refer uncertain entries for review."
        if doc.kind == "Availability snapshot":
            scope = "The count expires at the end of the printed day. Zero means no reported units."
        label(38, 105, scope, 10, muted)
        box(38, 76, 536, 1, "#B5C6CE")
        label(
            38, 52, "GraphHVAC    /    Synthetic records    /    No real parts or orders", 9, muted
        )
        label(510, 52, f"Page {page} of {len(doc.pages)}", 9, navy, "Helvetica-Bold")
        c.showPage()
    c.save()
    return out.getvalue()


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def inputs() -> dict[str, str]:
    return {name: digest((HERE / name).read_text(encoding="utf-8").encode()) for name in INPUTS}


def materialize(split: str) -> dict[str, bytes]:
    if split == "demo":
        return {f"{folder}/{doc.name}": pdf(doc) for folder, doc in demo_documents()}
    return {doc.name: pdf(doc) for family in families(split) for doc in documents(family)}


def fingerprint(pack: dict[str, bytes]) -> str:
    return digest(
        json.dumps(
            {name: digest(content) for name, content in pack.items()}, sort_keys=True
        ).encode()
    )


def verified(split: str) -> dict[str, bytes]:
    pack = materialize(split)
    if split != "demo":
        lock = json.loads(LOCK.read_text(encoding="utf-8"))
        if inputs() != lock["inputs"] or fingerprint(pack) != lock["pdf_sets"][split]:
            raise ValueError("Fixture drift. Restore the frozen sources and pinned renderer.")
    return pack


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=[*SPLITS, "demo", "freeze"])
    args = parser.parse_args()
    if args.split == "freeze":
        lock = {
            "inputs": inputs(),
            "pdf_sets": {split: fingerprint(materialize(split)) for split in SPLITS},
        }
        with LOCK.open("x", encoding="utf-8") as stream:
            json.dump(lock, stream, indent=2)
            stream.write("\n")
        print(LOCK)
        return
    files = verified(args.split)
    dest = ROOT / "pdfs" / args.split
    for name, content in files.items():
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.read_bytes() != content:
            raise FileExistsError(f"Refusing to replace a different file at {path}")
        path.write_bytes(content)
    print(f"{len(files)} fictional PDFs in {dest.resolve()}")


if __name__ == "__main__":
    main()

import json
from types import SimpleNamespace
from src.api.decision import DecisionRequest, decision_for

def test_exact_synthetic_scope_and_revision():
    def row(kind, text):
        return dict(source_id="M-0001-" + kind, chunk_id=kind, page_start=1, page_end=1,
                    metadata_json=json.dumps(dict(bucket="synthetic-pdf-lab", source_type="pdf")),
                    content=text)
    docs = [
        row("INV", "Snapshot 2026-06-15 09:00 ET\nBranch SKU On hand (each) Allocated (each)\n"
                   "Branch 0001 North\nMER-0001-080A\n15\n5"),
        row("AGR", "Executed supplier agreement\nSigned 2026-03-24; effective 2026-04-01\n"
                   "Covered item: MER-0001-080A. Branch: Branch 0001 North.\n"
                   "Unit purchase price: USD 823.00 per each. Payment term: net 21 calendar days."),
        row("AMD", "Executed amendment\nSigned 2026-05-20; effective 2026-06-01\n"
                   "Amends executed agreement M-0001-AGR. Scope: MER-0001-080A at Branch 0001 North only.\n"
                   "Replace the unit purchase price with USD 731.00 per each. No other term is amended."),
        row("DRF", "Draft proposal - not executed\nDraft dated 2026-06-10\n"
                   "Proposed change to M-0001-AGR for MER-0001-080A: USD 680.00 per each; net 60 calendar days."),
    ]
    snapshot = SimpleNamespace(generation="test", chunks={r["chunk_id"]: r for r in docs})
    def solve(day, quantity=5, branch="Branch 0001 North"):
        req = DecisionRequest(sku="MER-0001-080A", branch=branch, quantity=quantity, as_of=day)
        return decision_for(req, snapshot)
    firm = solve("2026-06-20")
    assert firm["status"] == "fill_possible"
    assert firm["available_units"] == 10
    assert firm["unit_price_usd"] == "731.00"
    assert firm["payment_days"] == 21
    assert {r["kind"] for r in firm["evidence"]} == {"inventory", "agreement", "amendment"}
    earlier = solve("2026-05-25")
    assert earlier["status"] == "insufficient_evidence"
    assert earlier["unit_price_usd"] == "823.00"
    assert solve("2026-06-20", 11)["status"] == "insufficient_stock"
    assert solve("2026-06-20", branch="Branch 0001 South")["status"] == "insufficient_evidence"
    snapshot.chunks["INV"]["content"] = snapshot.chunks["INV"]["content"].replace("15\n5", "4\n5")
    assert solve("2026-06-20")["status"] == "insufficient_evidence"
    snapshot.chunks["AGR"]["content"] = snapshot.chunks["AGR"]["content"].replace("2026-03-24", "2026-06-21")
    assert solve("2026-06-20")["unit_price_usd"] is None



def test_decision_reads_real_generated_pdf_tables(tmp_path):
    import hashlib
    import subprocess
    import sys
    from pathlib import Path

    import pymupdf
    import pytest

    pytest.importorskip("reportlab")
    generator = Path(__file__).resolve().parents[1] / "experiments/pdf_lab/generate.py"
    out = tmp_path / "lab"
    subprocess.run(
        [sys.executable, str(generator), "--output", str(out), "--seed", "42", "--scenarios", "1"],
        check=True, capture_output=True,
    )
    rows = {}
    for path in (out / "pdfs").glob("*.pdf"):
        with pymupdf.open(path) as pdf:
            for number, page in enumerate(pdf, 1):
                cid = f"{path.stem}-{number}"
                rows[cid] = dict(
                    chunk_id=cid, source_id=path.stem, page_start=number, page_end=number,
                    content=page.get_text(),
                    metadata_json=json.dumps(dict(source_type="pdf", bucket="synthetic-pdf-lab",
                        source_sha256=hashlib.sha256(path.read_bytes()).hexdigest())),
                )
    snapshot = SimpleNamespace(chunks=rows, generation="real-pdfs")
    def solve(day):
        return decision_for(DecisionRequest(
            sku="MER-0001-080A", branch="Branch 0001 North", quantity=5, as_of=day,
        ), snapshot)
    fresh = solve("2026-06-20")
    assert fresh["status"] == "fill_possible"
    assert fresh["available_units"] == 9
    assert fresh["unit_price_usd"] == "711.00"
    assert fresh["payment_days"] == 22
    assert all(e["pdf_url"].endswith("#page=1") for e in fresh["evidence"])
    earlier = solve("2026-05-25")
    assert earlier["available_units"] is None
    assert earlier["unit_price_usd"] == "823.00"

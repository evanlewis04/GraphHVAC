"""Decision Desk: exact synthetic fixture grammar, not general reasoning."""
from __future__ import annotations

import json
import re
from datetime import date
from decimal import Decimal
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.retrieval.search import ComparisonSnapshotError, comparison_snapshot

router = APIRouter()
STAMP = r"(\d{4}-\d{2}-\d{2})"
SKU = r"MER-\d{4}-[A-Z0-9]+"

class DecisionRequest(BaseModel):
    sku: str = Field(pattern=rf"^{SKU}$", max_length=32)
    branch: str = Field(pattern=r"^Branch \d{4} (?:North|South)$", max_length=40)
    quantity: int = Field(strict=True, gt=0, le=1000000)
    as_of: date

def _match(pattern, text):
    return re.search(pattern, text, flags=re.I)

def decision_for(req, snapshot):
    stock, terms, amendments = [], [], []
    scope = rf"{re.escape(req.sku)}\s+at\s+{re.escape(req.branch)}\s+only\."
    for row in snapshot.chunks.values():
        metadata = json.loads(row["metadata_json"])
        if metadata.get("bucket") != "synthetic-pdf-lab" or metadata.get("source_type") != "pdf":
            continue
        page = row.get("page_start")
        if not isinstance(page, int) or page < 1 or page != row.get("page_end"):
            continue
        text = row["content"]
        sid = row["source_id"]
        if _match(r"(?m)^\s*(?:DRAFT ONLY|Draft proposal)\b", text):
            continue
        digest = metadata.get("source_sha256")
        link = None
        if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest):
            link = "/compare/source/" + quote(sid, safe="") + f"?sha={digest}#page={page}"
        evidence = {"source_id": sid, "page": page, "page_range": [page, page],
                    "chunk_id": row["chunk_id"], "text": text, "pdf_url": link}
        if sid.endswith("-INV") and (m := _match(
            rf"Snapshot\s+{STAMP}\s+\d\d:\d\d\s+ET", text
        )):
            d = date.fromisoformat(m[1])
            if d <= req.as_of and _match(r"On hand\s*\(each\).*Allocated\s*\(each\)", text.replace("\n"," ")):
                for line in re.finditer(
                    rf"(?<!\w){re.escape(req.branch)}\s+{re.escape(req.sku)}\s+(\d+)\s+(\d+)\b", text
                ):
                    available = int(line[1])-int(line[2])
                    stock.append((d, available, evidence))
        if sid.endswith("-AGR") and _match(r"Executed supplier agreement", text) and (m := _match(
            rf"Signed\s+{STAMP};\s*effective\s+{STAMP}.*?Covered item:\s*{re.escape(req.sku)}\.\s*Branch:\s*{re.escape(req.branch)}\.",
            text.replace("\n"," ")
        )) and (v := _match(r"Unit purchase price:\s*USD\s*(\d+\.\d\d)\s+per each\.\s*Payment term:\s*net\s+(\d+)\s+calendar days",text)):
            signed, effective = date.fromisoformat(m[1]), date.fromisoformat(m[2])
            if signed <= req.as_of and effective <= req.as_of:
                terms.append((effective, Decimal(v[1]), int(v[2]), sid, evidence))
        if sid.endswith("-AMD") and _match(r"Executed amendment", text) and (m := _match(
            rf"Signed\s+{STAMP};\s*effective\s+{STAMP}.*?Amends executed agreement\s+([A-Z0-9-]+)\.\s*Scope:\s*{scope}", text.replace("\n"," ")
        )) and (v := _match(r"Replace the unit purchase price with USD\s*(\d+\.\d\d)\s*per each\.\s*No other term is amended\.",text)):
            signed, effective = date.fromisoformat(m[1]), date.fromisoformat(m[2])
            if signed <= req.as_of and effective <= req.as_of:
                amendments.append((effective, Decimal(v[1]), m[3], evidence))

    def latest(items, key):
        if not items:
            return None
        most_recent = max(i[0] for i in items)
        candidates = [i for i in items if i[0] == most_recent]
        return candidates[0] if len({key(i) for i in candidates}) == 1 else None
    inv = latest(stock, lambda i: i[1])
    negative_inventory = inv is not None and inv[1] < 0
    if negative_inventory:
        inv = None
    agreement = latest(terms, lambda i: i[1:4])
    evidence, limitations = [], ["Synthetic documents only. Snapshot availability is not a delivery promise. No actions taken."]
    available = price = payment = stock_result = terms_result = None
    if inv:
        available = inv[1]
        evidence.append({**inv[2], "kind":"inventory"})
        stock_result = {"snapshot_date": inv[0].isoformat(), "available_units": available}
    elif negative_inventory:
        limitations.append("Latest inventory has more allocated than on hand; verify the source.")
    else:
        limitations.append("No unique eligible inventory snapshot for that exact branch and SKU.")
    if agreement:
        _, price, payment, sid, original = agreement
        evidence.append({**original, "kind":"agreement"})
        eligible = [i for i in amendments if i[2] == sid and i[0] >= agreement[0]]
        amended = latest(eligible, lambda i: i[1])
        if amended:
            price = amended[1]
            evidence.append({**amended[3], "kind":"amendment"})
        elif eligible:
            price = None
            limitations.append("Eligible amendments disagree on price.")
        if price is not None:
            terms_result = {"unit_price_usd": str(price), "payment_days": payment}
    else:
        limitations.append("No unique effective executed agreement for that exact branch and SKU.")
    status = "insufficient_evidence"
    if inv is not None and terms_result is not None:
        status = "fill_possible" if available >= req.quantity else "insufficient_stock"
    return {"status":status, "sku":req.sku, "branch":req.branch, "quantity":req.quantity,
            "as_of": req.as_of.isoformat(), "corpus_generation":snapshot.generation,
            "available_units":available, "unit_price_usd":str(price) if price is not None else None,
            "payment_days":payment, "stock":stock_result, "terms":terms_result,
            "evidence":evidence, "limitations":limitations}

@router.post("/decision")
def decision(req: DecisionRequest):
    try:
        return decision_for(req, comparison_snapshot())
    except ComparisonSnapshotError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

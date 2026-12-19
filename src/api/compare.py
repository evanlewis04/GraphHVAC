"""Bounded retrieval comparison, independent of the chat agent."""
from __future__ import annotations

import hashlib
import logging
import os
import re
from datetime import date
from pathlib import Path
from time import perf_counter
from typing import Literal
from urllib.parse import quote
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

from src.retrieval import search

logger = logging.getLogger(__name__)
router = APIRouter()
Strategy = Literal["lexical", "hybrid", "graph"]
STRATEGIES: tuple[Strategy, ...] = ("lexical", "hybrid", "graph")
MAX_LAB_PDF_BYTES = 4 * 1024 * 1024
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
LAB_SOURCE = re.compile(r"M-[0-9]{4,8}-(CAT|AGR|AMD|DRF|INV|SOP)\Z")


class CompareRequest(BaseModel):
    question: str = Field(min_length=1, max_length=800)
    as_of: date | None = None
    mode: Literal["all", "lexical", "hybrid", "graph"] = "all"

    @field_validator("question")
    @classmethod
    def meaningful_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("enter a question")
        return value.strip()


def _lab_pdf(source_id: str) -> Path | None:
    # Enable only for a dedicated generated corpus. Don't expose arbitrary indexed paths.
    root = os.getenv("GRAPH_COMPARE_PDF_ROOT")
    if not root or not LAB_SOURCE.fullmatch(source_id):
        return None
    folder = Path(root).resolve()
    candidate = folder / (source_id + ".pdf")
    if candidate.is_symlink() or not candidate.is_file():
        return None
    return candidate


@router.get("/compare/source/{source_id}", include_in_schema=False)
def compare_source(source_id: str, sha: str = ""):
    path = _lab_pdf(source_id)
    if path is None or not SHA256.fullmatch(sha):
        raise HTTPException(status_code=404, detail="PDF not available")
    try:
        with path.open("rb") as stream:
            data = stream.read(MAX_LAB_PDF_BYTES + 1)
    except OSError:
        raise HTTPException(status_code=404, detail="PDF not available") from None
    if (len(data) > MAX_LAB_PDF_BYTES or not data.startswith(b"%PDF-")
            or hashlib.sha256(data).hexdigest() != sha):
        raise HTTPException(status_code=409, detail="PDF changed since it was indexed.")
    return Response(data, media_type="application/pdf",
                    headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "no-store"})


@router.post("/compare")
def compare(req: CompareRequest):
    run_id = uuid4().hex[:12]
    modes = STRATEGIES if req.mode == "all" else (req.mode,)
    as_of = req.as_of.isoformat() if req.as_of else None
    try:
        snapshot = search.comparison_snapshot()
    except search.ComparisonSnapshotError:
        raise HTTPException(
            status_code=503, detail="Comparison index not ready. Build or republish the PDF lab index.",
        ) from None
    results = []
    for mode in modes:
        t0 = perf_counter()
        try:
            hits = search.retrieve(req.question, k=5, rerank=False,
                                   strategy=mode, as_of=as_of, snapshot=snapshot)
            label = search.retrieval_strategy_label(mode)
        except Exception:
            logger.exception("Compare run %s failed in %s", run_id, mode)
            results.append({"mode": mode, "status": "error",
                            "message": "This mode could not run. Check the index and try again.",
                            "elapsed_ms": round((perf_counter()-t0)*1000, 1), "hits": []})
            continue
        elapsed_ms = round((perf_counter()-t0)*1000, 1)
        evidence = []
        for hit in hits:
            page = hit.page_range
            link = None
            digest = hit.metadata.get("source_sha256")
            if (page and page[0] > 0 and isinstance(digest, str)
                    and SHA256.fullmatch(digest) and _lab_pdf(hit.source_id)):
                link = "/compare/source/" + quote(hit.source_id, safe="") + f"?sha={digest}#page={page[0]}"
            evidence.append({
                "source_id": hit.source_id,
                "page_range": page,
                "excerpt": hit.snippet[:480],
                "pdf_url": link,
                "relationship": hit.metadata.get("graph_relation"),
            })
        results.append({"mode": mode, "label": label,
                        "status": "found" if evidence else "no_evidence",
                        "elapsed_ms": elapsed_ms, "hits": evidence})
    return {"run_id": run_id, "question": req.question,
            "as_of": as_of, "index_generation": snapshot.generation,
            "kind": "retrieval_only", "results": results}

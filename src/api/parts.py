"""Isolated upload API for fictional part evidence. Files are never served or executed."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from src.parts import store
from src.parts.extract import MAX_BYTES

router = APIRouter(prefix="/parts", tags=["part evidence"])


@router.post("/uploads")
async def upload(request: Request) -> dict:
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise HTTPException(415, "Send the PDF bytes as application/pdf.")
    data = bytearray()
    async for block in request.stream():
        if len(data) + len(block) > MAX_BYTES:
            raise HTTPException(413, "PDF exceeds the 5 MiB limit.")
        data.extend(block)
    try:
        return await run_in_threadpool(store.ingest, bytes(data))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/uploads")
def list_uploads() -> dict:
    return store.inventory()


@router.get("/uploads/{sha}")
def inspect_upload(sha: str, page: int | None = Query(None, ge=1)) -> dict:
    source = store.inspect_source(sha, page)
    if source is None:
        raise HTTPException(404, "Unknown PDF or page.")
    return source

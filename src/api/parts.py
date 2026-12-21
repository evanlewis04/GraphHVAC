"""Isolated upload API for fictional part evidence. Files are never served or executed."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from src.parts import store
from src.parts.extract import MAX_BYTES

router = APIRouter(prefix="/parts", tags=["part evidence"])


def hosted() -> bool:
    return bool(os.getenv("FLY_APP_NAME")) or os.getenv("GRAPH_PARTS_SHOWCASE") == "1"


def seed_example():
    files = sorted((Path(store.__file__).parent / "example").glob("*.pdf"))
    if len(files) != 5:
        raise RuntimeError("Incomplete fictional parts pack.")
    for path in files:
        store.ingest(path.read_bytes())


def prepare_showcase():
    if not hosted():
        return
    if not all(os.getenv("DEMO_BASIC_AUTH_" + key) for key in ("USER", "PASS")):
        raise RuntimeError("Showcase requires both server-side authentication settings.")
    seed_example()


@router.post("/example")
def example(request: Request) -> dict:
    if hosted() or request.headers.get("x-graph-example") != "skyvale":
        raise HTTPException(403, "Example loading is local only.")
    if not store.inventory()["documents"]:
        seed_example()
    return list_uploads()


@router.post("/uploads")
async def upload(request: Request) -> dict:
    if hosted():
        raise HTTPException(403, "The hosted showcase uses read-only fictional documents.")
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
    return {**store.inventory(), "showcase": hosted()}


@router.get("/uploads/{sha}")
def inspect_upload(sha: str, page: int | None = Query(None, ge=1)) -> dict:
    source = store.inspect_source(sha, page)
    if source is None:
        raise HTTPException(404, "Unknown PDF or page.")
    return source

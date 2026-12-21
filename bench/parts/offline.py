"""One-process helpers used only by the local benchmark and fictional demo."""

from __future__ import annotations

import os
from pathlib import Path


def isolate(root: Path) -> None:
    # Call before importing any application module. Never load, log or use saved keys.
    os.environ.update(
        PYTHON_DOTENV_DISABLED="1",
        ANTHROPIC_API_KEY="",
        VOYAGE_API_KEY="",
        GRAPH_PARTS_DIR=str(root / "parts"),
        GRAPH_AUDIT_DB_PATH=str(root / "audit.sqlite"),
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
    )


def upload(client, data: bytes) -> dict:
    response = client.post(
        "/parts/uploads", content=data, headers={"Content-Type": "application/pdf"}
    )
    response.raise_for_status()
    return response.json()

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


def evaluation_app():
    """Private in-process client only. Production keeps the per-IP request cap."""
    from src.api.main import create_app
    from src.api.security import RateLimitMiddleware

    app = create_app()
    app.user_middleware = [m for m in app.user_middleware if m.cls is not RateLimitMiddleware]
    return app

"""Start a clean local walkthrough with only the four prerequisite documents loaded."""

from __future__ import annotations

import argparse
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from .fixtures import HERE, ROOT, materialize
from .offline import isolate, upload


def browser_check(app, folder: Path):
    """Start a dedicated loopback server for the optional headless browser regression."""
    import uvicorn

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                if not thread.is_alive():
                    raise RuntimeError("Loopback server exited.")
                time.sleep(0.05)
            if not server.started:
                raise TimeoutError("Loopback server did not start.")
            subprocess.run(
                ["node", str(HERE / "browser.cjs"), f"http://127.0.0.1:{port}", str(folder)],
                check=True,
                timeout=120,
            )
        finally:
            server.should_exit = True
            thread.join(10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8017)
    parser.add_argument(
        "--browser-check", action="store_true", help="Requires Node and Playwright."
    )
    args = parser.parse_args()
    folder = ROOT / "pdfs" / "demo"
    pack = materialize("demo")
    for name, data in pack.items():
        dest = folder / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and dest.read_bytes() != data:
            raise FileExistsError(f"Different file already present at {dest}")
        dest.write_bytes(data)
    with tempfile.TemporaryDirectory(prefix="graph-parts-demo-") as root:
        isolate(Path(root))
        import uvicorn
        from fastapi.testclient import TestClient

        from src.api.main import app

        if args.browser_check:
            browser_check(app, folder.resolve())
            return
        with TestClient(app) as client:
            for name, data in pack.items():
                if name.startswith("1-start/"):
                    upload(client, data)
        print(
            f"Open http://127.0.0.1:{args.port} and choose Parts / Graph + hybrid, then Use example."
        )
        print(f"Upload the previously unseen bulletin from {(folder / '2-upload').resolve()}")
        print("This fictional workspace and audit log are temporary. Ctrl+C ends the demo.")
        uvicorn.run(app, host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()

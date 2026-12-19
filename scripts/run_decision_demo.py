"""Start a disposable, keyless GraphHVAC Decision Desk on localhost."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.make_pdf_lab_manifest import build_manifest

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("use an unprivileged port from 1024 to 65535")
    if any((directory / ".env").is_file() for directory in (ROOT, *ROOT.parents)):
        parser.error("run from a clean checkout without a .env in it or its parent directories")
    env = {
        key: value for key, value in os.environ.items()
        if not key.startswith(("GRAPH_", "DEMO_BASIC_AUTH_"))
        and key not in {"ANTHROPIC_API_KEY", "VOYAGE_API_KEY"}
    }
    env["PYTHON_DOTENV_DISABLED"] = "1"
    try:
        with TemporaryDirectory(prefix="graphhvac-decision-") as temp:
            work = Path(temp)
            fixtures = work / "fixtures"
            pdfs = fixtures / "pdfs"
            manifest = work / "manifest.json"
            env["GRAPH_DATA_DIR"] = str(work / "index")
            env["GRAPH_COMPARE_PDF_ROOT"] = str(pdfs)

            def run(*args, **options):
                return subprocess.run([sys.executable, *args], cwd=ROOT, env=env, **options)

            run("experiments/pdf_lab/generate.py", "--output", str(fixtures),
                "--seed", "42", "--scenarios", "2", check=True)
            manifest.write_text(json.dumps(build_manifest(pdfs)), encoding="utf-8")
            run("scripts/ingest.py", "--manifest", str(manifest), "--sources-root",
                str(pdfs), "--quiet", check=True)
            print(f"Open http://127.0.0.1:{args.port}/decision.html (Ctrl+C to stop).", flush=True)
            return run("-m", "uvicorn", "src.api.main:app", "--host", "127.0.0.1",
                       "--port", str(args.port)).returncode
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

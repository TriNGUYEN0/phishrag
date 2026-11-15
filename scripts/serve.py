"""Étape 4 — Start the PhishRAG API with Uvicorn (host and port from config.yaml, section api).

Usage:
    python scripts/serve.py            # http://127.0.0.1:8000  (interactive docs: /docs)
    python scripts/serve.py --reload   # restart when the code changes (development)

Same as:  uvicorn --app-dir src phishrag.api:app --host 127.0.0.1 --port 8000
A script is used so that the host and the port are not written in two places.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reload", action="store_true", help="redémarrer quand le code change")
    args = parser.parse_args()

    import uvicorn

    cfg = get_config()["api"]
    uvicorn.run("phishrag.api:app", host=cfg["host"], port=cfg["port"], reload=args.reload,
                app_dir=str(ROOT / "src"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

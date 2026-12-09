"""Read config.yaml once and expose it to the rest of the code.

Why a dedicated module: every script (download, audit, report, later the API)
needs the same paths and parameters. Centralising them avoids hard-coded values
and makes switching LM Studio <-> Ollama a one-line change in config.yaml.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

# The project root is two levels above this file: src/phishrag/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


@lru_cache(maxsize=1)
def get_config() -> dict[str, Any]:
    """Load config.yaml (cached: the file is read only once per process)."""
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def path(key: str) -> Path:
    """Return an absolute path from the `paths` section (e.g. path("raw"))."""
    return PROJECT_ROOT / get_config()["paths"][key]


def llm_settings() -> dict[str, Any]:
    """Settings of the active local LLM server.

    The environment variable PHISHRAG_LLM lets you switch provider without
    editing the file (handy for a demo): PHISHRAG_LLM=ollama.
    """
    llm = get_config()["llm"]
    name = os.environ.get("PHISHRAG_LLM", llm["active"])
    settings = dict(llm["providers"][name])
    settings.update(provider=name, temperature=llm["temperature"], max_tokens=llm["max_tokens"],
                    seed=llm.get("seed", 42), num_ctx=llm.get("num_ctx", 4096), timeout_s=llm.get("timeout_s", 600),
                    think=llm.get("think"),
                    # Speed only (branch "vitesse", after the final test): they do not change the prompt.
                    keep_alive=llm.get("keep_alive"), num_thread=llm.get("num_thread"))
    return settings

"""Étape 8 — End-to-end test: the whole chain, with the REAL models and the REAL base.

    interface (Streamlit AppTest) -> HTTP -> API (FastAPI, Uvicorn) -> Chroma (data/chroma/) + e5 -> Ollama (gemma4:e4b)

Run on demand only (it needs Ollama, the LLM of config.yaml and the base built by POST /index; ~1 min on CPU):
    PHISHRAG_E2E=1 python -m pytest -q tests/test_e2e.py          (Git Bash)
    $env:PHISHRAG_E2E=1; python -m pytest -q tests/test_e2e.py    (PowerShell)
Without PHISHRAG_E2E=1 the tests are skipped: the normal `pytest -q` stays fast and works without Ollama.

Questions: Q10 (a fact with a section to cite) and Q11 (out of the corpus: must be refused), from
data/eval/questions.json only. The answers are graded with the grid of Étape 5 (evaluation.grade_answer).
"""
from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "app"))

pytestmark = pytest.mark.skipif(os.environ.get("PHISHRAG_E2E") != "1",
                                reason="test de bout en bout : PHISHRAG_E2E=1 (Ollama et data/chroma/ nécessaires)")


def why_not_ready(services) -> str | None:
    """None if Ollama has the LLM of config.yaml and the base is indexed, otherwise the reason."""
    import httpx

    from phishrag.config import llm_settings
    from phishrag.vectorstore import EmptyIndexError

    s = llm_settings()
    root = s["base_url"].rstrip("/").removesuffix("/v1")
    try:
        names = [m["name"] for m in httpx.get(f"{root}/api/tags", timeout=5).json()["models"]]
    except httpx.HTTPError:
        return f"Ollama ne répond pas ({root})"
    if s["model"] not in names and f"{s['model']}:latest" not in names:
        return f"modèle {s['model']} absent d'Ollama"
    try:
        services.store.stats()
    except EmptyIndexError:
        return "base vide : lancer l'API puis POST /index"
    return None


@pytest.fixture(scope="module")
def api_url():
    import uvicorn

    from phishrag.api import Services, create_app
    from test_frontend import free_port

    services = Services()            # the real base (data/chroma/), the real models of config.yaml
    reason = why_not_ready(services)
    if reason:
        pytest.skip(reason)
    server = uvicorn.Server(uvicorn.Config(create_app(services, preload=True), host="127.0.0.1", port=free_port(),
                                           log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.1)
    yield f"http://127.0.0.1:{server.config.port}"
    server.should_exit = True
    thread.join()


def grade(qid: str, result: dict) -> dict:
    from phishrag.evaluation import grade_answer, load_key_elements, load_questions

    question = {q.id: q for q in load_questions()}.get(qid)
    return grade_answer(result, question, load_key_elements().get(qid))


def test_interface_answers_q10_with_the_right_source(api_url, monkeypatch):
    from phishrag.evaluation import load_questions
    from streamlit.testing.v1 import AppTest

    q10 = next(q for q in load_questions() if q.id == "Q10")
    monkeypatch.setenv("PHISHRAG_API_URL", api_url)
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=600).run()
    assert at.sidebar.success[0].value == "API connectée"
    at.chat_input[0].set_value(q10.text).run()
    assert not at.exception
    result = at.session_state["tours"][0]["reponse"]           # what the interface received from POST /ask
    note = grade("Q10", result)
    assert note["juste"], result["reponse"]                       # number and hours (key elements)
    assert note["source_citee_juste"], [s["source"] for s in result["sources"] if s["citee"]]
    assert any("dgccrf" in e.label and ":green[cité]" in e.label for e in at.expander)   # shown under the answer


def test_api_refuses_the_out_of_corpus_question(api_url):
    from api_client import ApiClient
    from phishrag.config import path
    import json

    q11 = next(q for q in json.loads(path("questions").read_text(encoding="utf-8")) if q["id"] == "Q11")
    body = ApiClient(api_url, timeout_ask_s=600).ask(q11["question"])
    assert body["refus"] is True and body["citations"] == []
    assert grade("Q11", body)["obeit"]
    assert body["reformulation"] is None                          # the switch is off by default

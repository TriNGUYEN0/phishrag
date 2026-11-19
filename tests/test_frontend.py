"""Tests of Étape 6, front-end (app/), run with: pytest.

The interface is tested for real, but without Ollama: a real HTTP server (Uvicorn, in a thread)
serves the API of the project with a fake LLM and a fake embedding model; Streamlit's AppTest
runs app/streamlit_app.py without a browser, types a question, and reads what is displayed.
    - texts: citations [n] highlighted, Markdown escaped, label of a source, link to the page;
    - api_client: a stopped API, Ollama stopped (503), empty base (409) give a clear message;
    - interface: answer + one box per source + time; error message when the API is stopped;
    - rule of Étape 6: app/ never imports the RAG code, only the API (HTTP).
"""
from __future__ import annotations

import ast
import socket
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "app"))

import uvicorn  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

from api_client import ApiClient, ApiError, error_for_status  # noqa: E402
from formatting import (answer_markdown, document_link, escape_markdown, plain_block,  # noqa: E402
                        source_label, timing_caption)
from phishrag.api import Services, create_app, describe  # noqa: E402
from phishrag.embeddings import save_index  # noqa: E402
from phishrag.vectorstore import VectorStore, index_from_chunks  # noqa: E402

from test_api import FakeEmbedder  # noqa: E402
from test_rag import FakeLLM  # noqa: E402
from test_vectorstore import MODEL, make_chunks  # noqa: E402

APP = ROOT / "app" / "streamlit_app.py"
ANSWER = "Choisissez un mot de passe long [1]."


# --------------------------------------------------------------------------- #
# Texts shown by the interface (app/formatting.py)
# --------------------------------------------------------------------------- #
def test_citations_are_highlighted_and_wrong_numbers_are_red():
    md = answer_markdown("Un mot de passe long [1]. Signalez-le [1, 2]. Voir [7].", valid=[1, 2])
    assert md.count(":blue[") == 2 and ":red[**\\[7\\]**]" in md


def test_dollar_does_not_start_a_formula():
    assert answer_markdown("Coût : 4 $ [1]", [1]).startswith("Coût : 4 \\$")


def test_passage_text_is_shown_as_written():
    assert escape_markdown("pdf_01 *R34* $5") == "pdf\\_01 \\*R34\\* \\$5"
    assert plain_block("## Titre\nligne") == "\\#\\# Titre  \nligne"


def test_source_label_and_link():
    src = {"numero": 2, "source": "guide_hygiene.pdf", "localisation": "page 34", "editeur": "ANSSI",
           "citee": True, "format": "pdf", "page": 34, "url": "https://example.org/guide.pdf"}
    assert source_label(src) == "**\\[2\\]** guide\\_hygiene\\.pdf · page 34 · ANSSI · :green[cité]"
    assert document_link(src) == "https://example.org/guide.pdf#page=34"
    assert document_link({**src, "format": "html", "page": None}) == "https://example.org/guide.pdf"


def test_timing_caption_uses_french_decimal_comma():
    r = {"duree_client_s": 19.42, "duree_totale_s": 19.3, "duree_recherche_ms": 120.0, "duree_llm_s": 19.1,
         "tokens_par_s": 8.25, "modele_llm": "gemma4:e4b"}
    assert timing_caption(r) == "Réponse en 19,4 s (recherche 0,12 s · LLM 19,1 s · 8,2 tokens/s) — gemma4:e4b"
    assert "LLM 19,1 s dont chargement du modèle 9,4 s" in timing_caption({**r, "duree_chargement_s": 9.38})


def test_api_adds_publisher_title_and_url_from_sources_json():
    d = describe({"source": "cybermalveillance_fiche-reflexe-hameconnage_2026.pdf"})
    assert d["editeur"].startswith("Cybermalveillance") and d["url"].startswith("https://")
    assert "editeur" not in describe({"source": "inconnu.pdf"})


# --------------------------------------------------------------------------- #
# A real HTTP server with the API of the project (fake LLM, fake embedding model)
# --------------------------------------------------------------------------- #
def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_api(tmp_path: Path, llm, index: bool = True):
    chunks, vectors = make_chunks()
    save_index(tmp_path / "chunks", chunks, vectors, {"modele": MODEL})
    services = Services(store=VectorStore(tmp_path / "chroma", "test_front"), embedder=FakeEmbedder(), llm=llm,
                        indexer=lambda s: index_from_chunks(s, tmp_path / "chunks", MODEL))
    app = create_app(services, preload=False)
    if index:
        TestClient(app).post("/index")
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.02)
    return server, thread, f"http://127.0.0.1:{port}"


@pytest.fixture
def api(tmp_path):
    server, thread, url = start_api(tmp_path, FakeLLM(ANSWER))
    yield url
    server.should_exit = True
    thread.join()


def dead_url() -> str:
    return f"http://127.0.0.1:{free_port()}"  # nothing listens on this port


def test_client_ask_and_stats(api):
    client = ApiClient(api)
    stats = client.stats()
    assert stats["indexee"] is True and stats["modele_llm"] and stats["serveur_llm"] in ("ollama", "lmstudio")
    body = client.ask("Comment choisir un mot de passe ?", k=2)
    assert body["reponse"] == ANSWER and len(body["sources"]) == 2 and body["duree_client_s"] > 0


def test_client_api_stopped():
    with pytest.raises(ApiError) as err:
        ApiClient(dead_url()).ask("Mot de passe ?")
    assert "ne répond pas" in err.value.titre and "scripts/serve.py" in err.value.conseil


@pytest.mark.parametrize("llm, index, status, words", [
    (FakeLLM(fail=True), True, 503, "Ollama"),        # Ollama stopped: the API answers 503
    (FakeLLM(ANSWER), False, 409, "/index"),          # base never indexed: 409
])
def test_client_ollama_stopped_and_empty_base(tmp_path, llm, index, status, words):
    server, thread, url = start_api(tmp_path, llm, index=index)
    try:
        with pytest.raises(ApiError) as err:
            ApiClient(url).ask("Mot de passe ?")
        assert err.value.statut == status and words in str(err.value)
    finally:
        server.should_exit = True
        thread.join()


@pytest.mark.parametrize("status, detail, words", [
    (503, 'model "gemma4:e4b" not found, try pulling it first', "ollama pull"),
    (503, "le LLM n'a pas répondu en 900 s", "Réessayez"),
    (422, "String should have at least 3 characters", "3 à 1 000"),
])
def test_error_messages_say_what_to_do(status, detail, words):
    assert words in error_for_status(status, detail, "http://127.0.0.1:8000").conseil


# --------------------------------------------------------------------------- #
# The interface itself (Streamlit AppTest: the script runs without a browser)
# --------------------------------------------------------------------------- #
def run_app(monkeypatch, url: str) -> AppTest:
    monkeypatch.setenv("PHISHRAG_API_URL", url)
    at = AppTest.from_file(str(APP), default_timeout=60)
    at.run()
    return at


def test_interface_shows_answer_sources_and_time(monkeypatch, api):
    at = run_app(monkeypatch, api)
    assert not at.exception and at.sidebar.success[0].value == "API connectée"
    at.slider[0].set_value(3).run()
    at.chat_input[0].set_value("Comment choisir un mot de passe ?").run()
    texts = [m.value for m in at.markdown]
    assert any("Choisissez un mot de passe long :blue[**\\[1\\]**]" in t for t in texts)
    assert len(at.expander) == 3                      # one box per source (K = 3)
    assert "· :green[cité]" in at.expander[0].label and "page" in at.expander[0].label
    assert any(c.value.startswith("Réponse en ") for c in at.caption)
    # history: a second question keeps the first answer on the page
    at.chat_input[0].set_value("Comment signaler un message ?").run()
    assert len(at.chat_message) == 4 and len(at.expander) == 6


def test_interface_api_stopped(monkeypatch):
    at = run_app(monkeypatch, dead_url())
    assert "ne répond pas" in at.sidebar.error[0].value
    at.chat_input[0].set_value("Comment choisir un mot de passe ?").run()
    assert not at.exception and any("scripts/serve.py" in e.value for e in at.error)


def test_exploration_page_is_reserved_for_etape7():
    at = AppTest.from_string(f"import sys; sys.path.insert(0, {str(ROOT / 'app')!r})\n"
                             "import exploration_page; exploration_page.show()").run()
    assert not at.exception and "étape 7" in at.info[0].value
    assert not at.get("arrow_vega_lite_chart") and not at.get("imgs")   # no chart yet


# --------------------------------------------------------------------------- #
# Rule of Étape 6: the interface only talks to the API
# --------------------------------------------------------------------------- #
def test_front_end_never_imports_the_rag_code():
    forbidden = {"phishrag.rag", "phishrag.vectorstore", "phishrag.embeddings", "phishrag.api",
                 "phishrag.chunking", "phishrag.evaluation", "chromadb", "sentence_transformers"}
    for file in (ROOT / "app").glob("*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            assert not any(n in forbidden or n.startswith(tuple(f + "." for f in forbidden)) for n in names), \
                f"{file.name} importe {names}"

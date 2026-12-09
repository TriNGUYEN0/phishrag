"""Tests of Étape 6, front-end (app/), run with: pytest.

The interface is tested for real, but without Ollama: a real HTTP server (Uvicorn, in a thread)
serves the API of the project with a fake LLM and a fake embedding model; Streamlit's AppTest
runs app/streamlit_app.py without a browser, types a question, and reads what is displayed.
    - texts: citations [n] highlighted, Markdown escaped, label of a source, link to the page;
    - api_client: a stopped API, Ollama stopped (503), empty base (409) give a clear message;
    - interface: answer + one box per source + time; error message when the API is stopped;
    - Exploration page (Étape 7): each view against the API, colour rules of the charts;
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

import charts  # noqa: E402
import pandas as pd  # noqa: E402
from api_client import ApiClient, ApiError, error_for_status  # noqa: E402
from formatting import (answer_markdown, document_link, escape_markdown, plain_block,  # noqa: E402
                        reformulation_markdown, source_label, timing_caption)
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
    assert md.count(":yellow-background[") == 2 and ":red-background[**\\[7\\]**]" in md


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
    assert any("Choisissez un mot de passe long :yellow-background[**\\[1\\]**]" in t for t in texts)
    assert len(at.expander) == 3                      # one box per source (K = 3)
    assert "· :green[cité]" in at.expander[0].label and "page" in at.expander[0].label
    assert any(c.value.startswith("Réponse en ") for c in at.caption)
    # history: a second question keeps the first answer on the page
    at.chat_input[0].set_value("Comment signaler un message ?").run()
    assert len(at.chat_message) == 4 and len(at.expander) == 6


def test_reformulation_texts():
    used = {"utilisee": True, "recherche": "consignes pour détecter un phishing", "consigne": "répondre en liste",
            "repli": None, "duree_s": 7.3}
    assert reformulation_markdown(used) == ("**Question reformulée :** consignes pour détecter un phishing  \n"
                                            "**Consigne :** répondre en liste")
    assert "**Consigne :** aucune" in reformulation_markdown({**used, "consigne": ""})
    fallback = reformulation_markdown({**used, "utilisee": False, "repli": "réponse non JSON"})
    assert "non utilisée" in fallback and "non JSON" in fallback and "question d'origine" in fallback
    r = {"duree_totale_s": 27.0, "duree_recherche_ms": 100.0, "duree_llm_s": 19.0, "modele_llm": "gemma4:e4b"}
    assert timing_caption({**r, "reformulation": used}).startswith("Réponse en 27,0 s (reformulation 7,3 s · ")
    assert "reformulation" not in timing_caption({**r, "reformulation": None})


def test_interface_reformulation_switch(monkeypatch, tmp_path):
    from test_rag import GOOD_JSON, NOISY, ScriptedLLM

    server, thread, url = start_api(tmp_path, ScriptedLLM(GOOD_JSON, ANSWER))
    try:
        at = run_app(monkeypatch, url)
        assert at.sidebar.toggle[0].value is False                      # off by default
        at.chat_input[0].set_value(NOISY).run()
        assert not any("Question reformulée" in i.value for i in at.info)
        at.sidebar.toggle[0].set_value(True).run()
        at.chat_input[0].set_value(NOISY).run()
        infos = [i.value for i in at.info]
        assert any("**Question reformulée :** consignes pour choisir un mot de passe" in i
                   and "répondre sous forme de liste" in i for i in infos)
        assert any("reformulation" in c.value for c in at.caption if c.value.startswith("Réponse en "))
    finally:
        server.should_exit = True
        thread.join()


def test_interface_api_stopped(monkeypatch):
    at = run_app(monkeypatch, dead_url())
    assert "ne répond pas" in at.sidebar.error[0].value
    at.chat_input[0].set_value("Comment choisir un mot de passe ?").run()
    assert not at.exception and any("scripts/serve.py" in e.value for e in at.error)


def run_view(url: str, view: str, setup: str = "") -> AppTest:
    """Run one view of the Exploration page against the API at url (AppTest, no browser)."""
    code = (f"import sys; sys.path.insert(0, {str(ROOT / 'app')!r})\n"
            "import streamlit as st\nfrom api_client import ApiClient\n"
            f"st.session_state['client'] = ApiClient({url!r})\n{setup}\n"
            f"import exploration_page; exploration_page.{view}()")
    return AppTest.from_string(code, default_timeout=60).run()


def test_exploration_corpus_view(api):
    at = run_view(api, "view_corpus")
    assert not at.exception
    assert [m.label for m in at.metric][:2] == ["Documents", "Passages indexés"] and at.metric[0].value == "3"
    assert len(at.get("vega_lite_chart")) >= 3                   # publishers, formats, sizes (+ keywords)
    assert any("Données du graphique" in e.label for e in at.expander)  # every chart has its table


def test_exploration_vectors_and_evaluation_views(api):
    at = run_view(api, "view_vectors")
    assert not at.exception and len(at.get("vega_lite_chart")) == 1
    at.selectbox[0].select(at.selectbox[0].options[1]).run()            # highlight one document
    assert not at.exception and "en bleu" in at.caption[-1].value
    at = run_view(api, "view_evaluation")
    assert not at.exception and len(at.get("vega_lite_chart")) == 2


def test_exploration_question_view_search_and_chat(api):
    at = run_view(api, "view_question")                                 # no chat yet: new search
    assert not at.exception and "sans appeler le LLM" in at.info[0].value
    at.text_input[0].input("Comment choisir un mot de passe ?").run()
    assert not at.exception and len(at.get("vega_lite_chart")) == 1
    chat = ("st.session_state['tours'] = [{'question': 'Mot de passe ?', 'reponse': {'question': 'Mot de passe ?', "
            "'refus': False, 'citations': [1], 'sources': [{'numero': 1, 'citee': True, 'score': 0.9, "
            "'source': 'guide.pdf', 'document': 'Guide', 'localisation': 'page 3', 'texte': 'Un mot de passe long.'}, "
            "{'numero': 2, 'citee': False, 'score': 0.8, 'source': 'rfc.txt', 'localisation': 'page 12', "
            "'texte': 'DMARC'}]}}]")
    at = run_view(api, "view_question", chat)                           # a question of the chat, with [n]
    assert not at.exception and "cite [1]" in at.caption[0].value
    assert len(at.get("vega_lite_chart")) == 1


def test_exploration_shows_the_api_error(monkeypatch):
    at = run_view(dead_url(), "view_corpus")
    assert not at.exception and "ne répond pas" in at.error[0].value


def test_charts_follow_the_colour_rules():
    docs = pd.DataFrame([{"source": "a.pdf", "editeur": "ANSSI", "langue": "fr", "format": "pdf", "nb_passages": 5},
                         {"source": "b.txt", "editeur": "IETF", "langue": "en", "format": "txt", "nb_passages": 9}])
    spec = charts.passages_by_publisher(docs).to_dict()
    assert spec["mark"]["type"] == "bar"                                # bars, not a pie
    assert spec["encoding"]["color"]["scale"]["range"] == [charts.BLUE, charts.ORANGE]   # fr blue, en orange
    assert len(charts.by_format(docs).to_dict()["hconcat"]) == 2        # two charts, never two y axes
    points = pd.DataFrame([{"x": 0.1, "y": 0.2, "document": "Guide", "editeur": "ANSSI", "langue": "fr",
                            "localisation": "page 1", "extrait": "…"}])
    highlighted = charts.projection(points, "Guide").to_dict()["encoding"]["color"]
    assert highlighted["condition"]["value"] == charts.BLUE and highlighted["value"] == charts.GREY
    scores = pd.DataFrame([{"passage": "[1] Guide", "score": 0.87, "editeur": "", "statut": "cité [n]", "extrait": ""}])
    spec = charts.question_scores(scores, True).to_dict()
    assert spec["mark"]["type"] == "circle" and spec["encoding"]["x"]["scale"]["zero"] is False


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


# --------------------------------------------------------------------------- #
# Look "dossier d'enquête" (app/theme.py, 09/12)
# --------------------------------------------------------------------------- #
def test_theme_downloads_nothing():
    """100 % local: no web font, no remote image, no @import (same rule as the local favicon)."""
    import base64
    import re

    import theme

    html = (theme.CSS + theme.masthead("k", "T", "x", [("1", "doc")]) + theme.cover()
            + theme.follow("question", 1) + theme.follow("answer", 1))
    for data in re.findall(r"base64,([A-Za-z0-9+/=]+)", html):   # the logo: an SVG written here
        html += base64.b64decode(data).decode("utf-8")
    assert "@import" not in html and "url(" not in html
    assert set(re.findall(r"https?://[^\s\"']+", html)) == {"http://www.w3.org/2000/svg"}   # XML namespace only


def test_follow_script_is_hidden_unique_per_turn_and_checked():
    """The scroll helper: no space in the page, one different script per turn (run once), two kinds only."""
    import pytest

    import theme

    q, a = theme.follow("question", 4), theme.follow("answer", 4)
    assert 'class="pr-follow"' in q and '"question"' in q and "__KIND__" not in q
    assert '"answer"' in a and a != q and theme.follow("answer", 5) != a
    assert '[data-testid="stElementContainer"]:has(.pr-follow) { display: none; }' in theme.CSS
    assert "prefers-reduced-motion" in q   # instant jump instead of a glide
    with pytest.raises(ValueError):
        theme.follow("bas", 1)


def test_theme_report_badges_and_texts_are_escaped():
    import theme

    r = {"refus": False, "sans_citation": False, "citations_invalides": []}
    assert "sourcé" in theme.report_label(3, r) and "n° 03" in theme.report_label(3, r)
    assert "à vérifier" in theme.report_label(1, {**r, "sans_citation": True})
    assert "sans réponse" in theme.report_label(1, {**r, "refus": True})
    assert "HORS DOSSIER" in theme.stamp(5) and "5 passages" in theme.stamp(5)
    assert "<mark>[1]</mark> <mark>[3]</mark>" in theme.evidence_header(5, [1, 3])
    assert "citées : aucune" in theme.evidence_header(5, [])
    assert "&lt;script&gt;" in theme.question_html("<script>alert(1)</script>")   # text of the user

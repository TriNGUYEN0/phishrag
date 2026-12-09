"""Étape 6 — Front-end of PhishRAG (Streamlit): a chat that calls the REST API and shows the sources.

Run (two terminals, from the project root):
    python scripts/serve.py                  # 1. the API (http://127.0.0.1:8000), Ollama must run too
    streamlit run app/streamlit_app.py       # 2. the interface (http://127.0.0.1:8501)
The Streamlit settings (local address only, no usage statistics sent) are in .streamlit/config.toml.

Pages:
    Chat (chat_page.py)                  question -> POST /ask -> answer with [n] + sources
    Exploration (exploration_page.py)    empty for now: the dataviz of Étape 7 will go there
The sidebar shows the state of the API (GET /stats) on every page.

Only two modules of the project are used: api_client.py (HTTP) and phishrag.config (reading
config.yaml). The RAG code (rag.py, vectorstore.py, embeddings.py) is never imported here:
tests/test_frontend.py checks it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))  # for phishrag.config only (config.yaml)
from phishrag.config import get_config  # noqa: E402

import chat_page  # noqa: E402  (app/ is on sys.path: Streamlit adds the folder of the script)
import exploration_page  # noqa: E402
import theme  # noqa: E402
from api_client import ApiClient, ApiError, api_url  # noqa: E402


@st.cache_data(ttl=30, show_spinner=False)
def cached_stats(base_url: str, timeout_s: float) -> dict:
    """GET /stats, kept 30 s (Streamlit runs the script again after every click). Errors are not kept."""
    return ApiClient(base_url, timeout_stats_s=timeout_s).stats()


def sidebar_state(client: ApiClient) -> None:
    """State of the system: is the API running, is the base indexed, which models."""
    st.sidebar.html(theme.cover())
    st.sidebar.html(theme.side_label("État du système"))
    st.session_state["stats"] = None
    try:
        s = cached_stats(client.base_url, client.timeout_stats_s)
    except ApiError as err:
        st.sidebar.error(f"**{err.titre}**  \n{err.conseil}", icon=":material/cloud_off:")
        if st.sidebar.button("Vérifier à nouveau"):
            st.rerun()
        return
    st.session_state["stats"] = s
    if not s["indexee"]:
        st.sidebar.warning(f"**API lancée, mais la base est vide.**  \ncurl -X POST {client.base_url}/index")
        return
    st.sidebar.success("API connectée", icon=":material/check_circle:")
    st.sidebar.html(theme.ledger([
        ("corpus ·", f"{s['nb_documents']} documents"),
        ("base   ·", f"{s['nb_passages']:,} passages".replace(",", " ")),
        ("vecteur·", s["modele"].split("/")[-1]),
        ("LLM    ·", f"{s.get('modele_llm') or '?'} ({s.get('serveur_llm') or '?'})"),
    ]))


def main() -> None:
    cfg = get_config()
    # Local icon file: with page_icon=":material/phishing:", Streamlit downloads the icon from
    # fonts.gstatic.com (seen with the network cut, Étape 7).
    st.set_page_config(page_title="PhishRAG", page_icon=str(ROOT / "app" / "favicon.png"), layout="centered")
    front = cfg["frontend"]
    client = ApiClient(api_url(cfg), front["delai_stats_s"], front["delai_reponse_s"], front["delai_analyse_s"])
    st.session_state["client"] = client
    st.session_state.setdefault("top_k", cfg["retrieval"]["top_k"])
    st.session_state.setdefault("reformulation_defaut", cfg.get("reformulation", {}).get("active_par_defaut", False))

    st.html(theme.CSS)   # the "dossier d'enquête" look (app/theme.py)
    # Pages in the top bar (not in the sidebar): the sidebar stays the "file cover" with the state and settings.
    page = st.navigation([
        st.Page(chat_page.show, title="Chat", url_path="chat", default=True),
        st.Page(exploration_page.show, title="Exploration", url_path="exploration"),
    ], position="top")
    sidebar_state(client)
    page.run()


main()

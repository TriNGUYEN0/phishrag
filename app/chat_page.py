"""Étape 6 — Chat page: question -> POST /ask -> answer with [n] + sources (file, page/section, publisher).

The history lives in st.session_state["tours"] (one list per browser tab): it disappears when the
page is reloaded. Each question is sent ALONE to the API: the assistant does not remember the
previous questions (the RAG of Étape 5 has no conversation memory).
"""
from __future__ import annotations

from dataclasses import asdict

import streamlit as st

from api_client import ApiError
from formatting import (answer_markdown, document_link, frn, plain_block, reformulation_markdown, source_label,
                        timing_caption)

WAIT_MESSAGE = "Réponse en cours… (recherche des passages, puis rédaction par le LLM, ~20 s sur CPU)"
WAIT_REFORMULATION = "Réponse en cours… (reformulation de la question, recherche, puis rédaction, ~30 s sur CPU)"


def render_error(err: dict) -> None:
    st.error(f"**{err['titre']}**  \n{err['conseil']}", icon=":material/error:")
    if err.get("detail"):
        st.caption(f"Détail : {err['detail'][:300]}")


def render_source(src: dict) -> None:
    with st.expander(source_label(src)):
        doc = src.get("titre_document") or src.get("document") or src["source"]
        st.markdown(f"**Document :** {doc}" + (f" — *{src['editeur']}*" if src.get("editeur") else ""))
        details = [f"format {src['format'].upper()}", f"langue {src.get('langue') or '?'}",
                   f"similarité {frn(src['score'], 2)}"]
        if src.get("titre"):
            details.insert(0, f"titre de la partie : « {src['titre']} »")
        st.caption(" · ".join(details))
        found, read = st.tabs(["Passage trouvé", "Texte lu par le LLM"])
        with found:
            st.markdown(plain_block(src["texte"]))
        with read:
            st.markdown(plain_block(src.get("contexte") or src["texte"]))
            st.caption("Le passage trouvé et ses voisins de la même page ou section (contexte élargi).")
        link = document_link(src)
        if link:
            st.markdown(f"[Ouvrir le document original ({src['localisation']})]({link})")


def render_answer(r: dict) -> None:
    if r.get("reformulation"):
        st.info(reformulation_markdown(r["reformulation"]), icon=":material/edit_note:")
    if r["refus"]:
        st.info("**Pas de réponse dans le corpus.** L'assistant dit qu'il ne sait pas au lieu d'inventer.",
                icon=":material/help:")
    st.markdown(answer_markdown(r["reponse"], r["citations"]))
    if r["sans_citation"]:
        st.warning("Cette réponse ne cite aucun passage : vérifiez-la dans les sources ci-dessous.")
    if r["citations_invalides"]:
        st.warning(f"Numéros cités qui ne sont pas des sources : {r['citations_invalides']}.")
    st.caption(timing_caption(r))
    if r["refus"]:
        st.caption(f"{len(r['sources'])} passages ont été lus ; aucun ne contient la réponse.")
    else:
        cited = ", ".join(f"[{n}]" for n in r["citations"]) or "aucune"
        st.markdown(f"**Sources** (citées : {cited})")
    for src in r["sources"]:
        render_source(src)


def render_turn(turn: dict, last: bool) -> None:
    with st.chat_message("user"):
        st.markdown(turn["question"].replace("$", r"\$"))
    if turn.get("reponse"):
        with st.chat_message("assistant"):
            render_answer(turn["reponse"])
    elif turn.get("erreur"):
        with st.chat_message("assistant"):
            render_error(turn["erreur"])
    elif not last:  # a new question was sent while this one was waiting: Streamlit stopped the wait
        with st.chat_message("assistant"):
            st.caption("Réponse interrompue : une autre question a été envoyée pendant l'attente.")


def ask(turn: dict, k: int, reformulation: bool) -> None:
    """Send the question, show the waiting message, then keep the answer (or the error) in the turn."""
    client = st.session_state["client"]
    with st.chat_message("assistant"):
        with st.spinner(WAIT_REFORMULATION if reformulation else WAIT_MESSAGE, show_time=True):
            try:
                turn["reponse"] = client.ask(turn["question"], k, reformulation)
            except ApiError as err:
                turn["erreur"] = asdict(err)
        if turn.get("reponse"):
            render_answer(turn["reponse"])
        else:
            render_error(turn["erreur"])


def show() -> None:
    tours = st.session_state.setdefault("tours", [])
    with st.sidebar:
        k = st.slider("Passages donnés au LLM (K)", 1, 10, st.session_state.get("top_k", 5),
                      help="Le système cherche les K passages les plus proches de la question.")
        reformulation = st.toggle(
            "Reformuler la question", value=st.session_state.get("reformulation_defaut", False),
            help="Avant la recherche, le LLM corrige les fautes et sépare la demande de forme (liste, tableau…). "
                 "Utile pour une question écrite vite ; ajoute ~8 s par question sur CPU.")
        if st.button("Nouvelle conversation", icon=":material/delete:", disabled=not tours):
            tours.clear()
            st.rerun()

    st.title("PhishRAG")
    st.caption("Questions sur l'hameçonnage : les réponses viennent uniquement des documents du corpus, "
               "avec leurs sources. Chaque question est traitée seule (pas de mémoire de la conversation).")
    # Read the chat box first (it stays at the bottom of the page anyway): the example disappears
    # as soon as the first question is sent, not one click later.
    question = st.chat_input("Posez une question sur l'hameçonnage…")
    if not tours and not question:
        st.info("Exemple : « Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à "
                "Info Escroqueries, et à quels horaires ? »", icon=":material/lightbulb:")
    for i, turn in enumerate(tours):
        render_turn(turn, last=i == len(tours) - 1)
    if question and question.strip():
        turn = {"question": question.strip()}
        tours.append(turn)
        render_turn(turn, last=True)
        ask(turn, k, reformulation)

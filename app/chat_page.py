"""Étape 6 — Chat page: question -> POST /ask -> answer with [n] + sources (file, page/section, publisher).

The history lives in st.session_state["tours"] (one list per browser tab): it disappears when the
page is reloaded. Each question is sent ALONE to the API: the assistant does not remember the
previous questions (the RAG of Étape 5 has no conversation memory).

Look (09/12): "dossier d'enquête" style of app/theme.py — question n°, answer = report with a status
badge, sources = pieces of evidence, refused question = red stamp "HORS DOSSIER". When the page is
empty, three example cases can be opened with one click (two in the corpus, one trap question).
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import streamlit as st

import theme
from api_client import ApiError
from formatting import (answer_markdown, document_link, frn, plain_block, reformulation_markdown, source_label,
                        timing_caption)

HERE = Path(__file__).resolve().parent
AVATAR_USER = str(HERE / "avatar_user.png")
AVATAR_ASSISTANT = str(HERE / "avatar_assistant.png")

WAIT_MESSAGE = "Le LLM local travaille sur le processeur (~20 s)"
WAIT_REFORMULATION = "Le LLM local travaille sur le processeur (~30 s avec la reformulation)"

# Example cases shown on the empty page (questions Q10, Q08 and Q11 of data/eval/questions.json).
EXAMPLES = [
    ("Signaler", "Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, "
                 "et à quels horaires ?", False),
    ("SPF et DMARC", "Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de "
                     "messagerie, et qu'ajoute DMARC ?", False),
    ("Question piège", "Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation "
                       "de données dont le vecteur initial est l'hameçonnage ?", True),
]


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


def render_answer(r: dict, n: int, animate: bool = False) -> None:
    """animate=True only for the answer that has just arrived (the history does not move again)."""
    st.html(theme.report_label(n, r, animate))
    if r.get("reformulation"):
        st.info(reformulation_markdown(r["reformulation"]), icon=":material/edit_note:")
    if r["refus"]:
        st.html(theme.stamp(len(r["sources"]), animate))
    else:
        st.markdown(answer_markdown(r["reponse"], r["citations"]))
    if r["sans_citation"]:
        st.warning("Cette réponse ne cite aucun passage : vérifiez-la dans les pièces ci-dessous.")
    if r["citations_invalides"]:
        st.warning(f"Numéros cités qui ne sont pas des sources : {r['citations_invalides']}.")
    st.caption(timing_caption(r))
    st.html(theme.evidence_header(len(r["sources"]), r["citations"]))
    for src in r["sources"]:
        render_source(src)


def render_question(turn: dict, n: int, animate: bool = False) -> None:
    with st.chat_message("user", avatar=AVATAR_USER):
        st.html(theme.question_label(n))
        st.html(theme.question_html(turn["question"], animate))


def render_turn(turn: dict, last: bool, n: int) -> None:
    render_question(turn, n)
    if turn.get("reponse"):
        with st.chat_message("assistant", avatar=AVATAR_ASSISTANT):
            render_answer(turn["reponse"], n)
    elif turn.get("erreur"):
        with st.chat_message("assistant", avatar=AVATAR_ASSISTANT):
            render_error(turn["erreur"])
    elif not last:  # a new question was sent while this one was waiting: Streamlit stopped the wait
        with st.chat_message("assistant", avatar=AVATAR_ASSISTANT):
            st.caption("Réponse interrompue : une autre question a été envoyée pendant l'attente.")


def ask(turn: dict, k: int, reformulation: bool, n: int) -> None:
    """Send the question, show the waiting message, then keep the answer (or the error) in the turn."""
    client = st.session_state["client"]
    stats = st.session_state.get("stats") or {}
    with st.chat_message("assistant", avatar=AVATAR_ASSISTANT):
        # One slot: the waiting panel (scan line + steps), then the answer IN ITS PLACE, in one step.
        # Why one slot: with "empty the panel, then write below", the next rerun drew this message with
        # fewer elements, and Streamlit left the extra old ones on screen until the end of that run
        # (the page then moved by 56-81 px when the next answer arrived).
        panel = st.empty()
        with panel.container():
            st.html(theme.waiting(k, stats.get("nb_passages"), stats.get("modele_llm") or "LLM", reformulation))
            # Bring the new question and the waiting panel on screen (see theme.follow: why a script).
            st.html(theme.follow("question", n), unsafe_allow_javascript=True)
        with st.spinner(WAIT_REFORMULATION if reformulation else WAIT_MESSAGE, show_time=True):
            try:
                turn["reponse"] = client.ask(turn["question"], k, reformulation)
            except ApiError as err:
                turn["erreur"] = asdict(err)
        with panel.container():
            if turn.get("reponse"):
                render_answer(turn["reponse"], n, animate=True)
            else:
                render_error(turn["erreur"])
            # Then show the start of the answer, not the end of its list of sources.
            st.html(theme.follow("answer", n), unsafe_allow_javascript=True)


def open_example(question: str) -> None:
    st.session_state["question_exemple"] = question


def examples() -> None:
    """Three example cases on the empty page: one click sends the question."""
    st.html('<div class="pr-section">Dossiers à ouvrir · cliquez pour lancer l\'enquête</div>')
    with st.container(key="exemples"):
        cols = st.columns(len(EXAMPLES))
        for i, (col, (label, question, trap)) in enumerate(zip(cols, EXAMPLES), start=1):
            with col:
                st.html(theme.case_tag(i, label, trap))
                st.button(question, key=f"exemple_{i}", on_click=open_example, args=(question,),
                          width="stretch")


def masthead_chips() -> list[tuple[str, str]]:
    s = st.session_state.get("stats") or {}
    if not s.get("indexee"):
        return [("100 %", "local"), ("0", "donnée envoyée sur Internet")]
    return [(str(s["nb_documents"]), "documents"), (f"{s['nb_passages']:,}".replace(",", " "), "passages"),
            (str(s.get("modele_llm") or "?"), "en local"), ("0", "donnée envoyée sur Internet")]


def show() -> None:
    tours = st.session_state.setdefault("tours", [])
    with st.sidebar:
        st.html(theme.side_label("Réglages de l'enquête"))
        k = st.slider("Passages donnés au LLM (K)", 1, 10, st.session_state.get("top_k", 5),
                      help="Le système cherche les K passages les plus proches de la question.")
        reformulation = st.toggle(
            "Reformuler la question", value=st.session_state.get("reformulation_defaut", False),
            help="Avant la recherche, le LLM corrige les fautes et sépare la demande de forme (liste, tableau…). "
                 "Utile pour une question écrite vite ; ajoute ~8 s par question sur CPU.")
        if st.button("Nouvelle enquête", disabled=not tours):
            tours.clear()
            st.rerun()

    st.html(theme.masthead(
        "Cellule d'analyse anti-hameçonnage", "Phish<em>RAG</em>",
        "Posez une question sur l'hameçonnage. Chaque réponse vient seulement des documents du corpus "
        "et montre ses pièces : le fichier et la page. Chaque question est traitée seule.",
        masthead_chips()))
    # Read the chat box first (it stays at the bottom of the page anyway): the examples disappear
    # as soon as the first question is sent, not one click later.
    question = st.chat_input("Décrivez le message suspect ou posez votre question…")
    question = question or st.session_state.pop("question_exemple", None)
    if not tours and not question:
        examples()
    for i, turn in enumerate(tours, start=1):
        render_turn(turn, last=i == len(tours), n=i)
    if question and question.strip():
        turn = {"question": question.strip()}
        tours.append(turn)
        render_question(turn, len(tours), animate=True)
        ask(turn, k, reformulation, len(tours))

"""Étape 7 — "Exploration" page: the analytic mode, next to the conversational mode (Chat page).

Four views; only the chosen one is computed (st.segmented_control), so the slow one (2-D projection,
~20 s the first time) never slows down the others:
    Corpus       documents and passages per publisher / format / language, passage sizes, theme keywords
    Vecteurs     every passage vector seen in 2 dimensions (PCA), one document can be highlighted
    Évaluation   the comparisons that justified the choices (Étape 3: hit@K, Étape 5: LLM)
    Une question the passages found for one question, their similarity, and which ones the LLM cited
All data come from the API (GET /analyse/..., POST /search) or from the chat history of this page.
"""
from __future__ import annotations

from dataclasses import asdict

import pandas as pd
import streamlit as st

import charts
import theme
from api_client import ApiClient, ApiError
from chat_page import render_error
from formatting import frn

VIEWS = ["Corpus", "Vecteurs (2D)", "Évaluation", "Une question"]


@st.cache_data(ttl=600, show_spinner=False)
def load(base_url: str, kind: str, timeout_s: float) -> dict:
    """GET /analyse/<kind>, kept 10 minutes in the page (errors are not kept)."""
    return ApiClient(base_url, timeout_analyse_s=timeout_s).analyse(kind)


def fetch(kind: str, message: str) -> dict | None:
    client: ApiClient = st.session_state["client"]
    try:
        with st.spinner(message, show_time=True):
            return load(client.base_url, kind, client.timeout_analyse_s)
    except ApiError as err:
        render_error(asdict(err))
        return None


def data_table(df: pd.DataFrame, label: str = "Données du graphique") -> None:
    """Every chart has its table: the values can be read without the tooltip."""
    with st.expander(label):
        st.dataframe(df, hide_index=True, width="stretch")


# --------------------------------------------------------------------------- #
# Views
# --------------------------------------------------------------------------- #
def view_corpus() -> None:
    data = fetch("corpus", "Lecture de la base de passages…")
    if not data:
        return
    docs, passages = pd.DataFrame(data["documents"]), pd.DataFrame(data["passages"])
    english = passages["langue"].eq("en").mean()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Documents", data["nb_documents"])
    c2.metric("Passages indexés", f"{data['nb_passages']:,}".replace(",", " "))
    c3.metric("Passages en anglais", f"{frn(100 * english, 0)} %")
    c4.metric("Longueur médiane", f"{int(passages['longueur'].median())} car.")
    st.caption(f"Base : {data['base']['modele']}, découpage {data['base']['strategie']} "
               f"{data['base']['taille']} caractères, indexée le {data['base']['date_indexation'][:10]}.")

    st.altair_chart(charts.passages_by_publisher(docs), width="stretch")
    fr_docs = int(docs["langue"].eq("fr").sum())
    st.caption(f"{frn(100 * english, 0)} % des passages sont en anglais (RFC de l'IETF, MITRE), alors que {fr_docs} "
               f"documents sur {len(docs)} sont en français : les RFC sont longues.")
    data_table(docs[["document", "editeur", "format", "langue", "nb_passages", "longueur_moyenne"]])

    st.altair_chart(charts.by_format(docs))
    data_table(docs.groupby("format", as_index=False).agg(documents=("source", "count"),
                                                         passages=("nb_passages", "sum")))

    target = data["base"]["taille"] or 300
    short = passages["longueur"].lt(target / 2).mean()
    st.altair_chart(charts.length_histogram(passages, target), width="stretch")
    st.caption(f"Presque tous les passages font environ {target} caractères (découpage en taille fixe). "
               f"{frn(100 * short, 0)} % font moins de {target // 2} caractères : ce sont des fins de page ou de "
               "section (un passage ne dépasse jamais une page, pour que la citation reste juste).")
    data_table(passages["longueur"].describe().round(0).rename("longueur").reset_index(), "Résumé statistique")

    kw = data.get("mots_cles")
    if not kw:
        st.info("Mots-clés indisponibles : data/clean/ est absent (lancer scripts/parse.py).")
        return
    st.altair_chart(charts.keyword_totals(kw["total"]), width="stretch")
    per_1000 = st.toggle("Pour 1 000 mots (sinon : nombre d'occurrences)", value=True,
                         help="Pour 1 000 mots, un long document ne domine pas seulement parce qu'il est long.")
    rows = pd.DataFrame(kw["par_document"])
    st.altair_chart(charts.keyword_heatmap(rows, "pour_1000_mots" if per_1000 else "occurrences"),
                    width="stretch")
    st.caption("Lecture : plus la case est foncée, plus le mot revient dans le document. Les mots-clés sont "
               "dans config.yaml (section analyse) ; ils sont comptés dans le texte nettoyé de l'étape 2.")
    data_table(rows)


def view_vectors() -> None:
    data = fetch("projection", "Calcul de la projection des 4 600 vecteurs (~20 s la première fois)…")
    if not data:
        return
    points = pd.DataFrame(data["points"])
    v1, v2 = data["variance_expliquee"]
    st.caption(f"Chaque point est un passage. Deux passages proches ont un sens proche pour le modèle. "
               f"Les 768 nombres de chaque vecteur sont réduits à 2 (ACP) : l'axe 1 montre {frn(100 * v1, 0)} % "
               f"des différences, l'axe 2 {frn(100 * v2, 0)} %. La carte est donc très simplifiée.")
    by_lang = points.groupby("langue")["x"].mean()
    if {"fr", "en"} <= set(by_lang.index) and by_lang["fr"] * by_lang["en"] < 0:
        st.caption("Observation : l'axe 1 sépare surtout les passages français et anglais. Pour le modèle, la "
                   "langue est la plus grande différence entre les passages, avant le sujet.")
    documents = ["(couleur = langue)"] + sorted(points["document"].unique())
    choice = st.selectbox("Mettre un document en évidence", documents)
    highlight = None if choice == documents[0] else choice
    st.altair_chart(charts.projection(points, highlight), width="stretch")
    if highlight:
        st.caption(f"{(points['document'] == highlight).sum()} passages de « {highlight} » en bleu.")
    data_table(points.groupby(["document", "langue"], as_index=False)
               .agg(passages=("x", "size"), x_moyen=("x", "mean"), y_moyen=("y", "mean")).round(3),
               "Position moyenne de chaque document")


def view_evaluation() -> None:
    data = fetch("evaluation", "Lecture des résultats des étapes 3 et 5…")
    if not data:
        return
    search = pd.DataFrame(data["recherche"])
    if not search.empty:
        st.altair_chart(charts.search_evaluation(search), width="stretch")
        st.caption("Chaque ligne est une configuration (modèle · découpage · taille) testée à l'étape 3 sur 21 "
                   "questions. La configuration retenue trouve le bon passage dans le top 5 pour toutes les questions.")
        data_table(search[["configuration", "hit@1", "hit@5", "mrr", "retenue"]])
    llm = pd.DataFrame(data["llm"])
    if not llm.empty:
        st.altair_chart(charts.llm_evaluation(llm), width="stretch")
        st.caption("En haut à gauche = bon et rapide. Au 2e tour, qwen3.5:4b (17) et gemma4:e4b (16) sont à égalité "
                   "selon la règle de choix (écart d'une question) : gemma4:e4b est retenu car plus rapide.")
        data_table(llm[["tour", "combinaison", "justes_et_sourcees", "justes", "sans_citation", "refus_q11",
                        "duree_moyenne_s", "retenue"]])


def view_question() -> None:
    """Analytic mode for one question: a question of the chat (with its citations) or a new search."""
    asked = [t for t in st.session_state.get("tours", []) if t.get("reponse")]
    options = [f"Chat : {t['question'][:90]}" for t in asked] + ["Nouvelle recherche (sans LLM)"]
    choice = st.selectbox("Question à analyser", options, index=len(options) - 1 if not asked else 0)
    if choice.startswith("Chat : "):
        r = asked[options.index(choice)]["reponse"]
        sources, with_citations = r["sources"], True
        st.markdown(f"**Question :** {r['question']}")
        ref = r.get("reformulation")
        if ref and ref.get("utilisee"):  # the passages were found with the rewritten question
            st.markdown(f"**Texte cherché (reformulé) :** {ref['recherche']}")
        st.caption("Réponse : " + ("refus (« Je ne sais pas »)" if r["refus"] else
                                   f"cite {', '.join(f'[{n}]' for n in r['citations']) or 'aucun passage'}"))
    else:
        question = st.text_input("Question", placeholder="Ex. : Que faire après avoir cliqué sur un lien douteux ?")
        k = st.slider("Nombre de passages (K)", 3, 15, 10)
        if not question or len(question.strip()) < 3:
            st.info("Écrivez une question : l'API cherche les passages les plus proches, sans appeler le LLM "
                    "(moins d'une seconde).")
            return
        try:
            with st.spinner("Recherche…"):
                found = st.session_state["client"].search(question.strip(), k)
        except ApiError as err:
            render_error(asdict(err))
            return
        sources = [{**h, "numero": h["rang"], "citee": False} for h in found["resultats"]]
        with_citations = False
    df = pd.DataFrame([{
        # "document" is "<publisher> – <short title>": the publisher is in the tooltip, the label stays short
        "passage": f"[{s['numero']}] {(s.get('document') or s['source']).split(' – ')[-1]} · {s['localisation']}",
        "score": s["score"], "editeur": s.get("editeur", ""), "statut": "cité [n]" if s["citee"] else "non cité",
        "extrait": " ".join(s["texte"].split())[:120]} for s in sources])
    st.altair_chart(charts.question_scores(df, with_citations), width="stretch")
    gap = df["score"].max() - df["score"].min()
    st.caption(f"Écart entre le meilleur et le dernier passage : {frn(gap, 3)}. Les scores sont proches : la "
               "similarité seule ne dit pas si la réponse est dans le corpus (étape 4 : Q11, hors corpus, a un "
               "score de 0,868, comme Q01 à 0,876). C'est le LLM qui refuse (« Je ne sais pas »).")
    data_table(df)


def show() -> None:
    st.html(theme.masthead(
        "Salle d'analyse · mode analytique", "Exploration <em>du corpus</em>",
        "La vue d'ensemble du corpus et de la base de passages. Le mode conversationnel (questions précises) "
        "est sur la page Chat."))
    view = st.segmented_control("Vue", VIEWS, default=VIEWS[0], label_visibility="collapsed") or VIEWS[0]
    {"Corpus": view_corpus, "Vecteurs (2D)": view_vectors, "Évaluation": view_evaluation,
     "Une question": view_question}[view]()

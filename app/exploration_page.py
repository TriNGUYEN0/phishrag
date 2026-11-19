"""Étape 7 (to do) — "Exploration" page: the analytic mode next to the chat.

Étape 6 only reserves the place, without any chart. Planned (course sheet, Étape 7): documents per
format, frequent keywords, histogram of the passage sizes; and a 2-D projection of the vectors.
Like the chat, this page will read its data through the API (GET /stats, and a new route if needed).
"""
from __future__ import annotations

import streamlit as st


def show() -> None:
    st.title("Exploration du corpus")
    st.caption("Mode analytique, à côté du mode conversationnel.")
    st.info("Cette page sera remplie à l'étape 7 (dataviz).", icon=":material/construction:")
    st.markdown("Indicateurs prévus :\n"
                "- répartition des documents et des passages par format ;\n"
                "- mots-clés les plus fréquents ;\n"
                "- histogramme de la taille des passages ;\n"
                "- projection en 2 dimensions des vecteurs des passages.")

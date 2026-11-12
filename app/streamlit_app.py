"""Étapes 6-7 — Front-end Streamlit (stub).

Role:
    - Étape 6: chat interface; under each answer, list the sources
      (file + page/section, clickable when possible). Calls the REST API
      (POST /ask), never the Python modules directly.
    - Étape 7: "Exploration" tab with dataviz of the corpus and of the index
      (documents per format/source, chunk length histogram, 2-D projection
      of embeddings with UMAP/t-SNE, most frequent terms).

TODO (Étapes 6-7):
    - [ ] st.chat_input / st.chat_message
    - [ ] requests.post(f"{API_URL}/ask", json={"question": q})
    - [ ] st.expander("Sources") under each answer
    - [ ] exploration tab reading data/audit/stats.json
"""

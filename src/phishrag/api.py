"""Étapes 4-5 — API REST FastAPI (stub).

Routes (same names as the course example, Étape 4; /ask comes with Étape 5):
    POST /index    parse -> chunk -> embed -> store the corpus in Chroma;
                   returns the number of indexed passages
    GET  /stats    number of passages, documents per format, embedding model
    POST /search   {"question": str, "k": int} -> K closest passages + source, page, titre, score
    POST /ask      {"question": str} -> {"reponse": str, "sources": [...]}  (Étape 5, LLM via Ollama)

Run locally with:  uvicorn phishrag.api:app --reload
The front-end (app/streamlit_app.py) only talks to this API.

TODO (Étapes 4-5):
    - [ ] FastAPI app + pydantic models for each route
    - [ ] pytest with FastAPI TestClient
"""

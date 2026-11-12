"""Étape 3 — Vectorisation locale (stub).

Models compared (all multilingual, run locally with sentence-transformers):
    - sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2  (384 dims, light: starting point)
    - intfloat/multilingual-e5-base   (768 dims) — REQUIRES prefixes:
          "query: "   before every question
          "passage: " before every passage
      Without them the results are much worse (course sheet "Choisir ses modèles").
    - BAAI/bge-m3                     (1024 dims, heavier, made for longer texts)
Excluded: all-MiniLM-L6-v2 — built for English, the course sheet advises against
it for a French corpus.

Why multilingual: questions are in French, 6 documents are in English (RFC, MITRE).

Important: changing the embedding model means re-indexing the whole corpus.
The model name is stored with the vectors (see vectorstore.py).

TODO (Étape 3):
    - [ ] embed_passages(texts, model) / embed_query(text, model), prefixes from config.yaml
    - [ ] normalised vectors (cosine similarity = dot product)
    - [ ] compare the 3 models with hit@K on the 10 questions + CPU time
"""


def embed_passages(texts: list[str], model_name: str) -> list[list[float]]:
    """One vector per passage (TODO Étape 3)."""
    raise NotImplementedError("Étape 3")


def embed_query(text: str, model_name: str) -> list[float]:
    """Vector of a question (TODO Étape 3)."""
    raise NotImplementedError("Étape 3")

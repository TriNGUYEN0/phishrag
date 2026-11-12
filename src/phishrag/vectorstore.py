"""Étape 4 — Base vectorielle Chroma (stub).

Storage: persistent Chroma database in data/chroma/ (git-ignored; rebuilt by POST /index).
Choice to justify against FAISS (vectors only) and Qdrant (needs a server): see docs/CHOIX.md.

For each passage (course example, Étape 4):
    id        "<document>-<numéro>", e.g. "anssi_guide-interconnexion-internet_2020-12"
    embedding vector from embeddings.py
    document  text of the passage, returned to the user
    metadata  {"source": <file name>, "format": "pdf", "page": 51 or null, "titre": "..." or ""}

Model safety (course sheet pitfall "deux modèles différents"):
    the embedding model name is stored in the COLLECTION metadata at indexing
    time; a search with another model must raise an explicit error instead of
    returning absurd results.

TODO (Étape 4):
    - [ ] build_index(passages, vectors, model_name)  (delete and recreate the collection)
    - [ ] stats() -> number of passages, documents, formats, model name
    - [ ] search(query_vector, k, model_name) -> passages + metadata + score
"""


class ModelMismatchError(RuntimeError):
    """Raised when the query model differs from the model used to index."""


def search(query: str, k: int = 5) -> list[dict]:
    """Return the k most similar passages (TODO Étape 4)."""
    raise NotImplementedError("Étape 4")

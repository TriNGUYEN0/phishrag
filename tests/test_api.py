"""Tests of Étape 4, REST API (src/phishrag/api.py), run with: pytest.

FastAPI's TestClient calls the routes without starting a server. The services are small
fakes (a 4-passage index in a temporary folder, a fake embedding model), so the tests are
fast and do not touch data/chroma/.
    - POST /index returns the number of indexed passages (official instructions, Étape 4);
    - GET /stats describes the base (before and after indexing);
    - POST /search returns K passages with source, format, page/section, titre, score;
    - wrong requests give a 422 error; a search before indexing or with another model, a 409.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from phishrag.api import Services, create_app  # noqa: E402
from phishrag.embeddings import save_index  # noqa: E402
from phishrag.vectorstore import VectorStore, index_from_chunks  # noqa: E402

from test_vectorstore import MODEL, make_chunks  # noqa: E402


class FakeEmbedder:
    """Question -> fixed vector: a question about passwords points to passage guide-0, etc."""

    def __init__(self, model_name: str = MODEL):
        self.model_name = model_name

    def embed_queries(self, questions):
        q = questions[0].lower()
        if "mot de passe" in q:
            v = [1, 0.2, 0, 0]
        elif "signaler" in q:
            v = [0, 0, 1, 0.1]
        else:
            v = [0.5, 0.5, 0.5, 0.5]
        v = np.array(v, dtype=np.float32)
        return (v / np.linalg.norm(v))[None, :]


def make_client(tmp_path: Path, embedder=None, chunks_dir: Path | None = None) -> TestClient:
    chunks, vectors = make_chunks()
    folder = chunks_dir or tmp_path / "chunks"
    if chunks_dir is None:
        save_index(folder, chunks, vectors, {"modele": MODEL, "strategie": "taille_fixe", "taille": 300})
    store = VectorStore(tmp_path / "chroma", "test_api")
    services = Services(store=store, embedder=embedder or FakeEmbedder(),
                        indexer=lambda s: index_from_chunks(s, folder, MODEL))
    return TestClient(create_app(services))


@pytest.fixture
def client(tmp_path) -> TestClient:
    return make_client(tmp_path)


def test_stats_before_index(client):
    r = client.get("/stats")
    assert r.status_code == 200
    assert r.json()["indexee"] is False and r.json()["nb_passages"] == 0


def test_search_before_index_is_409(client):
    r = client.post("/search", json={"question": "Comment choisir un mot de passe ?"})
    assert r.status_code == 409
    assert "POST /index" in r.json()["detail"]


def test_index_returns_number_of_passages(client):
    r = client.post("/index")
    assert r.status_code == 200
    body = r.json()
    assert body["nb_passages_indexes"] == 4 and body["nb_documents"] == 3
    assert body["modele"] == MODEL and body["dimension"] == 4


def test_stats_after_index(client):
    client.post("/index")
    body = client.get("/stats").json()
    assert body["indexee"] is True
    assert body["nb_passages"] == 4 and body["nb_documents"] == 3
    assert body["passages_par_format"] == {"html": 1, "pdf": 2, "txt": 1}
    assert body["modele"] == MODEL and body["strategie"] == "taille_fixe" and body["taille"] == 300


def test_search_returns_sources(client):
    client.post("/index")
    r = client.post("/search", json={"question": "Comment choisir un mot de passe ?", "k": 2})
    assert r.status_code == 200
    body = r.json()
    assert body["k"] == 2 and body["modele"] == MODEL and len(body["resultats"]) == 2
    top = body["resultats"][0]
    assert top["id"] == "guide-0" and top["rang"] == 1
    assert (top["source"], top["format"], top["page"], top["localisation"]) == ("guide.pdf", "pdf", 3, "page 3")
    assert top["titre"] == "Mots de passe" and top["texte"].startswith("Choisir")
    scores = [p["score"] for p in body["resultats"]]
    assert scores == sorted(scores, reverse=True)


def test_search_section_without_page(client):
    client.post("/index")
    top = client.post("/search", json={"question": "Où signaler un SMS ?", "k": 1}).json()["resultats"][0]
    assert top["source"] == "page.html" and top["page"] is None and top["section"] == 3
    assert top["localisation"] == "section 3"


def test_default_k_comes_from_config(client):
    client.post("/index")
    body = client.post("/search", json={"question": "Qu'est-ce que DMARC ?"}).json()
    assert body["k"] == 5 and len(body["resultats"]) == 4  # only 4 passages in the test index


@pytest.mark.parametrize("payload", [{}, {"question": ""}, {"question": "ok ?", "k": 0},
                                     {"question": "ok ?", "k": 500}, {"question": "x" * 2000}])
def test_bad_requests_are_422(client, payload):
    client.post("/index")
    assert client.post("/search", json=payload).status_code == 422


def test_other_model_is_409(tmp_path):
    client = make_client(tmp_path, embedder=FakeEmbedder("intfloat/another-model"))
    client.post("/index")
    r = client.post("/search", json={"question": "Comment choisir un mot de passe ?"})
    assert r.status_code == 409
    assert "indexée avec" in r.json()["detail"]


def test_index_without_chunks_is_409(tmp_path):
    client = make_client(tmp_path, chunks_dir=tmp_path / "nothing_here")
    r = client.post("/index")
    assert r.status_code == 409
    assert "chunk_embed.py" in r.json()["detail"]


def test_model_is_preloaded_at_startup(tmp_path):
    class CountingEmbedder(FakeEmbedder):
        calls = 0

        def embed_queries(self, questions):
            CountingEmbedder.calls += 1
            return super().embed_queries(questions)

    store = VectorStore(tmp_path / "chroma", "test_preload")
    app = create_app(Services(store=store, embedder=CountingEmbedder()), preload=True)
    with TestClient(app):  # "with" runs the startup of the application
        assert CountingEmbedder.calls == 1


def test_openapi_lists_the_three_routes(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/index", "/stats", "/search"} <= set(paths)

"""Tests of Étape 7: indicators (src/phishrag/analytics.py), routes GET /analyse/..., offline model loading.

The base is the 4-passage fake index of the other tests (temporary folder): the tests check the
numbers on data that we can count by hand. evaluation_summary reads the real result files of
data/eval/ (they are in Git).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from phishrag import analytics  # noqa: E402
from phishrag.config import path  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

from test_api import make_client  # noqa: E402
from test_vectorstore import MODEL, make_chunks  # noqa: E402

INFO = {"guide.pdf": {"id": "pdf99", "editeur_court": "ANSSI", "titre_court": "Guide"},
        "rfc.txt": {"id": "txt99", "editeur_court": "IETF", "titre_court": "RFC DMARC"}}


@pytest.fixture
def store(tmp_path) -> VectorStore:
    s = VectorStore(tmp_path / "chroma", "test_analytics")
    chunks, vectors = make_chunks()
    s.build(chunks, vectors, {"modele": MODEL, "strategie": "taille_fixe", "taille": 300})
    return s


# --------------------------------------------------------------------------- #
# Indicators (pure functions)
# --------------------------------------------------------------------------- #
def test_corpus_overview_counts_documents_and_passages(store):
    r = analytics.corpus_overview(store.all_passages(), INFO)
    assert (r["nb_documents"], r["nb_passages"]) == (3, 4)
    guide = next(d for d in r["documents"] if d["source"] == "guide.pdf")
    assert (guide["nb_passages"], guide["editeur"], guide["document"]) == (2, "ANSSI", "Guide")
    assert guide["longueur_moyenne"] == round((len("Choisir un mot de passe long.")
                                               + len("Activer la double authentification.")) / 2)
    unknown = next(d for d in r["documents"] if d["source"] == "page.html")   # not in the catalogue
    assert unknown["document"] == "page.html" and unknown["editeur"] == "?"
    assert sorted(p["longueur"] for p in r["passages"]) == sorted(len(c.texte) for c in make_chunks()[0])


def test_keyword_counts_per_document_and_per_1000_words(tmp_path):
    clean = tmp_path / "clean"
    clean.mkdir()
    texts = {"guide.pdf": "Le phishing vise votre mot de passe. Hameçonnage : changez vos mots de passe.",
             "rfc.txt": "DMARC relies on SPF and DKIM. DMARC policy."}
    for name, text in texts.items():
        (clean / f"{name}.json").write_text(json.dumps({"source": name, "texte": text, "langue": "fr"}),
                                            encoding="utf-8")
    keywords = {"phishing": r"hame[çc]onn\w*|phish\w*", "mot de passe": r"\bmots? de passe\b", "DMARC": r"\bdmarc\b"}
    r = analytics.keyword_counts(clean, keywords, INFO)
    row = {(x["document"], x["mot_cle"]): x for x in r["par_document"]}
    assert row[("Guide", "phishing")]["occurrences"] == 2 and row[("Guide", "mot de passe")]["occurrences"] == 2
    assert row[("RFC DMARC", "DMARC")]["occurrences"] == 2 and row[("RFC DMARC", "phishing")]["occurrences"] == 0
    assert row[("RFC DMARC", "DMARC")]["pour_1000_mots"] == round(1000 * 2 / 8, 2)   # 8 words
    assert r["total"] == {"phishing": 2, "mot de passe": 2, "DMARC": 2}


def test_projection_has_one_point_per_passage_and_ordered_variance(store):
    p = store.all_passages(vectors=True)
    r = analytics.projection_2d(p["vecteurs"], p["metadatas"], p["textes"], INFO)
    assert len(r["points"]) == 4
    v1, v2 = r["variance_expliquee"]
    assert 0 < v2 <= v1 <= 1
    assert {"x", "y", "document", "editeur", "localisation", "extrait"} <= set(r["points"][0])
    again = analytics.projection_2d(p["vecteurs"], p["metadatas"], p["textes"], INFO)
    assert again == r                                    # same result every time (no random start)


def test_projection_separates_two_groups():
    vectors = np.array([[1, 0, 0], [0.9, 0.1, 0], [0, 0, 1], [0, 0.1, 0.9]], dtype=np.float32)
    metas = [{"source": "a", "format": "pdf", "page": 1}] * 2 + [{"source": "b", "format": "txt", "page": 1}] * 2
    xs = [pt["x"] for pt in analytics.projection_2d(vectors, metas, ["t"] * 4, {})["points"]]
    assert np.sign(xs[0]) == np.sign(xs[1]) != np.sign(xs[2]) == np.sign(xs[3])


def test_evaluation_summary_reads_steps_3_and_5():
    r = analytics.evaluation_summary(path("questions").parent)
    kept = [c for c in r["recherche"] if c["retenue"]]
    assert len(r["recherche"]) == 18 and len(kept) == 1
    assert (kept[0]["modele"], kept[0]["strategie"], kept[0]["taille"]) == ("e5-base", "taille_fixe", 300)
    kept_llm = [c for c in r["llm"] if c["retenue"]]
    assert len(kept_llm) == 1 and kept_llm[0]["llm"] == "gemma4:e4b" and kept_llm[0]["tour"] == 2
    assert {c["tour"] for c in r["llm"]} == {1, 2}


# --------------------------------------------------------------------------- #
# Routes GET /analyse/...
# --------------------------------------------------------------------------- #
def test_analyse_routes_before_and_after_index(tmp_path):
    client = make_client(tmp_path)
    assert client.get("/analyse/corpus").status_code == 409          # empty base
    assert client.get("/analyse/projection").status_code == 409
    client.post("/index")
    corpus = client.get("/analyse/corpus").json()
    assert corpus["nb_passages"] == 4 and corpus["nb_documents"] == 3
    assert corpus["base"]["modele"] == MODEL and "mots_cles" in corpus
    proj = client.get("/analyse/projection").json()
    assert len(proj["points"]) == 4 and len(proj["variance_expliquee"]) == 2
    ev = client.get("/analyse/evaluation")
    assert ev.status_code == 200 and len(ev.json()["recherche"]) == 18


def test_analyses_are_computed_once_and_reset_by_index(tmp_path):
    client = make_client(tmp_path)
    client.post("/index")
    services = client.app.state.services
    calls = []
    original = services.store.all_passages
    services.store.all_passages = lambda **kw: calls.append(1) or original(**kw)
    client.get("/analyse/corpus")
    client.get("/analyse/corpus")
    assert len(calls) == 1                                          # kept in memory
    client.post("/index")
    client.get("/analyse/corpus")
    assert len(calls) == 2                                          # new base -> computed again


def test_openapi_lists_the_analyse_routes(tmp_path):
    paths = make_client(tmp_path).get("/openapi.json").json()["paths"]
    assert {"/analyse/corpus", "/analyse/projection", "/analyse/evaluation"} <= set(paths)


# --------------------------------------------------------------------------- #
# The embedding model is loaded from the disk, without asking huggingface.co
# --------------------------------------------------------------------------- #
class FakeST:
    calls: list[dict] = []
    cached = True

    def __init__(self, name, device="cpu", **kwargs):
        FakeST.calls.append(kwargs)
        if kwargs.get("local_files_only") and not FakeST.cached:
            raise OSError("not in the local cache")
        self.max_seq_length = 512


@pytest.mark.parametrize("cached, expected", [
    (True, [{"local_files_only": True}]),                       # usual case: no network at all
    (False, [{"local_files_only": True}, {}]),                  # first time on a computer: download
])
def test_model_is_loaded_offline_first(monkeypatch, cached, expected):
    import sentence_transformers

    from phishrag.embeddings import Embedder

    FakeST.calls, FakeST.cached = [], cached
    monkeypatch.setattr(sentence_transformers, "SentenceTransformer", FakeST)
    Embedder("some/model", cache=False).model
    assert FakeST.calls == expected

"""Tests of Étape 4, vector store (src/phishrag/vectorstore.py), run with: pytest.

    - unit tests on a tiny collection (4-number vectors): ids, metadata, order of the
      results, refusal of another model, rebuild from zero;
    - a test on the real data/chunks/ (skipped if scripts/chunk_embed.py was not run):
      every passage is stored with its metadata, and Chroma (approximate HNSW search)
      gives the same results as the exact search of Étape 3 (numpy).
No test loads an embedding model: they stay fast.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from phishrag.chunking import Chunk  # noqa: E402
from phishrag.embeddings import load_index, save_index, search as exact_search  # noqa: E402
from phishrag.vectorstore import (EmptyIndexError, ModelMismatchError, VectorStore,  # noqa: E402
                                  index_from_chunks, passage_metadata)

MODEL = "test/fake-model"
CHUNKS_DIR = ROOT / "data" / "chunks"


def make_chunks() -> tuple[list[Chunk], np.ndarray]:
    """4 passages: two PDF pages, one HTML section (no page), one RFC page; one direction each."""
    chunks = [
        Chunk("guide-0", "guide.pdf", "pdf", 3, None, "Mots de passe", "Choisir un mot de passe long.", "fr", "ANSSI – Guide"),
        Chunk("guide-1", "guide.pdf", "pdf", 4, None, "", "Activer la double authentification.", "fr", "ANSSI – Guide"),
        Chunk("page-0", "page.html", "html", None, 3, "Signaler", "Signaler le message sur 33700.", "fr", ""),
        Chunk("rfc-0", "rfc.txt", "txt", 12, None, "DMARC", "DMARC uses SPF and DKIM.", "en", "IETF – RFC"),
    ]
    return chunks, np.eye(4, dtype=np.float32)


@pytest.fixture
def store(tmp_path) -> VectorStore:
    s = VectorStore(tmp_path / "chroma", "test_collection")
    chunks, vectors = make_chunks()
    assert s.build(chunks, vectors, {"modele": MODEL, "strategie": "taille_fixe", "taille": 300}) == 4
    return s


def test_metadata_never_contains_none():
    chunks, _ = make_chunks()
    for c in chunks:
        meta = passage_metadata(c)
        assert {"source", "format", "titre"} <= set(meta)
        assert None not in meta.values()
        assert ("page" in meta) or ("section" in meta)  # always something to cite


def test_search_order_scores_and_metadata(store):
    hits = store.search(np.array([0.9, 0.1, 0, 0]), 3, MODEL)
    assert [h.id for h in hits][:2] == ["guide-0", "guide-1"]
    assert [h.rang for h in hits] == [1, 2, 3]
    assert hits[0].score > hits[1].score >= hits[2].score
    assert hits[0].score == pytest.approx(0.9 / np.sqrt(0.82), abs=1e-3)  # cosine, not a raw dot product
    top = hits[0]
    assert (top.source, top.format, top.page, top.titre) == ("guide.pdf", "pdf", 3, "Mots de passe")
    assert top.texte == "Choisir un mot de passe long."
    assert top.localisation == "page 3"


def test_page_none_comes_back_as_none(store):
    hit = store.search(np.array([0, 0, 1, 0]), 1, MODEL)[0]
    assert hit.id == "page-0"
    assert hit.page is None and hit.section == 3
    assert hit.localisation == "section 3"


def test_other_model_is_refused(store):
    with pytest.raises(ModelMismatchError, match="indexée avec"):
        store.search(np.array([1, 0, 0, 0]), 2, "intfloat/another-model")


def test_other_dimension_is_refused(store):
    with pytest.raises(ModelMismatchError):
        store.search(np.array([1, 0, 0]), 2, MODEL)


def test_k_larger_than_collection(store):
    assert len(store.search(np.array([1, 0, 0, 0]), 50, MODEL)) == 4


def test_stats_and_collection_metadata(store):
    st = store.stats()
    assert st["nb_passages"] == 4 and st["nb_documents"] == 3
    assert st["passages_par_format"] == {"html": 1, "pdf": 2, "txt": 1}
    assert st["documents_par_format"] == {"html": 1, "pdf": 1, "txt": 1}
    assert st["modele"] == MODEL and st["dimension"] == 4
    assert st["strategie"] == "taille_fixe" and st["taille"] == 300
    assert "date_indexation" in st


def test_rebuild_replaces_everything(store):
    chunks, vectors = make_chunks()
    assert store.build(chunks[:2], vectors[:2], {"modele": "other/model"}) == 2
    assert store.stats()["nb_passages"] == 2
    assert store.info()["modele"] == "other/model"
    with pytest.raises(ModelMismatchError):
        store.search(np.array([1, 0, 0, 0]), 1, MODEL)


def test_build_checks(tmp_path):
    s = VectorStore(tmp_path / "chroma", "test_checks")
    chunks, vectors = make_chunks()
    with pytest.raises(ValueError, match="modèle"):
        s.build(chunks, vectors, {})
    with pytest.raises(ValueError):
        s.build(chunks, vectors[:3], {"modele": MODEL})
    with pytest.raises(ValueError, match="même id"):
        s.build([chunks[0], chunks[0]], vectors[:2], {"modele": MODEL})


def test_empty_store(tmp_path):
    s = VectorStore(tmp_path / "chroma", "test_empty")
    assert not s.exists()
    with pytest.raises(EmptyIndexError):
        s.search(np.array([1, 0, 0, 0]), 1, MODEL)


def test_index_from_chunks_and_model_check(tmp_path):
    chunks, vectors = make_chunks()
    save_index(tmp_path / "chunks", chunks, vectors, {"modele": MODEL})
    s = VectorStore(tmp_path / "chroma", "test_index")
    report = index_from_chunks(s, tmp_path / "chunks", MODEL)
    assert report["nb_passages_indexes"] == 4 and report["nb_documents"] == 3
    # data/chunks computed with one model, config.yaml asks for another: refused (trap of the course sheet)
    with pytest.raises(ValueError, match="réindexer"):
        index_from_chunks(s, tmp_path / "chunks", "intfloat/another-model")


# --------------------------------------------------------------------------- #
# Real index (data/chunks/ of Étape 3)
# --------------------------------------------------------------------------- #
needs_chunks = pytest.mark.skipif(not (CHUNKS_DIR / "meta.json").exists(),
                                  reason="data/chunks absent : lancer scripts/chunk_embed.py")


@pytest.fixture(scope="module")
def real_store(tmp_path_factory):
    chunks, vectors, meta = load_index(CHUNKS_DIR)
    s = VectorStore(tmp_path_factory.mktemp("chroma"), "test_real")
    s.build(chunks, vectors, meta)
    return s, chunks, vectors, meta


@needs_chunks
def test_real_index_is_complete(real_store):
    s, chunks, vectors, meta = real_store
    st = s.stats()
    assert st["nb_passages"] == len(chunks) == meta["nb_passages"]
    assert st["nb_documents"] == len({c.source for c in chunks})
    assert st["modele"] == meta["modele"] and st["dimension"] == vectors.shape[1]
    stored = s._collection().get(include=["metadatas"])["metadatas"]
    for m in stored:
        assert m["source"] and m["format"] in {"pdf", "html", "docx", "txt"}
        assert ("page" in m) or ("section" in m)


@needs_chunks
def test_chroma_gives_the_same_results_as_exact_search(real_store):
    """HNSW is an approximate search: check it on 100 passages used as questions.

    Each passage must find itself first, and the top 5 must be (almost) the top 5 of the
    exact numpy search of Étape 3 (measure kept in data/audit/comparaison_bases.json).
    """
    s, chunks, vectors, meta = real_store
    rng = np.random.default_rng(42)
    sample = rng.choice(len(chunks), 100, replace=False)
    exact = exact_search(vectors[sample], vectors, 5)
    same = 0
    for row, i in zip(exact, sample):
        hits = s.search(vectors[i], 5, meta["modele"])
        assert hits[0].score == pytest.approx(1.0, abs=1e-3)
        same += len({h.id for h in hits} & {chunks[j].id for j in row})
    assert same / 500 >= 0.98

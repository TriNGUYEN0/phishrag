"""Tests of Étape 3 (chunking, embeddings, evaluation), run with: pytest.

    - unit tests of the three strategies and of the evaluation (no model needed);
    - tests of the saved index data/chunks/ and of data/eval/resultats_boucle_k.json
      (skipped if scripts/boucle_k.py and scripts/chunk_embed.py were not run).
No test downloads a model: they stay fast.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from phishrag.chunking import (Chunk, chunk_document, cut_fixed, cut_paragraphs, cut_titles,  # noqa: E402
                               document_labels, load_chunks, strip_marks)
from phishrag.config import get_config  # noqa: E402
from phishrag.embeddings import Embedder, load_index, save_index, search  # noqa: E402
from phishrag.evaluation import (Question, evaluate, is_good, load_questions,  # noqa: E402
                                 rank_configurations)

TEXT = ("Le phishing est une technique frauduleuse. Elle vise à voler des mots de passe. "
        "Les attaquants imitent une banque ou une administration. ") * 6
CHUNKS_DIR = ROOT / "data" / "chunks"
RESULTS = ROOT / "data" / "eval" / "resultats_boucle_k.json"


# --------------------------------------------------------------------------- #
# Strategies
# --------------------------------------------------------------------------- #
def test_fixed_size_respects_size_and_overlap():
    pieces = cut_fixed(TEXT, 120, 30)
    assert all(len(p) <= 120 for _, p in pieces)
    for (s1, p1), (s2, _) in zip(pieces, pieces[1:]):
        assert s2 < s1 + len(p1), "les fenêtres doivent se chevaucher"
    assert pieces[-1][0] + len(pieces[-1][1]) >= len(TEXT.rstrip()), "tout le texte est couvert"


def test_fixed_size_never_cuts_a_word():
    words = set(TEXT.split())
    for _, piece in cut_fixed(TEXT, 120, 30):
        assert piece.split()[0] in words and piece.split()[-1] in words


def test_fixed_size_rejects_overlap_bigger_than_size():
    with pytest.raises(ValueError):
        cut_fixed(TEXT, 50, 50)


def test_paragraphs_are_kept_whole_and_grouped():
    text = "Premier paragraphe court.\n\nDeuxième paragraphe court.\n\nTroisième paragraphe un peu plus long."
    pieces = [p for _, p in cut_paragraphs(text, 60, 10)]
    assert pieces == ["Premier paragraphe court.\n\nDeuxième paragraphe court.",
                      "Troisième paragraphe un peu plus long."]


def test_long_paragraph_is_recut():
    pieces = cut_paragraphs(TEXT, 150, 30)
    assert len(pieces) > 1 and all(len(p) <= 150 for _, p in pieces)


def test_title_is_never_left_alone_at_the_end_of_a_passage():
    text = "Un paragraphe qui remplit presque tout le passage.\n\n## Nouveau titre\n\nLe texte du nouveau titre."
    pieces = [p for _, p in cut_paragraphs(text, 70, 10)]
    assert not any(p.endswith("## Nouveau titre") for p in pieces)
    assert pieces[-1].startswith("## Nouveau titre")


def test_titles_strategy_keeps_title_apart():
    text = "Intro sans titre.\n\n## SI VOUS ÊTES\n\n## VICTIME\n\nFaites opposition.\n\n### Signaler\n\nSignal Spam."
    pieces = cut_titles(text, 500, 50)
    assert [(t, b) for _, t, b in pieces] == [("", "Intro sans titre."),
                                             ("SI VOUS ÊTES — VICTIME", "Faites opposition."),
                                             ("Signaler", "Signal Spam.")]


def test_strip_marks():
    assert strip_marks("## Titre\n\nTexte") == "Titre\n\nTexte"


DOC = {"source": "exemple_doc.pdf", "format": "pdf", "langue": "fr", "titre_document": "Document",
       "pages": [{"page": 1, "titre": None, "texte": "## Chapitre A\n\n" + TEXT},
                 {"page": 2, "titre": None, "texte": TEXT + "\n\n## Chapitre B\n\nFin du document."}]}


@pytest.mark.parametrize("strategy", ["taille_fixe", "paragraphes", "titres"])
def test_passages_never_cross_a_page(strategy):
    chunks = chunk_document(DOC, strategy, 200, 40)
    pages = {u["page"]: strip_marks(u["texte"]) for u in DOC["pages"]}
    for c in chunks:
        assert c.texte in pages[c.page], f"{c.id} n'est pas dans la page {c.page}"


@pytest.mark.parametrize("strategy", ["taille_fixe", "paragraphes", "titres"])
def test_ids_titles_and_text_to_embed(strategy):
    chunks = chunk_document(DOC, strategy, 200, 40)
    assert [c.id for c in chunks] == [f"exemple_doc-{i}" for i in range(len(chunks))]
    # The title of chapter A goes on at the top of page 2 (the section continues).
    assert next(c for c in chunks if c.page == 2).titre == "Chapitre A"
    # The title is the one in effect at the START of the passage: with taille_fixe the last
    # window may start before "## Chapitre B" (it then contains the title in its text).
    assert chunks[-1].titre == "Chapitre B" or "Chapitre B" in chunks[-1].texte
    # No document label for a document unknown to sources.json: "titre : texte", title not repeated.
    assert chunks[0].document == ""
    assert chunks[0].to_embed.startswith("Chapitre A : ") and "Chapitre A" not in chunks[0].to_embed[13:]


def test_text_to_embed_has_document_label_then_title():
    def c(titre, texte, document):
        return Chunk("d-0", "d.pdf", "pdf", 1, None, titre, texte, "fr", document)
    label = "ANSSI – Guide d'hygiène informatique"
    assert c("24 Protéger sa messagerie", "La messagerie est…", label).to_embed == \
        "[ANSSI – Guide d'hygiène informatique] 24 Protéger sa messagerie : La messagerie est…"
    # The passage starts with its own title line: the title is written once.
    assert c("Principe", "Principe\n\nIl s'agit…", label).to_embed == \
        "[ANSSI – Guide d'hygiène informatique] Principe : Il s'agit…"
    assert c("", "Texte seul.", label).to_embed == "[ANSSI – Guide d'hygiène informatique] Texte seul."
    assert c("T", "Texte.", "").to_embed == "T : Texte."


def test_every_valid_document_has_a_short_label():
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    labels = document_labels()
    for e in sources:
        if e["statut"] == "valide":
            assert e["id"] in labels, f"{e['id']} : editeur_court / titre_court manquant"
            assert len(labels[e["id"]]) <= 70, f"{e['id']} : libellé trop long (jetons perdus)"


# --------------------------------------------------------------------------- #
# Embeddings (without loading any model)
# --------------------------------------------------------------------------- #
def test_e5_prefixes_are_mandatory_and_others_have_none():
    e5 = Embedder("intfloat/multilingual-e5-base", cache=False)
    assert (e5.query_prefix, e5.passage_prefix) == ("query: ", "passage: ")
    mini = Embedder("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", cache=False)
    assert (mini.query_prefix, mini.passage_prefix) == ("", "")


def test_all_minilm_l6_is_not_a_candidate():
    assert not any("all-MiniLM-L6" in m for m in get_config()["embeddings"]["candidates"])


def test_search_returns_best_first():
    passages = np.array([[1, 0], [0.6, 0.8], [0, 1]], dtype=np.float32)
    assert search(np.array([[0, 1]], dtype=np.float32), passages, 2).tolist() == [[2, 1]]


def test_index_refuses_another_model(tmp_path):
    chunk = Chunk("d-0", "d.pdf", "pdf", 1, None, "T", "texte", "fr")
    save_index(tmp_path, [chunk], np.ones((1, 3), np.float32), {"modele": "modele-A"})
    chunks, vectors, meta = load_index(tmp_path, "modele-A")
    assert chunks == [chunk] and vectors.shape == (1, 3) and meta["nb_passages"] == 1
    with pytest.raises(ValueError, match="réindexer"):
        load_index(tmp_path, "modele-B")


# --------------------------------------------------------------------------- #
# Evaluation
# --------------------------------------------------------------------------- #
def _chunk(source, page=None, section=None, fmt="pdf"):
    return Chunk("x", source, fmt, page, section, "", "t", "fr")


def test_good_passage_needs_same_file_and_same_page():
    expected = [("a.pdf", "page", 2), ("b.html", "section", 3)]
    assert is_good(_chunk("a.pdf", page=2), expected)
    assert is_good(_chunk("b.html", section=3), expected)
    assert not is_good(_chunk("a.pdf", page=3), expected)
    assert not is_good(_chunk("c.pdf", page=2), expected)


def test_hit_at_k_mrr_and_rfc_intrusion():
    q_fr = Question("Q1", "?", [("a.pdf", "page", 2)], "fr")
    q_en = Question("Q2", "?", [("r.txt", "page", 5)], "en")
    ranked = [[_chunk("r.txt", 1, fmt="txt"), _chunk("r.txt", 2, fmt="txt"), _chunk("a.pdf", 2),
               _chunk("x.pdf", 1), _chunk("y.pdf", 1)],
              [_chunk("r.txt", 5, fmt="txt")] + [_chunk("z.pdf", 1)] * 4]
    res = evaluate([q_fr, q_en], ranked)
    assert res["global"] == {"hit@1": 0.5, "hit@3": 1.0, "hit@5": 1.0, "mrr": round((1 / 3 + 1) / 2, 3), "n": 2}
    assert res["fr"]["hit@1"] == 0 and res["en"]["hit@1"] == 1
    assert res["fr"]["rfc_dans_top5_moyen"] == 2


def test_questions_used_for_hit_at_k():
    qs = load_questions()
    ids = [q.id for q in qs]
    assert "Q11" not in ids, "la question bonus Q11 n'est pas utilisée pour hit@K"
    assert ids[:10] == [f"Q{i:02d}" for i in range(1, 11)] and len(qs) >= 20
    assert {"Q04", "Q05"} <= {q.id for q in qs if q.groupe == "en"}


def _result(model, strategy, hit5, hit1, mrr, rfc, n=20):
    return {"modele_court": model, "strategie": strategy,
            "resultats": {"global": {"hit@5": hit5, "hit@1": hit1, "mrr": mrr, "n": n},
                          "fr": {"rfc_dans_top5_moyen": rfc}}}


def test_tie_rule_one_question_of_hit5_is_a_tie():
    a = _result("MiniLM-L12", "A", hit5=0.95, hit1=0.40, mrr=0.60, rfc=0.5)   # 19/20 at hit@5
    b = _result("e5-base", "B", hit5=0.90, hit1=0.70, mrr=0.80, rfc=0.2)      # 18/20: one question less
    c = _result("e5-base", "C", hit5=0.85, hit1=0.90, mrr=0.95, rfc=0.0)      # 17/20: two questions less
    assert [r["strategie"] for r in rank_configurations([a, b, c], tolerance=0)] == ["A", "B", "C"]
    assert [r["strategie"] for r in rank_configurations([a, b, c], tolerance=1)] == ["B", "A", "C"]


def test_tie_rule_with_rounded_shares():
    # 21 questions: 20/21 is stored rounded (0.952), below 1 - 1/21 = 0.95238...; it must still be a tie.
    a = _result("e5-base", "A", hit5=1.0, hit1=0.762, mrr=0.845, rfc=0.1, n=21)
    b = _result("e5-base", "B", hit5=0.952, hit1=0.81, mrr=0.869, rfc=0.1, n=21)
    assert [r["strategie"] for r in rank_configurations([a, b], tolerance=1)] == ["B", "A"]


# --------------------------------------------------------------------------- #
# Saved results (after boucle_k.py and chunk_embed.py)
# --------------------------------------------------------------------------- #
needs_results = pytest.mark.skipif(not RESULTS.exists(), reason="lancer scripts/boucle_k.py")
needs_index = pytest.mark.skipif(not (CHUNKS_DIR / "meta.json").exists(), reason="lancer scripts/chunk_embed.py")


@needs_results
def test_comparison_covers_the_whole_grid():
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    combos = {(c["modele_court"], c["strategie"], c["taille"]) for c in data["configurations"]}
    assert combos == {(m, s, n) for m in ("MiniLM-L12", "e5-base") for s in ("taille_fixe", "paragraphes", "titres")
                      for n in (300, 500, 800)}, "3 stratégies x 3 tailles x 2 modèles (bge-m3 retiré)"
    assert data["nb_questions"] == len(load_questions()), "relancer boucle_k.py après un changement des questions"
    assert all(0 <= c["part_tronques"] <= 1 for c in data["configurations"])


@needs_results
def test_first_comparison_is_kept():
    old = json.loads((RESULTS.parent / "resultats_boucle_k_v1.json").read_text(encoding="utf-8"))
    assert len(old["configurations"]) == 27, "1re comparaison : 10 questions, 3 modèles"


@needs_results
def test_config_yaml_uses_the_best_configuration():
    best = json.loads(RESULTS.read_text(encoding="utf-8"))["meilleure"]
    cfg = get_config()
    assert (cfg["embeddings"]["model"], cfg["chunking"]["strategy"], cfg["chunking"]["chunk_size"]) == \
        (best["modele"], best["strategie"], best["taille"])


@needs_index
def test_saved_index_is_consistent():
    chunks, vectors, meta = load_index(CHUNKS_DIR, get_config()["embeddings"]["model"])
    assert len(chunks) == vectors.shape[0] == meta["nb_passages"]
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-3), "vecteurs normalisés"
    assert len({c.id for c in chunks}) == len(chunks)
    assert all(re.fullmatch(r".+-\d+", c.id) and c.texte.strip() for c in chunks)
    assert all((c.page is None) != (c.section is None) for c in chunks), "une page OU une section"
    assert load_chunks(CHUNKS_DIR / "chunks.jsonl")[0] == chunks[0]
    assert all(c.document for c in chunks), "chaque passage a le libellé de son document"

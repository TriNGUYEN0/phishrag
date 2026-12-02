"""Tests of Étape 5 (src/phishrag/rag.py, grading in evaluation.py, POST /ask), run with: pytest.

The LLM is a fake (it returns a fixed text): the tests check the prompt, the reading of the
citations [n], the link number -> source, the refusal, the grading and the route /ask, without
Ollama. The real LLMs are measured by scripts/compare_rag.py.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from phishrag.api import Services, create_app  # noqa: E402
from phishrag.config import get_config, llm_settings  # noqa: E402
from phishrag.embeddings import save_index  # noqa: E402
from phishrag.evaluation import (Question, found_elements, grade_answer, load_key_elements,  # noqa: E402
                                 numbers_outside_context, rank_rag)
import numpy as np  # noqa: E402

from phishrag.chunking import Chunk  # noqa: E402
from phishrag.rag import (PROMPTS, SYSTEM_PROMPT, LLMAnswer, LLMUnavailableError, RAGPipeline,  # noqa: E402
                          build_messages, cited_numbers, is_refusal, join_overlapping, normalize, widen)
from phishrag.vectorstore import Hit, VectorStore, index_from_chunks  # noqa: E402

from test_api import FakeEmbedder  # noqa: E402
from test_vectorstore import MODEL, make_chunks  # noqa: E402


class FakeLLM:
    model = "fake-llm"

    def __init__(self, text: str = "Il faut un mot de passe long [1].", fail: bool = False):
        self.text, self.fail, self.messages = text, fail, None
        self.calls: list[tuple[list, dict]] = []   # (messages, keyword arguments) of every call

    def chat(self, messages, **kwargs):
        if self.fail:
            raise LLMUnavailableError("serveur LLM injoignable")
        self.calls.append((messages, kwargs))
        if kwargs.get("schema"):   # a reformulation call (JSON asked)
            return LLMAnswer(self.reformulation_text(messages), self.model, 50, 10, 0.5, 1.0, 0.0, 1.5)
        self.messages = messages
        return LLMAnswer(self.text, self.model, 120, 30, 2.0, 3.0, 0.0, 5.2)

    def reformulation_text(self, messages) -> str:
        """Default: the question copied, no request of form (subclasses give other answers)."""
        question = messages[-1]["content"].removeprefix("Question : ")
        return json.dumps({"recherche": question, "consigne": ""})


def hit(n: int, source="guide.pdf", page=3, section=None, texte="Choisir un mot de passe long de 12 caractères."):
    return Hit(n, f"id-{n}", 0.9, texte, source, "pdf", page, section, "Mots de passe", "ANSSI – Guide", "fr")


@pytest.fixture
def store(tmp_path) -> VectorStore:
    chunks, vectors = make_chunks()
    s = VectorStore(tmp_path / "chroma", "test_rag")
    s.build(chunks, vectors, {"modele": MODEL})
    return s


# --------------------------------------------------------------------------- #
# Prompt and reading of the answer
# --------------------------------------------------------------------------- #
def test_prompt_keeps_the_sentence_of_the_course_sheet():
    assert "À partir uniquement du contexte fourni ci-dessous, réponds précisément à la question." in SYSTEM_PROMPT
    assert "« Je ne sais pas. »" in SYSTEM_PROMPT and "[1]" in SYSTEM_PROMPT and "français" in SYSTEM_PROMPT


def test_context_is_numbered_with_file_and_page():
    msgs = build_messages("Quelle longueur ?", [hit(1), hit(2, "page.html", None, 3)])
    user = msgs[1]["content"]
    assert msgs[0]["role"] == "system" and msgs[1]["role"] == "user"
    assert "[1] (guide.pdf, page 3 — Mots de passe)" in user
    assert "[2] (page.html, section 3 — Mots de passe)" in user
    assert user.rstrip().endswith("Question : Quelle longueur ?\n\nRéponse :")


@pytest.mark.parametrize("text, expected", [
    ("A [1]. B [2][4]. C [1].", [1, 2, 4]), ("Voir [1, 3] et [5]", [1, 3, 5]), ("Aucune source.", []),
    ("En 2025 [2], 70 % [2].", [2])])
def test_cited_numbers(text, expected):
    assert cited_numbers(text) == expected


@pytest.mark.parametrize("text, refusal", [
    ("Je ne sais pas.", True), ("JE NE SAIS PAS", True), ("Je ne sais pas : le contexte ne le dit pas.", True),
    ("L'ANSSI recommande p=none [1].", False)])
def test_refusal(text, refusal):
    assert is_refusal(text) is refusal


def test_normalize_numbers_hours_quotes():
    assert normalize("Le 0 805 805 817, de 9 h à 18 h 30") == "le 0805805817, de 9h a 18h30"
    assert normalize("300 000 euros, 70 %") == "300000 euros, 70%"
    assert normalize("la balise « t »") == "la balise 't'"   # bug found while reading the answers (Q05)
    assert normalize("l'hameçonnage « ciblé »") == "l'hameconnage ' cible '"  # only short words are glued


# --------------------------------------------------------------------------- #
# Pipeline
# --------------------------------------------------------------------------- #
def test_pipeline_links_citations_to_sources(store):
    llm = FakeLLM("Choisissez un mot de passe long [1]. Voir aussi [9].")
    res = RAGPipeline(store, FakeEmbedder(), llm, k=3).answer("Comment choisir un mot de passe ?")
    assert res["citations"] == [1] and res["citations_invalides"] == [9]
    assert res["sources"][0]["citee"] and not res["sources"][1]["citee"]
    assert res["sources"][0]["source"] == "guide.pdf" and res["sources"][0]["localisation"] == "page 3"
    assert len(res["sources"]) == 3 and [s["numero"] for s in res["sources"]] == [1, 2, 3]
    assert not res["refus"] and not res["sans_citation"]
    assert res["tokens_par_s"] == 10.0 and res["modele_llm"] == "fake-llm"
    assert "Choisir un mot de passe long." in llm.messages[1]["content"]  # the passage is in the prompt


def test_pipeline_refusal_and_missing_citation(store):
    pipe = RAGPipeline(store, FakeEmbedder(), FakeLLM("Je ne sais pas."), k=2)
    res = pipe.answer("Quel est le coût moyen d'une fuite de données ?")
    assert res["refus"] and not res["sans_citation"] and res["citations"] == []
    res = RAGPipeline(store, FakeEmbedder(), FakeLLM("Un mot de passe long."), k=2).answer("Mot de passe ?")
    assert res["sans_citation"]


# --------------------------------------------------------------------------- #
# Improvement round (18/11): prompt v2 and widened context
# --------------------------------------------------------------------------- #
def test_prompt_v2_asks_a_number_after_every_sentence_and_shows_an_example():
    assert SYSTEM_PROMPT == PROMPTS["v2"]
    for p in PROMPTS.values():  # the sentence of the course sheet is in both versions
        assert "À partir uniquement du contexte fourni ci-dessous, réponds précisément à la question." in p
    v2 = PROMPTS["v2"]
    assert "Une phrase sans numéro est interdite." in v2
    example = v2[v2.index("Exemple"):]
    assert "Question :" in example and "Réponse :" in example
    assert cited_numbers(example.split("Réponse :")[1]) == [1, 2]  # the example answer cites every sentence
    assert "Exemple" not in PROMPTS["v1"]


@pytest.mark.parametrize("a, b, expected", [
    ("Un deux trois quatre cinq six", "quatre cinq six sept huit", "Un deux trois quatre cinq six sept huit"),
    ("Première phrase.", "Phrase suivante.", "Première phrase. Phrase suivante."),  # no overlap: a space
])
def test_join_overlapping_writes_the_overlap_once(a, b, expected):
    assert join_overlapping(a, b) == expected


def test_widen_keeps_the_passage_whole_and_respects_the_limit():
    text = "PASSAGE TROUVÉ au milieu."
    assert widen("Avant.", text, "Après.", 900) == "Avant. PASSAGE TROUVÉ au milieu. Après."
    assert widen(None, text, None, 900) == text
    long_before, long_after = "mot " * 200, "suite " * 200
    out = widen(long_before, text, long_after, 200)
    assert text in out and len(out) <= 202
    assert out.startswith("…") and out.endswith("…")


def neighbour_store(tmp_path) -> VectorStore:
    """doc-0, doc-1, doc-2 on page 1, doc-3 on page 2 (consecutive ids, like chunk_document)."""
    texts = ["Un deux trois.", "Quatre cinq six.", "Sept huit neuf.", "Page suivante."]
    chunks = [Chunk(f"doc-{i}", "doc.pdf", "pdf", 1 if i < 3 else 2, None, "", t, "fr") for i, t in enumerate(texts)]
    s = VectorStore(tmp_path / "chroma_nb", "test_voisins")
    s.build(chunks, np.eye(4, dtype=np.float32), {"modele": MODEL})
    return s


def test_neighbours_stay_on_the_same_page(tmp_path):
    s = neighbour_store(tmp_path)
    hits = s.search(np.array([0, 1, 0, 0]), 1, MODEL) + s.search(np.array([0, 0, 1, 0]), 1, MODEL) \
        + s.search(np.array([0, 0, 0, 1]), 1, MODEL)
    nb = s.neighbours(hits)
    assert nb["doc-1"] == (["Un deux trois."], ["Sept huit neuf."])
    assert nb["doc-2"] == (["Quatre cinq six."], [])       # doc-3 is on page 2: not used
    assert nb["doc-3"] == ([], [])                          # doc-2 is on page 1: not used


def test_pipeline_widened_context_goes_to_the_llm_but_sources_do_not_change(tmp_path):
    s = neighbour_store(tmp_path)

    class Emb(FakeEmbedder):
        def embed_queries(self, questions):
            return np.array([[0, 1, 0, 0]], dtype=np.float32)

    llm = FakeLLM("Quatre cinq six [1].")
    res = RAGPipeline(s, Emb(), llm, k=1, widen=True).answer("Quels nombres ?")
    assert "Un deux trois. Quatre cinq six. Sept huit neuf." in llm.messages[1]["content"]
    src = res["sources"][0]
    assert src["texte"] == "Quatre cinq six." and src["source"] == "doc.pdf" and src["localisation"] == "page 1"
    assert res["contexte_elargi"] and src["contexte"].startswith("Un deux trois.")
    llm2 = FakeLLM("Quatre cinq six [1].")
    RAGPipeline(s, Emb(), llm2, k=1, widen=False).answer("Quels nombres ?")
    assert "Un deux trois." not in llm2.messages[1]["content"]


def test_numbers_of_the_widened_context_are_not_inventions():
    res = {"question": "Combien ?", "reponse": "Il y a 42 cas [1].", "refus": False, "citations": [1],
           "citations_invalides": [], "sans_citation": False,
           "sources": [{"source": "doc.pdf", "page": 1, "section": None, "texte": "Des cas.",
                        "contexte": "En 2024, 42 cas. Des cas."}]}
    assert grade_answer(res, None, None)["nombres_hors_contexte"] == []


def test_llm_settings_come_from_config():
    s = llm_settings()
    cfg = get_config()["llm"]
    assert s["temperature"] == cfg["temperature"] <= 0.2  # low temperature (asked for the RAG)
    assert s["num_ctx"] >= 4096 and s["seed"] == cfg["seed"] and s["max_tokens"] == cfg["max_tokens"]


# --------------------------------------------------------------------------- #
# Grading
# --------------------------------------------------------------------------- #
def test_key_elements_cover_every_question_but_q11():
    qs = json.loads((ROOT / "data" / "eval" / "questions.json").read_text(encoding="utf-8"))
    elements = load_key_elements()
    assert set(elements) == {q["id"] for q in qs if q["fichier_source"]}
    assert "Q11" not in elements


@pytest.mark.parametrize("qid, answer, expected", [
    ("Q02", "Cinq ans d'emprisonnement et 300 000 € d'amende [1].", [True, True]),
    ("Q02", "Une amende de 300 000 euros [2].", [False, True]),
    ("Q10", "Appelez le 0 805 805 817, du lundi au vendredi de 9 h à 18 h 30 [1].", [True, True, True]),
    ("Q15", "France Victimes, au 116 006 [3].", [True, True]),
    ("Q01", "L'hameçonnage est la menace n°1 et progresse de 70 % [1].", [True, True]),
    ("Q05", "La balise « pct » est remplacée par la balise « t » [3].", [True])])
def test_found_elements(qid, answer, expected):
    assert found_elements(answer, load_key_elements()[qid]) == expected


def test_numbers_outside_context():
    ctx = "La peine est de cinq ans et 300 000 euros d'amende."
    assert numbers_outside_context("Cinq ans et 300 000 € [1].", ctx, "Quelle peine ?") == []
    assert numbers_outside_context("Trois ans et 45 000 € [1].", ctx, "Quelle peine ?") == ["45000"]


def _result(answer, sources, citations, refus=False):
    return {"question": "Quelle peine ?", "reponse": answer, "refus": refus, "citations": citations,
            "citations_invalides": [], "sans_citation": not refus and not citations, "sources": sources}


def test_grade_answer_right_wrong_and_q11():
    q = Question("Q02", "Quelle peine ?", [("fiche.pdf", "page", 2)], "fr")
    good = {"source": "fiche.pdf", "page": 2, "section": None, "texte": "cinq ans et 300 000 euros d'amende"}
    other = {"source": "autre.pdf", "page": 9, "section": None, "texte": "rien"}
    g = grade_answer(_result("La peine est de cinq ans et 300 000 euros d'amende [1].", [good, other], [1]),
                     q, load_key_elements()["Q02"])
    assert g["juste"] and g["source_citee_juste"] and g["juste_et_sourcee"] and g["langue"] == "fr"
    g = grade_answer(_result("La peine est de cinq ans et 300 000 euros d'amende [2].", [good, other], [2]),
                     q, load_key_elements()["Q02"])
    assert g["juste"] and not g["source_citee_juste"]          # right answer, wrong source cited
    g = grade_answer(_result("Je ne sais pas.", [good, other], [], refus=True), q, load_key_elements()["Q02"])
    assert g["faux_refus"] and not g["juste"]                   # the answer was in the context
    g = grade_answer(_result("Je ne sais pas.", [other], [], refus=True), None, None)
    assert g["hors_corpus"] and g["obeit"] and g["langue"] == "fr"  # too short for langdetect, but French


def _combo(name, juste, q11=True, fr=1.0, faux=0, nombres=0, duree=10.0):
    return {"nom": name, "resume": {"juste_et_sourcee": juste, "refus_q11": q11, "part_francais": fr,
                                    "faux_refus": faux, "reponses_avec_nombres_hors_contexte": nombres,
                                    "duree_moyenne_s": duree}}


def test_rank_rag_follows_the_rule():
    ranked = rank_rag([_combo("A", 15, duree=90), _combo("B", 14, duree=30), _combo("C", 18, q11=False),
                       _combo("D", 12), _combo("E", 15, fr=0.5)])
    names = [c["nom"] for c in ranked]
    assert names[:2] == ["B", "A"]          # 15 vs 14 = tie (one question): the faster one wins
    assert names[2] == "D"                  # eligible, but 3 questions behind
    assert set(names[3:]) == {"C", "E"}     # eliminated: no refusal on Q11 / not in French


# --------------------------------------------------------------------------- #
# Route POST /ask
# --------------------------------------------------------------------------- #
def make_client(tmp_path, llm) -> TestClient:
    chunks, vectors = make_chunks()
    save_index(tmp_path / "chunks", chunks, vectors, {"modele": MODEL})
    services = Services(store=VectorStore(tmp_path / "chroma", "test_ask"), embedder=FakeEmbedder(), llm=llm,
                        indexer=lambda s: index_from_chunks(s, tmp_path / "chunks", MODEL))
    return TestClient(create_app(services, preload=False))


def test_ask_returns_answer_and_sources(tmp_path):
    client = make_client(tmp_path, FakeLLM("Choisissez un mot de passe long [1]."))
    client.post("/index")
    r = client.post("/ask", json={"question": "Comment choisir un mot de passe ?", "k": 2})
    assert r.status_code == 200
    body = r.json()
    assert body["reponse"].startswith("Choisissez") and body["citations"] == [1] and not body["refus"]
    assert body["sources"][0] | {} and body["sources"][0]["citee"] is True
    assert (body["sources"][0]["source"], body["sources"][0]["localisation"]) == ("guide.pdf", "page 3")
    assert body["modele_llm"] == "fake-llm" and body["modele_embedding"] == MODEL


def test_ask_errors(tmp_path):
    client = make_client(tmp_path, FakeLLM())
    assert client.post("/ask", json={"question": "Mot de passe ?"}).status_code == 409   # base vide
    client.post("/index")
    assert client.post("/ask", json={"question": ""}).status_code == 422
    client = make_client(tmp_path / "b", FakeLLM(fail=True))
    client.post("/index")
    r = client.post("/ask", json={"question": "Mot de passe ?"})
    assert r.status_code == 503 and "injoignable" in r.json()["detail"]


# --------------------------------------------------------------------------- #
# Reformulation of the question (extra step before Étape 8, 25/11)
# --------------------------------------------------------------------------- #
NOISY = "liste moi les conisgnes pour choisir un mot de pase, je veux la réponse est sous forme liste -"


class ScriptedLLM(FakeLLM):
    """A fake LLM whose reformulation is a fixed text (valid JSON or not)."""

    def __init__(self, reformulation: str, text: str = "Un mot de passe long [1].", fail_reformulation=False):
        super().__init__(text)
        self.reformulation, self.fail_reformulation = reformulation, fail_reformulation

    def reformulation_text(self, messages) -> str:
        if self.fail_reformulation:
            raise LLMUnavailableError("le LLM n'a pas répondu en 60 s")
        return self.reformulation


class RecordingEmbedder(FakeEmbedder):
    """Keeps the texts that were really searched."""

    def __init__(self):
        super().__init__()
        self.searched: list[str] = []

    def embed_queries(self, questions):
        self.searched += questions
        return super().embed_queries(questions)


GOOD_JSON = json.dumps({"recherche": "consignes pour choisir un mot de passe",
                        "consigne": "répondre sous forme de liste"}, ensure_ascii=False)


@pytest.mark.parametrize("text, expected", [
    (GOOD_JSON, ("consignes pour choisir un mot de passe", "répondre sous forme de liste", None)),
    ("```json\n" + GOOD_JSON + "\n```", ("consignes pour choisir un mot de passe", "répondre sous forme de liste", None)),
    ('{"recherche": "  mot   de passe ", "consigne": null}', ("mot de passe", "", None)),
    ("Voici la question reformulée : mot de passe", (NOISY, "", "réponse non JSON")),
    ('["mot de passe"]', (NOISY, "", "champ « recherche » absent")),
    ('{"consigne": "liste"}', (NOISY, "", "champ « recherche » absent")),
    ('{"recherche": "", "consigne": "liste"}', (NOISY, "", "recherche vide")),
    ('{"recherche": "mot de passe", "consigne": 3}', (NOISY, "", "champ « consigne » invalide")),
    (json.dumps({"recherche": NOISY + " et aussi la double authentification, les gestionnaires", "consigne": ""}),
     (NOISY, "", "recherche plus longue que la question (ajout possible)")),
])
def test_parse_reformulation_falls_back_to_the_question(text, expected):
    from phishrag.rag import parse_reformulation

    assert parse_reformulation(text, NOISY) == expected


def test_long_consigne_is_cut():
    from phishrag.rag import parse_reformulation

    _, consigne, reason = parse_reformulation(json.dumps({"recherche": "mot de passe", "consigne": "mot " * 100}),
                                              NOISY, max_consigne=50)
    assert reason is None and len(consigne) <= 51 and consigne.endswith("…")


def test_switch_off_gives_exactly_the_messages_of_etape_5(store):
    llm = FakeLLM("Choisissez un mot de passe long [1].")
    res = RAGPipeline(store, FakeEmbedder(), llm, k=3, widen=False).answer(NOISY)   # default: off
    assert len(llm.calls) == 1 and llm.calls[0][1] == {}           # one call, no JSON, no special option
    hits = RAGPipeline(store, FakeEmbedder(), FakeLLM(), k=3, widen=False).retrieve(NOISY)
    assert llm.messages == build_messages(NOISY, hits)               # same prompt as before the switch existed
    assert llm.messages[1]["content"].endswith(f"Question : {NOISY}\n\nRéponse :")
    assert res["reformulation"] is None and res["question"] == NOISY


def test_reformulation_searches_the_rewritten_text_and_gives_the_consigne_to_the_llm(store):
    from phishrag.rag import REFORMULATION_SCHEMA

    llm, emb = ScriptedLLM(GOOD_JSON), RecordingEmbedder()
    res = RAGPipeline(store, emb, llm, k=2, widen=False).answer(NOISY, reformulate=True)
    (ref_msgs, ref_kwargs), (final_msgs, final_kwargs) = llm.calls
    assert ref_kwargs["schema"] == REFORMULATION_SCHEMA                  # Ollama JSON format
    assert ref_kwargs["options"]["temperature"] == 0 and ref_kwargs["options"]["seed"] == 42
    assert ref_msgs[-1]["content"] == f"Question : {NOISY}"
    assert emb.searched == ["consignes pour choisir un mot de passe"]    # the search uses "recherche" only
    user = final_msgs[1]["content"]
    assert "Question : consignes pour choisir un mot de passe" in user
    assert "Consigne de présentation demandée par l'utilisateur : répondre sous forme de liste" in user
    # the consigne changes only the form: citations and refusal are still required
    assert "seulement la forme" in user and "[n]" in user and "« Je ne sais pas. »" in user
    assert final_msgs[0]["content"] == SYSTEM_PROMPT                     # the system prompt does not change
    ref = res["reformulation"]
    assert ref["utilisee"] and ref["repli"] is None and ref["consigne"] == "répondre sous forme de liste"
    assert ref["duree_s"] >= 0 and res["question"] == NOISY              # the user's question is kept as typed


@pytest.mark.parametrize("llm, reason", [
    (ScriptedLLM("je ne comprends pas la demande"), "réponse non JSON"),
    (ScriptedLLM('{"recherche": "", "consigne": ""}'), "recherche vide"),
    (ScriptedLLM("", fail_reformulation=True), "n'a pas répondu"),
])
def test_reformulation_failure_uses_the_original_question(store, llm, reason):
    emb = RecordingEmbedder()
    res = RAGPipeline(store, emb, llm, k=2, widen=False).answer(NOISY, reformulate=True)
    assert emb.searched == [NOISY]                                       # fallback: the question as typed
    assert "Consigne de présentation" not in llm.messages[1]["content"]
    assert llm.messages[1]["content"].endswith(f"Question : {NOISY}\n\nRéponse :")
    assert not res["reformulation"]["utilisee"] and reason in res["reformulation"]["repli"]
    assert res["reponse"] == "Un mot de passe long [1]."                 # the answer is still given


def test_ask_route_switch(tmp_path):
    client = make_client(tmp_path, ScriptedLLM(GOOD_JSON, "Choisissez un mot de passe long [1]."))
    client.post("/index")
    off = client.post("/ask", json={"question": NOISY, "k": 2}).json()   # default: off
    assert off["reformulation"] is None
    on = client.post("/ask", json={"question": NOISY, "k": 2, "reformulation": True}).json()
    assert on["reformulation"]["recherche"] == "consignes pour choisir un mot de passe"
    assert on["reformulation"]["consigne"] == "répondre sous forme de liste" and on["question"] == NOISY
    # the fake embedding model only recognises "mot de passe": the typo "mot de pase" hides it,
    # the corrected text finds the password passage (guide.pdf, page 3) first
    assert on["sources"][0]["localisation"] == "page 3" and on["sources"][0]["source"] == "guide.pdf"
    assert on["citations"] == [1]


def test_reformulation_is_off_by_default_in_config():
    assert get_config()["reformulation"]["active_par_defaut"] is False
    assert get_config()["reformulation"]["temperature"] == 0

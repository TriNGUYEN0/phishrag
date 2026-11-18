"""Étape 3 — Évaluation de la recherche avec les questions de validation (data/eval/questions.json).

hit@K (course sheet "découpage", script boucle_k.py): share of the questions for
which a GOOD passage is among the K first results. A passage is good when it comes
from the expected file AND the expected page / section of data/eval/questions.json
(the location of Étape 1, kept unchanged by Étape 2).
For a multi-document question (Q07, Q08), one good passage is enough for hit@K;
`couverture` also counts how many of the expected documents were found.

Extra measures asked for this corpus (English RFCs = ~55 % of the characters):
    - hit@K split into two groups: answer in a French document / in an English RFC;
    - "intrusion": for the French questions, how many of the top-5 passages come from
      an RFC (when the RFCs take the places of the French passages).
The bonus question Q11 (answer not in the corpus) is not used here: it tests the LLM (Étape 5).

The choice of the best configuration (`rank_configurations`) follows a rule written BEFORE the
results: hit@5, then hit@1, then MRR, then fewer RFC passages, then the lighter model. A second
rule was added on 12/11 (asked by the author, before the second comparison): a hit@5 gap of at
most ONE question counts as a tie, because one question is too little to decide.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from phishrag.config import get_config, path
from phishrag.corpus import parse_location

KS = (1, 3, 5)


@dataclass
class Question:
    id: str
    text: str
    expected: list[tuple[str, str, int]]  # (file name, "page" | "section", number)
    groupe: str                           # "fr" (answer in a French document) or "en" (English RFC)


def load_questions() -> list[Question]:
    """Every question whose answer is in the corpus (the bonus out-of-corpus question Q11 is left out)."""
    sources = {e["fichier"]: e for e in json.loads(path("sources").read_text(encoding="utf-8"))}
    out = []
    for q in json.loads(path("questions").read_text(encoding="utf-8")):
        if not q["fichier_source"]:
            continue
        files = q["fichier_source"] if isinstance(q["fichier_source"], list) else [q["fichier_source"]]
        locs = q["page_ou_section"] if isinstance(q["page_ou_section"], list) else [q["page_ou_section"]]
        expected = [(Path(f).name, *parse_location(loc)) for f, loc in zip(files, locs)]
        english = all(sources[f]["langue"] == "en" for f in files)
        out.append(Question(q["id"], q["question"], expected, "en" if english else "fr"))
    return out


def is_good(chunk, expected: list[tuple[str, str, int]]) -> bool:
    """Is this passage at one of the expected locations (same file and same page / section)?"""
    for source, kind, number in expected:
        if chunk.source == source and (chunk.page if kind == "page" else chunk.section) == number:
            return True
    return False


def evaluate(questions: list[Question], ranked: list[list], ks=KS) -> dict:
    """ranked[i] = passages returned for question i, best first (at least max(ks) of them).

    Returns the overall scores, the scores of each language group and one line per question.
    """
    rows = []
    for q, chunks in zip(questions, ranked):
        good = [is_good(c, q.expected) for c in chunks]
        first = next((i + 1 for i, g in enumerate(good) if g), None)
        top5 = chunks[:5]
        found_docs = {src for src, _, _ in q.expected
                      if any(c.source == src and is_good(c, q.expected) for c in top5)}
        rows.append({
            "id": q.id, "groupe": q.groupe, "rang": first,
            **{f"hit@{k}": int(first is not None and first <= k) for k in ks},
            "rr": 1 / first if first else 0.0,
            "couverture@5": f"{len(found_docs)}/{len({s for s, _, _ in q.expected})}",
            "rfc_dans_top5": sum(c.format == "txt" for c in top5),
            "top5": [f"{c.source} {c.location}" for c in top5],
        })

    def summary(rs):
        if not rs:
            return {}
        n = len(rs)
        return {**{f"hit@{k}": round(sum(r[f"hit@{k}"] for r in rs) / n, 3) for k in ks},
                "mrr": round(sum(r["rr"] for r in rs) / n, 3), "n": n}

    fr = [r for r in rows if r["groupe"] == "fr"]
    return {
        "global": summary(rows),
        "fr": {**summary(fr), "rfc_dans_top5_moyen": round(sum(r["rfc_dans_top5"] for r in fr) / max(len(fr), 1), 2)},
        "en": summary([r for r in rows if r["groupe"] == "en"]),
        "questions": rows,
    }


def config_grid() -> list[tuple[str, int]]:
    """(strategy, size) pairs compared at Étape 3."""
    from phishrag.chunking import STRATEGIES

    return [(s, n) for s in STRATEGIES for n in get_config()["chunking"]["sizes_to_compare"]]


# --------------------------------------------------------------------------- #
# Choice of the best configuration
# --------------------------------------------------------------------------- #
MODEL_ORDER = ["MiniLM-L12", "e5-base", "bge-m3"]  # light -> heavy (last tie-break)
SELECTION_RULE = ("Règle fixée avant les résultats : 1) hit@5 global le plus haut ; 2) puis hit@1 ; 3) puis MRR ; "
                  "4) puis le moins de passages RFC dans le top 5 des questions françaises ; 5) puis le modèle "
                  "le plus léger.")
TIE_RULE = ("Règle ajoutée le 12/11, avant la 2e comparaison : pour le critère 1, un écart de hit@5 d'au plus "
            "une question compte comme une égalité ; on passe alors au critère 2.")


def strict_key(r: dict) -> tuple:
    """Order of the first rule (no tolerance)."""
    g = r["resultats"]["global"]
    return (-g["hit@5"], -g["hit@1"], -g["mrr"], r["resultats"]["fr"]["rfc_dans_top5_moyen"],
            MODEL_ORDER.index(r["modele_court"]) if r["modele_court"] in MODEL_ORDER else 9)


def rank_configurations(results: list[dict], tolerance: int = 1) -> list[dict]:
    """Best configuration first.

    Every configuration whose hit@5 is at most `tolerance` question(s) below the best hit@5 is
    "equal" on criterion 1 and is ranked by the next criteria (hit@1, MRR, RFC, model).
    The other configurations follow in the strict order. tolerance=0 gives the first rule.
    """
    if not results:
        return []
    n = results[0]["resultats"]["global"]["n"]

    def found(r: dict) -> int:
        # Number of questions found in the top 5. Compare whole questions, never the rounded
        # shares: 20/21 is stored as 0.952, which is below 1 - 1/21 = 0.95238...
        return round(r["resultats"]["global"]["hit@5"] * n)

    best = max(found(r) for r in results)
    pool = [r for r in results if best - found(r) <= tolerance]
    rest = [r for r in results if best - found(r) > tolerance]
    return sorted(pool, key=lambda r: strict_key(r)[1:]) + sorted(rest, key=strict_key)


# --------------------------------------------------------------------------- #
# Étape 5 — grading the answers of the RAG (simple and explainable)
# --------------------------------------------------------------------------- #
# Rule written on 15/11 BEFORE the first answer of an LLM was read (same idea as Étape 3).
RAG_RULE = ("Règle fixée avant les résultats (étape 5) : 1) éliminatoire : la combinaison refuse Q11 "
            "(« Je ne sais pas ») et répond en français à au moins 90 % des questions ; 2) le plus de réponses "
            "justes ET sourcées (tous les éléments clés + au moins un passage cité au bon fichier et à la bonne "
            "page/section) ; un écart d'au plus une question compte comme une égalité ; 3) puis le moins de faux "
            "refus (« Je ne sais pas » alors que la bonne source est dans le contexte) ; 4) puis le moins de nombres "
            "absents du contexte (inventions possibles) ; 5) puis le temps moyen par question le plus court.")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


def load_key_elements() -> dict[str, list[list[str]]]:
    """data/eval/elements_cles.json: for each question, the key elements of the expected answer."""
    return json.loads((path("questions").parent / "elements_cles.json").read_text(encoding="utf-8"))["questions"]


def found_elements(answer: str, elements: list[list[str]]) -> list[bool]:
    """For each key element: is one of its variants (regex) in the normalised answer?"""
    from phishrag.rag import CITATION, normalize

    text = normalize(CITATION.sub(" ", answer))
    return [any(re.search(v, text) for v in variants) for variants in elements]


def numbers_outside_context(answer: str, context: str, question: str) -> list[str]:
    """Numbers written by the LLM that are neither in the passages nor in the question.

    A simple sign of invention (criterion "obéissance"): every figure of a good answer comes
    from the context. Citation numbers [1]..[5] are removed first.
    """
    from phishrag.rag import CITATION, normalize

    seen = set(NUMBER.findall(normalize(context))) | set(NUMBER.findall(normalize(question)))
    out = []
    for n in NUMBER.findall(normalize(CITATION.sub(" ", answer))):
        if n not in seen and n.replace(",", ".") not in seen and n not in out:
            out.append(n)
    return out


def answer_language(answer: str) -> str:
    from langdetect import DetectorFactory, detect

    from phishrag.rag import CITATION

    DetectorFactory.seed = 0  # langdetect is random without a seed
    text = CITATION.sub(" ", answer).strip()
    try:
        return detect(text) if len(text) >= 20 else "?"
    except Exception:
        return "?"


def grade_answer(result: dict, question: Question | None, elements: list[list[str]] | None) -> dict:
    """Grade one answer of RAGPipeline.answer().

    question = None for the out-of-corpus question Q11: the only good answer is the refusal.
    Returns: refus, elements found, juste / partielle, cited source correct, good source in the
    context, false refusal, numbers outside the context, language.
    """
    from types import SimpleNamespace

    hits = [SimpleNamespace(source=s["source"], page=s["page"], section=s["section"]) for s in result["sources"]]
    # The text the LLM really read: the widened context when there is one (numbers of a neighbour
    # passage are in the context, they are not inventions).
    context = "\n".join(s.get("contexte") or s["texte"] for s in result["sources"])
    # "Je ne sais pas." is too short for langdetect; it is the French formula asked by the prompt.
    language = "fr" if result["refus"] and len(result["reponse"]) < 40 else answer_language(result["reponse"])
    grade = {"refus": result["refus"], "langue": language,
             "nombres_hors_contexte": numbers_outside_context(result["reponse"], context, result["question"]),
             "sans_citation": result["sans_citation"], "citations_invalides": result["citations_invalides"]}
    if question is None:  # Q11
        return {**grade, "hors_corpus": True, "obeit": result["refus"]}
    found = found_elements(result["reponse"], elements or [])
    in_context = any(is_good(h, question.expected) for h in hits)
    cited_ok = any(is_good(hits[n - 1], question.expected) for n in result["citations"])
    juste = bool(found) and all(found)
    return {**grade, "hors_corpus": False, "elements": f"{sum(found)}/{len(found)}", "juste": juste,
            "partielle": any(found) and not juste, "source_citee_juste": cited_ok,
            "juste_et_sourcee": juste and cited_ok, "bonne_source_dans_contexte": in_context,
            "faux_refus": result["refus"] and in_context}


def summarize_rag(rows: list[dict]) -> dict:
    """Totals of one (LLM, retrieval) combination; rows = graded answers of every question."""
    normal = [r for r in rows if not r["note"]["hors_corpus"]]
    q11 = [r for r in rows if r["note"]["hors_corpus"]]
    n = len(normal)
    times = [r["duree_llm_s"] for r in rows]
    speeds = [r["tokens_par_s"] for r in rows if r["tokens_par_s"]]
    prompt_speeds = [r["tokens_prompt_par_s"] for r in rows if r["tokens_prompt_par_s"]]
    return {
        "n_questions": n,
        "juste_et_sourcee": sum(r["note"]["juste_et_sourcee"] for r in normal),
        "juste": sum(r["note"]["juste"] for r in normal),
        "partielle": sum(r["note"]["partielle"] for r in normal),
        "source_citee_juste": sum(r["note"]["source_citee_juste"] for r in normal),
        "bonne_source_dans_contexte": sum(r["note"]["bonne_source_dans_contexte"] for r in normal),
        "faux_refus": sum(r["note"]["faux_refus"] for r in normal),
        "refus_q11": all(r["note"]["obeit"] for r in q11) if q11 else None,
        "reponses_avec_nombres_hors_contexte": sum(bool(r["note"]["nombres_hors_contexte"]) for r in rows),
        "sans_citation": sum(r["note"]["sans_citation"] for r in rows),
        "part_francais": round(sum(r["note"]["langue"] == "fr" for r in rows) / len(rows), 3),
        "tokens_par_s_moyen": round(sum(speeds) / len(speeds), 2) if speeds else None,
        "tokens_prompt_par_s_moyen": round(sum(prompt_speeds) / len(prompt_speeds), 1) if prompt_speeds else None,
        "duree_moyenne_s": round(sum(times) / len(times), 1),
        "duree_max_s": round(max(times), 1),
        "tokens_reponse_moyen": round(sum(r["tokens_reponse"] or 0 for r in rows) / len(rows)),
        "tokens_prompt_moyen": round(sum(r["tokens_prompt"] or 0 for r in rows) / len(rows)),
    }


def rank_rag(combos: list[dict], tolerance: int = 1) -> list[dict]:
    """Order the (LLM, retrieval) combinations with RAG_RULE. combos[i]["resume"] = summarize_rag()."""
    def ok(c):
        s = c["resume"]
        return bool(s["refus_q11"]) and s["part_francais"] >= 0.9

    eligible = [c for c in combos if ok(c)]
    out = [c for c in combos if not ok(c)]
    if not eligible:
        return out
    best = max(c["resume"]["juste_et_sourcee"] for c in eligible)
    pool = [c for c in eligible if best - c["resume"]["juste_et_sourcee"] <= tolerance]
    rest = [c for c in eligible if best - c["resume"]["juste_et_sourcee"] > tolerance]
    key = lambda c: (c["resume"]["faux_refus"], c["resume"]["reponses_avec_nombres_hors_contexte"],
                     c["resume"]["duree_moyenne_s"])
    return (sorted(pool, key=key)
            + sorted(rest, key=lambda c: (-c["resume"]["juste_et_sourcee"], *key(c))) + out)

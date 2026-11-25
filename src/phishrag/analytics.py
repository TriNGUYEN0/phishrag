"""Étape 7 — Indicators on the corpus and on the vector base, for the "Exploration" page (analytic mode).

Every function returns plain lists / dicts (JSON-ready): the API serves them (GET /analyse/...) and the
Streamlit page only draws them. Nothing here draws a chart.

    corpus_overview(passages, catalogue)   one row per document (publisher, format, language, passages)
                                           + the length of every passage (histogram)
    keyword_counts(clean_dir, keywords)    "strategic" keywords of the theme, counted in each cleaned
                                           document (data/clean/, no overlap between passages)
    projection_2d(vectors, ...)            the 768-dimension vectors seen in 2 dimensions (PCA, numpy only)
    evaluation_summary(eval_dir)           the comparisons already made: Étape 3 (hit@K) and Étape 5 (LLM)

Why keywords are counted in data/clean and not in the passages: passages overlap by 60 characters, so
a word near a cut would be counted twice.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np


# --------------------------------------------------------------------------- #
# Corpus and passages
# --------------------------------------------------------------------------- #
def corpus_overview(passages: dict, catalogue: dict[str, dict]) -> dict:
    """passages = VectorStore.all_passages(); catalogue = file name -> publisher, short title, id."""
    docs: dict[str, dict] = {}
    lengths = []
    for text, meta in zip(passages["textes"], passages["metadatas"]):
        info = catalogue.get(meta["source"], {})
        d = docs.setdefault(meta["source"], {
            "source": meta["source"], "id": info.get("id", ""), "document": info.get("titre_court") or meta["source"],
            "editeur": info.get("editeur_court") or info.get("editeur", "?"), "format": meta["format"],
            "langue": meta.get("langue", "?"), "nb_passages": 0, "nb_caracteres": 0})
        d["nb_passages"] += 1
        d["nb_caracteres"] += len(text)
        lengths.append({"longueur": len(text), "format": meta["format"], "langue": meta.get("langue", "?")})
    rows = sorted(docs.values(), key=lambda d: -d["nb_passages"])
    for d in rows:
        d["longueur_moyenne"] = round(d["nb_caracteres"] / d["nb_passages"])
    return {"nb_documents": len(rows), "nb_passages": len(lengths), "documents": rows, "passages": lengths}


def keyword_counts(clean_dir: Path, keywords: dict[str, str], catalogue: dict[str, dict]) -> dict:
    """Occurrences of each keyword (regex, case-insensitive) in each cleaned document, and per 1 000 words."""
    rows, words_total = [], {}
    patterns = {label: re.compile(rx, re.IGNORECASE) for label, rx in keywords.items()}
    for f in sorted(Path(clean_dir).glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        text = doc["texte"]
        n_words = len(re.findall(r"\w+", text))
        info = catalogue.get(doc["source"], {})
        name = info.get("titre_court") or doc["source"]
        words_total[name] = n_words
        for label, rx in patterns.items():
            n = len(rx.findall(text))
            rows.append({"document": name, "editeur": info.get("editeur_court", "?"), "langue": doc.get("langue", "?"),
                         "mot_cle": label, "occurrences": n, "pour_1000_mots": round(1000 * n / max(n_words, 1), 2)})
    totals = {label: sum(r["occurrences"] for r in rows if r["mot_cle"] == label) for label in keywords}
    return {"mots_cles": list(keywords), "total": totals, "par_document": rows, "mots_par_document": words_total}


# --------------------------------------------------------------------------- #
# The vectors in 2 dimensions
# --------------------------------------------------------------------------- #
def projection_2d(vectors: np.ndarray, metadatas: list[dict], texts: list[str],
                  catalogue: dict[str, dict]) -> dict:
    """PCA: the 2 directions along which the passages differ the most.

    Why PCA (and not t-SNE / UMAP): a few lines of numpy, no new library, the same result every time,
    and the axes keep a meaning (share of the differences that they show).
    """
    centred = vectors - vectors.mean(axis=0)
    _, s, vt = np.linalg.svd(centred, full_matrices=False)
    xy = centred @ vt[:2].T
    variance = (s ** 2) / (s ** 2).sum()
    points = []
    for (x, y), meta, text in zip(xy, metadatas, texts):
        info = catalogue.get(meta["source"], {})
        loc = f"page {meta['page']}" if "page" in meta else f"section {meta.get('section', '?')}"
        points.append({"x": round(float(x), 4), "y": round(float(y), 4),
                       "document": info.get("titre_court") or meta["source"],
                       "editeur": info.get("editeur_court", "?"), "format": meta["format"],
                       "langue": meta.get("langue", "?"), "localisation": loc,
                       "extrait": " ".join(text.split())[:110]})
    return {"variance_expliquee": [round(float(v), 4) for v in variance[:2]], "points": points}


# --------------------------------------------------------------------------- #
# Results of the comparisons made at Étapes 3 and 5
# --------------------------------------------------------------------------- #
def evaluation_summary(eval_dir: Path) -> dict:
    """Étape 3: hit@1 / hit@5 / MRR of the 18 configurations; Étape 5: the LLM combinations of both rounds."""
    eval_dir = Path(eval_dir)
    out: dict = {"recherche": [], "llm": []}
    f = eval_dir / "resultats_boucle_k.json"
    if f.exists():
        res = json.loads(f.read_text(encoding="utf-8"))
        best = res["meilleure"]
        for c in res["configurations"]:
            g = c["resultats"]["global"]
            out["recherche"].append({
                "modele": c["modele_court"], "strategie": c["strategie"], "taille": c["taille"],
                "configuration": f"{c['modele_court']} · {c['strategie']} {c['taille']}",
                "hit@1": g["hit@1"], "hit@5": g["hit@5"], "mrr": g["mrr"], "n_questions": g["n"],
                "retenue": c["modele"] == best["modele"] and c["strategie"] == best["strategie"]
                and c["taille"] == best["taille"]})
    for tour, name in ((1, "resultats_rag.json"), (2, "resultats_rag_tour2.json")):
        f = eval_dir / name
        if not f.exists():
            continue
        res = json.loads(f.read_text(encoding="utf-8"))
        for c in res["combinaisons"]:
            r = c["resume"]
            out["llm"].append({
                "tour": tour, "combinaison": c["nom"], "llm": c["llm"],
                "justes_et_sourcees": r["juste_et_sourcee"], "justes": r["juste"], "n_questions": r["n_questions"],
                "refus_q11": r["refus_q11"], "sans_citation": r["sans_citation"],
                "duree_moyenne_s": r["duree_moyenne_s"],
                "retenue": tour == 2 and c["nom"] == res["classement"][0]})
    return out

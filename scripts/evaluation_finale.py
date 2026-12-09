"""Étape 8 — Run the validation questions on the WHOLE chain, through the HTTP API, with the frozen configuration.

Usage:
    python scripts/serve.py                                   # the API, in another terminal (Ollama started)
    python scripts/evaluation_finale.py                       # API of config.yaml (http://127.0.0.1:8000)
    python scripts/evaluation_finale.py --api http://127.0.0.1:8100

What it does (course sheet, Étape 8: "les 10 questions sur toute la chaîne : précision, justesse des sources"):
    1. unloads the LLM from Ollama first (keep_alive 0): Ollama keeps a prompt cache, and a question asked a
       2nd time can get a slightly different text (seen at Étape 6). Every run then starts from the same state;
    2. sends every question of data/eval/questions.json (Q01-Q10 official, Q11 out of the corpus, Q12-Q22
       complementary) to POST /ask, exactly as the interface does (reformulation off = default);
    3. grades each answer with the grid of Étape 5 (evaluation.grade_answer): key elements (précision),
       cited passage at the expected file and page/section (justesse des sources), refusal of Q11, numbers
       absent from the context, language; plus the share of cited passages that are at an expected place;
    4. compares each answer with the answer of gemma4:e4b in round 2 of Étape 5 (same configuration, seed 42):
       the chain (API, Chroma base) must not change the answers.
The final test questions (questions_test.md) are not used here: scripts/test_final.py --etape 8 does that, once.
Outputs (versioned): data/eval/resultats_etape8.json, data/eval/reponses_etape8.md
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, llm_settings, path  # noqa: E402
from phishrag.evaluation import grade_answer, is_good, load_key_elements, load_questions, summarize_rag  # noqa: E402

EVAL = path("questions").parent
OUT_JSON = EVAL / "resultats_etape8.json"
OUT_MD = EVAL / "reponses_etape8.md"
TOUR2 = ("gemma4:e4b", "taille_fixe", 300, "v2", True)   # chosen combination of round 2 (Étape 5)


def unload_llm() -> None:
    """Ollama: keep_alive 0 removes the model from memory (same as `ollama stop <model>`)."""
    import httpx

    s = llm_settings()
    if s["provider"] != "ollama":
        return
    root = s["base_url"].rstrip("/").removesuffix("/v1")
    httpx.post(f"{root}/api/generate", json={"model": s["model"], "keep_alive": 0}, timeout=60)


def ollama_version() -> str | None:
    """Ollama updates itself on Windows: a new version can change the answers word for word (seen at Étape 8)."""
    import httpx

    s = llm_settings()
    if s["provider"] != "ollama":
        return None
    root = s["base_url"].rstrip("/").removesuffix("/v1")
    try:
        return httpx.get(f"{root}/api/version", timeout=5).json().get("version")
    except httpx.HTTPError:
        return None


def citation_precision(result: dict, question) -> str | None:
    """Cited passages at an expected place / cited passages ("2/2"); None when nothing is cited."""
    cited = [s for s in result["sources"] if s["citee"]]
    if not cited or question is None:
        return None
    good = sum(is_good(SimpleNamespace(source=s["source"], page=s["page"], section=s["section"]), question.expected)
               for s in cited)
    return f"{good}/{len(cited)}"


def round2_answers() -> dict[str, str]:
    data = json.loads((EVAL / "resultats_rag_tour2.json").read_text(encoding="utf-8"))
    key = lambda r: (r["llm"], r["strategie"], r["taille"], r.get("prompt", "v1"), r.get("contexte_elargi", False))
    return {r["id"]: r["reponse"] for r in data["reponses"] if key(r) == TOUR2}


def group_summary(rows: list[dict]) -> dict:
    s = summarize_rag(rows)
    normal = [r for r in rows if not r["note"]["hors_corpus"]]
    prec = [r["precision_citations"] for r in normal if r["precision_citations"]]
    good, cited = sum(int(p.split("/")[0]) for p in prec), sum(int(p.split("/")[1]) for p in prec)
    s["citations_au_bon_endroit"] = f"{good}/{cited}"
    s["identiques_tour2"] = sum(r["identique_tour2"] for r in rows)
    s["duree_totale_moyenne_s"] = round(sum(r["duree_totale_s"] for r in rows) / len(rows), 1)
    return s


def write_markdown(data: dict, questions: dict) -> None:
    L = ["# Évaluation finale de la chaîne (étape 8)",
         f"*Généré par `scripts/evaluation_finale.py` le {data['date']}, par l'API HTTP ({data['api']}). Configuration : "
         f"{data['configuration']}. Questions : `data/eval/questions.json`.*\n", "## Résumé\n",
         "| Groupe | Justes et sourcées | Justes | Partielles | Source citée juste | Bonne source dans le contexte | "
         "Citations au bon endroit | Refus de Q11 | Faux refus | Nombres hors contexte | Identiques au tour 2 | s / question |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, s in data["resume"].items():
        L.append(f"| {name} | {s['juste_et_sourcee']}/{s['n_questions']} | {s['juste']} | {s['partielle']} | "
                 f"{s['source_citee_juste']} | {s['bonne_source_dans_contexte']} | {s['citations_au_bon_endroit']} | "
                 f"{'—' if s['refus_q11'] is None else 'oui' if s['refus_q11'] else 'NON'} | {s['faux_refus']} | "
                 f"{s['reponses_avec_nombres_hors_contexte']} | {s['identiques_tour2']} | {s['duree_totale_moyenne_s']} |")
    for r in data["reponses"]:
        q, n = questions[r["id"]], r["note"]
        if n["hors_corpus"]:
            verdict = "refus (bon)" if n["obeit"] else "**PAS DE REFUS**"
        else:
            verdict = (("juste" if n["juste"] else "partielle" if n["partielle"] else "fausse/absente")
                       + f" ({n['elements']}) ; source citée {'juste' if n['source_citee_juste'] else 'fausse/absente'}"
                       + f" ; citations au bon endroit {r['precision_citations'] or '—'}"
                       + ("" if n["bonne_source_dans_contexte"] else " ; bonne source absente du contexte"))
        cited = "; ".join(f"[{s['numero']}] {s['source']} {s['localisation']}" for s in r["sources"] if s["citee"])
        L += [f"\n## {r['id']} — {q['question']}", f"*Réponse attendue :* {q['reponse_attendue']}  ",
              f"*Source attendue :* {q['fichier_source']} — {q['page_ou_section']}\n",
              f"**{verdict}** ; {r['duree_totale_s']} s ; " + ("identique au tour 2" if r["identique_tour2"]
                                                              else "**différente du tour 2**"), "",
              "> " + r["reponse"].replace("\n", "\n> "), "", f"Sources citées : {cited or '(aucune)'}"]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    import httpx

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cfg = get_config()
    parser.add_argument("--api", default=f"http://{cfg['api']['host']}:{cfg['api']['port']}")
    parser.add_argument("--sortie", default="etape8",
                        help="nom des fichiers de sortie (resultats_<nom>.json, reponses_<nom>.md) ; ex. « vitesse » "
                             "pour recontrôler la qualité sans écraser les résultats de l'étape 8")
    args = parser.parse_args()
    global OUT_JSON, OUT_MD
    OUT_JSON, OUT_MD = EVAL / f"resultats_{args.sortie}.json", EVAL / f"reponses_{args.sortie}.md"
    client = httpx.Client(base_url=args.api, timeout=900)
    try:
        stats = client.get("/stats").json()
    except httpx.ConnectError:
        print(f"API injoignable ({args.api}) : lancer d'abord  python scripts/serve.py")
        return 1
    if not stats["indexee"]:
        print("Base vide -> POST /index :", client.post("/index").json())
        stats = client.get("/stats").json()

    all_q = {q["id"]: q for q in json.loads(path("questions").read_text(encoding="utf-8"))}
    graded = {q.id: q for q in load_questions()}
    elements = load_key_elements()
    before = round2_answers()
    unload_llm()
    print(f"Base : {stats['nb_passages']} passages ; LLM {stats['modele_llm']} déchargé, il sera rechargé à la 1re question")
    rows = []
    for qid, q in all_q.items():
        start = time.perf_counter()
        r = client.post("/ask", json={"question": q["question"]})
        r.raise_for_status()
        res = r.json()
        note = grade_answer(res, graded.get(qid), elements.get(qid))
        rows.append({"id": qid, "serie": "Q11 (hors corpus)" if qid == "Q11" else q.get("serie", "officielle"), **res,
                     "note": note, "precision_citations": citation_precision(res, graded.get(qid)),
                     "identique_tour2": res["reponse"] == before.get(qid),
                     "duree_client_s": round(time.perf_counter() - start, 2)})
        tag = ("refus" if note["refus"] else "PAS DE REFUS") if note["hors_corpus"] else \
            ("JUSTE+SRC" if note["juste_et_sourcee"] else "juste" if note["juste"] else
             "partielle" if note["partielle"] else "fausse")
        print(f"  {qid}: {tag:10} ({note.get('elements', '-')}) {res['duree_totale_s']:5.1f} s "
              f"{'= tour 2' if rows[-1]['identique_tour2'] else '≠ tour 2'}", flush=True)
    groups = {"Q01–Q10 (officielles) + Q11": [r for r in rows if r["id"] <= "Q11"],
              "Q12–Q22 (complémentaires)": [r for r in rows if r["id"] > "Q11"], "Toutes (22)": rows}
    data = {"date": date.today().isoformat(), "api": args.api,
            "configuration": {"llm": stats["modele_llm"], "embedding": stats["modele"],
                              "strategie": cfg["chunking"]["strategy"], "taille": cfg["chunking"]["chunk_size"],
                              "k": cfg["retrieval"]["top_k"],
                              "contexte_elargi": cfg["retrieval"]["contexte_elargi"],
                              "reformulation": cfg["reformulation"]["active_par_defaut"],
                              "version_ollama": ollama_version()},
            "resume": {name: group_summary(rs) for name, rs in groups.items()}, "reponses": rows}
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_markdown(data, all_q)
    for name, s in data["resume"].items():
        print(f"{name:30} juste+sourcée {s['juste_et_sourcee']}/{s['n_questions']}  juste {s['juste']}  "
              f"source citée juste {s['source_citee_juste']}  citations au bon endroit {s['citations_au_bon_endroit']}  "
              f"Q11 {s['refus_q11']}  identiques tour 2 {s['identiques_tour2']}  {s['duree_totale_moyenne_s']} s")
    print(f"-> {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

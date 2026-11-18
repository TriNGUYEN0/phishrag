"""Étape 5 — Compare 2 LLMs x 2 retrieval configurations on the validation questions.

Usage:
    python scripts/compare_rag.py                         # round 1: 2 LLMs x 2 configurations x 22 questions
    python scripts/compare_rag.py --tour 2                # round 2 (improvement, 18/11): prompt v2, widened context
    python scripts/compare_rag.py --questions Q01 Q11     # a pilot on some questions (same output file)
    python scripts/compare_rag.py --llms "llama3.2:3b"    # one LLM only
    python scripts/compare_rag.py --notes-seulement       # no LLM call: grade again, rewrite the 2 files

Combinations (asked by the author):
    LLMs       config.yaml llm.candidates: mistral (7B) and llama3.2:3b (smaller)
    retrieval  multilingual-e5-base with "taille fixe 300" (choice of Étape 3) and "paragraphes 800"
               (longer, complete passages: the open point of Étape 3)
Questions: ONLY data/eval/questions.json (Q01-Q22, with Q11 = out of the corpus).
The final test questions (data/eval/questions_test.md) are NEVER used here (CLAUDE.md).

The 4 criteria of the course sheet "Choisir ses modèles":
    taille      memory of the loaded model (Ollama /api/ps), in GB
    langue      share of answers in French (langdetect) + reading of the answers
    vitesse     tokens per second (writing and reading of the prompt), seconds per question
    obéissance  Q11 refused? false refusals? numbers absent from the context (possible inventions)?
Grading of each answer: key elements of the expected answer (data/eval/elements_cles.json) and
cited source = expected file and page/section (phishrag.evaluation.grade_answer).
The choice follows phishrag.evaluation.RAG_RULE, written before the first answer was read.

Outputs (versioned):
    data/eval/resultats_rag.json   every answer, its grade, its times; totals; ranking
    data/eval/reponses_rag.md      every answer, readable, question by question
The run can be stopped: answers already in resultats_rag.json are reused (same seed, same answer).

Round 2 (improvement round asked by the author, 18/11), same questions, same grading, same RAG_RULE:
    llama3.2:3b  prompt v1, passages of 300 alone       = the configuration chosen in round 1 (run again)
    llama3.2:3b  prompt v2, passages of 300 alone       = effect of the prompt alone
    llama3.2:3b  prompt v2, widened context (~780 car.) = effect of the widened context
    qwen3.5:4b   prompt v2, widened context             new models (2026) of the Qwen and Gemma families,
    gemma4:e4b   prompt v2, widened context             named by the course sheet "Choisir ses modèles"
Outputs: data/eval/resultats_rag_tour2.json, data/eval/reponses_rag_tour2.md (round 1 files unchanged).
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.chunking import chunk_corpus, load_clean_corpus, overlap_for  # noqa: E402
from phishrag.config import get_config, llm_settings, path  # noqa: E402
from phishrag.embeddings import Embedder  # noqa: E402
from phishrag.evaluation import (RAG_RULE, grade_answer, load_key_elements, load_questions,  # noqa: E402
                                 rank_rag, summarize_rag)
from phishrag.rag import PROMPTS, LLMClient, RAGPipeline  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

RETRIEVAL = [("taille_fixe", 300), ("paragraphes", 800)]
STRAT_FR = {"taille_fixe": "taille fixe", "paragraphes": "paragraphes", "titres": "titres"}
# A combination = (llm, strategy, size, prompt version, widened context?)
ROUNDS = {
    1: {"json": "resultats_rag.json", "md": "reponses_rag.md",
        "combos": [(llm, s, n, "v1", False) for llm in get_config()["llm"]["candidates"] for s, n in RETRIEVAL]},
    2: {"json": "resultats_rag_tour2.json", "md": "reponses_rag_tour2.md",
        "combos": [("llama3.2:3b", "taille_fixe", 300, "v1", False),
                   ("llama3.2:3b", "taille_fixe", 300, "v2", False),
                   ("llama3.2:3b", "taille_fixe", 300, "v2", True),
                   ("qwen3.5:4b", "taille_fixe", 300, "v2", True),
                   ("gemma4:e4b", "taille_fixe", 300, "v2", True)]},
}
OUT_JSON = path("questions").parent / ROUNDS[1]["json"]   # changed by main() for --tour 2
OUT_MD = path("questions").parent / ROUNDS[1]["md"]
ROUND = 1


def combo_key(r: dict) -> tuple:
    """Rows of round 1 have no prompt / widened fields: they used prompt v1 and the passages alone."""
    return (r["llm"], r["strategie"], r["taille"], r.get("prompt", "v1"), r.get("contexte_elargi", False))


def combo_name(llm: str, strategy: str, size: int, prompt: str = "v1", widened: bool = False) -> str:
    name = f"{llm} · e5-base {STRAT_FR[strategy]} {size}"
    if ROUND == 1:
        return name  # names of round 1 unchanged (report of 15/11)
    return f"{name} · prompt {prompt}" + (" · contexte élargi" if widened else "")


def build_store(folder: Path, embedder: Embedder, strategy: str, size: int) -> VectorStore:
    """Chroma collection of one retrieval configuration (vectors from the cache of Étape 3)."""
    chunks = chunk_corpus(load_clean_corpus(), strategy, size)
    vectors = embedder.embed_passages([c.to_embed for c in chunks])
    store = VectorStore(folder, f"cmp_{strategy}_{size}")
    store.build(chunks, vectors, {"modele": embedder.model_name, "strategie": strategy, "taille": size,
                                  "chevauchement": overlap_for(size)})
    print(f"  base {strategy} {size} : {len(chunks)} passages", flush=True)
    return store


def load_previous() -> tuple[dict, dict]:
    """Answers and model memory of an earlier (possibly interrupted) run."""
    if OUT_JSON.exists():
        data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        answers = {(*combo_key(r), r["id"]): r for r in data.get("reponses", [])}
        return answers, {c["llm"]: c["memoire_go"] for c in data.get("combinaisons", []) if c.get("memoire_go")}
    return {}, {}


def write_outputs(rows: list[dict], memory: dict, questions: dict, combos_done: list[tuple]) -> dict:
    combos = []
    for combo in combos_done:
        llm, strategy, size, prompt, widened = combo
        mine = [r for r in rows if combo_key(r) == combo]
        if mine:
            combos.append({"nom": combo_name(*combo), "llm": llm, "strategie": strategy, "taille": size,
                           "prompt": prompt, "contexte_elargi": widened,
                           "memoire_go": memory.get(llm), "resume": summarize_rag(mine)})
    complete = [c for c in combos if c["resume"]["n_questions"] + 1 == len(questions)]
    ranked = rank_rag(complete) if complete else []
    used = sorted({c[3] for c in combos_done}) or ["v1"]
    data = {"date": date.today().isoformat(), "tour": ROUND, "regle_de_choix": RAG_RULE,
            "prompt_systeme": PROMPTS[used[0]] if len(used) == 1 else {v: PROMPTS[v] for v in used},
            "contexte_elargi": {k: get_config()["retrieval"].get(k) for k in ("voisins", "contexte_max_caracteres")},
            "llm": {k: v for k, v in llm_settings().items() if k not in ("api_key",)},
            "k": get_config()["retrieval"]["top_k"], "combinaisons": combos,
            "classement": [c["nom"] for c in ranked], "reponses": rows}
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_markdown(data, questions)
    return data


def write_markdown(data: dict, questions: dict) -> None:
    """Every answer, question by question, for a human reading (the author checks the automatic grades)."""
    title = ("comparaison de l'étape 5" if ROUND == 1
             else "tour d'amélioration de l'étape 5 (prompt v2, contexte élargi)")
    L = [f"# Réponses du RAG — {title}",
         f"*Généré par `scripts/compare_rag.py` le {data['date']}. K = {data['k']} passages. "
         "Questions : `data/eval/questions.json` seulement.*\n",
         f"**{data['regle_de_choix']}**\n", "## Résumé\n",
         "| Combinaison | Juste + sourcée | Juste | Partielle | Q11 refusée | Faux refus | Nombres hors contexte | "
         "Français | Tokens/s | s / question | Mémoire |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in data["combinaisons"]:
        s = c["resume"]
        L.append(f"| {c['nom']} | {s['juste_et_sourcee']}/{s['n_questions']} | {s['juste']} | {s['partielle']} | "
                 f"{'oui' if s['refus_q11'] else 'non'} | {s['faux_refus']} | "
                 f"{s['reponses_avec_nombres_hors_contexte']} | {round(100 * s['part_francais'])} % | "
                 f"{s['tokens_par_s_moyen']} | {s['duree_moyenne_s']} | {c['memoire_go']} Go |")
    if data["classement"]:
        L.append(f"\nClassement : {' > '.join(data['classement'])}\n")
    by_q: dict[str, list] = {}
    for r in data["reponses"]:
        by_q.setdefault(r["id"], []).append(r)
    for qid in sorted(by_q):
        q = questions[qid]
        L += [f"## {qid} — {q['question']}", f"*Réponse attendue :* {q['reponse_attendue']}  ",
              f"*Source attendue :* {q['fichier_source']} — {q['page_ou_section']}\n"]
        for r in by_q[qid]:
            n = r["note"]
            if n["hors_corpus"]:
                verdict = "refus (bon)" if n["obeit"] else "**PAS DE REFUS**"
            else:
                verdict = ("juste" if n["juste"] else "partielle" if n["partielle"] else "fausse/absente") + \
                    f" ({n['elements']}) ; source citée {'juste' if n['source_citee_juste'] else 'fausse/absente'}" + \
                    ("" if n["bonne_source_dans_contexte"] else " ; bonne source absente du contexte") + \
                    (" ; **faux refus**" if n["faux_refus"] else "")
            extra = f" ; nombres hors contexte : {', '.join(n['nombres_hors_contexte'])}" if n["nombres_hors_contexte"] else ""
            cited = "; ".join(f"[{s['numero']}] {s['source']} {s['localisation']}" for s in r["sources"] if s["citee"])
            L += [f"**{combo_name(*combo_key(r))}** — {verdict}{extra} ; langue {n['langue']} ; "
                  f"{r['duree_llm_s']} s, {r['tokens_par_s']} tokens/s", "",
                  "> " + r["reponse"].replace("\n", "\n> "), "", f"Sources citées : {cited or '(aucune)'}", ""]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tour", type=int, choices=sorted(ROUNDS), default=1,
                        help="1 = comparaison du 15/11 ; 2 = tour d'amélioration (prompt v2, contexte élargi)")
    parser.add_argument("--llms", nargs="*", help="seulement ces LLM (défaut : tous ceux du tour)")
    parser.add_argument("--questions", nargs="*", help="ids (défaut : toutes les questions de questions.json)")
    parser.add_argument("--notes-seulement", action="store_true",
                        help="ne pas appeler le LLM : recalculer les notes et réécrire les deux fichiers")
    args = parser.parse_args()
    global OUT_JSON, OUT_MD, ROUND
    ROUND = args.tour
    OUT_JSON = path("questions").parent / ROUNDS[ROUND]["json"]
    OUT_MD = path("questions").parent / ROUNDS[ROUND]["md"]
    planned = [c for c in ROUNDS[ROUND]["combos"] if not args.llms or c[0] in args.llms]

    all_q = {q["id"]: q for q in json.loads(path("questions").read_text(encoding="utf-8"))}
    graded_q = {q.id: q for q in load_questions()}  # Q11 is not in it: question=None in grade_answer
    elements = load_key_elements()
    ids = args.questions or list(all_q)
    previous, memory = load_previous()
    # Grade again the answers already saved: the grading code or grid may have been corrected since.
    for r in previous.values():
        r["note"] = grade_answer(r, graded_q.get(r["id"]), elements.get(r["id"]))
    rows = list(previous.values())
    embedder = Embedder(get_config()["embeddings"]["model"])
    combos_done = [c for c in ROUNDS[ROUND]["combos"] if any(combo_key(r) == c for r in rows)]
    if args.notes_seulement:
        data = write_outputs(rows, memory, all_q, combos_done)
        print("Classement :", " > ".join(data["classement"]) or "(incomplet)")
        return 0
    start_all = time.perf_counter()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        retrievals = sorted({(c[1], c[2]) for c in planned})
        stores = {cfg: build_store(Path(tmp) / f"{cfg[0]}_{cfg[1]}", embedder, *cfg) for cfg in retrievals}
        for llm_name in dict.fromkeys(c[0] for c in planned):  # each LLM loaded once, in the planned order
            llm = LLMClient(model=llm_name)
            t = time.perf_counter()
            llm.chat([{"role": "user", "content": "Réponds seulement : OK."}])  # load the model (time not counted)
            memory[llm_name] = llm.memory_gb()
            print(f"== {llm_name} : chargé en {time.perf_counter() - t:.0f} s, mémoire {memory[llm_name]} Go", flush=True)
            for combo in [c for c in planned if c[0] == llm_name]:
                _, strategy, size, prompt, widened = combo
                pipe = RAGPipeline(stores[(strategy, size)], embedder, llm, widen=widened,
                                   system_prompt=PROMPTS[prompt])
                if combo not in combos_done:
                    combos_done.append(combo)
                for qid in ids:
                    key = (*combo, qid)
                    if key in previous:
                        continue
                    res = pipe.answer(all_q[qid]["question"])
                    note = grade_answer(res, graded_q.get(qid), elements.get(qid))
                    row = {"id": qid, "llm": llm_name, "strategie": strategy, "taille": size, "prompt": prompt,
                           **res, "note": note}
                    rows = [r for r in rows if (*combo_key(r), r["id"]) != key] + [row]
                    tag = ("refus" if note["refus"] else "") if note["hors_corpus"] else \
                        ("JUSTE+SRC" if note["juste_et_sourcee"] else "juste" if note["juste"] else
                         "partielle" if note["partielle"] else "fausse") + (" FAUX REFUS" if note["faux_refus"] else "")
                    print(f"  {combo_name(*combo)} {qid}: {tag:18} {res['duree_llm_s']:6.1f} s "
                          f"{res['tokens_par_s']} tok/s ({(time.perf_counter() - start_all) / 60:.1f} min)", flush=True)
                    write_outputs(rows, memory, all_q, combos_done)  # saved after every answer
    data = write_outputs(rows, memory, all_q, combos_done)
    print(f"\n{RAG_RULE}")
    for c in data["combinaisons"]:
        s = c["resume"]
        print(f"{c['nom']:70} juste+sourcée {s['juste_et_sourcee']}/{s['n_questions']}  juste {s['juste']}  "
              f"Q11 {'refus' if s['refus_q11'] else 'NON'}  faux refus {s['faux_refus']}  nombres hors ctx "
              f"{s['reponses_avec_nombres_hors_contexte']}  fr {s['part_francais']:.0%}  {s['tokens_par_s_moyen']} tok/s  "
              f"{s['duree_moyenne_s']} s/q  {c['memoire_go']} Go")
    if data["classement"]:
        print("Classement :", " > ".join(data["classement"]))
    print(f"-> {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

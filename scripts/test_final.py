"""Étape 5 (and 8) — Run the final test questions ONCE with the frozen configuration.

Usage:
    python scripts/test_final.py              # refuses to run if the result file already exists
    python scripts/test_final.py --etape 8    # the second and last run, at Étape 8 (other output file)

Rule of the author (CLAUDE.md): data/eval/questions_test.md is written by the author, is NEVER used to
choose a setting, and is run once at Étape 5 and once at Étape 8, after every choice is frozen.
The results are reported as they are; no setting is changed because of them.

Frozen configuration = config.yaml at the time of the run (LLM, embedding model, chunking, K, prompt),
through the same objects as POST /ask: VectorStore (data/chroma/), Embedder, LLMClient, RAGPipeline.

Grading (same method as scripts/compare_rag.py): key elements of each expected answer
(data/eval/elements_cles_test.json, written before the run), cited source = expected file (and page
when the question file gives one), refusal, numbers absent from the context, language.
Outputs: data/eval/resultats_test_final_etape<N>.json and reponses_test_final_etape<N>.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, llm_settings, path  # noqa: E402
from phishrag.embeddings import Embedder  # noqa: E402
from phishrag.evaluation import answer_language, found_elements, numbers_outside_context  # noqa: E402
from phishrag.rag import PROMPTS, SYSTEM_PROMPT, LLMClient, RAGPipeline  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

EVAL = path("questions").parent


def ollama_version() -> str | None:
    """Recorded with the frozen configuration: Ollama updates itself, and a new version can change the text."""
    import httpx

    s = llm_settings()
    if s["provider"] != "ollama":
        return None
    try:
        return httpx.get(s["base_url"].rstrip("/").removesuffix("/v1") + "/api/version", timeout=5).json()["version"]
    except (httpx.HTTPError, KeyError):
        return None


def parse_questions(md: str) -> list[dict]:
    """### Qn — type / **Question :** / **Réponse attendue :** / **Source :** (format of the author's file)."""
    out = []
    for block in re.split(r"(?m)^### ", md)[1:]:
        qid = re.match(r"(Q\d+)", block).group(1)
        field = lambda name: (re.search(rf"\*\*{name} :\*\*\s*(.+)", block) or [None, ""])[1].strip()
        out.append({"id": qid, "type": block.splitlines()[0].split("—", 1)[-1].strip(),
                    "question": field("Question"), "reponse_attendue": field("Réponse attendue"),
                    "source_ecrite": field("Source")})
    return out


def grade(res: dict, key: dict) -> dict:
    sources = res["sources"]
    # The text the LLM really read: the widened context since round 2 of Étape 5 (same fix as
    # evaluation.grade_answer, 18/11): a number of a neighbour passage is not an invention.
    context = "\n".join(s.get("contexte") or s["texte"] for s in sources)
    found = found_elements(res["reponse"], key["elements"])
    # "sections" (HTML, DOCX) was added for the retest set (09/12); questions_test.md keys have none.
    ok = lambda s: s["source"] == key["source"] and (not key["pages"] or s["page"] in key["pages"]) \
        and (not key.get("sections") or s.get("section") in key["sections"])
    juste = bool(found) and all(found)
    cited_ok = any(ok(s) for s in sources if s["citee"])
    return {"elements": f"{sum(found)}/{len(found)}", "juste": juste, "partielle": any(found) and not juste,
            "source_citee_juste": cited_ok, "juste_et_sourcee": juste and cited_ok,
            "bonne_source_dans_contexte": any(ok(s) for s in sources),
            "bon_fichier_dans_contexte": any(s["source"] == key["source"] for s in sources),
            "source_hors_index": bool(key.get("hors_index")), "refus": res["refus"],
            "langue": "fr" if res["refus"] and len(res["reponse"]) < 40 else answer_language(res["reponse"]),
            "nombres_hors_contexte": numbers_outside_context(res["reponse"], context, res["question"])}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--etape", type=int, default=5, choices=[5, 8])
    # 09/12: a second set written by the author (questions_retest.md), also run once, same grading.
    parser.add_argument("--jeu", choices=["test", "retest"], default="test")
    args = parser.parse_args()
    if args.jeu == "retest":
        out_json, out_md = EVAL / "resultats_retest.json", EVAL / "reponses_retest.md"
        src, keys_file, title = EVAL / "questions_retest.md", EVAL / "elements_cles_retest.json", "Retest"
    else:
        out_json = EVAL / f"resultats_test_final_etape{args.etape}.json"
        out_md = EVAL / f"reponses_test_final_etape{args.etape}.md"
        src, keys_file = EVAL / "questions_test.md", EVAL / "elements_cles_test.json"
        title = f"Test final, étape {args.etape}"
    if out_json.exists():
        print(f"{out_json.name} existe déjà : ce jeu de questions ne se lance qu'une fois.")
        return 1
    if not src.exists():
        print(f"data/eval/{src.name} absent : l'étudiant doit l'écrire (Claude ne l'écrit pas).")
        return 1

    questions = parse_questions(src.read_text(encoding="utf-8"))
    keys = json.loads(keys_file.read_text(encoding="utf-8"))["questions"]
    cfg = get_config()
    llm = LLMClient()
    pipe = RAGPipeline(VectorStore(), Embedder(cfg["embeddings"]["model"], cache=False), llm)
    frozen = {"llm": llm.model, "embedding": cfg["embeddings"]["model"], "strategie": cfg["chunking"]["strategy"],
              "taille": cfg["chunking"]["chunk_size"], "k": cfg["retrieval"]["top_k"],
              "temperature": llm_settings()["temperature"], "seed": llm_settings()["seed"],
              # added at Étape 8: the settings chosen after the run of Étape 5
              "contexte_elargi": pipe.widen, "prompt": "v2" if SYSTEM_PROMPT == PROMPTS["v2"] else "?",
              "reformulation": cfg.get("reformulation", {}).get("active_par_defaut", False),
              "version_ollama": ollama_version()}
    if llm_settings()["provider"] == "ollama":   # Étape 8: start without Ollama's prompt cache (seen at Étape 6)
        import httpx
        httpx.post(llm_settings()["base_url"].rstrip("/").removesuffix("/v1") + "/api/generate",
                   json={"model": llm.model, "keep_alive": 0}, timeout=60)
    print(f"Configuration figée : {frozen}\n{len(questions)} questions — exécution unique ({datetime.now():%H:%M})")
    rows = []
    for q in questions:
        res = pipe.answer(q["question"])
        note = grade(res, keys[q["id"]])
        rows.append({**q, **res, "note": note, "source_attendue": keys[q["id"]]["source"],
                     "pages_attendues": keys[q["id"]]["pages"]})
        tag = "refus" if note["refus"] else ("JUSTE+SRC" if note["juste_et_sourcee"] else "juste" if note["juste"]
                                            else "partielle" if note["partielle"] else "fausse")
        print(f"  {q['id']}: {tag:10} ({note['elements']}) bonne source dans le contexte : "
              f"{'oui' if note['bonne_source_dans_contexte'] else 'non'} ; {res['duree_llm_s']} s")

    n = len(rows)
    total = {k: sum(r["note"][k] for r in rows) for k in
             ("juste_et_sourcee", "juste", "partielle", "source_citee_juste", "bonne_source_dans_contexte", "refus")}
    total["avec_nombres_hors_contexte"] = sum(bool(r["note"]["nombres_hors_contexte"]) for r in rows)
    total["en_francais"] = sum(r["note"]["langue"] == "fr" for r in rows)
    data = {"date": date.today().isoformat(), "heure": datetime.now().strftime("%H:%M"),
            "jeu": src.name, "etape": args.etape if args.jeu == "test" else None,
            "configuration_figee": frozen, "prompt_systeme": SYSTEM_PROMPT, "n_questions": n, "totaux": total,
            "reponses": rows}
    out_json.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    L = [f"# {title} — exécution unique",
         f"*{data['date']} {data['heure']}. Configuration figée : {frozen}. Questions : `data/eval/{src.name}` "
         "(écrites par l'étudiant). Résultats rapportés tels quels.*\n",
         f"**Totaux ({n} questions)** : justes et sourcées {total['juste_et_sourcee']} ; justes {total['juste']} ; "
         f"partielles {total['partielle']} ; refus {total['refus']} ; bonne source dans le contexte "
         f"{total['bonne_source_dans_contexte']} ; réponses avec nombres hors contexte "
         f"{total['avec_nombres_hors_contexte']}.\n"]
    for r in rows:
        nt = r["note"]
        cited = "; ".join(f"[{s['numero']}] {s['source']} {s['localisation']}" for s in r["sources"] if s["citee"])
        ctx = "; ".join(f"[{s['numero']}] {s['source']} {s['localisation']}" for s in r["sources"])
        L += [f"## {r['id']} — {r['question']}", f"*Réponse attendue :* {r['reponse_attendue']}  ",
              f"*Source attendue :* {r['source_ecrite']}" + (" — **document hors de la base (écarté à l'étape 1)**"
                                                              if nt["source_hors_index"] else "") + "\n",
              f"**Note** : éléments {nt['elements']} ; {'juste' if nt['juste'] else 'partielle' if nt['partielle'] else 'fausse/absente'}"
              f" ; source citée {'juste' if nt['source_citee_juste'] else 'fausse/absente'} ; refus {'oui' if nt['refus'] else 'non'}"
              f" ; langue {nt['langue']}" + (f" ; nombres hors contexte : {', '.join(nt['nombres_hors_contexte'])}"
                                            if nt["nombres_hors_contexte"] else "") + f" ; {r['duree_llm_s']} s", "",
              "> " + r["reponse"].replace("\n", "\n> "), "", f"Sources citées : {cited or '(aucune)'}  ",
              f"Contexte (5 passages) : {ctx}", ""]
    out_md.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\nTotaux : {total}\n-> {out_json.relative_to(ROOT)}, {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

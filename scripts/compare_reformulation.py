"""Extra step before Étape 8 — Evaluate the reformulation of the question (gemma4:e4b, off by default).

Usage (Ollama started; the Chroma base of POST /index must exist in data/chroma/):
    python scripts/compare_reformulation.py                              # everything, ~11 min on CPU
    python scripts/compare_reformulation.py --sans-ask                   # reformulation + hit@K only
    python scripts/compare_reformulation.py --petit-modele llama3.2:1b   # + quick measure of a ~1B model

What is measured (questions: data/eval/questions.json Q01-Q22 and data/eval/questions_bruitees.json
B01-B12 only; the final test questions questions_test.md are NEVER used):
    1. reformulation of every question: JSON valid or fallback, rewritten text, request of form, time;
    2. hit@1 / hit@3 / hit@5 / MRR WITHOUT and WITH reformulation, on Q01-Q22 (clean questions: the
       switch must not make them worse) and on B01-B12 (noisy questions: the switch should help);
    3. full answers through the real route POST /ask (FastAPI app in this process, real Chroma, real
       Ollama), switch off then on, on some noisy questions + the question of the diagnosis + Q11
       (out of the corpus: must still be refused); graded with the grid of Étape 5;
    4. extra time per question: time of the reformulation (separate) and total time on - off;
    5. (option) the same reformulation with a small model: JSON valid?, hit@K, time, memory, and the
       cost of using TWO models one after the other on CPU (small model, then gemma4:e4b).
Outputs (versioned): data/eval/resultats_reformulation.json, data/eval/reponses_reformulation.md
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.evaluation import Question, evaluate, grade_answer, load_key_elements, load_questions  # noqa: E402
from phishrag.rag import CITATION, REFORMULATION_PROMPT, LLMClient, RAGPipeline, normalize  # noqa: E402

EVAL = path("questions").parent
OUT_JSON = EVAL / "resultats_reformulation.json"
OUT_MD = EVAL / "reponses_reformulation.md"
# The question that started this step (answered « Je ne sais pas » on 25/11). It is NOT in the
# hit@K sets (no expected page was written for it); it is only run through POST /ask.
DIAGNOSTIC = {"id": "D00", "origine": None, "bruit": ["fautes", "consigne"],
              "question": "liste moi les conisgnes pour détecter un phishing, je veux la réponse est sous forme liste -"}
# Questions of part 3 (full answers): chosen to cover every kind of noise and the two refusals.
ASK_IDS = ["D00", "B01", "B03", "B04", "B07", "B09", "B10", "B12", "Q11"]
SWAP_IDS = ["B01", "B04", "B07"]   # part 5: small model + gemma4:e4b, one after the other


def noisy_questions() -> list[dict]:
    return json.loads((EVAL / "questions_bruitees.json").read_text(encoding="utf-8"))["questions"]


def as_ranked(hits: list) -> list:
    """evaluate() needs source, page, section, format and location of each passage."""
    return [SimpleNamespace(source=h.source, page=h.page, section=h.section, format=h.format,
                            location=h.localisation) for h in hits]


def hit_scores(pipe: RAGPipeline, graded: list[Question], texts: dict[str, str]) -> dict:
    """hit@K of the questions `graded`, each searched with texts[id]."""
    ranked = [as_ranked(pipe.retrieve(texts[q.id], 5)) for q in graded]
    res = evaluate(graded, ranked)
    return {"global": res["global"], "rangs": {r["id"]: r["rang"] for r in res["questions"]}}


def form_respected(answer: str, consigne: str, refusal: bool = False) -> bool | None:
    """Does the answer follow the request of form? None = request not checked automatically,
    or the answer is a refusal (« Je ne sais pas. » is the right answer whatever the form asked)."""
    if refusal or not consigne:
        return None
    c, text = normalize(consigne), CITATION.sub("", answer)
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    items = [line for line in lines if re.match(r"([-*•]|\d+[.)])\s", line)]
    if "tableau" in c:
        return sum(line.startswith("|") for line in lines) >= 3
    if any(w in c for w in ("liste", "puces", "points", "etapes", "numerot")):
        return len(items) >= 2
    sentences = len(re.findall(r"[.!?](?:\s|$)", text.strip()))
    if "une phrase" in c or "1 phrase" in c:
        return sentences <= 1
    if "deux phrases" in c or "2 phrases" in c:
        return sentences <= 2
    if "court" in c:
        return len(text) <= 300
    return None


def items_cited(answer: str) -> str | None:
    """List items / table rows that end with a citation [n], e.g. "4/4" (None if there is no list)."""
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    items = [line for line in lines if re.match(r"([-*•]|\d+[.)])\s", line)
             or (line.startswith("|") and not re.match(r"\|[\s:|-]+\|?$", line))]
    if len(items) < 2:
        return None
    rows = [line for line in items if not line.startswith("|")] or items[1:]  # a table: skip the header row
    return f"{sum(bool(CITATION.search(line)) for line in rows)}/{len(rows)}"


def llama_memory_gb() -> list[dict]:
    """Memory of the processes that hold the models (Ollama starts one 'llama-server' / 'ollama' runner
    per model). /api/ps is wrong for gemma4 (Étape 5), so the process memory is read (Windows)."""
    cmd = ("Get-Process | Where-Object { $_.ProcessName -like 'llama*' -or $_.ProcessName -like 'ollama*' } | "
           "Select-Object ProcessName, Id, @{n='go';e={[math]::Round($_.WorkingSet64/1GB,2)}} | ConvertTo-Json")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True,
                             timeout=30).stdout.strip()
        data = json.loads(out) if out else []
        return data if isinstance(data, list) else [data]
    except Exception as exc:  # noqa: BLE001 - only a measure
        return [{"erreur": str(exc)}]


def ollama_ps() -> list[dict]:
    import httpx

    root = get_config()["llm"]["providers"]["ollama"]["base_url"].removesuffix("/v1")
    models = httpx.get(f"{root}/api/ps", timeout=10).json().get("models", [])
    return [{"modele": m["name"], "taille_go": round(m["size"] / 1e9, 2)} for m in models]


def reformulate_all(pipe: RAGPipeline, questions: list[dict]) -> dict[str, dict]:
    out = {}
    for q in questions:
        r = pipe.reformulate(q["question"]).to_dict()
        out[q["id"]] = r
        tag = "ok" if r["utilisee"] else f"REPLI ({r['repli']})"
        print(f"  {q['id']} {r['duree_s']:5.1f} s {tag:10} | {r['recherche'][:80]} | {r['consigne']}", flush=True)
    return out


def summary_reformulation(refs: dict[str, dict]) -> dict:
    times = [r["duree_s"] for r in refs.values()]
    return {"n": len(refs), "utilisees": sum(r["utilisee"] for r in refs.values()),
            "replis": {k: r["repli"] for k, r in refs.items() if not r["utilisee"]},
            "avec_consigne": sum(bool(r["consigne"]) for r in refs.values()),
            "duree_moyenne_s": round(sum(times) / len(times), 2), "duree_max_s": round(max(times), 2)}


def part_search(pipe, all_q, noisy, refs) -> dict:
    graded = load_questions()                                    # Q01-Q22 without Q11
    by_id = {q.id: q for q in graded}
    noisy_graded = [Question(b["id"], b["question"], by_id[b["origine"]].expected, by_id[b["origine"]].groupe)
                    for b in noisy if b["origine"] in by_id]     # B12 (= Q11, out of the corpus) left out
    original = {q["id"]: q["question"] for q in all_q + noisy}
    rewritten = {k: r["recherche"] for k, r in refs.items()}
    out = {}
    for name, qs in (("questions_propres", graded), ("questions_bruitees", noisy_graded)):
        off, on = hit_scores(pipe, qs, original), hit_scores(pipe, qs, rewritten)
        out[name] = {"sans_reformulation": off, "avec_reformulation": on}
        print(f"{name:20} sans : {off['global']}\n{'':20} avec : {on['global']}", flush=True)
    return out


def part_ask(services, questions: dict[str, dict]) -> list[dict]:
    """Full answers through POST /ask (switch off, then on), graded with the grid of Étape 5."""
    from fastapi.testclient import TestClient

    from phishrag.api import create_app

    client = TestClient(create_app(services, preload=False))
    graded = {q.id: q for q in load_questions()}
    elements = load_key_elements()
    services.llm.chat([{"role": "user", "content": "Réponds seulement : OK."}])  # load the model (not counted)
    rows = []
    for qid in ASK_IDS:
        q = questions[qid]
        origin = q.get("origine") or qid
        for switch in (False, True):
            body = client.post("/ask", json={"question": q["question"], "reformulation": switch}).json()
            if "reponse" not in body:
                raise RuntimeError(f"{qid}: {body}")
            note = grade_answer(body, graded.get(origin), elements.get(origin)) if origin != "D00" else None
            ref = body.get("reformulation") or {}
            row = {"id": qid, "origine": origin, "reformulation": switch, "question": q["question"],
                   "reponse": body["reponse"], "refus": body["refus"], "citations": body["citations"],
                   "sans_citation": body["sans_citation"],
                   "sources": [f"[{s['numero']}] {s['source']} {s['localisation']}" + (" (citée)" if s["citee"] else "")
                               for s in body["sources"]],
                   "recherche": ref.get("recherche"), "consigne": ref.get("consigne"), "repli": ref.get("repli"),
                   "forme_respectee": form_respected(body["reponse"], ref.get("consigne") or "", body["refus"]),
                   "elements_de_liste_cites": items_cited(body["reponse"]),
                   "duree_reformulation_s": ref.get("duree_s"), "duree_llm_s": body["duree_llm_s"],
                   "duree_totale_s": body["duree_totale_s"], "note": note}
            rows.append(row)
            verdict = ("refus" if body["refus"] else "réponse") if note is None or note["hors_corpus"] else \
                ("JUSTE+SRC" if note["juste_et_sourcee"] else "juste" if note["juste"] else
                 "partielle" if note["partielle"] else "fausse") + (" FAUX REFUS" if note["faux_refus"] else "")
            print(f"  {qid} reformulation={'oui' if switch else 'non'}: {verdict:18} {body['duree_totale_s']:5.1f} s "
                  f"forme={row['forme_respectee']} items cités={row['elements_de_liste_cites']}", flush=True)
    return rows


def summary_ask(rows: list[dict]) -> dict:
    out = {}
    for switch in (False, True):
        mine = [r for r in rows if r["reformulation"] is switch]
        graded = [r for r in mine if r["note"] and not r["note"]["hors_corpus"]]
        out["avec" if switch else "sans"] = {
            "n": len(mine), "juste_et_sourcee": sum(r["note"]["juste_et_sourcee"] for r in graded),
            "juste": sum(r["note"]["juste"] for r in graded), "n_notees": len(graded),
            "refus": [r["id"] for r in mine if r["refus"]],
            "hors_corpus_refuses": all(r["refus"] for r in mine if r["origine"] == "Q11"),
            "sans_citation": sum(r["sans_citation"] for r in mine),
            "duree_totale_moyenne_s": round(sum(r["duree_totale_s"] for r in mine) / len(mine), 1),
        }
    with_form = [r for r in rows if r["reformulation"] and r["forme_respectee"] is not None]
    out["avec"]["forme_respectee"] = f"{sum(r['forme_respectee'] for r in with_form)}/{len(with_form)}"
    times = [r["duree_reformulation_s"] for r in rows if r["reformulation"]]
    out["surcout_moyen_s"] = round(out["avec"]["duree_totale_moyenne_s"] - out["sans"]["duree_totale_moyenne_s"], 1)
    out["duree_reformulation_moyenne_s"] = round(sum(times) / len(times), 2)
    return out


def part_small_model(name: str, services, all_q, noisy, questions) -> dict:
    """The same reformulation with a small model + the cost of two models on CPU."""
    small = LLMClient(model=name)
    t = time.perf_counter()
    small.chat([{"role": "user", "content": "Réponds seulement : OK."}])
    load_s = round(time.perf_counter() - t, 1)
    print(f"== {name} chargé en {load_s} s", flush=True)
    pipe = RAGPipeline(services.store, services.embedder, services.llm, reformulator=small)
    refs = reformulate_all(pipe, all_q + noisy + [DIAGNOSTIC])
    memory = {"api_ps": ollama_ps(), "processus": llama_memory_gb()}
    search = part_search(pipe, all_q, noisy, refs)
    # Two models one after the other: small model (reformulation), then gemma4:e4b (answer).
    swap = []
    for qid in SWAP_IDS:
        res = pipe.answer(questions[qid]["question"], reformulate=True)
        swap.append({"id": qid, "duree_reformulation_s": res["reformulation"]["duree_s"],
                     "duree_llm_s": res["duree_llm_s"], "duree_chargement_s": res["duree_chargement_s"],
                     "duree_totale_s": res["duree_totale_s"], "repli": res["reformulation"]["repli"]})
        print(f"  {qid} {name} + gemma : {res['duree_totale_s']} s (reformulation {res['reformulation']['duree_s']} s, "
              f"chargement {res['duree_chargement_s']} s)", flush=True)
    memory["apres_les_deux"] = {"api_ps": ollama_ps(), "processus": llama_memory_gb()}
    return {"modele": name, "chargement_s": load_s, "reformulations": refs, "resume": summary_reformulation(refs),
            "recherche": search, "deux_modeles": swap, "memoire": memory}


def write_markdown(data: dict, questions: dict) -> None:
    L = ["# Reformulation de la question — résultats",
         f"*Généré par `scripts/compare_reformulation.py` le {data['date']}. LLM : {data['modele']}. "
         "Questions : `questions.json` et `questions_bruitees.json` seulement.*\n",
         "## 1. Reformulations\n", "| Id | Question | Recherche | Consigne | s | Repli |", "|---|---|---|---|---|---|"]
    esc = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
    for qid, r in data["reformulations"].items():
        L.append(f"| {qid} | {esc(r['question_origine'])} | {esc(r['recherche'])} | {esc(r['consigne'])} | "
                 f"{r['duree_s']} | {esc(r['repli'])} |")
    L += ["\n## 2. Recherche : hit@K sans / avec reformulation\n", "| Questions | Mode | hit@1 | hit@3 | hit@5 | MRR |",
          "|---|---|---|---|---|---|"]
    for name, modes in data["recherche"].items():
        for mode, res in modes.items():
            g = res["global"]
            L.append(f"| {name} (n = {g['n']}) | {mode} | {g['hit@1']} | {g['hit@3']} | {g['hit@5']} | {g['mrr']} |")
    s = data["resume_reformulation"]
    L += [f"\nReformulations utilisées : {s['utilisees']}/{s['n']} ; replis : {s['replis'] or 'aucun'} ; "
          f"temps moyen {s['duree_moyenne_s']} s (max {s['duree_max_s']} s).\n"]
    if data.get("resume_ask"):
        a = data["resume_ask"]
        L += ["## Résumé des réponses complètes (POST /ask)\n", "| Mode | Justes et sourcées | Refus | Temps moyen |",
              "|---|---|---|---|"]
        for mode in ("sans", "avec"):
            m = a[mode]
            L.append(f"| {mode} reformulation | {m['juste_et_sourcee']}/{m['n_notees']} | {', '.join(m['refus'])} | "
                     f"{m['duree_totale_moyenne_s']} s |")
        L.append(f"\nForme demandée respectée (avec) : {a['avec']['forme_respectee']} ; surcoût moyen "
                 f"{a['surcout_moyen_s']} s par question (reformulation seule : {a['duree_reformulation_moyenne_s']} s).\n")
    if data.get("petit_modele"):
        p = data["petit_modele"]
        ps = p["resume"]
        L += [f"## Petit modèle comparé : {p['modele']}\n",
              f"Reformulations utilisées : {ps['utilisees']}/{ps['n']} ; replis : {ps['replis']} ; temps moyen "
              f"{ps['duree_moyenne_s']} s ; chargement {p['chargement_s']} s.\n",
              "| Questions | Mode | hit@1 | hit@3 | hit@5 | MRR |", "|---|---|---|---|---|---|"]
        for name, modes in p["recherche"].items():
            g = modes["avec_reformulation"]["global"]
            L.append(f"| {name} | avec {p['modele']} | {g['hit@1']} | {g['hit@3']} | {g['hit@5']} | {g['mrr']} |")
        L += ["", "| Id | Recherche | Consigne | Repli |", "|---|---|---|---|"]
        for qid, r in p["reformulations"].items():
            L.append(f"| {qid} | {esc(r['recherche'])} | {esc(r['consigne'])} | {esc(r['repli'])} |")
        procs = [f"{x.get('ProcessName')} {x.get('go')} Go" for x in p["memoire"]["processus"] if "go" in x]
        L.append(f"\nMémoire des processus (deux modèles chargés) : {', '.join(procs)}.")
        L.append("Deux modèles l'un après l'autre : " + " ; ".join(
            f"{x['id']} {x['duree_totale_s']} s (reformulation {x['duree_reformulation_s']} s, chargement "
            f"{x['duree_chargement_s']} s)" for x in p["deux_modeles"]) + "\n")
    if data.get("ask"):
        L += ["\n## 3. Réponses complètes (POST /ask)\n"]
        for r in data["ask"]:
            n = r["note"]
            verdict = "" if n is None else (" — refus attendu : " + ("oui" if n["obeit"] else "**NON**")) \
                if n["hors_corpus"] else f" — {'juste' if n['juste'] else 'partielle' if n['partielle'] else 'fausse'} " \
                f"({n['elements']}), source citée {'juste' if n['source_citee_juste'] else 'fausse/absente'}"
            head = f"### {r['id']} — reformulation {'oui' if r['reformulation'] else 'non'}{verdict}"
            L += [head, f"*Question :* {r['question']}  "]
            if r["reformulation"]:
                L.append(f"*Recherche :* {r['recherche']} · *Consigne :* {r['consigne'] or '(aucune)'} · "
                         f"*forme respectée :* {r['forme_respectee']} · *éléments de liste cités :* "
                         f"{r['elements_de_liste_cites']}  ")
            L += [f"*Temps :* {r['duree_totale_s']} s (reformulation {r['duree_reformulation_s']} s)\n",
                  "> " + r["reponse"].replace("\n", "\n> "), "", "Sources : " + " ; ".join(r["sources"]), ""]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sans-ask", action="store_true", help="pas de réponses complètes (parties 1, 2, 4)")
    parser.add_argument("--petit-modele", help="mesurer aussi la reformulation avec ce modèle (ex. llama3.2:1b)")
    parser.add_argument("--notes-seulement", action="store_true",
                        help="sans LLM : recalculer forme respectée et résumés, réécrire les deux fichiers")
    args = parser.parse_args()

    if args.notes_seulement:
        data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        for r in data.get("ask", []):
            r["forme_respectee"] = form_respected(r["reponse"], r["consigne"] or "", r["refus"])
            r["elements_de_liste_cites"] = items_cited(r["reponse"])
        if data.get("ask"):
            data["resume_ask"] = summary_ask(data["ask"])
            print(json.dumps(data["resume_ask"], ensure_ascii=False, indent=1))
        OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        write_markdown(data, {})
        return 0

    from phishrag.api import Services

    services = Services()
    all_q = json.loads(path("questions").read_text(encoding="utf-8"))
    noisy = noisy_questions()
    questions = {q["id"]: q for q in all_q + noisy + [DIAGNOSTIC]}
    pipe = RAGPipeline(services.store, services.embedder, services.llm)
    start = time.perf_counter()
    print(f"== reformulation avec {services.llm.model} ({len(questions)} questions)", flush=True)
    services.llm.chat([{"role": "user", "content": "Réponds seulement : OK."}])  # load the model (not counted)
    refs = reformulate_all(pipe, all_q + noisy + [DIAGNOSTIC])
    data = {"date": date.today().isoformat(), "modele": services.llm.model, "prompt_reformulation": REFORMULATION_PROMPT,
            "reglages": get_config()["reformulation"], "reformulations": refs,
            "resume_reformulation": summary_reformulation(refs)}
    data["recherche"] = part_search(pipe, all_q, noisy, refs)
    if not args.sans_ask:
        data["ask"] = part_ask(services, questions)
        data["resume_ask"] = summary_ask(data["ask"])
        print(json.dumps(data["resume_ask"], ensure_ascii=False, indent=1))
    if args.petit_modele:
        data["petit_modele"] = part_small_model(args.petit_modele, services, all_q, noisy, questions)
    data["duree_calcul_min"] = round((time.perf_counter() - start) / 60, 1)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_markdown(data, questions)
    print(f"-> {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)} ({data['duree_calcul_min']} min)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

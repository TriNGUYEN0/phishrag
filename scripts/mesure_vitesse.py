"""Speed of the LLM (branch "vitesse", after the final test of Étape 8): measure, do not change the answers.

Usage:
    python scripts/mesure_vitesse.py                              # baseline + num_thread 6, 8, 12 + config.yaml with warm-up
    python scripts/mesure_vitesse.py --threads defaut 8 --sans-prechauffage

What it measures, for each setting, on 5 validation questions (Q01-Q05 by default, in this order):
    - Ollama's own timing fields: load_duration, prompt_eval_count / prompt_eval_duration,
      eval_count / eval_duration (read by LLMClient), and the whole LLM call;
    - whether each answer is IDENTICAL, word for word, to the answer of Étape 8
      (data/eval/resultats_etape8.json). A speed setting must not change the answers.
Every setting starts from the same state: the model is unloaded first (keep_alive 0), as in
scripts/evaluation_finale.py, and Q01-Q05 are asked in the same order as there.
The same objects as POST /ask are used (VectorStore of data/chroma/, Embedder, RAGPipeline); K, the
passages, the prompt and the model come from config.yaml and are not changed.
Output (versioned): data/audit/vitesse.json
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, llm_settings, path  # noqa: E402
from phishrag.embeddings import Embedder  # noqa: E402
from phishrag.evaluation import load_questions  # noqa: E402
from phishrag.rag import LLMClient, RAGPipeline  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

OUT = path("audit") / "vitesse.json"


class RecordingLLM(LLMClient):
    """LLMClient that keeps the raw timing of every call (the answer dict of RAGPipeline rounds them)."""

    calls: list

    def chat(self, messages, **kwargs):
        answer = super().chat(messages, **kwargs)
        self.calls.append(answer)
        return answer


def ollama_root() -> str:
    return llm_settings()["base_url"].rstrip("/").removesuffix("/v1")


def unload(model: str) -> None:
    import httpx

    httpx.post(f"{ollama_root()}/api/generate", json={"model": model, "keep_alive": 0}, timeout=60)
    time.sleep(2)   # let Ollama stop the runner before the next load


def run_setting(name: str, threads, warm: bool, keep_alive, questions, store, embedder, reference) -> dict:
    settings = llm_settings()
    settings["num_thread"] = threads
    settings["keep_alive"] = keep_alive
    llm = RecordingLLM(settings)
    llm.calls = []
    unload(llm.model)
    warm_s = round(llm.warm_up(), 2) if warm else None
    pipe = RAGPipeline(store, embedder, llm)
    rows = []
    for q in questions:
        res = pipe.answer(q.text)
        a = llm.calls[-1]
        rows.append({"id": q.id, "chargement_s": round(a.load_s or 0, 2), "tokens_prompt": a.prompt_tokens,
                     "lecture_prompt_s": round(a.prompt_s or 0, 2), "tokens_reponse": a.answer_tokens,
                     "ecriture_s": round(a.answer_s or 0, 2), "llm_total_s": round(a.total_s, 2),
                     "tokens_prompt_par_s": a.prompt_tokens_per_s, "tokens_par_s": a.tokens_per_s,
                     "identique_etape8": res["reponse"] == reference.get(q.id), "reponse": res["reponse"]})
        print(f"  {name:22} {q.id}: chargement {rows[-1]['chargement_s']:5.1f} s · prompt {a.prompt_tokens} tok "
              f"{rows[-1]['lecture_prompt_s']:5.1f} s · réponse {a.answer_tokens} tok {rows[-1]['ecriture_s']:5.1f} s · "
              f"total {a.total_s:5.1f} s · {'= étape 8' if rows[-1]['identique_etape8'] else '≠ étape 8'}", flush=True)
    mean = lambda key: round(statistics.mean(r[key] for r in rows if r[key] is not None), 2)
    return {"nom": name, "num_thread": threads, "prechauffage": warm, "prechauffage_s": warm_s,
            "keep_alive": keep_alive,
            "resume": {"chargement_1re_question_s": rows[0]["chargement_s"], "llm_total_moyen_s": mean("llm_total_s"),
                       "llm_total_sans_1re_s": round(statistics.mean(r["llm_total_s"] for r in rows[1:]), 2),
                       "tokens_prompt_par_s": mean("tokens_prompt_par_s"), "tokens_par_s": mean("tokens_par_s"),
                       "identiques_etape8": f"{sum(r['identique_etape8'] for r in rows)}/{len(rows)}"},
            "questions": rows}


def main() -> int:
    import httpx

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--threads", nargs="*", default=["defaut", "6", "8", "12"],
                        help="valeurs de num_thread à essayer (« defaut » = choix d'Ollama)")
    parser.add_argument("--questions", nargs="*", default=["Q01", "Q02", "Q03", "Q04", "Q05"])
    parser.add_argument("--sans-prechauffage", action="store_true", help="ne pas mesurer le préchauffage")
    args = parser.parse_args()

    version = httpx.get(f"{ollama_root()}/api/version", timeout=5).json()["version"]
    by_id = {q.id: q for q in load_questions()}
    questions = [by_id[i] for i in args.questions]
    reference = {r["id"]: r["reponse"] for r in json.loads(
        (path("questions").parent / "resultats_etape8.json").read_text(encoding="utf-8"))["reponses"]}
    store = VectorStore()
    embedder = Embedder(get_config()["embeddings"]["model"], cache=False)
    embedder.embed_queries(["chargement du modèle"])   # the embedding model is not what we measure
    print(f"Ollama {version} · {llm_settings()['model']} · questions {', '.join(args.questions)}")

    settings = []
    for t in args.threads:
        threads = None if t == "defaut" else int(t)
        settings.append(run_setting(f"num_thread {t}", threads, False, None, questions, store, embedder, reference))
    if not args.sans_prechauffage:   # the setting kept in config.yaml (num_thread, keep_alive) + warm-up
        kept = llm_settings()
        settings.append(run_setting(f"config.yaml (num_thread {kept['num_thread'] or 'defaut'}) + préchauffage",
                                    kept["num_thread"], True, kept["keep_alive"] or "1h",
                                    questions, store, embedder, reference))
    data = {"date": datetime.now().isoformat(timespec="minutes"), "version_ollama": version,
            "modele": llm_settings()["model"], "processeur": platform.processor(),
            "remarque": "mesures faites après le test final de l'étape 8 ; K, passages, prompt et modèle inchangés",
            "reglages": settings}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("\nRéglage                          1re question (charg.)  LLM moyen  sans 1re  prompt tok/s  écriture tok/s  = étape 8")
    for s in settings:
        r = s["resume"]
        print(f"{s['nom']:32} {r['chargement_1re_question_s']:8.1f} s {r['llm_total_moyen_s']:12.1f} s "
              f"{r['llm_total_sans_1re_s']:8.1f} s {r['tokens_prompt_par_s']:10.1f} {r['tokens_par_s']:14.2f}   "
              f"{r['identiques_etape8']}")
    print(f"-> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

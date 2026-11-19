"""Étape 6 — Try the interface on real questions, without a browser (Streamlit AppTest).

The API must run (python scripts/serve.py) with Ollama. For each question, the script runs
app/streamlit_app.py as Streamlit does, types the question in the chat box, and keeps what the page
shows: answer, warnings, time, the label of each source box, errors. It also checks that the answer
is the same as in the 2nd round of Étape 5 (same LLM, seed 42): the interface must change nothing.
The case "API stopped" is always tried (a port where nothing listens).

Output: data/audit/essais_interface.json (in Git).

Usage:
    python scripts/check_front.py                          # Q10, Q08, Q11 + API stopped
    python scripts/check_front.py --questions Q01 Q11
    python scripts/check_front.py --cas repetee --ajouter  # same questions again (Ollama's prompt cache)
    python scripts/check_front.py --api http://127.0.0.1:8001 --cas llm_arrete --questions Q10 --ajouter
        # adds one case to the file (e.g. a second API whose LLM server is stopped)
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402

APP = ROOT / "app" / "streamlit_app.py"
OUT = path("audit") / "essais_interface.json"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def round2_answers() -> dict[str, str]:
    """Answers of the LLM chosen at Étape 5 (2nd round), to compare with what the interface shows."""
    res = json.loads((path("questions").parent / "resultats_rag_tour2.json").read_text(encoding="utf-8"))
    llm = get_config()["llm"]["providers"]["ollama"]["model"]
    return {r["id"]: r["reponse"] for r in res["reponses"] if r["llm"] == llm and r["contexte_elargi"]}


def try_question(api: str, question: str) -> dict:
    """Run the interface, ask one question, return what is displayed."""
    from streamlit.testing.v1 import AppTest

    os.environ["PHISHRAG_API_URL"] = api
    at = AppTest.from_file(str(APP), default_timeout=900)
    at.run()
    sidebar = [e.value for e in at.sidebar.success] + [e.value for e in at.sidebar.error] + \
              [e.value for e in at.sidebar.warning]
    start = time.perf_counter()
    at.chat_input[0].set_value(question).run()
    seconds = time.perf_counter() - start
    answer = at.session_state["tours"][-1].get("reponse") or {}
    return {
        "barre_laterale": sidebar,
        "duree_affichage_s": round(seconds, 2),
        # Times of the LLM: loading of the model, reading of the prompt (tokens/s), writing of the answer.
        # Ollama keeps the prompt it has just read: the same question asked again is much faster.
        **{k: answer.get(k) for k in ("duree_llm_s", "duree_chargement_s", "tokens_prompt",
                                      "tokens_prompt_par_s", "tokens_reponse", "tokens_par_s")},
        "reponse_api": answer.get("reponse"),
        "refus": answer.get("refus"),
        "citations": answer.get("citations"),
        "messages_info": [e.value for e in at.main.info],
        "avertissements": [e.value for e in at.main.warning],
        "erreurs": [e.value for e in at.main.error],
        "legendes": [c.value for c in at.main.caption],
        "boites_sources": [e.label for e in at.expander],
        "exception": [str(e.value) for e in at.exception],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cfg = get_config()
    parser.add_argument("--api", default=f"http://{cfg['api']['host']}:{cfg['api']['port']}")
    parser.add_argument("--questions", nargs="*", default=["Q10", "Q08", "Q11"])
    parser.add_argument("--cas", default="normal",
                        help="nom du cas : normal, repetee (mêmes questions une 2e fois), llm_arrete...")
    parser.add_argument("--ajouter", action="store_true", help="ajouter au fichier au lieu de le remplacer")
    args = parser.parse_args()

    questions = {q["id"]: q["question"] for q in
                 json.loads(path("questions").read_text(encoding="utf-8"))}
    before = round2_answers()
    trials = []
    for qid in args.questions:
        print(f"{args.cas} {qid} ...", flush=True)
        r = {"cas": args.cas, "id": qid, "question": questions[qid], **try_question(args.api, questions[qid])}
        if args.cas in ("normal", "repetee"):
            r["identique_tour2"] = r["reponse_api"] == before.get(qid)
        print(f"  {r['duree_affichage_s']} s, refus={r['refus']}, {len(r['boites_sources'])} sources, "
              f"erreurs={r['erreurs']}", flush=True)
        trials.append(r)
    if not args.ajouter:  # the case "API stopped" needs no server: a port where nothing listens
        dead = f"http://127.0.0.1:{free_port()}"
        r = {"cas": "api_arretee", "id": "Q10", "question": questions["Q10"], **try_question(dead, questions["Q10"])}
        print(f"api_arretee: {r['erreurs']}", flush=True)
        trials.append(r)

    data = {"date": datetime.now().isoformat(timespec="seconds"), "api": args.api,
            "modele_llm": cfg["llm"]["providers"]["ollama"]["model"], "essais": []}
    if args.ajouter and OUT.exists():
        data = json.loads(OUT.read_text(encoding="utf-8"))
        data["essais"] = [e for e in data["essais"] if (e["cas"], e["id"]) not in {(t["cas"], t["id"]) for t in trials}]
    data["essais"] += trials
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"-> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

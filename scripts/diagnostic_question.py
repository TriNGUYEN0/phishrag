"""Diagnosis of a question answered « Je ne sais pas »: is it the SEARCH or the LLM / prompt?

Usage (Ollama started, base data/chroma/ built):
    python scripts/diagnostic_question.py
    python scripts/diagnostic_question.py --bruitee "..." --propre "..."

Method (2 x 2, written on 25/11 for the question of the reformulation step):
    search  : the noisy question and the clean question each give their top-5 passages;
    LLM     : each set of passages is given to the LLM with the noisy question, then with the clean one.
If the noisy question refuses with ITS passages but answers with the passages of the clean question,
the search is part of the problem; if, with the SAME passages, the clean question gets an answer and
the noisy one does not, the LLM / prompt is part of the problem. Both can be true.
Output (versioned): data/audit/diagnostic_reformulation.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.embeddings import Embedder  # noqa: E402
from phishrag.rag import LLMClient, RAGPipeline, build_messages, cited_numbers, is_refusal  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

NOISY = "liste moi les conisgnes pour détecter un phishing, je veux la réponse est sous forme liste -"
CLEAN = "consignes pour détecter un phishing"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bruitee", default=NOISY)
    parser.add_argument("--propre", default=CLEAN, help="la même demande, écrite à la main sans bruit")
    args = parser.parse_args()
    store = VectorStore()
    llm = LLMClient()
    pipe = RAGPipeline(store, Embedder(get_config()["embeddings"]["model"], cache=False), llm)
    res = {"date": date.today().isoformat(), "modele_llm": llm.model, "question_bruitee": args.bruitee,
           "question_propre": args.propre, "base": store.info()}
    hits = {}
    for name, q in (("bruitee", args.bruitee), ("propre", args.propre)):
        hits[name] = pipe.retrieve(q)
        res[f"recherche_{name}"] = [{"rang": h.rang, "score": round(h.score, 3), "source": h.source,
                                      "localisation": h.localisation, "texte": h.texte[:300]} for h in hits[name]]
        print(f"\n== top 5 de la question {name}")
        for h in hits[name]:
            print(f"  {h.rang} {h.score:.3f} {h.source} {h.localisation} | {h.texte[:100]!r}")
    llm.chat([{"role": "user", "content": "Réponds seulement : OK."}])  # load the model (time not counted)
    for passages in ("bruitee", "propre"):
        for asked, q in (("bruitee", args.bruitee), ("propre", args.propre)):
            t = time.perf_counter()
            a = llm.chat(build_messages(q, hits[passages]))
            key = f"passages_{passages}__question_llm_{asked}"
            res[key] = {"reponse": a.text, "refus": is_refusal(a.text), "citations": cited_numbers(a.text),
                        "duree_s": round(time.perf_counter() - t, 1)}
            print(f"\n== {key} : refus={res[key]['refus']}\n{a.text}")
    out = path("audit") / "diagnostic_reformulation.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

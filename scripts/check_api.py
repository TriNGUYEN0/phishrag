"""Étape 4 — Check the running API with the validation questions (whole chain through HTTP).

Usage:
    python scripts/serve.py          # in another terminal
    python scripts/check_api.py      # POST /index if the base is empty, then POST /search per question

Sends every question of data/eval/questions.json to POST /search (k = 5), exactly as the
front-end will do, and computes hit@1 / hit@3 / hit@5 / MRR with the same code as Étape 3.
Expected: the same scores as scripts/chunk_embed.py (same model, same passages; Chroma's
approximate search may only change the order of near ties).
Output: data/audit/api_recherche.json (versioned): scores, time of each search, top 5 per question.
Only data/eval/questions.json is used (never the final test questions, see CLAUDE.md).
"""
from __future__ import annotations

import json
import statistics
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.evaluation import evaluate, load_questions  # noqa: E402

K = 5


def main() -> int:
    import httpx

    cfg = get_config()["api"]
    client = httpx.Client(base_url=f"http://{cfg['host']}:{cfg['port']}", timeout=300)
    try:
        stats = client.get("/stats").json()
    except httpx.ConnectError:
        print("API injoignable : lancer d'abord  python scripts/serve.py")
        return 1
    if not stats["indexee"]:
        print("Base vide -> POST /index :", client.post("/index").json())
        stats = client.get("/stats").json()
    print(f"Base : {stats['nb_passages']} passages, {stats['nb_documents']} documents, modèle {stats['modele']}")

    questions = load_questions()
    ranked, times = [], []
    for q in questions:
        body = client.post("/search", json={"question": q.text, "k": K}).json()
        times.append(body["duree_ms"])
        # evaluate() only needs source, page, section, format and location of each passage
        ranked.append([SimpleNamespace(source=p["source"], page=p["page"], section=p["section"],
                                       format=p["format"], location=p["localisation"]) for p in body["resultats"]])
    res = evaluate(questions, ranked)
    g = res["global"]
    print(f"Via l'API ({len(questions)} questions) : hit@1 {g['hit@1']}  hit@3 {g['hit@3']}  hit@5 {g['hit@5']}  "
          f"MRR {g['mrr']} ; temps d'une recherche (serveur) : médiane {statistics.median(times):.0f} ms, "
          f"max {max(times):.0f} ms")
    for r in res["questions"]:
        print(f"  {r['id']} rang du bon passage : {r['rang'] or '> 5'}")
    out = path("audit") / "api_recherche.json"
    out.write_text(json.dumps({
        "date": date.today().isoformat(), "k": K, "base": stats,
        "temps_recherche_ms": {"mediane": statistics.median(times), "max": max(times)},
        "resultats": res,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Étape 3 — Build the chosen configuration and save it for Étape 4.

Usage:
    python scripts/chunk_embed.py              # configuration of config.yaml (chosen with boucle_k.py)
    python scripts/chunk_embed.py --exemples 5 # number of random passages printed (default 5)

Name of the course example ("chunk_embed.py"). Reads config.yaml:
    chunking.strategy / chunking.chunk_size (overlap = chunking.overlap_ratio x size)
    embeddings.model
Writes data/chunks/ (outside Git, rebuilt by this script):
    chunks.jsonl     one passage per line: id, source, format, page, section, titre, texte, langue
    embeddings.npy   one normalised vector per passage (same order)
    meta.json        model, dimension, strategy, size, overlap, number of passages, date
Then checks hit@K on the 10 questions again and prints random passages for a manual reading
(course sheet: "affichez 5 passages au hasard et relisez-les").
"""
from __future__ import annotations

import argparse
import random
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.chunking import chunk_corpus, load_clean_corpus, overlap_for  # noqa: E402
from phishrag.config import get_config, path  # noqa: E402
from phishrag.embeddings import Embedder, save_index, search  # noqa: E402
from phishrag.evaluation import evaluate, load_questions  # noqa: E402

SEED = 42  # fixed: the same 5 passages are shown at every run (reproducible reading)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--exemples", type=int, default=5)
    args = parser.parse_args()

    cfg = get_config()
    strategy, size = cfg["chunking"]["strategy"], cfg["chunking"]["chunk_size"]
    model = cfg["embeddings"]["model"]
    start = time.perf_counter()
    chunks = chunk_corpus(load_clean_corpus(), strategy, size)
    embedder = Embedder(model)
    vectors = embedder.embed_passages([c.to_embed for c in chunks])
    save_index(path("chunks"), chunks, vectors, {
        "modele": model, "strategie": strategy, "taille": size, "chevauchement": overlap_for(size),
        "texte_vectorise": "titre : texte", "prefixe_passage": embedder.passage_prefix,
        "prefixe_question": embedder.query_prefix, "date": date.today().isoformat(),
    })
    print(f"{len(chunks)} passages ({strategy}, {size} caractères, chevauchement {overlap_for(size)}) "
          f"vectorisés avec {model} -> {path('chunks').relative_to(ROOT)} ({time.perf_counter() - start:.0f} s)")

    questions = load_questions()
    top = search(embedder.embed_queries([q.text for q in questions]), vectors, 5)
    res = evaluate(questions, [[chunks[i] for i in row] for row in top])
    g = res["global"]
    print(f"Contrôle : hit@1 {g['hit@1']}  hit@3 {g['hit@3']}  hit@5 {g['hit@5']}  MRR {g['mrr']}")
    for r in res["questions"]:
        print(f"  {r['id']} ({r['groupe']}) rang du bon passage : {r['rang'] or '> 5'} ; "
              f"passages RFC dans le top 5 : {r['rfc_dans_top5']}")

    print(f"\n{args.exemples} passages au hasard (graine {SEED}) — à relire : chacun a-t-il un sens complet ?")
    for c in random.Random(SEED).sample(chunks, args.exemples):
        print(f"\n--- {c.id}  [{c.source}, {c.location}]  titre : {c.titre or '(aucun)'}  ({len(c.texte)} car.)")
        print(c.texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())

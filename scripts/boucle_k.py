"""Étape 3 — Compare chunking strategies x sizes x embedding models with hit@K (K = 1, 3, 5).

Usage:
    python scripts/boucle_k.py                     # 3 strategies x 3 sizes x the models of config.yaml
    python scripts/boucle_k.py --models MiniLM-L12 # only some models (short names)

Name of the course example ("boucle_k.py"). For each configuration:
    data/clean -> chunks (phishrag.chunking) -> vectors (phishrag.embeddings, with a disk cache)
    -> every question of data/eval/questions.json is searched (cosine similarity, top 5)
    -> hit@1, hit@3, hit@5, MRR, split French documents / English RFCs, number of RFC passages in
    the top 5 of French questions, share of passages longer than the token limit of the model.
Output: data/eval/resultats_boucle_k.json (versioned) + a table in the console.

Models: config.yaml, embeddings.candidates. bge-m3 was compared in the first run
(data/eval/resultats_boucle_k_v1.json) and then left out: slowest, lowest hit@5, most RFC passages.

The choice follows phishrag.evaluation.rank_configurations: the rule fixed BEFORE the first results
(hit@5 first: the RAG of Étape 5 gives 5 passages to the LLM), plus the tie rule added on 12/11
(a hit@5 gap of at most one question is a tie). The winner of the strict rule is also written.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.chunking import chunk_corpus, load_clean_corpus, overlap_for  # noqa: E402
from phishrag.config import get_config, path  # noqa: E402
from phishrag.embeddings import Embedder, search, short_name  # noqa: E402
from phishrag.evaluation import (SELECTION_RULE, TIE_RULE, config_grid, evaluate,  # noqa: E402
                                 load_questions, rank_configurations)

KEYS = ("modele", "strategie", "taille", "chevauchement")


def truncated_share(embedder: Embedder, texts: list[str]) -> float:
    """Share of passages longer than the model's token limit: only their beginning is vectorised.

    The count uses the model's own tokenizer, with the special tokens and the e5 prefix,
    exactly as sentence-transformers cuts the input.
    """
    limit = embedder.model.max_seq_length
    lengths = embedder.model.tokenizer([embedder.passage_prefix + t for t in texts], add_special_tokens=True,
                                       truncation=False)["input_ids"]
    return round(sum(len(ids) > limit for ids in lengths) / len(texts), 3)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="*", help="noms courts : MiniLM-L12 e5-base (défaut : config.yaml)")
    args = parser.parse_args()

    models = get_config()["embeddings"]["candidates"]
    if args.models:
        models = [m for m in models if short_name(m) in args.models]
    docs = load_clean_corpus()
    questions = load_questions()
    print(f"{len(questions)} questions ({sum(q.groupe == 'en' for q in questions)} sur des RFC anglaises)")
    grid = config_grid()
    chunk_sets = {}
    for strategy, size in grid:
        chunks = chunk_corpus(docs, strategy, size)
        chunk_sets[(strategy, size)] = chunks
        print(f"{strategy:12} {size}: {len(chunks)} passages, longueur moyenne "
              f"{statistics.mean(len(c.texte) for c in chunks):.0f} caractères", flush=True)

    results, timings = [], {}
    for model_name in models:
        name = short_name(model_name)
        embedder = Embedder(model_name)
        t0 = time.perf_counter()
        dim = embedder.dimension  # loads (and the first time downloads) the model
        load_s = time.perf_counter() - t0
        q_vectors = embedder.embed_queries([q.text for q in questions])
        encode_s, n_new = 0.0, 0
        for strategy, size in grid:
            chunks = chunk_sets[(strategy, size)]
            texts = [c.to_embed for c in chunks]
            before = len(embedder._load_cache())
            t1 = time.perf_counter()
            vectors = embedder.embed_passages(texts)
            elapsed = time.perf_counter() - t1
            n_new += len(embedder._load_cache()) - before
            encode_s += elapsed
            top = search(q_vectors, vectors, 5)
            res = evaluate(questions, [[chunks[i] for i in row] for row in top])
            g, fr, en = res["global"], res["fr"], res["en"]
            cut = truncated_share(embedder, texts)
            results.append({
                "modele": model_name, "modele_court": name, "dimension": dim,
                "strategie": strategy, "taille": size, "chevauchement": overlap_for(size),
                "nb_passages": len(chunks),
                "longueur_moyenne": round(statistics.mean(len(c.texte) for c in chunks)),
                "part_rfc": round(sum(c.format == "txt" for c in chunks) / len(chunks), 3),
                "part_tronques": cut, "limite_jetons": embedder.model.max_seq_length,
                "secondes_encodage": round(elapsed, 1), "resultats": res,
            })
            print(f"{name:10} {strategy:12} {size}: hit@1 {g['hit@1']:.2f} hit@3 {g['hit@3']:.2f} "
                  f"hit@5 {g['hit@5']:.2f} MRR {g['mrr']:.2f} | FR hit@5 {fr['hit@5']:.2f} "
                  f"EN hit@5 {en['hit@5']:.2f} | RFC/top5 FR {fr['rfc_dans_top5_moyen']:.2f} "
                  f"| tronqués {cut:.0%} ({elapsed:.0f} s)", flush=True)
        timings[name] = {"chargement_s": round(load_s, 1), "encodage_s": round(encode_s, 1),
                         "passages_encodes": n_new,
                         "passages_par_s": round(n_new / encode_s, 1) if encode_s and n_new else None}
        # The cost to report is the one of the FIRST computation (download + all vectors).
        # It is written once, next to the cache; later runs reuse it instead of overwriting it,
        # and say how many passages they had to compute this time.
        timing_file = embedder.cache_dir / "temps_premier_calcul.json"
        if timing_file.exists():
            timings[name] = {**json.loads(timing_file.read_text(encoding="utf-8")), "depuis_cache": True,
                             "passages_nouveaux_cette_fois": n_new, "encodage_cette_fois_s": round(encode_s, 1)}
        elif n_new:
            timing_file.write_text(json.dumps({**timings[name], "date": date.today().isoformat()}), encoding="utf-8")
        print(f"== {name}: chargement {load_s:.0f} s, encodage {encode_s:.0f} s ({n_new} nouveaux passages)",
              flush=True)

    ranked = rank_configurations(results, tolerance=1)
    strict = rank_configurations(results, tolerance=0)
    for i, r in enumerate(ranked, 1):
        r["rang_choix"] = i
    out = path("questions").parent / "resultats_boucle_k.json"
    out.write_text(json.dumps({
        "date": date.today().isoformat(), "nb_questions": len(questions),
        "regle_de_choix": SELECTION_RULE, "regle_egalite": TIE_RULE,
        "meilleure": {k: ranked[0][k] for k in KEYS},
        "meilleure_regle_stricte": {k: strict[0][k] for k in KEYS},
        "temps": timings, "configurations": results,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\n{SELECTION_RULE}\n{TIE_RULE}")
    print("Classement (5 premiers) :")
    for r in ranked[:5]:
        g = r["resultats"]["global"]
        print(f"  {r['modele_court']:10} {r['strategie']:12} {r['taille']}  hit@1 {g['hit@1']} hit@3 {g['hit@3']} "
              f"hit@5 {g['hit@5']} MRR {g['mrr']} RFC {r['resultats']['fr']['rfc_dans_top5_moyen']}")
    s = strict[0]
    print(f"Règle stricte seule : {s['modele_court']} {s['strategie']} {s['taille']}")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

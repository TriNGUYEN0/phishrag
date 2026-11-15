"""Étape 4 — Compare three ways to store and search the vectors: numpy, FAISS, Chroma.

Usage:
    python scripts/compare_vectorstores.py

The course sheet (Étape 4) asks to compare Chroma, FAISS, Qdrant and pgvector and to justify
the choice. Here the three bases that run inside Python are MEASURED on the same data
(data/chunks/ of Étape 3, 4 613 passages x 768 numbers) and the same 21 questions:
    numpy   exact search of Étape 3 (one matrix product): the reference
    FAISS   IndexFlatIP, exact search (vectors only: texts and metadata kept apart)
    Chroma  HNSW index, approximate search (vectors + texts + metadata, on disk)
Measures: time to build the index, size on disk, time of one search, agreement of the top 5
with the exact search, hit@1 / hit@3 / hit@5 / MRR on the 21 questions.
Qdrant and pgvector need a server (Docker / PostgreSQL): they are compared on paper only
(docs/CHOIX.md), and this is said in the output file.

Output: data/audit/comparaison_bases.json (versioned). Everything is built in a temporary
folder: data/chroma/ is not touched (it is built by POST /index).
"""
from __future__ import annotations

import json
import statistics
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.embeddings import Embedder, load_index, search as exact_search  # noqa: E402
from phishrag.evaluation import evaluate, load_questions  # noqa: E402
from phishrag.vectorstore import VectorStore  # noqa: E402

K = 5
N_PASSAGE_QUERIES = 200   # passages used as extra questions to measure the agreement with the exact search
SEED = 42
REPEAT = 5                # every search is timed 5 times (median), the first call is not counted


def folder_size_mb(p: Path) -> float:
    files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]
    return round(sum(f.stat().st_size for f in files) / 1e6, 1)


def timed_search(fn, queries: np.ndarray) -> tuple[list[list[int]], float]:
    """Run fn(one query vector) -> list of indices on every query; median time in ms."""
    fn(queries[0])  # warm-up (first call loads things in memory)
    results, times = [], []
    for q in queries:
        ts = []
        for _ in range(REPEAT):
            t = time.perf_counter()
            r = fn(q)
            ts.append(time.perf_counter() - t)
        results.append(r)
        times.append(statistics.median(ts))
    return results, round(1000 * statistics.median(times), 3)


def main() -> int:
    model = get_config()["embeddings"]["model"]
    chunks, vectors, meta = load_index(path("chunks"), model)
    id_to_index = {c.id: i for i, c in enumerate(chunks)}
    questions = load_questions()
    print(f"{len(chunks)} passages, {vectors.shape[1]} dimensions ; {len(questions)} questions ; modèle {model}")
    q_vectors = Embedder(model, cache=False).embed_queries([q.text for q in questions])
    rng = np.random.default_rng(SEED)
    p_queries = vectors[rng.choice(len(chunks), N_PASSAGE_QUERIES, replace=False)]
    all_queries = np.vstack([q_vectors, p_queries])
    reference = exact_search(all_queries, vectors, K)

    rows = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        chunks_file = path("chunks") / "chunks.jsonl"  # texts + metadata: needed by numpy and FAISS

        # 1. numpy (Étape 3): the vectors in one .npy file, exact search
        t = time.perf_counter()
        np.save(tmp / "vectors.npy", vectors)
        build_s = time.perf_counter() - t
        res, ms = timed_search(lambda q: list(exact_search(q[None, :], vectors, K)[0]), all_queries)
        rows.append(("numpy (étape 3)", "exacte", build_s, folder_size_mb(tmp / "vectors.npy")
                     + folder_size_mb(chunks_file), ms, res,
                     "non : textes et métadonnées dans chunks.jsonl, à relire soi-même", "non (bibliothèque)"))

        # 2. FAISS: IndexFlatIP = exact inner product (= cosine, the vectors are normalised)
        import faiss

        t = time.perf_counter()
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        faiss.write_index(index, str(tmp / "faiss.index"))
        build_s = time.perf_counter() - t
        res, ms = timed_search(lambda q: list(index.search(q[None, :].astype(np.float32), K)[1][0]), all_queries)
        rows.append((f"FAISS {faiss.__version__} (IndexFlatIP)", "exacte", build_s,
                     folder_size_mb(tmp / "faiss.index") + folder_size_mb(chunks_file), ms, res,
                     "non : seulement les vecteurs ; textes et métadonnées à gérer à côté", "non (bibliothèque)"))

        # 3. Chroma: HNSW graph (approximate), texts and metadata in the same base
        import chromadb

        store = VectorStore(tmp / "chroma", "comparaison")
        t = time.perf_counter()
        store.build(chunks, vectors, meta)
        build_s = time.perf_counter() - t
        res, ms = timed_search(lambda q: [id_to_index[h.id] for h in store.search(q, K, model)], all_queries)
        rows.append((f"Chroma {chromadb.__version__} (HNSW)", "approchée", build_s, folder_size_mb(tmp / "chroma"),
                     ms, res, "oui : vecteurs + textes + métadonnées dans la même base", "non (embarquée)"))

        out_rows = []
        for name, kind, build_s, size, ms, res, stores_text, server in rows:
            agree = sum(len(set(map(int, r)) & set(map(int, ref))) for r, ref in zip(res, reference))
            ev = evaluate(questions, [[chunks[i] for i in r] for r in res[:len(questions)]])
            g = ev["global"]
            out_rows.append({
                "base": name, "recherche": kind, "indexation_s": round(build_s, 2), "taille_disque_mo": round(size, 1),
                "recherche_ms_mediane": ms, "accord_top5_avec_exacte": round(agree / (K * len(all_queries)), 4),
                "hit@1": g["hit@1"], "hit@3": g["hit@3"], "hit@5": g["hit@5"], "mrr": g["mrr"],
                "stocke_textes_et_metadonnees": stores_text, "serveur_a_lancer": server,
            })
            print(f"{name:32} indexation {build_s:6.2f} s | disque {size:6.1f} Mo | recherche {ms:7.3f} ms | "
                  f"accord top 5 {out_rows[-1]['accord_top5_avec_exacte']:.1%} | hit@1 {g['hit@1']} hit@5 {g['hit@5']} "
                  f"MRR {g['mrr']}")

    out = path("audit") / "comparaison_bases.json"
    out.write_text(json.dumps({
        "date": date.today().isoformat(), "modele": model, "nb_passages": len(chunks),
        "dimension": int(vectors.shape[1]), "k": K, "nb_questions": len(questions),
        "requetes_pour_accord": f"{len(questions)} questions + {N_PASSAGE_QUERIES} passages tirés au hasard (graine {SEED})",
        "mesure_temps": f"médiane de {REPEAT} répétitions par requête, sans le temps de vectorisation de la question",
        "non_mesurees": {
            "Qdrant": "serveur dédié (Docker) ; filtrage riche sur les métadonnées ; non mesuré ici",
            "pgvector": "extension de PostgreSQL ; demande une base PostgreSQL ; non mesuré ici",
        },
        "bases": out_rows,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

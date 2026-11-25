"""Étape 3 — Vectorisation locale (sentence-transformers, CPU).

Models compared (all multilingual, all run on the local computer):
    - sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2  384 dims, light: starting point
    - intfloat/multilingual-e5-base   768 dims — REQUIRES prefixes "query: " (question)
                                      and "passage: " (passage), course sheet "Choisir ses modèles"
    - BAAI/bge-m3                     1024 dims, heavier, made for longer texts
Excluded: all-MiniLM-L6-v2 — built for English, the course sheet advises against it.

Vectors are normalised (length 1): the cosine similarity is then a simple dot product.
Changing the model means re-computing every vector: the model name is saved with
the vectors (data/chunks/meta.json) and checked when they are read again.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np

from phishrag.config import get_config, path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # Windows without developer mode
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

SHORT_NAMES = {
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2": "MiniLM-L12",
    "intfloat/multilingual-e5-base": "e5-base",
    "BAAI/bge-m3": "bge-m3",
}


def short_name(model: str) -> str:
    return SHORT_NAMES.get(model, model.split("/")[-1])


class Embedder:
    """One embedding model + its prefixes + a disk cache of the vectors already computed.

    The cache (data/chunks/cache/<model>/) avoids computing twice the same passage
    when the comparison is run again: the key is the SHA-1 of the exact text embedded.
    """

    def __init__(self, model_name: str, cache: bool = True):
        cfg = get_config()["embeddings"]
        self.model_name = model_name
        prefixes = cfg.get("prefixes", {}).get(model_name, {})
        self.query_prefix = prefixes.get("query", "")
        self.passage_prefix = prefixes.get("passage", "")
        self.batch_size = cfg.get("batch_size", 16)
        self.device = cfg.get("device", "cpu")
        self.max_seq_length = cfg.get("max_seq_length", 512)
        self.cache_dir = path("chunks") / "cache" / short_name(model_name) if cache else None
        self._model = None
        self.load_seconds = 0.0

    @property
    def model(self):
        """Loaded on first use (the first time, sentence-transformers downloads it)."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            start = time.perf_counter()
            # Local copy first: without local_files_only, the library asks huggingface.co at EVERY start
            # whether the model changed, and fails when there is no network (measured, Étape 7).
            # The download happens only if the model was never downloaded on this computer.
            try:
                self._model = SentenceTransformer(self.model_name, device=self.device, local_files_only=True)
            except OSError:
                self._model = SentenceTransformer(self.model_name, device=self.device)
            # MiniLM is limited to 128 tokens by construction; bge-m3 accepts 8 192 but our
            # passages are <= 800 characters (~250 tokens): 512 is enough and much faster.
            self._model.max_seq_length = min(self._model.max_seq_length or 512, self.max_seq_length)
            self.load_seconds = time.perf_counter() - start
        return self._model

    @property
    def dimension(self) -> int:
        return self.model.get_sentence_embedding_dimension()

    def _encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, batch_size=self.batch_size, normalize_embeddings=True,
                                 convert_to_numpy=True, show_progress_bar=False).astype(np.float32)

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        """One normalised vector per passage ("passage: " prefix for e5), with the disk cache."""
        texts = [self.passage_prefix + t for t in texts]
        if self.cache_dir is None:
            return self._encode(texts)
        keys = [hashlib.sha1(t.encode("utf-8")).hexdigest() for t in texts]
        store = self._load_cache()
        missing = sorted({k: t for k, t in zip(keys, texts) if k not in store}.items())
        if missing:
            vectors = self._encode([t for _, t in missing])
            store.update({k: v for (k, _), v in zip(missing, vectors)})
            self._save_cache(store)
        return np.stack([store[k] for k in keys]) if keys else np.zeros((0, self.dimension), np.float32)

    def embed_queries(self, questions: list[str]) -> np.ndarray:
        """Vectors of the questions ("query: " prefix for e5). Never cached: few and fast."""
        return self._encode([self.query_prefix + q for q in questions])

    # -- cache ------------------------------------------------------------ #
    def _cache_files(self) -> tuple[Path, Path]:
        return self.cache_dir / "keys.txt", self.cache_dir / "vectors.npy"

    def _load_cache(self) -> dict[str, np.ndarray]:
        keys_file, vec_file = self._cache_files()
        if not keys_file.exists():
            return {}
        keys = keys_file.read_text(encoding="utf-8").split()
        vectors = np.load(vec_file)
        return dict(zip(keys, vectors))

    def _save_cache(self, store: dict[str, np.ndarray]) -> None:
        keys_file, vec_file = self._cache_files()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        keys = list(store)
        np.save(vec_file, np.stack([store[k] for k in keys]))
        keys_file.write_text("\n".join(keys), encoding="utf-8")


def save_index(folder: Path, chunks: list, vectors: np.ndarray, meta: dict) -> None:
    """Save the chosen passages and their vectors for Étape 4 (data/chunks/).

    chunks.jsonl (one passage per line), embeddings.npy (same order), meta.json
    (model name, dimension, strategy, size...). The model name is saved so that a
    search with another model can be refused (trap named in the course sheet, Étape 4).
    """
    from phishrag.chunking import save_chunks

    if len(chunks) != vectors.shape[0]:
        raise ValueError("autant de vecteurs que de passages")
    folder.mkdir(parents=True, exist_ok=True)
    save_chunks(chunks, folder / "chunks.jsonl")
    np.save(folder / "embeddings.npy", vectors)
    (folder / "meta.json").write_text(json.dumps({**meta, "nb_passages": len(chunks),
                                                  "dimension": int(vectors.shape[1])},
                                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_index(folder: Path, model_name: str | None = None) -> tuple[list, np.ndarray, dict]:
    """Read data/chunks/ again. Raises an error if `model_name` is not the model used to index."""
    from phishrag.chunking import load_chunks

    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if model_name is not None and meta["modele"] != model_name:
        raise ValueError(f"index calculé avec {meta['modele']}, recherche demandée avec {model_name} : "
                         "il faut tout réindexer (scripts/chunk_embed.py)")
    return load_chunks(folder / "chunks.jsonl"), np.load(folder / "embeddings.npy"), meta


def search(query_vectors: np.ndarray, passage_vectors: np.ndarray, k: int) -> np.ndarray:
    """Indices of the k most similar passages for each question (cosine = dot product)."""
    scores = query_vectors @ passage_vectors.T
    k = min(k, passage_vectors.shape[0])
    top = np.argpartition(-scores, k - 1, axis=1)[:, :k]
    order = np.take_along_axis(scores, top, axis=1).argsort(axis=1)[:, ::-1]
    return np.take_along_axis(top, order, axis=1)

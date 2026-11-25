"""Étape 4 — Base vectorielle locale : Chroma (embedded, persistent, in data/chroma/).

Pipeline of the course example (Étape 4), step 1 "Stocker":
    data/chunks/ (Étape 3: chunks.jsonl + embeddings.npy + meta.json) -> one Chroma collection.

For each passage (course example + CLAUDE.md conventions):
    id        "<document>-<numéro>", e.g. "anssi_guide-interconnexion-internet_2020-12"
    embedding the vector computed at Étape 3 (multilingual-e5-base, 768 numbers)
    document  the text of the passage, given back to the user
    metadata  source, format, page (or section), titre, document label, langue

Why Chroma (compared with FAISS and Qdrant in docs/CHOIX.md and scripts/compare_vectorstores.py):
it is embedded (a pip install is enough, no server), it keeps the vectors AND the texts AND the
metadata in the same place, and it is persistent on disk. FAISS only stores vectors; Qdrant
needs a server (Docker) for its normal use.

Two traps of the course sheet, and how this module avoids them:
    1. "Deux modèles différents": the embedding model name is written in the metadata of the
       COLLECTION at indexing time. `search()` receives the name of the model that made the
       question vector and raises ModelMismatchError if it is not the same.
       We never give TEXT to Chroma: with a text query, Chroma silently downloads its own
       default model (all-MiniLM-L6-v2, the model the course sheet advises against in French).
       Chroma only receives vectors computed by phishrag.embeddings.
    2. "Métadonnées oubliées": source, format and page/section are written for every passage
       (a test checks it), so Étapes 5-6 can always cite the file and the page.

Chroma does not accept None in metadata: a passage without page has no "page" key, and
`Hit.page` gives None back. Same for "section".
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

from phishrag.config import get_config, path


class ModelMismatchError(RuntimeError):
    """The question vector was made with another model than the one used to index."""


class EmptyIndexError(RuntimeError):
    """No collection yet: POST /index (or VectorStore.build) must be run first."""


@dataclass
class Hit:
    """One search result: the passage, where it comes from, and its cosine similarity."""

    rang: int
    id: str
    score: float            # cosine similarity, 1 = same direction, 0 = unrelated
    texte: str
    source: str
    format: str
    page: int | None
    section: int | None
    titre: str
    document: str
    langue: str
    contexte: str = ""      # text given to the LLM when the context is widened (rag.expand_context)

    @property
    def localisation(self) -> str:
        """"page 34" or "section 3": what the user reads under the answer (Étape 6)."""
        if self.page is not None:
            return f"page {self.page}"
        return f"section {self.section}" if self.section is not None else ""

    def to_dict(self) -> dict:
        return {**asdict(self), "localisation": self.localisation}


def passage_metadata(chunk) -> dict:
    """Metadata stored with one passage (only str / int values: Chroma refuses None)."""
    meta = {"source": chunk.source, "format": chunk.format, "titre": chunk.titre or "",
            "document": chunk.document or "", "langue": chunk.langue or ""}
    if chunk.page is not None:
        meta["page"] = int(chunk.page)
    if chunk.section is not None:
        meta["section"] = int(chunk.section)
    return meta


class VectorStore:
    """The Chroma collection of PhishRAG: build it, describe it, search it.

    Only vectors go in and out: computing them is the job of phishrag.embeddings.Embedder.
    """

    def __init__(self, folder: Path | None = None, collection: str | None = None):
        cfg = get_config()["vectorstore"]
        self.folder = Path(folder) if folder else path("chroma")
        self.name = collection or cfg["collection"]
        self.batch_size = cfg.get("batch_size", 1000)
        if cfg.get("distance", "cosine") != "cosine":
            # score = 1 - distance is only true for the cosine distance (course: "similarité cosinus")
            raise ValueError("vectorstore.distance doit valoir « cosine »")
        self._client = None

    @property
    def client(self):
        """Opened on first use. Telemetry is turned off: the project must stay 100 % local."""
        if self._client is None:
            import chromadb
            from chromadb.config import Settings

            self.folder.mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(path=str(self.folder),
                                                     settings=Settings(anonymized_telemetry=False))
        return self._client

    def _collection(self):
        """The existing collection, or EmptyIndexError (never created silently)."""
        try:
            return self.client.get_collection(self.name, embedding_function=None)
        except Exception as exc:  # chromadb raises NotFoundError / ValueError depending on the version
            raise EmptyIndexError("la base est vide : lancer d'abord POST /index") from exc

    def exists(self) -> bool:
        try:
            self._collection()
            return True
        except EmptyIndexError:
            return False

    # -- step 1 of the course example: store ------------------------------ #
    def build(self, chunks: list, vectors: np.ndarray, info: dict) -> int:
        """Delete the collection, create it again and add every passage. Returns the number indexed.

        `info` comes from data/chunks/meta.json; "modele" is required (trap 1 above).
        Rebuilding from zero (and not adding to the old collection) is the advice of the
        course sheet: after any change of model or chunking, everything is indexed again.
        """
        if "modele" not in info:
            raise ValueError("le nom du modèle d'embedding est obligatoire (info['modele'])")
        if len(chunks) != vectors.shape[0]:
            raise ValueError("autant de vecteurs que de passages")
        ids = [c.id for c in chunks]
        if len(set(ids)) != len(ids):
            raise ValueError("deux passages ont le même id")
        try:
            self.client.delete_collection(self.name)
        except Exception:  # no collection yet: nothing to delete
            pass
        # Collection metadata: only simple values. "hnsw:space" = cosine distance (1 - cosine
        # similarity); our vectors are normalised, so the order is the same as the dot product of Étape 3.
        meta = {"hnsw:space": "cosine", "modele": info["modele"], "dimension": int(vectors.shape[1]),
                "date_indexation": datetime.now().isoformat(timespec="seconds")}
        for key in ("strategie", "taille", "chevauchement", "prefixe_question", "prefixe_passage"):
            if info.get(key) not in (None, ""):
                meta[key] = info[key]
        collection = self.client.create_collection(self.name, embedding_function=None, metadata=meta)
        for start in range(0, len(chunks), self.batch_size):
            part = chunks[start:start + self.batch_size]
            collection.add(ids=[c.id for c in part],
                           embeddings=vectors[start:start + len(part)].astype(np.float32).tolist(),
                           documents=[c.texte for c in part],
                           metadatas=[passage_metadata(c) for c in part])
        return collection.count()

    # -- description (GET /stats) ----------------------------------------- #
    def info(self) -> dict:
        """Metadata of the collection: model, dimension, chunking, date of indexing."""
        return {k: v for k, v in (self._collection().metadata or {}).items() if not k.startswith("hnsw:")}

    def stats(self) -> dict:
        """Number of passages and documents, split by format, plus the collection metadata."""
        collection = self._collection()
        metas = collection.get(include=["metadatas"])["metadatas"]
        docs_by_format: dict[str, set] = {}
        passages_by_format: dict[str, int] = {}
        for m in metas:
            docs_by_format.setdefault(m["format"], set()).add(m["source"])
            passages_by_format[m["format"]] = passages_by_format.get(m["format"], 0) + 1
        return {
            "nb_passages": collection.count(),
            "nb_documents": len({m["source"] for m in metas}),
            "passages_par_format": dict(sorted(passages_by_format.items())),
            "documents_par_format": {f: len(s) for f, s in sorted(docs_by_format.items())},
            **self.info(),
        }

    def all_passages(self, vectors: bool = False) -> dict:
        """Every passage of the base: ids, texts, metadata (and vectors if asked), for the analyses of Étape 7."""
        include = ["metadatas", "documents"] + (["embeddings"] if vectors else [])
        got = self._collection().get(include=include)
        out = {"ids": got["ids"], "textes": got["documents"], "metadatas": got["metadatas"]}
        if vectors:
            out["vecteurs"] = np.asarray(got["embeddings"], dtype=np.float32)
        return out

    # -- step 3 of the course example: query ------------------------------ #
    def check_model(self, model_name: str, dimension: int | None = None) -> None:
        """Raise ModelMismatchError if the question is not vectorised like the passages."""
        info = self.info()
        if info.get("modele") != model_name:
            raise ModelMismatchError(
                f"la base a été indexée avec « {info.get('modele')} », la question est vectorisée avec "
                f"« {model_name} » : les scores n'auraient aucun sens. Réindexer (POST /index) ou "
                "changer embeddings.model dans config.yaml.")
        if dimension is not None and info.get("dimension") not in (None, dimension):
            raise ModelMismatchError(f"dimension {dimension} ≠ dimension de la base {info.get('dimension')}")

    def search(self, query_vector: np.ndarray, k: int, model_name: str) -> list[Hit]:
        """The k passages closest to the question vector (cosine), best first.

        `model_name` = model that produced `query_vector`; checked against the collection.
        """
        query_vector = np.asarray(query_vector, dtype=np.float32).reshape(-1)
        self.check_model(model_name, int(query_vector.shape[0]))
        collection = self._collection()
        k = max(1, min(int(k), collection.count()))
        res = collection.query(query_embeddings=[query_vector.tolist()], n_results=k,
                               include=["documents", "metadatas", "distances"])
        hits = []
        for rank, (pid, text, meta, dist) in enumerate(zip(res["ids"][0], res["documents"][0],
                                                           res["metadatas"][0], res["distances"][0]), 1):
            hits.append(Hit(rang=rank, id=pid, score=round(1.0 - float(dist), 4), texte=text,
                            source=meta["source"], format=meta["format"], page=meta.get("page"),
                            section=meta.get("section"), titre=meta.get("titre", ""),
                            document=meta.get("document", ""), langue=meta.get("langue", "")))
        return hits

    def neighbours(self, hits: list[Hit], window: int = 1) -> dict[str, tuple[list[str], list[str]]]:
        """For each hit: (texts before, texts after), in reading order = its `window` neighbours
        on each side, on the SAME page / section.

        Passage ids are "<document>-<number>" with numbers that follow the reading order of the
        document (chunking.chunk_document), so the neighbours of "doc-12" are "doc-11" and "doc-13".
        A neighbour on another page or section is not used: the citation [n] would become wrong.
        """
        wanted: dict[str, list[tuple[str, int]]] = {}
        for h in hits:
            stem, _, num = h.id.rpartition("-")
            if not num.isdigit():
                continue
            wanted[h.id] = [(f"{stem}-{int(num) + d}", d) for d in range(-window, window + 1)
                            if d != 0 and int(num) + d >= 0]
        ids = sorted({i for pairs in wanted.values() for i, _ in pairs})
        if not ids:
            return {}
        got = self._collection().get(ids=ids, include=["documents", "metadatas"])
        found = {pid: (text, meta) for pid, text, meta in zip(got["ids"], got["documents"], got["metadatas"])}
        out = {}
        for h in hits:
            before, after = [], []
            for pid, d in wanted.get(h.id, []):
                if pid not in found:
                    continue
                text, meta = found[pid]
                if (meta["source"], meta.get("page"), meta.get("section")) != (h.source, h.page, h.section):
                    continue
                (before if d < 0 else after).append((d, text))
            out[h.id] = ([t for _, t in sorted(before)], [t for _, t in sorted(after)])  # reading order
        return out


def index_from_chunks(store: VectorStore | None = None, chunks_dir: Path | None = None,
                      model_name: str | None = None) -> dict:
    """POST /index: read data/chunks/ (Étape 3) and store it in Chroma. Returns a small report.

    The vectors are NOT computed again: they come from scripts/chunk_embed.py. load_index()
    refuses files made with another model than embeddings.model of config.yaml.
    """
    from phishrag.embeddings import load_index

    store = store or VectorStore()
    model_name = model_name or get_config()["embeddings"]["model"]
    start = time.perf_counter()
    chunks, vectors, meta = load_index(chunks_dir or path("chunks"), model_name)
    n = store.build(chunks, vectors, meta)
    return {"nb_passages_indexes": n, "nb_documents": len({c.source for c in chunks}),
            "modele": meta["modele"], "dimension": int(vectors.shape[1]),
            "duree_s": round(time.perf_counter() - start, 1)}

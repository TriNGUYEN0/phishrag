"""Étape 6 — HTTP client of the PhishRAG API, used by the Streamlit front-end.

The front-end never imports the RAG code (rag.py, vectorstore.py, embeddings.py...): it only sends
HTTP requests to the API, which must run in another terminal (python scripts/serve.py).
Why: the course asks for a front-end that calls the REST API; the heavy models (embedding, LLM)
then stay in one process, and the interface starts in 2 seconds.

Every failure becomes an ApiError with a short title and a piece of advice in French,
because the user of the chat must know what to do (start the API, start Ollama, index the base...).
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass

import requests


@dataclass
class ApiError(Exception):
    """A failure that the interface shows as it is: what happened, and what to do."""

    titre: str
    conseil: str
    detail: str = ""
    statut: int | None = None   # HTTP status code, None if the API did not answer at all

    def __str__(self) -> str:
        return f"{self.titre} {self.conseil}"


def api_url(cfg: dict) -> str:
    """Address of the API: variable PHISHRAG_API_URL, else host and port of config.yaml (section api)."""
    return os.environ.get("PHISHRAG_API_URL") or f"http://{cfg['api']['host']}:{cfg['api']['port']}"


def _detail(response: requests.Response) -> str:
    """The "detail" field of a FastAPI error (a string, or a list for the 422 errors)."""
    try:
        detail = response.json().get("detail", "")
    except ValueError:
        return response.text[:300]
    if isinstance(detail, list):  # 422: [{"loc": [...], "msg": "..."}]
        return "; ".join(d.get("msg", "") for d in detail)
    return str(detail)


def error_for_status(status: int, detail: str, base_url: str) -> ApiError:
    """Translate an HTTP error of the API into a clear message (codes defined in src/phishrag/api.py)."""
    if status == 503:
        if "not found" in detail or "introuvable" in detail:
            return ApiError("Le modèle du LLM n'est pas installé dans Ollama.",
                            "Téléchargez-le une fois, par exemple : ollama pull gemma4:e4b", detail, status)
        if "pas répondu" in detail:
            return ApiError("Le LLM a mis trop de temps à répondre.",
                            "Réessayez : le premier appel charge le modèle en mémoire.", detail, status)
        return ApiError("Le LLM local ne répond pas.",
                        "Lancez Ollama (l'application, ou « ollama serve » dans un terminal), puis posez la "
                        "question à nouveau.", detail, status)
    if status == 409:
        return ApiError("La base de passages n'est pas prête.",
                        f"Construisez-la une fois : curl -X POST {base_url}/index", detail, status)
    if status == 422:
        return ApiError("La question n'est pas acceptée par l'API.",
                        "Écrivez une question de 3 à 1 000 caractères.", detail, status)
    return ApiError(f"Erreur de l'API (code {status}).", "Regardez le terminal où l'API tourne.", detail, status)


class ApiClient:
    """Routes used by the interface: GET /stats, POST /ask (chat), POST /search and GET /analyse/... (Étape 7)."""

    def __init__(self, base_url: str, timeout_stats_s: float = 5, timeout_ask_s: float = 600,
                 timeout_analyse_s: float = 120):
        self.base_url = base_url.rstrip("/")
        self.timeout_stats_s = timeout_stats_s
        self.timeout_ask_s = timeout_ask_s
        self.timeout_analyse_s = timeout_analyse_s

    def _request(self, method: str, route: str, timeout: float, **kwargs) -> dict:
        try:
            response = requests.request(method, self.base_url + route, timeout=timeout, **kwargs)
        except requests.ConnectionError as exc:
            # No technical detail: "connection refused" is all it says, and the advice is enough.
            raise ApiError(f"L'API PhishRAG ne répond pas ({self.base_url}).",
                           "Lancez-la dans un autre terminal : python scripts/serve.py") from exc
        except requests.Timeout as exc:
            raise ApiError(f"Pas de réponse de l'API après {timeout:.0f} s.",
                           "Le LLM est peut-être très lent ; réessayez avec une question plus courte.",
                           str(exc)) from exc
        if response.status_code != 200:
            raise error_for_status(response.status_code, _detail(response), self.base_url)
        return response.json()

    def stats(self) -> dict:
        return self._request("GET", "/stats", self.timeout_stats_s)

    def ask(self, question: str, k: int | None = None, reformulation: bool | None = None) -> dict:
        """Answer of POST /ask + "duree_client_s", the time seen by the user (network and display included).

        reformulation: switch of the API (None = default of the API, i.e. off).
        """
        start = time.perf_counter()
        payload = {"question": question} if k is None else {"question": question, "k": k}
        if reformulation is not None:
            payload["reformulation"] = reformulation
        body = self._request("POST", "/ask", self.timeout_ask_s, json=payload)
        body["duree_client_s"] = round(time.perf_counter() - start, 2)
        return body

    def search(self, question: str, k: int) -> dict:
        """POST /search: the K closest passages and their scores, without the LLM (analytic mode, < 1 s)."""
        return self._request("POST", "/search", self.timeout_stats_s * 6, json={"question": question, "k": k})

    def analyse(self, kind: str) -> dict:
        """GET /analyse/corpus | projection | evaluation (Étape 7). The first call can take ~20 s."""
        return self._request("GET", f"/analyse/{kind}", self.timeout_analyse_s)

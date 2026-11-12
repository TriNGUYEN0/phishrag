"""Étape 5 — Recherche sémantique et RAG local (stub).

Pipeline: question -> vector (same model as the index) -> cosine similarity ->
Top-K passages -> prompt -> local LLM (Ollama, `mistral` by default, config.yaml)
-> answer + sources (taken from the passage metadata, never invented by the LLM).

Prompt rule (official instructions): « À partir uniquement du contexte fourni
ci-dessous, réponds précisément à la question. Si la réponse n'y est pas,
indique que tu ne sais pas. »

LLM comparison — the 4 criteria of the course sheet "Choisir ses modèles":
    - taille      : billions of parameters; ~0.6 GB of memory per billion in 4 bits
    - langue      : quality of the answers to the French questions
    - vitesse     : tokens per second (measured on the same questions)
    - obéissance  : does it answer only from the context, and say « je ne sais pas »
                    when needed? Measured with the bonus question Q11 (no answer
                    in the corpus) and checked on Q1-Q10 (no invented facts).
Candidates: Mistral 7B, Qwen, Llama, Gemma (sizes that fit the machine's RAM).

TODO (Étape 5):
    - [ ] prompt template (French), numbered context passages
    - [ ] measure tokens/s with the Ollama API response fields
    - [ ] comparison table of the LLMs on the 4 criteria
"""


def answer(question: str) -> dict:
    """Return {"reponse": str, "sources": [metadata...]} (TODO Étape 5)."""
    raise NotImplementedError("Étape 5")

"""Étape 6 — Text shown by the interface: answer with highlighted [n], source labels, durations.

Pure functions (no Streamlit): they are tested in tests/test_frontend.py.
Streamlit reads every text as Markdown, so the texts that come from the documents or from the LLM
are escaped here: a "$" would start a formula, a "_" in a file name would start italics.
"""
from __future__ import annotations

import re

# Characters that change the meaning of Markdown (and "$", which starts a formula in Streamlit).
_MARKDOWN_CHARS = re.compile(r"([\\`*_{}\[\]<>()#+\-.!|$~])")
# [2], [1, 3], [1][3] written by the LLM (same forms as rag.cited_numbers)
_CITATION = re.compile(r"\[(\d+(?:\s*[,;]\s*\d+)*)\]")


def escape_markdown(text: str) -> str:
    """Show a text exactly as it is written (passages of the documents, file names)."""
    return _MARKDOWN_CHARS.sub(r"\\\1", text)


def plain_block(text: str) -> str:
    """A passage, escaped, keeping its line breaks (Markdown joins single lines otherwise)."""
    return "  \n".join(escape_markdown(line) for line in text.splitlines())


def answer_markdown(answer: str, valid: list[int]) -> str:
    """The answer of the LLM, with its citations as highlighter marks (red if the number is not a source).

    Only "$" is escaped: the LLM may write a list or bold text, which Markdown should keep.
    The yellow of the marks is set in .streamlit/config.toml (yellowBackgroundColor).
    """
    text = answer.replace("$", r"\$")

    def badge(match: re.Match) -> str:
        numbers = [int(n) for n in re.findall(r"\d+", match.group(1))]
        colour = "yellow" if all(n in valid for n in numbers) else "red"
        return f":{colour}-background[**\\[{match.group(1)}\\]**]"

    return _CITATION.sub(badge, text)


def frn(x: float, digits: int = 1) -> str:
    """French decimal comma: 19.4 -> "19,4"."""
    return f"{x:.{digits}f}".replace(".", ",")


def timing_caption(r: dict) -> str:
    """One line under the answer: total time seen by the user, then search and LLM times."""
    total = r.get("duree_client_s", r["duree_totale_s"])
    parts = [f"recherche {frn(r['duree_recherche_ms'] / 1000, 2)} s", f"LLM {frn(r['duree_llm_s'])} s"]
    if r.get("reformulation"):   # measured apart: it is the extra cost of the switch
        parts.insert(0, f"reformulation {frn(r['reformulation']['duree_s'])} s")
    if (r.get("duree_chargement_s") or 0) > 1:  # first question: Ollama loads the model in memory
        parts[-1] += f" dont chargement du modèle {frn(r['duree_chargement_s'])} s"
    if r.get("tokens_par_s"):
        parts.append(f"{frn(r['tokens_par_s'])} tokens/s")
    return f"Réponse en {frn(total)} s ({' · '.join(parts)}) — {r['modele_llm']}"


def reformulation_markdown(ref: dict) -> str:
    """What the reformulation did: the text searched, the request of form, or why it was not used."""
    if not ref["utilisee"]:
        return (f"**Reformulation non utilisée** ({escape_markdown(ref.get('repli') or '?')}) : "
                "la question d'origine a servi à la recherche.")
    lines = [f"**Question reformulée :** {escape_markdown(ref['recherche'])}"]
    lines.append(f"**Consigne :** {escape_markdown(ref['consigne'])}" if ref["consigne"]
                 else "**Consigne :** aucune")
    return "  \n".join(lines)


def document_link(src: dict) -> str:
    """Public address of the original document; for a PDF, opened at the right page (#page=N)."""
    url = src.get("url") or ""
    if url and src.get("format") == "pdf" and src.get("page"):
        return f"{url}#page={src['page']}"
    return url


def source_label(src: dict) -> str:
    """Title of the box of one source: [n] file · page/section · publisher · cited or not."""
    mark = ":green[cité]" if src.get("citee") else ":gray[non cité]"
    who = f" · {escape_markdown(src['editeur'])}" if src.get("editeur") else ""
    return f"**\\[{src['numero']}\\]** {escape_markdown(src['source'])} · {src['localisation']}{who} · {mark}"

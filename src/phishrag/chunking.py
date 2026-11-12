"""Étape 3 — Découpage (chunking): data/clean/*.json -> passages (chunks).

Three strategies of the course sheet "Les stratégies de découpage", sizes in CHARACTERS:
    1. taille_fixe  : a cut every N characters, with overlap (chevauchement)
    2. paragraphes  : whole paragraphs grouped up to about N characters
    3. titres       : one passage per section (title kept as metadata)
For "paragraphes" and "titres", a piece longer than N is re-cut with taille_fixe
(advice "Combiner" of the course sheet), so N is always the maximum size.

Two rules shared by every strategy:
    - a passage never crosses a page / section boundary (otherwise the citation is wrong);
    - each passage keeps the title it belongs to (`titre`) and a short label of its document
      (`document`, "<éditeur> – <titre court>", written by hand in sources.json). The text given
      to the embedding model is "[<document>] <titre> : <texte>": the course sheet asks for
      "titre : texte", and the document label adds who says it (e.g. a question about what
      "l'ANSSI recommande" matches a passage that never repeats the word ANSSI).
      The metadata used to cite (source, format, page, titre) do not change.

Input text is the light Markdown of Étape 2: "## Titre" lines and paragraphs
separated by a blank line.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from phishrag.config import get_config, path

STRATEGIES = ("taille_fixe", "paragraphes", "titres")
HEADING = re.compile(r"^(#{2,3}) (.+)$", re.MULTILINE)


@dataclass
class Chunk:
    """One passage, with everything needed to cite it (Étape 4 metadata)."""

    id: str                 # "<document>-<number>", e.g. "anssi_guide-interconnexion-internet_2020-12"
    source: str             # original file name
    format: str
    page: int | None        # physical page (PDF, classic RFC), else None
    section: int | None     # section number (HTML, DOCX, RFC 9989), else None
    titre: str              # title the passage belongs to ("" if none)
    texte: str              # passage text, without the Markdown title marks
    langue: str
    document: str = ""      # "<éditeur> – <titre court>" of the document (sources.json), "" if unknown

    @property
    def to_embed(self) -> str:
        """Text given to the embedding model: "[document] titre : texte".

        "titre : texte" is the advice of the course sheet; the document label in front gives
        the publisher and the subject of the whole document to every passage.
        """
        texte = self.texte
        if self.titre and (texte == self.titre or texte.startswith(self.titre + "\n")):
            # The passage starts with its own title line (paragraphes, taille_fixe): do not write
            # it twice, it would only use tokens (MiniLM reads 128 tokens at most).
            texte = texte[len(self.titre):].lstrip() or texte
        body = f"{self.titre} : {texte}" if self.titre else texte
        return f"[{self.document}] {body}" if self.document else body

    @property
    def location(self) -> str:
        return f"page {self.page}" if self.page is not None else f"section {self.section}"


# --------------------------------------------------------------------------- #
# The three strategies (pure functions on one page / section text)
# --------------------------------------------------------------------------- #
def cut_fixed(text: str, size: int, overlap: int) -> list[tuple[int, str]]:
    """Taille fixe: windows of `size` characters, each one starting `overlap` characters
    before the end of the previous one. Returns (start offset, text) pairs.

    Small improvement on the course example: the cut is moved back to the last
    space (if it is in the last 20 % of the window), so that a word is never cut
    in two. A sentence can still be cut: that is the known weak point of this strategy.
    """
    if size <= overlap:
        raise ValueError("la taille doit être plus grande que le chevauchement")
    out, start, n = [], 0, len(text)
    while start < n:
        end = min(n, start + size)
        if end < n:
            space = max(text.rfind(" ", start + int(size * 0.8), end), text.rfind("\n", start + int(size * 0.8), end))
            if space > start:
                end = space
        piece = text[start:end].strip()
        if piece:
            out.append((start, piece))
        if end >= n:
            break
        nxt = max(end - overlap, start + 1)
        space = text.find(" ", nxt, end)  # start the next window at the beginning of a word
        start = space + 1 if space != -1 else nxt
    return out


def split_paragraphs(text: str) -> list[tuple[int, str]]:
    """Paragraphs (separated by a blank line) with their start offset."""
    return [(m.start(), m.group().strip()) for m in re.finditer(r"\S(?:.|\n(?!\s*\n))*", text)]


def cut_paragraphs(text: str, size: int, overlap: int) -> list[tuple[int, str]]:
    """Paragraphes: whole paragraphs grouped up to `size` characters (course sheet `par_paragraphes`).

    - A paragraph longer than `size` is re-cut with cut_fixed (otherwise one passage
      could be several pages long: risk named in the course sheet).
    - A title is never left alone at the END of a passage: it moves to the next
      passage, with the paragraphs it introduces.
    """
    out: list[tuple[int, str]] = []
    current: list[tuple[int, str]] = []

    def flush():
        carry = []
        while current and HEADING.fullmatch(current[-1][1]):  # title without its text
            carry.insert(0, current.pop())
        if current:
            out.append((current[0][0], "\n\n".join(p for _, p in current)))
        current[:] = carry

    for start, para in split_paragraphs(text):
        if len(para) > size:
            flush()  # afterwards `current` only holds a title waiting for its text (or nothing)
            prefix = "\n\n".join(p for _, p in current)
            first = True
            for off, piece in cut_fixed(para, size, overlap):
                text_piece = f"{prefix}\n\n{piece}" if prefix and first else piece
                out.append((current[0][0] if prefix and first else start + off, text_piece))
                first = False
            current.clear()
            continue
        length = sum(len(p) + 2 for _, p in current)
        if current and length + len(para) > size:
            flush()
        current.append((start, para))
    flush()
    return out


def cut_titles(text: str, size: int, overlap: int) -> list[tuple[int, str, str]]:
    """Titres: one passage per section between two titles; returns (start, title, body).

    The title is kept apart (metadata), the body is the passage. A section longer
    than `size` is re-cut with cut_fixed ("Combiner" advice of the course sheet).
    A title without body (two titles in a row) is joined to the next title.
    Text before the first title of the page gets title "" (the caller gives it the
    title still in effect from the previous page).
    """
    out = []
    bounds = [(m.start(), m.end(), m.group(2).strip()) for m in HEADING.finditer(text)]
    parts = [(0, "", text[: bounds[0][0]] if bounds else text)]
    for i, (s, e, title) in enumerate(bounds):
        stop = bounds[i + 1][0] if i + 1 < len(bounds) else len(text)
        parts.append((s, title, text[e:stop]))
    pending = ""
    for start, title, body in parts:
        title = f"{pending} — {title}" if pending and title else (title or pending)
        if not body.strip():
            pending = title
            continue
        pending = ""
        for off, piece in cut_fixed(body.strip(), size, overlap) if len(body.strip()) > size else [(0, body.strip())]:
            out.append((start + off, title, piece))
    return out


def strip_marks(text: str) -> str:
    """Remove the Markdown title marks ("## "), keep the title words.

    A fixed-size window may also end just after the marks of a title it does not
    contain ("…administration.\\n\\n##"): such lone marks are removed too.
    """
    text = HEADING.sub(lambda m: m.group(2), text)
    return re.sub(r"(?m)^#{1,3}\s*$", "", text).strip()


# --------------------------------------------------------------------------- #
# Documents
# --------------------------------------------------------------------------- #
def document_labels() -> dict[str, str]:
    """id of the document (pdf01, txt03...) -> "<éditeur court> – <titre court>" (sources.json)."""
    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    return {e["id"]: f"{e['editeur_court']} – {e['titre_court']}"
            for e in sources if e.get("editeur_court") and e.get("titre_court")}


def overlap_for(size: int) -> int:
    """Overlap = a fixed share of the size (config: chunking.overlap_ratio, 20 % -> 100 for 500)."""
    return int(round(size * get_config()["chunking"]["overlap_ratio"]))


def chunk_document(doc: dict, strategy: str, size: int, overlap: int | None = None,
                   labels: dict[str, str] | None = None) -> list[Chunk]:
    """Cut one cleaned document (data/clean/*.json) into passages.

    The title of a passage is the last title seen before it, even on a previous
    page (a PDF section often continues on the next page). If no title was seen yet,
    the section title (HTML/DOCX) or the document title is used.
    """
    if strategy not in STRATEGIES:
        raise ValueError(f"stratégie inconnue : {strategy}")
    overlap = overlap_for(size) if overlap is None else overlap
    labels = document_labels() if labels is None else labels
    label = labels.get(doc.get("id", ""), "")
    stem = Path(doc["source"]).stem
    units = doc.get("pages") or doc.get("sections") or []
    chunks: list[Chunk] = []
    current_title = ""
    for unit in units:
        text = unit["texte"]
        unit_title = unit.get("titre") or ""
        headings = [(m.start(), m.group(2).strip()) for m in HEADING.finditer(text)]

        def title_at(offset: int, inherited: str) -> str:
            before = [t for pos, t in headings if pos <= offset]
            return before[-1] if before else inherited

        inherited = current_title or unit_title or doc.get("titre_document", "")
        if strategy == "titres":
            pieces = [(start, title or inherited, body) for start, title, body in cut_titles(text, size, overlap)]
        else:
            cut = cut_fixed if strategy == "taille_fixe" else cut_paragraphs
            pieces = [(start, title_at(start, inherited), body) for start, body in cut(text, size, overlap)]
        for _, title, body in pieces:
            body = strip_marks(body).strip()
            if not body:
                continue
            chunks.append(Chunk(
                id=f"{stem}-{len(chunks)}", source=doc["source"], format=doc["format"],
                page=unit.get("page"), section=unit.get("section"), titre=title, texte=body,
                langue=doc.get("langue", ""), document=label,
            ))
        if headings:
            current_title = headings[-1][1]
    return chunks


def load_clean_corpus() -> list[dict]:
    """Every data/clean/*.json, in a stable order (file name)."""
    files = sorted(path("clean").glob("*.json"))
    if not files:
        raise FileNotFoundError("data/clean est vide : lancer d'abord scripts/parse.py")
    return [json.loads(f.read_text(encoding="utf-8")) for f in files]


def chunk_corpus(docs: list[dict], strategy: str, size: int, overlap: int | None = None) -> list[Chunk]:
    labels = document_labels()  # read sources.json once for the whole corpus
    return [c for doc in docs for c in chunk_document(doc, strategy, size, overlap, labels)]


def save_chunks(chunks: list[Chunk], file: Path) -> None:
    """One JSON object per line (JSON Lines): easy to read again at Étape 4."""
    file.parent.mkdir(parents=True, exist_ok=True)
    with open(file, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(asdict(c), ensure_ascii=False) + "\n")


def load_chunks(file: Path) -> list[Chunk]:
    with open(file, encoding="utf-8") as f:
        return [Chunk(**json.loads(line)) for line in f if line.strip()]

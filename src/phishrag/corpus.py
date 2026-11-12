"""Light corpus readers shared by the Étape 1 scripts (audit, questions, tests).

Why this module exists already at Étape 1:
    the audit must open every file, and the validation questions must point to
    a precise "page or section". Both need ONE common definition of what a
    page/section is, otherwise question n°3 could say "page 12" while the
    future RAG cites "page 11". Étape 2 (parsing.py) will reuse these readers
    and add cleaning on top of them.

Location unit per format (the "page" metadata of future chunks):
    - pdf  : physical page of the PDF, numbered from 1 (pdfplumber)
    - txt  : RFC page, i.e. text between two form-feed characters "\\f"
    - html : section = text between two <h2> titles of the main content;
             section 1 is the introduction before the first <h2>
    - docx : section = text between two headings (Word heading styles, or
             short bold / upper-case paragraphs when the author did not use
             styles); section 1 is what precedes the first heading
"""
from __future__ import annotations

import hashlib
import logging
import re
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path

# pdfminer (used by pdfplumber) is very verbose on slightly malformed PDFs.
logging.getLogger("pdfminer").setLevel(logging.ERROR)

FORMATS = ("pdf", "html", "docx", "txt")


@dataclass
class Unit:
    """One citable location of a document (a page or a section)."""

    index: int   # 1-based number used in citations ("page 3", "section 2")
    label: str   # human-readable label, e.g. "page 3" or "section 2 — Historique"
    text: str


# --------------------------------------------------------------------------- #
# Generic helpers
# --------------------------------------------------------------------------- #
def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read by blocks so large PDFs do not fill memory."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sniff_format(path: Path) -> str:
    """Guess the real format from the file *content* (magic bytes), not the name.

    This is how the audit detects a ".docx" that is in fact an error page.
    """
    head = path.read_bytes()[:2048]
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"PK"):
        # A DOCX is a zip archive that contains word/document.xml
        try:
            with zipfile.ZipFile(path) as z:
                return "docx" if "word/document.xml" in z.namelist() else "zip"
        except zipfile.BadZipFile:
            return "unknown"
    if b"\x00" in head:
        return "unknown"  # binary content that is neither PDF nor zip
    text = head.decode("utf-8", errors="ignore").lower()
    if "<html" in text or "<!doctype html" in text:
        return "html"
    if text.lstrip().startswith("<?xml"):
        return "xml"
    return "txt"


def normalize_for_match(text: str) -> str:
    """Aggressive normalisation used to check that a quote exists in a document.

    PDF extraction often breaks lines, drops spaces ("Agencenationale") or uses
    typographic apostrophes; removing all whitespace and unifying punctuation
    makes the comparison robust while staying exact on the letters.
    """
    text = unicodedata.normalize("NFKC", text)
    # pdfminer writes "(cid:31)" for glyphs it cannot map (often thin spaces in "300 000")
    text = re.sub(r"\(cid:\d+\)", "", text)
    text = text.replace("’", "'").replace("‘", "'").replace("«", '"').replace("»", '"')
    text = text.replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    text = text.replace("­", "")  # soft hyphen
    text = re.sub(r"\s+", "", text)
    # Dot leaders ("........") are layout artefacts of some ANSSI PDFs.
    return re.sub(r"\.{4,}", "", text).casefold()


def text_fingerprint(path: Path, fmt: str) -> str:
    """SHA-256 of the extracted text (whitespace removed), not of the bytes.

    Why: live HTML pages (Cybermalveillance, CNIL, DGCCRF) change their scripts
    or CSS between two downloads while the text stays the same. Since data/raw
    is not in Git, a fresh clone re-downloads them: comparing this fingerprint
    tells "same content" from "content really changed".
    """
    return fingerprint_of_text("\n".join(u.text for u in read_units(Path(path), fmt)))


def fingerprint_of_text(text: str) -> str:
    """Same fingerprint, from an already extracted text."""
    return hashlib.sha256(re.sub(r"\s+", "", text).encode("utf-8")).hexdigest()


def word_count(text: str) -> int:
    return len(re.findall(r"\w+", text))


# --------------------------------------------------------------------------- #
# Readers, one per format
# --------------------------------------------------------------------------- #
def read_pdf(path: Path) -> list[Unit]:
    import pdfplumber

    units = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            units.append(Unit(i, f"page {i}", page.extract_text() or ""))
    return units


def read_txt(path: Path) -> list[Unit]:
    """Plain text: RFC pages when the file is paginated, numbered sections otherwise.

    Classic RFCs (before RFC 8650, 2019) are paginated with form feeds (\\f).
    Newer RFCs use the "v3" format whose .txt rendering has NO page breaks
    (e.g. RFC 9989): for them, a unit is a top-level numbered section
    ("4.  Overview") so that a citation still points to a precise place.
    """
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if "\f" in text:
        pages = text.split("\f")
        return [Unit(i, f"page {i}", p) for i, p in enumerate(pages, start=1)]

    # Top-level headings start at column 0: "1.  Introduction", "Appendix A.  ..."
    heading = re.compile(r"^(?:\d+\.|Appendix [A-Z]\.)\s+\S.*$", re.MULTILINE)
    starts = [m.start() for m in heading.finditer(text)]
    bounds = [0] + starts + [len(text)]
    units = [Unit(1, "section 1 — (en-tête et sommaire)", text[: bounds[1]])]
    for i, (a, b) in enumerate(zip(bounds[1:-1], bounds[2:]), start=2):
        title = " ".join(text[a:b].splitlines()[0].split())
        units.append(Unit(i, f"section {i} — {title}", text[a:b]))
    return units


def is_paginated(units: list[Unit]) -> bool:
    """True when units are physical pages (PDF, classic RFC), False for sections."""
    return bool(units) and units[0].label.startswith("page")


_HTML_BLOCKS = ["p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "div", "tr", "td", "th", "br",
                "dd", "dt", "pre", "blockquote", "table", "ul", "ol", "section", "figcaption"]


def _html_main(soup):
    """Return the element holding the main content of the page."""
    for selector in ("#mw-content-text", "main", "article", "#content", "body"):
        node = soup.select_one(selector)
        if node is not None:
            return node
    return soup


def read_html(path: Path) -> list[Unit]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(path.read_bytes(), "lxml")
    # Boilerplate never carries useful content for the RAG.
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg"]):
        tag.decompose()
    main = _html_main(soup)

    # Line breaks only after block elements: inline tags (<a>, <b>, <span>)
    # must not cut sentences, otherwise "L'<a>ingénierie sociale</a> est"
    # would become three lines.
    for tag in main.find_all(_HTML_BLOCKS):
        tag.append("\n")

    # Put a marker before every <h2>, then cut the text on that marker.
    marker = "␞SECTION␞"
    titles = []
    for h2 in main.find_all("h2"):
        titles.append(" ".join(h2.get_text(" ").split()))
        h2.insert_before(marker)
    parts = main.get_text("").split(marker)

    units = [Unit(1, "section 1 — (introduction)", _clean_lines(parts[0]))]
    for i, (title, body) in enumerate(zip(titles, parts[1:]), start=2):
        units.append(Unit(i, f"section {i} — {title}", _clean_lines(body)))
    return units


def _clean_lines(text: str) -> str:
    lines = (" ".join(line.split()) for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def _docx_blocks(doc):
    """Yield paragraphs and tables in document order (python-docx lists them separately)."""
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            yield Paragraph(child, doc)
        elif child.tag.endswith("}tbl"):
            yield Table(child, doc)


def _is_docx_heading(par) -> bool:
    text = par.text.strip()
    if not text:
        return False
    style = (par.style.name or "").lower() if par.style is not None else ""
    if style.startswith(("heading", "titre", "title")):
        return True
    # Many real-world files use manual formatting instead of heading styles:
    # a short paragraph fully in bold or in capitals is treated as a heading.
    if len(text.split()) > 15 or text.endswith((".", ",", ";")):
        return False
    letters = [c for c in text if c.isalpha()]
    runs = [r for r in par.runs if r.text.strip()]
    all_bold = bool(runs) and all(r.bold for r in runs)
    all_caps = bool(letters) and all(c.isupper() for c in letters) and len(letters) > 3
    return all_bold or all_caps


def read_docx(path: Path) -> list[Unit]:
    import docx
    from docx.table import Table

    doc = docx.Document(str(path))
    units = [Unit(1, "section 1 — (début du document)", "")]
    buffer: list[str] = []

    def flush():
        units[-1].text = "\n".join(buffer)
        buffer.clear()

    for block in _docx_blocks(doc):
        if isinstance(block, Table):
            for row in block.rows:
                cells = []
                for cell in row.cells:
                    t = " ".join(cell.text.split())
                    if t and (not cells or cells[-1] != t):  # merged cells repeat
                        cells.append(t)
                if cells:
                    buffer.append(" | ".join(cells))
            continue
        if _is_docx_heading(block):
            flush()
            n = len(units) + 1
            title = " ".join(block.text.split())
            units.append(Unit(n, f"section {n} — {title}", ""))
            buffer.append(title)
        elif block.text.strip():
            buffer.append(block.text.strip())
    flush()
    return units


READERS = {"pdf": read_pdf, "txt": read_txt, "html": read_html, "docx": read_docx}


def read_units(path: Path, fmt: str) -> list[Unit]:
    """Read a document as a list of citable units (pages or sections)."""
    return READERS[fmt](Path(path))


def find_unit(units: list[Unit], index: int) -> Unit | None:
    return next((u for u in units if u.index == index), None)


def parse_location(location: str) -> tuple[str, int]:
    """'page 12' -> ('page', 12) ; 'section 3 — Titre' -> ('section', 3)."""
    m = re.match(r"\s*(page|section)\s+(\d+)", location, re.I)
    if not m:
        raise ValueError(f"Localisation illisible : {location!r}")
    return m.group(1).lower(), int(m.group(2))


# --------------------------------------------------------------------------- #
# Language and topic relevance
# --------------------------------------------------------------------------- #
def detect_language(text: str) -> str:
    """ISO code of the dominant language ('fr', 'en'...)."""
    from langdetect import DetectorFactory, detect

    DetectorFactory.seed = 0  # langdetect is random by default: make it reproducible
    sample = " ".join(text.split())[:20000]
    try:
        return detect(sample) if sample else "inconnue"
    except Exception:
        return "inconnue"


def keyword_hits(text: str, patterns: list[str]) -> dict[str, int]:
    """Count occurrences of each topic keyword (case-insensitive regex)."""
    return {p: len(re.findall(p, text, re.IGNORECASE)) for p in patterns}

"""Étape 2 — Parsing et prétraitement : data/raw/ -> data/clean/ (one JSON per document).

Entry point: `python scripts/parse.py` (name of the course example sheet).

Pipeline of the course example, in 4 steps, for every document:
    1. read      one parser class per format (PdfParser, TxtParser, HtmlParser, DocxParser)
    2. filter    headers / footers (a line present on >= 50 % of the pages), menus,
                 "modifier le code", reference sections, duplicated text boxes
    3. normalize regex cleaning (TextCleaner): spaces, line breaks inside sentences,
                 end-of-line hyphenation, "(cid:NN)" glyphs, dot leaders, isolated page numbers
    4. export    one JSON per document (fields of the course example + pages/sections to cite)

Why the parsers re-use `phishrag.corpus`: the validation questions point to a
"page N" or "section N". The page / section numbering MUST stay exactly the one
of Étape 1, otherwise the expected answers of data/eval/questions.json become false.

Output text is light Markdown: a detected title becomes a line "## Titre" and
paragraphs are separated by a blank line. Why: the chunking strategies of
Étape 3 ("paragraphes" and "titres", course sheet "Les stratégies de découpage")
need exactly these two signals.
"""
from __future__ import annotations

import json
import logging
import re
import statistics
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from math import ceil
from pathlib import Path

from phishrag import corpus
from phishrag.config import PROJECT_ROOT, path

logging.getLogger("pdfminer").setLevel(logging.ERROR)

REQUIRED_FIELDS = ("source", "format", "date_traitement", "nb_caracteres", "texte")
GLUED = re.compile(r"[^\W\d_]{20,}")  # 20 letters without space or digit


# --------------------------------------------------------------------------- #
# Data model
# --------------------------------------------------------------------------- #
@dataclass
class Block:
    """A paragraph or a title, the smallest piece of cleaned text."""

    text: str
    heading: int = 0  # 0 = paragraph, 2 = "## title", 3 = "### sub-title"

    def to_markdown(self) -> str:
        return f"{'#' * self.heading} {self.text}" if self.heading else self.text


@dataclass
class CleanUnit:
    """One citable location (page or section) after cleaning.

    `number` is the page or section number of phishrag.corpus (never renumbered).
    """

    number: int
    paginated: bool
    titre: str | None
    blocks: list[Block] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n\n".join(b.to_markdown() for b in self.blocks if b.text)

    def to_json(self) -> dict:
        if self.paginated:
            return {"page": self.number, "titre": self.titre, "texte": self.text}
        # `section` is not in the course example: we add it because two sections
        # may have the same title, and the citation needs a precise location.
        return {"page": None, "section": self.number, "titre": self.titre, "texte": self.text}


@dataclass
class ParseStats:
    """What the cleaning changed, for the report and for data/audit/parsing.json."""

    caracteres_bruts: int = 0
    lignes_entete_pied: int = 0
    numeros_page: int = 0
    pages_deux_colonnes: list[int] = field(default_factory=list)
    paragraphes_doublons: int = 0
    sections_ignorees: list[str] = field(default_factory=list)
    titres_detectes: int = 0
    mots_colles_bruts: int = 0
    decorations_retirees: int = 0  # Étape 4 fix: level badges and chapter numerals (ANSSI hygiene guide)

    def set_raw(self, units: list) -> None:
        """Remember the size of the raw text (Étape 1 reader) and its glued words.

        A "glued word" is a run of 20 letters or more: in French or English it is
        almost always several words without spaces ("Agencenationaledelasécurité").
        """
        raw = "\n".join(u.text for u in units)
        self.caracteres_bruts = len(raw)
        self.mots_colles_bruts = len(GLUED.findall(raw))


# --------------------------------------------------------------------------- #
# Step 3 of the pipeline: regex normalisation
# --------------------------------------------------------------------------- #
class TextCleaner:
    """Regex cleaning shared by all formats (the `clean()` of the course example)."""

    LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}
    # A page number alone on its line: "8", "3/46", "Page 3 / 12", "- 12 -"
    PAGE_NUMBER = re.compile(r"^\s*(?:page\s*)?[-–]?\s*\d{1,4}\s*(?:/\s*\d{1,4})?\s*[-–]?\s*$", re.I)
    LOWER = "a-zà-öø-ÿœæ"

    @classmethod
    def normalize_line(cls, line: str) -> str:
        """Fix characters and spaces inside one line."""
        line = unicodedata.normalize("NFC", line)
        # pdfminer writes "(cid:31)" for glyphs it cannot map; in our PDFs they are
        # thin spaces ("300(cid:31)000", "téléphone(cid:28):"), so a space is the right fix.
        line = re.sub(r"\(cid:\d+\)", " ", line)
        for bad, good in cls.LIGATURES.items():
            line = line.replace(bad, good)
        line = line.replace("­", "")                        # soft hyphen
        line = re.sub(r"[     \t]", " ", line)  # special spaces
        line = re.sub(r"[​﻿￾]", "", line)        # zero-width characters
        line = re.sub(r"\.{4,}", " ", line)                      # dot leaders of tables of contents
        line = re.sub(r"(?:\. ){4,}\.?", " ", line)              # spaced dot leaders ". . . . ."
        return re.sub(r" {2,}", " ", line).strip()

    @classmethod
    def join_lines(cls, lines: list[str], dehyphenate: bool = True) -> str:
        """Join the lines of ONE paragraph: a line break inside a sentence becomes a space.

        dehyphenate=True (PDF): "sen-" + "sibles" -> "sensibles" (word cut by the layout).
        dehyphenate=False (RFC): the hyphen is real ("non-" + "zero" -> "non-zero"),
        RFCs are never hyphenated by their formatting tool.
        """
        out = ""
        for line in lines:
            line = cls.normalize_line(line)
            if not line:
                continue
            if not out:
                out = line
            elif re.search(rf"[{cls.LOWER}]-$", out) and re.match(rf"[{cls.LOWER}]", line):
                out = (out[:-1] if dehyphenate else out) + line
            else:
                out += " " + line
        return out

    @classmethod
    def is_page_number(cls, line: str) -> bool:
        return bool(cls.PAGE_NUMBER.match(line))


def line_key(line: str, digits: bool = False) -> str:
    """Comparison key of a line for header/footer detection.

    With digits=True every number becomes '#': "3/46" and "4/46" get the same key,
    so a footer with a page number is detected too.
    """
    key = " ".join(line.split()).casefold()
    return re.sub(r"\d+", "#", key) if digits else key


class HeaderFooterFilter:
    """Find the lines repeated on at least half of the pages (rule of the course example).

    Exact lines are searched everywhere on the page. Lines whose digits differ
    (page numbers) are searched only in the top / bottom zone of the page: in the
    middle of the page, "R47" and "R48" (ANSSI recommendations) are real content.
    """

    def __init__(self, min_share: float = 0.5):
        self.min_share = min_share

    def threshold(self, n_pages: int) -> int:
        return max(2, ceil(n_pages * self.min_share))

    def repeated(self, pages: list[list[tuple[str, bool]]]) -> tuple[set[str], set[str]]:
        """pages = for each page, (line, is_in_edge_zone) pairs -> (exact keys, digit keys)."""
        if len(pages) < 2:
            return set(), set()
        exact, digit = Counter(), Counter()
        for lines in pages:
            exact.update({line_key(t) for t, _ in lines if t.strip()})
            digit.update({line_key(t, True) for t, edge in lines if edge and t.strip()})
        need = self.threshold(len(pages))
        exact_keys = {k for k, n in exact.items() if n >= need}
        digit_keys = {k for k, n in digit.items() if n >= need}
        # Printed guides alternate their footer: "38 – TITRE" on even pages, "TITRE – 49" on
        # odd pages, so each one is on ~49 % of the pages only. The rule is also applied to
        # the even pages alone and to the odd pages alone (top / bottom zone only).
        if len(pages) >= 6:
            for subset in (pages[0::2], pages[1::2]):
                counts = Counter()
                for lines in subset:
                    counts.update({line_key(t, True) for t, edge in lines if edge and t.strip()})
                digit_keys |= {k for k, n in counts.items() if n >= self.threshold(len(subset))}
        return exact_keys, digit_keys

    @staticmethod
    def is_repeated(line: str, edge: bool, keys: tuple[set[str], set[str]]) -> bool:
        exact, digit = keys
        return line_key(line) in exact or (edge and line_key(line, True) in digit)


# --------------------------------------------------------------------------- #
# Step 1-2: one parser per format
# --------------------------------------------------------------------------- #
@dataclass
class PdfLine:
    text: str
    top: float
    bottom: float
    size: float
    bold: bool
    edge: bool  # in the top or bottom 12 % of the page (where headers and footers live)
    label: bool = False  # number label split from a title line ("29", "R34"): glued back in front of its title


def find_column_split(boxes: list[tuple[float, float, float]], width: float,
                      max_cross: float = 0.2, min_side: float = 0.2, min_words: int = 150,
                      min_rows: int = 8) -> float | None:
    """Return the x position of the gutter of a two-column page, or None.

    boxes = (x0, x1, top) of every word. A gutter is a vertical band, in the middle
    of the page, crossed by (almost) no text row. Each word is widened by 2 points,
    so the normal space between two words of a single-column line never looks
    like a gutter. Pure function, so it is easy to test.
    """
    if len(boxes) < min_words:  # a cover page with a few words is not a two-column page
        return None
    rows = {round(top / 3) for _, _, top in boxes}
    if len(rows) < min_rows:  # a 4-line paragraph can have aligned spaces by chance
        return None
    lo, hi = int(width * 0.25), int(width * 0.75)
    crossing = [set() for _ in range(hi - lo)]
    for x0, x1, top in boxes:
        for x in range(max(lo, int(x0 - 2)), min(hi, int(x1 + 2) + 1)):
            crossing[x - lo].add(round(top / 3))
    counts = [len(c) for c in crossing]

    def runs(ok):  # (start, end) of the consecutive x positions where ok(count) is true
        out, start = [], None
        for i, n in enumerate(counts + [None]):
            if n is not None and ok(n):
                start = i if start is None else start
            elif start is not None:
                out.append((start, i))
                start = None
        return out

    candidates = runs(lambda n: n <= max_cross * len(rows))
    if not candidates:
        return None
    start, end = max(candidates, key=lambda r: r[1] - r[0])
    if end - start < 6:  # a real gutter is at least 6 points wide
        return None
    # Inside the gutter, take the emptiest part: on the CERT Santé sheet the
    # bullets "•" of the right column stand in the gutter and must stay on the right.
    lowest = min(counts[start:end])
    a, b = max((r for r in runs(lambda n: n == lowest) if start <= r[0] < end), key=lambda r: r[1] - r[0])
    split = lo + (a + b) / 2
    left = sum(1 for x0, x1, _ in boxes if x1 <= split)
    right = sum(1 for x0, x1, _ in boxes if x0 >= split)
    return split if min(left, right) >= min_side * len(boxes) else None


class PdfParser:
    """PDF -> pages of paragraphs and titles (pdfplumber).

    What it fixes compared to the Étape 1 reader (corpus.read_pdf):
      - missing spaces ("Agencenationale"): word gap tolerance relative to the font
        size (x_tolerance_ratio) instead of a fixed 3 points;
      - two-column pages (Cybermalveillance and CERT Santé sheets): each column is
        read separately instead of mixing the lines of both columns;
      - rotated decorative text (vertical tabs "COMPRENDRE LES RISQUES") is ignored;
      - headers / footers and isolated page numbers are removed;
      - lines are grouped into paragraphs with the vertical gap between lines.
    """

    TOC = re.compile(r"(table des mati[eè]res|sommaire)", re.I)
    X_TOLERANCE_RATIO = 0.15  # measured: 2 524 glued words -> 1 (see docs/CHOIX.md)
    EDGE = 0.12
    BULLETS = tuple("•●▪■□◦‣–—-✓➢⟶→")
    # Layout decorations of the ANSSI hygiene guide (fix made at the start of Étape 4):
    #   - level badges "/ STANDARD", "/RENFORCÉ" (small font, read as sub-titles);
    #   - chapter numerals "III", "VII" repeated at the top of each page.
    # They carry no content for a search, and as titles they were given to every passage below them.
    DECORATION = re.compile(r"/?\s*(?:standard|renforc[ée])|[IVX]{1,4}", re.I)
    # Annex tables repeat the two column names after each chapter title:
    # "I - Sensibiliser et former STANDARD RENFORCÉ" -> "I - Sensibiliser et former".
    BADGE_COLUMNS = re.compile(r"\s+standard\s+renforc[ée]$", re.I)
    BIG_NUMBER_RATIO = 2.0  # a digit at least twice the size of its line = a measure number
    # Number labels printed in the margin of a title, on the same line as its 2nd line (Étapes 4-5):
    # "1" in font size 50 (ANSSI hygiene guide), "R34" in size 12 bold next to a title in size 17.9
    # (CERT-FR cloud report). A label = "N" or "RN" at the start of the line, at least 30 % bigger or
    # smaller than the rest of the line, and separated from it by a visible gap.
    LABEL = re.compile(r"R?\d{1,3}")
    LABEL_RATIO = 1.3
    LABEL_GAP = 2.0  # points

    def __init__(self, stats: ParseStats):
        self.stats = stats
        self.filter = HeaderFooterFilter()

    # -- reading ---------------------------------------------------------- #
    @staticmethod
    def _keep_char(obj) -> bool:
        if obj.get("object_type") != "char":
            return True
        return obj.get("upright", True) and obj.get("size", 0) >= 4

    def _lines_of(self, region, page_height: float) -> list[PdfLine]:
        lines = []
        for ln in region.extract_text_lines(x_tolerance_ratio=self.X_TOLERANCE_RATIO, return_chars=True):
            chars = [c for c in ln["chars"] if c["text"].strip()]
            if not chars:
                continue
            size = statistics.median(c["size"] for c in chars)
            bold = sum("bold" in c["fontname"].lower() or "black" in c["fontname"].lower()
                       for c in chars) >= 0.8 * len(chars)
            edge = ln["top"] < self.EDGE * page_height or ln["bottom"] > (1 - self.EDGE) * page_height
            label, rest = self._split_label(chars)
            if label:
                # pdfplumber put the label ("1" in size 50, "R34" in size 12) on the same line as the
                # 2nd line of its title: "Former les équipes / 1 opérationnelles…". Give the label its
                # own line; parse() then puts it in front of the title ("1 Former les équipes…").
                rest_size = statistics.median(c["size"] for c in rest)
                label_size = min(c["size"] for c in chars[:len(chars) - len(rest)])
                lines.append(PdfLine(label, ln["top"], ln["bottom"], label_size, False, edge, label=True))
                text = re.sub(rf"^\s*{label}\s*", "", ln["text"])
                lines.append(PdfLine(text, ln["top"], ln["bottom"], rest_size, bold, edge))
                continue
            lines.append(PdfLine(ln["text"], ln["top"], ln["bottom"], size, bold, edge))
        return lines

    @classmethod
    def _split_label(cls, chars: list[dict]) -> tuple[str, list[dict]]:
        """Leading label ("29", "R34") of another size than the rest of the line -> (label, other chars).

        Returns ("", chars) when the line does not start with such a label.
        """
        i = 1 if chars and chars[0]["text"] == "R" else 0
        while i < len(chars) and chars[i]["text"].isdigit():
            i += 1
        label = "".join(c["text"] for c in chars[:i])
        if i == len(chars) or not cls.LABEL.fullmatch(label):
            return "", chars
        rest = chars[i:]
        a, b = min(c["size"] for c in chars[:i]), statistics.median(c["size"] for c in rest)
        if max(a, b) < cls.LABEL_RATIO * min(a, b):
            return "", chars
        if "x0" in rest[0] and rest[0]["x0"] - chars[i - 1]["x1"] < cls.LABEL_GAP:
            return "", chars
        return label, rest

    def _words_to_lines(self, words: list[dict], page_height: float) -> list[PdfLine]:
        """Group the words of one column into lines (same vertical position), left to right."""
        lines: list[list[dict]] = []
        for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
            if lines and abs(w["top"] - lines[-1][0]["top"]) <= 0.4 * (w["bottom"] - w["top"]):
                lines[-1].append(w)
            else:
                lines.append([w])
        out = []
        for ws in lines:
            ws.sort(key=lambda w: w["x0"])
            chars = [c for w in ws for c in w["chars"] if c["text"].strip()]
            top, bottom = min(w["top"] for w in ws), max(w["bottom"] for w in ws)
            bold = sum("bold" in c["fontname"].lower() or "black" in c["fontname"].lower()
                       for c in chars) >= 0.8 * len(chars)
            edge = top < self.EDGE * page_height or bottom > (1 - self.EDGE) * page_height
            out.append(PdfLine(" ".join(w["text"] for w in ws), top, bottom,
                               statistics.median(c["size"] for c in chars), bold, edge))
        return out

    def _read_page(self, page, number: int) -> list[list[PdfLine]]:
        """Return the page as a list of regions (text flows) in reading order."""
        page = page.filter(self._keep_char)
        words = page.extract_words(x_tolerance_ratio=self.X_TOLERANCE_RATIO, return_chars=True)
        split = find_column_split([(w["x0"], w["x1"], w["top"]) for w in words], page.width)
        if split is None:
            return [self._lines_of(page, page.height)]
        self.stats.pages_deux_colonnes.append(number)
        return [self._words_to_lines(flow, page.height) for flow in self._column_flows(words, page.width)]

    @staticmethod
    def _column_flows(words: list[dict], width: float) -> list[list[dict]]:
        """Cut a two-column page into text flows, in reading order.

        1. Zones: groups of rows separated by a large empty space (title,
           introduction box, columns). Each zone may have its own gutter: on the
           Cybermalveillance sheets the introduction box is wider than the left column.
        2. In a zone with a gutter, every word is LEFT, RIGHT or FULL (it crosses
           the gutter). Reading order: the left flow (left words + full-width rows,
           because text often goes around a box in an "L" shape), then the right
           flow, then the full-width rows placed below the right column (a footer).
        """
        words = sorted(words, key=lambda w: w["top"])
        # "Large" space = twice the usual word height of the page (a big title
        # must not make the threshold bigger).
        gap = 2.0 * statistics.median(w["bottom"] - w["top"] for w in words)
        zones: list[list] = [[words[0]]]
        for w in words[1:]:
            if w["top"] - max(x["bottom"] for x in zones[-1]) > gap:
                zones.append([w])
            else:
                zones[-1].append(w)
        flows: list[list[dict]] = []
        for zone in zones:
            gutter = find_column_split([(w["x0"], w["x1"], w["top"]) for w in zone], width, min_side=0.1, min_words=20)
            if gutter is None:
                flows.append(zone)
                continue
            rows: dict[int, list] = {}
            for w in zone:
                rows.setdefault(round(w["top"] / 3), []).append(w)
            left, right, full = [], [], []
            for ws in rows.values():
                ws.sort(key=lambda w: w["x0"])
                # A wide blank (>= 15 pt; a space is ~3 pt, a justified space < 13 pt) that contains the
                # gutter separates the two columns, even when the gutter is not straight.
                gaps = [(b["x0"] - a["x1"], i) for i, (a, b) in enumerate(zip(ws, ws[1:]))
                        if a["x1"] - 4 <= gutter <= b["x0"] + 4]
                gap, cut = max(gaps, default=(0, -1))
                if gap >= 15:
                    left += ws[:cut + 1]
                    right += ws[cut + 1:]
                elif any(w["x0"] < gutter < w["x1"] for w in ws) or gaps:
                    # A word crosses the gutter, or two words stand on both sides of it with only a
                    # normal space between them: one full-width line (CERT Santé introduction, fixed
                    # at Étape 5: "basée sur l'utilisation … de" went to the right column).
                    full += ws
                else:
                    left += [w for w in ws if w["x1"] <= gutter]
                    right += [w for w in ws if w["x0"] >= gutter]
            right_bottom = max((w["bottom"] for w in right), default=0)
            after = [w for w in full if w["top"] > right_bottom]
            flows += [left + [w for w in full if w["top"] <= right_bottom], right, after]
        return [f for f in flows if f]

    # -- paragraphs ------------------------------------------------------- #
    def _paragraphs(self, lines: list[PdfLine], body: float, pitch: float) -> list[list[PdfLine]]:
        paras: list[list[PdfLine]] = []
        for ln in lines:
            prev = paras[-1][-1] if paras else None
            new = (prev is None
                   or ln.top - prev.top > 1.4 * pitch * max(1.0, ln.size / body)  # vertical gap
                   or ln.top < prev.top                           # going up (should not happen)
                   or abs(ln.size - prev.size) > 0.15 * body      # font size change (title / text)
                   or ln.text.lstrip().startswith(self.BULLETS))  # list item
            if new:
                paras.append([ln])
            else:
                paras[-1].append(ln)
        return paras

    def _to_block(self, para: list[PdfLine], body: float) -> Block:
        text = TextCleaner.join_lines([ln.text for ln in para], dehyphenate=True)
        n_words, letters = len(text.split()), sum(c.isalpha() for c in text)
        size = statistics.median(ln.size for ln in para)
        if letters >= 3 and n_words <= 20 and size >= 1.2 * body:
            return Block(text, heading=2)       # bigger font = title
        if letters >= 3 and n_words <= 12 and all(ln.bold for ln in para) and not text.endswith((".", ",", ";", ":")):
            return Block(text, heading=3)       # short bold paragraph = sub-title
        return Block(text)

    def _drop_decorations(self, blocks: list[Block]) -> list[Block]:
        """Remove level badges and chapter numerals; clean the badge columns of the annex titles."""
        kept = []
        for b in blocks:
            if self.DECORATION.fullmatch(b.text.strip()):
                self.stats.decorations_retirees += 1
                continue
            if b.heading:
                b.text = self.BADGE_COLUMNS.sub("", b.text)
            kept.append(b)
        return kept

    def parse(self, file: Path) -> list[CleanUnit]:
        import pdfplumber

        with pdfplumber.open(file) as pdf:
            pages = [self._read_page(p, i) for i, p in enumerate(pdf.pages, start=1)]

        all_lines = [ln for regions in pages for region in regions for ln in region]
        self.stats.set_raw(corpus.read_pdf(file))
        # Body font size = the most frequent size, weighted by text length.
        sizes = Counter()
        for ln in all_lines:
            sizes[round(ln.size * 2) / 2] += len(ln.text)
        body = sizes.most_common(1)[0][0] if sizes else 10.0
        pitches = [b.top - a.top for regions in pages for region in regions for a, b in zip(region, region[1:])
                   if abs(a.size - body) < 0.6 and abs(b.size - body) < 0.6 and 0 < b.top - a.top < 3 * body]
        pitch = statistics.median(pitches) if pitches else 1.2 * body

        keys = self.filter.repeated([[(ln.text, ln.edge) for region in regions for ln in region]
                                     for regions in pages])
        units = []
        in_toc = False
        for number, regions in enumerate(pages, start=1):
            blocks = []
            for region in regions:
                kept = []
                for ln in region:
                    # A page number has the size of the text. A huge number near the top of the
                    # page is a measure number (ANSSI hygiene guide, "2" in font size 50): its
                    # key "#" looks like a page number, but it must be kept.
                    if ln.label or (ln.text.strip().isdigit() and ln.size >= self.BIG_NUMBER_RATIO * body):
                        kept.append(ln)
                    elif HeaderFooterFilter.is_repeated(ln.text, ln.edge, keys):
                        self.stats.lignes_entete_pied += 1
                    elif ln.edge and TextCleaner.is_page_number(ln.text):
                        self.stats.numeros_page += 1
                    else:
                        kept.append(ln)
                # A very big number alone (ANSSI recommendation "4", font size 50) sits
                # between the two lines of its title and would cut it: take it out,
                # then glue it in front of the nearest paragraph (its title).
                big = [ln for ln in kept
                       if ln.label or (ln.text.strip().isdigit() and ln.size >= self.BIG_NUMBER_RATIO * body)]
                paras = self._paragraphs([ln for ln in kept if ln not in big], body, pitch)
                for num in big:
                    if paras:
                        target = min(paras, key=lambda p: abs(p[0].top - num.top))
                        target[0].text = f"{num.text.strip()} {target[0].text}"
                blocks += [self._to_block(p, body) for p in paras]
            blocks = self._drop_decorations([b for b in blocks if b.text])
            # Table of contents: a page titled "Sommaire" / "Table des matières", and the
            # following pages while most of their lines end with a page number. These
            # lines only repeat the titles: they would come up in every search.
            lines = [ln.text for region in regions for ln in region]
            ends_with_number = sum(bool(re.search(r"\s\d{1,3}$", t.strip())) for t in lines)
            toc_title = any(b.heading and self.TOC.fullmatch(b.text) for b in blocks)
            in_toc = toc_title or (in_toc and lines and ends_with_number >= 0.5 * len(lines))
            if in_toc:
                self.stats.sections_ignorees.append(f"sommaire p. {number}")
                blocks = []
            self.stats.titres_detectes += sum(b.heading > 0 for b in blocks)
            units.append(CleanUnit(number, True, None, blocks))
        return units


class TxtParser:
    """RFC text -> pages (classic RFC, cut on "\\f") or numbered sections (RFC v3).

    Removes the running header ("RFC 7208  Sender Policy Framework  April 2014")
    and footer ("Kitterman  Standards Track  [Page 17]"), drops the table of
    contents, keeps the paragraph structure (blank lines) and marks section titles.
    """

    HEADING = re.compile(r"^(?:(\d+(?:\.\d+)*)\.|Appendix [A-Z]\.|[A-Z](?:\.\d+)+\.)\s+\S")
    SKIP = re.compile(r"^(?:[\dA-Z]+(?:\.\d+)*\.\s+)?(table of contents|(?:normative |informative )?references|"
                      r"authors?' addresses|author's address|index)$", re.I)
    UNNUMBERED = {"abstract", "status of this memo", "copyright notice", "table of contents",
                  "acknowledgements", "acknowledgments", "authors' addresses", "author's address",
                  "contributors", "index", "normative references", "informative references"}

    def __init__(self, stats: ParseStats):
        self.stats = stats
        self.filter = HeaderFooterFilter()

    def _heading_level(self, line: str) -> int:
        """2 for "4.  Overview", 3 for "4.6.4.  DNS Lookup Limits", 0 for a normal line."""
        if not line or line[0].isspace() or "   " in line.strip() or len(line.split()) > 12:
            return 0
        clean = " ".join(line.split())
        if clean.casefold() in self.UNNUMBERED:
            return 2
        m = self.HEADING.match(clean)
        if not m:
            return 0
        number = m.group(1) or ""
        return 3 if number.count(".") >= 1 or re.match(r"^[A-Z]\.\d", clean) else 2

    def parse(self, file: Path) -> list[CleanUnit]:
        units = corpus.read_txt(file)
        paginated = corpus.is_paginated(units)
        self.stats.set_raw(units)
        page_lines = [u.text.splitlines() for u in units]
        # Header / footer = first 2 and last 2 non-empty lines of a page (edge zone).
        edges = [set(f[:2] + f[-2:]) if paginated else set()
                 for f in ([i for i, t in enumerate(lines) if t.strip()] for lines in page_lines)]
        keys = self.filter.repeated([[(t, i in e) for i, t in enumerate(lines)]
                                     for lines, e in zip(page_lines, edges)]) if paginated else (set(), set())

        out, skipping = [], False
        for unit, lines, edge_idx in zip(units, page_lines, edges):
            blocks, para = [], []

            def flush():
                if para and not skipping:
                    blocks.append(Block(TextCleaner.join_lines(para, dehyphenate=False)))
                para.clear()

            for i, line in enumerate(lines):
                if paginated and HeaderFooterFilter.is_repeated(line, i in edge_idx, keys):
                    self.stats.lignes_entete_pied += 1
                    continue
                level = self._heading_level(line)
                if level:
                    flush()
                    title = " ".join(line.split())
                    # Table of contents, reference lists, authors' addresses: lists of
                    # titles or links, not content (same idea as the HTML "Voir aussi").
                    skipping = bool(self.SKIP.match(title))
                    if skipping:
                        self.stats.sections_ignorees.append(title)
                    else:
                        blocks.append(Block(TextCleaner.normalize_line(title), heading=level))
                elif not line.strip():
                    flush()
                else:
                    para.append(line)
            flush()
            blocks = [b for b in blocks if b.text]
            self.stats.titres_detectes += sum(b.heading > 0 for b in blocks)
            titre = None if paginated else unit.label.split(" — ", 1)[1]
            out.append(CleanUnit(unit.index, paginated, titre, blocks))
        return out


class HtmlParser:
    """HTML -> sections between <h2> titles, main content only (BeautifulSoup + rules).

    Same section numbering as corpus.read_html. On top of it: removes Wikipedia
    edit links ("modifier le code"), note calls ("[12]"), tables of contents,
    navigation boxes, and the sections that are only lists of links or menus
    ("Notes et références", "Voir aussi", "Menu", "Pied de page"...).
    """

    NOISE = [".mw-editsection", "sup.reference", ".mw-cite-backlink", "#toc", ".toc", ".navbox",
             ".printfooter", ".catlinks", ".mw-jump-link", ".noprint", ".bandeau-portail",
             ".fr-breadcrumb", ".breadcrumb", ".fr-share", ".bandeau-container", ".homonymie", ".hatnote",
             "button"]
    SKIP_SECTION = re.compile(
        r"^(notes?( et r[ée]f[ée]rences)?|r[ée]f[ée]rences|voir aussi|liens? externes?|bibliographie|"
        r"articles connexes|menu|sommaire|pied de page.*|suivez-nous.*|nos supports.*)$", re.I)
    MARK = "␞"  # "␞", never present in the documents

    def __init__(self, stats: ParseStats):
        self.stats = stats

    @staticmethod
    def _inline_noise(text: str) -> str:
        text = re.sub(r"\[(?:\d+|[a-z]|note \d+|réf\. nécessaire|modifier[^\]]*|citation nécessaire|"
                      r"Quoi \?|Par qui \?|Lequel \?|Où \?|Quand \?)\]", "", text, flags=re.I)
        return TextCleaner.normalize_line(" ".join(text.split()))

    def parse(self, file: Path) -> list[CleanUnit]:
        from bs4 import BeautifulSoup

        self.stats.set_raw(corpus.read_html(file))
        soup = BeautifulSoup(file.read_bytes(), "lxml")
        h1 = soup.find("h1")
        doc_title = " ".join(h1.get_text(" ").split()) if h1 else None
        # Same preprocessing as corpus.read_html, so that <h2> number N is section N+1.
        for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg"]):
            tag.decompose()
        main = corpus._html_main(soup)
        titles = {}
        for i, h2 in enumerate(main.find_all("h2"), start=2):
            h2["data-section"] = str(i)
            titles[i] = self._inline_noise(h2.get_text(" "))  # before noise removal ("Menu" is a button)
        for selector in self.NOISE:  # removed AFTER numbering: numbers never move
            for tag in main.select(selector):
                tag.decompose()
        # A table row becomes ONE line "cell | cell" (as for DOCX), not one line per cell.
        for tr in main.find_all("tr"):
            cells = [" ".join(c.get_text(" ").split()) for c in tr.find_all(["td", "th"])]
            tr.replace_with(" | ".join(c for c in cells if c) + "\n")

        for tag in main.find_all(corpus._HTML_BLOCKS):
            tag.append("\n")
        for h in main.find_all(["h2", "h3", "h4"]):
            title = self._inline_noise(h.get_text(" "))
            if h.name == "h2":
                titles[int(h["data-section"])] = titles[int(h["data-section"])] or title
                h.replace_with(f"\n{self.MARK}{h['data-section']}{self.MARK}\n")
            else:
                h.replace_with(f"\n{self.MARK}H{title}\n")
        parts = re.split(rf"{self.MARK}(\d+){self.MARK}", main.get_text(""))
        sections = [(1, doc_title, parts[0])] + [(int(n), titles[int(n)], body)
                                                 for n, body in zip(parts[1::2], parts[2::2])]
        units = []
        for number, title, body in sections:
            if title and self.SKIP_SECTION.match(title.strip()):
                self.stats.sections_ignorees.append(title)
                continue
            blocks = []
            for line in body.splitlines():
                if line.startswith(f"{self.MARK}H"):
                    blocks.append(Block(line[2:].strip(), heading=3))
                elif (text := self._inline_noise(line)):
                    blocks.append(Block(text))
            if number > 1 and title:
                blocks.insert(0, Block(title, heading=2))
            blocks = [b for b in blocks if b.text]
            self.stats.titres_detectes += sum(b.heading > 0 for b in blocks)
            if any(not b.heading for b in blocks):
                units.append(CleanUnit(number, False, title, blocks))
        return units


class DocxParser:
    """DOCX -> sections between titles (same numbering as corpus.read_docx).

    Text boxes are stored 2 or 3 times in a .docx (modern version + fallback
    for old Word versions): a paragraph already seen in the document is skipped.
    A file without any title (docx05) gives one section; Étape 3 cuts it by paragraphs.
    """

    def __init__(self, stats: ParseStats):
        self.stats = stats

    def parse(self, file: Path) -> list[CleanUnit]:
        import docx
        from docx.table import Table

        self.stats.set_raw(corpus.read_docx(file))
        document = docx.Document(str(file))
        units = [CleanUnit(1, False, None)]
        seen: set[str] = set()

        def add(text: str, heading: int = 0):
            text = TextCleaner.normalize_line(text)
            key = text.casefold()
            if not text:
                return
            if len(text) > 20 and key in seen:
                self.stats.paragraphes_doublons += 1
                return
            seen.add(key)
            units[-1].blocks.append(Block(text, heading))

        for block in corpus._docx_blocks(document):
            if isinstance(block, Table):
                for row in block.rows:
                    cells = []
                    for cell in row.cells:
                        t = " ".join(cell.text.split())
                        if t and (not cells or cells[-1] != t):
                            cells.append(t)
                    if cells:
                        add(" | ".join(cells))
            elif corpus._is_docx_heading(block):
                title = " ".join(block.text.split())
                units.append(CleanUnit(len(units) + 1, False, title))
                units[-1].blocks.append(Block(TextCleaner.normalize_line(title), heading=2))
                self.stats.titres_detectes += 1
            elif block.text.strip():
                add(block.text)
        return [u for u in units if any(not b.heading for b in u.blocks)]


PARSERS = {"pdf": PdfParser, "txt": TxtParser, "html": HtmlParser, "docx": DocxParser}


# --------------------------------------------------------------------------- #
# Step 4: export
# --------------------------------------------------------------------------- #
def parse_document(entry: dict, today: str | None = None) -> tuple[dict, ParseStats]:
    """Parse one entry of sources.json -> (JSON document of data/clean, statistics)."""
    file = PROJECT_ROOT / entry["fichier"]
    stats = ParseStats()
    units = PARSERS[entry["format"]](stats).parse(file)
    texte = "\n\n".join(u.text for u in units if u.text)
    paginated = bool(units) and units[0].paginated
    doc = {
        # Fields of the course example sheet (Étape 2)
        "source": file.name,
        "format": entry["format"],
        "date_traitement": today or date.today().isoformat(),
        "nb_caracteres": len(texte),
        "texte": texte,
        # Our additions: the catalogue id, the language, and the locations to cite
        "id": entry["id"],
        "titre_document": entry["titre"],
        "langue": entry["langue"],
        "pages" if paginated else "sections": [u.to_json() for u in units if u.text],
    }
    return doc, stats


def clean_path(entry_or_source: dict | str) -> Path:
    """data/clean/<file name without extension>.json"""
    name = entry_or_source["fichier"] if isinstance(entry_or_source, dict) else entry_or_source
    return path("clean") / f"{Path(name).stem}.json"


def load_clean(entry: dict) -> dict:
    return json.loads(clean_path(entry).read_text(encoding="utf-8"))


def locations(doc: dict) -> list[dict]:
    """The pages or the sections of a cleaned document."""
    return doc.get("pages") or doc.get("sections") or []


def parse_corpus(only: list[str] | None = None, today: str | None = None) -> list[dict]:
    """Parse every valid document of sources.json, write data/clean/*.json.

    Returns one summary row per document (written to data/audit/parsing.json by scripts/parse.py).
    """
    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    out_dir = path("clean")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for entry in sources:
        if entry["statut"] != "valide" or (only and entry["id"] not in only):
            continue
        doc, stats = parse_document(entry, today)
        clean_path(entry).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        rows.append({
            "id": entry["id"], "source": doc["source"], "format": doc["format"],
            "nb_unites": len(locations(doc)),
            "type_unite": "page" if "pages" in doc else "section",
            "caracteres_bruts": stats.caracteres_bruts, "caracteres_propres": doc["nb_caracteres"],
            "lignes_entete_pied_supprimees": stats.lignes_entete_pied,
            "numeros_page_supprimes": stats.numeros_page,
            "pages_deux_colonnes": stats.pages_deux_colonnes,
            "paragraphes_doublons_supprimes": stats.paragraphes_doublons,
            "sections_ignorees": stats.sections_ignorees,
            "titres_detectes": stats.titres_detectes,
            "mots_colles_bruts": stats.mots_colles_bruts,
            "decorations_retirees": stats.decorations_retirees,
            "mots_colles_propres": len(GLUED.findall(doc["texte"])),
            "paragraphes": sum(len(re.split(r"\n\s*\n", u["texte"])) for u in locations(doc)),
        })
    return rows

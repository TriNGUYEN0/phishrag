"""Tests of Étape 2 (parsing and cleaning), run with: pytest.

Two kinds of tests:
    - unit tests of the cleaning rules, on small hand-made texts (no data needed);
    - tests of the real output data/clean/*.json (skipped if scripts/parse.py was not run).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phishrag.corpus import normalize_for_match, read_units  # noqa: E402
from phishrag.parsing import (REQUIRED_FIELDS, Block, HeaderFooterFilter, PdfParser, TextCleaner,  # noqa: E402
                              TxtParser, ParseStats, clean_path, find_column_split, locations)

SOURCES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
VALID = [e for e in SOURCES if e["statut"] == "valide"]
CLEAN = ROOT / "data" / "clean"
needs_clean = pytest.mark.skipif(not CLEAN.is_dir() or not any(CLEAN.glob("*.json")),
                                 reason="data/clean absent : lancer scripts/parse.py")


def entry(doc_id: str) -> dict:
    return next(e for e in VALID if e["id"] == doc_id)


def clean_doc(doc_id: str) -> dict:
    return json.loads(clean_path(entry(doc_id)).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# Unit tests of the cleaning rules
# --------------------------------------------------------------------------- #
def test_clean_example_of_the_course_sheet():
    """The AVANT / APRÈS example of the course sheet (Étape 2) gives the expected text."""
    lines = ["Le volume prévu pour le solaire pho-", "tovoltaïque atteint 20 GW en 2030,",
             "soit  une hausse de 15 %."]
    assert TextCleaner.join_lines(lines) == \
        "Le volume prévu pour le solaire photovoltaïque atteint 20 GW en 2030, soit une hausse de 15 %."


def test_rfc_hyphen_is_kept():
    """RFCs are never hyphenated by their tool: a final hyphen is a real one."""
    assert TextCleaner.join_lines(["a non-", "zero value"], dehyphenate=False) == "a non-zero value"
    assert TextCleaner.join_lines(["DKIM-", "Signature"]) == "DKIM- Signature"  # upper case: not a cut word


def test_normalize_line():
    assert TextCleaner.normalize_line("300(cid:31)000 euros") == "300 000 euros"
    assert TextCleaner.normalize_line("téléphone(cid:28): aucune") == "téléphone : aucune"
    assert TextCleaner.normalize_line("Sommaire ........ 12") == "Sommaire 12"
    assert TextCleaner.normalize_line("ﬁchier  sécurisé") == "fichier sécurisé"


@pytest.mark.parametrize("line", ["12", "3/46", "Page 3 / 12", " 8 ", "- 4 -"])
def test_page_numbers_are_detected(line):
    assert TextCleaner.is_page_number(line)


@pytest.mark.parametrize("line", ["R48", "70 %", "2. Requirements", "Article 226-18"])
def test_real_content_is_not_a_page_number(line):
    assert not TextCleaner.is_page_number(line)


def test_header_footer_on_half_of_the_pages():
    """Rule of the course example: a line on >= 50 % of the pages is removed."""
    pages = [[("RFC 7208   SPF   April 2014", True), (f"text of page {i}", False),
              (f"Kitterman   Standards Track   [Page {i}]", True)] for i in range(1, 5)]
    pages[0][0] = ("Internet Engineering Task Force", True)  # first page has no running header
    keys = HeaderFooterFilter().repeated(pages)
    assert HeaderFooterFilter.is_repeated("RFC 7208   SPF   April 2014", True, keys)       # 3 pages / 4
    assert HeaderFooterFilter.is_repeated("Kitterman Standards Track [Page 9]", True, keys)  # digits ignored
    assert not HeaderFooterFilter.is_repeated("text of page 2", False, keys)
    assert not HeaderFooterFilter.is_repeated("Kitterman Standards Track [Page 9]", False, keys), \
        "lines that differ only by digits are removed only in the top/bottom zone"


def test_header_footer_needs_two_pages():
    assert HeaderFooterFilter().repeated([[("only one page", True)]]) == (set(), set())


def _words(x_ranges, rows=30, height=10):
    """Fake words: one word per x range on each row."""
    return [(x0, x1, 100 + r * height) for r in range(rows) for x0, x1 in x_ranges]


def test_two_columns_are_detected():
    boxes = _words([(50, 120), (125, 270), (330, 420), (425, 540)], rows=40)  # 160 words
    split = find_column_split(boxes, 600)
    assert split is not None and 270 < split < 330


def test_single_column_is_not_split():
    # Words with normal spaces (5 points) across the whole width
    boxes = _words([(50 + i * 45, 90 + i * 45) for i in range(11)])
    assert find_column_split(boxes, 600) is None


def test_cover_page_with_few_words_is_not_split():
    assert find_column_split(_words([(50, 120), (330, 420)], rows=5), 600) is None


@pytest.mark.parametrize("line, level", [
    ("4.  Overview and Key Concepts", 2), ("4.6.4.  DNS Lookup Limits", 3), ("Abstract", 2),
    ("Appendix A.  Technology Considerations", 2), ("A.6.  Removal of the \"pct\" Tag", 3),
    ("   SPF implementations MUST limit", 0), ("2014 is the year", 0),
    ("Internet Engineering Task Force (IETF)                    S. Kitterman", 0),
])
def test_rfc_heading_levels(line, level):
    assert TxtParser(ParseStats())._heading_level(line) == level


# --------------------------------------------------------------------------- #
# Tests of the real output (data/clean)
# --------------------------------------------------------------------------- #
@needs_clean
def test_one_json_per_valid_document():
    expected = {clean_path(e).name for e in VALID}
    present = {p.name for p in CLEAN.glob("*.json")}
    assert expected <= present, f"manquants : {sorted(expected - present)}"


@needs_clean
@pytest.mark.parametrize("e", VALID, ids=lambda e: e["id"])
def test_json_fields(e):
    doc = json.loads(clean_path(e).read_text(encoding="utf-8"))
    missing = [f for f in REQUIRED_FIELDS if f not in doc]
    assert not missing, f"champs manquants : {missing}"
    assert doc["source"] == Path(e["fichier"]).name
    assert doc["format"] == e["format"]
    date.fromisoformat(doc["date_traitement"])  # raises if the date is not AAAA-MM-JJ
    assert doc["nb_caracteres"] == len(doc["texte"]) > 500
    assert ("pages" in doc) != ("sections" in doc), "soit pages, soit sections"
    for u in locations(doc):
        assert u["texte"].strip() and set(u) >= {"page", "titre", "texte"}


@needs_clean
@pytest.mark.parametrize("e", VALID, ids=lambda e: e["id"])
def test_locations_keep_the_numbering_of_etape1(e):
    """Page / section numbers must be those of phishrag.corpus (citations of the questions)."""
    doc = json.loads(clean_path(e).read_text(encoding="utf-8"))
    n_units = len(read_units(ROOT / e["fichier"], e["format"]))
    key = "page" if "pages" in doc else "section"
    numbers = [u[key] for u in locations(doc)]
    assert numbers == sorted(set(numbers)) and 1 <= numbers[0] and numbers[-1] <= n_units


@needs_clean
@pytest.mark.parametrize("e", VALID, ids=lambda e: e["id"])
def test_no_extraction_noise_left(e):
    text = json.loads(clean_path(e).read_text(encoding="utf-8"))["texte"]
    assert "(cid:" not in text
    assert "modifier le code" not in text
    assert not re.search(r"\.{4,}", text), "points de conduite"
    assert "\n\n\n" not in text


@needs_clean
def test_validation_quotes_still_found_in_clean_data():
    """Every question keeps its answer at the same page / section after cleaning."""
    from verify_questions import verify_clean

    errors, report = verify_clean()
    assert not errors, "\n".join(errors)
    questions = json.loads((ROOT / "data" / "eval" / "questions.json").read_text(encoding="utf-8"))
    n_quotes = sum(len(q["extrait_exact"]) if isinstance(q["extrait_exact"], list) else 1
                   for q in questions if q["extrait_exact"])
    assert n_quotes >= 12 and len(report) == n_quotes  # Étape 1: 12 quotes; Étape 3: + the complementary questions


@needs_clean
def test_two_column_sheet_is_read_column_by_column():
    """Cybermalveillance sheet: the raw extraction mixes both columns, the clean text does not."""
    sentence = ("L’hameçonnage (phishing en anglais) est une technique frauduleuse destinée à leurrer "
                "l’internaute pour l’inciter à communiquer des données personnelles")
    raw_page = read_units(ROOT / entry("pdf01")["fichier"], "pdf")[0].text
    clean_page = clean_doc("pdf01")["pages"][0]["texte"]
    assert normalize_for_match(sentence) not in normalize_for_match(raw_page)
    assert sentence in clean_page


@needs_clean
@pytest.mark.parametrize("doc_id", ["pdf05", "pdf07", "pdf10"])
def test_missing_spaces_are_fixed(doc_id):
    """ANSSI / CERT-FR PDFs: 'Agencenationaledelasécurité' must become separate words."""
    text = clean_doc(doc_id)["texte"]
    glued = re.findall(r"[^\W\d_]{25,}", text)
    assert len(glued) <= 2, glued[:5]


@needs_clean
def test_duplicated_text_boxes_are_removed():
    paragraphs = [p for p in clean_doc("docx06")["texte"].split("\n\n") if len(p) > 20]
    assert len(paragraphs) == len(set(paragraphs))


@needs_clean
def test_wikipedia_reference_sections_are_dropped():
    titles = [s["titre"] for s in clean_doc("html01")["sections"]]
    assert "Notes et références" not in titles and "Voir aussi" not in titles
    assert not re.search(r"\[\d+\]", clean_doc("html01")["texte"]), "appels de note [12]"


@needs_clean
def test_parsing_summary_is_complete():
    rows = json.loads((ROOT / "data" / "audit" / "parsing.json").read_text(encoding="utf-8"))
    assert {r["id"] for r in rows} == {e["id"] for e in VALID}


# --------------------------------------------------------------------------- #
# Fixes made during Étape 3 (after reading random passages)
# --------------------------------------------------------------------------- #
def test_alternating_footer_of_printed_guides():
    """'38 – TITRE' on even pages and 'TITRE – 49' on odd pages: each is on ~half of the pages."""
    pages = []
    for i in range(1, 11):
        footer = f"{i} – GUIDE ANSSI" if i % 2 == 0 else f"GUIDE ANSSI – {i}"
        pages.append([(f"contenu {i}", False), (footer, True)])
    pages[3][1] = ("autre chose", True)  # even pages: 4 / 5 have the footer, odd pages: 5 / 5
    keys = HeaderFooterFilter().repeated(pages)
    assert HeaderFooterFilter.is_repeated("12 – GUIDE ANSSI", True, keys)
    assert HeaderFooterFilter.is_repeated("GUIDE ANSSI – 13", True, keys)


def test_spaced_dot_leaders():
    assert TextCleaner.normalize_line("5.5 Disponibilité . . . . . . . . 49") == "5.5 Disponibilité 49"


@pytest.mark.parametrize("title, skipped", [
    ("Table of Contents", True), ("15. References", True), ("15.2. Informative References", True),
    ("Authors' Addresses", True), ("Author's Address", True), ("4.6.4. DNS Lookup Limits", False),
    ("Appendix A. Technology Considerations", False),
])
def test_rfc_sections_without_content_are_skipped(title, skipped):
    assert bool(TxtParser.SKIP.match(title)) == skipped


# --------------------------------------------------------------------------- #
# Fix made at the start of Étape 4 (ANSSI hygiene guide, pdf04)
# --------------------------------------------------------------------------- #
def _chars(text: str, sizes: list[float]) -> list[dict]:
    return [{"text": t, "size": s} for t, s in zip(text, sizes)]


def test_big_measure_number_is_split_from_its_title_line():
    # "1 opérationnelles": the "1" is in font size 50, the title in size 15
    number, rest = PdfParser._split_label(_chars("1opé", [50, 15, 15, 15]))
    assert number == "1" and "".join(c["text"] for c in rest) == "opé"
    number, rest = PdfParser._split_label(_chars("27dep", [50, 50, 15, 15, 15]))
    assert number == "27"


def test_small_recommendation_label_is_split_from_its_title_line():
    # CERT-FR cloud report: "R34" in size 12 bold, next to the 2nd title line in size 17.9
    label, rest = PdfParser._split_label(_chars("R34des", [12, 12, 12, 17.9, 17.9, 17.9]))
    assert label == "R34" and "".join(c["text"] for c in rest) == "des"


@pytest.mark.parametrize("text, sizes", [("12mai", [10] * 5), ("2024", [15] * 4), ("3x", [11, 10]),
                                         ("R33Le", [12, 12, 12, 10.9, 10.9]), ("Rapport", [20] + [12] * 6)])
def test_normal_numbers_are_not_split(text, sizes):
    assert PdfParser._split_label(_chars(text, sizes))[0] == ""


def test_label_needs_a_visible_gap():
    chars = [{"text": t, "size": s, "x0": x, "x1": x + 6} for t, s, x in [("R", 12, 80), ("3", 12, 86), ("d", 18, 93)]]
    assert PdfParser._split_label(chars)[0] == ""                     # 1 point: same word
    chars[2]["x0"] = 137
    assert PdfParser._split_label(chars)[0] == "R3"


def test_badges_and_chapter_numerals_are_dropped():
    parser = PdfParser(ParseStats())
    blocks = [Block("/ sTANDARD", 3), Block("/RENFORcé", 3), Block("III", 3), Block("VII", 2), Block("I"),
              Block("I - Sensibiliser et former sTANDARD RENFORcé", 2), Block("Recommandation renforcée", 3),
              Block("Le niveau standard suffit.")]
    kept = parser._drop_decorations(blocks)
    assert [b.text for b in kept] == ["I - Sensibiliser et former", "Recommandation renforcée",
                                      "Le niveau standard suffit."]
    assert parser.stats.decorations_retirees == 5


@needs_clean
def test_hygiene_guide_titles_are_clean():
    titles = [m.group(1) for p in clean_doc("pdf04")["pages"]
              for m in re.finditer(r"(?m)^#{2,3} (.+)$", p["texte"])]
    assert not [t for t in titles if re.fullmatch(r"/?\s*(standard|renforc[ée])|[IVX]{1,4}", t, re.I)]
    numbered = {int(m.group(1)) for t in titles if (m := re.match(r"(\d{1,2}) [A-ZÀ-Ý]", t))}
    assert numbered == set(range(1, 43))  # the 42 measures, each number in front of its title

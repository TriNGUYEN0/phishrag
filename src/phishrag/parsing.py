"""Étape 2 — Parsing et prétraitement (stub).

Entry point planned: `python scripts/parse.py` (name of the course example),
data/raw/ -> data/clean/ (one JSON file per document).

Output format (fields of the course example + the location list we need to cite sources):
    {
      "source": "anssi_guide-interconnexion-internet_2020.pdf",   # original file name
      "format": "pdf",
      "date_traitement": "2026-11-12",                            # date of the parsing run
      "nb_caracteres": 48213,
      "texte": "full cleaned text ...",
      "pages": [ {"page": 51, "titre": null, "texte": "..."}, ... ]       # PDF, paginated RFC
      # or
      "sections": [ {"page": null, "titre": "Principe", "texte": "..."}, ... ]  # HTML, DOCX, RFC 9989
    }
Location numbering (page / section) MUST reuse `phishrag.corpus.read_units`, so
that the validation questions (data/eval/questions.json) stay valid.

Cleaning to implement (and compare, see docs/CHOIX.md):
    - header/footer removal: a line present on >= 50 % of the pages of a PDF is
      removed (rule of the course example, done in read_pdf);
    - end-of-line hyphenation ("pho-\\ntovoltaïque" -> "photovoltaïque");
    - isolated page numbers, multiple spaces, line breaks inside sentences;
    - "(cid:NN)" glyphs, missing spaces (CERT-FR / ANSSI PDFs), dot leaders;
    - two-column PDFs of Cybermalveillance (fiches réflexes): read each column
      separately (pdfplumber crop of the left / right half) instead of the
      interleaved lines we get today;
    - HTML: compare BeautifulSoup + rules with trafilatura (main content only);
    - DOCX: text boxes read three times (docx06), no heading styles (docx05).

TODO (Étape 2):
    - [ ] scripts/parse.py + functions here, one reader per format
    - [ ] data/clean/<file>.json for each valid document of sources.json
    - [ ] pytest: every JSON has source, format, date_traitement, nb_caracteres,
          texte, and pages/sections; each question quote is still found
"""


def parse_corpus() -> None:
    """Parse every valid document listed in sources.json (TODO Étape 2)."""
    raise NotImplementedError("Étape 2")

"""Tests of the Étape 1 corpus (run with: pytest).

They protect the course rules: if someone removes a document, edits a file by
hand or forgets a licence, the test suite fails.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phishrag.corpus import normalize_for_match, read_units, sha256_file, sniff_format, text_fingerprint  # noqa: E402

SOURCES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
VALID = [e for e in SOURCES if e["statut"] == "valide"]
REQUIRED_FIELDS = ["id", "fichier", "titre", "editeur", "url", "date_telechargement", "licence",
                   "format", "langue", "nb_pages", "nb_sections", "taille_octets", "sha256",
                   "sha256_texte", "texte_extractible", "statut", "remarques"]


def test_at_least_20_valid_documents():
    assert len(VALID) >= 20, f"seulement {len(VALID)} documents valides"


def test_all_four_formats_present():
    formats = {e["format"] for e in VALID}
    assert formats == {"pdf", "html", "docx", "txt"}, formats


def test_at_least_two_docx():
    assert sum(e["format"] == "docx" for e in VALID) >= 2


@pytest.mark.parametrize("entry", SOURCES, ids=lambda e: e["id"])
def test_schema_fields_present(entry):
    missing = [f for f in REQUIRED_FIELDS if f not in entry]
    assert not missing, f"champs manquants : {missing}"
    assert entry["statut"] in ("valide", "rejete")


@pytest.mark.parametrize("entry", SOURCES, ids=lambda e: e["id"])
def test_file_exists(entry):
    assert (ROOT / entry["fichier"]).is_file()


@pytest.mark.parametrize("entry", SOURCES, ids=lambda e: e["id"])
def test_sha256_matches(entry):
    """Same bytes as recorded; for a re-downloaded live HTML page, same extracted text."""
    file = ROOT / entry["fichier"]
    if sha256_file(file) == entry["sha256"]:
        return
    assert entry["format"] == "html", "fichier statique modifié (PDF, TXT ou DOCX)"
    assert text_fingerprint(file, "html") == entry["sha256_texte"], "texte de la page HTML modifié"


@pytest.mark.parametrize("entry", SOURCES, ids=lambda e: e["id"])
def test_licence_not_empty(entry):
    assert entry["licence"] and entry["licence"].strip(), "licence vide"


@pytest.mark.parametrize("entry", VALID, ids=lambda e: e["id"])
def test_real_format_matches_extension(entry):
    file = ROOT / entry["fichier"]
    assert sniff_format(file) == entry["format"] == file.suffix.lstrip(".")


def test_ids_and_files_unique():
    assert len({e["id"] for e in SOURCES}) == len(SOURCES)
    assert len({e["fichier"] for e in SOURCES}) == len(SOURCES)
    assert len({e["sha256"] for e in VALID}) == len(VALID), "doublon exact parmi les documents valides"


def test_validation_questions_are_grounded():
    """Every quote of data/eval/questions.json is found at the declared page/section."""
    from verify_questions import verify

    errors, _ = verify()
    assert not errors, "\n".join(errors)


def test_readable_copies_are_up_to_date():
    """sources.csv and questions.md must be regenerated after any change of the JSON files."""
    from export_readable import expected_outputs

    for target, content in expected_outputs().items():
        assert target.exists(), f"{target.name} manquant : lancer scripts/export_readable.py"
        assert target.read_text(encoding="utf-8") == content, \
            f"{target.name} n'est plus à jour : lancer scripts/export_readable.py"


def test_quote_check_detects_a_wrong_quote():
    """Negative control: an invented sentence must NOT be found (the check is not trivially true)."""
    entry = next(e for e in VALID if e["id"] == "pdf03")
    page2 = read_units(ROOT / entry["fichier"], "pdf")[1].text
    assert normalize_for_match("en augmentation de 70 %") in normalize_for_match(page2)
    assert normalize_for_match("en augmentation de 71 %") not in normalize_for_match(page2)

"""Check the validation questions against the real documents.

Official rule (docs/00_consignes): 10 questions whose answer is EXPLICITLY in the
corpus. We add one bonus question (Q11, type "bonus_hors_corpus") whose answer
is NOT in the corpus, to test that the assistant refuses to answer.
Since Étape 3, complementary questions (Q12...; field "serie": "complementaire") make the
hit@K measure more stable; they follow the same rules (quote at the declared page/section).

Usage:
    python scripts/verify_questions.py           # quotes in data/raw (Étape 1)
    python scripts/verify_questions.py --clean   # quotes in data/clean (Étape 2, after parse.py)

For every question:
    - each `extrait_exact` must appear in the declared file AND in the declared
      page/section (same numbering as phishrag.corpus, i.e. as the future RAG);
    - each quote is at most 40 words;
    - the source file must be a valid document of sources.json;
    - for the bonus out-of-corpus question, none of `termes_absents` may appear
      anywhere in the valid corpus (otherwise the question is not really
      out of corpus).
The distribution of the official question types (7 / 2 / 1 + 1 bonus) is also checked;
a complementary question must have one of the three in-corpus types.

Matching is done after normalisation (whitespace removed, typographic quotes
unified) because PDF extraction breaks lines and sometimes drops spaces.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import path  # noqa: E402
from phishrag.corpus import find_unit, normalize_for_match, parse_location, read_units  # noqa: E402

EXPECTED_TYPES = {"factuelle": 7, "multi-documents": 2, "definition": 1, "bonus_hors_corpus": 1}
OUT_OF_CORPUS = "bonus_hors_corpus"
COMPLEMENTARY = "complementaire"  # value of the field "serie" of the questions added at Étape 3
MAX_WORDS = 40


@lru_cache(maxsize=None)
def units_of(fichier: str, fmt: str):
    """Read each document once, even if several questions use it."""
    return read_units(ROOT / fichier, fmt)


def as_list(value):
    return value if isinstance(value, list) else [value]


def verify() -> tuple[list[str], list[str]]:
    """Return (errors, report lines)."""
    questions = json.loads(path("questions").read_text(encoding="utf-8"))
    sources = {e["fichier"]: e for e in json.loads(path("sources").read_text(encoding="utf-8"))}
    valid = [e for e in sources.values() if e["statut"] == "valide"]
    errors, report = [], []

    official = [q for q in questions if q.get("serie") != COMPLEMENTARY]
    types = Counter(q["type"] for q in official)
    if len(official) != 11 or dict(types) != EXPECTED_TYPES:
        errors.append(f"répartition des types incorrecte : {dict(types)} (attendu {EXPECTED_TYPES})")
    in_corpus = set(EXPECTED_TYPES) - {OUT_OF_CORPUS}
    for q in questions:
        if q.get("serie") == COMPLEMENTARY and q["type"] not in in_corpus:
            errors.append(f"{q['id']}: une question complémentaire doit être de type {sorted(in_corpus)}")
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        errors.append("identifiants de questions en double")

    for q in questions:
        if q["type"] == OUT_OF_CORPUS:
            for term in q.get("termes_absents", []):
                hits = [e["id"] for e in valid
                        if term.casefold() in "\n".join(u.text for u in units_of(e["fichier"], e["format"])).casefold()]
                if hits:
                    errors.append(f"{q['id']}: « {term} » apparaît dans {hits}")
                else:
                    report.append(f"{q['id']}: OK — « {term} » absent des {len(valid)} documents valides")
            continue

        triples = zip(as_list(q["fichier_source"]), as_list(q["page_ou_section"]), as_list(q["extrait_exact"]))
        for fichier, location, quote in triples:
            entry = sources.get(fichier)
            if entry is None or entry["statut"] != "valide":
                errors.append(f"{q['id']}: {fichier} absent de sources.json ou non valide")
                continue
            n_words = len(quote.split())
            if n_words > MAX_WORDS:
                errors.append(f"{q['id']}: extrait de {n_words} mots (> {MAX_WORDS})")
            kind, number = parse_location(location)
            units = units_of(fichier, entry["format"])
            unit = find_unit(units, number)
            needle = normalize_for_match(quote)
            if unit is not None and needle in normalize_for_match(unit.text):
                report.append(f"{q['id']}: OK — extrait trouvé dans {Path(fichier).name}, {unit.label}")
                continue
            # Help the author: where is the quote, if anywhere?
            elsewhere = [u.label for u in units if needle in normalize_for_match(u.text)]
            errors.append(f"{q['id']}: extrait introuvable dans {Path(fichier).name} ({location})"
                          + (f" ; trouvé dans : {elsewhere}" if elsewhere else " ; absent du document"))
    return errors, report


def verify_clean() -> tuple[list[str], list[str]]:
    """Étape 2: the same quotes must be found in data/clean/*.json, at the same page/section.

    Title marks of the cleaned Markdown ("## ") are ignored by the comparison:
    they are layout, not words of the document.
    """
    from phishrag.parsing import clean_path, locations

    questions = json.loads(path("questions").read_text(encoding="utf-8"))
    errors, report = [], []
    for q in questions:
        if q["type"] == OUT_OF_CORPUS:
            continue
        for fichier, location, quote in zip(as_list(q["fichier_source"]), as_list(q["page_ou_section"]),
                                            as_list(q["extrait_exact"])):
            file = clean_path(fichier)
            if not file.exists():
                errors.append(f"{q['id']}: {file.name} absent (lancer scripts/parse.py)")
                continue
            doc = json.loads(file.read_text(encoding="utf-8"))
            kind, number = parse_location(location)
            key = "page" if "pages" in doc else "section"
            needle = normalize_for_match(quote)

            def norm(text: str) -> str:
                return normalize_for_match(re.sub(r"(?m)^#{2,3} ", "", text))

            unit = next((u for u in locations(doc) if u[key] == number), None)
            if unit is not None and needle in norm(unit["texte"]):
                report.append(f"{q['id']}: OK — {doc['source']}, {key} {number}")
                continue
            elsewhere = [u[key] for u in locations(doc) if needle in norm(u["texte"])]
            errors.append(f"{q['id']}: extrait introuvable dans data/clean/{file.name} ({location})"
                          + (f" ; trouvé {key} {elsewhere}" if elsewhere else ""))
    return errors, report


def main() -> int:
    if "--clean" in sys.argv:  # Étape 2: check data/clean instead of data/raw
        errors, report = verify_clean()
    else:
        errors, report = verify()
    for line in report:
        print(line)
    for line in errors:
        print("ERREUR", line)
    print(f"\n{'Toutes les vérifications passent' if not errors else f'{len(errors)} erreur(s)'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

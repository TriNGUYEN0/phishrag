"""Étape 2 — Parse the whole corpus: data/raw/ -> data/clean/ (one JSON per document).

Usage:
    python scripts/parse.py                 # every valid document of sources.json
    python scripts/parse.py --only pdf01    # one document (several ids allowed)

Writes:
    data/clean/<file name>.json   source, format, date_traitement, nb_caracteres, texte + pages/sections
    data/audit/parsing.json       what the cleaning changed, document by document (versioned in Git)
Then checks that the 10 validation quotes are still found at the right page/section.
The work itself is done in src/phishrag/parsing.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from phishrag.config import path  # noqa: E402
from phishrag.parsing import parse_corpus  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="*", help="ids de sources.json à traiter (défaut : tous)")
    args = parser.parse_args()

    start = time.perf_counter()
    rows = parse_corpus(only=args.only)
    elapsed = time.perf_counter() - start
    for r in rows:
        extra = []
        if r["pages_deux_colonnes"]:
            extra.append(f"2 colonnes p.{r['pages_deux_colonnes']}")
        if r["lignes_entete_pied_supprimees"]:
            extra.append(f"{r['lignes_entete_pied_supprimees']} lignes en-tête/pied")
        if r["sections_ignorees"]:
            extra.append(f"sections ignorées : {', '.join(r['sections_ignorees'])}")
        if r["paragraphes_doublons_supprimes"]:
            extra.append(f"{r['paragraphes_doublons_supprimes']} doublons")
        print(f"{r['id']:7} {r['format']:4} {r['nb_unites']:3} {r['type_unite']}(s) "
              f"{r['caracteres_bruts']:7} -> {r['caracteres_propres']:7} car.  {' ; '.join(extra)}")
    print(f"\n{len(rows)} documents écrits dans {path('clean').relative_to(ROOT)} en {elapsed:.1f} s")

    if not args.only:  # the summary file describes the whole corpus only
        out = path("audit") / "parsing.json"
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Résumé : {out.relative_to(ROOT)}")

    from verify_questions import verify_clean

    errors, report = verify_clean()
    print("\nExtraits des questions dans data/clean :")
    for line in report + [f"ERREUR {e}" for e in errors]:
        print("  " + line)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

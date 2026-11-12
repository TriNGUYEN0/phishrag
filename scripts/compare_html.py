"""Étape 2 — Compare two ways to keep only the main content of an HTML page.

    A. BeautifulSoup + our rules  (phishrag.parsing.HtmlParser, the one we use)
    B. trafilatura                (tool of the course example sheet, Étape 2)

Usage:
    python scripts/compare_html.py      -> prints a table, writes data/audit/comparaison_html.json

Criteria, measured on the 9 HTML pages of the corpus:
    - characters kept;
    - can we still cite a SECTION? (number of <h2> sections we can locate);
    - are the quotes of the validation questions (Q08, Q09, Q10) still in the text?
    - boilerplate left (menus, "modifier le code", reference lists, social links).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import PROJECT_ROOT, path  # noqa: E402
from phishrag.corpus import normalize_for_match  # noqa: E402
from phishrag.parsing import HtmlParser, ParseStats  # noqa: E402

# Text that shows that boilerplate (not content) is still there.
BOILERPLATE = ["modifier le code", "Notes et références", "Voir aussi", "Suivez-nous", "Pied de page",
               "Menu", "References", "Liens externes", "Abonnez-vous", "Partager"]


def quotes_by_file() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for q in json.loads(path("questions").read_text(encoding="utf-8")):
        files = q["fichier_source"] if isinstance(q["fichier_source"], list) else [q["fichier_source"]]
        quotes = q["extrait_exact"] if isinstance(q["extrait_exact"], list) else [q["extrait_exact"]]
        for f, quote in zip(files, quotes):
            if f and f.endswith(".html"):
                out.setdefault(f, []).append(quote)
    return out


def main() -> int:
    import trafilatura

    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    quotes = quotes_by_file()
    rows = []
    for e in sources:
        if e["statut"] != "valide" or e["format"] != "html":
            continue
        file = PROJECT_ROOT / e["fichier"]
        units = HtmlParser(ParseStats()).parse(file)
        ours = "\n\n".join(u.text for u in units)
        theirs = trafilatura.extract(file.read_text(encoding="utf-8", errors="replace"),
                                     output_format="markdown", include_comments=False,
                                     include_tables=True, favor_precision=False) or ""
        q = quotes.get(e["fichier"], [])
        row = {
            "id": e["id"], "fichier": file.name,
            "caracteres_bs4": len(ours), "caracteres_trafilatura": len(theirs),
            "sections_citables_bs4": len(units),
            # trafilatura gives one text: titles may survive as Markdown, but not the <h2> numbering.
            "titres_trafilatura": len(re.findall(r"(?m)^#{1,6} ", theirs)),
            "extraits_questions": len(q),
            "extraits_trouves_bs4": sum(normalize_for_match(x) in normalize_for_match(ours) for x in q),
            "extraits_trouves_trafilatura": sum(normalize_for_match(x) in normalize_for_match(theirs) for x in q),
            "bruit_bs4": sum(ours.count(b) for b in BOILERPLATE),
            "bruit_trafilatura": sum(theirs.count(b) for b in BOILERPLATE),
        }
        rows.append(row)
        print(f"{row['id']:7} car. {row['caracteres_bs4']:6} / {row['caracteres_trafilatura']:6}   "
              f"sections {row['sections_citables_bs4']} / titres {row['titres_trafilatura']}   "
              f"extraits {row['extraits_trouves_bs4']}/{row['extraits_questions']} vs "
              f"{row['extraits_trouves_trafilatura']}/{row['extraits_questions']}   "
              f"bruit {row['bruit_bs4']} / {row['bruit_trafilatura']}")
    total = {k: sum(r[k] for r in rows) for k in rows[0] if k not in ("id", "fichier")}
    print("TOTAL", total)
    out = path("audit") / "comparaison_html.json"
    out.write_text(json.dumps({"documents": rows, "total": total}, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

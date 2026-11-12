"""Write human-readable copies of the two JSON files.

Usage:
    python scripts/export_readable.py

    sources.json                ->  sources.csv              (one line per document, like the course example)
    data/eval/questions.json    ->  data/eval/questions.md   (the questions, easy to read on GitHub)

Why: the course example asks for a `sources.csv` and a `questions.md`. The JSON
files stay the single source of truth (the scripts read them); these copies are
regenerated from them and must never be edited by hand. A pytest test checks
that they are up to date.
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import path  # noqa: E402

# Column names follow the course example (fichier, titre, url, date_acces, licence), then ours.
CSV_COLUMNS = ["id", "fichier", "titre", "url", "date_acces", "licence", "editeur", "format", "langue",
               "nb_pages", "nb_sections", "statut", "sha256"]
TYPE_LABEL = {"factuelle": "factuelle", "multi-documents": "multi-documents", "definition": "définition",
              "bonus_hors_corpus": "bonus, hors corpus"}


def render_sources_csv(sources: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for e in sources:
        writer.writerow({
            "id": e["id"],
            "fichier": Path(e["fichier"]).name,
            "titre": e["titre"],
            "url": e["url"],
            "date_acces": (e.get("date_telechargement") or "")[:10],  # AAAA-MM-JJ
            "licence": e["licence"],
            "editeur": e["editeur"],
            "format": e["format"],
            "langue": e["langue"],
            "nb_pages": e.get("nb_pages") or "",
            "nb_sections": e.get("nb_sections") or "",
            "statut": e["statut"],
            "sha256": e["sha256"],
        })
    return out.getvalue()


def _as_list(v):
    return v if isinstance(v, list) else [v]


def render_questions_md(questions: list[dict]) -> str:
    extra = [q for q in questions if q.get("serie") == "complementaire"]
    official = [q for q in questions if not q["type"].startswith("bonus") and q not in extra]
    L = [
        "<!-- Fichier généré par scripts/export_readable.py à partir de questions.json : ne pas modifier à la main. -->",
        "# Questions de validation — PhishRAG",
        "",
        f"La consigne demande **{len(official)} questions** dont la réponse se trouve dans les documents du corpus.",
        "Pour chaque question, l'extrait exact est copié du document. Le script `scripts/verify_questions.py`",
        "vérifie que cet extrait se trouve bien à la page ou dans la section indiquée.",
        "La question **Q11** est un bonus : sa réponse n'est **pas** dans le corpus. L'assistant doit dire qu'il ne sait pas.",
    ]
    if extra:
        L.append(f"Les questions **{extra[0]['id']} à {extra[-1]['id']}** ({len(extra)} questions) sont complémentaires, "
                 "ajoutées à l'étape 3 : avec 10 questions, une seule question change le score de 0,1.")
    L += [
        "",
        "| N° | Type | Question | Source |",
        "|---|---|---|---|",
    ]
    for q in questions:
        files = [Path(f).name for f in _as_list(q["fichier_source"]) if f]
        locs = [l.split(" — ")[0] for l in _as_list(q["page_ou_section"]) if l]
        src = " + ".join(f"`{f}` ({l})" for f, l in zip(files, locs)) or "—"
        L.append(f"| {q['id']} | {TYPE_LABEL.get(q['type'], q['type'])} | {q['question']} | {src} |")
    L.append("")
    L.append("## Détail des réponses attendues")
    for q in questions:
        L += ["", f"### {q['id']} — {TYPE_LABEL.get(q['type'], q['type'])}, {q['difficulte']}", "",
              f"**Question :** {q['question']}", "", f"**Réponse attendue :** {q['reponse_attendue']}", ""]
        if q["fichier_source"] is None:
            terms = ", ".join(f"« {t} »" for t in q.get("termes_absents", []))
            L.append(f"**Source :** aucune. Vérification : {terms} n'apparaissent dans aucun document du corpus.")
            continue
        for f, loc, quote in zip(_as_list(q["fichier_source"]), _as_list(q["page_ou_section"]),
                                 _as_list(q["extrait_exact"])):
            L += [f"**Source :** `{Path(f).name}` — {loc}", "", f"> {quote}", ""]
    return "\n".join(L).rstrip() + "\n"


def expected_outputs() -> dict[Path, str]:
    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    questions = json.loads(path("questions").read_text(encoding="utf-8"))
    return {path("sources_csv"): render_sources_csv(sources),
            path("questions_md"): render_questions_md(questions)}


def main() -> int:
    for target, content in expected_outputs().items():
        target.write_text(content, encoding="utf-8", newline="\n")
        print(f"écrit : {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

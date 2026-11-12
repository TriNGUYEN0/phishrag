"""Audit every document of sources.json and decide whether it enters the corpus.

Usage:
    python scripts/audit_corpus.py

Checks, for each file (thresholds in config.yaml, section `audit`):
    1. the file exists and can be opened by the reader of its format;
    2. the real format (magic bytes) matches the declared format and extension;
    3. PDF: average number of extracted characters per page >= 200,
       otherwise the PDF is considered scanned (no usable text layer);
    4. language detected (langdetect) vs language declared in sources.json;
    5. topic relevance: occurrences of theme keywords (hameçonnage, phishing,
       messagerie, SPF, DKIM, DMARC, ingénierie sociale...) — at least
       `min_keyword_hits` occurrences AND `min_keyword_density` per 1,000 words;
    6. integrity: sha256 equal to the one recorded at download time (for live HTML
       pages, an identical extracted-text fingerprint `sha256_texte` is accepted);
    7. duplicates: two files with the same sha256.

Outputs:
    data/audit/corpus_audit.json  one record per document with every measure
    data/audit/stats.json         counts per format / source / language, totals
    sources.json                  fields nb_pages, nb_sections, texte_extractible, statut
                                  (and the rejection reason appended to remarques)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.corpus import (  # noqa: E402
    detect_language, fingerprint_of_text, is_paginated, keyword_hits, read_units, sha256_file, sniff_format,
    word_count,
)

AUDIT = get_config()["audit"]
REJECT_TAG = " — Motif de rejet (audit) : "

# Order of keys in sources.json (the schema requested for the project).
KEY_ORDER = ["id", "fichier", "titre", "editeur", "editeur_court", "titre_court", "url", "zip_member", "date_telechargement",
             "licence", "format", "langue", "nb_pages", "nb_sections", "taille_octets", "sha256", "sha256_texte",
             "texte_extractible", "statut", "remarques"]


def audit_entry(entry: dict, seen_hashes: dict[str, str]) -> dict:
    """Run all checks on one document and return a result record."""
    file = ROOT / entry["fichier"]
    res = {"id": entry["id"], "fichier": entry["fichier"], "format_declare": entry["format"],
           "langue_declaree": entry["langue"], "motifs_rejet": [], "avertissements": []}

    # 1. existence
    if not file.exists():
        res["motifs_rejet"].append("fichier absent")
        return res

    # 2. real format vs declared format vs extension
    real = sniff_format(file)
    res["format_reel"] = real
    if real != entry["format"] or file.suffix.lstrip(".").lower() != entry["format"]:
        res["motifs_rejet"].append(f"format incohérent (déclaré {entry['format']}, contenu {real}, extension {file.suffix})")
        return res

    # 1bis. can the file be opened and read?
    try:
        units = read_units(file, entry["format"])
    except Exception as exc:
        res["motifs_rejet"].append(f"fichier illisible : {type(exc).__name__}: {exc}")
        return res

    text = "\n".join(u.text for u in units)
    paginated = is_paginated(units)
    res.update(
        unite="page" if paginated else "section",
        nb_pages=len(units) if paginated else None,
        nb_sections=None if paginated else len(units),
        nb_caracteres=len(text),
        nb_mots=word_count(text),
    )

    # 3. scanned PDF detection
    if entry["format"] == "pdf":
        per_page = [len(u.text.strip()) for u in units]
        res["caracteres_par_page_moyenne"] = round(sum(per_page) / max(len(per_page), 1), 1)
        res["pages_quasi_vides"] = sum(1 for n in per_page if n < AUDIT["min_chars_per_page"])
        res["texte_extractible"] = res["caracteres_par_page_moyenne"] >= AUDIT["min_chars_per_page"]
        if not res["texte_extractible"]:
            res["motifs_rejet"].append(
                f"PDF probablement scanné : {res['caracteres_par_page_moyenne']} caractères/page "
                f"< {AUDIT['min_chars_per_page']}")
    else:
        res["texte_extractible"] = res["nb_mots"] > 0
        if not res["texte_extractible"]:
            res["motifs_rejet"].append("aucun texte extrait")

    # 4. language
    res["langue_detectee"] = detect_language(text)
    if res["langue_detectee"] != entry["langue"]:
        res["avertissements"].append(
            f"langue détectée « {res['langue_detectee']} » ≠ langue déclarée « {entry['langue']} »")

    # 5. topic relevance
    hits = keyword_hits(text, AUDIT["keywords"])
    total = sum(hits.values())
    density = round(1000 * total / max(res["nb_mots"], 1), 2)
    res.update(mots_cles={k: v for k, v in hits.items() if v}, occurrences_mots_cles=total,
               densite_mots_cles_pour_1000_mots=density)
    res["pertinent"] = total >= AUDIT["min_keyword_hits"] and density >= AUDIT["min_keyword_density"]
    if not res["pertinent"]:
        res["motifs_rejet"].append(
            f"pertinence insuffisante : {total} occurrences de mots-clés, {density} pour 1 000 mots "
            f"(seuils : {AUDIT['min_keyword_hits']} et {AUDIT['min_keyword_density']})")

    # 6. integrity
    digest = sha256_file(file)
    res["sha256"] = digest
    res["sha256_texte"] = fingerprint_of_text(text)
    res["sha256_conforme"] = digest == entry.get("sha256")
    if not res["sha256_conforme"]:
        # data/raw is not in Git: after a fresh clone, live HTML pages are downloaded
        # again and their scripts may differ. Same extracted text = same document.
        same_text = entry["format"] == "html" and entry.get("sha256_texte") == res["sha256_texte"]
        if same_text:
            res["avertissements"].append("page HTML retéléchargée : octets différents, texte identique")
        else:
            res["motifs_rejet"].append("sha256 différent de celui enregistré dans sources.json")

    # 7. exact duplicates (first occurrence wins)
    if digest in seen_hashes:
        res["motifs_rejet"].append(f"doublon exact de {seen_hashes[digest]}")
    else:
        seen_hashes[digest] = entry["id"]
    return res


def source_key(entry: dict) -> str:
    """Short publisher key = prefix of the normalised file name (anssi, wikipedia...)."""
    return Path(entry["fichier"]).name.split("_")[0]


def build_stats(sources: list[dict], results: list[dict]) -> dict:
    by_id = {r["id"]: r for r in results}
    valid = [e for e in sources if not by_id[e["id"]]["motifs_rejet"]]
    rejected = [e for e in sources if by_id[e["id"]]["motifs_rejet"]]
    vr = [by_id[e["id"]] for e in valid]
    return {
        "date_audit": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "nb_documents_candidats": len(sources),
        "nb_documents_valides": len(valid),
        "nb_documents_rejetes": len(rejected),
        "par_format": dict(Counter(e["format"] for e in valid)),
        "par_source": dict(Counter(source_key(e) for e in valid).most_common()),
        "par_langue": dict(Counter(e["langue"] for e in valid)),
        "total_pages": sum(r["nb_pages"] or 0 for r in vr),
        "total_sections": sum(r["nb_sections"] or 0 for r in vr),
        "total_mots": sum(r["nb_mots"] for r in vr),
        "mots_par_format": {f: sum(by_id[e["id"]]["nb_mots"] for e in valid if e["format"] == f)
                            for f in sorted({e["format"] for e in valid})},
        "taille_totale_octets": sum(e["taille_octets"] for e in valid),
        "rejetes": {e["id"]: by_id[e["id"]]["motifs_rejet"] for e in rejected},
    }


def update_sources(sources: list[dict], results: list[dict]) -> list[dict]:
    """Write the audit verdict back into sources.json (single source of truth)."""
    by_id = {r["id"]: r for r in results}
    out = []
    for e in sources:
        r = by_id[e["id"]]
        e["nb_pages"] = r.get("nb_pages")
        e["nb_sections"] = r.get("nb_sections")
        e["texte_extractible"] = bool(r.get("texte_extractible", False))
        # The text fingerprint is (re)computed only on the reference bytes, so that a
        # re-downloaded HTML page is compared with the original text, never with itself.
        if r.get("sha256_conforme") or not e.get("sha256_texte"):
            e["sha256_texte"] = r.get("sha256_texte")
        e["statut"] = "rejete" if r["motifs_rejet"] else "valide"
        manual = e.get("remarques", "").split(REJECT_TAG)[0]  # idempotent re-runs
        e["remarques"] = manual + (REJECT_TAG + " ; ".join(r["motifs_rejet"]) if r["motifs_rejet"] else "")
        out.append({k: e[k] for k in KEY_ORDER if k in e})
    return out


def main() -> int:
    sources_path = path("sources")
    sources = json.loads(sources_path.read_text(encoding="utf-8"))
    seen: dict[str, str] = {}
    results = []
    for entry in sources:
        r = audit_entry(entry, seen)
        results.append(r)
        verdict = "REJET " if r["motifs_rejet"] else "valide"
        print(f"{verdict} {entry['id']:7} {entry['format']:4} "
              f"{r.get('nb_mots', 0):>7} mots  kw={r.get('occurrences_mots_cles', 0):>4} "
              f"lang={r.get('langue_detectee', '?')}  {'; '.join(r['motifs_rejet'] + r['avertissements'])}")

    audit_dir = path("audit")
    audit_dir.mkdir(parents=True, exist_ok=True)
    stats = build_stats(sources, results)
    (audit_dir / "corpus_audit.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (audit_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sources_path.write_text(json.dumps(update_sources(sources, results), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Keep the readable copies (sources.csv, questions.md) in sync with the JSON files.
    import export_readable  # same folder as this script
    export_readable.main()

    print(f"\n{stats['nb_documents_valides']} valides / {stats['nb_documents_candidats']} candidats ; "
          f"par format : {stats['par_format']} ; {stats['total_mots']:,} mots")
    # Exit code 1 if the corpus no longer meets the course rules.
    ok = stats["nb_documents_valides"] >= 20 and all(f in stats["par_format"] for f in ("pdf", "html", "docx", "txt"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

"""Content of the Étape 3 documents (chunking and embeddings), written to docs/etape3/.

    1_rapport_etape3_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape3_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape3.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape3_vi.pdf        code structure (content in report_code.py)
    figures/hit_k_configurations.png   the comparison chart

Numbers come from data/eval/resultats_boucle_k.json (2nd comparison: 18 configurations, all the
questions), data/eval/resultats_boucle_k_v1.json (1st comparison: 27 configurations, 10 questions)
and data/chunks/ (scripts/chunk_embed.py). The sentences are written by hand.
"""
from __future__ import annotations

import json
import random
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from build_report import FR_CHARS, MOIS, VI_CHARS, doc_name, fig_dir, fig_ref, num, table  # noqa: E402
from phishrag.config import path  # noqa: E402
from phishrag.embeddings import short_name  # noqa: E402

# Reference palette of the dataviz method, first three categorical slots (validated all-pairs,
# light mode): hit@1 blue, hit@3 orange, hit@5 aqua. Text stays in ink colours.
SERIES = {"hit@1": "#2a78d6", "hit@3": "#eb6834", "hit@5": "#1baf7a"}
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
STRAT_FR = {"taille_fixe": "Taille fixe", "paragraphes": "Paragraphes", "titres": "Titres"}
STRAT_VI = {"taille_fixe": "Độ dài cố định", "paragraphes": "Theo đoạn văn", "titres": "Theo tiêu đề"}
SIZES = (300, 500, 800)
MODELS = ["MiniLM-L12", "e5-base"]                  # 2nd comparison
MODELS_V1 = ["MiniLM-L12", "e5-base", "bge-m3"]     # 1st comparison
MODEL_INFO = {  # facts of the model cards (full name, dimension, size of the weights, max tokens, prefixes)
    "MiniLM-L12": ("paraphrase-multilingual-MiniLM-L12-v2", 384, "0,47 Go", 128, "aucun"),
    "e5-base": ("multilingual-e5-base", 768, "1,1 Go", 512, "« query: » / « passage: »"),
    "bge-m3": ("bge-m3", 1024, "2,3 Go", 8192, "aucun"),
}
OLD_IDS = [f"Q{i:02d}" for i in range(1, 11)]  # the 10 official questions
# Full recomputation after the change of the vectorised text (log of scripts/boucle_k.py, 12/11 evening):
# seconds of encoding and number of passages computed again, per model.
RECALC = {"MiniLM-L12": (423 + 25, 23097 + 1120), "e5-base": (370 + 1964, 4615 + 18699)}


# --------------------------------------------------------------------------- #
# Facts
# --------------------------------------------------------------------------- #
def load_json(name: str) -> dict:
    return json.loads((path("questions").parent / name).read_text(encoding="utf-8"))


def find(res: dict, model: str, strategy: str, size: int) -> dict:
    return next(c for c in res["configurations"]
                if c["modele_court"] == model and c["strategie"] == strategy and c["taille"] == size)


def key_of(c: dict) -> tuple:
    return short_name(c["modele"]), c["strategie"], c["taille"]


def subset(c: dict, ids: list[str]) -> dict:
    """hit@1/3/5 and MRR of one configuration on a subset of the questions (from the per-question rows)."""
    rows = [q for q in c["resultats"]["questions"] if q["id"] in ids]
    n = len(rows)
    out = {f"hit@{k}": sum(q[f"hit@{k}"] for q in rows) / n for k in (1, 3, 5)}
    out["mrr"] = sum(q["rr"] for q in rows) / n
    return out


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def model_means(res: dict, model: str) -> dict:
    rows = [c for c in res["configurations"] if c["modele_court"] == model]
    r = lambda c: c["resultats"]  # noqa: E731
    out = {
        "hit1": mean(r(c)["global"]["hit@1"] for c in rows), "hit5": mean(r(c)["global"]["hit@5"] for c in rows),
        "mrr": mean(r(c)["global"]["mrr"] for c in rows),
        "fr_hit5": mean(r(c)["fr"]["hit@5"] for c in rows), "en_hit5": mean(r(c)["en"]["hit@5"] for c in rows),
        "rfc": mean(r(c)["fr"]["rfc_dans_top5_moyen"] for c in rows),
        "old_hit5": mean(subset(c, OLD_IDS)["hit@5"] for c in rows),
        "old_hit1": mean(subset(c, OLD_IDS)["hit@1"] for c in rows),
    }
    if all("part_tronques" in c for c in rows):
        out["tronques"] = mean(c["part_tronques"] for c in rows)
    return out


def collect_facts() -> dict:
    res, old = load_json("resultats_boucle_k.json"), load_json("resultats_boucle_k_v1.json")
    best, strict = res["meilleure"], res["meilleure_regle_stricte"]
    best_row = find(res, short_name(best["modele"]), best["strategie"], best["taille"])
    strict_row = find(res, short_name(strict["modele"]), strict["strategie"], strict["taille"])
    ranked = sorted(res["configurations"], key=lambda c: c["rang_choix"])
    old_best = old["meilleure"]
    meta = json.loads((path("chunks") / "meta.json").read_text(encoding="utf-8"))
    chunks = [json.loads(line) for line in (path("chunks") / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]
    missed = {}
    for c in res["configurations"]:
        for q in c["resultats"]["questions"]:
            if q["rang"] is None:
                missed[q["id"]] = missed.get(q["id"], 0) + 1
    q03 = {m: sum(next(q for q in c["resultats"]["questions"] if q["id"] == "Q03")["rang"] is not None
                  for c in res["configurations"] if c["modele_court"] == m) for m in MODELS}
    q03_old = {m: sum(next(q for q in c["resultats"]["questions"] if q["id"] == "Q03")["rang"] is not None
                      for c in old["configurations"] if c["modele_court"] == m) for m in MODELS_V1}
    from report_etape2 import count_tests
    return {
        "res": res, "old": old, "best": best, "best_row": best_row, "strict": strict, "strict_row": strict_row,
        "ranked": ranked, "old_best": old_best,
        "old_best_row": find(old, short_name(old_best["modele"]), old_best["strategie"], old_best["taille"]),
        "meta": meta, "chunks": chunks, "n_q": res["nb_questions"],
        "n_en": res["configurations"][0]["resultats"]["en"]["n"],
        "means": {m: model_means(res, m) for m in MODELS},
        "means_v1": {m: model_means(old, m) for m in MODELS_V1},
        "missed": dict(sorted(missed.items(), key=lambda kv: -kv[1])),
        "q03": q03, "q03_old": q03_old,
        "sample": random.Random(42).sample(chunks, 5),  # same seed as scripts/chunk_embed.py
        "part_rfc_index": round(100 * sum(c["format"] == "txt" for c in chunks) / len(chunks)),
        "temps_v1": old["temps"], "n_tests": count_tests(),
    }


# --------------------------------------------------------------------------- #
# Chart: small multiples, one panel per model, one row per strategy x size
# --------------------------------------------------------------------------- #
def figure_hit_k(F: dict) -> Path:
    res, best = F["res"], F["best"]
    configs = [(s, n) for s in STRAT_FR for n in SIZES]
    labels = [f"{STRAT_FR[s]} {n}" for s, n in configs]
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, len(MODELS), figsize=(7.4, 3.9), dpi=200, sharey=True)
    for ax, model in zip(axes, MODELS):
        for i, (s, n) in enumerate(configs):
            row = find(res, model, s, n)["resultats"]["global"]
            y = len(configs) - 1 - i
            if (model, s, n) == key_of(best):
                ax.axhspan(y - 0.45, y + 0.45, color="#eef4fc", zorder=0)
            ax.plot([row["hit@1"], row["hit@5"]], [y, y], color=GRID, lw=1.6, zorder=1, solid_capstyle="round")
            # Biggest marker underneath: equal values stay visible as rings (surface ring).
            for key, size in (("hit@5", 170), ("hit@3", 62), ("hit@1", 18)):
                ax.scatter(row[key], y, s=size, color=SERIES[key], edgecolor=SURFACE, linewidth=1.0, zorder=3)
        ax.set_title(model, fontsize=9.5, color=INK, loc="left", pad=6)
        ax.set_xlim(-0.05, 1.05)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "0,5", "1"])
        ax.set_ylim(-0.7, len(configs) - 0.3)
        ax.xaxis.grid(True, color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0, labelsize=8)
    axes[0].set_yticks(range(len(configs)))
    axes[0].set_yticklabels(labels[::-1])
    handles = [plt.Line2D([], [], marker="o", ls="", color=SERIES[k], markersize=m, label=k)
               for k, m in (("hit@1", 4), ("hit@3", 7), ("hit@5", 11))]
    fig.legend(handles=handles, loc="upper right", ncol=3, frameon=False, fontsize=8, labelcolor=INK2,
               bbox_to_anchor=(0.99, 1.0))
    fig.suptitle(f"hit@K des {len(res['configurations'])} configurations (part des {F['n_q']} questions)",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    out = fig_dir(3)
    out.mkdir(parents=True, exist_ok=True)
    out = out / "hit_k_configurations.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


# --------------------------------------------------------------------------- #
# Small formatting helpers and tables shared by the FR and VI reports
# --------------------------------------------------------------------------- #
def today_fr() -> str:
    t = date.today()
    return f"{t.day} {MOIS[t.month - 1]} {t.year}"


def fr2(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{round(100 * x)} %"


def config_name(c: dict, strat: dict) -> str:
    return f"{c['modele_court']} · {strat[c['strategie']].lower()} {c['taille']}"


def results_rows(F: dict, strat: dict) -> list[list[str]]:
    """One row per configuration (2nd comparison), in the order of the choice rule; chosen one in bold."""
    rows = []
    for c in F["ranked"]:
        g, fr, en = c["resultats"]["global"], c["resultats"]["fr"], c["resultats"]["en"]
        row = [str(c["rang_choix"]), config_name(c, strat), fr2(g["hit@1"]), fr2(g["hit@3"]), fr2(g["hit@5"]),
               fr2(g["mrr"]), fr2(fr["hit@5"]), fr2(en["hit@5"]), fr2(fr["rfc_dans_top5_moyen"]),
               pct(c["part_tronques"])]
        if key_of(c) == key_of(F["best"]):
            row = [f"**{x}**" for x in row]
        rows.append(row)
    return rows


def model_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    for m in MODELS_V1:
        full, dim, size, max_tok, prefix = MODEL_INFO[m]
        t = F["temps_v1"][m]
        minutes = round((t["chargement_s"] + t["encodage_s"]) / 60)
        if vi:
            prefix = {"aucun": "không"}.get(prefix, prefix)
        rows.append([full, str(dim), size, num(max_tok), prefix, f"{t['passages_par_s']:.0f}", f"{minutes} min"])
    return rows


def before_after_rows(F: dict, vi: bool = False) -> list[list[str]]:
    """Same configurations, 1st comparison (10 q, old text) -> 2nd (same 10 q, new text) -> 2nd (all q)."""
    picks = [F["old_best_row"], find(F["old"], "e5-base", "taille_fixe", 500), F["best_row"]]
    seen, rows = set(), []
    strat = STRAT_VI if vi else STRAT_FR
    for c in picks:
        k = key_of(c)
        if k in seen:
            continue
        seen.add(k)
        old = subset(find(F["old"], *k), OLD_IDS)
        new10 = subset(find(F["res"], *k), OLD_IDS)
        new = find(F["res"], *k)["resultats"]["global"]
        cell = lambda g: f"{fr2(g['hit@1'])} / {fr2(g['hit@5'])} / {fr2(g['mrr'])}"  # noqa: E731
        rows.append([config_name(c, strat), cell(old), cell(new10), cell(new)])
    return rows


def n_count(F: dict, strategy: str) -> str:
    return num(find(F["res"], "MiniLM-L12", strategy, 500)["nb_passages"])


def example_embed(F: dict) -> str:
    """A real text given to the model: the first passage of page 51 of the ANSSI guide (question Q03)."""
    from phishrag.chunking import Chunk

    c = next(c for c in F["chunks"] if c["source"].startswith("anssi_guide-interconnexion") and c["page"] == 51)
    text = Chunk(**c).to_embed
    return text[:150].rsplit(" ", 1)[0] + " …"


def first_time_minutes(F: dict) -> int:
    return round(sum(t["chargement_s"] + t["encodage_s"] for t in F["temps_v1"].values()) / 60)


def recalc_minutes() -> int:
    return round(sum(s for s, _ in RECALC.values()) / 60)


def sample_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    for c in F["sample"]:
        if c["id"] not in READING:
            raise RuntimeError(f"passage {c['id']} non relu : mettre à jour READING")
        if c["page"] is not None:
            where = f"trang {c['page']}" if vi else f"p. {c['page']}"
        else:
            where = f"mục {c['section']}" if vi else f"section {c['section']}"
        rows.append([c["id"].replace("_", "_ "), where, str(len(c["texte"])), READING[c["id"]][1 if vi else 0]])
    return rows


def mean_rows(F: dict) -> list[list[str]]:
    rows = []
    for m in MODELS:
        x = F["means"][m]
        rows.append([m, fr2(x["hit1"]), fr2(x["hit5"]), fr2(x["mrr"]), fr2(x["fr_hit5"]), fr2(x["en_hit5"]),
                     fr2(x["rfc"]), pct(x["tronques"])])
    return rows


# My reading of the 5 random passages (seed 42) of the chosen configuration, written after reading them
# in full. (verdict FR, verdict VI); the ids are checked so that a new sample cannot keep old verdicts.
READING = {
    "certfr_etat-menace-cloud_2025-58": (
        "Moyen : le sujet est clair (lois extraterritoriales, accès aux données), mais le passage commence et "
        "finit au milieu d'une phrase.",
        "Trung bình: chủ đề rõ (luật ngoài lãnh thổ, truy cập dữ liệu) nhưng đoạn bắt đầu và kết thúc giữa câu."),
    "anssi_guide-hygiene-informatique_2017-204": (
        "Moyen : un paragraphe complet sur la délégation de droits, après un bout de phrase. Le titre contient un "
        "« 29 » mal placé (défaut de l'étape 2).",
        "Trung bình: một đoạn văn trọn vẹn về ủy quyền, sau một mẩu câu. Tiêu đề có số « 29 » đặt sai chỗ (lỗi "
        "bước 2)."),
    "ietf_rfc6376-dkim_2011-336": (
        "Moyen : coupé au début et à la fin, mais l'idée se comprend (la balise « l= » permet d'ajouter du texte).",
        "Trung bình: bị cắt ở đầu và cuối, nhưng hiểu được ý (thẻ « l= » cho phép thêm văn bản)."),
    "ietf_rfc6376-dkim_2011-89": (
        "Faible : court (166 caractères), coupé au début et par la fin de la page. Le titre (algorithme "
        "rsa-sha256) donne le sujet.",
        "Kém: ngắn (166 ký tự), bị cắt ở đầu và ở cuối trang. Tiêu đề (thuật toán rsa-sha256) cho biết chủ đề."),
    "ghr_modele-charte-informatique_2024-23": (
        "Moyen : une phrase complète sur le devoir de réserve, après un bout de phrase.",
        "Trung bình: một câu trọn vẹn về nghĩa vụ giữ bí mật, sau một mẩu câu."),
}


def tie_pool(F: dict) -> list[dict]:
    """Configurations "equal" on hit@5 with the tie rule (at most one question below the best)."""
    # Whole questions, never the rounded shares (same rule as evaluation.rank_configurations).
    found = {id(c): round(c["resultats"]["global"]["hit@5"] * F["n_q"]) for c in F["res"]["configurations"]}
    best = max(found.values())
    return [c for c in F["res"]["configurations"] if best - found[id(c)] <= 1]


def doc_at_rank1(res: dict, model: str) -> tuple[float, float]:
    """For the 10 official questions: share of rank-1 passages from the right document / the right page."""
    from phishrag.evaluation import load_questions

    exp = {q.id: {e[0] for e in q.expected} for q in load_questions()}
    doc = page = tot = 0
    for c in res["configurations"]:
        if c["modele_court"] != model:
            continue
        for q in c["resultats"]["questions"]:
            if q["id"] in OLD_IDS:
                tot += 1
                doc += q["top5"][0].split(" ")[0] in exp[q["id"]]
                page += q["hit@1"]
    return doc / tot, page / tot


def comments(F: dict, vi: bool = False) -> dict[str, list[str]]:
    """Comments of sections 5 to 10, written after reading the results (numbers come from the data)."""
    mm, e5 = F["means"]["MiniLM-L12"], F["means"]["e5-base"]
    v1m, v1e = F["means_v1"]["MiniLM-L12"], F["means_v1"]["e5-base"]
    row = F["best_row"]
    # Alternative to test at Étape 5: the best configuration with long passages (800 characters).
    second = next(c for c in F["ranked"] if c["taille"] == 800)
    g, g2 = row["resultats"]["global"], second["resultats"]["global"]
    e5_conf = [c for c in F["res"]["configurations"] if c["modele_court"] == "e5-base"]
    e5_min, e5_max = (min(c["resultats"]["global"]["hit@5"] for c in e5_conf),
                      max(c["resultats"]["global"]["hit@5"] for c in e5_conf))
    mini_cut = max(c["part_tronques"] for c in F["res"]["configurations"] if c["modele_court"] == "MiniLM-L12")
    hq, hq_n = next(iter(F["missed"].items()))
    n_conf = len(F["res"]["configurations"])
    first_e5 = sum(c["rang_choix"] <= len(e5_conf) for c in e5_conf)
    d1_old, p1_old = doc_at_rank1(F["old"], "MiniLM-L12")
    d1_new, p1_new = doc_at_rank1(F["res"], "MiniLM-L12")
    e5d_old, _ = doc_at_rank1(F["old"], "e5-base")
    e5d_new, _ = doc_at_rank1(F["res"], "e5-base")
    pool = tie_pool(F)
    n_top1 = round(g["hit@1"] * F["n_q"])
    strat = STRAT_VI if vi else STRAT_FR
    second_name = config_name(second, strat)
    same_winner = key_of(F["best"]) == key_of(F["strict"])
    if not vi:
        return {
            "obs": [
                f"- **e5-base est meilleur partout** : ses {len(e5_conf)} configurations occupent les "
                f"{first_e5} premières places. hit@5 moyen {fr2(e5['hit5'])} contre {fr2(mm['hit5'])} pour MiniLM ; "
                f"hit@1 moyen {fr2(e5['hit1'])} contre {fr2(mm['hit1'])}.",
                f"- Avec e5-base, la stratégie et la taille changent peu : hit@5 entre {fr2(e5_min)} et {fr2(e5_max)}.",
                f"- **Passages tronqués** : MiniLM lit 128 jetons ; {pct(mm['tronques'])} de ses passages sont tronqués "
                f"en moyenne (jusqu'à {pct(mini_cut)}). e5-base lit 512 jetons : {pct(e5['tronques'])}.",
                f"- **RFC** : pour une question française, e5-base met en moyenne {fr2(e5['rfc'])} passage RFC dans le "
                f"top 5, MiniLM {fr2(mm['rfc'])}. Questions anglaises : hit@5 {fr2(e5['en_hit5'])} (e5-base) et "
                f"{fr2(mm['en_hit5'])} (MiniLM).",
                f"- La question la plus difficile est maintenant **{hq}** (balise « pct » de la RFC 7489) : "
                f"{hq_n} configurations sur {n_conf} la ratent. Sa définition commence page 18 et finit page 19, et "
                "la RFC 9989 parle aussi de « pct ».\n",
            ],
            "before_after": [
                "J'ai changé deux choses : le texte vectorisé et les questions. La colonne du milieu sépare les deux "
                "effets (mêmes questions, nouveau texte).\n",
                f"- **Le libellé du document aide beaucoup e5-base.** Sur les 10 questions de départ, son hit@5 moyen "
                f"passe de {fr2(v1e['hit5'])} à {fr2(e5['old_hit5'])}, et son hit@1 de {fr2(v1e['hit1'])} à "
                f"{fr2(e5['old_hit1'])}. Le premier résultat vient du bon document dans "
                f"{pct(e5d_new)} des cas (avant : {pct(e5d_old)}). Q03 est trouvée par {F['q03']['e5-base']} "
                f"configurations e5 sur 9 (avant : {F['q03_old']['e5-base']}).",
                f"- **Il gêne MiniLM.** Sur les mêmes 10 questions, son hit@5 moyen baisse de {fr2(v1m['hit5'])} à "
                f"{fr2(mm['old_hit5'])}, et son hit@1 de {fr2(v1m['hit1'])} à {fr2(mm['old_hit1'])}. Le bon document "
                f"arrive moins souvent en premier ({pct(d1_old)} → {pct(d1_new)}). Mon hypothèse : le libellé prend "
                "une partie des 128 jetons de MiniLM et rapproche tous les passages d'un même document.",
                "- Les 11 nouvelles questions changent peu les scores de e5-base : ils sont proches sur 10 et sur "
                f"{F['n_q']} questions.\n",
            ],
            "choice": [
                f"- **Les deux règles donnent le même gagnant.**" if same_winner else
                f"- La règle stricte choisit {config_name(F['strict_row'], strat)}.",
                f"- Avec la règle d'égalité, {len(pool)} configurations sont « égales » sur hit@5 (au moins "
                f"{fr2(min(c['resultats']['global']['hit@5'] for c in pool))}). Celle-ci a le meilleur hit@1 "
                f"({fr2(g['hit@1'])}), puis le meilleur MRR ({fr2(g['mrr'])}).",
                f"- Un bon passage est dans le top 5 pour les **{F['n_q']} questions**, et en 1re place pour "
                f"**{n_top1}**. Presque aucune RFC pour les questions françaises, aucun passage tronqué.",
                "- Coût : e5-base est 5 fois plus lent que MiniLM. Les vecteurs ne sont calculés qu'une fois "
                "(environ 6 minutes ici) ; ensuite une question se traite vite.",
                "- **Point faible :** les passages de 300 caractères sont courts et souvent coupés au milieu d'une "
                f"phrase (section 8). Le LLM recevra 5 × 300 caractères. À l'étape 5, je comparerai avec la meilleure "
                f"configuration à passages longs ({second_name}, rang {second['rang_choix']} : hit@5 "
                f"{fr2(g2['hit@5'])}, hit@1 {fr2(g2['hit@1'])}), de 800 caractères.\n",
            ],
            "reading": [
                "- Aucun passage n'est faux ou hors sujet, et le titre aide à comprendre. Mais 4 passages sur 5 "
                "commencent ou finissent au milieu d'une phrase : c'est la faiblesse de la taille fixe.",
                "- Le passage 2 montre un défaut de l'étape 2 : un numéro de mesure (« 29 ») au milieu du titre. Le "
                "même guide a aussi des badges « RENFORCÉ » lus comme titres. Je corrige les deux au début de "
                "l'étape 4.\n",
            ],
            "limits": [
                f"- {F['n_q']} questions, c'est mieux que 10, mais une question vaut encore {fr2(1 / F['n_q'])}. "
                "Les 11 nouvelles questions ont été préparées avec un assistant IA ; un script a vérifié chaque "
                "extrait dans le document.",
                "- hit@K mesure la recherche, pas la réponse. Le choix se vérifiera à l'étape 5 avec les réponses du LLM.",
                "- **Étape 4 :** corriger les deux défauts du guide d'hygiène, puis mettre les passages et les vecteurs "
                "dans la base **Chroma** et créer l'API (FastAPI) : `POST /index`, `GET /stats`, `POST /search`.",
            ],
        }
    return {
        "obs": [
            f"- **e5-base tốt hơn ở mọi nơi**: {len(e5_conf)} cấu hình của nó chiếm {first_e5} hạng đầu. hit@5 trung "
            f"bình {fr2(e5['hit5'])} so với {fr2(mm['hit5'])} của MiniLM; hit@1 trung bình {fr2(e5['hit1'])} so với "
            f"{fr2(mm['hit1'])}.",
            f"- Với e5-base, cách cắt và kích thước ít ảnh hưởng: hit@5 từ {fr2(e5_min)} đến {fr2(e5_max)}.",
            f"- **Đoạn bị cắt cụt**: MiniLM đọc 128 token; trung bình {pct(mm['tronques'])} đoạn của nó bị cắt cụt "
            f"(tối đa {pct(mini_cut)}). e5-base đọc 512 token: {pct(e5['tronques'])}.",
            f"- **RFC**: với câu hỏi tiếng Pháp, e5-base đưa trung bình {fr2(e5['rfc'])} đoạn RFC vào top 5, MiniLM "
            f"{fr2(mm['rfc'])}. Câu hỏi tiếng Anh: hit@5 {fr2(e5['en_hit5'])} (e5-base) và {fr2(mm['en_hit5'])} (MiniLM).",
            f"- Câu khó nhất bây giờ là **{hq}** (thẻ « pct » của RFC 7489): {hq_n}/{n_conf} cấu hình không tìm được. "
            "Định nghĩa bắt đầu ở trang 18 và kết thúc ở trang 19, và RFC 9989 cũng nói về « pct ».\n",
        ],
        "before_after": [
            "Tôi đã thay đổi hai thứ: văn bản vector hóa và bộ câu hỏi. Cột giữa tách riêng hai ảnh hưởng (cùng câu "
            "hỏi, văn bản mới).\n",
            f"- **Nhãn tài liệu giúp e5-base rất nhiều.** Trên 10 câu hỏi ban đầu, hit@5 trung bình tăng từ "
            f"{fr2(v1e['hit5'])} lên {fr2(e5['old_hit5'])}, hit@1 từ {fr2(v1e['hit1'])} lên {fr2(e5['old_hit1'])}. "
            f"Kết quả đầu tiên đến từ đúng tài liệu trong {pct(e5d_new)} trường hợp (trước: {pct(e5d_old)}). Q03 "
            f"được {F['q03']['e5-base']}/9 cấu hình e5 tìm thấy (trước: {F['q03_old']['e5-base']}).",
            f"- **Nó làm MiniLM kém đi.** Trên cùng 10 câu, hit@5 trung bình giảm từ {fr2(v1m['hit5'])} xuống "
            f"{fr2(mm['old_hit5'])}, hit@1 từ {fr2(v1m['hit1'])} xuống {fr2(mm['old_hit1'])}. Đúng tài liệu ở hạng 1 "
            f"ít hơn ({pct(d1_old)} → {pct(d1_new)}). Giả thuyết của tôi: nhãn chiếm một phần trong 128 token của "
            "MiniLM và làm các đoạn của cùng một tài liệu giống nhau hơn.",
            f"- 11 câu hỏi mới ít làm thay đổi điểm của e5-base: điểm trên 10 câu và trên {F['n_q']} câu gần nhau.\n",
        ],
        "choice": [
            "- **Hai quy tắc cho cùng một cấu hình thắng.**" if same_winner else
            f"- Quy tắc cũ chọn {config_name(F['strict_row'], strat)}.",
            f"- Với quy tắc bằng nhau, {len(pool)} cấu hình được coi là « bằng nhau » về hit@5 (ít nhất "
            f"{fr2(min(c['resultats']['global']['hit@5'] for c in pool))}). Cấu hình này có hit@1 tốt nhất "
            f"({fr2(g['hit@1'])}), rồi MRR tốt nhất ({fr2(g['mrr'])}).",
            f"- Có đoạn đúng trong top 5 cho cả **{F['n_q']} câu hỏi**, và ở hạng 1 cho **{n_top1}** câu. Gần như "
            "không có RFC cho câu hỏi tiếng Pháp, không có đoạn bị cắt cụt.",
            "- Chi phí: e5-base chậm hơn MiniLM 5 lần. Vector chỉ tính một lần (ở đây khoảng 6 phút); sau đó mỗi "
            "câu hỏi xử lý nhanh.",
            "- **Điểm yếu:** đoạn 300 ký tự ngắn và hay bị cắt giữa câu (mục 8). LLM sẽ nhận 5 × 300 ký tự. Ở bước 5, "
            f"tôi sẽ so sánh với cấu hình tốt nhất có đoạn dài ({second_name}, hạng {second['rang_choix']}: hit@5 "
            f"{fr2(g2['hit@5'])}, hit@1 {fr2(g2['hit@1'])}), đoạn 800 ký tự.\n",
        ],
        "reading": [
            "- Không đoạn nào sai hay lạc đề, và tiêu đề giúp hiểu. Nhưng 4/5 đoạn bắt đầu hoặc kết thúc giữa câu: "
            "đó là điểm yếu của cách cắt độ dài cố định.",
            "- Đoạn 2 cho thấy một lỗi của bước 2: số thứ tự biện pháp (« 29 ») nằm giữa tiêu đề. Cùng tài liệu đó "
            "còn có nhãn « RENFORCÉ » bị đọc thành tiêu đề. Tôi sẽ sửa cả hai ở đầu bước 4.\n",
        ],
        "limits": [
            f"- {F['n_q']} câu hỏi tốt hơn 10, nhưng một câu vẫn bằng {fr2(1 / F['n_q'])}. 11 câu hỏi mới được chuẩn "
            "bị cùng trợ lý AI; một script đã kiểm tra từng trích dẫn trong tài liệu.",
            "- hit@K đo việc tìm kiếm, không đo câu trả lời. Lựa chọn sẽ được kiểm tra lại ở bước 5 với câu trả lời "
            "của LLM.",
            "- **Bước 4:** sửa hai lỗi của tài liệu « hygiène », rồi đưa đoạn và vector vào **Chroma** và tạo API "
            "(FastAPI): `POST /index`, `GET /stats`, `POST /search`.\n",
        ],
    }


# --------------------------------------------------------------------------- #
# 1. Report (simple French, B1)
# --------------------------------------------------------------------------- #
def report_fr_head(F: dict) -> list[str]:
    """Sections 1 to 4: goal, cutting, models, measure (do not depend on the results)."""
    b = F["means_v1"]["bge-m3"]
    mini, e5 = F["means_v1"]["MiniLM-L12"], F["means_v1"]["e5-base"]
    t = F["temps_v1"]
    n_conf = len(F["res"]["configurations"])
    return [
        "# PhishRAG — Étape 3 : découper les textes et les transformer en vecteurs",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Le but de l'étape",
        "- Un document entier est trop long pour la recherche. Je le coupe en **passages** (en anglais *chunks*) "
        "de quelques centaines de caractères.",
        "- Ensuite, un **modèle d'embedding** transforme chaque passage en **vecteur** : une liste de nombres qui "
        "représente le sens du texte. Deux textes proches ont des vecteurs proches.",
        "- Pour une question, je cherche les 5 passages les plus proches (**similarité cosinus**).",
        "- **Entrée :** les 28 textes propres de `data/clean/`. **Sortie :** les passages et leurs vecteurs dans "
        "`data/chunks/`, et le tableau des résultats `data/eval/resultats_boucle_k.json`.",
        f"- J'ai fait **deux comparaisons**. La première : 27 configurations, 10 questions. La deuxième : "
        f"**{n_conf} configurations, {F['n_q']} questions**, avec un texte vectorisé amélioré. Le script "
        "s'appelle `boucle_k.py`, comme dans la fiche.\n",

        "## 2. Découper et vectoriser",
        table(["Stratégie", "Principe", "Passages (taille 500)"], [
            ["Taille fixe", "N caractères, avec un **chevauchement** de 20 % : la fin d'un passage est répétée au "
             "début du suivant. Je ne coupe jamais au milieu d'un mot.", n_count(F, "taille_fixe")],
            ["Paragraphes", "J'ajoute des paragraphes entiers jusqu'à N caractères. Un paragraphe trop long est "
             "recoupé en taille fixe.", n_count(F, "paragraphes")],
            ["Titres", "Un passage par section (entre deux titres). Une section trop longue est recoupée.",
             n_count(F, "titres")],
        ], [16, 64, 20], small=True),
        "- Trois tailles : **300, 500 et 800 caractères** (chevauchement de 60, 100 et 160 caractères).",
        "- Un passage **ne traverse jamais** une page ou une section. Sinon, la citation de la source serait fausse.",
        "- **Texte donné au modèle :** « [éditeur – titre court du document] titre de section : texte ». La fiche "
        "conseille « titre : texte ». J'ajoute le nom du document, car un passage ne dit pas toujours qui parle. "
        "Exemple réel :",
        f"  *{example_embed(F)}*",
        "- Les **métadonnées** pour citer la source (fichier, page, titre) ne changent pas.\n",

        "## 3. Les modèles d'embedding (fiche « choisir ses modèles »)",
        table(["Modèle", "Dim.", "Taille", "Jetons max.", "Préfixes", "Passages / s", "1er calcul"],
              model_rows(F), [31, 7, 9, 10, 18, 11, 14], small=True),
        "- **Dim.** est la longueur du vecteur. Un **jeton** (*token*) est un morceau de mot : 800 caractères "
        "en français font environ 170 à 200 jetons.",
        "- **multilingual-e5** exige un préfixe : « query: » devant la question, « passage: » devant le texte.",
        "- Je n'utilise pas all-MiniLM-L6-v2 : la fiche dit qu'il est fait pour l'anglais.",
        f"- **Le GPU intégré Intel Arc n'est pas utilisé par PyTorch** : tout est calculé sur le processeur. Le "
        f"premier calcul a pris environ **{first_time_minutes(F) // 60} h {first_time_minutes(F) % 60:02d}**. Les "
        "vecteurs sont gardés sur le disque (*cache*). Changer le texte vectorisé oblige à tout recalculer : "
        f"environ {recalc_minutes()} min pour les deux modèles.",
        f"- **J'ai retiré bge-m3 après la première comparaison.** Il était le plus lent "
        f"({t['bge-m3']['passages_par_s']:.0f} passages/s, contre {t['e5-base']['passages_par_s']:.0f} et "
        f"{t['MiniLM-L12']['passages_par_s']:.0f}), avec le hit@5 moyen le plus bas ({fr2(b['hit5'])}, contre "
        f"{fr2(e5['hit5'])} et {fr2(mini['hit5'])}) et le plus de passages RFC dans le top 5 des questions "
        f"françaises ({fr2(b['rfc'])} sur 5, contre {fr2(e5['rfc'])} et {fr2(mini['rfc'])}).\n",

        "## 4. Comment je mesure",
        f"- **Les questions :** mes 10 questions de l'étape 1, plus **11 questions complémentaires** (Q12 à Q22). "
        f"Avec 10 questions, une question changeait le score de 0,1. Avec {F['n_q']}, elle change le score de "
        f"{fr2(1 / F['n_q'])}. Pour chaque nouvelle question, l'extrait exact est vérifié dans le document, à la "
        "bonne page. Elles couvrent 12 documents qui n'avaient pas de question.",
        f"- **hit@K** : la part des questions où un **bon passage** (bon fichier, bonne page ou section) est dans "
        "les K premiers résultats (K = 1, 3, 5). **MRR** : la moyenne de 1/rang du premier bon passage.",
        f"- Deux groupes : questions sur des documents **français** ({F['n_q'] - F['n_en']}) et sur des documents "
        f"**anglais** ({F['n_en']} : Q04, Q05, Q18, Q20). Je compte les **passages RFC dans le top 5** des questions "
        "françaises, et le **% de passages tronqués** : un passage trop long pour le modèle n'est lu qu'au début.",
        "- **Règle de choix, fixée avant la 1re comparaison :** 1) hit@5 le plus haut, car l'étape 5 donne 5 "
        "passages au LLM ; 2) puis hit@1 ; 3) puis MRR ; 4) puis moins de RFC ; 5) puis le modèle le plus léger.",
        "- **Règle nouvelle, ajoutée avant la 2e comparaison :** si deux hit@5 ont un écart d'**une question au "
        "plus**, ils sont considérés comme égaux, et je regarde le critère suivant.\n",
    ]


def report_fr(F: dict) -> str:
    best, row = F["best"], F["best_row"]
    g, fr, en = row["resultats"]["global"], row["resultats"]["fr"], row["resultats"]["en"]
    C = comments(F)
    L = report_fr_head(F) + [
        f"## 5. Les résultats de la 2e comparaison ({len(F['res']['configurations'])} configurations, "
        f"{F['n_q']} questions)",
        f"![hit@K des configurations]({fig_ref(F['figure'])})\n",
        "Classement selon ma règle de choix. **En gras : la configuration choisie.** FR / EN : hit@5 des questions "
        "sur des documents français / anglais. RFC : passages RFC dans le top 5 des questions françaises.",
        table(["Rang", "Configuration", "hit@1", "hit@3", "hit@5", "MRR", "FR", "EN", "RFC", "Tronqués"],
              results_rows(F, STRAT_FR), [6, 30, 8, 8, 8, 8, 8, 8, 7, 9], small=True),
        "Moyennes des 9 configurations de chaque modèle :",
        table(["Modèle", "hit@1", "hit@5", "MRR", "hit@5 FR", "hit@5 EN", "RFC (FR)", "Tronqués"],
              mean_rows(F), [18, 11, 11, 11, 12, 12, 12, 13], small=True),
        *C["obs"],

        "## 6. Avant / après : une comparaison honnête",
        "Mêmes configurations, trois mesures : **hit@1 / hit@5 / MRR**.",
        table(["Configuration", "1re comparaison (10 questions, ancien texte)",
               "2e comparaison, mêmes 10 questions", f"2e comparaison, {F['n_q']} questions"],
              before_after_rows(F), [28, 24, 24, 24], small=True),
        *C["before_after"],

        "## 7. Mon choix, avec les chiffres",
        f"Ma règle choisit **{STRAT_FR[best['strategie']].lower()}, {best['taille']} caractères, "
        f"{best['modele'].split('/')[-1]}** (chevauchement {best['chevauchement']}) : hit@1 "
        f"{fr2(g['hit@1'])}, hit@5 {fr2(g['hit@5'])}, MRR {fr2(g['mrr'])}, hit@5 FR {fr2(fr['hit@5'])} et EN "
        f"{fr2(en['hit@5'])}, {fr2(fr['rfc_dans_top5_moyen'])} passage RFC dans le top 5, "
        f"{pct(row['part_tronques'])} de passages tronqués.\n",
        *C["choice"],

        "## 8. Lecture de 5 passages au hasard (conseil de la fiche)",
        table(["Passage", "Lieu", "Car.", "Mon avis"], sample_rows(F), [38, 8, 6, 48], small=True),
        *C["reading"],

        "## 9. La vérification",
        f"- `chunk_embed.py` reconstruit la configuration choisie : **{num(F['meta']['nb_passages'])} passages**, "
        f"des vecteurs de {F['meta']['dimension']} nombres. Il retrouve hit@5 = {fr2(g['hit@5'])}.",
        "- Le nom du modèle est enregistré avec les vecteurs. Une recherche avec un autre modèle donne une erreur.",
        f"- **{F['n_tests']} tests** automatiques (pytest) passent : découpage, libellé du document, règle de "
        "choix, extraits des 22 questions, fichiers produits.",
        "- J'ai aussi corrigé quatre défauts de l'étape 2 : pieds de page alternés, sommaires, points de conduite, "
        "références des RFC.\n",

        "## 10. Les limites et la suite",
        *C["limits"],
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("découpage (chunking)", "cắt văn bản thành đoạn nhỏ"),
    ("passage (chunk)", "đoạn: một phần nhỏ của tài liệu, đơn vị để tìm kiếm"),
    ("chevauchement", "phần chồng lấn: cuối đoạn trước lặp lại ở đầu đoạn sau"),
    ("vecteur", "vector: dãy số biểu diễn ý nghĩa của văn bản"),
    ("modèle d'embedding", "model biến văn bản thành vector"),
    ("jeton (token)", "token: một mẩu của từ; model chỉ đọc được số token giới hạn"),
    ("tronqué", "bị cắt cụt: model chỉ đọc phần đầu của đoạn"),
    ("préfixe (query: / passage:)", "tiền tố bắt buộc của model e5"),
    ("similarité cosinus", "độ tương đồng cosin: hai vector gần nhau thì hai văn bản gần nghĩa"),
    ("hit@K", "tỉ lệ câu hỏi có đoạn đúng trong K kết quả đầu"),
    ("MRR (rang réciproque moyen)", "trung bình của 1/thứ hạng của đoạn đúng đầu tiên"),
    ("libellé du document", "nhãn tài liệu: « nhà xuất bản – tên ngắn » đặt trước mỗi đoạn"),
    ("règle d'égalité", "quy tắc bằng nhau: chênh hit@5 ≤ 1 câu hỏi thì coi như bằng nhau"),
    ("question complémentaire", "câu hỏi bổ sung (Q12–Q22), thêm ở bước 3"),
    ("cache", "bộ nhớ đệm: lưu vector đã tính để không tính lại"),
]


def report_vi_head(F: dict) -> list[str]:
    b = F["means_v1"]["bge-m3"]
    mini, e5 = F["means_v1"]["MiniLM-L12"], F["means_v1"]["e5-base"]
    t = F["temps_v1"]
    n_conf = len(F["res"]["configurations"])
    return [
        "# PhishRAG — Bước 3 (Étape 3): cắt văn bản và biến thành vector",
        f"*Bản tiếng Việt của 1_rapport_etape3_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Mục tiêu của bước này (Le but de l'étape)",
        "- Cả một tài liệu thì quá dài để tìm kiếm. Tôi cắt nó thành **đoạn** (*passages*, tiếng Anh *chunks*) "
        "dài vài trăm ký tự.",
        "- Sau đó, một **model embedding** biến mỗi đoạn thành một **vector**: dãy số biểu diễn ý nghĩa. Hai văn "
        "bản gần nghĩa thì có vector gần nhau.",
        "- Với một câu hỏi, tôi tìm 5 đoạn gần nhất (**độ tương đồng cosin**, *similarité cosinus*).",
        "- **Đầu vào:** 28 văn bản sạch trong `data/clean/`. **Đầu ra:** các đoạn và vector trong `data/chunks/`, "
        "và bảng kết quả `data/eval/resultats_boucle_k.json`.",
        f"- Tôi so sánh **hai lần**. Lần 1: 27 cấu hình, 10 câu hỏi. Lần 2: **{n_conf} cấu hình, {F['n_q']} câu "
        "hỏi**, với văn bản vector hóa tốt hơn. Script tên là `boucle_k.py`, giống trong fiche.\n",

        "## 2. Cắt và vector hóa (Découper et vectoriser)",
        table(["Cách cắt", "Nguyên tắc", "Số đoạn (cỡ 500)"], [
            ["Độ dài cố định (taille fixe)", "N ký tự, **chồng lấn** 20 %: cuối đoạn trước lặp lại ở đầu đoạn sau. "
             "Không bao giờ cắt giữa một chữ.", n_count(F, "taille_fixe")],
            ["Theo đoạn văn (paragraphes)", "Gom các đoạn văn trọn vẹn đến N ký tự. Đoạn văn quá dài thì cắt lại "
             "theo độ dài cố định.", n_count(F, "paragraphes")],
            ["Theo tiêu đề (titres)", "Mỗi mục (giữa hai tiêu đề) là một đoạn. Mục quá dài thì cắt lại.",
             n_count(F, "titres")],
        ], [22, 58, 20], small=True),
        "- Ba kích thước: **300, 500 và 800 ký tự** (chồng lấn 60, 100 và 160 ký tự).",
        "- Một đoạn **không bao giờ vượt qua** ranh giới trang hoặc mục. Nếu không, trích dẫn nguồn sẽ sai.",
        "- **Văn bản đưa vào model:** « [nhà xuất bản – tên ngắn của tài liệu] tiêu đề mục : văn bản ». Fiche "
        "khuyên « titre : texte ». Tôi thêm tên tài liệu, vì một đoạn không phải lúc nào cũng nói ai là người viết. "
        "Ví dụ thật:",
        f"  *{example_embed(F)}*",
        "- **Metadata** để trích dẫn nguồn (file, trang, tiêu đề) không thay đổi.\n",

        "## 3. Các model embedding (fiche « choisir ses modèles »)",
        table(["Model", "Số chiều", "Dung lượng", "Token tối đa", "Tiền tố", "Đoạn / giây", "Lần tính đầu"],
              model_rows(F, vi=True), [29, 8, 10, 10, 17, 11, 15], small=True),
        "- **Số chiều** là độ dài của vector. **Token** là một mẩu của từ: 800 ký tự tiếng Pháp khoảng 170 đến "
        "200 token.",
        "- **multilingual-e5** bắt buộc có tiền tố: « query: » trước câu hỏi, « passage: » trước văn bản.",
        "- Không dùng all-MiniLM-L6-v2: fiche nói model này làm cho tiếng Anh.",
        f"- **GPU tích hợp Intel Arc không được PyTorch sử dụng** (*le GPU intégré Intel Arc n'est pas utilisé par "
        f"PyTorch*): mọi thứ tính bằng CPU. Lần tính đầu mất khoảng **{first_time_minutes(F) // 60} giờ "
        f"{first_time_minutes(F) % 60:02d} phút**. Vector được lưu trên đĩa (*cache*). Đổi văn bản vector hóa thì "
        f"phải tính lại tất cả: khoảng {recalc_minutes()} phút cho hai model.",
        f"- **Tôi bỏ bge-m3 sau lần so sánh 1.** Nó chậm nhất ({t['bge-m3']['passages_par_s']:.0f} đoạn/giây, so với "
        f"{t['e5-base']['passages_par_s']:.0f} và {t['MiniLM-L12']['passages_par_s']:.0f}), hit@5 trung bình thấp "
        f"nhất ({fr2(b['hit5'])}, so với {fr2(e5['hit5'])} và {fr2(mini['hit5'])}) và bị đoạn RFC chiếm chỗ nhiều "
        f"nhất trong top 5 của câu hỏi tiếng Pháp ({fr2(b['rfc'])} trên 5, so với {fr2(e5['rfc'])} và "
        f"{fr2(mini['rfc'])}).\n",

        "## 4. Cách đo (Comment je mesure)",
        f"- **Câu hỏi:** 10 câu của bước 1, cộng **11 câu hỏi bổ sung** (Q12 đến Q22). Với 10 câu, một câu thay đổi "
        f"điểm 0,1. Với {F['n_q']} câu, một câu chỉ thay đổi {fr2(1 / F['n_q'])}. Với mỗi câu mới, trích dẫn chính "
        "xác được kiểm tra trong tài liệu, ở đúng trang. Chúng bao phủ 12 tài liệu trước đây chưa có câu hỏi.",
        "- **hit@K**: tỉ lệ câu hỏi có **đoạn đúng** (đúng file, đúng trang hoặc mục) trong K kết quả đầu "
        "(K = 1, 3, 5). **MRR**: trung bình của 1/thứ hạng của đoạn đúng đầu tiên.",
        f"- Hai nhóm: câu hỏi về tài liệu **tiếng Pháp** ({F['n_q'] - F['n_en']}) và **tiếng Anh** ({F['n_en']}: "
        "Q04, Q05, Q18, Q20). Tôi đếm **số đoạn RFC trong top 5** của câu hỏi tiếng Pháp, và **% đoạn bị cắt cụt** "
        "(*tronqués*): đoạn quá dài so với model thì chỉ phần đầu được đọc.",
        "- **Quy tắc chọn, cố định trước lần 1:** 1) hit@5 cao nhất, vì bước 5 đưa 5 đoạn cho LLM; 2) rồi hit@1; "
        "3) rồi MRR; 4) rồi ít RFC hơn; 5) rồi model nhẹ hơn.",
        "- **Quy tắc mới, thêm trước lần 2:** nếu hai hit@5 chênh nhau **nhiều nhất một câu hỏi**, coi như bằng "
        "nhau, và xét tiêu chí tiếp theo.\n",
    ]


def report_vi(F: dict) -> str:
    best, row = F["best"], F["best_row"]
    g, fr, en = row["resultats"]["global"], row["resultats"]["fr"], row["resultats"]["en"]
    C = comments(F, vi=True)
    L = report_vi_head(F) + [
        f"## 5. Kết quả lần so sánh 2 ({len(F['res']['configurations'])} cấu hình, {F['n_q']} câu hỏi)",
        f"![hit@K des configurations]({fig_ref(F['figure'])})\n",
        "Xếp hạng theo quy tắc chọn. **In đậm: cấu hình được chọn.** FR / EN: hit@5 của câu hỏi về tài liệu tiếng "
        "Pháp / tiếng Anh. RFC: số đoạn RFC trong top 5 của câu hỏi tiếng Pháp. Cắt cụt: % đoạn *tronqués*.",
        table(["Hạng", "Cấu hình", "hit@1", "hit@3", "hit@5", "MRR", "FR", "EN", "RFC", "Cắt cụt"],
              results_rows(F, STRAT_VI), [6, 30, 8, 8, 8, 8, 8, 8, 7, 9], small=True),
        "Trung bình của 9 cấu hình mỗi model:",
        table(["Model", "hit@1", "hit@5", "MRR", "hit@5 FR", "hit@5 EN", "RFC (FR)", "Cắt cụt"],
              mean_rows(F), [18, 11, 11, 11, 12, 12, 12, 13], small=True),
        *C["obs"],

        "## 6. Trước / sau: so sánh trung thực (Avant / après)",
        "Cùng cấu hình, ba phép đo: **hit@1 / hit@5 / MRR**.",
        table(["Cấu hình", "Lần 1 (10 câu, văn bản cũ)", "Lần 2, cùng 10 câu", f"Lần 2, {F['n_q']} câu"],
              before_after_rows(F, vi=True), [28, 24, 24, 24], small=True),
        *C["before_after"],

        "## 7. Lựa chọn của tôi, với số liệu (Mon choix)",
        f"Quy tắc chọn **{STRAT_VI[best['strategie']].lower()}, {best['taille']} ký tự, "
        f"{best['modele'].split('/')[-1]}** (chồng lấn {best['chevauchement']}): hit@1 {fr2(g['hit@1'])}, hit@5 "
        f"{fr2(g['hit@5'])}, MRR {fr2(g['mrr'])}, hit@5 FR {fr2(fr['hit@5'])} và EN {fr2(en['hit@5'])}, "
        f"{fr2(fr['rfc_dans_top5_moyen'])} đoạn RFC trong top 5, {pct(row['part_tronques'])} đoạn bị cắt cụt.\n",
        *C["choice"],

        "## 8. Đọc 5 đoạn ngẫu nhiên (lời khuyên của fiche)",
        table(["Đoạn", "Vị trí", "Ký tự", "Nhận xét"], sample_rows(F, vi=True), [38, 9, 6, 47], small=True),
        *C["reading"],

        "## 9. Kiểm tra (La vérification)",
        f"- `chunk_embed.py` tạo lại cấu hình được chọn: **{num(F['meta']['nb_passages'])} đoạn**, vector "
        f"{F['meta']['dimension']} số. Kết quả kiểm tra lại: hit@5 = {fr2(g['hit@5'])}.",
        "- Tên model được lưu cùng vector. Tìm kiếm bằng model khác sẽ báo lỗi.",
        f"- **{F['n_tests']} bài kiểm thử** (pytest) đều đạt: cách cắt, nhãn tài liệu, quy tắc chọn, trích dẫn của "
        "22 câu hỏi, các file đầu ra.",
        "- Tôi cũng sửa bốn lỗi của bước 2: chân trang xen kẽ, trang mục lục, dấu chấm dẫn, tài liệu tham khảo của RFC.\n",

        "## 10. Giới hạn và bước tiếp theo",
        *C["limits"],

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [34, 66], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Entry point used by build_report.py
# --------------------------------------------------------------------------- #
def etape3_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        F["figure"] = figure_hit_k(F)
        if "rapport" in kinds:
            docs.append((doc_name(3, "rapport"), report_fr(F), "PhishRAG — Rapport de l'Étape 3",
                         FR_CHARS + ["hit@5", "chevauchement"], 5))
        if "vi" in kinds:
            docs.append((doc_name(3, "vi"), report_vi(F), "PhishRAG — Báo cáo Bước 3 (bản tiếng Việt)",
                         VI_CHARS + ["chồng lấn", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(3, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 3",
                         ["Étape", "ç", "vector", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape3
        docs.append((doc_name(3, "code"), code_etape3(), "PhishRAG — Cấu trúc code, Bước 3 (Étape 3)",
                     VI_CHARS + ["é"], 6))
    return docs


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    best, g = F["best"], F["best_row"]["resultats"]["global"]
    model = short_name(best["modele"])
    strat_fr, strat_vi = STRAT_FR[best["strategie"]].lower(), STRAT_VI[best["strategie"]].lower()
    mm, e5 = F["means"]["MiniLM-L12"], F["means"]["e5-base"]
    script = [
        ("À l'étape 3, je coupe mes textes en passages et je les transforme en vecteurs.",
         "Ở bước 3, tôi cắt văn bản thành đoạn và biến chúng thành vector."),
        ("Un vecteur est une liste de nombres qui représente le sens d'un texte.",
         "Vector là một dãy số biểu diễn ý nghĩa của văn bản."),
        ("Un passage ne traverse jamais une page. Ainsi, la source citée est exacte.",
         "Một đoạn không bao giờ vượt qua một trang. Nhờ vậy, nguồn trích dẫn luôn chính xác."),
        ("Devant chaque passage, j'écris le nom du document. Le modèle sait alors qui parle.",
         "Trước mỗi đoạn, tôi ghi tên tài liệu. Nhờ vậy model biết ai là người viết."),
        (f"J'ai ajouté 11 questions. Avec {F['n_q']} questions, une erreur pèse moins.",
         f"Tôi thêm 11 câu hỏi. Với {F['n_q']} câu hỏi, một lỗi ảnh hưởng ít hơn."),
        ("J'ai retiré bge-m3 : il était le plus lent et le moins bon.",
         "Tôi bỏ bge-m3: nó chậm nhất và kém nhất."),
        ("Je mesure le hit@K : un bon passage est-il dans les K premiers résultats ?",
         "Tôi đo hit@K: đoạn đúng có nằm trong K kết quả đầu không?"),
        ("Ma règle de choix est écrite à l'avance. Un écart d'une seule question compte comme une égalité.",
         "Quy tắc chọn được viết trước. Chênh một câu hỏi thì coi như bằng nhau."),
        (f"Je choisis {model}, {strat_fr} de {best['taille']} caractères : hit@5 = {fr2(g['hit@5'])}, "
         f"hit@1 = {fr2(g['hit@1'])}.",
         f"Tôi chọn {model}, {strat_vi} {best['taille']} ký tự: hit@5 = {fr2(g['hit@5'])}, hit@1 = {fr2(g['hit@1'])}."),
        ("À l'étape 4, je mets ces vecteurs dans la base Chroma et je crée l'API.",
         "Ở bước 4, tôi đưa các vector vào Chroma và tạo API."),
    ]
    qa = [
        ("Pourquoi un chevauchement ?",
         "Une idée peut être coupée entre deux passages. Avec le chevauchement, elle reste entière dans un des deux.",
         "Vì sao có chồng lấn? — Một ý có thể bị cắt giữa hai đoạn. Có chồng lấn thì ý đó vẫn trọn vẹn trong "
         "một trong hai đoạn."),
        ("Vous avez changé la règle après avoir vu les résultats ?",
         "J'ai gardé l'ancienne règle et j'ai ajouté une règle écrite avant la 2e comparaison. Je donne aussi le "
         "résultat de l'ancienne règle.",
         "Bạn đổi quy tắc sau khi xem kết quả? — Tôi giữ quy tắc cũ và thêm một quy tắc, viết trước lần so sánh 2. "
         "Tôi cũng ghi kết quả theo quy tắc cũ."),
        ("Qui a écrit les nouvelles questions ?",
         "Elles ont été préparées avec un assistant. J'ai vérifié chaque extrait dans le document, à la bonne page, "
         "avec un script.",
         "Ai viết các câu hỏi mới? — Được chuẩn bị cùng trợ lý AI. Mỗi trích dẫn được kiểm tra bằng script trong "
         "tài liệu, ở đúng trang."),
        ("Que veut dire « passage tronqué » ?",
         f"Le modèle lit un nombre limité de jetons. MiniLM lit 128 jetons, e5-base 512. Au-delà, la fin du passage "
         f"n'est pas dans le vecteur.",
         "« Đoạn bị cắt cụt » là gì? — Model chỉ đọc số token giới hạn: MiniLM 128, e5-base 512. Phần sau giới hạn "
         "không có trong vector."),
        ("Que se passe-t-il si vous changez de modèle ?",
         "Il faut recalculer tous les vecteurs. Le nom du modèle est enregistré ; une recherche avec un autre "
         "modèle donne une erreur.",
         "Đổi model thì sao? — Phải tính lại toàn bộ vector. Tên model được lưu; tìm bằng model khác sẽ báo lỗi."),
    ]
    L = ["# Aide-mémoire oral — Étape 3",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, a, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {a}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[a, b] for a, b in GLOSSARY], [34, 66], small=True))
    return "\n".join(L)

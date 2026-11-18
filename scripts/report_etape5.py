"""Content of the Étape 5 documents (search and RAG), written to docs/etape5/.

    1_rapport_etape5_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape5_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape5.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape5_vi.pdf        code structure (content in report_code.py)
    figures/comparaison_llm.png two small panels: right and sourced answers / seconds per question (round 1)
    figures/comparaison_tour2.png right and sourced answers of round 2 (18/11)

Numbers come from data/eval/resultats_rag.json and resultats_rag_tour2.json (scripts/compare_rag.py), data/eval/resultats_test_final_etape5.json
(scripts/test_final.py) and docs/etape5/exemple_ask.json (a real answer of POST /ask).
Measures made by hand and written in docs/CHOIX.md are the constants below. The sentences are written by hand.
"""
from __future__ import annotations

import json
from datetime import date

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from build_report import FR_CHARS, MOIS, VI_CHARS, doc_name, fig_dir, fig_ref, table  # noqa: E402
from phishrag.config import path  # noqa: E402
from phishrag.rag import SYSTEM_PROMPT  # noqa: E402

# Measures of 15/11 written in docs/CHOIX.md (not saved by a script)
VULKAN = {"llama_cpu": 7.5, "llama_gpu": 4.3}   # tokens/s, first test (same prompt)
SLOW_MISTRAL = 4.0                              # tokens/s during the first ~10 minutes (machine busy)
# Round 2 (18/11): memory of the llama-server process, one model loaded alone (Ollama /api/ps is wrong for
# gemma4: 1.93 GB announced). Measured by hand, written in docs/CHOIX.md.
MEM_REAL = {"llama3.2:3b": 2.45, "qwen3.5:4b": 3.54, "gemma4:e4b": 6.56}
BLUE, MUTED, INK, INK2, GRID = "#2a78d6", "#b9c7d8", "#0b0b0b", "#52514e", "#e4e3df"


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def fr1(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def today_fr() -> str:
    t = date.today()
    return f"{t.day} {MOIS[t.month - 1]} {t.year}"


def collect_facts() -> dict:
    from report_etape2 import count_tests

    res = load(path("questions").parent / "resultats_rag.json")
    test = load(path("questions").parent / "resultats_test_final_etape5.json")
    combos = {(c["llm"], c["strategie"]): c for c in res["combinaisons"]}
    best = next(c for c in res["combinaisons"] if c["nom"] == res["classement"][0])
    t2 = load(path("questions").parent / "resultats_rag_tour2.json")
    return {"res": res, "combos": combos, "best": best, "test": test, "n_tests": count_tests(),
            "ask": load(path("docs") / "etape5" / "exemple_ask.json"),
            "n_q": best["resume"]["n_questions"],
            "t2": t2, "t2_best": next(c for c in t2["combinaisons"] if c["nom"] == t2["classement"][0])}


def t2_label(c: dict, vi: bool = False) -> str:
    """Short name of a round-2 combination: model, prompt, context."""
    ctx = ("ngữ cảnh mở rộng" if vi else "contexte élargi") if c["contexte_elargi"] else \
        ("đoạn 300 riêng lẻ" if vi else "passages seuls")
    return f"{c['llm']} · prompt {c['prompt']} · {ctx}"


def t2_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    for c in F["t2"]["combinaisons"]:
        s = c["resume"]
        name = f"**{t2_label(c, vi)}**" if c is F["t2_best"] else t2_label(c, vi)
        q11 = ("từ chối" if s["refus_q11"] else "**bịa**") if vi else ("refus" if s["refus_q11"] else "**invente**")
        rows.append([name, f"{s['juste_et_sourcee']}/{s['n_questions']}", str(s["juste"]), q11,
                     str(s["reponses_avec_nombres_hors_contexte"]), str(s["sans_citation"]),
                     f"{fr1(s['duree_moyenne_s'])} s", f"{fr1(MEM_REAL[c['llm']])} Go"])
    return rows


ORDER =[("llama3.2:3b", "taille_fixe"), ("llama3.2:3b", "paragraphes"), ("mistral", "taille_fixe"),
         ("mistral", "paragraphes")]
LABEL = {"taille_fixe": "taille fixe 300", "paragraphes": "paragraphes 800"}
LABEL_VI = {"taille_fixe": "độ dài cố định 300", "paragraphes": "theo đoạn văn 800"}


def figure(F: dict):
    """Two panels, one measure each (no dual axis). One hue: the chosen combination in blue, others muted."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.5), dpi=200, sharey=True)
    names = [f"{llm.split(':')[0].replace('llama3.2', 'llama3.2:3b')} · {LABEL[s]}" for llm, s in ORDER]
    for ax, key, title, unit in ((axes[0], "juste_et_sourcee", f"Réponses justes et sourcées (sur {F['n_q']})", ""),
                                 (axes[1], "duree_moyenne_s", "Secondes par question (CPU)", " s")):
        vals = [F["combos"][k]["resume"][key] for k in ORDER]
        colors = [BLUE if F["combos"][k] is F["best"] else MUTED for k in ORDER]
        ys = list(range(len(ORDER)))[::-1]
        ax.barh(ys, vals, height=0.56, color=colors, edgecolor="white", linewidth=2)
        for y, v, k in zip(ys, vals, ORDER):
            note = "  (éliminé : invente Q11)" if key == "juste_et_sourcee" and k == ("mistral", "paragraphes") else ""
            ax.text(v, y, f" {fr1(v, 0) if isinstance(v, int) else fr1(v)}{unit}{note}", va="center", fontsize=8,
                    color=INK2)
        ax.set_title(title, loc="left", fontsize=9, color=INK, pad=5)
        ax.set_xlim(0, max(vals) * (1.9 if key == "juste_et_sourcee" else 1.25))
        ax.xaxis.grid(True, color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0, labelsize=7.5)
    axes[0].set_yticks(list(range(len(ORDER)))[::-1])
    axes[0].set_yticklabels(names)
    fig.tight_layout(pad=0.4)
    out = fig_dir(5)
    out.mkdir(parents=True, exist_ok=True)
    out = out / "comparaison_llm.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def figure_t2(F: dict):
    """Round 2: right and sourced answers per combination (one measure, chosen one in blue)."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    combos = F["t2"]["combinaisons"]
    fig, ax = plt.subplots(figsize=(7.6, 2.2), dpi=200)
    ys = list(range(len(combos)))[::-1]
    vals = [c["resume"]["juste_et_sourcee"] for c in combos]
    ax.barh(ys, vals, height=0.56, color=[BLUE if c is F["t2_best"] else MUTED for c in combos],
            edgecolor="white", linewidth=2)
    for y, v, c in zip(ys, vals, combos):
        ax.text(v, y, f" {v}   ({fr1(c['resume']['duree_moyenne_s'])} s / question)", va="center", fontsize=8,
                color=INK2)
    ax.set_title(f"2e tour : réponses justes et sourcées (sur {F['n_q']})", loc="left", fontsize=9, color=INK, pad=5)
    ax.set_xlim(0, F["n_q"] * 1.3)
    ax.set_yticks(ys)
    ax.set_yticklabels([t2_label(c) for c in combos])
    ax.xaxis.grid(True, color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, length=0, labelsize=7.5)
    fig.tight_layout(pad=0.4)
    out = fig_dir(5)
    out.mkdir(parents=True, exist_ok=True)
    out = out / "comparaison_tour2.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def results_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    for k in ORDER:
        c = F["combos"][k]
        s = c["resume"]
        name = f"{k[0]} · {(LABEL_VI if vi else LABEL)[k[1]]}"
        name = f"**{name}**" if c is F["best"] else name
        q11 = ("từ chối" if s["refus_q11"] else "**bịa**") if vi else ("refus" if s["refus_q11"] else "**invente**")
        rows.append([name, f"{s['juste_et_sourcee']}/{s['n_questions']}", str(s["juste"]), q11,
                     str(s["reponses_avec_nombres_hors_contexte"]), str(s["sans_citation"]),
                     f"{fr1(s['tokens_par_s_moyen'])}", f"{fr1(s['duree_moyenne_s'])} s", f"{fr1(c['memoire_go'], 2)} Go"])
    return rows


def test_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    for r in F["test"]["reponses"]:
        n = r["note"]
        if n["refus"]:
            verdict = ("từ chối (đúng: tài liệu không có trong cơ sở dữ liệu)" if vi else
                       "refus (correct : document hors de la base)") if n["source_hors_index"] else \
                      ("từ chối (ngữ cảnh thiếu)" if vi else "refus (contexte incomplet)")
        else:
            verdict = ("đúng" if vi else "juste") if n["juste"] else ("một phần" if vi else "partielle")
            verdict += f" ({n['elements']})"
        src = ("có" if vi else "oui") if n["source_citee_juste"] else ("không" if vi else "non")
        rows.append([r["id"], r["question"][:70] + ("…" if len(r["question"]) > 70 else ""), verdict, src])
    return rows


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig, fig2) -> str:
    b, t = F["best"]["resume"], F["test"]["totaux"]
    g = F["t2_best"]["resume"]
    t2 = {c["llm"] + c["prompt"] + str(c["contexte_elargi"]): c["resume"] for c in F["t2"]["combinaisons"]}
    qwen, llama_e = t2["qwen3.5:4bv2True"], t2["llama3.2:3bv2True"]
    llama, mis = F["combos"][("llama3.2:3b", "taille_fixe")], F["combos"][("mistral", "taille_fixe")]
    prompt_head = SYSTEM_PROMPT.splitlines()[1]
    L = [
        "# PhishRAG — Étape 5 : recherche et réponse par un LLM local (RAG)",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Le but de l'étape",
        "- Un **RAG** (génération augmentée par la recherche) répond à une question en deux temps : il **cherche** "
        "les passages utiles, puis un **LLM** (grand modèle de langage) **rédige** la réponse avec ces passages.",
        "- Le LLM tourne **sur mon ordinateur**, avec **Ollama** (logiciel libre). Premier tour : **mistral** "
        "(7 milliards de paramètres) et **llama3.2:3b** (3 milliards). Deuxième tour : deux modèles récents, "
        "**qwen3.5:4b** et **gemma4:e4b**.",
        "- **Entrée :** une question. **Sortie :** une réponse en français et ses sources (fichier + page ou section). "
        "Nouvelle route de l'API : `POST /ask`.\n",

        "## 2. Le pipeline et le prompt",
        "- Question → vecteur → les **5 passages** les plus proches dans Chroma → **prompt** → LLM → réponse.",
        "- Les passages sont numérotés [1] à [5]. Le **prompt** (les consignes données au LLM) reprend la phrase de la "
        "fiche :",
        f"  *« {prompt_head} »*",
        "- J'ajoute : écrire seulement « Je ne sais pas. » si la réponse manque ; ne rien inventer ; citer les numéros "
        "[1]…[5] ; répondre en français, même si le passage est en anglais.",
        "- **Les sources affichées viennent des métadonnées**, pas du LLM : il écrit seulement un numéro, et le "
        "programme le relie au fichier et à la page. Le LLM ne peut donc pas inventer un nom de fichier.",
        "- **Température basse** (0,1 : peu de hasard) et **graine fixe** : j'ai vérifié que la même question donne "
        "exactement la même réponse.\n",

        "## 3. Comment je compare",
        f"- **2 LLM × 2 découpages** (passages de 300 caractères, mon choix de l'étape 3 ; paragraphes de 800 "
        f"caractères, plus complets) × **{F['n_q'] + 1} questions** de validation (dont Q11, absente du corpus).",
        "- **Les 4 critères de la fiche** : **taille** (mémoire), **langue** (réponses en français), **vitesse** "
        "(tokens par seconde ; un token est un morceau de mot), **obéissance** (refuse-t-il Q11 ? invente-t-il ?).",
        "- **Notation simple, écrite avant les essais** : pour chaque question, j'ai noté les idées clés de la réponse "
        "attendue. Une réponse est **juste** si elle contient toutes les idées. Elle est **sourcée** si un passage "
        "cité vient du bon fichier et de la bonne page. Je compte aussi les nombres absents du contexte (signe "
        "d'invention).",
        "- **Règle de choix écrite avant** : 1) refuser Q11 et répondre en français ; 2) le plus de réponses justes "
        "et sourcées (une question d'écart = égalité) ; 3) moins de faux refus ; 4) moins d'inventions ; 5) le plus "
        "rapide.",
        "- Toutes les réponses sont dans `data/eval/reponses_rag.md`, pour les relire.\n",

        "## 4. Les résultats",
        f"![Comparaison des LLM]({fig_ref(fig)})\n",
        table(["Combinaison", "Justes + sourcées", "Justes", "Q11", "Nombres inventés", "Sans citation", "Tokens/s",
               "Temps", "Mémoire"], results_rows(F), [27, 10, 7, 10, 10, 9, 8, 9, 10], small=True),
        "- Pour les 4 combinaisons, la **bonne source est dans les 5 passages** pour les 21 questions : les erreurs "
        "viennent de la rédaction, pas de la recherche.",
        "- **mistral avec les passages de 800 caractères invente** la réponse de Q11 : « 3,86 millions d'euros », "
        "attribués au rapport d'IBM. Cette combinaison est donc éliminée.",
        f"- **Vitesse** : llama écrit **2 fois plus vite** ({fr1(llama['resume']['tokens_par_s_moyen'])} contre "
        f"{fr1(mis['resume']['tokens_par_s_moyen'])} tokens/s) et prend **2 fois moins de mémoire** "
        f"({fr1(llama['memoire_go'], 2)} contre {fr1(mis['memoire_go'], 2)} Go).",
        "- **Langue** : 100 % des réponses en français, même pour les questions sur les RFC anglaises.\n",

        "## 5. Mon choix au premier tour",
        f"La règle choisit **llama3.2:3b avec les passages de 300 caractères** : {b['juste_et_sourcee']} réponses "
        f"justes et sourcées sur {b['n_questions']}, refus de Q11, aucun nombre inventé, "
        f"{fr1(b['duree_moyenne_s'])} s par question.\n",
        "- Les deux combinaisons llama sont à égalité (10 et 9). Les passages de 300 caractères gagnent car ils sont "
        "plus rapides (prompt plus court).",
        "- Les passages de 800 caractères n'améliorent pas les réponses : la question ouverte de l'étape 3 est "
        "réglée.",
        "- Sur ce PC sans carte graphique dédiée, une réponse en 14 s est acceptable pour une démonstration. Avec "
        "mistral, il faudrait 30 à 40 s.\n",

        "## 6. Ce que j'ai vu en relisant le premier tour (honnêteté)",
        "- llama **oublie souvent de citer** ses sources : 7 réponses sur 22 n'ont pas de [n]. Les 5 sources restent "
        "affichées sous la réponse.",
        "- Il **invente parfois des détails sans chiffre**, que ma notation automatique ne voit pas : en Q19, des "
        "phrases d'exemple absentes du document ; en Q22, une mauvaise réponse (mistral se trompe aussi).",
        "- En relisant, j'ai trouvé **deux erreurs dans ma notation** (des guillemets, et « Je ne sais pas » compté "
        "comme non français). Je les ai corrigées pour les 4 combinaisons : **le classement ne change pas**.",
        f"- J'ai essayé le **GPU intégré Intel Arc** : llama écrivait plus lentement ({fr1(VULKAN['llama_gpu'])} contre "
        f"{fr1(VULKAN['llama_cpu'])} tokens/s au même moment) et mistral ne démarrait pas. Je reste sur le processeur.\n",

        "## 7. Deuxième tour : améliorer les réponses (18/11)",
        "Au premier tour, j'ai vu trois faiblesses : llama oublie souvent [n] ; les passages de 300 caractères coupent "
        "les listes ; llama est un modèle de 2024. J'ai fait trois changements :\n",
        "- **Contexte élargi** : la recherche utilise toujours les passages de 300 caractères. Mais le LLM reçoit "
        "chaque passage avec le passage d'avant et celui d'après, **sur la même page** (environ 780 caractères). "
        "Les sources affichées ne changent pas.",
        "- **Prompt v2** : chaque phrase doit finir par un numéro [n]. J'ajoute un court **exemple** de question et "
        "de réponse avec ses numéros. L'exemple parle d'un autre sujet (une médiathèque) : ses faits ne peuvent pas "
        "se mélanger avec le corpus.",
        "- **Deux modèles récents** (2026) des familles proposées par la fiche : **qwen3.5:4b** (Qwen, 3,3 Go) et "
        "**gemma4:e4b** (Gemma, 6,6 Go). Je coupe leur mode « réflexion » : il est trop lent sans carte graphique.",
        "\nMêmes 22 questions, même notation, même règle de choix qu'au premier tour. Les questions de test finales "
        "ne sont pas utilisées.\n",
        f"![Deuxième tour]({fig_ref(fig2)})\n",
        table(["Combinaison", "Justes + sourcées", "Justes", "Q11", "Nombres inventés", "Sans citation", "Temps",
               "Mémoire"], t2_rows(F), [34, 10, 7, 9, 10, 10, 9, 9], small=True),
        "- La configuration du premier tour, relancée, donne **exactement les mêmes 22 réponses** : les écarts "
        "viennent des changements, pas du hasard.",
        f"- **llama ne profite pas des changements.** Avec le prompt v2 seul, il refuse à tort 4 questions. Avec le "
        f"contexte élargi, il trouve plus d'idées justes ({llama_e['juste']}) mais oublie encore [n] "
        f"{llama_e['sans_citation']} fois. Un petit modèle suit mal une consigne plus longue.",
        "- **Les deux modèles récents citent toutes leurs réponses** (0 sans citation), refusent Q11 et n'inventent "
        "aucun nombre.",
        "- **Mémoire** : Ollama annonce 1,9 Go pour gemma4, mais j'ai mesuré **6,6 Go** pour le programme. "
        "Le tableau donne mes mesures.\n",

        "## 8. Mon choix final",
        f"La règle choisit **gemma4:e4b, avec le prompt v2 et le contexte élargi** : {g['juste_et_sourcee']} réponses "
        f"justes et sourcées sur {g['n_questions']} (contre {b['juste_et_sourcee']} au premier tour), refus de Q11, "
        f"{fr1(g['duree_moyenne_s'])} s par question.\n",
        f"- qwen3.5:4b a {qwen['juste_et_sourcee']} réponses : c'est une **égalité** (une question d'écart). gemma "
        f"gagne car il est plus rapide ({fr1(g['duree_moyenne_s'])} s contre {fr1(qwen['duree_moyenne_s'])} s).",
        "- **Inconvénient** : gemma prend plus de mémoire (6,6 Go contre 2,5 Go pour llama). Mon PC a 32 Go, ce n'est "
        "pas un problème. Sur un PC plus petit, **qwen3.5:4b** (3,5 Go) est le bon choix de secours.",
        "- **Limites** : je n'ai pas testé le prompt v2 et le contexte élargi séparément sur les nouveaux modèles. "
        "Q07 reste ratée par tous : le bon passage n'est pas dans les 5 trouvés (problème de recherche).",
        "- **Honnêteté** : l'idée du contexte élargi vient en partie des erreurs du test final (listes coupées). "
        "Mais le choix utilise seulement mes 22 questions. Le vrai contrôle sera le test final de l'étape 8.\n",

        "## 9. Le test final (questions jamais utilisées pour choisir)",
        f"J'ai écrit {F['test']['n_questions']} nouvelles questions. Je les ai lancées **une seule fois**, après avoir "
        "figé les choix du **premier tour** (llama3.2:3b). Les résultats sont donnés tels quels. Je ne le relance pas "
        "après le deuxième tour : une seule exécution par étape.",
        table(["Q", "Question", "Résultat", "Bonne source citée"], test_rows(F), [5, 55, 28, 12], small=True),
        f"- **{t['juste']} justes sur {F['test']['n_questions']}**, {t['partielle']} partielles, {t['refus']} refus. Q6 "
        "porte sur un document **écarté du corpus à l'étape 1** (RFC 8461) : refuser est la bonne réponse.",
        "- **Erreurs** : en Q4 et en Q3, le passage utile manque ou est coupé, et le LLM **complète en inventant** au "
        "lieu de dire « je ne sais pas ». Le score est plus bas que sur mes questions de validation, comme prévu pour "
        "des questions nouvelles. **Je ne change aucun réglage à cause de ce test.**\n",

        "## 10. Vérifications et corrections",
        f"- **{F['n_tests']} tests** automatiques passent. Ils utilisent un faux LLM : ils ne demandent pas Ollama. "
        "Des tests vérifient que les voisins viennent toujours de la même page.",
        "- J'ai corrigé deux défauts de lecture : les numéros de recommandation (« R34 ») au milieu des titres du rapport "
        "CERT-FR, et une phrase coupée de la fiche CERT Santé. Le choix de l'étape 3 ne change pas.",
        "- **Suite (étape 6)** : une interface de chat qui appelle `POST /ask` et affiche les sources sous chaque "
        "réponse.",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("RAG (génération augmentée par la recherche)", "tìm đoạn liên quan rồi để LLM viết câu trả lời từ đó"),
    ("LLM (grand modèle de langage)", "mô hình ngôn ngữ lớn, viết câu trả lời"),
    ("Ollama", "phần mềm chạy LLM trên máy tính cá nhân"),
    ("prompt", "lời dặn / nội dung gửi cho LLM"),
    ("contexte", "các đoạn văn đưa vào prompt"),
    ("token", "mẩu của từ; đơn vị LLM đọc và viết"),
    ("tokens par seconde", "tốc độ viết của LLM"),
    ("température", "mức ngẫu nhiên; thấp = câu trả lời ổn định"),
    ("graine (seed)", "số cố định để kết quả lặp lại được"),
    ("obéissance", "LLM có làm đúng lời dặn không (chỉ dùng contexte, nói « je ne sais pas »)"),
    ("halluciner / inventer", "bịa ra thông tin không có trong tài liệu"),
    ("faux refus", "từ chối sai: nói « je ne sais pas » dù câu trả lời có trong contexte"),
    ("réponse sourcée", "câu trả lời có trích đúng nguồn (đúng file, đúng trang)"),
    ("questions de test finales", "bộ câu hỏi kiểm tra cuối, không dùng để chọn"),
    ("paramètres (7 milliards)", "số tham số của model; càng lớn càng nặng"),
    ("contexte élargi", "ngữ cảnh mở rộng: đoạn tìm được + đoạn liền trước và liền sau"),
]


def report_vi(F: dict, fig, fig2) -> str:
    b, t = F["best"]["resume"], F["test"]["totaux"]
    g = F["t2_best"]["resume"]
    t2 = {c["llm"] + c["prompt"] + str(c["contexte_elargi"]): c["resume"] for c in F["t2"]["combinaisons"]}
    qwen, llama_e = t2["qwen3.5:4bv2True"], t2["llama3.2:3bv2True"]
    llama, mis = F["combos"][("llama3.2:3b", "taille_fixe")], F["combos"][("mistral", "taille_fixe")]
    L = [
        "# PhishRAG — Bước 5 (Étape 5): tìm kiếm và trả lời bằng LLM cục bộ (RAG)",
        f"*Bản tiếng Việt của 1_rapport_etape5_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Mục tiêu (Le but de l'étape)",
        "- **RAG** trả lời câu hỏi theo hai bước: **tìm** các đoạn hữu ích, rồi một **LLM** (mô hình ngôn ngữ lớn) "
        "**viết** câu trả lời từ các đoạn đó.",
        "- LLM chạy **trên máy của tôi**, bằng **Ollama** (phần mềm mã nguồn mở). Vòng 1: **mistral** (7 tỉ tham số) "
        "và **llama3.2:3b** (3 tỉ). Vòng 2: hai model mới, **qwen3.5:4b** và **gemma4:e4b**.",
        "- **Đầu vào:** một câu hỏi. **Đầu ra:** câu trả lời tiếng Pháp và nguồn (file + trang hoặc mục). Route mới "
        "của API: `POST /ask`.\n",

        "## 2. Pipeline và prompt",
        "- Câu hỏi → vector → **5 đoạn** gần nhất trong Chroma → **prompt** → LLM → câu trả lời.",
        "- Các đoạn được đánh số [1] đến [5]. **Prompt** (lời dặn gửi cho LLM) giữ nguyên câu của fiche: « À partir "
        "uniquement du contexte fourni ci-dessous, réponds précisément à la question… ».",
        "- Tôi thêm: nếu không có câu trả lời thì chỉ viết « Je ne sais pas. »; không bịa; trích số [1]…[5]; trả lời "
        "bằng tiếng Pháp, kể cả khi đoạn văn là tiếng Anh.",
        "- **Nguồn hiển thị lấy từ metadata**, không phải từ LLM: LLM chỉ viết một con số, chương trình nối số đó với "
        "file và trang. Vì vậy LLM không thể bịa tên file.",
        "- **Temperature thấp** (0,1: ít ngẫu nhiên) và **seed cố định**: tôi đã kiểm tra, cùng câu hỏi cho đúng cùng "
        "câu trả lời.\n",

        "## 3. Cách so sánh (Comment je compare)",
        f"- **2 LLM × 2 cách cắt** (đoạn 300 ký tự, lựa chọn của bước 3; đoạn văn 800 ký tự, đầy đủ hơn) × "
        f"**{F['n_q'] + 1} câu hỏi** kiểm thử (gồm Q11, không có trong corpus).",
        "- **4 tiêu chí của fiche**: **kích thước** (bộ nhớ), **ngôn ngữ** (trả lời bằng tiếng Pháp), **tốc độ** "
        "(token/giây; token là một mẩu của từ), **sự tuân thủ** (có từ chối Q11 không? có bịa không?).",
        "- **Chấm điểm đơn giản, viết trước khi chạy**: với mỗi câu, tôi ghi các ý chính của câu trả lời mong đợi. "
        "Câu trả lời **đúng** nếu có đủ các ý. **Có nguồn** nếu một đoạn được trích đúng file và đúng trang. Tôi "
        "cũng đếm các con số không có trong contexte (dấu hiệu bịa).",
        "- **Quy tắc chọn viết trước**: 1) từ chối Q11 và trả lời tiếng Pháp; 2) nhiều câu đúng + có nguồn nhất "
        "(chênh một câu = bằng nhau); 3) ít từ chối sai; 4) ít bịa; 5) nhanh nhất.",
        "- Mọi câu trả lời nằm trong `data/eval/reponses_rag.md` để đọc lại.\n",

        "## 4. Kết quả (Les résultats)",
        f"![Comparaison des LLM]({fig_ref(fig)})\n",
        table(["Tổ hợp", "Đúng + có nguồn", "Đúng", "Q11", "Số bịa", "Không trích", "Token/giây", "Thời gian",
               "Bộ nhớ"], results_rows(F, vi=True), [27, 10, 7, 10, 9, 10, 8, 9, 10], small=True),
        "- Với cả 4 tổ hợp, **nguồn đúng nằm trong 5 đoạn** cho cả 21 câu: lỗi đến từ phần viết, không phải phần tìm.",
        "- **mistral với đoạn 800 ký tự bịa** câu trả lời Q11: « 3,86 millions d'euros », gán cho báo cáo của IBM. "
        "Tổ hợp này bị loại.",
        f"- **Tốc độ**: llama viết **nhanh gấp đôi** ({fr1(llama['resume']['tokens_par_s_moyen'])} so với "
        f"{fr1(mis['resume']['tokens_par_s_moyen'])} token/giây) và dùng **một nửa bộ nhớ** "
        f"({fr1(llama['memoire_go'], 2)} so với {fr1(mis['memoire_go'], 2)} Go).",
        "- **Ngôn ngữ**: 100 % câu trả lời bằng tiếng Pháp, kể cả câu hỏi về RFC tiếng Anh.\n",

        "## 5. Lựa chọn ở vòng 1 (Mon choix au premier tour)",
        f"Quy tắc chọn **llama3.2:3b với đoạn 300 ký tự**: {b['juste_et_sourcee']} câu đúng + có nguồn trên "
        f"{b['n_questions']}, từ chối Q11, không bịa số, {fr1(b['duree_moyenne_s'])} giây mỗi câu.\n",
        "- Hai tổ hợp llama bằng nhau (10 và 9). Đoạn 300 ký tự thắng vì nhanh hơn (prompt ngắn hơn).",
        "- Đoạn 800 ký tự không làm câu trả lời tốt hơn: câu hỏi còn mở của bước 3 đã được giải quyết.",
        "- Trên máy không có card đồ họa rời, 14 giây mỗi câu là chấp nhận được cho buổi demo. Với mistral, cần 30 "
        "đến 40 giây.\n",

        "## 6. Điều tôi thấy khi đọc lại vòng 1 (trung thực)",
        "- llama **hay quên trích nguồn**: 7/22 câu trả lời không có [n]. 5 nguồn vẫn hiển thị dưới câu trả lời.",
        "- Đôi khi nó **bịa chi tiết không có số**, mà cách chấm tự động không thấy: Q19 (câu ví dụ không có trong tài "
        "liệu), Q22 (câu trả lời sai; mistral cũng sai).",
        "- Khi đọc lại, tôi tìm ra **hai lỗi trong cách chấm** (dấu ngoặc kép, và « Je ne sais pas » bị tính là không "
        "phải tiếng Pháp). Đã sửa cho cả 4 tổ hợp: **thứ hạng không đổi**.",
        f"- Tôi đã thử **GPU tích hợp Intel Arc**: llama viết chậm hơn ({fr1(VULKAN['llama_gpu'])} so với "
        f"{fr1(VULKAN['llama_cpu'])} token/giây cùng lúc đo) và mistral không khởi động được. Tôi giữ CPU.\n",

        "## 7. Vòng 2: cải thiện câu trả lời (Deuxième tour, 18/11)",
        "Ở vòng 1, tôi thấy ba điểm yếu: llama hay quên [n]; đoạn 300 ký tự cắt ngang các danh sách; llama là model "
        "năm 2024. Tôi làm ba thay đổi:\n",
        "- **Mở rộng ngữ cảnh (contexte élargi)**: việc tìm kiếm vẫn dùng đoạn 300 ký tự. Nhưng LLM nhận mỗi đoạn "
        "kèm đoạn liền trước và liền sau, **trên cùng trang** (khoảng 780 ký tự). Nguồn hiển thị không đổi.",
        "- **Prompt v2**: mỗi câu phải kết thúc bằng số [n]. Tôi thêm một **ví dụ** ngắn (câu hỏi và câu trả lời có "
        "trích số). Ví dụ nói về chủ đề khác (thư viện) để không lẫn với nội dung corpus.",
        "- **Hai model mới** (2026) thuộc các dòng mà fiche gợi ý: **qwen3.5:4b** (Qwen, 3,3 Go) và **gemma4:e4b** "
        "(Gemma, 6,6 Go). Tôi tắt chế độ « suy nghĩ » (thinking) của chúng: quá chậm khi không có card đồ họa.",
        "\nCùng 22 câu hỏi, cùng cách chấm, cùng quy tắc chọn như vòng 1. Không dùng câu hỏi kiểm tra cuối.\n",
        f"![Vòng 2]({fig_ref(fig2)})\n",
        table(["Tổ hợp", "Đúng + có nguồn", "Đúng", "Q11", "Số bịa", "Không trích", "Thời gian", "Bộ nhớ"],
              t2_rows(F, vi=True), [34, 10, 7, 9, 9, 11, 9, 9], small=True),
        "- Cấu hình vòng 1 chạy lại cho **đúng y hệt 22 câu trả lời**: khác biệt đến từ các thay đổi, không phải "
        "do ngẫu nhiên.",
        f"- **llama không được lợi từ các thay đổi.** Chỉ với prompt v2, nó từ chối sai 4 câu. Với ngữ cảnh mở rộng, "
        f"nó tìm được nhiều ý đúng hơn ({llama_e['juste']}) nhưng vẫn quên [n] {llama_e['sans_citation']} lần. "
        "Model nhỏ khó làm theo lời dặn dài hơn.",
        "- **Hai model mới trích nguồn ở mọi câu trả lời** (0 câu không trích), từ chối Q11 và không bịa số nào.",
        "- **Bộ nhớ**: Ollama báo 1,9 Go cho gemma4, nhưng tôi đo được **6,6 Go** cho chương trình. Bảng ghi số đo "
        "của tôi.\n",

        "## 8. Lựa chọn cuối cùng (Mon choix final)",
        f"Quy tắc chọn **gemma4:e4b, với prompt v2 và ngữ cảnh mở rộng**: {g['juste_et_sourcee']} câu đúng + có nguồn "
        f"trên {g['n_questions']} (vòng 1: {b['juste_et_sourcee']}), từ chối Q11, {fr1(g['duree_moyenne_s'])} giây "
        "mỗi câu.\n",
        f"- qwen3.5:4b có {qwen['juste_et_sourcee']} câu: đây là **bằng nhau** (chênh một câu). gemma thắng vì nhanh "
        f"hơn ({fr1(g['duree_moyenne_s'])} giây so với {fr1(qwen['duree_moyenne_s'])} giây).",
        "- **Nhược điểm**: gemma tốn bộ nhớ hơn (6,6 Go so với 2,5 Go của llama). Máy tôi có 32 Go nên không sao. "
        "Trên máy yếu hơn, **qwen3.5:4b** (3,5 Go) là lựa chọn dự phòng.",
        "- **Giới hạn**: tôi chưa thử prompt v2 và ngữ cảnh mở rộng riêng lẻ trên các model mới. Q07 vẫn sai với mọi "
        "model: đoạn đúng không nằm trong 5 đoạn tìm được (lỗi phần tìm kiếm).",
        "- **Trung thực**: ý tưởng mở rộng ngữ cảnh một phần đến từ lỗi của bài kiểm tra cuối (danh sách bị cắt). "
        "Nhưng việc chọn chỉ dùng 22 câu hỏi của tôi. Kiểm tra thật sự sẽ là bài kiểm tra cuối ở bước 8.\n",

        "## 9. Kiểm tra cuối (câu hỏi không bao giờ dùng để chọn)",
        f"Tôi đã viết {F['test']['n_questions']} câu hỏi mới. Tôi chạy chúng **đúng một lần**, sau khi chốt lựa chọn "
        "của **vòng 1** (llama3.2:3b). Kết quả ghi đúng như thật. Tôi không chạy lại sau vòng 2: mỗi bước chỉ chạy "
        "một lần.",
        table(["Q", "Câu hỏi", "Kết quả", "Trích đúng nguồn"], test_rows(F, vi=True), [5, 52, 31, 12], small=True),
        f"- **{t['juste']} câu đúng trên {F['test']['n_questions']}**, {t['partielle']} một phần, {t['refus']} từ chối. "
        "Q6 hỏi về một tài liệu **đã bị loại khỏi corpus ở bước 1** (RFC 8461): từ chối là câu trả lời đúng.",
        "- **Lỗi**: ở Q4 và Q3, đoạn cần thiết bị thiếu hoặc bị cắt, và LLM **tự bịa thêm** thay vì nói « je ne sais "
        "pas ». Điểm thấp hơn so với câu hỏi kiểm thử của tôi, như dự đoán với câu hỏi mới. **Tôi không đổi cấu "
        "hình nào vì kết quả này.**\n",

        "## 10. Kiểm tra và sửa lỗi",
        f"- **{F['n_tests']} bài kiểm thử** tự động đều đạt. Chúng dùng LLM giả: không cần Ollama. Có bài kiểm "
        "tra rằng đoạn liền kề luôn cùng trang.",
        "- Tôi sửa hai lỗi đọc: số khuyến nghị (« R34 ») nằm giữa tiêu đề của báo cáo CERT-FR, và một câu bị cắt của "
        "fiche CERT Santé. Lựa chọn của bước 3 không đổi.",
        "- **Bước tiếp (bước 6)**: giao diện chat gọi `POST /ask` và hiển thị nguồn dưới mỗi câu trả lời.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, c] for a, c in GLOSSARY], [36, 64], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    b, t, g = F["best"]["resume"], F["test"]["totaux"], F["t2_best"]["resume"]
    script = [
        ("À l'étape 5, je cherche les passages utiles, puis un LLM local rédige la réponse.",
         "Ở bước 5, tôi tìm các đoạn hữu ích, rồi một LLM chạy trên máy viết câu trả lời."),
        ("Le LLM tourne sur mon ordinateur avec Ollama, sans service payant.",
         "LLM chạy trên máy tính của tôi bằng Ollama, không dùng dịch vụ trả phí."),
        ("Le prompt dit : réponds seulement avec le contexte, sinon « Je ne sais pas ».",
         "Prompt nói: chỉ trả lời bằng contexte, nếu không thì « Je ne sais pas »."),
        ("J'ai comparé deux LLM et deux découpages sur 22 questions.",
         "Tôi so sánh hai LLM và hai cách cắt trên 22 câu hỏi."),
        ("Ma règle de choix et ma grille de notation sont écrites avant les essais.",
         "Quy tắc chọn và cách chấm điểm được viết trước khi chạy thử."),
        ("Mistral avec les longs passages a inventé la réponse de Q11. Il est éliminé.",
         "Mistral với đoạn dài đã bịa câu trả lời Q11. Nó bị loại."),
        (f"Au premier tour, llama3.2:3b gagne : {b['juste_et_sourcee']} réponses justes et sourcées.",
         f"Ở vòng 1, llama3.2:3b thắng: {b['juste_et_sourcee']} câu đúng có nguồn."),
        ("Au deuxième tour, le LLM lit aussi les passages voisins, et chaque phrase doit citer sa source.",
         "Ở vòng 2, LLM đọc thêm các đoạn liền kề, và mỗi câu phải trích nguồn."),
        (f"Je choisis gemma4:e4b : {g['juste_et_sourcee']} réponses justes et sourcées sur {g['n_questions']}, "
         "toutes avec une citation.",
         f"Tôi chọn gemma4:e4b: {g['juste_et_sourcee']} câu đúng có nguồn trên {g['n_questions']}, câu nào cũng có trích."),
        (f"Mon test final : {t['juste']} réponses justes sur {F['test']['n_questions']}, lancé une seule fois.",
         f"Kiểm tra cuối: {t['juste']} câu đúng trên {F['test']['n_questions']}, chạy đúng một lần."),
    ]
    qa = [
        ("Pourquoi gemma4 et pas qwen3.5, qui a une réponse de plus ?",
         "Ma règle, écrite avant, compte une question d'écart comme une égalité. Alors le plus rapide gagne : gemma "
         "(19 s contre 28 s). Si la mémoire manque, qwen est mon choix de secours.",
         "Vì sao chọn gemma4 mà không phải qwen3.5, vốn đúng hơn một câu? — Quy tắc viết trước coi chênh một câu là "
         "bằng nhau. Khi đó model nhanh hơn thắng: gemma (19 giây so với 28). Nếu thiếu bộ nhớ, qwen là dự phòng."),
        ("Pourquoi ne pas indexer directement des passages plus longs ?",
         "Je l'ai testé au premier tour : les vecteurs de passages longs sont moins précis. Je cherche avec des "
         "passages courts, puis je donne au LLM les voisins sur la même page.",
         "Sao không đánh chỉ mục đoạn dài luôn? — Tôi đã thử ở vòng 1: vector của đoạn dài kém chính xác hơn. Tôi "
         "tìm bằng đoạn ngắn, rồi đưa cho LLM các đoạn liền kề trên cùng trang."),
        ("Comment mesurez-vous l'obéissance ?",
         "Avec Q11, dont la réponse n'est pas dans le corpus : le LLM doit dire « Je ne sais pas ». Je compte aussi "
         "les nombres absents du contexte.",
         "Bạn đo sự tuân thủ thế nào? — Bằng Q11, câu trả lời không có trong corpus: LLM phải nói « Je ne sais pas ». "
         "Tôi cũng đếm các con số không có trong contexte."),
        ("Le LLM peut-il inventer une source ?",
         "Non. Il écrit seulement un numéro. Le programme affiche le fichier et la page à partir des métadonnées.",
         "LLM có thể bịa nguồn không? — Không. Nó chỉ viết số; chương trình hiển thị file và trang từ metadata."),
        ("Pourquoi le test final est-il moins bon ?",
         "Ce sont des questions nouvelles, jamais utilisées pour choisir. Ce score est plus honnête. Je ne change "
         "rien à cause de lui.",
         "Vì sao kiểm tra cuối kém hơn? — Đó là câu hỏi mới, chưa từng dùng để chọn. Điểm này trung thực hơn. Tôi "
         "không thay đổi gì vì nó."),
    ]
    L = ["# Aide-mémoire oral — Étape 5",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, a, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {a}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[a, c] for a, c in GLOSSARY], [36, 64], small=True))
    return "\n".join(L)


def etape5_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        fig, fig2 = figure(F), figure_t2(F)
        if "rapport" in kinds:
            docs.append((doc_name(5, "rapport"), report_fr(F, fig, fig2), "PhishRAG — Rapport de l'Étape 5",
                         FR_CHARS + ["Ollama", "POST /ask"], 5))
        if "vi" in kinds:
            docs.append((doc_name(5, "vi"), report_vi(F, fig, fig2), "PhishRAG — Báo cáo Bước 5 (bản tiếng Việt)",
                         VI_CHARS + ["tuân thủ", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(5, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 5",
                         ["Étape", "ç", "LLM", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape5
        docs.append((doc_name(5, "code"), code_etape5(), "PhishRAG — Cấu trúc code, Bước 5 (Étape 5)",
                     VI_CHARS + ["é"], 6))
    return docs

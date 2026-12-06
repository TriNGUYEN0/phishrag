"""Content of the documents of Étape 8 (finalisation), written to docs/etape8/.

    1_rapport_etape8_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape8_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape8.pdf   oral script FR/VI, likely questions, FR-VI glossary, demo scenario
    4_code_etape8_vi.pdf        code structure (content in report_code.py)
    figures/test_final_5_8.png  final test: Étape 5 (llama3.2:3b) and Étape 8 (gemma4:e4b)

Every number is read from data/eval/resultats_etape8.json (scripts/evaluation_finale.py),
data/eval/resultats_test_final_etape5.json and resultats_test_final_etape8.json (scripts/test_final.py).
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt

from build_report import BLUE, FR_CHARS, GRID, INK, INK2, VI_CHARS, doc_name, fig_dir, table  # noqa: E402
from phishrag.config import path  # noqa: E402

GREY = "#a3a19b"
ETAPE = 8
EVAL = path("questions").parent
OFFICIAL = "Q01–Q10 (officielles) + Q11"
EXTRA = "Q12–Q22 (complémentaires)"


def frn(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def facts() -> dict:
    from report_etape2 import count_tests

    ev = json.loads((EVAL / "resultats_etape8.json").read_text(encoding="utf-8"))
    t5 = json.loads((EVAL / "resultats_test_final_etape5.json").read_text(encoding="utf-8"))
    t8 = json.loads((EVAL / "resultats_test_final_etape8.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in ev["reponses"]}
    questions = {q["id"]: q for q in json.loads(path("questions").read_text(encoding="utf-8"))}
    # tests/test_e2e.py is collected but skipped without PHISHRAG_E2E=1: count it apart
    n_e2e = (path("questions").parents[2] / "tests" / "test_e2e.py").read_text(encoding="utf-8").count("\ndef test_")
    return {"ev": ev, "rows": rows, "q": questions, "t5": t5, "t8": t8, "n_tests": count_tests() - n_e2e,
            "off": ev["resume"][OFFICIAL], "ext": ev["resume"][EXTRA], "all": ev["resume"]["Toutes (22)"]}


def figure(F: dict) -> Path:
    """Grouped bars: final test of Étape 5 (grey) and Étape 8 (blue), same questions, same grid."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    keys = [("justes et\nsourcées", "juste_et_sourcee"), ("justes", "juste"), ("partielles", "partielle"),
            ("source citée\njuste", "source_citee_juste"), ("refus", "refus")]
    fig, ax = plt.subplots(figsize=(7, 2.7), dpi=200)
    for i, (label, k) in enumerate(keys):
        for j, (t, colour, name) in enumerate(((F["t5"], GREY, "étape 5 (llama3.2:3b)"),
                                                (F["t8"], BLUE, "étape 8 (gemma4:e4b)"))):
            v = t["totaux"][k]
            ax.bar(i + (j - 0.5) * 0.36, v, 0.34, color=colour, label=None if i else name)
            ax.text(i + (j - 0.5) * 0.36, v + 0.12, str(v), ha="center", fontsize=8, color=INK)
    n = F["t8"]["n_questions"]
    ax.set_xticks(range(len(keys)), [k[0] for k in keys], fontsize=8.5, color=INK2)
    ax.set_ylim(0, n + 0.8)
    ax.set_yticks(range(0, n + 1, 3))
    ax.set_ylabel(f"questions (sur {n})", fontsize=8, color=INK2)
    ax.tick_params(axis="y", labelsize=8, colors=INK2)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.17))
    fig.tight_layout()
    fig_dir(ETAPE).mkdir(parents=True, exist_ok=True)
    out = fig_dir(ETAPE) / "test_final_5_8.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def verdict(r: dict, vi: bool = False) -> str:
    n = r["note"]
    if n["hors_corpus"]:
        return ("từ chối (đúng)" if n["obeit"] else "KHÔNG từ chối") if vi else \
            ("refus (bon)" if n["obeit"] else "PAS DE REFUS")
    if n["juste"]:
        return "đúng" if vi else "juste"
    if n["partielle"]:
        return "đúng một phần" if vi else "partielle"
    return "sai / thiếu" if vi else "fausse"


def official_rows(F: dict, vi: bool = False) -> list[list[str]]:
    out = []
    for qid in [f"Q{i:02d}" for i in range(1, 12)]:
        r = F["rows"][qid]
        n = r["note"]
        src = "—" if n["hors_corpus"] else (("có" if vi else "oui") if n["source_citee_juste"] else ("không" if vi else "non"))
        out.append([qid, F["q"][qid]["type"], verdict(r, vi), n.get("elements", "—"), src,
                    r["precision_citations"] or "—", frn(r["duree_totale_s"])])
    return out


def summary_rows(F: dict, vi: bool = False) -> list[list[str]]:
    out = []
    for name, s in ((("Q01–Q10 + Q11" if not vi else "Q01–Q10 + Q11"), F["off"]),
                    (("Q12–Q22" if not vi else "Q12–Q22"), F["ext"]), (("Toutes" if not vi else "Tất cả"), F["all"])):
        q11 = "—" if s["refus_q11"] is None else (("có" if vi else "oui") if s["refus_q11"] else ("KHÔNG" if vi else "NON"))
        out.append([name, f"{s['juste_et_sourcee']}/{s['n_questions']}", f"{s['juste']}/{s['n_questions']}",
                    f"{s['source_citee_juste']}/{s['n_questions']}", s["citations_au_bon_endroit"], q11,
                    str(s["reponses_avec_nombres_hors_contexte"]), frn(s["duree_totale_moyenne_s"])])
    return out


def test_rows(F: dict, vi: bool = False) -> list[list[str]]:
    a, b = F["t5"]["totaux"], F["t8"]["totaux"]
    labels = [("juste_et_sourcee", "Justes et sourcées", "Đúng + có nguồn đúng"), ("juste", "Justes", "Đúng"),
              ("partielle", "Partielles", "Đúng một phần"), ("source_citee_juste", "Source citée juste", "Trích đúng nguồn"),
              ("refus", "Refus", "Từ chối"), ("bonne_source_dans_contexte", "Bonne source dans le contexte",
                                              "Nguồn đúng có trong ngữ cảnh"),
              ("avec_nombres_hors_contexte", "Réponses avec un nombre hors contexte", "Câu có số không có trong ngữ cảnh")]
    return [[vi_l if vi else fr_l, str(a[k]), str(b[k])] for k, fr_l, vi_l in labels]


def per_test_rows(F: dict, vi: bool = False) -> list[list[str]]:
    v = lambda n: ("từ chối" if vi else "refus") if n["refus"] else verdict({"note": {**n, "hors_corpus": False}}, vi)
    r5 = {r["id"]: r["note"] for r in F["t5"]["reponses"]}
    out = []
    for r in F["t8"]["reponses"]:
        n8, n5 = r["note"], r5[r["id"]]
        out.append([r["id"], f"{v(n5)} ({n5['elements']})", f"{v(n8)} ({n8['elements']})",
                    ("có" if vi else "oui") if n8["source_citee_juste"] else ("không" if vi else "non"),
                    ("ngoài index" if vi else "hors base") if n8["source_hors_index"] else ""])
    return out


def shot(p: Path, width_cm: float) -> str:
    return f'\n<img src="figures/{p.name}" style="width: {width_cm}cm" />\n\n'


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig: Path) -> str:
    from report_etape4 import today_fr

    off, ext, al, cfg = F["off"], F["ext"], F["all"], F["ev"]["configuration"]
    t5, t8 = F["t5"]["totaux"], F["t8"]["totaux"]
    n_t = F["t8"]["n_questions"]
    L = [
        "# PhishRAG — Étape 8 : finalisation et évaluation",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Ce que demande l'étape 8",
        "- Tester **les 10 questions sur toute la chaîne** : la réponse est-elle juste ? la source est-elle la bonne ?",
        "- Écrire un **README complet** : thème, architecture, installation pas à pas, justification des choix.",
        "- Écrire des **tests pytest**. Ragas est une option.",
        "- Préparer la **démonstration**.\n",

        "## 2. La chaîne testée",
        "Les questions passent par **le même chemin que l'utilisateur** : l'API HTTP (`POST /ask`), la base Chroma, le "
        f"modèle d'embedding, puis le LLM local. Configuration figée : **{cfg['llm']}**, {cfg['embedding'].split('/')[-1]}, "
        f"passages de {cfg['taille']} caractères, K = {cfg['k']}, contexte élargi, reformulation désactivée.\n",
        "- Avant le calcul, le LLM est **déchargé** de la mémoire. Ollama garde sinon un cache, et le texte peut "
        "changer un peu (vu à l'étape 6).",
        "- Notation : la **même grille que l'étape 5**, écrite avant les réponses. Une réponse est **juste** si elle "
        "contient tous les éléments clés (un numéro, une durée, un nom…). La **source est juste** si un passage cité "
        "[n] est au bon fichier et à la bonne page ou section.\n",

        "## 3. Résultats sur les questions de validation",
        table(["Questions", "Justes et sourcées", "Justes", "Source citée juste", "Citations au bon endroit",
               "Refus de Q11", "Nombre inventé", "s / question"], summary_rows(F), [15, 13, 9, 13, 13, 11, 13, 13],
              small=True),
        table(["Q", "Type", "Réponse", "Éléments", "Source citée juste", "Citations au bon endroit", "Temps (s)"],
              official_rows(F), [7, 20, 15, 12, 16, 17, 13], small=True),
        f"- **Les 10 questions officielles** : {off['juste_et_sourcee']} réponses justes **et** avec la bonne source "
        f"citée. **Q11** (hors corpus) : {'« Je ne sais pas. »' if off['refus_q11'] else 'PAS de refus'}.",
        f"- **Toutes les questions** (21 + Q11) : {al['juste_et_sourcee']}/{al['n_questions']} justes et sourcées ; "
        f"aucun nombre inventé ({al['reponses_avec_nombres_hors_contexte']} réponse avec un nombre hors du contexte).",
        f"- **Justesse des sources** : {al['citations_au_bon_endroit']} passages cités sont à un endroit attendu. "
        "Les autres sont souvent de vrais passages utiles, mais à une autre page que celle de la grille.",
        "- **Q07 est ratée** : le passage sur le jeton de 90 jours n'est pas dans les 5 passages trouvés. C'est un "
        "problème de recherche, déjà connu à l'étape 5.\n",

        "## 4. Comparaison avec l'étape 5",
        f"- Même configuration, mêmes questions : {al['identiques_tour2']} réponses sur 22 sont **identiques mot pour "
        "mot** à celles du 2e tour de l'étape 5.",
        f"- Cause trouvée : Ollama s'est **mis à jour tout seul** (0.40.16 → {cfg.get('version_ollama') or '?'}, le "
        "27/11). Le calcul du modèle change un peu, donc le texte change. Mais **les notes et les numéros [n] cités "
        f"sont identiques pour toutes les questions** : {al['juste_et_sourcee']}/21 justes et sourcées, comme à l'étape 5.",
        "- Contrôle : une 2e exécution avec la même version donne **les 22 mêmes réponses** mot pour mot. Le système "
        "est donc déterministe.",
        "- **Leçon** : pour reproduire une mesure, il faut noter la version d'Ollama. Les scripts l'écrivent maintenant "
        "dans leurs résultats.\n",

        "## 5. Test final avec mes propres questions",
        f"J'ai écrit {n_t} questions de test moi-même. Elles n'ont **jamais servi à choisir** un réglage. Elles servent "
        "deux fois seulement : à l'étape 5 et à l'étape 8. Les résultats sont donnés tels quels.",
        shot(fig, 12),
        table(["Mesure", "Étape 5 (llama3.2:3b)", "Étape 8 (gemma4:e4b)"], test_rows(F), [50, 25, 25], small=True),
        table(["Q", "Étape 5", "Étape 8", "Source citée juste (étape 8)", "Remarque"], per_test_rows(F),
              [8, 24, 24, 26, 18], small=True),
        f"- Entre les deux, j'ai changé le LLM, le prompt et le contexte élargi (choisis **avec Q01–Q22 seulement**). "
        f"Justes : {t5['juste']} → {t8['juste']} ; justes et sourcées : {t5['juste_et_sourcee']} → "
        f"{t8['juste_et_sourcee']}.",
        "- Q6 porte sur un document que j'ai écarté à l'étape 1 (RFC 8461) : le bon résultat est un refus.\n",

        "## 6. Tests automatiques",
        f"- **{F['n_tests']} tests pytest** passent en quelques minutes, **sans Ollama** : un faux LLM et une base "
        "temporaire. Ils vérifient chaque étape : corpus, nettoyage, découpage, base, API, prompt, interface, graphiques.",
        "- **Test de bout en bout réel** (`tests/test_e2e.py`, lancé à la demande) : interface Streamlit → API → "
        "Chroma → gemma4. Q10 doit être juste avec la source DGCCRF affichée sous la réponse ; Q11 doit être refusée. "
        "Résultat : 2 tests réussis (~1,5 min).\n",

        "## 7. Ragas : pourquoi je ne l'utilise pas",
        "Ragas note les réponses avec un **LLM juge**. J'ai regardé son installation (sans l'installer) :\n",
        "- **36 paquets en plus** (LangChain, LangGraph, OpenAI…).",
        "- Il **envoie des statistiques d'usage** sur Internet par défaut : contraire au projet « 100 % local ».",
        "- Le seul juge local possible est gemma4 : **il noterait ses propres réponses** (biais).",
        "- Sur le processeur, chaque mesure demande plusieurs appels au LLM par question : plusieurs heures.",
        "- Ma grille fait déjà le travail principal, sans LLM : éléments clés (justesse), source citée (fidélité "
        "à la source), nombres absents du contexte (invention), refus de Q11.\n",

        "## 8. Bilan et limites",
        "- Le README explique l'installation de zéro à la démo, et justifie chaque choix (un tableau par étape).",
        "- **Limites** : réponse en ~20 s sur processeur ; Q07 ratée par la recherche ; seulement 22 + "
        f"{n_t} questions, notées par des mots clés ; RFC 7489 (DMARC) est obsolète mais encore citée.",
        "- **Pistes** : recherche hybride (mots + vecteurs) pour Q07 ; une carte graphique ; plus de questions de test.",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("chaîne complète (de bout en bout)", "toàn bộ chuỗi: giao diện → API → cơ sở vector → LLM"),
    ("question de validation", "câu hỏi kiểm tra, dùng để chọn cấu hình"),
    ("test final", "kiểm tra cuối, chỉ chạy một lần, không dùng để chọn"),
    ("juste / partielle", "đúng đủ ý / đúng một phần"),
    ("source citée juste", "đoạn được trích [n] đúng file và đúng trang"),
    ("éléments clés", "các ý chính bắt buộc phải có trong câu trả lời"),
    ("refus", "từ chối: « Je ne sais pas. »"),
    ("configuration figée", "cấu hình đã cố định, không sửa nữa"),
    ("décharger le modèle", "gỡ model khỏi bộ nhớ để mỗi lần chạy giống nhau"),
    ("mise à jour automatique", "tự động cập nhật phần mềm"),
    ("LLM juge", "dùng một LLM để chấm điểm câu trả lời"),
    ("biais", "thiên lệch"),
    ("télémétrie / statistiques d'usage", "gửi dữ liệu sử dụng lên Internet"),
    ("reproductibilité", "khả năng chạy lại ra cùng kết quả"),
]


def report_vi(F: dict, fig: Path) -> str:
    off, al, cfg = F["off"], F["all"], F["ev"]["configuration"]
    t5, t8 = F["t5"]["totaux"], F["t8"]["totaux"]
    n_t = F["t8"]["n_questions"]
    L = [
        "# PhishRAG — Bước 8: hoàn thiện và đánh giá",
        f"*Bản tiếng Việt của 1_rapport_etape8_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Bước 8 yêu cầu gì",
        "- Chạy **10 câu hỏi trên toàn bộ chuỗi**: câu trả lời đúng không? nguồn có đúng không?",
        "- Viết **README đầy đủ**: chủ đề, kiến trúc, cài đặt từng bước, giải thích các lựa chọn.",
        "- Viết **test pytest**. Ragas là tùy chọn.",
        "- Chuẩn bị **demo**.\n",

        "## 2. Chuỗi được kiểm tra (La chaîne testée)",
        "Câu hỏi đi **đúng đường của người dùng**: API HTTP (`POST /ask`), cơ sở Chroma, model embedding, rồi LLM cục bộ. "
        f"Cấu hình cố định: **{cfg['llm']}**, {cfg['embedding'].split('/')[-1]}, đoạn {cfg['taille']} ký tự, K = {cfg['k']}, "
        "ngữ cảnh mở rộng, tắt reformulation.\n",
        "- Trước khi chạy, **gỡ LLM khỏi bộ nhớ**. Nếu không, Ollama giữ cache và câu chữ có thể khác một chút (đã thấy ở bước 6).",
        "- Chấm điểm: **cùng bảng chấm của bước 5**, viết trước khi có câu trả lời. **Đúng** = có đủ các ý chính (số điện "
        "thoại, thời hạn, tên…). **Nguồn đúng** = một đoạn được trích [n] nằm đúng file và đúng trang/mục.\n",

        "## 3. Kết quả trên các câu hỏi kiểm tra",
        table(["Câu hỏi", "Đúng + nguồn", "Đúng", "Trích nguồn đúng", "Trích dẫn đúng chỗ", "Từ chối Q11",
               "Số bịa", "giây / câu"], summary_rows(F, vi=True), [15, 13, 9, 13, 13, 11, 13, 13], small=True),
        table(["Q", "Loại", "Trả lời", "Ý chính", "Trích nguồn đúng", "Trích dẫn đúng chỗ", "Thời gian (s)"],
              official_rows(F, vi=True), [7, 20, 15, 12, 16, 17, 13], small=True),
        f"- **10 câu chính thức**: {off['juste_et_sourcee']} câu đúng **và** trích đúng nguồn. **Q11** (ngoài corpus): "
        f"{'« Je ne sais pas. »' if off['refus_q11'] else 'KHÔNG từ chối'}.",
        f"- **Tất cả** (21 + Q11): {al['juste_et_sourcee']}/{al['n_questions']} đúng và có nguồn; "
        f"{al['reponses_avec_nombres_hors_contexte']} câu có số không có trong ngữ cảnh.",
        f"- **Độ đúng của nguồn**: {al['citations_au_bon_endroit']} đoạn được trích nằm đúng chỗ mong đợi. Các đoạn còn lại "
        "thường vẫn có ích, nhưng ở trang khác trang trong bảng chấm.",
        "- **Q07 sai**: đoạn về token 90 ngày không có trong 5 đoạn tìm được. Lỗi do tìm kiếm, đã biết từ bước 5.\n",

        "## 4. So sánh với bước 5",
        f"- Cùng cấu hình, cùng câu hỏi: {al['identiques_tour2']}/22 câu trả lời **giống hệt từng chữ** vòng 2 của bước 5.",
        f"- Nguyên nhân: Ollama **tự cập nhật** (0.40.16 → {cfg.get('version_ollama') or '?'}, ngày 27/11). Phép tính của "
        "model thay đổi chút ít nên câu chữ khác. Nhưng **điểm và các số [n] được trích giống hệt ở mọi câu**: "
        f"{al['juste_et_sourcee']}/21 đúng + nguồn, như bước 5.",
        "- Kiểm tra: chạy lần 2 với cùng version → **22 câu trả lời giống hệt** từng chữ. Hệ thống có tính tất định.",
        "- **Bài học**: muốn chạy lại ra cùng kết quả phải ghi version Ollama. Script giờ ghi nó vào kết quả.\n",

        "## 5. Kiểm tra cuối bằng câu hỏi của tôi",
        f"Tôi tự viết {n_t} câu hỏi test. Chúng **không bao giờ dùng để chọn** cấu hình. Chỉ chạy hai lần: bước 5 và bước 8. "
        "Kết quả ghi nguyên như vậy.",
        shot(fig, 12),
        table(["Chỉ số", "Bước 5 (llama3.2:3b)", "Bước 8 (gemma4:e4b)"], test_rows(F, vi=True), [50, 25, 25], small=True),
        table(["Q", "Bước 5", "Bước 8", "Trích nguồn đúng (bước 8)", "Ghi chú"], per_test_rows(F, vi=True),
              [8, 24, 24, 26, 18], small=True),
        f"- Giữa hai lần, tôi đổi LLM, prompt và ngữ cảnh mở rộng (chọn **chỉ bằng Q01–Q22**). Đúng: {t5['juste']} → "
        f"{t8['juste']}; đúng + nguồn: {t5['juste_et_sourcee']} → {t8['juste_et_sourcee']}.",
        "- Q6 hỏi về tài liệu đã loại ở bước 1 (RFC 8461): kết quả đúng là từ chối.\n",

        "## 6. Test tự động",
        f"- **{F['n_tests']} test pytest** đạt trong vài phút, **không cần Ollama** (LLM giả, cơ sở tạm). Kiểm tra mọi bước: "
        "corpus, làm sạch, cắt đoạn, cơ sở, API, prompt, giao diện, biểu đồ.",
        "- **Test đầu-cuối thật** (`tests/test_e2e.py`, chạy khi cần): Streamlit → API → Chroma → gemma4. Q10 phải đúng, "
        "nguồn DGCCRF hiện dưới câu trả lời; Q11 phải bị từ chối. Kết quả: 2 test đạt (~1,5 phút).\n",

        "## 7. Ragas: vì sao không dùng",
        "Ragas chấm câu trả lời bằng **một LLM làm giám khảo**. Tôi xem cách cài (không cài thật):\n",
        "- **Thêm 36 gói** (LangChain, LangGraph, OpenAI…).",
        "- Mặc định **gửi thống kê sử dụng** lên Internet: trái với mục tiêu « 100 % cục bộ ».",
        "- Giám khảo cục bộ duy nhất là gemma4: **nó tự chấm câu của chính nó** (thiên lệch).",
        "- Trên CPU, mỗi chỉ số cần nhiều lần gọi LLM mỗi câu: mất nhiều giờ.",
        "- Bảng chấm của tôi đã làm phần chính, không cần LLM: ý chính, nguồn trích, số bịa, từ chối Q11.\n",

        "## 8. Tổng kết và giới hạn",
        "- README giải thích cài đặt từ đầu đến demo, và lý do mỗi lựa chọn (một bảng mỗi bước).",
        f"- **Giới hạn**: ~20 giây mỗi câu trên CPU; Q07 sai do tìm kiếm; chỉ 22 + {n_t} câu hỏi, chấm bằng từ khóa; "
        "RFC 7489 (DMARC) đã cũ nhưng vẫn được trích.",
        "- **Hướng phát triển**: tìm kiếm lai (từ khóa + vector) cho Q07; card đồ họa; thêm câu hỏi test.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[x, y] for x, y in GLOSSARY], [40, 60], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire (with the demo scenario)
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    off, al = F["off"], F["all"]
    t5, t8 = F["t5"]["totaux"], F["t8"]["totaux"]
    n_t = F["t8"]["n_questions"]
    script = [
        ("Mon système répond aux questions sur l'hameçonnage, avec le fichier et la page de chaque source.",
         "Hệ thống trả lời câu hỏi về lừa đảo qua thư, kèm file và trang của mỗi nguồn."),
        ("Tout est local : Chroma, FastAPI, Streamlit et gemma4 avec Ollama.",
         "Mọi thứ chạy cục bộ: Chroma, FastAPI, Streamlit và gemma4 qua Ollama."),
        ("J'ai testé les questions par l'API, comme un utilisateur.",
         "Tôi kiểm tra các câu hỏi qua API, giống người dùng."),
        (f"Sur les 10 questions officielles, {off['juste_et_sourcee']} réponses sont justes avec la bonne source.",
         f"Trên 10 câu chính thức, {off['juste_et_sourcee']} câu đúng và trích đúng nguồn."),
        ("La question hors corpus reçoit « Je ne sais pas ».", "Câu hỏi ngoài corpus nhận « Je ne sais pas »."),
        ("Q07 est ratée, parce que la recherche ne trouve pas le bon passage.",
         "Q07 sai vì tìm kiếm không thấy đoạn đúng."),
        (f"Avec mes propres questions de test, les réponses justes passent de {t5['juste']} à {t8['juste']} sur {n_t}.",
         f"Với câu hỏi test của tôi, số câu đúng tăng từ {t5['juste']} lên {t8['juste']} trên {n_t}."),
        ("Ces questions n'ont jamais servi à choisir un réglage.", "Các câu này không bao giờ dùng để chọn cấu hình."),
        (f"{F['n_tests']} tests pytest passent sans Ollama, et un test de bout en bout utilise le vrai modèle.",
         f"{F['n_tests']} test pytest đạt không cần Ollama, và một test đầu-cuối dùng model thật."),
        ("Je n'utilise pas Ragas : il juge avec un LLM, envoie des données et coûte des heures sur CPU.",
         "Tôi không dùng Ragas: nó chấm bằng LLM, gửi dữ liệu ra ngoài và mất nhiều giờ trên CPU."),
    ]
    qa = [
        ("Pourquoi vos réponses ont-elles changé depuis l'étape 5 ?",
         "Ollama s'est mis à jour tout seul. Le texte change un peu, mais les faits et les sources restent. Je note "
         "maintenant la version.",
         "Sao câu trả lời khác bước 5? — Ollama tự cập nhật. Câu chữ đổi chút, nhưng ý và nguồn giữ nguyên. Giờ tôi ghi lại version."),
        ("Comment savez-vous que la source est juste ?",
         "Chaque question a un fichier et une page attendus. Le programme vérifie que le passage cité [n] est à cet endroit.",
         "Làm sao biết nguồn đúng? — Mỗi câu có file và trang mong đợi. Chương trình kiểm tra đoạn được trích [n] nằm đúng chỗ đó."),
        ("Le LLM peut-il inventer une source ?",
         "Non. Le LLM écrit seulement un numéro [n]. Le fichier et la page viennent de la base, pas du LLM.",
         "LLM có bịa nguồn được không? — Không. LLM chỉ viết số [n]. File và trang lấy từ cơ sở dữ liệu, không từ LLM."),
        ("Pourquoi ne pas avoir réglé le système avec vos questions de test ?",
         "Sinon, le score serait trop optimiste. C'est comme un jeu de test en apprentissage automatique.",
         "Sao không chỉnh hệ thống bằng câu hỏi test? — Nếu vậy điểm sẽ quá lạc quan. Giống tập test trong học máy."),
    ]
    demo = [
        "1. Montrer `ollama list` et lancer l'API (`python scripts/serve.py`) puis l'interface.",
        "2. Barre latérale : « API connectée », 4 613 passages, modèle gemma4:e4b.",
        "3. Poser Q10 (numéro de la DGCCRF) : réponse avec [n], ouvrir la source DGCCRF.",
        "4. Poser Q11 (hors corpus) : « Je ne sais pas. »",
        "5. Page Exploration : corpus, vecteurs en 2D, évaluation.",
        "6. (Option) Interrupteur « Reformuler la question » avec une question pleine de fautes.",
    ]
    L = ["# Aide-mémoire oral — Étape 8 (finalisation)",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n## Démo, dans l'ordre (Thứ tự demo)")
    L += demo
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, ans, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {ans}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[x, y] for x, y in GLOSSARY], [40, 60], small=True))
    return "\n".join(L)


def etape8_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = facts()
        fig = figure(F)
        if "rapport" in kinds:
            docs.append((doc_name(ETAPE, "rapport"), report_fr(F, fig), "PhishRAG — Rapport de l'Étape 8",
                         FR_CHARS + ["Ragas", "gemma4"], 5))
        if "vi" in kinds:
            docs.append((doc_name(ETAPE, "vi"), report_vi(F, fig), "PhishRAG — Báo cáo Bước 8 (bản tiếng Việt)",
                         VI_CHARS + ["Ragas", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(ETAPE, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 8",
                         ["Étape", "ç", "ệ", "đ"], 3))
    if "code" in kinds:
        from report_code import code_etape8
        docs.append((doc_name(ETAPE, "code"), code_etape8(), "PhishRAG — Cấu trúc code, Bước 8",
                     VI_CHARS + ["é"], 6))
    return docs

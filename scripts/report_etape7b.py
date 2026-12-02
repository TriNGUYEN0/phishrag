"""Content of the documents of the extra step 7b (reformulation of the question), written to docs/etape7b/.

    1_rapport_etape7b_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape7b_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape7b.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape7b_vi.pdf        code structure (content in report_code.py)
    figures/reformulation_hit_k.png   hit@1 / hit@5 with and without the reformulation

Every number is read from data/audit/diagnostic_reformulation.json and data/eval/resultats_reformulation.json
(scripts/diagnostic_question.py, scripts/compare_reformulation.py).
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt

from build_report import BLUE, FR_CHARS, GRID, INK, INK2, VI_CHARS, doc_name, fig_dir, table  # noqa: E402
from phishrag.config import path  # noqa: E402

GREY = "#a3a19b"
ETAPE = "7b"


def frn(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def share(g: dict, metric: str) -> float:
    """hit@K from the number of questions: 0.905 is stored for 19/21, and rounding it again would show 0.91."""
    return round(g[metric] * g["n"]) / g["n"]


def facts() -> dict:
    from report_etape2 import count_tests

    diag = json.loads((path("audit") / "diagnostic_reformulation.json").read_text(encoding="utf-8"))
    res = json.loads((path("questions").parent / "resultats_reformulation.json").read_text(encoding="utf-8"))
    ask = {(r["id"], r["reformulation"]): r for r in res["ask"]}
    small = res["petit_modele"]
    proc = [p["go"] for p in small["memoire"]["processus"] if p.get("ProcessName") == "llama-server"]
    return {"diag": diag, "res": res, "ask": ask, "s": res["resume_reformulation"], "a": res["resume_ask"],
            "small": small, "ps": small["resume"], "gemma_go": max(proc), "small_go": min(proc),
            "n_tests": count_tests(), "n_noisy": len(json.loads((path("questions").parent / "questions_bruitees.json")
                                                             .read_text(encoding="utf-8"))["questions"])}


def figure(F: dict) -> Path:
    """Grouped bars: hit@1 and hit@5, clean and noisy questions, without (grey) / with (blue)."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    r = F["res"]["recherche"]
    groups = [("propres\nhit@1", "questions_propres", "hit@1"), ("propres\nhit@5", "questions_propres", "hit@5"),
              ("bruitées\nhit@1", "questions_bruitees", "hit@1"), ("bruitées\nhit@5", "questions_bruitees", "hit@5")]
    fig, ax = plt.subplots(figsize=(7, 2.8), dpi=200)
    for i, (label, key, metric) in enumerate(groups):
        for j, (mode, colour) in enumerate((("sans_reformulation", GREY), ("avec_reformulation", BLUE))):
            v = share(r[key][mode]["global"], metric)
            ax.bar(i + (j - 0.5) * 0.36, v, 0.34, color=colour, label=None if i else mode.replace("_", " "))
            ax.text(i + (j - 0.5) * 0.36, v + 0.02, frn(v), ha="center", fontsize=8, color=INK)
    ax.set_xticks(range(len(groups)), [g[0] for g in groups], fontsize=8.5, color=INK2)
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.5, 1])
    ax.tick_params(axis="y", labelsize=8, colors=INK2)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.16))
    fig.tight_layout()
    fig_dir(ETAPE).mkdir(parents=True, exist_ok=True)
    out = fig_dir(ETAPE) / "reformulation_hit_k.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def hit_rows(F: dict, vi: bool = False) -> list[list[str]]:
    rows = []
    names = {"questions_propres": ("propres Q01–Q22", "sạch Q01–Q22"),
             "questions_bruitees": ("bruitées B01–B11", "nhiễu B01–B11")}
    for key, modes in F["res"]["recherche"].items():
        for mode, label in (("sans_reformulation", ("sans", "không")), ("avec_reformulation", ("avec", "có"))):
            g = modes[mode]["global"]
            rows.append([f"{names[key][vi]} ({g['n']})", label[vi], frn(share(g, "hit@1")), frn(share(g, "hit@5")),
                         frn(g["mrr"], 3)])
    return rows


def small_rows(F: dict, vi: bool = False) -> list[list[str]]:
    s, ps, r = F["s"], F["ps"], F["small"]["recherche"]
    h = lambda key: frn(share(r[key]["avec_reformulation"]["global"], "hit@5"))
    g = lambda key: frn(share(F["res"]["recherche"][key]["avec_reformulation"]["global"], "hit@5"))
    if vi:
        return [["Câu viết lại dùng được", f"{s['utilisees']}/{s['n']}", f"{ps['utilisees']}/{ps['n']}"],
                ["Consigne", f"{s['avec_consigne']}, đều có thật", f"{ps['avec_consigne']}, có cái bịa ra kèm dữ kiện bịa"],
                ["hit@5 câu sạch / nhiễu", f"{g('questions_propres')} / {g('questions_bruitees')}",
                 f"{h('questions_propres')} / {h('questions_bruitees')}"],
                ["Thời gian mỗi lần viết lại", f"{frn(s['duree_moyenne_s'], 1)} s", f"{frn(ps['duree_moyenne_s'], 1)} s"],
                ["RAM thêm", "0", f"+{frn(F['small_go'], 1)} Go"]]
    return [["Reformulations utilisables", f"{s['utilisees']}/{s['n']}", f"{ps['utilisees']}/{ps['n']}"],
            ["Consignes", f"{s['avec_consigne']}, toutes réelles", f"{ps['avec_consigne']}, dont des inventées avec des faits inventés"],
            ["hit@5 propres / bruitées", f"{g('questions_propres')} / {g('questions_bruitees')}",
             f"{h('questions_propres')} / {h('questions_bruitees')}"],
            ["Temps d'une reformulation", f"{frn(s['duree_moyenne_s'], 1)} s", f"{frn(ps['duree_moyenne_s'], 1)} s"],
            ["Mémoire en plus", "0", f"+{frn(F['small_go'], 1)} Go"]]


def shot(p: Path, width_cm: float) -> str:
    return f'\n<img src="figures/{p.name}" style="width: {width_cm}cm" />\n\n'


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig: Path) -> str:
    from report_etape4 import today_fr

    a, s = F["a"], F["s"]
    d00 = F["ask"][("D00", True)]
    L = [
        "# PhishRAG — Étape 7b : reformuler la question",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",
        "*Étape complémentaire, avant l'étape 8. Elle ne change rien quand l'option est désactivée.*\n",

        "## 1. Le problème",
        "- Question réelle : « liste moi les conisgnes pour détecter un phishing, je veux la réponse est sous forme "
        "liste - ». Réponse du système : « Je ne sais pas. »",
        "- Pourtant, le corpus contient la réponse (Cybermalveillance : « Comment reconnaître un mail de phishing ? »).",
        "- Question : est-ce la **recherche** ou le **LLM** qui échoue ?\n",

        "## 2. Diagnostic",
        "J'ai écrit la même demande sans fautes : « consignes pour détecter un phishing ». Puis j'ai croisé les "
        "passages trouvés et la question lue par le LLM.",
        table(["Passages trouvés par…", "LLM lit la question bruitée", "LLM lit la question propre"], [
            ["la question bruitée", "« Je ne sais pas. »", "réponse faible"],
            ["la question propre", "réponse juste", "réponse juste"]], [34, 33, 33], small=True),
        "- **Cause principale : la recherche.** Avec les fautes, la bonne section n'est pas dans les 5 passages. On "
        "trouve des exemples de faux messages… pleins de fautes (« Veuillé vérifier votre meau de passe »).",
        "- **Cause secondaire : le prompt.** Il demande « 2 à 5 phrases » : la demande de liste n'a pas de place, et "
        "avec des passages faibles, la question bruitée fait refuser le LLM.\n",

        "## 3. La solution",
        "Avant la recherche, le **même LLM** (gemma4:e4b) sépare la question en deux parties, au format JSON :\n",
        "- **recherche** : ce qu'il faut chercher. Les fautes sont corrigées, la langue est gardée, rien n'est "
        "ajouté. Ce texte sert à la recherche et devient la question du LLM.",
        "- **consigne** : la forme demandée (liste, tableau, réponse courte). Elle va seulement au LLM final. Elle ne "
        "sert pas à chercher : « en tableau » n'aide pas à trouver un passage.",
        f"- Exemple : {{\"recherche\": \"{d00['recherche']}\", \"consigne\": \"{d00['consigne']}\"}}.",
        "- Le prompt final dit : la consigne change **seulement la forme**. Les citations [n] restent obligatoires, "
        "et le LLM dit « Je ne sais pas » si le corpus n'a pas la réponse.",
        "- **Sécurité** : JSON imposé par Ollama (un schéma), température 0, graine 42. Si le JSON est faux, vide, "
        "trop long, ou trop lent (60 s), on garde la question d'origine.",
        "- **Option désactivée par défaut**, dans l'API (`\"reformulation\": true`) et dans l'interface (un "
        "interrupteur). L'interface montre la question reformulée, la consigne et le temps de la reformulation.\n",

        "## 4. Mesures",
        f"J'ai écrit {F['n_noisy']} **questions bruitées** à partir de mes questions de validation : fautes, langage "
        "oral, questions longues, demandes de forme, une en anglais, et Q11 (hors corpus). Je ne me suis pas servi "
        "des questions de test finales.",
        shot(fig, 12),
        table(["Questions", "Reformulation", "hit@1", "hit@5", "MRR"], hit_rows(F), [34, 18, 16, 16, 16], small=True),
        "- **Questions bruitées** : le bon passage arrive plus souvent en 1re place.",
        "- **Questions propres** : 2 questions sur 21 sont perdues au top 5 (Q05, Q18, sur les RFC en anglais). "
        "gemma les réécrit en mots-clés.",
        f"- **Réponses complètes** ({a['avec']['n']} questions, avec l'API) : la question exemple reçoit une liste "
        "de 4 signes, chacun cité. Les deux questions hors corpus sont toujours refusées. La forme demandée est "
        f"respectée {a['avec']['forme_respectee'].replace('/', ' fois sur ')}. Mais 2 réponses sont moins bonnes : "
        "un tableau oublie « p=none » ; « juste le nom et le numéro » donne la mauvaise association.",
        f"- **Temps** : +{frn(a['surcout_moyen_s'], 1)} s par question ({frn(a['avec']['duree_totale_moyenne_s'], 1)} s "
        f"au lieu de {frn(a['sans']['duree_totale_moyenne_s'], 1)} s), dont {frn(a['duree_reformulation_moyenne_s'], 1)} s de "
        f"reformulation. {s['utilisees']} JSON valides sur {s['n']}.\n",

        "## 5. Pourquoi réutiliser gemma4 et pas un petit modèle",
        "J'ai mesuré un modèle de 1 milliard de paramètres (llama3.2:1b) avec le même prompt :",
        table(["Critère", "gemma4:e4b", "llama3.2:1b"], small_rows(F), [34, 30, 36], small=True),
        "- **Fiabilité** : le petit modèle invente des faits dans la consigne (un faux numéro de téléphone, par "
        "exemple). Or la consigne va dans le prompt final.",
        f"- **Mémoire** : gemma est déjà chargé ({frn(F['gemma_go'], 1)} Go). Un 2e modèle ajoute "
        f"{frn(F['small_go'], 1)} Go.",
        "- **Chargement** : avec 32 Go, les deux modèles restent en mémoire. Sur un ordinateur avec moins de mémoire, "
        "il faudrait les charger l'un après l'autre sur le processeur, environ 10 s à chaque fois (raisonnement, "
        "non mesuré).",
        "- Le petit modèle est plus rapide (3 s de moins), mais ce gain ne compense pas les erreurs.\n",

        "## 6. Décision et limites",
        "- **Option désactivée par défaut** : elle coûte environ 9 s par question et peut gêner une question déjà "
        "propre. Elle aide pour une question écrite vite, avec des fautes ou une demande de forme.",
        f"- {F['n_tests']} tests passent. Les nouveaux vérifient le repli (JSON faux, vide, délai) et que l'option "
        "désactivée donne **exactement** le même prompt qu'avant.",
        "- **Limites** : 12 questions bruitées, c'est peu ; une consigne très stricte peut faire choisir un mauvais "
        "passage ; gemma transforme parfois une question propre en mots-clés.",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("reformulation", "viết lại câu hỏi trước khi tìm kiếm"),
    ("question bruitée", "câu hỏi « nhiễu »: lỗi chính tả, văn nói, câu dài, có yêu cầu trình bày"),
    ("recherche (champ)", "phần nội dung cần tìm, đã sửa lỗi"),
    ("consigne (de présentation)", "yêu cầu trình bày: danh sách, bảng, trả lời ngắn"),
    ("diagnostic", "chẩn đoán: tìm nguyên nhân lỗi"),
    ("repli", "đường lui: dùng lại câu hỏi gốc khi có lỗi"),
    ("schéma JSON", "khuôn JSON: chỉ định đúng các trường phải có"),
    ("interrupteur", "công tắc bật / tắt"),
    ("désactivé par défaut", "mặc định tắt"),
    ("température 0", "nhiệt độ 0: model luôn chọn từ chắc nhất, cùng câu → cùng kết quả"),
    ("hit@1 / hit@5", "tỉ lệ câu hỏi có đoạn đúng ở vị trí 1 / trong 5 vị trí đầu"),
    ("MRR", "trung bình của 1/vị trí đoạn đúng đầu tiên"),
    ("mots-clés", "từ khóa"),
    ("délai", "giới hạn thời gian"),
]


def report_vi(F: dict, fig: Path) -> str:
    a, s = F["a"], F["s"]
    d00 = F["ask"][("D00", True)]
    L = [
        "# PhishRAG — Bước 7b: viết lại câu hỏi (reformulation)",
        f"*Bản tiếng Việt của 1_rapport_etape7b_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",
        "*Bước phụ, trước bước 8. Khi tắt tùy chọn, hệ thống không thay đổi gì.*\n",

        "## 1. Vấn đề (Le problème)",
        "- Câu hỏi thật: « liste moi les conisgnes pour détecter un phishing, je veux la réponse est sous forme liste - ». "
        "Hệ thống trả lời: « Je ne sais pas. »",
        "- Nhưng corpus có câu trả lời (Cybermalveillance: « Comment reconnaître un mail de phishing ? »).",
        "- Câu hỏi: lỗi do **tìm kiếm** hay do **LLM**?\n",

        "## 2. Chẩn đoán (Diagnostic)",
        "Tôi viết lại cùng yêu cầu không có lỗi: « consignes pour détecter un phishing ». Rồi ghép chéo đoạn tìm được "
        "và câu hỏi LLM đọc.",
        table(["Đoạn tìm bởi…", "LLM đọc câu nhiễu", "LLM đọc câu sạch"], [
            ["câu nhiễu", "« Je ne sais pas. »", "trả lời yếu"],
            ["câu sạch", "trả lời đúng", "trả lời đúng"]], [34, 33, 33], small=True),
        "- **Nguyên nhân chính: tìm kiếm.** Có lỗi chính tả thì mục đúng không nằm trong 5 đoạn. Thay vào đó là các "
        "ví dụ thư lừa đảo… cũng đầy lỗi chính tả (« Veuillé vérifier votre meau de passe »).",
        "- **Nguyên nhân phụ: prompt.** Prompt bắt « 2 đến 5 câu »: yêu cầu danh sách không có chỗ; với đoạn yếu, câu "
        "nhiễu làm LLM từ chối.\n",

        "## 3. Giải pháp (La solution)",
        "Trước khi tìm kiếm, **chính LLM** gemma4:e4b tách câu hỏi thành hai phần, dạng JSON:\n",
        "- **recherche**: nội dung cần tìm. Sửa lỗi chính tả, giữ ngôn ngữ, không thêm gì. Dùng để tìm kiếm và làm "
        "câu hỏi cho LLM.",
        "- **consigne**: cách trình bày (danh sách, bảng, ngắn). Chỉ gửi cho LLM cuối, không dùng để tìm: « en "
        "tableau » không giúp tìm đoạn nào.",
        f"- Ví dụ: {{\"recherche\": \"{d00['recherche']}\", \"consigne\": \"{d00['consigne']}\"}}.",
        "- Prompt cuối nói: consigne **chỉ đổi hình thức**. Vẫn bắt buộc trích [n], vẫn « Je ne sais pas » nếu corpus "
        "không có câu trả lời.",
        "- **An toàn**: Ollama ép đúng khuôn JSON (schéma), nhiệt độ 0, seed 42. Nếu JSON sai, rỗng, quá dài, hoặc "
        "quá 60 giây → dùng câu hỏi gốc.",
        "- **Mặc định TẮT**, trong API (`\"reformulation\": true`) và giao diện (công tắc). Giao diện hiện câu đã viết "
        "lại, consigne và thời gian viết lại.\n",

        "## 4. Đo lường (Mesures)",
        f"Tôi viết {F['n_noisy']} **câu hỏi nhiễu** từ các câu hỏi kiểm tra: lỗi chính tả, văn nói, câu dài, yêu cầu "
        "trình bày, một câu tiếng Anh, và Q11 (ngoài corpus). Không dùng bộ câu hỏi test cuối.",
        shot(fig, 12),
        table(["Câu hỏi", "Viết lại", "hit@1", "hit@5", "MRR"], hit_rows(F, vi=True), [34, 18, 16, 16, 16], small=True),
        "- **Câu nhiễu**: đoạn đúng lên vị trí 1 thường hơn.",
        "- **Câu sạch**: mất 2/21 câu ở top 5 (Q05, Q18, về RFC tiếng Anh) vì gemma viết lại thành từ khóa.",
        f"- **Câu trả lời đầy đủ** ({a['avec']['n']} câu, qua API): câu ví dụ nhận danh sách 4 dấu hiệu, mỗi ý có trích "
        f"dẫn. Hai câu ngoài corpus vẫn bị từ chối. Đúng hình thức yêu cầu {a['avec']['forme_respectee']}. Nhưng 2 câu "
        "kém hơn: một bảng quên « p=none »; « chỉ tên và số » cho sai hội.",
        f"- **Thời gian**: +{frn(a['surcout_moyen_s'], 1)} s mỗi câu ({frn(a['avec']['duree_totale_moyenne_s'], 1)} s "
        f"thay vì {frn(a['sans']['duree_totale_moyenne_s'], 1)} s), trong đó {frn(a['duree_reformulation_moyenne_s'], 1)} s để viết "
        f"lại. {s['utilisees']}/{s['n']} JSON hợp lệ.\n",

        "## 5. Vì sao dùng lại gemma4 mà không dùng model nhỏ",
        "Tôi đo một model 1 tỉ tham số (llama3.2:1b) với cùng prompt:",
        table(["Tiêu chí", "gemma4:e4b", "llama3.2:1b"], small_rows(F, vi=True), [34, 30, 36], small=True),
        "- **Độ tin cậy**: model nhỏ bịa dữ kiện trong consigne (ví dụ một số điện thoại giả). Mà consigne đi vào "
        "prompt cuối.",
        f"- **RAM**: gemma đã được nạp sẵn ({frn(F['gemma_go'], 1)} Go). Model thứ 2 thêm {frn(F['small_go'], 1)} Go.",
        "- **Nạp model**: với 32 Go, hai model cùng ở trong bộ nhớ. Máy ít RAM hơn sẽ phải nạp lần lượt trên CPU, "
        "khoảng 10 giây mỗi lần (lập luận, chưa đo).",
        "- Model nhỏ nhanh hơn (ít hơn 3 giây), nhưng không bù được lỗi.\n",

        "## 6. Quyết định và giới hạn",
        "- **Mặc định TẮT**: tốn khoảng 9 giây mỗi câu và có thể làm hại câu hỏi đã sạch. Hữu ích cho câu viết vội, "
        "có lỗi hoặc có yêu cầu trình bày.",
        f"- {F['n_tests']} bài test đạt. Test mới kiểm tra đường lui (JSON sai, rỗng, quá giờ) và tắt = prompt "
        "**y hệt** trước.",
        "- **Giới hạn**: 12 câu nhiễu là ít; consigne quá chặt có thể làm chọn sai đoạn; gemma đôi khi biến câu sạch "
        "thành từ khóa.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[x, y] for x, y in GLOSSARY], [36, 64], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    a = F["a"]
    script = [
        ("Une question avec des fautes et une demande de liste recevait « Je ne sais pas ».",
         "Một câu hỏi có lỗi chính tả và yêu cầu danh sách bị trả lời « Je ne sais pas »."),
        ("Le diagnostic montre que la recherche est la cause principale.",
         "Chẩn đoán cho thấy nguyên nhân chính là tìm kiếm."),
        ("Les fautes de la question ressemblent aux fautes des faux messages du corpus.",
         "Lỗi chính tả của câu hỏi giống lỗi trong các thư giả của corpus."),
        ("Avant la recherche, gemma4 sépare la question en « recherche » et « consigne ».",
         "Trước khi tìm, gemma4 tách câu hỏi thành « recherche » và « consigne »."),
        ("La consigne change seulement la forme : les citations et le refus restent obligatoires.",
         "Consigne chỉ đổi hình thức: trích dẫn và từ chối vẫn bắt buộc."),
        ("Si le JSON est faux ou trop lent, on garde la question d'origine.",
         "Nếu JSON sai hoặc quá chậm, giữ câu hỏi gốc."),
        ("Sur les questions bruitées, le bon passage arrive plus souvent en première place.",
         "Với câu nhiễu, đoạn đúng lên vị trí đầu thường hơn."),
        (f"Mais l'option coûte environ {round(a['surcout_moyen_s'])} secondes et peut gêner une question propre.",
         f"Nhưng tùy chọn tốn khoảng {round(a['surcout_moyen_s'])} giây và có thể làm hại câu hỏi sạch."),
        ("C'est pourquoi elle est désactivée par défaut.", "Vì vậy nó mặc định tắt."),
        ("Je réutilise gemma4 : un modèle de 1 B invente des faits dans la consigne.",
         "Tôi dùng lại gemma4: model 1 B bịa dữ kiện trong consigne."),
    ]
    qa = [
        ("Pourquoi ne pas envoyer la consigne à la recherche ?",
         "« En tableau » ne dit rien sur le contenu. Ces mots changent le vecteur de la question et peuvent "
         "éloigner les bons passages.",
         "Sao không đưa consigne vào tìm kiếm? — « En tableau » không nói gì về nội dung. Những từ này làm lệch vector "
         "câu hỏi và có thể đẩy đoạn đúng ra xa."),
        ("La reformulation peut-elle inventer quelque chose ?",
         "Le prompt l'interdit, et le programme refuse une recherche plus longue que la question. Je l'ai vérifié : "
         "gemma n'a rien ajouté ; le modèle de 1 B, si.",
         "Viết lại có thể bịa ra gì không? — Prompt cấm, và chương trình từ chối recherche dài hơn câu hỏi. Đã kiểm "
         "tra: gemma không thêm gì; model 1 B thì có."),
        ("Pourquoi désactivée par défaut, si elle aide ?",
         "Elle aide les questions mal écrites, mais elle ajoute environ 9 secondes et fait perdre 2 questions propres "
         "sur 21. L'utilisateur l'active quand il en a besoin.",
         "Sao mặc định tắt nếu nó có ích? — Có ích cho câu viết kém, nhưng thêm khoảng 9 giây và làm mất 2/21 câu sạch. "
         "Người dùng bật khi cần."),
        ("La question hors corpus est-elle toujours refusée ?",
         "Oui. Q11, et Q11 avec des fautes et « en tableau » : « Je ne sais pas » dans les deux cas.",
         "Câu ngoài corpus có còn bị từ chối không? — Có. Q11, và Q11 có lỗi + « en tableau »: đều « Je ne sais pas »."),
    ]
    L = ["# Aide-mémoire oral — Étape 7b (reformulation)",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, ans, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {ans}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[x, y] for x, y in GLOSSARY], [36, 64], small=True))
    return "\n".join(L)


def etape7b_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = facts()
        fig = figure(F)
        if "rapport" in kinds:
            docs.append((doc_name(ETAPE, "rapport"), report_fr(F, fig), "PhishRAG — Rapport de l'Étape 7b",
                         FR_CHARS + ["reformulation", "gemma4"], 5))
        if "vi" in kinds:
            docs.append((doc_name(ETAPE, "vi"), report_vi(F, fig), "PhishRAG — Báo cáo Bước 7b (bản tiếng Việt)",
                         VI_CHARS + ["viết lại", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(ETAPE, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 7b",
                         ["Étape", "ç", "viết lại", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape7b
        docs.append((doc_name(ETAPE, "code"), code_etape7b(), "PhishRAG — Cấu trúc code, Bước 7b",
                     VI_CHARS + ["é"], 6))
    return docs

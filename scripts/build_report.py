"""Build the documents of each step (in docs/, outside Git) from the project data.

Usage:
    python scripts/build_report.py                        # all documents of all steps
    python scripts/build_report.py --etape 2              # only Étape 2
    python scripts/build_report.py --etape 1 --doc code   # only docs/etape1/4_code_etape1_vi.pdf

Outputs for step N, all in docs/etapeN/ (layout: see CLAUDE.md, "Organisation de docs/"):
    1_rapport_etapeN_fr.pdf        report for the teacher, simple French (B1), 4-5 pages
    2_rapport_etapeN_vi.pdf        same content in Vietnamese (for the author)
    3_aide_memoire_etapeN.pdf      oral script FR/VI, likely questions, FR-VI glossary
    4_code_etapeN_vi.pdf           structure of the code, in Vietnamese (3-6 pages)
    + the Markdown source of each file (same name, .md) and the figures (docs/etapeN/figures/)

Where the content is written:
    this file            shared PDF tools (table, to_pdf, check_pdf) + Étape 1 report content
    report_etape2.py     Étape 2 report, Vietnamese version, aide-mémoire
    report_etape3.py     Étape 3 report, Vietnamese version, aide-mémoire, hit@K chart
    report_etape4.py     Étape 4 report, Vietnamese version, aide-mémoire, architecture diagram
    report_etape5.py     Étape 5 report, Vietnamese version, aide-mémoire, LLM comparison chart
    report_etape6.py     Étape 6 report, Vietnamese version, aide-mémoire, screenshots of the interface
    report_etape7.py     Étape 7 report, Vietnamese version, aide-mémoire, screenshots of the Exploration page
    report_etape7b.py    extra step 7b (reformulation of the question): report, Vietnamese version, aide-mémoire
    report_etape8.py     Étape 8 report (whole-chain evaluation, final test), Vietnamese version, aide-mémoire + demo
    report_code.py       "code structure" documents of every step (and their flow diagrams)

Pipeline (open source, pure Python, works on Windows without GTK):
    data (sources.json, data/audit/, data/eval/questions.json)
    -> Markdown text (+ small HTML tables to control column widths)
    -> HTML (python-markdown) -> PDF (xhtml2pdf)
The font is DejaVu Sans, shipped with matplotlib: it contains both the French
accents and the Vietnamese diacritics. Each PDF is re-opened with pdfplumber
to check page count and characters.

Numbers (document counts, words, rejected files) are read from the data, so
the documents stay correct if the corpus changes. The explanatory sentences are
written by hand in this file, in simple French and Vietnamese.
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

import matplotlib

matplotlib.use("Agg")  # no GUI needed
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import path  # noqa: E402

DOCS = path("docs")
# File name of each kind of document, inside docs/etapeN/ (numbered: reading order).
DOC_FILES = {"rapport": "1_rapport_etape{n}_fr", "vi": "2_rapport_etape{n}_vi",
             "aide": "3_aide_memoire_etape{n}", "code": "4_code_etape{n}_vi"}


def etape_dir(n: int) -> Path:
    return DOCS / f"etape{n}"


def fig_dir(n: int) -> Path:
    return etape_dir(n) / "figures"


def doc_name(n: int, kind: str) -> str:
    """'etape2/1_rapport_etape2_fr' (path relative to docs/, without extension)."""
    return f"etape{n}/" + DOC_FILES[kind].format(n=n)


def fig_ref(p: Path) -> str:
    """Markdown link to a figure: the .md file lives in docs/etapeN/, figures in docs/etapeN/figures/."""
    return f"figures/{p.name}"
BLUE, INK, INK2, GRID = "#2a78d6", "#0b0b0b", "#52514e", "#e4e3df"
FORMAT_LABEL = {"pdf": "PDF", "html": "HTML", "docx": "DOCX", "txt": "TXT"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

# Short, readable names (shortened from the real titles in sources.json).
SHORT = {
    "pdf01": "Fiche réflexe : l'hameçonnage", "pdf02": "Fiche réflexe : faux ordres de virement",
    "pdf03": "Communiqué : la menace cyber en 2025", "pdf04": "Guide d'hygiène informatique",
    "pdf05": "Guide : relier un SI à Internet", "pdf06": "Alerte : messageries instantanées",
    "pdf07": "Fiche réflexe : messagerie piratée", "pdf08": "Fiche : campagne d'hameçonnage",
    "pdf09": "Fiche scolaire : Gare à l'hameçonnage", "pdf10": "Menaces sur le cloud",
    "html01": "Wikipédia : Hameçonnage", "html02": "Wikipédia : SPF", "html03": "Wikipédia : DKIM",
    "html04": "Wikipédia : DMARC", "html05": "Wikipédia : Ingénierie sociale",
    "html06": "MITRE ATT&CK : T1566 Phishing", "html07": "Que faire en cas de phishing ?",
    "html08": "Détecter un message malveillant", "html09": "Hameçonnage : comment faire ?",
    "txt01": "RFC 7208 : SPF", "txt02": "RFC 6376 : DKIM", "txt03": "RFC 7489 : DMARC (ancienne)",
    "txt04": "RFC 9989 : DMARC (2026)", "txt05": "RFC 8461 : MTA-STS", "txt06": "RFC 8617 : ARC",
    "docx01": "Séquence cybersécurité (5e)", "docx02": "Faux courriel d'exemple",
    "docx03": "Activité Netsim", "docx04": "Modèle de charte informatique",
    "docx05": "Séquence cybersécurité (4e)", "docx06": "Situations : objets communicants",
}
# Theme in one sentence (format of the course example sheet, Étape 1); same text in README.md.
THEME_FR = ("l'hameçonnage en France : comment le reconnaître, s'en protéger (bons réflexes, SPF, DKIM, DMARC) "
            "et réagir après une attaque")
THEME_VI = ("lừa đảo giả mạo (phishing) ở Pháp: cách nhận ra, cách phòng tránh (thói quen tốt, SPF, DKIM, DMARC) "
            "và cách xử lý sau khi bị tấn công")
PUBLISHER = {"wikipedia": "Wikipédia", "ietf": "IETF", "cybermalveillance": "Cybermalveillance.gouv.fr",
             "certfr": "CERT-FR (ANSSI)", "eduscol": "Éduscol", "anssi": "ANSSI", "cnil": "CNIL",
             "certsante": "CERT Santé", "mitre": "MITRE", "dgccrf": "DGCCRF", "ghr": "GHR"}


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def num(n: int) -> str:
    """French thousands separator: 170 709 (narrow no-break space)."""
    return f"{n:,}".replace(",", " ")


def source_key(entry: dict) -> str:
    return Path(entry["fichier"]).name.split("_")[0]


def short_licence(lic: str) -> str:
    """Licence name only, without the justification kept in sources.json."""
    rules = [("vérifier", "à vérifier"), ("Etalab", "Licence Ouverte (Etalab)"), ("BY-SA", "CC BY-SA 4.0"),
             ("BY-NC-SA 4.0", "CC BY-NC-SA 4.0"), ("BY-NC-SA 3.0", "CC BY-NC-SA 3.0 FR"),
             ("BY-ND", "CC BY-ND 4.0 FR"), ("MITRE", "Licence MITRE ATT&CK"), ("IETF", "IETF Trust"),
             ("Informations publiques", "Réutilisation libre (CRPA)")]
    return next((label for key, label in rules if key in lic), lic)


def short_url(url: str, max_len: int = 31) -> str:
    """'https://www.cnil.fr/sites/.../fiche.pdf' -> 'cnil.fr/…/fiche.pdf' (at most ~31 characters).

    xhtml2pdf cannot break a word without spaces, so a long URL would overflow
    the table: we keep the host and the beginning of the last path segment.
    """
    parts = urlsplit(url)
    host = parts.netloc.removeprefix("www.")
    last = unquote(parts.path.rstrip("/").split("/")[-1]) or ""
    middle = "/…/" if parts.path.count("/") > 1 else "/"
    budget = max(max_len - len(host) - len(middle), 4)
    if len(last) > budget:
        last = last[: budget - 1] + "…"
    return f"{host}{middle}{last}"


def table(headers: list[str], rows: list[list[str]], widths: list[int], small: bool = False) -> str:
    """HTML table with fixed column widths (Markdown tables cannot set widths).

    Cells are escaped; '**x**' is turned into bold so that cells stay readable.
    """
    def cell(text):
        text = html.escape(str(text))
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    cls = " class='small'" if small else ""
    out = [f"<table{cls}><tr>"]
    out += [f"<th width='{w}%'>{cell(h)}</th>" for h, w in zip(headers, widths)]
    out.append("</tr>")
    for r in rows:
        out.append("<tr>" + "".join(f"<td width='{w}%'>{cell(c)}</td>" for c, w in zip(r, widths)) + "</tr>")
    out.append("</table>")
    return "\n" + "".join(out) + "\n"


def as_list(v):
    return v if isinstance(v, list) else [v]


# --------------------------------------------------------------------------- #
# Facts shared by the three documents (all computed from the data)
# --------------------------------------------------------------------------- #
def collect_facts() -> dict:
    sources = load(path("sources"))
    stats = load(path("audit") / "stats.json")
    questions = load(path("questions"))
    valid = [e for e in sources if e["statut"] == "valide"]
    by_format = {}
    for f in ("pdf", "html", "txt", "docx"):
        docs = [e for e in valid if e["format"] == f]
        by_format[f] = {"fr": sum(e["langue"] == "fr" for e in docs),
                        "en": sum(e["langue"] == "en" for e in docs), "total": len(docs)}
    return {
        "sources": sources, "stats": stats, "questions": questions, "valid": valid,
        "rejected": [e for e in sources if e["statut"] == "rejete"],
        "by_format": by_format, "n_cand": len(sources), "n_valid": len(valid),
        "n_fr": sum(e["langue"] == "fr" for e in valid), "n_en": sum(e["langue"] == "en" for e in valid),
        "words": stats["total_mots"],
        "rfc_share": round(100 * stats["mots_par_format"].get("txt", 0) / stats["total_mots"]),
        "n_docx": by_format["docx"]["total"],
    }


def question_rows(F: dict, with_vi: bool = False) -> list[list[str]]:
    by_file = {e["fichier"]: e for e in F["sources"]}
    rows = []
    for q in F["questions"]:
        files, locs = as_list(q["fichier_source"]), as_list(q["page_ou_section"])
        docs = " + ".join(SHORT[by_file[f]["id"]] for f in files if f) or "—"
        where = " + ".join(l.split(" — ")[0] for l in locs if l) or "—"
        text = QUESTIONS_VI[q["id"]] if with_vi else q["question"]
        label = f"Q{int(q['id'][1:])}"  # "Q01" -> "Q1"
        if q["type"].startswith("bonus"):
            label += " (bonus)"
        row = [label, text, docs, where]
        if with_vi:
            row.insert(2, ANSWERS_VI[q["id"]])
        rows.append(row)
    return rows


def annex_rows(F: dict) -> list[list[str]]:
    rows = []
    for e in F["sources"]:
        title = SHORT[e["id"]] + (" (rejeté)" if e["statut"] == "rejete" else "")
        publisher = PUBLISHER[source_key(e)].replace(".gouv.fr", "")  # narrow column
        rows.append([e["id"], title, publisher, FORMAT_LABEL[e["format"]] + " · " + e["langue"],
                     short_licence(e["licence"]), short_url(e["url"])])
    return rows


# --------------------------------------------------------------------------- #
# Chart (one chart, one series: documents per source)
# --------------------------------------------------------------------------- #
def figure_sources(stats: dict) -> Path:
    items = sorted(stats["par_source"].items(), key=lambda kv: (-kv[1], kv[0]))
    labels = [PUBLISHER.get(k, k) for k, _ in items]
    values = [v for _, v in items]
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(8, 3.0), dpi=200)
    ax.barh(range(len(values)), values, color=BLUE, height=0.62)
    ax.set_yticks(range(len(values)), labels)
    ax.invert_yaxis()
    for i, v in enumerate(values):
        ax.text(v, i, f" {v}", va="center", fontsize=9, color=INK2)
    ax.set_xlim(0, max(values) * 1.12)
    ax.set_title("Documents valides par source", loc="left", fontsize=10.5, color=INK, pad=8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, length=0, labelsize=9)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig_dir(1).mkdir(parents=True, exist_ok=True)
    out = fig_dir(1) / "repartition_sources.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


# --------------------------------------------------------------------------- #
# 1. Report for the teacher (simple French, B1)
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig: Path) -> str:
    bf, today = F["by_format"], date.today()
    rejected_reason = {
        "txt05": "Pas assez de mots-clés. En fait, ce document est utile, mais mes mots-clés parlent surtout "
                 "d'hameçonnage. Je l'ai remplacé par la RFC 8617.",
        "docx02": "Texte trop court (126 mots) et aucun mot-clé. C'est un exemple pour la classe, pas une information.",
        "docx03": "Aucun mot-clé. Le texte ne parle pas clairement d'hameçonnage.",
    }
    L = [
        "# PhishRAG — Étape 1 : mon corpus",
        f"**Auteur :** ..............................................  **Date :** {today.day} {MOIS[today.month - 1]} {today.year}\n",
        "Un **corpus** est l'ensemble des documents que mon assistant va utiliser pour répondre.\n",

        "## 1. Mon sujet",
        f"**Mon sujet en une phrase :** « {THEME_FR} ».\n",
        "- Mon projet s'appelle **PhishRAG**. C'est un assistant qui répond aux questions sur l'hameçonnage.",
        "- L'**hameçonnage** (*phishing*) est une arnaque. Un faux message essaie de voler un mot de passe ou des données bancaires.",
        "- L'assistant fonctionne sur mon ordinateur, sans service payant. Il cite toujours sa source : le document et la page.",
        "- Le modèle de langue (*LLM*) tourne avec **Ollama**, un outil libre (*open source*). C'est l'outil proposé par la consigne.\n",
        "**Pourquoi ce sujet ?**\n",
        "- C'est la menace numéro 1 en France en 2025. Elle augmente de 70 % (Cybermalveillance.gouv.fr).",
        "- Les réponses sont utiles : que faire après un clic, où signaler un message.",
        "- Il existe beaucoup de documents publics et gratuits en français.\n",
        table(["Inclus dans le sujet", "Exclu du sujet"], [
            ["Les messages piégés : courriel, SMS, messagerie instantanée, téléphone",
             "Les virus et les rançongiciels en général"],
            ["L'ingénierie sociale (la manipulation psychologique) : faux virement, faux conseiller",
             "La sécurité des réseaux en général"],
            ["La protection de la messagerie : SPF, DKIM, DMARC (règles qui vérifient l'expéditeur d'un courriel)",
             "Les réglages de logiciels commerciaux"],
            ["Que faire après un clic, comment signaler", "Les vrais sites d'hameçonnage (je ne les visite jamais)"],
        ], [55, 45]),

        "## 2. Mon corpus en chiffres",
        f"J'ai testé **{F['n_cand']} documents**. J'ai gardé **{F['n_valid']} documents**, "
        f"soit environ {num(round(F['words'], -3))} mots.\n",
        table(["Format", "Français", "Anglais", "Total gardé"],
              [[FORMAT_LABEL[f], bf[f]["fr"], bf[f]["en"], bf[f]["total"]] for f in ("pdf", "html", "txt", "docx")]
              + [["**Total**", f"**{F['n_fr']}**", f"**{F['n_en']}**", f"**{F['n_valid']}**"]],
              [34, 22, 22, 22]),
        f"![Documents par source]({fig_ref(fig)})\n",
        "Les documents en anglais sont des **RFC** et une page du **MITRE**. Une RFC est une norme officielle "
        f"d'Internet. Les 5 RFC contiennent {F['rfc_share']} % des mots du corpus. C'est un risque : elles peuvent "
        "prendre trop de place dans les résultats.\n",

        "## 3. Comment j'ai choisi et vérifié les documents",
        "- La source est officielle ou reconnue, gratuite et publique (ANSSI, CNIL, Cybermalveillance.gouv.fr…).",
        "- Le français d'abord. L'anglais seulement pour les normes officielles.",
        "- Le fichier s'ouvre, et son contenu correspond à son format.",
        "- Le PDF doit contenir du vrai texte, pas une image scannée.",
        "- Le document parle vraiment du sujet. Je compte les mots-clés : hameçonnage, phishing, messagerie, DMARC…",
        "- Le fichier n'est pas en double et n'a pas changé. Le programme compare son **empreinte** "
        "(une sorte de signature unique du fichier).\n",
        "Un programme fait ces vérifications automatiquement. La liste des sources est dans le fichier "
        "`sources.csv`. Les documents eux-mêmes ne sont pas dans Git, car ils sont trop lourds. "
        "Un script peut tous les télécharger de nouveau à partir de cette liste.\n",

        "## 4. Documents rejetés",
        table(["Document", "Raison"],
              [[f"{SHORT[e['id']]} ({FORMAT_LABEL[e['format']]})", rejected_reason.get(e["id"], "")]
               for e in F["rejected"]], [35, 65]),
        "Certains sites bloquent les programmes de téléchargement (cyber.gouv.fr, education.gouv.fr). "
        "Je n'ai pas contourné ces protections. J'ai pris les documents de l'ANSSI sur un autre site officiel de l'ANSSI.\n",

        "## 5. Mes 10 questions de validation (+ 1 question bonus)",
        "La consigne demande 10 questions. Leur réponse doit se trouver clairement dans les documents. "
        "Pour chaque question, je connais la bonne réponse et la page exacte. "
        "Un programme vérifie que chaque citation existe vraiment à cette page. "
        "Les questions et les réponses sont aussi dans le fichier `data/eval/questions.md`.\n",
        table(["N°", "Question", "Document", "Page / section"], question_rows(F), [6, 54, 27, 13], small=True),
        "Q1 à Q6 et Q10 : faits précis. Q7 et Q8 : il faut deux documents. Q9 : une définition. "
        "Q11 est une question **bonus** : sa réponse n'est pas dans le corpus. L'assistant doit dire qu'il ne sait pas.\n",

        "## 6. Les problèmes et mes questions pour l'enseignant",
        f"- **Fichiers Word (DOCX)** : ils sont rares sur ce sujet. J'ai trouvé {F['n_docx']} fichiers originaux. "
        "Trois viennent d'archives zip du site Éduscol. Est-ce accepté ?",
        "- **Licence** : la licence du modèle de charte (GHR) n'est pas claire. Je dois encore la vérifier.",
        f"- **Anglais** : les RFC en anglais font {F['rfc_share']} % des mots. Est-ce un problème ?",
        "- **Deux versions de DMARC** : la RFC 7489 est ancienne. La RFC 9989 la remplace depuis mai 2026. "
        "Est-ce que je garde les deux ?\n",

        "## 7. La suite (Étapes 2 et 3)",
        "- Extraire un texte propre de chaque document. J'écris un fichier JSON par document, avec le nom du "
        "fichier, le format, la date et le texte de chaque page.",
        "- Nettoyer le texte. Une ligne répétée sur la moitié des pages ou plus est un en-tête : je la supprime. "
        "Je traite à part les fiches PDF sur deux colonnes.",
        "- Couper les textes en petits morceaux (*chunks*). Je compare trois méthodes : taille fixe, paragraphes "
        "et titres, avec 300, 500 et 800 caractères.",
        "- Transformer chaque morceau en vecteur (*embedding*), c'est-à-dire une liste de nombres qui représente "
        "le sens. Je compare trois modèles multilingues : MiniLM, multilingual-e5 et bge-m3.",
        "- Mesurer, pour mes 10 questions, si le bon passage est dans les premiers résultats. Je relis aussi "
        "5 morceaux au hasard.\n",

        "## Annexe — Liste complète des sources",
        "<p class='keep'>Le fichier <code>sources.csv</code> contient l'adresse complète et la date d'accès "
        "de chaque document.</p>\n",
        table(["Id", "Titre (court)", "Éditeur", "Format · langue", "Licence", "Adresse (raccourcie)"],
              annex_rows(F), [7, 22, 16, 9, 17, 29], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version (same content, for the author)
# --------------------------------------------------------------------------- #
QUESTIONS_VI = {
    "Q01": "Theo Cybermalveillance.gouv.fr, lừa đảo giả mạo (hameçonnage) đứng thứ mấy trong các mối đe dọa năm 2025 và tăng bao nhiêu?",
    "Q02": "Kẻ lừa đảo bị phạt thế nào khi thu thập dữ liệu cá nhân bằng cách gian lận (điều 226-18 Bộ luật Hình sự Pháp)?",
    "Q03": "ANSSI khuyên dùng chính sách (politique) DMARC nào ở giai đoạn đầu, và vì sao?",
    "Q04": "Một lần kiểm tra SPF được phép dùng tối đa bao nhiêu lệnh tạo truy vấn DNS, và vượt quá thì sao?",
    "Q05": "Trong DMARC phiên bản mới (RFC 9989, 2026), thẻ « pct » được thay bằng gì?",
    "Q06": "Theo cảnh báo của C4 (3/2026), mã QR gửi qua tin nhắn giúp kẻ tấn công chiếm tài khoản nhắn tin như thế nào?",
    "Q07": "Một nhân viên đã nhập mật khẩu Office 365 vào trang giả mạo. Vì sao chỉ đổi mật khẩu là chưa đủ? Cần kiểm tra quy tắc (règles) nào trong hộp thư?",
    "Q08": "Vì sao SPF một mình không đủ để chống giả mạo tên miền email? DMARC bổ sung điều gì?",
    "Q09": "Ingénierie sociale (thao túng tâm lý) trong an toàn thông tin là gì?",
    "Q10": "Có thể gọi số nào để báo một vụ lừa đảo giả mạo cho Info Escroqueries, và gọi vào giờ nào?",
    "Q11": "Theo báo cáo « Cost of a Data Breach » của IBM, chi phí trung bình của một vụ rò rỉ dữ liệu bắt đầu từ phishing là bao nhiêu?",
}
ANSWERS_VI = {
    "Q01": "Đứng thứ nhất, tăng 70 %.",
    "Q02": "5 năm tù và phạt 300 000 euro.",
    "Q03": "Bắt đầu với p=none để xem thống kê, sau đó mới dùng chính sách chặt hơn.",
    "Q04": "Tối đa 10; vượt quá thì kết quả là « permerror » (lỗi cố định).",
    "Q05": "Thẻ « t » (testing), giá trị « y » hoặc « n ».",
    "Q06": "Quét mã QR sẽ liên kết tài khoản với thiết bị của kẻ tấn công.",
    "Q07": "Token Office 365 sống 90 ngày, vẫn dùng được sau khi đổi mật khẩu; kiểm tra quy tắc tự động chuyển tiếp thư sang tài khoản lạ.",
    "Q08": "SPF chỉ kiểm tra địa chỉ IP gửi; DMARC yêu cầu tên miền khớp với người gửi hiển thị.",
    "Q09": "Thao túng tâm lý để lừa đảo.",
    "Q10": "Số 0 805 805 817 (miễn phí), thứ Hai đến thứ Sáu, từ 9h đến 18h30.",
    "Q11": "Không có trong corpus: trợ lý phải trả lời là không biết.",
}
GLOSSARY = [
    ("hameçonnage (phishing)", "lừa đảo giả mạo: tin nhắn giả để lấy mật khẩu, thông tin ngân hàng"),
    ("ingénierie sociale", "thao túng tâm lý để lừa người khác"),
    ("messagerie / courriel", "hộp thư, dịch vụ thư điện tử / thư điện tử (email)"),
    ("corpus", "tập tài liệu mà trợ lý dùng để trả lời"),
    ("source / éditeur", "nguồn / đơn vị phát hành tài liệu"),
    ("licence", "giấy phép sử dụng tài liệu"),
    ("document rejeté", "tài liệu bị loại"),
    ("PDF scanné", "PDF chỉ chứa ảnh quét, không có chữ thật"),
    ("LLM / Ollama", "mô hình ngôn ngữ (ví dụ Mistral) / phần mềm mã nguồn mở chạy mô hình đó trên máy"),
    ("empreinte (SHA-256)", "« dấu vân tay » của file, đổi một byte là đổi dấu"),
    ("RFC", "tài liệu chuẩn chính thức của Internet (tiếng Anh)"),
    ("SPF, DKIM, DMARC", "các quy tắc kỹ thuật kiểm tra người gửi email là thật"),
    ("découpage (chunk)", "cắt văn bản thành đoạn nhỏ"),
    ("vecteur (embedding)", "dãy số biểu diễn ý nghĩa của một đoạn văn"),
    ("question de validation / question bonus", "câu hỏi kiểm thử / câu hỏi thêm (Q11, không có đáp án trong tài liệu)"),
]


def report_vi(F: dict, fig: Path) -> str:
    bf, today = F["by_format"], date.today()
    rejected_vi = {
        "txt05": "Ít từ khóa. Thật ra tài liệu này có ích, nhưng danh sách từ khóa của tôi tập trung vào lừa đảo giả mạo. "
                 "Tôi đã thay bằng RFC 8617.",
        "docx02": "Quá ngắn (126 từ), không có từ khóa nào. Đây là ví dụ cho lớp học, không phải tài liệu thông tin.",
        "docx03": "Không có từ khóa. Nội dung không nói rõ về lừa đảo giả mạo.",
    }
    L = [
        "# PhishRAG — Bước 1 (Étape 1): tập tài liệu (corpus)",
        f"*Bản tiếng Việt của rapport_etape1.pdf, để tác giả hiểu nội dung. Ngày {today.day}/{today.month}/{today.year}.*\n",
        "**Corpus** là toàn bộ tài liệu mà trợ lý sẽ dùng để trả lời câu hỏi.\n",

        "## 1. Chủ đề (Mon sujet)",
        f"**Chủ đề trong một câu:** « {THEME_VI} » (*« {THEME_FR} »*).\n",
        "- Dự án tên là **PhishRAG**: một trợ lý trả lời câu hỏi về lừa đảo giả mạo (*hameçonnage / phishing*).",
        "- Phishing là một kiểu lừa đảo: tin nhắn giả cố lấy mật khẩu hoặc thông tin ngân hàng.",
        "- Trợ lý chạy trên máy tính cá nhân, không dùng dịch vụ trả phí, và luôn ghi nguồn: tài liệu nào, trang nào.",
        "- Mô hình ngôn ngữ (*LLM*) chạy bằng **Ollama**, phần mềm mã nguồn mở (*open source*). Đây là công cụ mà đề bài (consigne) đề xuất.\n",
        "**Vì sao chọn chủ đề này?**\n",
        "- Đây là mối đe dọa số 1 ở Pháp năm 2025, tăng 70 % (theo Cybermalveillance.gouv.fr).",
        "- Câu trả lời rất thực tế: làm gì sau khi lỡ bấm vào link, báo cáo ở đâu.",
        "- Có nhiều tài liệu công khai, miễn phí bằng tiếng Pháp.\n",
        table(["Trong phạm vi (inclus)", "Ngoài phạm vi (exclu)"], [
            ["Tin nhắn bẫy: email (courriel), SMS, ứng dụng nhắn tin, điện thoại", "Virus, mã độc tống tiền (rançongiciels) nói chung"],
            ["Thao túng tâm lý (ingénierie sociale): lệnh chuyển tiền giả, giả nhân viên ngân hàng", "An ninh mạng nói chung"],
            ["Bảo vệ hộp thư: SPF, DKIM, DMARC (quy tắc kiểm tra người gửi email)", "Cài đặt phần mềm thương mại"],
            ["Làm gì sau khi bấm nhầm, cách báo cáo (signaler)", "Trang lừa đảo thật (tôi không bao giờ truy cập)"],
        ], [55, 45]),

        "## 2. Corpus qua các con số (Mon corpus en chiffres)",
        f"Tôi đã kiểm tra **{F['n_cand']} tài liệu** và giữ lại **{F['n_valid']} tài liệu**, "
        f"khoảng {num(round(F['words'], -3))} từ.\n",
        table(["Định dạng (format)", "Tiếng Pháp", "Tiếng Anh", "Tổng giữ lại"],
              [[FORMAT_LABEL[f], bf[f]["fr"], bf[f]["en"], bf[f]["total"]] for f in ("pdf", "html", "txt", "docx")]
              + [["**Tổng**", f"**{F['n_fr']}**", f"**{F['n_en']}**", f"**{F['n_valid']}**"]],
              [34, 22, 22, 22]),
        f"![Số tài liệu theo nguồn]({fig_ref(fig)})\n",
        "*Biểu đồ: số tài liệu hợp lệ theo nguồn (giữ nhãn tiếng Pháp như trong rapport).*\n",
        "Tài liệu tiếng Anh là các **RFC** và một trang **MITRE**. RFC là chuẩn chính thức của Internet. "
        f"5 RFC chiếm {F['rfc_share']} % số từ của corpus. Đây là rủi ro: chúng có thể chiếm quá nhiều chỗ trong kết quả tìm kiếm.\n",

        "## 3. Cách chọn và kiểm tra tài liệu (Comment j'ai choisi et vérifié les documents)",
        "- Nguồn chính thức hoặc uy tín, miễn phí, công khai (ANSSI, CNIL, Cybermalveillance.gouv.fr…).",
        "- Ưu tiên tiếng Pháp; tiếng Anh chỉ dùng cho chuẩn chính thức.",
        "- File mở được và nội dung đúng với định dạng của nó.",
        "- PDF phải chứa chữ thật, không phải ảnh quét (*PDF scanné*).",
        "- Tài liệu phải thật sự nói về chủ đề: chương trình đếm từ khóa (hameçonnage, phishing, messagerie, DMARC…).",
        "- File không bị trùng và không bị thay đổi: chương trình so sánh **dấu vân tay** của file (*empreinte*).\n",
        "Một chương trình làm tất cả các kiểm tra này tự động. Danh sách nguồn nằm trong file `sources.csv`. "
        "Bản thân các tài liệu không đưa vào Git vì quá nặng; một script tải lại được tất cả từ danh sách này.\n",

        "## 4. Tài liệu bị loại (Documents rejetés)",
        table(["Tài liệu", "Lý do"],
              [[f"{SHORT[e['id']]} ({FORMAT_LABEL[e['format']]})", rejected_vi.get(e["id"], "")] for e in F["rejected"]],
              [35, 65]),
        "Một số trang web chặn chương trình tải tự động (cyber.gouv.fr, education.gouv.fr). Tôi không vượt qua lớp chặn này. "
        "Tôi lấy tài liệu ANSSI từ một trang chính thức khác của ANSSI.\n",

        "## 5. 10 câu hỏi kiểm thử + 1 câu thêm (Mes 10 questions de validation + 1 bonus)",
        "Đề bài yêu cầu 10 câu hỏi, và đáp án phải nằm rõ ràng trong tài liệu. Với mỗi câu, tôi biết đáp án đúng "
        "và trang chính xác. Chương trình kiểm tra rằng câu trích dẫn có thật ở trang đó. "
        "(Câu hỏi gốc bằng tiếng Pháp nằm trong rapport và trong file `data/eval/questions.md`.)\n",
        table(["N°", "Câu hỏi (dịch)", "Đáp án ngắn", "Tài liệu", "Trang / mục"],
              question_rows(F, with_vi=True), [6, 37, 27, 19, 11], small=True),
        "Q1–Q6 và Q10: sự kiện cụ thể. Q7, Q8: cần hai tài liệu. Q9: định nghĩa. "
        "Q11 là câu **thêm (bonus)**: đáp án không có trong corpus, trợ lý phải nói là không biết.\n",

        "## 6. Vấn đề và câu hỏi cho giảng viên (Les problèmes et mes questions)",
        f"- **File Word (DOCX)**: hiếm cho chủ đề này. Tôi tìm được {F['n_docx']} file gốc; 3 file lấy từ file zip của Éduscol. Có được chấp nhận không?",
        "- **Giấy phép (licence)**: giấy phép của mẫu nội quy CNTT (GHR) chưa rõ, cần kiểm tra thêm.",
        f"- **Tiếng Anh**: RFC tiếng Anh chiếm {F['rfc_share']} % số từ. Có vấn đề không?",
        "- **Hai phiên bản DMARC**: RFC 7489 đã cũ, RFC 9989 thay thế từ tháng 5/2026. Có giữ cả hai không?\n",

        "## 7. Bước tiếp theo (La suite, Étapes 2 et 3)",
        "- Lấy văn bản sạch từ mỗi tài liệu: mỗi tài liệu một file JSON, có tên file, định dạng, ngày xử lý "
        "và nội dung từng trang.",
        "- Làm sạch: dòng lặp lại trên một nửa số trang trở lên là đầu trang/chân trang (*en-tête*), xóa đi. "
        "Xử lý riêng các file PDF hai cột.",
        "- Cắt văn bản thành đoạn nhỏ (*chunks*). So sánh ba cách: độ dài cố định, theo đoạn văn, theo tiêu đề "
        "(*taille fixe, paragraphes, titres*), với 300, 500 và 800 ký tự.",
        "- Biến mỗi đoạn thành vector (*embedding*: dãy số biểu diễn ý nghĩa). So sánh ba mô hình đa ngôn ngữ: "
        "MiniLM, multilingual-e5, bge-m3.",
        "- Với 10 câu hỏi, đo xem đoạn đúng có nằm trong các kết quả đầu tiên không. Đọc thêm 5 đoạn ngẫu nhiên.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [35, 65], small=True),

        "## Phụ lục — Danh sách đầy đủ các nguồn (Annexe)",
        "Giữ nguyên tiếng Pháp như bản gốc. Địa chỉ đầy đủ và ngày truy cập nằm trong `sources.csv`.\n",
        table(["Id", "Tên (rút gọn)", "Đơn vị", "Định dạng · ngôn ngữ", "Giấy phép", "Địa chỉ (rút gọn)"],
              annex_rows(F), [7, 22, 16, 9, 17, 29], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire (FR sentences + VI translation, Q&A, glossary)
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    bf = F["by_format"]
    script = [
        ("Mon projet s'appelle PhishRAG. Mon sujet : comment reconnaître l'hameçonnage, s'en protéger et réagir.",
         "Dự án của tôi tên là PhishRAG. Chủ đề: cách nhận ra lừa đảo giả mạo, cách phòng tránh và cách xử lý."),
        ("J'ai choisi ce sujet parce que l'hameçonnage est la menace numéro 1 en France en 2025.",
         "Tôi chọn chủ đề này vì lừa đảo giả mạo là mối đe dọa số 1 ở Pháp năm 2025."),
        ("L'assistant tourne sur mon ordinateur avec Ollama, un outil libre. Il cite toujours sa source : le document et la page.",
         "Trợ lý chạy trên máy tính của tôi bằng Ollama, một phần mềm mã nguồn mở. Nó luôn ghi nguồn: tài liệu nào và trang nào."),
        (f"J'ai testé {F['n_cand']} documents et j'ai gardé {F['n_valid']} documents.",
         f"Tôi đã kiểm tra {F['n_cand']} tài liệu và giữ lại {F['n_valid']} tài liệu."),
        (f"J'ai les quatre formats : {bf['pdf']['total']} PDF, {bf['html']['total']} pages HTML, "
         f"{bf['txt']['total']} fichiers texte et {bf['docx']['total']} fichiers Word.",
         f"Tôi có đủ bốn định dạng: {bf['pdf']['total']} PDF, {bf['html']['total']} trang HTML, "
         f"{bf['txt']['total']} file văn bản và {bf['docx']['total']} file Word."),
        ("Mes sources sont officielles : l'ANSSI, la CNIL, Cybermalveillance.gouv.fr et l'IETF.",
         "Nguồn của tôi là nguồn chính thức: ANSSI, CNIL, Cybermalveillance.gouv.fr và IETF."),
        ("Un programme vérifie chaque fichier : le format, le vrai texte, la langue et le sujet.",
         "Một chương trình kiểm tra từng file: định dạng, chữ thật, ngôn ngữ và chủ đề."),
        (f"J'ai rejeté {len(F['rejected'])} documents, parce qu'ils ne parlaient pas assez du sujet.",
         f"Tôi đã loại {len(F['rejected'])} tài liệu, vì chúng không nói đủ về chủ đề."),
        ("J'ai écrit dix questions de test, avec la bonne réponse et la page exacte. J'ai ajouté une question bonus.",
         "Tôi đã viết mười câu hỏi kiểm thử, có đáp án đúng và số trang chính xác. Tôi thêm một câu hỏi bonus."),
        ("À l'étape suivante, je vais découper les textes et comparer plusieurs méthodes.",
         "Ở bước tiếp theo, tôi sẽ cắt nhỏ văn bản và so sánh nhiều phương pháp."),
    ]
    qa = [
        ("Pourquoi avez-vous des documents en anglais ?",
         "Ce sont des normes officielles d'Internet, les RFC. Elles n'existent pas en français.",
         "Vì sao có tài liệu tiếng Anh? — Đó là chuẩn chính thức của Internet (RFC). Không có bản tiếng Pháp."),
        ("Pourquoi seulement quatre fichiers Word ?",
         "Les sites officiels publient surtout en PDF et en HTML. J'ai trouvé quatre fichiers Word originaux. "
         "Je n'ai pas converti de PDF en Word.",
         "Vì sao chỉ có bốn file Word? — Trang chính thức chủ yếu đăng PDF và HTML. Tôi tìm được bốn file Word gốc, "
         "không chuyển từ PDF sang Word."),
        ("Comment vérifiez-vous vos dix questions ?",
         "Pour chaque question, j'ai copié une phrase du document. Un programme vérifie que cette phrase est à la bonne page.",
         "Kiểm tra mười câu hỏi thế nào? — Mỗi câu có một câu trích từ tài liệu. Chương trình kiểm tra câu đó nằm đúng trang."),
        ("Pourquoi y a-t-il une onzième question ?",
         "La consigne demande dix questions avec une réponse dans les documents. J'ajoute une question bonus "
         "sans réponse. Elle vérifie que l'assistant dit « je ne sais pas ».",
         "Vì sao có câu hỏi thứ mười một? — Đề bài yêu cầu mười câu có đáp án trong tài liệu. Tôi thêm một câu "
         "không có đáp án, để kiểm tra trợ lý biết nói « tôi không biết »."),
        ("Quel modèle de langue allez-vous utiliser ?",
         "J'utilise Ollama avec le modèle Mistral. Ollama est libre et tourne sur mon ordinateur. "
         "C'est l'outil proposé par la consigne.",
         "Bạn sẽ dùng mô hình ngôn ngữ nào? — Tôi dùng Ollama với mô hình Mistral. Ollama là mã nguồn mở và chạy "
         "trên máy của tôi. Đây là công cụ đề bài đề xuất."),
    ]
    L = ["# Aide-mémoire oral — Étape 1",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, a, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {a}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[a, b] for a, b in GLOSSARY], [35, 65], small=True))
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Markdown -> HTML -> PDF, then check
# --------------------------------------------------------------------------- #
def font_css() -> str:
    """DejaVu fonts bundled with matplotlib: French accents AND Vietnamese diacritics."""
    ttf = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    faces = [("DejaVuSans.ttf", "normal", "normal"), ("DejaVuSans-Bold.ttf", "bold", "normal"),
             ("DejaVuSans-Oblique.ttf", "normal", "italic"), ("DejaVuSans-BoldOblique.ttf", "bold", "italic")]
    css = "".join(f"@font-face {{ font-family: 'DejaVu'; src: url('{(ttf / f).as_posix()}'); "
                  f"font-weight: {w}; font-style: {s}; }}\n" for f, w, s in faces)
    return css + f"@font-face {{ font-family: 'DejaVuMono'; src: url('{(ttf / 'DejaVuSansMono.ttf').as_posix()}'); }}\n"


CSS = """
@page { size: a4 portrait; margin: 1.6cm 1.7cm 1.9cm 1.7cm;
        @frame footer { -pdf-frame-content: footer; bottom: 0.7cm; margin-left: 1.7cm; margin-right: 1.7cm; height: 0.6cm; } }
body { font-family: 'DejaVu'; font-size: 9.8pt; line-height: 1.4; color: #1a1a1a; }
h1 { font-size: 17pt; color: #184f95; margin: 0 0 4pt 0; }
h2 { -pdf-keep-with-next: true; font-size: 12.5pt; color: #184f95; margin-top: 10pt; margin-bottom: 4pt;
     border-bottom: 0.6pt solid #b7d3f6; padding-bottom: 2pt; }
p { margin: 0 0 5pt 0; }
p.keep { -pdf-keep-with-next: true; }
li { margin-bottom: 2pt; }
code { font-family: 'DejaVuMono'; font-size: 8.6pt; color: #104281; }
table { border: 0.4pt solid #c9c8c2; margin: 3pt 0 7pt 0; }
th { background-color: #eef4fc; font-weight: bold; padding: 3pt; text-align: left; font-size: 8.8pt; }
td { padding: 3pt; vertical-align: top; font-size: 8.8pt; border-top: 0.3pt solid #e4e3df; }
table.small th, table.small td { font-size: 7.6pt; padding: 2pt 3pt; }
table.mono td { font-family: 'DejaVuMono'; font-size: 6.9pt; line-height: 1.25; padding: 3pt; }
pre { font-family: 'DejaVu'; font-size: 7.8pt; background-color: #f6f5f2; border: 0.3pt solid #e4e3df;
      padding: 4pt; margin: 2pt 0 7pt 0; }
img { width: 16.5cm; }
.vi { color: #1c5cab; font-style: italic; }
#footer { font-size: 7.5pt; color: #52514e; text-align: center; }
"""


def to_pdf(md_text: str, pdf_path: Path, footer: str) -> None:
    import markdown
    from xhtml2pdf import pisa

    body = markdown.markdown(md_text, extensions=["sane_lists"])
    page = (f"<html><head><meta charset='utf-8'><style>{font_css()}{CSS}</style></head><body>"
            f"<div id='footer'>{footer} — <pdf:pagenumber/> / <pdf:pagecount/></div>{body}</body></html>")
    with open(pdf_path, "wb") as f:
        status = pisa.CreatePDF(page, dest=f, encoding="utf-8", path=str(pdf_path.parent / "page.html"))
    if status.err:
        raise RuntimeError(f"xhtml2pdf : {status.err} erreur(s) pour {pdf_path.name}")


def check_pdf(pdf_path: Path, must_contain: list[str], max_pages: int) -> str:
    """Re-open the PDF: are the accents / diacritics really in the text layer?"""
    import pdfplumber

    with pdfplumber.open(pdf_path) as pdf:
        n = len(pdf.pages)
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    missing = [w for w in must_contain if w not in text]
    if missing:
        raise RuntimeError(f"{pdf_path.name} : caractères absents {missing}")
    if "�" in text or "■" in text:
        raise RuntimeError(f"{pdf_path.name} : glyphes non affichables détectés")
    warn = f"  ATTENTION : {n} pages > {max_pages}" if n > max_pages else ""
    return f"{pdf_path.name} : {n} page(s), caractères vérifiés : {' '.join(must_contain)}{warn}"


FR_CHARS = ["Étape", "é", "è", "à", "ç", "«", "»"]
VI_CHARS = ["Bước", "ệ", "ữ", "ạ", "ơ", "ư", "đ", "Đ"]
DOC_KINDS = ("rapport", "vi", "aide", "code")


def etape1_docs(kinds: set[str]) -> list[tuple]:
    """(name, markdown, footer, characters to check, max pages) for the Étape 1 documents."""
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        fig = figure_sources(F["stats"])
        if "rapport" in kinds:
            docs.append((doc_name(1, "rapport"), report_fr(F, fig), "PhishRAG — Rapport de l'Étape 1",
                         FR_CHARS + ["hameçonnage"], 5))
        if "vi" in kinds:
            docs.append((doc_name(1, "vi"), report_vi(F, fig), "PhishRAG — Báo cáo Bước 1 (bản tiếng Việt)",
                         VI_CHARS + ["lừa đảo", "é", "ẩ"], 6))
        if "aide" in kinds:
            docs.append((doc_name(1, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 1",
                         ["Étape", "hameçonnage", "ç", "lừa đảo", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape1
        docs.append((doc_name(1, "code"), code_etape1(), "PhishRAG — Cấu trúc code, Bước 1 (Étape 1)",
                     VI_CHARS + ["é"], 6))
    return docs


# --------------------------------------------------------------------------- #
# docs/MUC_LUC.md: table of contents of docs/, in Vietnamese, rebuilt from the files present
# --------------------------------------------------------------------------- #
ETAPE_VI = {
    1: "Bước 1 — Khung dự án, corpus: chọn chủ đề, tải và kiểm tra 28 tài liệu, viết 10 câu hỏi kiểm thử.",
    2: "Bước 2 — Parsing và làm sạch: mỗi tài liệu thành một file JSON sạch, giữ số trang / mục để trích dẫn.",
    3: "Bước 3 — Cắt đoạn (chunking) và vector hóa: so sánh 3 cách cắt × 3 kích thước × 2 model bằng hit@K "
       "trên 21 câu hỏi (lần 1: 3 model, 10 câu hỏi).",
    4: "Bước 4 — Cơ sở dữ liệu vector (Chroma, so sánh với numpy / FAISS) và API REST (FastAPI: POST /index, "
       "GET /stats, POST /search); sửa lỗi parsing của guide d'hygiène ANSSI.",
    5: "Bước 5 — RAG: câu hỏi → 5 đoạn → prompt → LLM cục bộ (Ollama) → câu trả lời có nguồn; route POST /ask; "
       "vòng 1: mistral / llama3.2:3b × 2 cách cắt theo 4 tiêu chí; kiểm tra cuối bằng questions_test.md; "
       "vòng 2: ngữ cảnh mở rộng, prompt v2, qwen3.5:4b / gemma4:e4b → chọn gemma4:e4b.",
    6: "Bước 6 — Giao diện chat (Streamlit, so sánh với Gradio / HTML-JS): chỉ gọi API (GET /stats, POST /ask), "
       "câu trả lời có [n], mỗi nguồn một hộp (file, trang, nhà xuất bản), thông báo lỗi rõ; trang Exploration "
       "để trống cho bước 7.",
    7: "Bước 7 — Dataviz và chế độ phân tích: trang Exploration (4 phần: corpus, vector 2D, đánh giá, một câu hỏi), "
       "biểu đồ Altair (so sánh với Plotly / Matplotlib), 3 route GET /analyse; API chạy không cần Internet "
       "(sửa việc gọi Hugging Face).",
    "7b": "Bước phụ 7b (trước bước 8) — Viết lại câu hỏi (reformulation) bằng chính gemma4:e4b: tách « recherche » "
          "(sửa lỗi chính tả) và « consigne » (liste, tableau…); công tắc trong POST /ask và giao diện, mặc định TẮT; "
          "chẩn đoán, đo hit@K trên câu hỏi sạch và câu hỏi nhiễu, so sánh nhanh với model 1B.",
    8: "Bước 8 — Hoàn thiện: chạy 22 câu hỏi trên toàn chuỗi qua API (đúng? nguồn đúng?), test cuối bằng "
       "questions_test.md (lần 2 và lần cuối), test đầu-cuối thật, README đầy đủ (cài đặt, demo, lý do các lựa chọn), "
       "không dùng Ragas (có lý do).",
}
FILE_VI = {
    "1_": "báo cáo cho giảng viên (tiếng Pháp B1)",
    "2_": "cùng nội dung, bản tiếng Việt cho tác giả",
    "3_": "aide-mémoire: câu nói khi thuyết trình (Pháp + Việt), câu hỏi có thể gặp, bảng thuật ngữ",
    "4_": "cấu trúc code (tiếng Việt): luồng dữ liệu, file, class, cách chạy, lựa chọn",
}
FIGURE_VI = {
    "repartition_sources.png": "biểu đồ: số tài liệu hợp lệ theo nguồn",
    "code_etape1_flux.png": "sơ đồ luồng dữ liệu của code bước 1",
    "code_etape2_flux.png": "sơ đồ luồng dữ liệu của code bước 2",
    "code_etape3_flux.png": "sơ đồ luồng dữ liệu của code bước 3",
    "hit_k_configurations.png": "biểu đồ: hit@1 / hit@3 / hit@5 của 18 cấu hình, lần so sánh 2 (cách cắt × kích thước × model)",
    "code_etape4_flux.png": "sơ đồ luồng dữ liệu của code bước 4",
    "architecture_etape4.png": "sơ đồ kiến trúc bước 4: đường index và đường tìm kiếm",
    "code_etape5_flux.png": "sơ đồ luồng dữ liệu của code bước 5",
    "comparaison_llm.png": "biểu đồ: câu trả lời đúng + có nguồn, và thời gian mỗi câu, của 4 tổ hợp LLM × cách cắt",
    "comparaison_tour2.png": "biểu đồ vòng 2: câu đúng + có nguồn của 5 tổ hợp (prompt v2, ngữ cảnh mở rộng, model mới)",
    "architecture_etape6.png": "sơ đồ bước 6: trình duyệt → Streamlit → API (HTTP) → Chroma + Ollama",
    "code_etape6_flux.png": "sơ đồ luồng dữ liệu của code bước 6",
    "interface_q10.png": "ảnh chụp giao diện (Edge): câu Q10, câu trả lời có [n], nguồn [1] đang mở",
    "interface_q11.png": "ảnh chụp: câu Q11 (ngoài corpus), giao diện báo « Pas de réponse dans le corpus »",
    "interface_attente.png": "ảnh chụp: trạng thái « Réponse en cours… » có đồng hồ",
    "interface_erreur_api.png": "ảnh chụp: thông báo lỗi khi API chưa chạy",
    "interface_erreur_llm.png": "ảnh chụp: thông báo lỗi khi server LLM không trả lời",
    "interface_exploration.png": "ảnh chụp: trang Exploration, giữ chỗ cho bước 7",
    "rapport_q10.png": "ảnh Q10 đã cắt gọn, dùng trong báo cáo",
    "rapport_q11.png": "ảnh Q11 đã cắt gọn, dùng trong báo cáo",
    "rapport_erreurs.png": "hai thông báo lỗi (API tắt, LLM tắt), dùng trong báo cáo",
    "code_etape7_flux.png": "sơ đồ luồng dữ liệu của code bước 7",
    "exploration_corpus.png": "ảnh chụp phần Corpus (toàn trang): chỉ số, nhà xuất bản, định dạng, độ dài, từ khóa",
    "exploration_vecteurs.png": "ảnh chụp phần Vecteurs (2D): đám mây điểm ACP, màu theo ngôn ngữ",
    "exploration_evaluation.png": "ảnh chụp phần Évaluation: hit@K bước 3, LLM bước 5",
    "exploration_question.png": "ảnh chụp phần Une question: độ tương đồng các đoạn, đoạn được trích",
    "rapport_editeurs.png": "cắt gọn: số đoạn theo nhà xuất bản (màu = ngôn ngữ)",
    "rapport_formats.png": "cắt gọn: tài liệu và đoạn theo định dạng",
    "rapport_tailles.png": "cắt gọn: biểu đồ phân bố độ dài đoạn",
    "rapport_mots_cles.png": "cắt gọn: bản đồ nhiệt từ khóa × tài liệu (trên 1 000 từ)",
    "rapport_vecteurs.png": "cắt gọn: đám mây điểm ACP",
    "rapport_evaluation.png": "cắt gọn: hai biểu đồ đánh giá",
    "rapport_question.png": "cắt gọn: phân tích câu hỏi Q15",
    "reformulation_hit_k.png": "biểu đồ: hit@1 / hit@5 có và không có reformulation, câu sạch và câu nhiễu",
    "code_etape7b_flux.png": "sơ đồ luồng dữ liệu của code bước 7b",
    "test_final_5_8.png": "biểu đồ: test cuối (câu hỏi của tác giả) ở bước 5 (llama3.2:3b) và bước 8 (gemma4:e4b)",
    "code_etape8_flux.png": "sơ đồ luồng dữ liệu của code bước 8",
}


def write_muc_luc() -> Path:
    L = ["# Mục lục thư mục docs/ (PhishRAG)",
         "*File này được sinh tự động bởi `scripts/build_report.py` từ các file có thật trong `docs/`.*\n",
         "## Chung",
         "- `00_consignes/` — các PDF của giảng viên (fiche các bước, fiche ví dụ, fiche giải thích).",
         "- `CHOIX.md` — nhật ký các lựa chọn kỹ thuật (tiếng Pháp), mỗi bước một mục « ## Étape N ».",
         "- `archive/` — các phiên bản cũ.", "- `MUC_LUC.md` — file mục lục này.", ""]
    for n in ETAPE_VI:   # written in reading order (1 ... 7, 7b, 8)
        folder = etape_dir(n)
        if not folder.exists():
            continue
        title = "Étape 7b (complémentaire)" if n == "7b" else f"Étape {n}"
        L += [f"## {title} — `etape{n}/`", ETAPE_VI[n], ""]
        for f in sorted(folder.glob("*.pdf")):
            L.append(f"- `{f.name}` — {FILE_VI.get(f.name[:2], '')}")
        mds = sorted(folder.glob("*.md"))
        if mds:
            L.append(f"- `*.md` ({len(mds)} file) — mã nguồn Markdown của từng PDF, cùng tên")
        for f in sorted(fig_dir(n).glob("*.png")) if fig_dir(n).exists() else []:
            L.append(f"- `figures/{f.name}` — {FIGURE_VI.get(f.name, 'hình của bước này')}")
        L.append("")
    out = DOCS / "MUC_LUC.md"
    out.write_text("\n".join(L), encoding="utf-8")
    return out


def main() -> int:
    """Build the PDF documents of docs/ (all steps by default).

    python scripts/build_report.py                       # every document of every step
    python scripts/build_report.py --etape 2             # the 4 documents of Étape 2
    python scripts/build_report.py --etape 1 --doc code  # only docs/etape1/4_code_etape1_vi.pdf
    Documents per step: rapport (FR), vi (Vietnamese version), aide (oral aide-mémoire),
    code (code structure, in Vietnamese). Files go to docs/etapeN/ (see DOC_FILES).
    """
    import argparse

    parser = argparse.ArgumentParser(description=main.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--etape", nargs="*", default=[str(n) for n in ETAPE_VI],
                        help="étapes : 1 à 8, ou 7b (reformulation, étape complémentaire) ; défaut : toutes")
    parser.add_argument("--doc", nargs="*", choices=DOC_KINDS, default=list(DOC_KINDS), help="documents")
    args = parser.parse_args()
    kinds = set(args.doc)
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # report_*.py modules live next to this file

    docs = []
    for etape in (int(e) if str(e).isdigit() else e for e in args.etape):
        if etape == "7b":   # extra step before Étape 8: reformulation of the question (docs/etape7b/)
            from report_etape7b import etape7b_docs
            docs += etape7b_docs(kinds)
        elif etape == 1:
            docs += etape1_docs(kinds)
        elif etape == 2:
            from report_etape2 import etape2_docs
            docs += etape2_docs(kinds)
        elif etape == 3:
            from report_etape3 import etape3_docs
            docs += etape3_docs(kinds)
        elif etape == 4:
            from report_etape4 import etape4_docs
            docs += etape4_docs(kinds)
        elif etape == 5:
            from report_etape5 import etape5_docs
            docs += etape5_docs(kinds)
        elif etape == 6:
            from report_etape6 import etape6_docs
            docs += etape6_docs(kinds)
        elif etape == 7:
            from report_etape7 import etape7_docs
            docs += etape7_docs(kinds)
        elif etape == 8:
            from report_etape8 import etape8_docs
            docs += etape8_docs(kinds)
        else:
            print(f"Étape {etape} : pas encore de documents")
    for name, md_text, footer, chars, max_pages in docs:
        (DOCS / name).parent.mkdir(parents=True, exist_ok=True)
        (DOCS / f"{name}.md").write_text(md_text, encoding="utf-8")
        to_pdf(md_text, DOCS / f"{name}.pdf", footer)
        print(check_pdf(DOCS / f"{name}.pdf", chars, max_pages))
    print(f"Mục lục : {write_muc_luc().relative_to(DOCS.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

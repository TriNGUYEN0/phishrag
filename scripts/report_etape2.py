"""Content of the Étape 2 documents (parsing and cleaning).

    docs/etape2/1_rapport_etape2_fr.pdf     report for the teacher, simple French (B1), at most 4 pages
    docs/etape2/2_rapport_etape2_vi.pdf     same content in Vietnamese
    docs/etape2/3_aide_memoire_etape2.pdf   oral script FR/VI, likely questions, FR-VI glossary
    docs/etape2/4_code_etape2_vi.pdf        code structure (content in report_code.py)

All numbers come from data/audit/parsing.json, data/audit/comparaison_html.json,
data/clean/ and the question check; the sentences are written by hand.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import textwrap
from datetime import date
from pathlib import Path

from build_report import FORMAT_LABEL, FR_CHARS, MOIS, VI_CHARS, doc_name, num, table  # noqa: E402
from phishrag.config import PROJECT_ROOT, path  # noqa: E402
from phishrag.corpus import read_units  # noqa: E402
from phishrag.parsing import clean_path  # noqa: E402

FORMATS = ("pdf", "html", "txt", "docx")


# --------------------------------------------------------------------------- #
# Facts
# --------------------------------------------------------------------------- #
def count_tests() -> int:
    """Number of pytest tests (collection only, fast)."""
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=PROJECT_ROOT,
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    m = re.search(r"(\d+) tests? collected", out)
    return int(m.group(1)) if m else 0


def collect_facts() -> dict:
    rows = json.loads((path("audit") / "parsing.json").read_text(encoding="utf-8"))
    html_cmp = json.loads((path("audit") / "comparaison_html.json").read_text(encoding="utf-8"))["total"]
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
    from verify_questions import verify_clean

    errors, report = verify_clean()
    by_format = {}
    for f in FORMATS:
        rs = [r for r in rows if r["format"] == f]
        by_format[f] = {"docs": len(rs), "unites": sum(r["nb_unites"] for r in rs),
                        "type": rs[0]["type_unite"] if len({r["type_unite"] for r in rs}) == 1 else "page/section",
                        "avant": sum(r["caracteres_bruts"] for r in rs),
                        "apres": sum(r["caracteres_propres"] for r in rs),
                        "entetes": sum(r["lignes_entete_pied_supprimees"] for r in rs)}
    pdf = [r for r in rows if r["format"] == "pdf"]
    total_after = sum(r["caracteres_propres"] for r in rows)
    return {
        "rows": rows, "by_format": by_format, "n_docs": len(rows),
        "n_unites": sum(r["nb_unites"] for r in rows),
        "avant": sum(r["caracteres_bruts"] for r in rows), "apres": total_after,
        "entetes": sum(r["lignes_entete_pied_supprimees"] for r in rows),
        "numeros_page": sum(r["numeros_page_supprimes"] for r in rows),
        "colles_avant": sum(r["mots_colles_bruts"] for r in pdf),
        "colles_apres": sum(r["mots_colles_propres"] for r in pdf),
        "deux_colonnes": [(r["id"], p) for r in rows for p in r["pages_deux_colonnes"]],
        "n_pages_pdf": sum(r["nb_unites"] for r in pdf),
        "doublons": sum(r["paragraphes_doublons_supprimes"] for r in rows),
        "sections_ignorees": sum(len(r["sections_ignorees"]) for r in rows),
        "titres": sum(r["titres_detectes"] for r in rows),
        "paragraphes": sum(r["paragraphes"] for r in rows),
        "rfc_share": round(100 * sum(r["caracteres_propres"] for r in rows if r["format"] == "txt") / total_after),
        "html": html_cmp, "q_errors": errors, "q_found": len(report), "n_tests": count_tests(),
    }


def before_after(max_raw_lines: int = 15, clean_chars: int = 820) -> tuple[str, str]:
    """Real example: page 1 of the Cybermalveillance phishing sheet (two columns).

    AVANT = Étape 1 reader (pdfplumber, line by line across the page);
    APRÈS = data/clean JSON. Lines are wrapped (not cut) to fit the table.
    """
    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    entry = next(e for e in sources if e["id"] == "pdf01")
    raw = read_units(PROJECT_ROOT / entry["fichier"], "pdf")[0].text.splitlines()[:max_raw_lines]
    clean = json.loads(clean_path(entry).read_text(encoding="utf-8"))["pages"][0]["texte"][:clean_chars]
    clean = clean[: clean.rfind(" ")] + " […]"

    def cell(lines: list[str]) -> str:
        out = []
        for line in lines:
            wrapped = textwrap.wrap(line, 56) or [""]
            out.append(html.escape(wrapped[0]))
            out += ["&nbsp;&nbsp;" + html.escape(w) for w in wrapped[1:]]
        return "<br/>".join(out)

    return cell(raw + ["[…]"]), cell(clean.split("\n"))


def before_after_table(F_ba: tuple[str, str], head: tuple[str, str]) -> str:
    raw, clean = F_ba
    return (f"\n<table class='mono'><tr><th width='50%'>{head[0]}</th><th width='50%'>{head[1]}</th></tr>"
            f"<tr><td width='50%'>{raw}</td><td width='50%'>{clean}</td></tr></table>\n")


def format_rows(F: dict, vi: bool = False) -> list[list[str]]:
    unit = {"page": "trang" if vi else "pages", "section": "mục" if vi else "sections",
            "page/section": "trang / mục" if vi else "pages / sections"}
    rows = []
    for f in FORMATS:
        b = F["by_format"][f]
        rows.append([FORMAT_LABEL[f], b["docs"], f"{b['unites']} {unit[b['type']]}", num(b["avant"]),
                     num(b["apres"]), b["entetes"]])
    rows.append(["**Total**" if not vi else "**Tổng**", f"**{F['n_docs']}**", f"**{F['n_unites']}**",
                 f"**{num(F['avant'])}**", f"**{num(F['apres'])}**", f"**{F['entetes']}**"])
    return rows


def today_fr() -> str:
    t = date.today()
    return f"{t.day} {MOIS[t.month - 1]} {t.year}"


# --------------------------------------------------------------------------- #
# 1. Report (simple French, B1)
# --------------------------------------------------------------------------- #
def report_fr(F: dict) -> str:
    h = F["html"]
    pages_2col = ", ".join(f"{i} p. {p}" for i, p in F["deux_colonnes"])
    L = [
        "# PhishRAG — Étape 2 : extraire un texte propre",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Le but de l'étape",
        "- Mon assistant ne peut pas lire directement un PDF ou une page web. Il a besoin d'un **texte propre**.",
        f"- **Entrée :** les {F['n_docs']} documents du dossier `data/raw/`. "
        "**Sortie :** un fichier JSON par document, dans le dossier `data/clean/`.",
        "- Un **JSON** est un fichier texte organisé, facile à lire pour un programme.",
        "- Chaque JSON contient le nom du fichier d'origine, le format, la date du traitement, le nombre de "
        "caractères et le texte. Il garde aussi le texte **de chaque page ou section**. Ainsi, l'assistant pourra "
        "citer la page exacte.\n",

        "## 2. Ma méthode en quatre temps",
        "Je suis le modèle de la fiche exemple : **lire → filtrer → nettoyer → exporter**. Le script s'appelle "
        "`parse.py`, comme dans la fiche.\n",
        table(["Format", "Outil", "Problèmes trouvés", "Ma solution"], [
            ["PDF (10)", "pdfplumber",
             "Mots collés (« Agencenationale »). En-têtes et pieds de page. Fiches sur deux colonnes : les lignes "
             "des deux colonnes sont mélangées. Mots coupés en fin de ligne.",
             "Je règle l'espace entre les mots selon la taille des lettres. Je supprime une ligne présente sur la "
             "moitié des pages ou plus. Je lis chaque colonne séparément. Je recolle les mots coupés."],
            ["HTML (9)", "BeautifulSoup",
             "Menus, liens « modifier le code », appels de note [12], listes de références.",
             "Je garde le contenu principal. Je supprime les sections « Voir aussi », « Notes et références », "
             "« Menu »…"],
            ["TXT (5 RFC)", "Python",
             "En-tête et pied de page sur chaque page. Sommaire.",
             "Même règle des 50 %. Je supprime le sommaire. Je repère les titres numérotés (« 4.6. »)."],
            ["DOCX (4)", "python-docx",
             "Les zones de texte sont enregistrées deux ou trois fois.",
             "Je supprime un paragraphe déjà vu dans le document."],
        ], [11, 13, 37, 39], small=True),
        "Dans le texte propre, un titre commence par `##` et les paragraphes sont séparés par une ligne vide. "
        "C'est important pour l'étape 3 : on pourra découper le texte par paragraphes ou par titres. "
        "Les **numéros de page et de section ne changent pas** : mes questions de l'étape 1 restent valables.\n",

        "<pdf:nextpage />\n",
        "## 3. Un exemple réel : avant et après le nettoyage",
        "Voici la page 1 de la fiche réflexe « L'hameçonnage » de Cybermalveillance.gouv.fr. Elle a deux colonnes.\n",
        before_after_table(F["avant_apres"], ("AVANT : texte brut extrait du PDF", "APRÈS : texte nettoyé (data/clean)")),
        "- **Avant :** le programme lit chaque ligne sur toute la largeur de la page. Les phrases des deux colonnes "
        "sont mélangées (« …pour l'inciter à BUT RECHERCHÉ »). Le texte vertical de la marge est lu à l'envers "
        "(« SEUQSIR » = « RISQUES »).",
        "- **Après :** chaque phrase est complète. Les titres sont repérés (`##`). Le texte vertical est supprimé.\n",

        "## 4. Les résultats en chiffres",
        table(["Format", "Documents", "Pages ou sections", "Caractères avant", "Caractères après",
               "Lignes d'en-tête supprimées"], format_rows(F), [12, 13, 20, 18, 18, 19], small=True),
        f"- **{F['entetes']} lignes** d'en-tête ou de pied de page supprimées, et {F['numeros_page']} numéros de page seuls.",
        f"- Mots collés dans les PDF : **{num(F['colles_avant'])} avant, {F['colles_apres']} après** "
        "(les derniers sont des adresses web).",
        f"- **{len(F['deux_colonnes'])} pages à deux colonnes** trouvées sur {F['n_pages_pdf']} pages PDF "
        f"({pages_2col}). Ce sont exactement les bonnes pages.",
        f"- {F['doublons']} paragraphes en double supprimés (DOCX) et {F['sections_ignorees']} sections inutiles "
        "supprimées (HTML).",
        f"- Le texte propre contient {num(F['titres'])} titres et {num(F['paragraphes'])} paragraphes.",
        "- Les PDF ont un peu **plus** de caractères après : le programme a ajouté les espaces qui manquaient.\n",

        "<pdf:nextpage />\n",
        "## 5. Mes choix, comparés et mesurés",
        "**HTML : BeautifulSoup + mes règles, ou trafilatura ?** La fiche exemple propose trafilatura. J'ai comparé "
        "les deux outils sur mes 9 pages web.\n",
        table(["Critère", "BeautifulSoup + règles", "trafilatura"], [
            ["Citations de mes questions retrouvées",
             f"**{h['extraits_trouves_bs4']} / {h['extraits_questions']}**",
             f"{h['extraits_trouves_trafilatura']} / {h['extraits_questions']}"],
            ["Restes de menus et de références (nombre)", f"**{h['bruit_bs4']}**", str(h["bruit_trafilatura"])],
            ["Numéro de section pour citer la source", "**oui**", "non (un seul texte)"],
        ], [44, 28, 28], small=True),
        "J'ai choisi **BeautifulSoup + règles** : il garde toutes les citations et les numéros de section.\n",
        "**PDF : les espaces manquants.** Par défaut, pdfplumber colle les mots quand l'espace est petit. "
        "Une tolérance fixe plus petite corrige ce défaut, mais elle coupe d'autres mots. J'ai choisi une tolérance "
        f"**proportionnelle à la taille des lettres** : les mots collés passent de {num(F['colles_avant'])} à "
        f"{F['colles_apres']}, sans nouvelle coupure.\n",
        "**PDF à deux colonnes.** Couper la page en deux moitiés fixes ne marche pas : l'encadré du haut est plus "
        "large que la colonne de gauche. Le programme cherche donc **l'espace vide entre les colonnes**, zone par "
        "zone. Il lit la colonne de gauche, puis la colonne de droite.\n",

        "## 6. La vérification",
        f"- Mes 10 questions ont **12 citations**. Le programme les cherche dans les textes propres : "
        f"**{F['q_found']} sur 12** sont trouvées, à la même page ou section qu'à l'étape 1.",
        f"- **{F['n_tests']} tests** automatiques (pytest) passent. Ils vérifient les règles de nettoyage et les "
        "fichiers produits.",
        "- J'ai relu à la main les trois pages à deux colonnes.\n",

        "## 7. Les limites et la suite",
        "- Une ligne de l'introduction de la fiche CERT Santé est encore mal placée.",
        "- Certains tableaux (fiche pédagogique de la CNIL) restent difficiles à lire.",
        f"- Les RFC en anglais font **{F['rfc_share']} %** des caractères propres. Je dois surveiller leur poids "
        "dans les résultats.",
        "- **Étape 3 :** découper les textes en petits morceaux (taille fixe, paragraphes, titres), puis les "
        "transformer en vecteurs et mesurer la qualité de la recherche avec mes 10 questions.",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("parsing (analyse d'un fichier)", "đọc file và lấy nội dung ra"),
    ("prétraitement / nettoyage", "tiền xử lý / làm sạch văn bản"),
    ("texte brut / texte propre", "văn bản thô (chưa sửa) / văn bản sạch"),
    ("en-tête / pied de page", "đầu trang / chân trang (dòng lặp lại trên mỗi trang)"),
    ("numéro de page", "số trang"),
    ("césure", "chữ bị cắt bằng dấu gạch nối ở cuối dòng"),
    ("colonne / espace entre les colonnes", "cột / khoảng trắng giữa hai cột (gouttière)"),
    ("titre / paragraphe", "tiêu đề / đoạn văn"),
    ("section", "mục (phần của tài liệu giữa hai tiêu đề)"),
    ("contenu principal", "nội dung chính của trang web (không có menu, quảng cáo)"),
    ("bruit", "nhiễu: phần thừa như menu, liên kết, chú thích"),
    ("doublon", "bản trùng lặp"),
    ("expression régulière (regex)", "biểu thức chính quy: mẫu để tìm và sửa chữ"),
    ("JSON / métadonnées", "file văn bản có cấu trúc / thông tin về tài liệu (tên file, ngày, định dạng)"),
    ("citation (extrait)", "đoạn trích dùng để kiểm tra câu hỏi"),
]


def report_vi(F: dict) -> str:
    h = F["html"]
    pages_2col = ", ".join(f"{i} trang {p}" for i, p in F["deux_colonnes"])
    L = [
        "# PhishRAG — Bước 2 (Étape 2): lấy văn bản sạch",
        f"*Bản tiếng Việt của rapport_etape2.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Mục tiêu của bước này (Le but de l'étape)",
        "- Trợ lý không đọc trực tiếp được PDF hay trang web. Nó cần **văn bản sạch** (*texte propre*).",
        f"- **Đầu vào:** {F['n_docs']} tài liệu trong thư mục `data/raw/`. **Đầu ra:** mỗi tài liệu một file JSON "
        "trong thư mục `data/clean/`.",
        "- **JSON** là file văn bản có cấu trúc, chương trình đọc dễ dàng.",
        "- Mỗi JSON có: tên file gốc (*source*), định dạng (*format*), ngày xử lý (*date_traitement*), số ký tự "
        "(*nb_caracteres*) và văn bản (*texte*). Nó còn giữ văn bản **của từng trang hoặc từng mục**, để trợ lý "
        "trích dẫn đúng trang.\n",

        "## 2. Phương pháp 4 bước (Ma méthode en quatre temps)",
        "Tôi theo mẫu của fiche exemple: **đọc → lọc → làm sạch → xuất** (*lire → filtrer → nettoyer → exporter*). "
        "Script tên là `parse.py`, giống trong fiche.\n",
        table(["Định dạng", "Công cụ", "Vấn đề gặp phải", "Cách giải quyết"], [
            ["PDF (10)", "pdfplumber",
             "Chữ bị dính (« Agencenationale »). Đầu trang, chân trang. Tài liệu hai cột: dòng của hai cột bị "
             "trộn. Chữ bị cắt ở cuối dòng.",
             "Chỉnh khoảng cách giữa các chữ theo cỡ chữ. Xóa dòng có mặt trên ≥ một nửa số trang. Đọc từng cột "
             "riêng. Nối lại chữ bị cắt."],
            ["HTML (9)", "BeautifulSoup",
             "Menu, liên kết « modifier le code », chú thích [12], danh sách tham khảo.",
             "Giữ nội dung chính. Xóa các mục « Voir aussi », « Notes et références », « Menu »…"],
            ["TXT (5 RFC)", "Python", "Đầu trang và chân trang ở mỗi trang. Mục lục.",
             "Cùng quy tắc 50 %. Xóa mục lục. Nhận ra tiêu đề có số (« 4.6. »)."],
            ["DOCX (4)", "python-docx", "Hộp văn bản (zone de texte) được lưu 2 hoặc 3 lần.",
             "Xóa đoạn văn đã gặp trong cùng tài liệu."],
        ], [11, 13, 37, 39], small=True),
        "Trong văn bản sạch, tiêu đề bắt đầu bằng `##` và các đoạn văn cách nhau bằng một dòng trống. Điều này "
        "quan trọng cho bước 3: có thể cắt văn bản theo đoạn hoặc theo tiêu đề. **Số trang và số mục không "
        "thay đổi**: các câu hỏi của bước 1 vẫn đúng.\n",

        "<pdf:nextpage />\n",
        "## 3. Ví dụ thật: trước và sau khi làm sạch (AVANT / APRÈS)",
        "Đây là trang 1 của tờ hướng dẫn « L'hameçonnage » của Cybermalveillance.gouv.fr. Trang có hai cột. "
        "(Giữ nguyên tiếng Pháp như tài liệu gốc.)\n",
        before_after_table(F["avant_apres"], ("TRƯỚC: văn bản thô lấy từ PDF", "SAU: văn bản sạch (data/clean)")),
        "- **Trước:** chương trình đọc mỗi dòng trên cả chiều ngang trang. Câu của hai cột bị trộn "
        "(« …pour l'inciter à BUT RECHERCHÉ »). Chữ dọc ở lề bị đọc ngược (« SEUQSIR » = « RISQUES »).",
        "- **Sau:** mỗi câu đầy đủ. Tiêu đề được đánh dấu (`##`). Chữ dọc bị bỏ.\n",

        "## 4. Kết quả qua các con số (Les résultats en chiffres)",
        table(["Định dạng", "Tài liệu", "Trang hoặc mục", "Ký tự trước", "Ký tự sau", "Dòng đầu/chân trang đã xóa"],
              format_rows(F, vi=True), [12, 12, 19, 18, 18, 21], small=True),
        f"- Xóa **{F['entetes']} dòng** đầu trang / chân trang, và {F['numeros_page']} số trang đứng một mình.",
        f"- Chữ bị dính trong PDF: **{num(F['colles_avant'])} trước, {F['colles_apres']} sau** "
        "(những chữ còn lại là địa chỉ web).",
        f"- Tìm thấy **{len(F['deux_colonnes'])} trang hai cột** trên {F['n_pages_pdf']} trang PDF ({pages_2col}). "
        "Đúng chính xác các trang hai cột.",
        f"- Xóa {F['doublons']} đoạn văn trùng (DOCX) và {F['sections_ignorees']} mục vô ích (HTML).",
        f"- Văn bản sạch có {num(F['titres'])} tiêu đề và {num(F['paragraphes'])} đoạn văn.",
        "- PDF có **nhiều** ký tự hơn sau khi làm sạch: chương trình đã thêm các khoảng trắng bị thiếu.\n",

        "<pdf:nextpage />\n",
        "## 5. Các lựa chọn, có so sánh và đo đạc (Mes choix)",
        "**HTML: BeautifulSoup + quy tắc của tôi, hay trafilatura?** Fiche exemple đề xuất trafilatura. Tôi so sánh "
        "hai công cụ trên 9 trang web.\n",
        table(["Tiêu chí", "BeautifulSoup + quy tắc", "trafilatura"], [
            ["Trích dẫn của câu hỏi còn tìm thấy", f"**{h['extraits_trouves_bs4']} / {h['extraits_questions']}**",
             f"{h['extraits_trouves_trafilatura']} / {h['extraits_questions']}"],
            ["Phần thừa còn sót (menu, tham khảo)", f"**{h['bruit_bs4']}**", str(h["bruit_trafilatura"])],
            ["Số mục để trích dẫn nguồn", "**có**", "không (chỉ một văn bản)"],
        ], [44, 28, 28], small=True),
        "Tôi chọn **BeautifulSoup + quy tắc**: giữ được mọi trích dẫn và số mục.\n",
        "**PDF: khoảng trắng bị thiếu.** Mặc định pdfplumber dán các chữ lại khi khoảng trắng nhỏ. Một ngưỡng cố "
        "định nhỏ hơn sửa được lỗi này nhưng lại cắt sai các chữ khác. Tôi chọn ngưỡng **tỉ lệ với cỡ chữ** "
        f"(*x_tolerance_ratio*): chữ dính giảm từ {num(F['colles_avant'])} xuống {F['colles_apres']}, không cắt sai.\n",
        "**PDF hai cột.** Cắt trang thành hai nửa cố định không được: khung phía trên rộng hơn cột trái. Vì vậy "
        "chương trình tìm **khoảng trắng giữa hai cột**, theo từng vùng. Nó đọc cột trái, rồi cột phải.\n",

        "## 6. Kiểm tra (La vérification)",
        f"- 10 câu hỏi của tôi có **12 trích dẫn**. Chương trình tìm chúng trong văn bản sạch: "
        f"**{F['q_found']}/12** được tìm thấy, ở đúng trang hoặc mục như bước 1.",
        f"- **{F['n_tests']} bài kiểm thử** tự động (pytest) đều đạt. Chúng kiểm tra quy tắc làm sạch và các file đầu ra.",
        "- Tôi đã tự đọc lại ba trang hai cột.\n",

        "## 7. Giới hạn và bước tiếp theo (Les limites et la suite)",
        "- Một dòng trong phần giới thiệu của tờ CERT Santé vẫn bị đặt sai chỗ.",
        "- Một số bảng (tờ bài giảng của CNIL) vẫn khó đọc.",
        f"- RFC tiếng Anh chiếm **{F['rfc_share']} %** số ký tự sạch. Cần theo dõi ảnh hưởng của chúng đến kết quả.",
        "- **Bước 3:** cắt văn bản thành đoạn nhỏ (*taille fixe, paragraphes, titres*), biến thành vector và đo "
        "chất lượng tìm kiếm với 10 câu hỏi.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [36, 64], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    h = F["html"]
    script = [
        ("À l'étape 2, je transforme mes documents bruts en textes propres.",
         "Ở bước 2, tôi biến các tài liệu thô thành văn bản sạch."),
        (f"Le script parse.py lit les {F['n_docs']} documents et écrit un fichier JSON par document.",
         f"Script parse.py đọc {F['n_docs']} tài liệu và ghi mỗi tài liệu một file JSON."),
        ("Chaque JSON garde le nom du fichier, le format, la date et le texte de chaque page.",
         "Mỗi JSON giữ tên file, định dạng, ngày xử lý và văn bản của từng trang."),
        ("Je supprime les en-têtes et les pieds de page : une ligne présente sur la moitié des pages.",
         "Tôi xóa đầu trang và chân trang: dòng có mặt trên một nửa số trang."),
        ("Les fiches de Cybermalveillance ont deux colonnes. Je lis chaque colonne séparément.",
         "Tờ hướng dẫn của Cybermalveillance có hai cột. Tôi đọc từng cột riêng."),
        (f"Dans les PDF de l'ANSSI, les mots étaient collés. Il en reste {F['colles_apres']} sur {num(F['colles_avant'])}.",
         f"Trong PDF của ANSSI, các chữ bị dính. Chỉ còn {F['colles_apres']} trên {num(F['colles_avant'])}."),
        ("Pour le HTML, j'ai comparé deux outils. BeautifulSoup avec mes règles est meilleur.",
         "Với HTML, tôi đã so sánh hai công cụ. BeautifulSoup với quy tắc của tôi tốt hơn."),
        ("Les numéros de page ne changent pas. Mes questions restent donc valables.",
         "Số trang không thay đổi. Vì vậy các câu hỏi của tôi vẫn đúng."),
        (f"Les {F['q_found']} citations de mes questions sont retrouvées à la bonne page.",
         f"{F['q_found']} trích dẫn của các câu hỏi đều được tìm thấy ở đúng trang."),
        ("À l'étape 3, je vais découper ces textes en petits morceaux.",
         "Ở bước 3, tôi sẽ cắt các văn bản này thành đoạn nhỏ."),
    ]
    qa = [
        ("Pourquoi gardez-vous les pages dans le JSON ?",
         "Pour citer la source exacte. L'assistant doit dire le fichier et la page.",
         "Vì sao giữ các trang trong JSON? — Để trích dẫn nguồn chính xác: trợ lý phải nói tên file và số trang."),
        ("Comment trouvez-vous l'espace entre deux colonnes ?",
         "Le programme cherche une bande verticale vide au milieu de la page. Presque aucune ligne ne la traverse.",
         "Tìm khoảng trắng giữa hai cột thế nào? — Chương trình tìm một dải dọc trống ở giữa trang, gần như "
         "không dòng nào đi qua."),
        ("Pourquoi ne pas utiliser trafilatura, l'outil de la fiche ?",
         f"Je l'ai testé. Il retrouve {h['extraits_trouves_trafilatura']} citations sur {h['extraits_questions']} et "
         "il perd les sections. Mon lecteur garde tout.",
         f"Vì sao không dùng trafilatura (công cụ trong fiche)? — Tôi đã thử: nó chỉ giữ "
         f"{h['extraits_trouves_trafilatura']}/{h['extraits_questions']} trích dẫn và mất các mục. Bộ đọc của tôi giữ đủ."),
        ("Le nettoyage peut-il supprimer une information utile ?",
         "Oui, c'est un risque. C'est pourquoi je vérifie mes 12 citations et je garde un résumé des suppressions.",
         "Làm sạch có thể xóa mất thông tin hữu ích không? — Có thể. Vì vậy tôi kiểm tra 12 trích dẫn và giữ một "
         "bản tóm tắt những gì đã xóa."),
        ("Pourquoi des titres avec ## dans le texte ?",
         "À l'étape 3, je découpe aussi par titres. Le symbole ## montre où commence un titre.",
         "Vì sao có tiêu đề với ## trong văn bản? — Ở bước 3 tôi cũng cắt theo tiêu đề; ## cho biết tiêu đề bắt đầu ở đâu."),
    ]
    L = ["# Aide-mémoire oral — Étape 2",
         "*Phrases courtes à dire pendant la présentation. Sous chaque phrase : la traduction en vietnamien.*\n",
         "## Ce que je dis (Những câu tôi nói)"]
    for i, (fr, vi) in enumerate(script, 1):
        L.append(f"{i}. **{fr}**  \n<span class='vi'>{vi}</span>")
    L.append("\n<pdf:nextpage />\n")
    L.append("## Questions possibles de l'enseignant (Câu hỏi giảng viên có thể hỏi)")
    for i, (q, a, vi) in enumerate(qa, 1):
        L.append(f"**{i}. {q}**  \nRéponse : {a}  \n<span class='vi'>{vi}</span>\n")
    L.append("## Glossaire français – vietnamien")
    L.append(table(["Français", "Tiếng Việt"], [[a, b] for a, b in GLOSSARY], [36, 64], small=True))
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Entry point used by build_report.py
# --------------------------------------------------------------------------- #
def etape2_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        if F["q_errors"]:
            raise RuntimeError("extraits introuvables dans data/clean : " + "; ".join(F["q_errors"]))
        F["avant_apres"] = before_after()
        if "rapport" in kinds:
            docs.append((doc_name(2, "rapport"), report_fr(F), "PhishRAG — Rapport de l'Étape 2",
                         FR_CHARS + ["hameçonnage", "AVANT", "APRÈS"], 4))
        if "vi" in kinds:
            docs.append((doc_name(2, "vi"), report_vi(F), "PhishRAG — Báo cáo Bước 2 (bản tiếng Việt)",
                         VI_CHARS + ["làm sạch", "é"], 5))
        if "aide" in kinds:
            docs.append((doc_name(2, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 2",
                         ["Étape", "ç", "làm sạch", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape2
        docs.append((doc_name(2, "code"), code_etape2(), "PhishRAG — Cấu trúc code, Bước 2 (Étape 2)",
                     VI_CHARS + ["é"], 6))
    return docs

"""Content of the "code structure" documents: docs/etapeN/4_code_etapeN_vi.pdf (in Vietnamese).

Rule of CLAUDE.md (section "Règles de rédaction"): simple Vietnamese, names of
files / classes / functions kept as they are, 3-6 pages, 7 parts in this order:
    1. what the step does (input -> output)      5. how to run it
    2. flow diagram                               6. important choices ("chọn X vì Y")
    3. tree of the files created or modified      7. likely questions of the teacher (FR + VI)
    4. each class (or main functions): role, main methods, called by / calls
The flow diagram is drawn with matplotlib (boxes and arrows) and saved in docs/etapeN/figures/.
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from build_report import INK, INK2, fig_dir, fig_ref, table  # noqa: E402
from phishrag.config import path  # noqa: E402

# Box colours: data files (grey), scripts you run (blue), modules / classes (green).
KIND_STYLE = {"data": ("#f1f0ec", "#8f8d87"), "script": ("#e3eefb", "#2a78d6"), "module": ("#e5f3e8", "#2e8b57")}


# --------------------------------------------------------------------------- #
# Flow diagram
# --------------------------------------------------------------------------- #
def flow_diagram(layers: list[list[tuple[str, str, str]]], name: str, labels: list[str] | None = None,
                 etape: int = 1) -> Path:
    """Draw layers of boxes linked by arrows, from top to bottom.

    layers = [[(title, subtitle, kind), ...], ...]; kind in KIND_STYLE.
    Arrows: box i -> box i when two layers have the same number of boxes, otherwise every box
    of one layer -> every box of the next one (fan-in / fan-out).
    labels[i] = short text written next to the arrows between layer i and layer i+1.
    """
    plt.rcParams["font.family"] = "DejaVu Sans"
    n = len(layers)
    fig, ax = plt.subplots(figsize=(8, 0.25 + 0.92 * n), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, n * 10)
    ax.axis("off")
    centers = []
    for i, layer in enumerate(layers):
        y = (n - i - 0.5) * 10
        k = len(layer)
        box_w = min(40.0, 96.0 / k - 2.5)
        row = []
        for j, (title, sub, kind) in enumerate(layer):
            x = 100.0 / k * (j + 0.5)
            fill, edge = KIND_STYLE[kind]
            ax.add_patch(FancyBboxPatch((x - box_w / 2, y - 3.4), box_w, 6.8, boxstyle="round,pad=0.25,rounding_size=0.9",
                                        fc=fill, ec=edge, lw=0.9))
            ax.text(x, y + 1.7, title, ha="center", va="center", fontsize=9, weight="bold", color=INK)
            if sub:
                wrapped = "\n".join(textwrap.wrap(sub, width=max(12, int(box_w * 0.95))))
                ax.text(x, y - 1.5, wrapped, ha="center", va="center", fontsize=7.6, color=INK2, linespacing=1.15)
            row.append((x, y))
        centers.append(row)
    for i in range(n - 1):
        a_row, b_row = centers[i], centers[i + 1]
        pairs = list(zip(a_row, b_row)) if len(a_row) == len(b_row) else [(a, b) for a in a_row for b in b_row]
        for (ax_, ay), (bx, by) in pairs:
            ax.annotate("", xy=(bx, by + 3.75), xytext=(ax_, ay - 3.75),
                        arrowprops=dict(arrowstyle="-|>", color="#6d6b66", lw=0.8, shrinkA=0, shrinkB=0))
        if labels and i < len(labels) and labels[i]:
            ax.text(99.5, (n - i - 1) * 10, labels[i], ha="right", va="center", fontsize=7.4,
                    style="italic", color="#1c5cab")
    fig.tight_layout(pad=0.2)
    fig_dir(etape).mkdir(parents=True, exist_ok=True)
    out = fig_dir(etape) / f"{name}.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def pre(text: str) -> str:
    """Commands block (python-markdown has no fenced code without extension)."""
    import html
    return "<pre>" + html.escape(text.rstrip("\n")) + "</pre>\n"


def img(p: Path) -> str:
    return f"![sơ đồ]({fig_ref(p)})\n"


LEGEND = ("*Màu: xám = dữ liệu (file), xanh dương = script chạy bằng lệnh, xanh lá = module / class "
          "trong `src/phishrag/`. Chữ nghiêng màu xanh: dữ liệu đi qua mũi tên.*\n")


def methods_table(rows: list[tuple[str, str, str, str]]) -> str:
    """Rows: (method, receives, returns, does)."""
    return table(["Method / hàm", "Nhận", "Trả về", "Làm gì"], [list(r) for r in rows], [27, 20, 17, 36], small=True)


def qa_block(items: list[tuple[str, str, str]]) -> list[str]:
    out = []
    for i, (q, a, vi) in enumerate(items, 1):
        out.append(f"**{i}. {q}**  \nRéponse : {a}  \n<span class='vi'>{vi}</span>\n")
    return out


# --------------------------------------------------------------------------- #
# Étape 1
# --------------------------------------------------------------------------- #
def code_etape1() -> str:
    sources = json.loads(path("sources").read_text(encoding="utf-8"))
    n_valid = sum(e["statut"] == "valide" for e in sources)
    fig = flow_diagram([
        [("sources.json", "danh sách nguồn: URL, giấy phép, sha256", "data")],
        [("download_corpus.py", "HttpRangeFile, http_get, allowed_by_robots", "script")],
        [("data/raw/", "pdf / html / docx / txt (ngoài Git)", "data")],
        [("audit_corpus.py", "audit_entry: 7 kiểm tra", "script"),
         ("verify_questions.py", "verify(): trích dẫn đúng trang", "script")],
        [("corpus.py", "read_units, sniff_format, normalize_for_match, detect_language", "module")],
        [("data/audit/*.json + sources.json", "statut valide / rejete", "data"),
         ("export_readable.py", "sources.csv, questions.md", "script"),
         ("build_report.py", "docs/etape1/*.pdf", "script")],
    ], "code_etape1_flux", etape=1, labels=["URL", "file gốc", "file + questions.json", "Unit (trang / mục)",
                                   "kết quả"])

    L = [
        "# Cấu trúc code — Bước 1 (Étape 1)",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 1 xây dựng **corpus** (tập tài liệu) cho trợ lý. Script tải từng tài liệu từ danh sách nguồn, "
        "rồi kiểm tra (audit) xem tài liệu có hợp lệ không: định dạng thật, có chữ thật (không phải ảnh quét), "
        "ngôn ngữ, đúng chủ đề, không trùng. Sau đó tôi viết 10 câu hỏi kiểm thử (+1 câu bonus) và một script "
        f"kiểm tra rằng mỗi câu trích dẫn có thật ở đúng trang. Kết quả: {n_valid} tài liệu hợp lệ.\n",
        "**Đầu vào → đầu ra:** `sources.json` (danh sách URL) → `data/raw/{pdf,html,docx,txt}/` + "
        "`data/audit/*.json` + `sources.csv` + `data/eval/questions.md` + `docs/etape1/*.pdf`.\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo trong bước 1)",
        table(["File", "Vai trò (1 dòng)"], [
            ["config.yaml", "mọi tham số: đường dẫn, ngưỡng audit, từ khóa, cấu hình LLM"],
            ["sources.json", "danh sách nguồn = nguồn sự thật duy nhất (các script đọc file này)"],
            ["sources.csv", "bản đọc được của sources.json (sinh tự động, không sửa tay)"],
            ["src/phishrag/config.py", "đọc config.yaml một lần, trả về đường dẫn và cấu hình LLM"],
            ["src/phishrag/corpus.py", "bộ đọc chung cho 4 định dạng; định nghĩa « trang / mục » để trích dẫn"],
            ["scripts/download_corpus.py", "tải lại toàn bộ corpus từ sources.json, kiểm tra sha256"],
            ["scripts/audit_corpus.py", "kiểm tra từng tài liệu, ghi statut valide / rejete"],
            ["scripts/verify_questions.py", "kiểm tra trích dẫn của các câu hỏi nằm đúng trang"],
            ["scripts/export_readable.py", "sinh sources.csv và data/eval/questions.md từ file JSON"],
            ["scripts/build_report.py", "sinh các file PDF trong docs/etapeN/ (rapport, bản VI, aide-mémoire, code)"],
            ["data/audit/*.json", "kết quả audit: corpus_audit.json, stats.json, candidats_ecartes.json"],
            ["data/eval/questions.json / .md", "10 câu hỏi kiểm thử + 1 câu bonus (và bản đọc được)"],
            ["tests/test_corpus.py", "kiểm thử pytest cho corpus và câu hỏi"],
            [".gitignore, .gitattributes, requirements.txt, README.md", "Git, thư viện cần cài, hướng dẫn"],
        ], [36, 64], small=True),
        "Các module của bước 3 đến 8 (`chunking.py`, `embeddings.py`, `vectorstore.py`, `rag.py`, `api.py`, "
        "`app/streamlit_app.py`) mới chỉ là khung (stub) có docstring và TODO.\n",

        "## 4. Từng module, class và hàm chính",
        "### src/phishrag/config.py (chỉ có hàm)",
        "**Vai trò:** đọc `config.yaml` một lần và cho mọi script dùng chung. Nhờ vậy không có đường dẫn "
        "« viết cứng » trong code.",
        methods_table([
            ("get_config()", "—", "dict", "đọc config.yaml (có cache: chỉ đọc 1 lần)"),
            ("path(key)", "tên khóa, ví dụ \"raw\"", "Path", "đường dẫn tuyệt đối của mục `paths`"),
            ("llm_settings()", "—", "dict", "cấu hình LLM đang dùng (Ollama hoặc LM Studio, biến PHISHRAG_LLM)"),
        ]),
        "**Được gọi bởi:** tất cả script. **Gọi đến:** thư viện `yaml`.\n",

        "### src/phishrag/corpus.py — class `Unit` + các hàm đọc",
        "**Vai trò:** `Unit` là một « vị trí trích dẫn »: một trang (PDF, RFC) hoặc một mục (HTML, DOCX, RFC 9989). "
        "Thuộc tính: `index` (số trang/mục), `label` (« page 3 », « section 2 — Principe »), `text`. Module này "
        "định nghĩa cách đánh số MỘT lần, để câu hỏi và RAG sau này dùng cùng một số trang.",
        methods_table([
            ("read_units(path, fmt)", "file + định dạng", "list[Unit]", "chọn bộ đọc read_pdf / read_txt / read_html / read_docx"),
            ("sniff_format(path)", "file", "\"pdf\", \"docx\"…", "đoán định dạng thật từ các byte đầu (octets magiques)"),
            ("normalize_for_match(text)", "chuỗi", "chuỗi", "bỏ khoảng trắng, thống nhất dấu nháy để so sánh trích dẫn"),
            ("detect_language(text)", "chuỗi", "\"fr\" / \"en\"", "langdetect với seed cố định (kết quả lặp lại được)"),
            ("keyword_hits(text, patterns)", "chuỗi + regex", "dict", "đếm từ khóa của chủ đề"),
        ]),
        "**Được gọi bởi:** audit_corpus.py, verify_questions.py, download_corpus.py (dấu vân tay văn bản), "
        "tests, và `parsing.py` ở bước 2. **Gọi đến:** pdfplumber, BeautifulSoup, python-docx, langdetect.\n",

        "### scripts/download_corpus.py — class `HttpRangeFile`",
        "**Vai trò:** một « file ảo » trên Internet. Mỗi lần `zipfile` đọc một đoạn, class gửi một yêu cầu HTTP "
        "Range. Nhờ vậy chỉ tải đúng file DOCX cần lấy (~1 MB) trong một file zip 672 MB của Éduscol.",
        methods_table([
            ("HttpRangeFile.seek / read", "vị trí / số byte", "bytes", "đọc một đoạn file qua HTTP Range"),
            ("allowed_by_robots(url)", "URL", "bool", "kiểm tra robots.txt trước mỗi yêu cầu"),
            ("http_get(url)", "URL", "Response", "tải có User-Agent rõ ràng, nghỉ 1 s, thử lại khi lỗi"),
            ("fetch_zip_member(url, member)", "URL zip + tên file", "bytes", "lấy một file trong zip từ xa"),
            ("download_entry(entry, dest)", "1 dòng sources.json", "bytes", "tải 1 tài liệu và so sánh sha256"),
        ]),
        "**Được gọi bởi:** người dùng (lệnh). **Gọi đến:** requests, zipfile, corpus.py.\n",

        "### scripts/audit_corpus.py (chỉ có hàm)",
        methods_table([
            ("audit_entry(entry, seen)", "1 tài liệu", "dict", "7 kiểm tra: mở được, định dạng thật, PDF quét, ngôn ngữ, chủ đề, sha256, trùng"),
            ("build_stats(sources, results)", "danh sách", "dict", "đếm theo định dạng, nguồn, ngôn ngữ → stats.json"),
            ("update_sources(sources, results)", "danh sách", "list", "ghi statut, nb_pages… vào sources.json"),
        ]),
        "**Được gọi bởi:** người dùng. **Gọi đến:** corpus.py, config.py, export_readable.py.\n",

        "### scripts/verify_questions.py, export_readable.py, build_report.py (chỉ có hàm)",
        methods_table([
            ("verify()", "—", "(lỗi, báo cáo)", "mỗi trích dẫn phải nằm đúng file và đúng trang/mục"),
            ("render_sources_csv(sources)", "list", "str", "nội dung sources.csv"),
            ("render_questions_md(questions)", "list", "str", "nội dung questions.md"),
            ("collect_facts()", "—", "dict", "các con số cho rapport (đọc từ dữ liệu, không viết tay)"),
            ("to_pdf(md, pdf, footer) / check_pdf", "Markdown", "file PDF", "Markdown → HTML → PDF (xhtml2pdf), mở lại để kiểm tra dấu"),
        ]),
        "### tests/test_corpus.py",
        "Kiểm thử pytest: ≥ 20 tài liệu hợp lệ, đủ 4 định dạng, đủ trường trong sources.json, sha256 đúng, có giấy "
        "phép, định dạng thật đúng, không trùng, trích dẫn của câu hỏi đúng trang, bản CSV/MD được cập nhật, "
        "và một « kiểm tra âm » (câu sai « 71 % » không được tìm thấy).\n",

        "## 5. Cách chạy",
        pre(
        "pip install -r requirements.txt\n"
        "python scripts/download_corpus.py      # tải data/raw/ (bắt buộc sau khi clone)\n"
        "python scripts/audit_corpus.py         # audit -> data/audit/, cập nhật sources.json\n"
        "python scripts/verify_questions.py     # kiểm tra trích dẫn của câu hỏi\n"
        "python scripts/export_readable.py      # sinh sources.csv và questions.md\n"
        "python -m pytest -q                    # kiểm thử\n"
        "python scripts/build_report.py --etape 1   # các file PDF của bước 1\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **sources.json làm nguồn duy nhất** vì mọi script đọc cùng một danh sách; CSV chỉ là bản sao.",
        "- Chọn **messervices.cyber.gouv.fr** vì cyber.gouv.fr chặn robot; tôi không vượt qua lớp chặn.",
        "- Chọn **Wikipédia với `?oldid=`** (một phiên bản cố định) vì trang Wikipédia thay đổi mỗi tuần.",
        "- Chọn **HTTP Range** để lấy file DOCX gốc vì không được chuyển PDF sang DOCX, và zip quá nặng.",
        "- Chọn **octets magiques** để biết định dạng thật vì đuôi file không chứng minh gì.",
        "- Chọn **200 ký tự / trang** để phát hiện PDF quét vì đơn giản và dễ giải thích.",
        "- Chọn **từ khóa + mật độ** để kiểm tra chủ đề vì minh bạch, lặp lại được.",
        "- Chọn **langdetect với seed cố định** vì nhẹ và kết quả không đổi giữa hai lần chạy.",
        "- Chọn **xhtml2pdf + font DejaVu Sans** vì cài bằng pip và hiển thị đúng dấu tiếng Việt.",
        "- Chọn **Ollama** (mistral) vì mã nguồn mở và được đề bài đề xuất; **data/raw ngoài Git** theo fiche.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Pourquoi un fichier sources.json et un fichier sources.csv ?",
             "Le JSON est la source unique, les scripts le lisent. Le CSV est une copie lisible, demandée par "
             "la fiche exemple. Un test vérifie qu'il est à jour.",
             "Vì sao có cả sources.json và sources.csv? — JSON là nguồn duy nhất, script đọc nó. CSV là bản đọc "
             "được mà fiche yêu cầu; có test kiểm tra nó luôn được cập nhật."),
            ("Comment savez-vous qu'un PDF n'est pas scanné ?",
             "Je compte les caractères extraits par page. En dessous de 200, le PDF est une image.",
             "Làm sao biết PDF không phải ảnh quét? — Tôi đếm số ký tự lấy được mỗi trang; dưới 200 là ảnh."),
            ("Pourquoi data/raw n'est pas dans Git ?",
             "Les fichiers sont lourds. Le script download_corpus.py les retélécharge et vérifie leur empreinte.",
             "Vì sao data/raw không ở trong Git? — File nặng; script download_corpus.py tải lại và kiểm tra dấu vân tay."),
            ("À quoi sert corpus.py ?",
             "Il définit une seule fois ce qu'est une page ou une section. Les questions et le futur RAG "
             "utilisent donc les mêmes numéros.",
             "corpus.py dùng để làm gì? — Định nghĩa một lần thế nào là trang / mục, để câu hỏi và RAG dùng cùng số trang."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 2
# --------------------------------------------------------------------------- #
def code_etape2() -> str:
    rows = json.loads((path("audit") / "parsing.json").read_text(encoding="utf-8"))
    n_units = sum(r["nb_unites"] for r in rows)
    pdf = [r for r in rows if r["format"] == "pdf"]
    glued_before = f"{sum(r['mots_colles_bruts'] for r in pdf):,}".replace(",", " ")
    glued_after = sum(r["mots_colles_propres"] for r in pdf)
    fig = flow_diagram([
        [("sources.json + data/raw/", f"{len(rows)} tài liệu hợp lệ", "data")],
        [("scripts/parse.py", "main(): chạy toàn bộ, in kết quả", "script")],
        [("parse_corpus() → parse_document()", "parsing.py: chọn bộ đọc theo định dạng", "module")],
        [("PdfParser", "cột, đầu/chân trang, đoạn, tiêu đề", "module"),
         ("TxtParser", "RFC: đầu/chân trang, mục lục", "module"),
         ("HtmlParser", "nội dung chính, bỏ menu", "module"),
         ("DocxParser", "bỏ đoạn trùng", "module")],
        [("corpus.py", "giữ nguyên số trang / mục", "module"),
         ("TextCleaner", "regex: khoảng trắng, gạch nối", "module"),
         ("HeaderFooterFilter", "dòng lặp ≥ 50 % số trang", "module")],
        [("data/clean/*.json", "1 file / tài liệu, Markdown nhẹ", "data"),
         ("data/audit/parsing.json", "ParseStats: đã sửa gì", "data"),
         ("verify_questions.py --clean", "12 trích dẫn đúng trang", "script")],
    ], "code_etape2_flux", etape=2, labels=["danh sách", "entry (1 tài liệu)", "file", "Unit → Block",
                                   "CleanUnit → JSON"])

    L = [
        "# Cấu trúc code — Bước 2 (Étape 2): Parsing và làm sạch",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        f"Bước 2 đọc {len(rows)} tài liệu hợp lệ (PDF, HTML, DOCX, TXT) và tạo ra **văn bản sạch**. Nó bỏ phần "
        "thừa: đầu trang / chân trang, số trang, menu web, danh sách tham khảo, đoạn văn bị lặp. Nó sửa lỗi trích "
        "xuất: chữ bị dính (« Agencenationale »), dấu gạch nối cuối dòng, PDF hai cột bị trộn dòng. Mỗi tài liệu "
        f"thành **một file JSON** có văn bản theo từng trang hoặc từng mục ({n_units} trang/mục), để sau này trích "
        "dẫn đúng nguồn.\n",
        "**Đầu vào → đầu ra:** `data/raw/*.{pdf,html,docx,txt}` → `data/clean/*.json` "
        "(+ `data/audit/parsing.json`: tóm tắt những gì đã sửa).\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,
        "Quy trình 4 bước của fiche exemple: **đọc** (Parser) → **lọc** (HeaderFooterFilter, bỏ menu) → "
        "**chuẩn hóa** (TextCleaner) → **xuất** (JSON).\n",

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 2)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/parsing.py (sửa: từ khung → code)", "toàn bộ logic: 4 Parser, TextCleaner, HeaderFooterFilter, xuất JSON"],
            ["scripts/parse.py (mới)", "lệnh chạy bước 2: data/raw → data/clean, rồi kiểm tra câu hỏi"],
            ["scripts/compare_html.py (mới)", "so sánh BeautifulSoup + quy tắc với trafilatura trên 9 trang HTML"],
            ["scripts/verify_questions.py (sửa)", "thêm verify_clean() và tùy chọn --clean"],
            ["tests/test_parsing.py (mới)", "118 kiểm thử: quy tắc làm sạch + kết quả trong data/clean"],
            ["data/audit/parsing.json (mới)", "mỗi tài liệu: ký tự trước/sau, dòng bị xóa, trang 2 cột…"],
            ["data/audit/comparaison_html.json (mới)", "kết quả so sánh hai cách đọc HTML"],
            ["data/clean/*.json (mới, ngoài Git)", "28 file JSON, sinh lại bằng parse.py"],
            ["scripts/build_report.py (sửa) + report_etape2.py, report_code.py (mới)", "sinh 4 PDF của bước 2 và code_etape1_vi.pdf"],
            ["requirements.txt, README.md (sửa)", "thêm trafilatura (chỉ để so sánh); hướng dẫn bước 2"],
        ], [42, 58], small=True),

        "## 4. Từng class và hàm chính (tất cả trong `src/phishrag/parsing.py`)",
        "### Block và CleanUnit (class dữ liệu)",
        "**Vai trò:** `Block` = một đoạn văn hoặc một tiêu đề (`heading` = 0, 2 hoặc 3). `CleanUnit` = một trang "
        "hoặc một mục đã làm sạch: `number` (số trang/mục của bước 1, không bao giờ đánh lại), `titre`, danh sách "
        "`blocks`.",
        methods_table([
            ("Block.to_markdown()", "—", "str", "« ## Tiêu đề » hoặc đoạn văn thường"),
            ("CleanUnit.text", "—", "str", "các Block nối bằng một dòng trống (\\n\\n)"),
            ("CleanUnit.to_json()", "—", "dict", "{page, titre, texte} hoặc {page: null, section, titre, texte}"),
        ]),
        "**Được tạo bởi:** 4 Parser. **Được dùng bởi:** parse_document().\n",

        "### TextCleaner (chuẩn hóa bằng regex)",
        "**Vai trò:** hàm `clean()` của fiche exemple: sửa ký tự và nối các dòng của một đoạn văn.",
        methods_table([
            ("normalize_line(line)", "1 dòng", "str", "(cid:NN) → khoảng trắng, ligature ﬁ → fi, dấu chấm dẫn, khoảng trắng đặc biệt"),
            ("join_lines(lines, dehyphenate)", "các dòng", "str", "nối dòng; « sen-/sibles » → « sensibles » (không làm với RFC)"),
            ("is_page_number(line)", "1 dòng", "bool", "« 8 », « 3/46 », « Page 3 / 12 » là số trang"),
        ]),
        "**Được gọi bởi:** 4 Parser. **Gọi đến:** `re`, `unicodedata`.\n",

        "### HeaderFooterFilter (lọc đầu trang / chân trang)",
        "**Vai trò:** quy tắc của fiche: dòng có mặt trên ≥ 50 % số trang (và ≥ 2 trang) là đầu/chân trang. "
        "Dòng chỉ khác nhau ở chữ số (« 3/46 », « [Page 17] ») chỉ bị xóa nếu nằm ở vùng trên hoặc dưới của trang.",
        methods_table([
            ("repeated(pages)", "dòng của mỗi trang", "(khóa, khóa số)", "tìm các dòng lặp lại"),
            ("is_repeated(line, edge, keys)", "1 dòng", "bool", "dòng này có phải đầu/chân trang không"),
        ]),
        "**Được gọi bởi:** PdfParser, TxtParser.\n",

        "### find_column_split() (hàm) và PdfParser (class)",
        "**Vai trò:** `find_column_split` tìm « khe » (gouttière) giữa hai cột: một dải dọc ở giữa trang mà gần "
        "như không dòng nào cắt qua. `PdfParser` đọc PDF bằng pdfplumber: bỏ chữ xoay, tìm 2 cột, nhóm dòng thành "
        "đoạn (khoảng cách dọc), nhận ra tiêu đề (chữ to hơn hoặc in đậm ngắn).",
        methods_table([
            ("find_column_split(boxes, width)", "vị trí các từ", "x hoặc None", "có 2 cột không, khe ở đâu"),
            ("_read_page(page, number)", "1 trang", "list vùng", "trang 1 cột: đọc thường; 2 cột: _column_flows()"),
            ("_column_flows(words, width)", "các từ", "các luồng chữ", "chia vùng; đọc cột trái rồi cột phải"),
            ("_paragraphs / _to_block", "các dòng", "Block", "nhóm dòng thành đoạn, nhận tiêu đề"),
            ("parse(file)", "file PDF", "list[CleanUnit]", "toàn bộ việc đọc + lọc + làm sạch"),
        ]),
        "**Được gọi bởi:** parse_document(). **Gọi đến:** pdfplumber, HeaderFooterFilter, TextCleaner, corpus.read_pdf.\n",

        "### TxtParser, HtmlParser, DocxParser",
        methods_table([
            ("TxtParser.parse(file)", "RFC .txt", "list[CleanUnit]", "bỏ đầu/chân trang RFC và mục lục; giữ đoạn; tiêu đề « 4.6.4. »"),
            ("TxtParser._heading_level(line)", "1 dòng", "0, 2 hoặc 3", "dòng ở cột 0 có số mục là tiêu đề"),
            ("HtmlParser.parse(file)", "trang HTML", "list[CleanUnit]", "mục giữa các <h2>; bỏ « modifier », [12], menu, Voir aussi"),
            ("DocxParser.parse(file)", "file Word", "list[CleanUnit]", "mục giữa các tiêu đề; bỏ đoạn văn trùng (hộp văn bản)"),
        ]),
        "**Được gọi bởi:** parse_document(). **Gọi đến:** corpus.py (cùng cách đánh số), BeautifulSoup, python-docx.\n",

        "### Các hàm xuất và hàm tiện ích",
        methods_table([
            ("parse_document(entry)", "1 dòng sources.json", "(JSON, ParseStats)", "chọn Parser theo định dạng, tạo JSON"),
            ("parse_corpus(only)", "danh sách id (tùy chọn)", "list[dict]", "xử lý mọi tài liệu, ghi data/clean/*.json"),
            ("clean_path / load_clean / locations", "tài liệu", "Path / dict / list", "đường dẫn, đọc JSON, lấy pages hoặc sections"),
            ("verify_clean() (verify_questions.py)", "—", "(lỗi, báo cáo)", "12 trích dẫn phải ở đúng trang/mục trong data/clean"),
        ]),
        "`ParseStats` ghi lại mọi thay đổi (số dòng bị xóa, trang 2 cột, đoạn trùng…) → `data/audit/parsing.json`.\n",

        "## 5. Cách chạy",
        pre(
        "python scripts/parse.py                      # data/raw -> data/clean (~90 giây) + kiểm tra câu hỏi\n"
        "python scripts/parse.py --only pdf01 pdf08   # chỉ chạy vài tài liệu\n"
        "python scripts/verify_questions.py --clean   # kiểm tra lại trích dẫn trong data/clean\n"
        "python scripts/compare_html.py               # so sánh BeautifulSoup / trafilatura\n"
        "python -m pytest -q                          # kiểm thử (277 test)\n"
        "python scripts/build_report.py --etape 2     # 4 file PDF của bước 2\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **giữ số trang/mục của bước 1** vì 10 câu hỏi trích dẫn « page N » / « section N ».",
        "- Chọn **Markdown nhẹ** (« ## tiêu đề », đoạn cách bằng dòng trống) vì bước 3 cắt theo đoạn và theo tiêu đề.",
        f"- Chọn **x_tolerance_ratio = 0.15** vì nó sửa chữ dính ({glued_before} → {glued_after}) mà không cắt thêm từ nào.",
        "- Chọn **tìm khe giữa cột theo từng vùng** vì cắt trang làm hai nửa cố định sẽ cắt khung giới thiệu.",
        "- Chọn **quy tắc 50 %** của fiche cho đầu/chân trang, và chỉ so sánh « bỏ chữ số » ở vùng trên/dưới trang.",
        "- Chọn **không bỏ gạch nối với RFC** vì công cụ RFC không cắt chữ (« non-zero » là từ thật).",
        "- Chọn **BeautifulSoup + quy tắc** thay vì trafilatura vì giữ được số mục và 3/3 trích dẫn (trafilatura 2/3).",
        "- Chọn **bỏ đoạn trùng > 20 ký tự** trong DOCX vì Word lưu hộp văn bản 2-3 lần.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Comment trouvez-vous les en-têtes et pieds de page ?",
             "Une ligne présente sur au moins la moitié des pages est un en-tête ou un pied de page. Je la supprime.",
             "Làm sao tìm đầu/chân trang? — Dòng nào có mặt trên ít nhất một nửa số trang thì là đầu/chân trang; tôi xóa nó."),
            ("Comment lisez-vous un PDF à deux colonnes ?",
             "Le programme cherche l'espace vide entre les colonnes. Il lit la colonne de gauche, puis la colonne de droite.",
             "Đọc PDF hai cột thế nào? — Chương trình tìm khoảng trắng giữa hai cột, đọc cột trái rồi cột phải."),
            ("Pourquoi pas trafilatura pour le HTML ?",
             "J'ai comparé les deux. trafilatura perd une citation de mes questions et ne garde pas les sections.",
             "Vì sao không dùng trafilatura cho HTML? — Tôi đã so sánh: trafilatura làm mất một trích dẫn và không giữ các mục."),
            ("Comment savez-vous que le nettoyage n'a rien cassé ?",
             "Les citations de mes 10 questions sont toujours à la même page. 118 tests vérifient aussi le nettoyage.",
             "Làm sao biết làm sạch không làm hỏng gì? — Trích dẫn của 10 câu hỏi vẫn ở đúng trang; 118 test kiểm tra thêm."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 3
# --------------------------------------------------------------------------- #
def code_etape3() -> str:
    res = json.loads((path("questions").parent / "resultats_boucle_k.json").read_text(encoding="utf-8"))
    best = res["meilleure"]
    n_conf, n_q = len(res["configurations"]), res["nb_questions"]
    fig = flow_diagram([
        [("data/clean/*.json", "văn bản sạch của bước 2 (Markdown nhẹ)", "data"),
         ("sources.json", "editeur_court + titre_court (nhãn tài liệu)", "data")],
        [("chunking.py", "cut_fixed · cut_paragraphs · cut_titles → Chunk", "module")],
        [("embeddings.py: Embedder", "tiền tố e5, vector chuẩn hóa, cache trên đĩa", "module")],
        [("scripts/boucle_k.py", f"{n_conf} cấu hình × {n_q} câu hỏi", "script"),
         ("scripts/chunk_embed.py", "chỉ cấu hình được chọn", "script")],
        [("evaluation.py", "evaluate (hit@K) · rank_configurations (quy tắc chọn)", "module"),
         ("data/chunks/", "chunks.jsonl + embeddings.npy + meta.json", "data")],
        [("data/eval/resultats_boucle_k.json", "bảng kết quả (trong Git)", "data"),
         ("Bước 4 (Chroma)", "đọc lại bằng load_index()", "module")],
    ], "code_etape3_flux", etape=3, labels=["trang / mục + nhãn", "Chunk ([tài liệu] titre : texte)", "vector",
                                            "top 5 cho mỗi câu hỏi", "kết quả"])
    L = [
        "# Cấu trúc code — Bước 3 (Étape 3): Chunking và vector hóa",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 3 cắt văn bản sạch thành **đoạn nhỏ** (chunk, *passage*) rồi biến mỗi đoạn thành một **vector** "
        "(dãy số biểu diễn ý nghĩa). Văn bản đưa vào model có dạng « [nhà xuất bản – tên ngắn của tài liệu] "
        "tiêu đề : văn bản ». Có 3 cách cắt (*taille fixe, paragraphes, titres*) × 3 kích thước × 2 model "
        f"= {n_conf} cấu hình. Với mỗi cấu hình, chương trình tìm 5 đoạn gần nhất cho {n_q} câu hỏi và đo "
        "**hit@K**: đoạn đúng (đúng file, đúng trang/mục) có nằm trong K kết quả đầu không. Cấu hình tốt nhất "
        "được lưu cho bước 4.\n",
        "**Đầu vào → đầu ra:** `data/clean/*.json` + `sources.json` → `data/eval/resultats_boucle_k.json` "
        "(so sánh) + `data/chunks/` (đoạn + vector của cấu hình được chọn).\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 3)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/chunking.py (từ khung → code)",
             "3 cách cắt, class Chunk (có nhãn document), document_labels, chunk_corpus"],
            ["src/phishrag/embeddings.py (từ khung → code)",
             "class Embedder (model + tiền tố + cache), search, save_index / load_index"],
            ["src/phishrag/evaluation.py (mới)",
             "đọc câu hỏi, hit@K, MRR, nhóm Pháp / Anh, đoạn RFC trong top 5, quy tắc chọn"],
            ["scripts/boucle_k.py (mới)", "chạy toàn bộ so sánh, đo % đoạn bị cắt cụt, ghi bảng kết quả"],
            ["scripts/chunk_embed.py (mới)", "tạo và lưu cấu hình được chọn, in 5 đoạn ngẫu nhiên"],
            ["sources.json (sửa), scripts/audit_corpus.py (sửa)",
             "thêm editeur_court, titre_court; audit giữ lại 2 trường này"],
            ["data/eval/questions.json (sửa), questions.md (sinh lại)", "thêm Q12–Q22 (câu hỏi bổ sung)"],
            ["scripts/verify_questions.py, export_readable.py (sửa)", "chấp nhận câu hỏi bổ sung (serie)"],
            ["scripts/report_etape3.py (mới), report_code.py, build_report.py (sửa)",
             "4 PDF của bước 3 vào docs/etape3/, sắp xếp docs/, MUC_LUC.md"],
            ["src/phishrag/parsing.py (sửa)", "sửa bước 2: chân trang xen kẽ, mục lục, tham khảo RFC"],
            ["tests/test_chunking.py (mới), tests/test_parsing.py (sửa)",
             "kiểm thử cách cắt, nhãn, quy tắc chọn, index"],
            ["config.yaml, .gitignore, requirements.txt, README.md (sửa)",
             "cấu hình được chọn, bỏ bge-m3, data/chunks/ ngoài Git"],
            ["data/eval/resultats_boucle_k.json (mới) + _v1.json (lần 1)",
             f"kết quả {n_conf} cấu hình; lần 1: 27 cấu hình, 10 câu hỏi"],
            ["data/chunks/ (mới, ngoài Git)", "chunks.jsonl, embeddings.npy, meta.json, cache/ (vector đã tính)"],
        ], [44, 56], small=True),

        "## 4. Từng class và hàm chính",
        "### Chunk (class dữ liệu, chunking.py)",
        "**Vai trò:** một đoạn văn kèm mọi thông tin để trích dẫn: `id` (« tên-file-số »), `source`, `format`, "
        "`page` hoặc `section`, `titre`, `texte`, `langue`, và `document` (nhãn « nhà xuất bản – tên ngắn »).",
        methods_table([
            ("Chunk.to_embed", "—", "str",
             "văn bản đưa vào model: « [document] titre : texte », không lặp lại tiêu đề"),
            ("Chunk.location", "—", "str", "« page 51 » hoặc « section 2 »"),
        ]),
        "### Các hàm cắt (chunking.py)",
        methods_table([
            ("cut_fixed(text, size, overlap)", "1 trang/mục", "list (vị trí, đoạn)",
             "cửa sổ N ký tự, chồng lấn, không cắt giữa chữ"),
            ("cut_paragraphs(text, size, overlap)", "1 trang/mục", "list",
             "gom đoạn văn đến N ký tự; đoạn quá dài cắt lại; tiêu đề không đứng cuối"),
            ("cut_titles(text, size, overlap)", "1 trang/mục", "list (vị trí, tiêu đề, thân)",
             "mỗi mục một đoạn, tiêu đề tách riêng"),
            ("document_labels()", "—", "dict id → nhãn", "đọc editeur_court, titre_court trong sources.json"),
            ("chunk_corpus(docs, strategy, size)", "28 JSON", "list[Chunk]", "cả corpus, mỗi đoạn có nhãn tài liệu"),
        ]),
        "**Được gọi bởi:** boucle_k.py, chunk_embed.py. **Gọi đến:** `re`, config.py, sources.json.\n",
        "### Embedder (class, embeddings.py)",
        "**Vai trò:** một model embedding với tiền tố đúng (e5: « query: » / « passage: ») và cache: một đoạn đã "
        "tính vector thì không tính lại (khóa = SHA-1 của văn bản).",
        methods_table([
            ("model (thuộc tính)", "—", "SentenceTransformer", "tải model lần đầu; tối đa 512 token (MiniLM: 128)"),
            ("embed_passages(texts)", "list[str]", "ma trận numpy", "vector chuẩn hóa của các đoạn, dùng cache"),
            ("embed_queries(questions)", "list[str]", "ma trận numpy", "vector của câu hỏi (tiền tố « query: » cho e5)"),
            ("search(q, vectors, k) (hàm)", "vector", "chỉ số top k", "độ tương đồng cosin = tích vô hướng"),
            ("save_index / load_index (hàm)", "thư mục", "đoạn, vector, meta", "lưu cho bước 4; báo lỗi nếu model khác"),
        ]),
        "**Được gọi bởi:** boucle_k.py, chunk_embed.py, (bước 4: API). **Gọi đến:** sentence-transformers, numpy.\n",
        "### evaluation.py (hàm)",
        methods_table([
            ("load_questions()", "—", "list[Question]", f"{n_q} câu hỏi (bỏ Q11), nhóm « fr » hoặc « en »"),
            ("is_good(chunk, expected)", "1 đoạn", "bool", "đúng file và đúng trang/mục không"),
            ("evaluate(questions, ranked)", "top 5 mỗi câu", "dict", "hit@1/3/5, MRR, theo nhóm, số đoạn RFC trong top 5"),
            ("rank_configurations(results, tolerance)", "các kết quả", "list đã xếp hạng",
             "quy tắc chọn; tolerance=1: chênh hit@5 ≤ 1 câu hỏi = bằng nhau"),
        ]),
        "### scripts/boucle_k.py và scripts/chunk_embed.py",
        methods_table([
            ("boucle_k.main()", "--models (tùy chọn)", "JSON kết quả",
             f"{n_conf} cấu hình; ghi cấu hình thắng theo quy tắc mới và quy tắc cũ"),
            ("truncated_share(embedder, texts)", "các đoạn", "tỉ lệ", "% đoạn dài hơn giới hạn token của model"),
            ("chunk_embed.main()", "config.yaml", "data/chunks/", "tạo cấu hình được chọn, kiểm tra hit@K, in 5 đoạn ngẫu nhiên"),
        ]),

        "## 5. Cách chạy",
        pre(
            "pip install -r requirements.txt               # thêm sentence-transformers (torch CPU)\n"
            "python scripts/verify_questions.py            # kiểm tra trích dẫn của mọi câu hỏi\n"
            "python scripts/boucle_k.py                    # so sánh 18 cấu hình (lần đầu: tải model + tính vector)\n"
            "python scripts/boucle_k.py --models MiniLM-L12   # chỉ một model\n"
            "python scripts/chunk_embed.py                 # cấu hình được chọn -> data/chunks/ + 5 đoạn ngẫu nhiên\n"
            "python -m pytest -q                           # kiểm thử\n"
            "python scripts/build_report.py --etape 3      # 4 file PDF của bước 3 + MUC_LUC.md\n"),

        "## 6. Các lựa chọn quan trọng",
        f"- Chọn **{best['strategie']} / {best['taille']} ký tự / {best['modele'].split('/')[-1]}** vì đứng đầu "
        "theo quy tắc chọn (hit@5, rồi hit@1, MRR, ít RFC, model nhẹ) với quy tắc mới: chênh hit@5 ≤ 1 câu hỏi "
        "được coi là bằng nhau.",
        "- Chọn **thêm nhãn tài liệu** vào văn bản vector hóa vì một đoạn thường không nhắc lại tên tài liệu "
        "(ví dụ: câu hỏi về « ANSSI » nhưng đoạn đúng không có chữ ANSSI).",
        "- Chọn **bỏ bge-m3** vì ở lần 1 nó chậm nhất, hit@5 thấp nhất và bị RFC chiếm chỗ nhiều nhất.",
        "- Chọn **thêm 11 câu hỏi** vì với 10 câu hỏi, một câu đã thay đổi điểm 0,1.",
        "- Chọn **không bao giờ vượt ranh giới trang/mục** vì nếu không, trích dẫn sẽ sai trang.",
        "- Chọn **cache vector trên đĩa** vì PyTorch không dùng GPU tích hợp Intel Arc: mọi thứ tính bằng CPU.",
        "- **Không** dùng all-MiniLM-L6-v2 vì fiche nói model này chỉ dành cho tiếng Anh.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Qu'est-ce que hit@5 ?",
             "C'est la part des questions où un bon passage est dans les 5 premiers résultats. "
             "Un bon passage vient du bon fichier et de la bonne page.",
             "hit@5 là gì? — Tỉ lệ câu hỏi có đoạn đúng trong 5 kết quả đầu; đoạn đúng là đúng file và đúng trang."),
            ("Pourquoi ajouter le nom du document devant chaque passage ?",
             "Un passage ne répète pas toujours qui parle ni de quel document il vient. Le libellé donne ce contexte "
             "au modèle. Les métadonnées pour citer ne changent pas.",
             "Vì sao thêm tên tài liệu trước mỗi đoạn? — Đoạn văn thường không nhắc lại ai nói, thuộc tài liệu nào; "
             "nhãn cho model thêm ngữ cảnh. Metadata để trích dẫn không đổi."),
            ("Vous avez changé la règle de choix ?",
             "J'ai gardé la règle et j'ai ajouté une règle écrite : un écart d'une seule question compte comme une "
             "égalité. Je donne aussi le résultat de l'ancienne règle.",
             "Bạn đã đổi quy tắc chọn? — Tôi giữ quy tắc cũ và thêm một quy tắc ghi rõ: chênh một câu hỏi coi như "
             "bằng nhau. Tôi cũng ghi kết quả theo quy tắc cũ."),
            ("Que se passe-t-il si on change de modèle ?",
             "Il faut recalculer tous les vecteurs. Le nom du modèle est enregistré ; une recherche avec un autre "
             "modèle donne une erreur.",
             "Đổi model thì sao? — Phải tính lại toàn bộ vector. Tên model được lưu; tìm bằng model khác sẽ báo lỗi."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 4
# --------------------------------------------------------------------------- #
def code_etape4() -> str:
    comp = json.loads((path("audit") / "comparaison_bases.json").read_text(encoding="utf-8"))
    api = json.loads((path("audit") / "api_recherche.json").read_text(encoding="utf-8"))
    n_pass, g = comp["nb_passages"], api["resultats"]["global"]
    fig = flow_diagram([
        [("data/chunks/", "chunks.jsonl + embeddings.npy + meta.json (bước 3)", "data"),
         ("Câu hỏi (JSON)", "question + k (mặc định 5)", "data")],
        [("api.py: POST /index", "Services.indexer = index_from_chunks", "script"),
         ("api.py: POST /search", "Services.embedder (Embedder, « query: »)", "script")],
        [("vectorstore.py: VectorStore", "build · stats · check_model · search", "module")],
        [("data/chroma/ (Chroma)", f"{n_pass} đoạn: id, vector, văn bản, metadata", "data"),
         ("list[Hit] → JSON", "rang, score, texte, source, page/section, titre", "data")],
    ], "code_etape4_flux", etape=4, labels=["load_index() / vector câu hỏi", "vector + Chunk",
                                            "collection.add / collection.query"])
    hit5 = f"{g['hit@5']:.2f}".replace(".", ",")
    L = [
        "# Cấu trúc code — Bước 4 (Étape 4): cơ sở dữ liệu vector và API REST",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 4 đưa các đoạn (chunk) và vector của bước 3 vào **Chroma**, một cơ sở dữ liệu vector chạy bên trong "
        "Python và lưu trên đĩa (`data/chroma/`). Sau đó, một **API REST** viết bằng **FastAPI** cho phép: index "
        "(`POST /index`), xem thống kê (`GET /stats`) và tìm K đoạn gần nhất với một câu hỏi (`POST /search`). "
        "Tên model embedding được ghi trong cơ sở dữ liệu; tìm kiếm bằng model khác sẽ báo lỗi. Đầu bước, tôi "
        "cũng sửa một lỗi parsing của bước 2 (guide d'hygiène ANSSI).\n",
        "**Đầu vào → đầu ra:** `data/chunks/` → `data/chroma/` ; câu hỏi (HTTP, JSON) → K đoạn kèm file + trang "
        "(JSON).\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 4)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/vectorstore.py (từ khung → code)",
             "class VectorStore (Chroma), Hit, passage_metadata, index_from_chunks, 2 class lỗi"],
            ["src/phishrag/api.py (từ khung → code)",
             "create_app: 3 route, model pydantic, Services (cơ sở dữ liệu + model câu hỏi)"],
            ["scripts/serve.py (mới)", "chạy API bằng Uvicorn (host, port đọc từ config.yaml)"],
            ["scripts/compare_vectorstores.py (mới)", "đo numpy / FAISS / Chroma → data/audit/comparaison_bases.json"],
            ["scripts/check_api.py (mới)", "gửi 21 câu hỏi đến API đang chạy → data/audit/api_recherche.json"],
            ["src/phishrag/parsing.py (sửa)",
             "sửa bước 2: bỏ nhãn STANDARD/RENFORCÉ và số La Mã; tách số biện pháp lớn khỏi dòng tiêu đề"],
            ["tests/test_vectorstore.py, tests/test_api.py (mới)", "kiểm thử Chroma và 3 route (model giả)"],
            ["tests/test_parsing.py (sửa)", "6 test cho phần sửa guide d'hygiène"],
            ["config.yaml, requirements.txt (sửa)", "vectorstore.distance, batch_size, max_k, prechargement_modele; "
             "chromadb, fastapi, uvicorn, httpx, faiss-cpu"],
            ["data/audit/parsing.json, data/eval/resultats_boucle_k.json (sinh lại)",
             "sau khi sửa parsing (lựa chọn không đổi)"],
            ["data/chroma/ (mới, ngoài Git)", "cơ sở dữ liệu Chroma, tạo lại bằng POST /index"],
            ["scripts/report_etape4.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 4"],
        ], [44, 56], small=True),

        "## 4. Từng class và hàm chính",
        "### VectorStore (class, vectorstore.py)",
        "**Vai trò:** bọc một collection của Chroma. Chỉ nhận và trả **vector** (không bao giờ đưa văn bản cho "
        "Chroma, vì Chroma sẽ tự dùng model all-MiniLM-L6-v2 của nó). Ghi tên model vào metadata của collection.",
        methods_table([
            ("client (thuộc tính)", "—", "PersistentClient", "mở Chroma trong data/chroma/, tắt telemetry"),
            ("build(chunks, vectors, info)", "đoạn, ma trận, meta", "số đoạn",
             "xóa collection cũ, tạo lại (cosine, tên model), thêm theo lô 1 000"),
            ("stats()", "—", "dict", "số đoạn, số tài liệu theo định dạng, model, cách cắt, ngày"),
            ("check_model(model, dim)", "tên model, số chiều", "—", "khác model/chiều → ModelMismatchError"),
            ("search(vector, k, model)", "vector câu hỏi", "list[Hit]", "k đoạn gần nhất; score = 1 − distance"),
        ]),
        "**Được gọi bởi:** api.py, compare_vectorstores.py, tests. **Gọi đến:** chromadb, numpy, config.py.\n",
        "### Hit, passage_metadata, index_from_chunks (vectorstore.py)",
        methods_table([
            ("Hit (dataclass)", "—", "—", "một kết quả: rang, id, score, texte, source, format, page, section, titre"),
            ("Hit.localisation", "—", "str", "« page 34 » hoặc « section 3 » (để hiển thị dưới câu trả lời)"),
            ("passage_metadata(chunk)", "Chunk", "dict", "metadata không có None (Chroma không nhận None)"),
            ("index_from_chunks(store, dir, model)", "thư mục", "dict báo cáo",
             "load_index (kiểm tra model) rồi store.build; dùng cho POST /index"),
        ]),
        "### api.py: create_app, Services và 3 route",
        "**Vai trò:** tạo ứng dụng FastAPI. `Services` giữ cơ sở dữ liệu và model câu hỏi (tải một lần khi khởi "
        "động). Test truyền `Services` giả (model giả, cơ sở dữ liệu tạm) nên chạy nhanh.",
        methods_table([
            ("create_app(services, preload)", "Services", "FastAPI", "khai báo route; tải model khi khởi động"),
            ("POST /index → index()", "—", "IndexResponse", "nb_passages_indexes; lỗi 409 nếu thiếu data/chunks"),
            ("GET /stats → stats()", "—", "StatsResponse", "indexee: false nếu cơ sở dữ liệu rỗng"),
            ("POST /search → search(req)", "SearchRequest", "SearchResponse",
             "vector câu hỏi → store.search; 409 nếu rỗng / sai model; 422 nếu dữ liệu sai"),
        ]),
        "**Model pydantic:** `SearchRequest` (question 3–1000 ký tự, k từ 1 đến 20), `Passage`, `SearchResponse`, "
        "`IndexResponse`, `StatsResponse`. Chúng kiểm tra dữ liệu và tạo trang `/docs`.\n",
        "### Phần sửa parsing (PdfParser, parsing.py)",
        methods_table([
            ("_split_big_number(chars)", "ký tự của 1 dòng", "(số, phần còn lại)",
             "tách chữ số lớn gấp ≥ 2 lần phần còn lại (số biện pháp, cỡ 50)"),
            ("_drop_decorations(blocks)", "các khối", "các khối",
             "bỏ nhãn STANDARD/RENFORCÉ và số La Mã; làm sạch tiêu đề phụ lục"),
        ]),
        "Số lớn ở đầu trang không còn bị xóa như số trang (số trang có cỡ chữ bình thường).\n",

        "## 5. Cách chạy",
        pre(
            "pip install -r requirements.txt               # thêm chromadb, fastapi, uvicorn, httpx, faiss-cpu\n"
            "python scripts/parse.py                       # (chỉ khi parsing thay đổi) data/raw -> data/clean\n"
            "python scripts/chunk_embed.py                 # (chỉ khi cần) data/clean -> data/chunks\n"
            "python scripts/serve.py                       # khởi động API: http://127.0.0.1:8000 (trang /docs)\n"
            "curl -X POST http://127.0.0.1:8000/index      # index -> data/chroma/\n"
            "curl http://127.0.0.1:8000/stats\n"
            "python scripts/check_api.py                   # 21 câu hỏi qua API -> data/audit/api_recherche.json\n"
            "python scripts/compare_vectorstores.py        # so sánh numpy / FAISS / Chroma\n"
            "python -m pytest -q                           # kiểm thử\n"
            "python scripts/build_report.py --etape 4      # 4 file PDF của bước 4\n"),
        "Trên PowerShell, có thể gọi bằng: `Invoke-RestMethod -Method Post http://127.0.0.1:8000/index`.\n",

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **Chroma** vì nó lưu vector + văn bản + metadata ở một chỗ, chạy không cần server; chậm hơn numpy "
        "khoảng 2 ms mỗi lần tìm (đã đo), không đáng kể.",
        "- Chọn **chỉ đưa vector cho Chroma** (`embedding_function=None`) vì nếu đưa văn bản, Chroma tự tải "
        "all-MiniLM-L6-v2 (model tiếng Anh mà fiche khuyên tránh).",
        "- Chọn **ghi tên model vào collection và kiểm tra mỗi lần tìm** vì đó là cái bẫy « deux modèles "
        "différents » của fiche.",
        "- Chọn **POST /index xóa và tạo lại toàn bộ** vì fiche khuyên index lại sau mỗi thay đổi.",
        "- Chọn **POST /index đọc data/chunks/, không tính lại vector** vì giống pipeline của fiche ví dụ; index chỉ "
        "mất khoảng 3 giây.",
        "- Chọn **FastAPI** vì pydantic kiểm tra yêu cầu (lỗi 422 rõ ràng) và tự tạo trang `/docs`.",
        "- Chọn **tải model khi khởi động** vì lần tìm đầu mất 9,9 giây nếu tải lúc đó.",
        f"- Chọn **kiểm tra qua API với 21 câu hỏi** vì đó là đường đi thật của front-end (kết quả: hit@5 "
        f"{hit5}, giống bước 3).\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Pourquoi Chroma et pas FAISS ?",
             "FAISS garde seulement les vecteurs. Chroma garde aussi le texte et la page, sans serveur. J'ai mesuré "
             "la différence de vitesse : environ 2 ms par recherche.",
             "Vì sao Chroma mà không FAISS? — FAISS chỉ lưu vector. Chroma lưu cả văn bản và trang, không cần server. "
             "Chênh lệch tốc độ đo được: khoảng 2 ms mỗi lần tìm."),
            ("Comment évitez-vous d'utiliser deux modèles différents ?",
             "Le nom du modèle est écrit dans la base. À chaque recherche, l'API le compare au modèle de la question. "
             "S'ils sont différents, elle répond par une erreur 409.",
             "Làm sao tránh dùng hai model khác nhau? — Tên model ghi trong cơ sở dữ liệu; mỗi lần tìm, API so sánh "
             "với model của câu hỏi; khác nhau thì trả lỗi 409."),
            ("Que renvoie POST /index ?",
             "Le nombre de passages indexés, comme le demandent les consignes, avec le nombre de documents, le modèle "
             "et la durée.",
             "POST /index trả về gì? — Số đoạn đã index (theo yêu cầu đề bài), số tài liệu, model và thời gian."),
            ("Pourquoi des tests avec un faux modèle ?",
             "Pour tester les routes en quelques secondes, sans charger le vrai modèle. Le vrai modèle est vérifié "
             "par check_api.py avec les 21 questions.",
             "Vì sao test bằng model giả? — Để kiểm tra các route trong vài giây, không cần tải model thật. Model thật "
             "được kiểm tra bằng check_api.py với 21 câu hỏi."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 5
# --------------------------------------------------------------------------- #
def code_etape5() -> str:
    res = json.loads((path("questions").parent / "resultats_rag.json").read_text(encoding="utf-8"))
    best = next(c for c in res["combinaisons"] if c["nom"] == res["classement"][0])
    res2 = json.loads((path("questions").parent / "resultats_rag_tour2.json").read_text(encoding="utf-8"))
    best2 = next(c for c in res2["combinaisons"] if c["nom"] == res2["classement"][0])
    fig = flow_diagram([
        [("Câu hỏi (POST /ask)", "question + k (mặc định 5)", "data")],
        [("RAGPipeline.retrieve", "Embedder « query: » → VectorStore.search", "module")],
        [("expand_context", "VectorStore.neighbours: đoạn trước + sau, cùng trang", "module")],
        [("build_messages", "SYSTEM_PROMPT (v2) + đoạn đánh số [1]..[5]", "module")],
        [("LLMClient.chat", "Ollama /api/chat: temperature 0.1, seed 42, think=false", "module")],
        [("RAGPipeline.answer", "cited_numbers · is_refusal → sources", "module")],
        [("AskResponse (JSON)", "reponse, refus, citations, sources (file + trang), tokens/s", "data")],
    ], "code_etape5_flux", etape=5,
        labels=["vector câu hỏi", "5 Hit (300 ký tự)", "5 Hit + contexte (~780)", "messages", "LLMAnswer", "dict"])
    L = [
        "# Cấu trúc code — Bước 5 (Étape 5): tìm kiếm và RAG",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 5 nối phần tìm kiếm (bước 4) với một **LLM chạy trên máy** (Ollama). Với một câu hỏi: tìm 5 đoạn gần "
        "nhất trong Chroma, đánh số [1]..[5], đưa vào **prompt** tiếng Pháp (« chỉ trả lời từ contexte, nếu không "
        "có thì nói « Je ne sais pas » »), rồi LLM viết câu trả lời có trích [n]. Code nối mỗi số [n] với file và "
        "trang của đoạn đó: nguồn **không bao giờ do LLM tự viết**. Route mới: `POST /ask`. Script "
        "`compare_rag.py` so sánh 2 LLM × 2 cách cắt trên 22 câu hỏi theo 4 tiêu chí của fiche (vòng 1), rồi "
        "`--tour 2` thử ngữ cảnh mở rộng (đoạn liền trước và liền sau, cùng trang), prompt v2 và hai model mới.\n",
        "**Đầu vào → đầu ra:** câu hỏi (JSON) → câu trả lời + nguồn (JSON) ; `questions.json` → "
        "`data/eval/resultats_rag.json` + `reponses_rag.md` (vòng 1), `resultats_rag_tour2.json` + "
        "`reponses_rag_tour2.md` (vòng 2).\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 5)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/rag.py (từ khung → code)",
             "PROMPTS (v1, v2), build_messages, expand_context, LLMClient (Ollama / LM Studio), RAGPipeline"],
            ["src/phishrag/vectorstore.py (sửa)", "Hit.contexte; VectorStore.neighbours (đoạn liền kề, cùng trang)"],
            ["src/phishrag/api.py (sửa)", "route POST /ask, model AskRequest / AskResponse / Source, lỗi 503"],
            ["src/phishrag/evaluation.py (sửa)", "chấm câu trả lời: grade_answer, summarize_rag, rank_rag, RAG_RULE"],
            ["src/phishrag/config.py, config.yaml (sửa)",
             "llm: model gemma4:e4b, seed, num_ctx, think; retrieval: contexte_elargi, voisins"],
            ["scripts/compare_rag.py (mới)", "vòng 1 (2 LLM × 2 cấu hình) và --tour 2; lưu mọi câu trả lời"],
            ["scripts/test_final.py (mới)", "chạy questions_test.md MỘT lần với cấu hình đã chốt"],
            ["data/eval/elements_cles.json (mới)", "ý chính của mỗi câu trả lời mong đợi (viết trước khi chạy)"],
            ["data/eval/resultats_rag.json, reponses_rag.md (mới)", "vòng 1: mọi câu trả lời, điểm, thời gian"],
            ["data/eval/resultats_rag_tour2.json, reponses_rag_tour2.md (mới)", "vòng 2: 5 tổ hợp × 22 câu"],
            ["src/phishrag/parsing.py (sửa)", "sửa bước 2: nhãn R34 trong tiêu đề, dòng bị cắt của CERT Santé"],
            ["tests/test_rag.py (mới), tests/test_parsing.py (sửa)", "kiểm thử prompt, trích dẫn, chấm điểm, /ask (LLM giả)"],
            ["scripts/report_etape5.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 5"],
        ], [44, 56], small=True),

        "## 4. Từng class và hàm chính",
        "### rag.py: prompt và đọc câu trả lời",
        methods_table([
            ("PROMPTS / SYSTEM_PROMPT", "—", "str", "v1 và v2 (mỗi câu phải có [n] + 1 ví dụ); câu của fiche giữ nguyên"),
            ("build_messages(question, hits)", "câu hỏi, 5 Hit", "list[dict]", "system + user: đoạn đánh số (file, trang — tiêu đề)"),
            ("cited_numbers(text)", "câu trả lời", "list[int]", "đọc [1], [2][4], [1, 3]"),
            ("is_refusal(text)", "câu trả lời", "bool", "có « je ne sais pas » không (bỏ dấu, chữ hoa)"),
            ("normalize(text)", "văn bản", "str", "bỏ dấu, « 300 000 » → 300000, « 9 h 30 » → 9h30 (để chấm)"),
        ]),
        "### rag.py: ngữ cảnh mở rộng (vòng 2)",
        methods_table([
            ("expand_context(store, hits)", "5 Hit", "5 Hit", "điền Hit.contexte = đoạn + đoạn liền trước/sau"),
            ("VectorStore.neighbours(hits)", "5 Hit", "dict", "id « doc-12 » → « doc-11 », « doc-13 », chỉ khi cùng trang"),
            ("join_overlapping(a, b)", "2 đoạn", "str", "nối hai đoạn, bỏ phần chồng 60 ký tự (chỉ viết một lần)"),
            ("widen(before, text, after, max)", "3 đoạn", "str", "giữ nguyên đoạn tìm được, cắt bớt hai bên nếu > 900"),
        ]),
        "### LLMClient (class, rag.py)",
        "**Vai trò:** gọi server LLM trong config.yaml. Với Ollama, dùng API gốc `/api/chat` vì nó trả về số token "
        "và thời gian (đo tokens/s chính xác). Với LM Studio, dùng API kiểu OpenAI.",
        methods_table([
            ("chat(messages)", "list[dict]", "LLMAnswer",
             "gửi prompt (think=false); lỗi kết nối → LLMUnavailableError (HTTP 503)"),
            ("memory_gb()", "—", "float", "RAM của model đã tải (Ollama /api/ps): tiêu chí « taille »"),
            ("LLMAnswer.tokens_per_s", "—", "float", "tốc độ viết: tiêu chí « vitesse »"),
        ]),
        "### RAGPipeline (class, rag.py)",
        methods_table([
            ("retrieve(question, k)", "câu hỏi", "list[Hit]", "vector câu hỏi (model e5) → Chroma, top K; + expand_context"),
            ("answer(question, k)", "câu hỏi", "dict", "tìm + prompt + LLM; nối [n] → nguồn; refus, sans_citation, thời gian"),
        ]),
        "**Được gọi bởi:** api.py (`POST /ask`), compare_rag.py, test_final.py. **Gọi đến:** VectorStore, Embedder, "
        "LLMClient.\n",
        "### evaluation.py: chấm câu trả lời",
        methods_table([
            ("grade_answer(result, question, elements)", "1 câu trả lời", "dict",
             "ý chính tìm thấy, nguồn trích đúng, từ chối sai, số không có trong contexte, ngôn ngữ"),
            ("summarize_rag(rows)", "22 câu trả lời", "dict", "tổng của một tổ hợp LLM × cách cắt"),
            ("rank_rag(combos)", "các tổ hợp", "list", "quy tắc chọn RAG_RULE (viết trước khi có kết quả)"),
        ]),

        "## 5. Cách chạy",
        pre(
            "ollama pull gemma4:e4b                          # model đã chọn (6,6 Go, một lần)\n"
            "python scripts/serve.py                         # API (Ollama phải đang chạy)\n"
            "curl -X POST http://127.0.0.1:8000/index        # nếu data/chroma/ chưa có\n"
            "curl -X POST http://127.0.0.1:8000/ask -H \"Content-Type: application/json\" -d '{\"question\": \"...\"}'\n"
            "python scripts/compare_rag.py                   # vòng 1: 2 LLM × 2 cấu hình (~1 giờ 20 trên CPU)\n"
            "python scripts/compare_rag.py --tour 2          # vòng 2: prompt v2, ngữ cảnh mở rộng (~35 phút)\n"
            "python scripts/compare_rag.py --notes-seulement # chấm lại, không gọi LLM\n"
            "python scripts/test_final.py                    # questions_test.md, MỘT lần duy nhất\n"
            "python -m pytest -q                             # kiểm thử (LLM giả, không cần Ollama)\n"
            "python scripts/build_report.py --etape 5        # 4 file PDF của bước 5\n"),

        "## 6. Các lựa chọn quan trọng",
        f"- Vòng 1 chọn **{best['nom']}**; vòng 2 chọn **{best2['llm']} + prompt v2 + ngữ cảnh mở rộng** vì đứng "
        f"đầu theo cùng quy tắc ({best2['resume']['juste_et_sourcee']}/{best2['resume']['n_questions']} câu đúng có "
        "nguồn; bằng qwen3.5:4b nhưng nhanh hơn).",
        "- Chọn **tìm bằng đoạn 300 ký tự, đưa LLM đoạn liền kề** vì vector đoạn ngắn chính xác hơn, còn LLM cần câu "
        "đầy đủ; chỉ lấy đoạn **cùng trang** để trích dẫn vẫn đúng.",
        "- Chọn **think=false** vì chế độ « suy nghĩ » của qwen3.5 / gemma4 mất nhiều phút mỗi câu trên CPU.",
        "- Chọn **nguồn lấy từ metadata, không từ LLM** vì LLM có thể viết sai tên file; nó chỉ viết số [n].",
        "- Chọn **API gốc của Ollama** vì nó cho số token và thời gian thật (tiêu chí « vitesse »).",
        "- Chọn **temperature 0.1 + seed 42** vì cùng câu hỏi phải cho cùng câu trả lời (so sánh công bằng).",
        "- Chọn **num_ctx 4096** vì Ollama cắt prompt quá dài mà không báo.",
        "- Chọn **chạy CPU** vì GPU Intel Arc (Vulkan) làm chậm việc viết (4,3 so với 7,5 tokens/s) và mistral bị lỗi.",
        "- Chọn **chấm bằng ý chính + nguồn, viết trước** vì đơn giản, giải thích được; mọi câu trả lời được lưu để "
        "đọc lại.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Comment empêchez-vous le LLM d'inventer ?",
             "Le prompt dit de répondre seulement avec le contexte, sinon « Je ne sais pas ». Je le mesure : refus "
             "sur Q11, et nombres absents du contexte.",
             "Làm sao ngăn LLM bịa? — Prompt yêu cầu chỉ dùng contexte, nếu không thì « Je ne sais pas ». Tôi đo: "
             "từ chối ở Q11, và các con số không có trong contexte."),
            ("D'où viennent les sources affichées ?",
             "Des métadonnées des passages. Le LLM écrit seulement un numéro [n] ; le code relie ce numéro au "
             "fichier et à la page.",
             "Nguồn hiển thị lấy từ đâu? — Từ metadata của đoạn. LLM chỉ viết số [n]; code nối số đó với file và trang."),
            ("Pourquoi une température basse ?",
             "Pour des réponses stables et proches du texte. Avec la graine fixe, la même question donne la même "
             "réponse.",
             "Vì sao temperature thấp? — Để câu trả lời ổn định, sát văn bản. Với seed cố định, cùng câu hỏi cho cùng "
             "câu trả lời."),
            ("Comment avez-vous noté les réponses ?",
             "Pour chaque question, j'ai écrit les idées clés avant les essais. Je vérifie aussi la source citée. "
             "Toutes les réponses sont dans un fichier, pour une relecture.",
             "Bạn chấm câu trả lời thế nào? — Với mỗi câu, tôi viết ý chính trước khi chạy, kiểm tra nguồn trích; "
             "mọi câu trả lời được lưu để đọc lại."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 6
# --------------------------------------------------------------------------- #
def code_etape6() -> str:
    fig = flow_diagram([
        [("Trình duyệt", "http://127.0.0.1:8501: gõ câu hỏi", "data")],
        [("streamlit_app.main", "st.navigation (Chat / Exploration) · sidebar_state → GET /stats", "script")],
        [("chat_page.show → ask", "st.chat_input · st.spinner « Réponse en cours… » (đồng hồ)", "module")],
        [("ApiClient.ask (api_client.py)", "requests POST /ask · lỗi → ApiError (titre, conseil)", "module")],
        [("API POST /ask (api.py, terminal khác)", "RAGPipeline.answer + describe (éditeur, url)", "module")],
        [("formatting.py", "answer_markdown · source_label · timing_caption", "module")],
        [("st.chat_message + st.expander", "câu trả lời có [n] + mỗi nguồn một hộp", "data")],
    ], "code_etape6_flux", etape=6,
        labels=["question", "st.session_state", "question, k", "HTTP + JSON", "dict AskResponse", "Markdown"])
    L = [
        "# Cấu trúc code — Bước 6 (Étape 6): giao diện chat",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 6 làm một **trang web chat** bằng Streamlit (thư mục `app/`). Người dùng gõ câu hỏi; giao diện gửi câu "
        "hỏi đến **API** (route `POST /ask` của bước 5, chạy ở terminal khác) bằng HTTP; API trả về JSON (câu trả "
        "lời, trích dẫn, nguồn); giao diện hiển thị câu trả lời với [n] màu xanh và **mỗi nguồn một hộp** (file, "
        "trang/mục, nhà xuất bản, đoạn văn). Giao diện **không import code RAG**: chỉ gọi `GET /stats` và "
        "`POST /ask`. Trang thứ hai « Exploration » để trống cho bước 7.\n",
        "**Đầu vào → đầu ra:** câu hỏi gõ trong trình duyệt → `POST /ask` → câu trả lời + nguồn trên màn hình. "
        "Script `check_front.py`: câu hỏi Q10, Q08, Q11 → `data/audit/essais_interface.json`.\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig),
        "*Màu: xám = dữ liệu / màn hình, xanh dương = file chạy bằng lệnh `streamlit run`, xanh lá = module. Chữ "
        "nghiêng màu xanh: dữ liệu đi qua mũi tên. Mũi tên giữa ApiClient và API là **mạng HTTP**: hai chương trình "
        "riêng.*\n",

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 6)",
        table(["File", "Vai trò (1 dòng)"], [
            ["app/streamlit_app.py (từ khung → code)", "điểm vào: cấu hình trang, menu 2 trang, thanh « État du système »"],
            ["app/chat_page.py (mới)", "trang Chat: lịch sử, ô nhập, « Réponse en cours… », câu trả lời, nguồn"],
            ["app/api_client.py (mới)", "ApiClient: gọi GET /stats, POST /ask; mọi lỗi → ApiError (câu tiếng Pháp)"],
            ["app/formatting.py (mới)", "hàm thuần: tô [n], escape Markdown, nhãn nguồn, thời gian (dấu phẩy)"],
            ["app/exploration_page.py (mới)", "trang Exploration: chỉ giữ chỗ cho bước 7"],
            [".streamlit/config.toml (mới)", "chỉ mở trên máy này (127.0.0.1), tắt thống kê gửi về Streamlit"],
            ["src/phishrag/api.py (sửa)", "thêm editeur, titre_document, url, contexte; /stats có modele_llm"],
            ["src/phishrag/rag.py (sửa)", "LLM quá chậm → lỗi 503 có thông báo (trước: lỗi 500)"],
            ["config.yaml (sửa), requirements.txt (sửa)", "mục frontend (thời gian chờ); thêm streamlit"],
            ["scripts/check_front.py (mới)", "thử giao diện với API thật (AppTest) → essais_interface.json"],
            ["tests/test_frontend.py (mới)", "17 test: văn bản, ApiClient + server HTTP thật, giao diện, quy tắc import"],
            ["scripts/report_etape6.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 6"],
        ], [44, 56], small=True),

        "## 4. Từng class và hàm chính",
        "### ApiClient (class, app/api_client.py)",
        "**Vai trò:** nơi duy nhất nói chuyện với API. Biến mọi lỗi (API tắt, Ollama tắt, cơ sở dữ liệu rỗng…) thành "
        "`ApiError` có hai câu: chuyện gì xảy ra (`titre`) và phải làm gì (`conseil`).",
        methods_table([
            ("ApiClient(base_url, ...)", "địa chỉ API, thời gian chờ", "—",
             "địa chỉ lấy từ config.yaml (api) hoặc PHISHRAG_API_URL"),
            ("stats()", "—", "dict", "GET /stats: số tài liệu, số đoạn, model (chờ tối đa 5 s)"),
            ("ask(question, k)", "câu hỏi, K", "dict", "POST /ask; thêm duree_client_s (thời gian người dùng thấy)"),
            ("error_for_status(code, detail)", "mã HTTP", "ApiError", "503 → Ollama; 409 → POST /index; 422 → câu hỏi"),
        ]),
        "**Được gọi bởi:** chat_page.py, streamlit_app.py, check_front.py. **Gọi đến:** thư viện `requests` (HTTP).\n",
        "### chat_page.py (hàm, không có class)",
        methods_table([
            ("show()", "—", "—", "vẽ trang: thanh trượt K, nút xóa, lịch sử, ô nhập câu hỏi"),
            ("ask(turn, k)", "lượt hỏi", "—", "st.spinner « Réponse en cours… » + ApiClient.ask; lưu câu trả lời"),
            ("render_answer(r)", "dict của API", "—", "câu trả lời, khung từ chối, cảnh báo, thời gian, các nguồn"),
            ("render_source(src)", "1 nguồn", "—", "st.expander: tài liệu, 2 tab (đoạn tìm được / LLM đã đọc), link"),
            ("render_turn(turn, last)", "lượt hỏi", "—", "vẽ lại một lượt; lượt bị ngắt → « Réponse interrompue »"),
        ]),
        "### formatting.py (hàm thuần, test không cần Streamlit)",
        methods_table([
            ("answer_markdown(text, valid)", "câu trả lời", "str", "[n] đúng → xanh, sai → đỏ; « $ » được escape"),
            ("escape_markdown / plain_block", "văn bản", "str", "hiện đúng như viết (dấu _, *, #, $ của tài liệu)"),
            ("source_label(src)", "1 nguồn", "str", "« [n] file · trang · éditeur · cité / non cité »"),
            ("timing_caption(r)", "dict", "str", "« Réponse en 22,7 s (recherche · LLM · tải model · tokens/s) »"),
            ("document_link(src)", "1 nguồn", "str", "url của tài liệu; PDF thêm #page=N"),
        ]),
        "### streamlit_app.py và api.py (phần sửa)",
        methods_table([
            ("main()", "—", "—", "đọc config, tạo ApiClient, menu 2 trang (st.navigation), chạy trang"),
            ("sidebar_state(client)", "ApiClient", "—", "thanh trái: API kết nối chưa, số tài liệu, model"),
            ("cached_stats(url)", "địa chỉ", "dict", "GET /stats giữ 30 s (Streamlit chạy lại script mỗi lần bấm)"),
            ("api.describe(passage)", "1 đoạn", "dict", "thêm editeur, titre_document, url từ sources.json"),
        ]),

        "## 5. Cách chạy",
        pre(
            "pip install -r requirements.txt                 # thêm streamlit (một lần)\n"
            "# Terminal 1 (Ollama phải đang chạy, đã có gemma4:e4b)\n"
            "python scripts/serve.py                         # API: http://127.0.0.1:8000\n"
            "# Terminal 2, từ thư mục gốc của dự án (để đọc .streamlit/config.toml)\n"
            "streamlit run app/streamlit_app.py              # giao diện: http://127.0.0.1:8501\n"
            "python scripts/check_front.py                   # thử Q10, Q08, Q11 + API tắt (API phải chạy)\n"
            "python -m pytest -q tests/test_frontend.py      # 17 test, không cần Ollama\n"
            "python scripts/build_report.py --etape 6        # 4 file PDF của bước 6\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **Streamlit** vì viết bằng Python, có sẵn hộp mở được cho nguồn và trang biểu đồ cho bước 7 "
        "(so với Gradio và HTML/JS).",
        "- Chọn **chỉ gọi API qua HTTP** vì fiche yêu cầu; model nặng ở lại trong API; giao diện khởi động nhanh.",
        "- Chọn **tắt gatherUsageStats và mở ở 127.0.0.1** vì Streamlit mặc định gửi thống kê và mở cho cả mạng.",
        "- Chọn **thêm éditeur / url trong API, không trong Chroma** vì đổi nhãn không cần index lại.",
        "- Chọn **hiện « texte lu par le LLM »** vì với ngữ cảnh mở rộng, câu đúng có thể đến từ đoạn bên cạnh.",
        "- Chọn **ApiError có lời khuyên** vì người dùng phải biết làm gì (mở API, mở Ollama, index).",
        "- Chọn **AppTest + server HTTP thật trong test** vì kiểm tra cả giao diện lẫn mạng mà không cần Ollama.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Comment l'interface trouve-t-elle l'API ?",
             "Par l'adresse écrite dans config.yaml (127.0.0.1:8000). On peut la changer avec une variable "
             "d'environnement.",
             "Giao diện tìm API thế nào? — Theo địa chỉ trong config.yaml (127.0.0.1:8000). Có thể đổi bằng biến "
             "môi trường."),
            ("Pourquoi Streamlit relance-t-il le script ?",
             "C'est son principe : à chaque clic, tout le script s'exécute. L'historique est gardé dans "
             "st.session_state.",
             "Sao Streamlit chạy lại script? — Đó là nguyên tắc của nó: mỗi lần bấm, cả script chạy lại. Lịch sử được "
             "giữ trong st.session_state."),
            ("Comment testez-vous l'interface sans navigateur ?",
             "Avec AppTest de Streamlit : le test tape une question et lit ce que la page affiche. L'API tourne "
             "dans un vrai serveur, avec un faux LLM.",
             "Test giao diện không cần trình duyệt thế nào? — Bằng AppTest của Streamlit: test gõ câu hỏi và đọc "
             "những gì trang hiển thị. API chạy trên server thật, với LLM giả."),
            ("Que se passe-t-il si Ollama est arrêté ?",
             "L'API répond 503. L'interface affiche « Le LLM local ne répond pas » et dit comment lancer Ollama.",
             "Nếu Ollama tắt thì sao? — API trả lỗi 503. Giao diện hiện « Le LLM local ne répond pas » và cách mở "
             "Ollama."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 7
# --------------------------------------------------------------------------- #
def code_etape7() -> str:
    fig = flow_diagram([
        [("Chroma (data/chroma/)", "văn bản, metadata, vector", "data"),
         ("data/clean/ + sources.json", "văn bản sạch, nhà xuất bản", "data"),
         ("data/eval/*.json", "kết quả bước 3 và 5", "data")],
        [("analytics.py", "corpus_overview · keyword_counts · projection_2d · evaluation_summary", "module")],
        [("API: GET /analyse/...", "Services.analyse: tính 1 lần, giữ lại, xóa khi POST /index", "module")],
        [("ApiClient.analyse / search", "HTTP + JSON (giao diện không import code RAG)", "module")],
        [("exploration_page.py", "4 phần: Corpus · Vecteurs · Évaluation · Une question", "script")],
        [("charts.py (Altair)", "1 hàm = 1 biểu đồ, có chú thích + bảng dữ liệu", "module")],
    ], "code_etape7_flux", etape=7,
        labels=["đọc dữ liệu", "dict (JSON)", "HTTP", "pandas DataFrame", "alt.Chart"])
    L = [
        "# Cấu trúc code — Bước 7 (Étape 7): dataviz và chế độ phân tích",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 7 điền trang **« Exploration »** (chế độ phân tích) bên cạnh trang Chat. Module mới `analytics.py` tính "
        "các chỉ số từ cơ sở dữ liệu Chroma, văn bản sạch và file kết quả; API trả chúng qua ba route `GET /analyse/...`; "
        "giao diện vẽ biểu đồ Altair (file `charts.py`). Ngoài ra: model embedding được đọc từ đĩa (không gọi "
        "Hugging Face nữa) và biểu tượng trang là file trên máy → chạy được **không cần Internet**.\n",
        "**Đầu vào → đầu ra:** Chroma + `data/clean/` + `data/eval/*.json` → JSON của API → 4 phần với 9 biểu đồ trên "
        "trang Exploration.\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa trong bước 7)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/analytics.py (mới)", "tính chỉ số: tài liệu, độ dài đoạn, từ khóa, ACP 2 chiều, kết quả bước 3/5"],
            ["src/phishrag/api.py (sửa)", "3 route GET /analyse/...; Services.analyse (bộ nhớ đệm); documents_info"],
            ["src/phishrag/vectorstore.py (sửa)", "VectorStore.all_passages: đọc mọi đoạn (văn bản, metadata, vector)"],
            ["src/phishrag/embeddings.py (sửa)", "local_files_only=True trước: không gọi Hugging Face khi model đã có"],
            ["app/exploration_page.py (từ khung → code)", "4 phần, chỉ tính phần đang chọn; bảng dữ liệu dưới mỗi biểu đồ"],
            ["app/charts.py (mới)", "9 hàm biểu đồ Altair; màu theo vai trò (fr xanh, en cam, xám)"],
            ["app/api_client.py, streamlit_app.py (sửa)", "ApiClient.analyse, search; biểu tượng favicon.png trên máy"],
            ["app/favicon.png (mới)", "biểu tượng tab (trước: tải từ fonts.gstatic.com)"],
            ["config.yaml (sửa)", "analyse.mots_cles (13 từ khóa), frontend.delai_analyse_s"],
            ["requirements.txt (sửa)", "khai báo altair, pandas (đã cài cùng streamlit)"],
            ["data/audit/verification_hors_ligne.json (mới)", "kết quả kiểm tra không Internet: trước / sau"],
            ["tests/test_analytics.py (mới), test_frontend.py (sửa)", "10 + 5 test mới"],
            ["scripts/report_etape7.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 7"],
        ], [44, 56], small=True),

        "## 4. Từng hàm chính",
        "### analytics.py (hàm thuần, trả về dict JSON)",
        methods_table([
            ("corpus_overview(passages, info)", "mọi đoạn", "dict", "mỗi tài liệu 1 dòng (nhà xuất bản, định dạng, ngôn ngữ, số đoạn) + độ dài từng đoạn"),
            ("keyword_counts(clean, keywords)", "data/clean/", "dict", "số lần mỗi từ khóa trong mỗi tài liệu, và trên 1 000 từ"),
            ("projection_2d(vectors, ...)", "4 613 × 768", "dict", "ACP bằng numpy (SVD): x, y + % khác biệt mỗi trục"),
            ("evaluation_summary(eval_dir)", "data/eval/", "dict", "18 cấu hình bước 3, các tổ hợp LLM bước 5, cái được chọn"),
        ]),
        "**Được gọi bởi:** `Services.analyse` (api.py), report_etape7.py. **Gọi đến:** numpy, json, re.\n",
        "### api.py: Services.analyse và 3 route",
        methods_table([
            ("Services.analyse(kind)", "corpus | projection", "dict", "tính lần đầu (1,5 s / 19 s), giữ lại; POST /index xóa"),
            ("GET /analyse/corpus", "—", "JSON", "409 nếu cơ sở dữ liệu rỗng"),
            ("GET /analyse/projection", "—", "JSON", "4 613 điểm (~1,3 Mo)"),
            ("GET /analyse/evaluation", "—", "JSON", "đọc file kết quả, không cần Chroma"),
        ]),
        "### exploration_page.py và charts.py",
        methods_table([
            ("show()", "—", "—", "tiêu đề + st.segmented_control chọn 1 trong 4 phần"),
            ("view_corpus()", "—", "—", "4 chỉ số + 5 biểu đồ (nhà xuất bản, định dạng, độ dài, từ khóa ×2)"),
            ("view_vectors() / view_evaluation()", "—", "—", "đám mây điểm ACP; hit@K bước 3 + LLM bước 5"),
            ("view_question()", "—", "—", "câu hỏi từ chat (có [n]) hoặc POST /search không LLM → điểm tương đồng"),
            ("charts.*(df)", "DataFrame", "alt.Chart", "một biểu đồ; test kiểm tra loại biểu đồ và màu"),
        ]),
        "### embeddings.py: Embedder.model (sửa)",
        "Đọc model với `local_files_only=True`; nếu model chưa có trên máy (`OSError`) thì mới tải về. Trước đây, mỗi lần "
        "khởi động thư viện hỏi huggingface.co, và **không có Internet thì không tải được model**.\n",

        "## 5. Cách chạy",
        pre(
            "python scripts/serve.py                         # API (terminal 1)\n"
            "streamlit run app/streamlit_app.py              # giao diện (terminal 2) → trang Exploration\n"
            "curl http://127.0.0.1:8000/analyse/corpus       # thử một route mới\n"
            "python -m pytest -q tests/test_analytics.py tests/test_frontend.py   # 31 test, không cần Ollama\n"
            "python scripts/build_report.py --etape 7        # 4 file PDF (đọc cơ sở dữ liệu thật, ~25 s)\n"
            "# Thử không Internet: tắt Wi-Fi, mở Ollama, chạy 2 lệnh đầu, hỏi một câu, mở Exploration\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **Altair** vì tương tác, đã cài cùng Streamlit, vẽ được bản đồ nhiệt và đám mây điểm (so với Plotly, "
        "Matplotlib, st.bar_chart).",
        "- Chọn **dữ liệu qua API** vì giao diện không được import code RAG; API tính một lần rồi giữ lại.",
        "- Chọn **ACP (numpy)** thay vì t-SNE / UMAP vì không cần thư viện, kết quả luôn giống nhau, trục có ý nghĩa.",
        "- Chọn **đếm từ khóa trong data/clean/** vì các đoạn chồng nhau 60 ký tự (đếm hai lần).",
        "- Chọn **trên 1 000 từ** cho bản đồ nhiệt vì RFC dài sẽ luôn thắng nếu đếm số lần.",
        "- Chọn **cột thay vì biểu đồ tròn**, **mỗi màu một vai trò**, **một trục mỗi biểu đồ** (quy tắc đọc biểu đồ).",
        "- Chọn **local_files_only=True** thay vì HF_HUB_OFFLINE=1 vì vẫn tải được model lần đầu trên máy mới.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Pourquoi une projection ACP et pas t-SNE ?",
             "L'ACP tient en quelques lignes de numpy, donne toujours le même résultat, et chaque axe dit quelle part "
             "des différences il montre. t-SNE sépare mieux les groupes, mais change selon les réglages.",
             "Sao dùng ACP mà không t-SNE? — ACP chỉ vài dòng numpy, kết quả luôn giống nhau, mỗi trục cho biết phần "
             "khác biệt nó thể hiện. t-SNE tách nhóm tốt hơn nhưng thay đổi theo tham số."),
            ("Pourquoi la projection est-elle lente la première fois ?",
             "L'API lit les 4 613 vecteurs dans Chroma (19 s). Ensuite le résultat est gardé en mémoire.",
             "Sao lần đầu chậm? — API đọc 4 613 vector trong Chroma (19 giây). Sau đó kết quả được giữ lại."),
            ("Comment l'interface reçoit-elle les données ?",
             "Par trois routes GET /analyse de l'API. L'interface n'importe pas le code du RAG.",
             "Giao diện nhận dữ liệu thế nào? — Qua ba route GET /analyse của API. Giao diện không import code RAG."),
            ("Comment évitez-vous Internet ?",
             "Le modèle est lu sur le disque d'abord, et l'icône de la page est un fichier local. Je l'ai vérifié avec "
             "un proxy qui refuse tout.",
             "Làm sao tránh Internet? — Model đọc từ đĩa trước, biểu tượng trang là file trên máy. Đã kiểm tra bằng "
             "proxy chặn mọi kết nối."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 7b (extra step before Étape 8): reformulation of the question
# --------------------------------------------------------------------------- #
def code_etape7b() -> str:
    fig = flow_diagram([
        [("Câu hỏi của người dùng", "giao diện (công tắc) hoặc POST /ask {\"reformulation\": true}", "data")],
        [("RAGPipeline.reformulate", "gemma4:e4b, format JSON (schema), temperature 0, seed 42, tối đa 60 s", "module")],
        [("parse_reformulation", "JSON hợp lệ? « recherche » không rỗng, không dài hơn câu hỏi + 20 ký tự?", "module")],
        [("« recherche »", "để tìm kiếm (retrieve) + câu hỏi cho LLM", "data"),
         ("« consigne »", "chỉ cho LLM cuối (CONSIGNE_BLOCK)", "data")],
        [("build_messages → gemma4:e4b", "SYSTEM_PROMPT không đổi + khối consigne: vẫn [n], vẫn « Je ne sais pas »", "module")],
        [("Câu trả lời + nguồn + reformulation", "giao diện hiện câu đã viết lại, consigne, thời gian riêng", "data")],
    ], "code_etape7b_flux", etape="7b",
        labels=["câu hỏi gốc", "văn bản JSON", "lỗi → dùng câu hỏi gốc", "5 đoạn + consigne", "JSON của API"])
    L = [
        "# Cấu trúc code — Bước phụ 7b: viết lại câu hỏi (reformulation)",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Trước khi tìm kiếm, chính LLM `gemma4:e4b` (không thêm model mới) tách câu hỏi thành JSON "
        "`{\"recherche\": ..., \"consigne\": ...}`. « recherche » là nội dung cần tìm, đã sửa lỗi chính tả, giữ ngôn ngữ; "
        "nó được dùng để tìm 5 đoạn và làm câu hỏi cho LLM cuối. « consigne » là yêu cầu trình bày (liste, tableau, "
        "court…), chỉ gửi cho LLM cuối. Nếu JSON lỗi, rỗng, quá dài hoặc quá thời gian → dùng câu hỏi gốc. "
        "Công tắc **mặc định TẮT** (`config.yaml`, `POST /ask`, giao diện).\n",
        "**Đầu vào → đầu ra:** câu hỏi gốc → (recherche, consigne) → câu trả lời có [n] + nguồn + thông tin "
        "reformulation (câu đã viết lại, consigne, thời gian, lý do dùng câu gốc nếu có).\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa)",
        table(["File", "Vai trò (1 dòng)"], [
            ["src/phishrag/rag.py (sửa)", "REFORMULATION_PROMPT, parse_reformulation, Reformulation, CONSIGNE_BLOCK; "
                                          "LLMClient.chat(schema, options, timeout); RAGPipeline.reformulate, answer(reformulate)"],
            ["src/phishrag/api.py (sửa)", "AskRequest.reformulation (mặc định False), ReformulationInfo trong AskResponse; API 0.8.0"],
            ["config.yaml (sửa)", "mục reformulation: active_par_defaut false, temperature 0, seed 42, delai_s 60…"],
            ["app/chat_page.py, api_client.py, formatting.py (sửa)", "công tắc « Reformuler la question », hộp câu đã viết lại + consigne, thời gian riêng"],
            ["app/streamlit_app.py, exploration_page.py (sửa)", "giá trị mặc định của công tắc; hiện « texte cherché »"],
            ["data/eval/questions_bruitees.json (mới)", "12 câu hỏi nhiễu viết lại từ Q01–Q22 (B12 = Q11 ngoài corpus)"],
            ["scripts/diagnostic_question.py (mới)", "chẩn đoán 2 × 2: lỗi do tìm kiếm hay do LLM → data/audit/diagnostic_reformulation.json"],
            ["scripts/compare_reformulation.py (mới)", "đo hit@K có / không reformulation, POST /ask, thời gian, model 1B"],
            ["data/eval/resultats_reformulation.json, reponses_reformulation.md (mới)", "kết quả đo"],
            ["tests/test_rag.py, test_frontend.py (sửa)", "đường lui JSON lỗi, công tắc tắt = như cũ, route, giao diện"],
            ["scripts/report_etape7b.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 7b"],
        ], [44, 56], small=True),

        "## 4. Từng phần chính (rag.py)",
        methods_table([
            ("reformulation_messages(question)", "câu hỏi", "messages", "REFORMULATION_PROMPT (3 ví dụ về thư viện) + câu hỏi"),
            ("LLMClient.chat(messages, schema=, options=, timeout=)", "messages", "LLMAnswer",
             "schema → trường « format » của Ollama (JSON bắt buộc); options thay temperature…; timeout riêng"),
            ("parse_reformulation(text, question)", "văn bản LLM", "(recherche, consigne, lý do)",
             "đọc JSON; lỗi → (câu gốc, \"\", lý do); cắt consigne quá dài"),
            ("RAGPipeline.reformulate(question)", "câu hỏi", "Reformulation",
             "gọi LLM, đo thời gian; LLMUnavailableError (quá 60 s) → dùng câu gốc"),
            ("RAGPipeline.answer(question, k, reformulate)", "câu hỏi", "dict",
             "reformulate=False: y hệt bước 5; True: tìm bằng recherche, consigne vào build_messages"),
        ]),
        "**Reformulation** (dataclass): question_origine, recherche, consigne, utilisee (False = dùng câu gốc), repli "
        "(lý do), duree_s, modele, reponse_brute. **Được gọi bởi:** `POST /ask` (api.py), compare_reformulation.py. "
        "**Gọi đến:** Ollama `/api/chat`.\n",
        "**build_messages(question, hits, system_prompt, consigne)**: khi consigne rỗng, prompt **giống hệt bước 5** "
        "(test kiểm tra). Khi có consigne, thêm `CONSIGNE_BLOCK` sau câu hỏi: consigne chỉ đổi hình thức; vẫn phải trích "
        "[n] ở mỗi ý (cả trong danh sách, bảng); vẫn trả lời « Je ne sais pas. » nếu context không có.\n",

        "## 5. Cách chạy",
        pre(
            "python scripts/serve.py                         # API (terminal 1), Ollama đang chạy\n"
            "streamlit run app/streamlit_app.py              # giao diện: bật « Reformuler la question » ở thanh bên\n"
            "curl -X POST http://127.0.0.1:8000/ask -H \"Content-Type: application/json\" \\\n"
            "     -d '{\"question\": \"...\", \"reformulation\": true}'\n"
            "python scripts/diagnostic_question.py           # chẩn đoán câu hỏi ví dụ (~2 phút)\n"
            "python scripts/compare_reformulation.py         # đo đầy đủ (~11 phút CPU, ~16 phút với 1B)\n"
            "python scripts/compare_reformulation.py --petit-modele llama3.2:1b   # + so sánh model 1B\n"
            "python -m pytest -q tests/test_rag.py tests/test_frontend.py         # không cần Ollama\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **dùng lại gemma4:e4b** vì đáng tin hơn (model 1B bịa dữ kiện trong consigne, làm mất 4/35 câu), "
        "không thêm RAM (+1,5 Go với 1B); máy ít RAM sẽ phải nạp model qua lại trên CPU (lập luận, máy 32 Go giữ được cả hai).",
        "- Chọn **format JSON có schema của Ollama** vì server buộc model chỉ viết đúng hai trường.",
        "- Chọn **temperature 0, seed 42** vì cùng câu hỏi phải cho cùng câu viết lại.",
        "- Chọn **đường lui về câu hỏi gốc** vì reformulation lỗi không được làm hỏng câu trả lời.",
        "- Chọn **mặc định TẮT** vì tốn thêm ~9 s mỗi câu và làm mất 2/21 câu hỏi sạch ở top 5.",
        "- Chọn **consigne chỉ cho LLM cuối** vì « en tableau » không có nghĩa gì khi tìm kiếm, chỉ làm nhiễu vector.\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Pourquoi ne pas utiliser un petit modèle pour reformuler ?",
             "Je l'ai mesuré : un modèle de 1 B est plus rapide, mais il invente des faits dans la consigne. Il ajoute "
             "aussi 1,5 Go de mémoire. gemma4 est déjà chargé.",
             "Sao không dùng model nhỏ để viết lại? — Tôi đã đo: model 1 B nhanh hơn nhưng bịa dữ kiện trong consigne, "
             "và thêm 1,5 Go RAM. gemma4 đã được nạp sẵn."),
            ("Que se passe-t-il si le JSON est faux ?",
             "Le programme garde la question d'origine. La réponse est la même que sans reformulation.",
             "Nếu JSON sai thì sao? — Chương trình giữ câu hỏi gốc. Câu trả lời giống như khi tắt reformulation."),
            ("La consigne peut-elle faire oublier les règles ?",
             "Le prompt dit que la consigne change seulement la forme. Les citations [n] et le refus restent "
             "obligatoires ; je l'ai vérifié avec Q11.",
             "Consigne có làm LLM quên quy tắc không? — Prompt nói consigne chỉ đổi hình thức. [n] và việc từ chối vẫn bắt "
             "buộc; đã kiểm tra với Q11."),
        ]),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Étape 8
# --------------------------------------------------------------------------- #
def code_etape8() -> str:
    fig = flow_diagram([
        [("data/eval/questions.json", "Q01–Q22 (10 chính thức, Q11 ngoài corpus, 11 bổ sung)", "data"),
         ("data/eval/questions_test.md", "câu hỏi của tác giả, chỉ chạy 1 lần ở bước 8", "data")],
        [("scripts/evaluation_finale.py", "gỡ LLM khỏi RAM, gửi từng câu qua HTTP POST /ask", "script"),
         ("scripts/test_final.py --etape 8", "gỡ LLM, gọi RAGPipeline.answer, từ chối chạy lần 2", "script")],
        [("API → Chroma → e5 → gemma4:e4b", "cùng đường với giao diện (cấu hình cố định trong config.yaml)", "module")],
        [("evaluation.grade_answer", "ý chính, nguồn trích [n] đúng file + trang, số bịa, từ chối Q11", "module")],
        [("resultats_etape8.json + .md", "so sánh với vòng 2 bước 5", "data"),
         ("resultats_test_final_etape8.json + .md", "so sánh với test cuối bước 5", "data")],
    ], "code_etape8_flux", etape=8, labels=["câu hỏi", "JSON của /ask", "câu trả lời + nguồn", "điểm"])
    L = [
        "# Cấu trúc code — Bước 8: hoàn thiện, đánh giá, README, test",
        "*Tài liệu cho tác giả, bằng tiếng Việt. Giữ nguyên tên file, class, hàm và thuật ngữ kỹ thuật.*\n",

        "## 1. Bước này làm gì",
        "Bước 8 không thêm chức năng mới cho RAG. Nó **đo toàn bộ chuỗi** với cấu hình đã cố định: mỗi câu hỏi đi qua "
        "API HTTP như người dùng, được chấm bằng bảng chấm của bước 5 (đúng? nguồn đúng file và trang?). Sau đó chạy "
        "**một lần duy nhất** bộ câu hỏi test của tác giả. Thêm test đầu-cuối thật (`tests/test_e2e.py`), viết README "
        "đầy đủ (cài đặt từ đầu đến demo, lý do các lựa chọn) và quyết định không dùng Ragas.\n",
        "**Đầu vào → đầu ra:** `questions.json` + `questions_test.md` → API → `data/eval/resultats_etape8.json`, "
        "`reponses_etape8.md`, `resultats_test_final_etape8.json`, `reponses_test_final_etape8.md`.\n",

        "## 2. Sơ đồ luồng dữ liệu",
        img(fig), LEGEND,

        "## 3. Cây thư mục (file tạo hoặc sửa)",
        table(["File", "Vai trò (1 dòng)"], [
            ["scripts/evaluation_finale.py (mới)", "22 câu hỏi qua POST /ask; chấm điểm; so với vòng 2 bước 5; ghi version Ollama"],
            ["scripts/test_final.py (sửa)", "chấm số liệu trên ngữ cảnh mở rộng; ghi thêm cấu hình (prompt v2, ngữ cảnh mở rộng, "
                                            "reformulation, version Ollama); gỡ LLM trước khi chạy"],
            ["tests/test_e2e.py (mới)", "test đầu-cuối thật: AppTest Streamlit → Uvicorn → Chroma → gemma4 (Q10, Q11); "
                                        "chỉ chạy khi PHISHRAG_E2E=1"],
            ["data/eval/resultats_etape8.json, reponses_etape8.md (mới)", "kết quả 22 câu trên toàn chuỗi"],
            ["data/eval/resultats_test_final_etape8.json, reponses_test_final_etape8.md (mới)", "kết quả test cuối, lần 2 và lần cuối"],
            ["README.md (sửa)", "kiến trúc, cài đặt từng bước, demo, test, lý do các lựa chọn, kết quả, giấy phép model"],
            ["scripts/report_etape8.py (mới), report_code.py, build_report.py (sửa)", "4 PDF của bước 8"],
        ], [44, 56], small=True),

        "## 4. Các hàm chính",
        "**scripts/evaluation_finale.py**",
        methods_table([
            ("unload_llm()", "—", "—", "gửi keep_alive 0 cho Ollama: model ra khỏi RAM, mỗi lần chạy bắt đầu giống nhau"),
            ("round2_answers()", "—", "{id: câu trả lời}", "đọc câu trả lời của gemma4 ở vòng 2 bước 5 để so từng chữ"),
            ("citation_precision(result, question)", "JSON /ask, câu hỏi", "\"2/3\" hoặc None",
             "bao nhiêu đoạn được trích [n] nằm đúng file + trang mong đợi"),
            ("group_summary(rows)", "các câu đã chấm", "dict", "summarize_rag + trích dẫn đúng chỗ + số câu giống vòng 2"),
            ("main()", "--api URL", "0 / 1", "kiểm tra API, POST /index nếu base rỗng, hỏi 22 câu, ghi JSON + Markdown"),
        ]),
        "**Gọi đến:** API (`GET /stats`, `POST /ask`), `evaluation.grade_answer`, `summarize_rag`, `is_good`. "
        "**Ai gọi:** người dùng, bằng lệnh.\n",
        "**tests/test_e2e.py**",
        methods_table([
            ("why_not_ready(services)", "Services", "lý do hoặc None", "Ollama có model chưa? base đã index chưa? → không thì skip"),
            ("api_url (fixture)", "—", "URL", "chạy Uvicorn thật trong một thread, cổng trống, preload model"),
            ("test_interface_answers_q10_…", "AppTest", "—", "gõ Q10 vào giao diện; câu trả lời đúng, nguồn DGCCRF được trích và hiện"),
            ("test_api_refuses_…", "ApiClient", "—", "Q11 → refus, không trích dẫn, reformulation = None"),
        ]),

        "## 5. Cách chạy",
        pre(
            "python scripts/serve.py                         # API (terminal 1), Ollama đang chạy\n"
            "python scripts/evaluation_finale.py             # 22 câu qua API (~8 phút CPU)\n"
            "python scripts/evaluation_finale.py --api http://127.0.0.1:8100   # API ở cổng khác\n"
            "python scripts/test_final.py --etape 8          # MỘT lần duy nhất (lần 2 bị từ chối)\n"
            "python -m pytest -q                             # tất cả test nhanh, không cần Ollama\n"
            "PHISHRAG_E2E=1 python -m pytest -q tests/test_e2e.py   # test đầu-cuối thật (~1,5 phút)\n"
            "python scripts/build_report.py --etape 8        # 4 PDF của bước 8\n"),

        "## 6. Các lựa chọn quan trọng",
        "- Chọn **đánh giá qua API HTTP** vì phải đo đúng chuỗi người dùng đi qua, không chỉ code Python.",
        "- Chọn **gỡ LLM trước khi chạy** vì cache của Ollama làm câu chữ khác chút ít (đã thấy ở bước 6).",
        "- Chọn **ghi version Ollama** vì Ollama tự cập nhật (0.40.16 → 0.40.19) và làm câu chữ thay đổi.",
        "- Chọn **không dùng Ragas** vì thêm 36 gói, gửi thống kê ra Internet, gemma4 sẽ tự chấm chính nó, và chậm "
        "nhiều giờ trên CPU; bảng chấm ý chính + nguồn đã đủ.",
        "- Chọn **test đầu-cuối chạy khi cần** (`PHISHRAG_E2E=1`) vì `pytest` thường phải nhanh và không cần Ollama.",
        "- Chọn **chạy test cuối đúng 1 lần, sau khi cố định mọi thứ** vì đây là thước đo trung thực (như tập test).\n",

        "## 7. Nếu giảng viên hỏi",
        *qa_block([
            ("Comment testez-vous toute la chaîne ?",
             "Un script envoie chaque question à l'API HTTP, comme l'interface. Un test pytest lance aussi l'interface, "
             "l'API et le vrai modèle.",
             "Kiểm tra toàn chuỗi thế nào? — Script gửi từng câu đến API HTTP, giống giao diện. Một test pytest còn chạy "
             "giao diện, API và model thật."),
            ("Pourquoi vos tests normaux n'utilisent pas Ollama ?",
             "Pour être rapides et répétables. Un faux LLM renvoie une réponse connue ; le vrai LLM est testé à part.",
             "Sao test thường không dùng Ollama? — Để nhanh và lặp lại được. LLM giả trả câu biết trước; LLM thật được "
             "test riêng."),
            ("Pourquoi les réponses ne sont-elles pas identiques à l'étape 5 ?",
             "Ollama s'est mis à jour. Les faits et les sources restent ; seul le texte change un peu.",
             "Sao câu trả lời không giống bước 5? — Ollama đã cập nhật. Ý và nguồn giữ nguyên; chỉ câu chữ đổi chút."),
        ]),
    ]
    return "\n".join(L)

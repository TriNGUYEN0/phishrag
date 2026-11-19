"""Content of the Étape 6 documents (chat interface), written to docs/etape6/.

    1_rapport_etape6_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape6_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape6.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape6_vi.pdf        code structure (content in report_code.py)
    figures/architecture_etape6.png   browser -> Streamlit -> API -> Chroma + Ollama
    figures/rapport_*.png, interface_*.png   screenshots taken in Microsoft Edge on 18/11

Numbers come from data/audit/essais_interface.json (scripts/check_front.py) and from the
measures of the tool comparison written in docs/CHOIX.md (pip --dry-run, 18/11).
The sentences are written by hand.
"""
from __future__ import annotations

import json
import re
from datetime import date
from importlib.metadata import version

from build_report import FR_CHARS, VI_CHARS, doc_name, table  # noqa: E402
from phishrag.config import PROJECT_ROOT, get_config, path  # noqa: E402

# Measured on 18/11 with "pip install --dry-run --report" in the .venv of the project (docs/CHOIX.md).
NEW_PACKAGES = {"Streamlit": 8, "Gradio": 11, "HTML/JS": 0}
STREAMLIT_MB = 240        # streamlit 38 + pyarrow 90 + pandas 77 + pydeck 23 + altair 10 (du -sh, after install)


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def frn(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def shot(name: str, width_cm: float) -> str:
    """A screenshot at a chosen width (the CSS of build_report gives 16.5 cm to every image)."""
    return f'<img src="figures/{name}" style="width: {width_cm}cm" />\n'


def collect_facts() -> dict:
    from report_etape2 import count_tests

    data = load(path("audit") / "essais_interface.json")
    E = {(e["cas"], e["id"]): e for e in data["essais"]}

    def shown(e):  # "Réponse en 28,9 s (...)" written under the answer
        m = next((re.search(r"Réponse en ([\d,]+) s", c) for c in e["legendes"] if c.startswith("Réponse en")), None)
        return m.group(1) if m else "—"

    app_lines = sum(len(f.read_text(encoding="utf-8").splitlines()) for f in (PROJECT_ROOT / "app").glob("*.py"))
    return {"E": E, "shown": shown, "date": data["date"], "llm": data["modele_llm"], "n_tests": count_tests(),
            "app_lines": app_lines, "st_version": version("streamlit"), "top_k": get_config()["retrieval"]["top_k"]}


def architecture_figure():
    from report_code import flow_diagram

    return flow_diagram([
        [("Navigateur", "http://127.0.0.1:8501 : question, réponse, sources", "data")],
        [("Interface Streamlit (app/)", "chat, historique, état du système, page Exploration", "script")],
        [("API FastAPI (scripts/serve.py)", "GET /stats · POST /ask : http://127.0.0.1:8000", "module")],
        [("Chroma (data/chroma/)", "5 passages + voisins, fichier et page", "data"),
         ("Ollama : gemma4:e4b", "réponse avec citations [n]", "module")],
    ], "architecture_etape6", etape=6, labels=["clic, question", "HTTP + JSON (seul lien)", "recherche puis prompt"])


# --------------------------------------------------------------------------- #
# Shared tables
# --------------------------------------------------------------------------- #
def tool_rows(vi: bool = False) -> list[list[str]]:
    if vi:
        return [
            ["100 % cục bộ", "có, sau khi tắt thống kê sử dụng (bật mặc định)",
             "có, sau khi tắt telemetry (bật mặc định)", "có; nhưng thư viện biểu đồ JS phải chép vào dự án"],
            ["Cài đặt (đo)", f"{NEW_PACKAGES['Streamlit']} gói mới, ~{STREAMLIT_MB} Mo",
             f"{NEW_PACKAGES['Gradio']} gói mới", "0 gói"],
            ["Hiện nguồn dưới mỗi câu trả lời", "có sẵn: hộp mở được, tab", "phải viết trong tin nhắn", "tự viết hết"],
            ["Tab dataviz (bước 7)", "trang + biểu đồ có sẵn", "Tabs + Plot", "cần thư viện JS"],
            ["Thời gian phát triển", "chỉ Python", "chỉ Python", "3 ngôn ngữ (HTML, CSS, JS)"],
        ]
    return [
        ["100 % local", "oui, après réglage (statistiques d'usage envoyées par défaut)",
         "oui, après réglage (télémétrie par défaut)", "oui ; mais une bibliothèque de graphiques JS à copier"],
        ["Installation (mesurée)", f"{NEW_PACKAGES['Streamlit']} nouveaux paquets, ~{STREAMLIT_MB} Mo",
         f"{NEW_PACKAGES['Gradio']} nouveaux paquets", "0 paquet"],
        ["Sources sous chaque réponse", "prévu : boîtes dépliables, onglets", "à écrire dans le message",
         "tout à la main"],
        ["Onglet dataviz (étape 7)", "pages + graphiques intégrés", "onglets + graphiques", "bibliothèque JS à ajouter"],
        ["Temps de développement", "Python seulement", "Python seulement", "3 langues (HTML, CSS, JS)"],
    ]


def error_rows(vi: bool = False) -> list[list[str]]:
    if vi:
        return [
            ["API chưa chạy", "« L'API PhishRAG ne répond pas » + lệnh python scripts/serve.py"],
            ["Ollama chưa chạy (lỗi 503)", "« Le LLM local ne répond pas » + cách mở Ollama"],
            ["Chưa tải model (503)", "« … pas installé dans Ollama » + ollama pull gemma4:e4b"],
            ["Cơ sở dữ liệu rỗng (409)", "« La base de passages n'est pas prête » + lệnh POST /index"],
            ["Câu hỏi quá ngắn (422)", "« Écrivez une question de 3 à 1 000 caractères »"],
        ]
    return [
        ["API arrêtée", "« L'API PhishRAG ne répond pas » + la commande python scripts/serve.py"],
        ["Ollama arrêté (erreur 503)", "« Le LLM local ne répond pas » + comment lancer Ollama"],
        ["Modèle non téléchargé (503)", "« … pas installé dans Ollama » + ollama pull gemma4:e4b"],
        ["Base vide (409)", "« La base de passages n'est pas prête » + la commande POST /index"],
        ["Question trop courte (422)", "« Écrivez une question de 3 à 1 000 caractères »"],
    ]


def trial_rows(F: dict, vi: bool = False) -> list[list[str]]:
    E, shown = F["E"], F["shown"]
    q10, q08, q11 = E[("normal", "Q10")], E[("normal", "Q08")], E[("normal", "Q11")]
    same = {q: (("có" if vi else "oui") if E[("normal", q)]["identique_tour2"] else ("không" if vi else "non"))
            for q in ("Q10", "Q08", "Q11")}
    if vi:
        return [
            ["Q10 (Info Escroqueries)", f"{shown(q10)} s (tải model {frn(q10['duree_chargement_s'])} s)",
             "số 0 805 805 817, thứ hai–thứ sáu 9h–18h30; trích [1][3][4][5]", same["Q10"]],
            ["Q08 (SPF / DMARC, 2 tài liệu)", f"{shown(q08)} s", "trích [2] (ANSSI tr. 48) và [1][5] (Wikipédia)", same["Q08"]],
            ["Q11 (ngoài corpus)", f"{shown(q11)} s", "« Je ne sais pas » + khung « Pas de réponse dans le corpus »",
             same["Q11"]],
            ["API tắt", f"{frn(E[('api_arretee', 'Q10')]['duree_affichage_s'])} s", "thông báo lỗi, không bị treo", "—"],
            ["LLM tắt (mô phỏng)", f"{frn(E[('llm_arrete', 'Q10')]['duree_affichage_s'])} s",
             "thông báo lỗi 503", "—"],
        ]
    return [
        ["Q10 (Info Escroqueries)", f"{shown(q10)} s (dont {frn(q10['duree_chargement_s'])} s de chargement)",
         "0 805 805 817, lundi–vendredi 9 h–18 h 30 ; cite [1][3][4][5]", same["Q10"]],
        ["Q08 (SPF / DMARC, 2 documents)", f"{shown(q08)} s", "cite [2] (ANSSI p. 48) et [1][5] (Wikipédia)", same["Q08"]],
        ["Q11 (hors corpus)", f"{shown(q11)} s", "« Je ne sais pas » + encadré « Pas de réponse dans le corpus »",
         same["Q11"]],
        ["API arrêtée", f"{frn(E[('api_arretee', 'Q10')]['duree_affichage_s'])} s", "message d'erreur, pas de blocage",
         "—"],
        ["LLM arrêté (simulé)", f"{frn(E[('llm_arrete', 'Q10')]['duree_affichage_s'])} s", "message d'erreur 503", "—"],
    ]


def repeat_times(F: dict) -> str:
    E = F["E"]
    return " / ".join(frn(E[("repetee", q)]["duree_affichage_s"]) for q in ("Q10", "Q08", "Q11"))


def cold_times(F: dict) -> str:
    E = F["E"]
    return " / ".join(frn(E[("normal", q)]["duree_affichage_s"]) for q in ("Q10", "Q08", "Q11"))


COMMANDS = ("python scripts/serve.py                # terminal 1 : l'API (Ollama doit être lancé)\n"
            "streamlit run app/streamlit_app.py     # terminal 2 : l'interface, http://127.0.0.1:8501\n")


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig) -> str:
    from report_etape4 import today_fr

    L = [
        "# PhishRAG — Étape 6 : interface de chat",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Le but de l'étape",
        "- À l'étape 5, mon API répond à une question avec ses sources (route `POST /ask`). Mais il faut un "
        "programme comme `curl` pour l'utiliser.",
        "- À l'étape 6, je crée un **front-end** : une page web de chat. On écrit une question ; on lit la réponse "
        "et, **sous la réponse, le fichier et la page** de chaque source.",
        "- **Règle de la fiche :** l'interface appelle **seulement l'API**. Elle n'utilise pas directement le code "
        "du RAG. L'API tourne à part, dans un autre terminal.",
        "- **Entrée :** une question tapée dans le navigateur. **Sortie :** la réponse, ses citations [n] et la liste "
        "des sources.",
        f"![Architecture]({'figures/' + fig.name})\n",

        "## 2. Choisir l'outil",
        "La fiche propose Streamlit, Gradio ou une page HTML/JS. J'ai comparé les trois avec 5 critères. J'ai "
        "**mesuré** l'installation (paquets ajoutés à mon environnement) et lu le code des deux bibliothèques "
        "(ce qu'elles envoient sur Internet).",
        table(["Critère", "Streamlit", "Gradio", "Page HTML/JS (servie par FastAPI)"], tool_rows(),
              [21, 27, 24, 28], small=True),
        "- **Je choisis Streamlit.** C'est le plus simple pour mettre des sources sous chaque réponse, et pour "
        "ajouter la page de graphiques à l'étape 7. Tout reste en Python, la langue que je connais.",
        "- **Ce que j'ai découvert :** Streamlit et Gradio envoient par défaut des **statistiques d'usage** sur "
        "Internet. Un fichier de réglages (`.streamlit/config.toml`) les coupe. Il limite aussi l'interface à mon "
        "ordinateur (adresse 127.0.0.1).",
        f"- **Le prix du choix :** l'installation est plus lourde (~{STREAMLIT_MB} Mo, avec pandas, qui servira à "
        "l'étape 7). Je n'ai pas fait de prototype avec Gradio ni en HTML/JS.\n",

        "## 3. L'interface parle seulement à l'API",
        "- Un petit module, `api_client.py`, envoie deux requêtes HTTP : `GET /stats` (état de la base) et "
        "`POST /ask` (la question). L'interface n'importe aucun module du RAG. **Un test le vérifie.**",
        "- Pourquoi : les modèles lourds (vecteurs, LLM) restent dans l'API ; l'interface démarre en 2 secondes ; "
        "l'API reste utilisable seule (page `/docs`).",
        "- J'ai ajouté trois informations dans les réponses de l'API, pour l'affichage :",
        "    - l'**éditeur**, le titre complet et l'adresse du document (lus dans `sources.json`) ;",
        "    - le **texte lu par le LLM** : le passage et ses voisins. Une phrase juste peut venir d'un voisin, "
        "l'utilisateur doit pouvoir la vérifier ;",
        "    - le nom du LLM dans `GET /stats`.\n",

        "## 4. Ce que l'utilisateur voit",
        "Capture réelle (navigateur Edge) pour la question Q10. La source [1] est ouverte. La capture vient d'un "
        "autre essai que le tableau de la section 6 : le temps est un peu différent.",
        shot("rapport_q10.png", 11.5),
        "- La réponse, avec les **citations [n] en bleu** (en rouge si le numéro n'est pas une source).",
        "- Le **temps de réponse** : total, recherche, LLM, chargement du modèle, vitesse (tokens par seconde).",
        "- **Une boîte par source** : `[n] fichier · page ou section · éditeur · cité ou non cité`. Dans la boîte : "
        "le titre du document, le passage trouvé, le texte lu par le LLM et un lien vers le document original (le "
        "PDF s'ouvre à la bonne page).",
        "- Pendant l'attente : « **Réponse en cours…** » avec un chronomètre. L'**historique** reste affiché ; un "
        "bouton efface la conversation. Une barre à gauche montre l'**état du système** (API, base, modèles).",
        "- Si le LLM ne sait pas, un encadré le dit clairement (voir Q11, section 6).",
        "- Une deuxième page, **« Exploration »**, est déjà dans le menu. Elle est vide : les graphiques arrivent à "
        "l'étape 7.\n",

        "## 5. Quand quelque chose ne marche pas",
        "Chaque problème donne un message en français qui dit **quoi faire**, et pas une erreur technique.",
        table(["Situation", "Message affiché"], error_rows(), [30, 70], small=True),
        shot("rapport_erreurs.png", 10.5),
        "*En haut : l'API est arrêtée. En bas : le serveur du LLM ne répond pas.*\n",

        "## 6. Les essais",
        "J'ai posé de vraies questions à l'interface, avec l'API, Ollama et gemma4:e4b (script `check_front.py`). "
        "Questions : Q10 et Q08 (validation) et **Q11**, dont la réponse n'est pas dans le corpus. Le modèle était "
        "déchargé avant le premier essai.",
        table(["Essai", "Temps affiché", "Ce que l'on voit", "Même réponse qu'à l'étape 5 ?"], trial_rows(F),
              [22, 24, 38, 16], small=True),
        shot("rapport_q11.png", 10.5),
        "- **L'interface ne change pas les réponses** : elles sont identiques, mot pour mot, à celles de l'étape 5.",
        "- Pour simuler « Ollama arrêté » sans arrêter mon Ollama, j'ai lancé une deuxième API réglée sur un "
        "serveur LLM absent. La connexion échoue vraiment.",
        f"- **Découverte :** la même question posée une deuxième fois est beaucoup plus rapide ({repeat_times(F)} s "
        f"au lieu de {cold_times(F)} s). Ollama garde en mémoire le texte qu'il vient de lire. **Mais la réponse "
        "change un peu** : mêmes faits, mêmes citations, autres mots. À l'étape 8, je déchargerai le modèle avant "
        "l'évaluation.\n",

        "## 7. La vérification",
        f"- **{F['n_tests']} tests** automatiques passent, dont 17 nouveaux pour l'interface. Ils lancent un vrai "
        "serveur HTTP avec l'API et un faux LLM, puis l'interface elle-même, sans navigateur (outil `AppTest` de "
        "Streamlit) : réponse, sources, historique, erreurs.",
        "- J'ai aussi regardé l'interface dans un vrai navigateur (Edge). Les captures de ce rapport viennent de là.",
        "- Lancement (deux terminaux, depuis la racine du projet) :",
        f"<pre>{COMMANDS}</pre>",

        "## 8. Limites et suite",
        "- **Pas de mémoire de conversation** : chaque question est traitée seule. « Et pour DKIM ? » n'est pas "
        "compris. La page le dit.",
        "- L'historique disparaît si on recharge la page. Une question envoyée pendant l'attente arrête "
        "l'affichage de la précédente.",
        "- La réponse arrive d'un bloc, après environ 20 secondes. L'afficher mot par mot demanderait une nouvelle "
        "route dans l'API.",
        "- **Trouvé pendant les essais :** au démarrage, l'API contacte le site Hugging Face pour vérifier le modèle "
        "de vecteurs, déjà sur le disque. Je le corrigerai à l'étape 8.",
        "- **Étape 7 :** remplir la page « Exploration » (formats, mots-clés, taille des passages).",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("front-end / interface", "giao diện người dùng (phần chạy trong trình duyệt)"),
    ("requête HTTP", "yêu cầu gửi qua mạng đến API"),
    ("historique", "lịch sử trò chuyện"),
    ("« Réponse en cours… »", "trạng thái « đang trả lời… »"),
    ("boîte dépliable (expander)", "hộp bấm vào thì mở ra (mỗi nguồn một hộp)"),
    ("onglet", "tab"),
    ("état du système", "trạng thái hệ thống (API, cơ sở dữ liệu, model)"),
    ("statistiques d'usage, télémétrie", "thống kê sử dụng gửi về nhà phát triển qua Internet"),
    ("message d'erreur", "thông báo lỗi"),
    ("chargement du modèle", "tải model vào bộ nhớ (lần hỏi đầu tiên)"),
    ("cache", "bộ nhớ đệm: giữ lại kết quả vừa tính để lần sau nhanh hơn"),
    ("simuler", "mô phỏng (giả lập một tình huống)"),
    ("mode conversationnel / analytique", "chế độ trò chuyện / chế độ phân tích (bước 7)"),
    ("mémoire de conversation", "khả năng nhớ các câu hỏi trước (hệ thống KHÔNG có)"),
]


def report_vi(F: dict, fig) -> str:
    L = [
        "# PhishRAG — Bước 6 (Étape 6): giao diện chat",
        f"*Bản tiếng Việt của 1_rapport_etape6_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Mục tiêu của bước này (Le but de l'étape)",
        "- Ở bước 5, API của tôi trả lời câu hỏi kèm nguồn (route `POST /ask`). Nhưng phải dùng chương trình như "
        "`curl` mới gọi được.",
        "- Ở bước 6, tôi làm **front-end**: một trang web chat. Gõ câu hỏi; đọc câu trả lời và, **ngay dưới câu trả "
        "lời, tên file và số trang** của từng nguồn.",
        "- **Quy tắc của fiche:** giao diện **chỉ gọi API**, không dùng trực tiếp code RAG. API chạy riêng, ở một "
        "terminal khác.",
        "- **Đầu vào:** câu hỏi gõ trong trình duyệt. **Đầu ra:** câu trả lời, trích dẫn [n] và danh sách nguồn.",
        f"![Architecture]({'figures/' + fig.name})\n",

        "## 2. Chọn công cụ (Choisir l'outil)",
        "Fiche đề xuất Streamlit, Gradio hoặc trang HTML/JS. Tôi so sánh cả ba theo 5 tiêu chí. Tôi **đo** việc cài "
        "đặt (số gói thêm vào môi trường) và đọc code của hai thư viện (chúng gửi gì lên Internet).",
        table(["Tiêu chí", "Streamlit", "Gradio", "Trang HTML/JS (FastAPI phục vụ)"], tool_rows(vi=True),
              [21, 27, 24, 28], small=True),
        "- **Tôi chọn Streamlit.** Đơn giản nhất để đặt nguồn dưới mỗi câu trả lời, và để thêm trang biểu đồ ở bước "
        "7. Tất cả bằng Python, ngôn ngữ tôi biết.",
        "- **Điều tôi phát hiện:** Streamlit và Gradio mặc định **gửi thống kê sử dụng** lên Internet. File cấu hình "
        "`.streamlit/config.toml` tắt việc này, và chỉ cho mở giao diện trên máy của tôi (địa chỉ 127.0.0.1).",
        f"- **Cái giá:** cài đặt nặng hơn (~{STREAMLIT_MB} Mo, có pandas, sẽ dùng ở bước 7). Tôi không làm thử bản "
        "Gradio hay HTML/JS.\n",

        "## 3. Giao diện chỉ nói chuyện với API (L'interface parle seulement à l'API)",
        "- Module nhỏ `api_client.py` gửi hai yêu cầu HTTP: `GET /stats` (trạng thái cơ sở dữ liệu) và `POST /ask` "
        "(câu hỏi). Giao diện không import module nào của RAG. **Có test kiểm tra.**",
        "- Lý do: model nặng (vector, LLM) ở lại trong API; giao diện khởi động trong 2 giây; API vẫn dùng riêng được "
        "(trang `/docs`).",
        "- Tôi thêm ba thông tin vào phản hồi của API, để hiển thị:",
        "    - **nhà xuất bản** (*éditeur*), tên đầy đủ và địa chỉ của tài liệu (đọc từ `sources.json`);",
        "    - **văn bản LLM đã đọc**: đoạn tìm được và các đoạn bên cạnh. Một câu đúng có thể đến từ đoạn bên cạnh, "
        "người dùng phải kiểm tra được;",
        "    - tên LLM trong `GET /stats`.\n",

        "## 4. Người dùng thấy gì (Ce que l'utilisateur voit)",
        "Ảnh chụp thật (trình duyệt Edge) cho câu Q10. Nguồn [1] đang mở. Ảnh lấy từ một lần thử khác với bảng ở "
        "mục 6: thời gian hơi khác.",
        shot("rapport_q10.png", 11.5),
        "- Câu trả lời, **trích dẫn [n] màu xanh** (màu đỏ nếu số đó không phải nguồn).",
        "- **Thời gian trả lời**: tổng, tìm kiếm, LLM, tải model, tốc độ (token mỗi giây).",
        "- **Mỗi nguồn một hộp**: « [n] file · trang hoặc mục · nhà xuất bản · có trích / không trích ». Trong hộp: tên "
        "tài liệu, đoạn tìm được, văn bản LLM đã đọc và đường dẫn đến tài liệu gốc (PDF mở đúng trang).",
        "- Trong lúc chờ: « **Réponse en cours…** » kèm đồng hồ. **Lịch sử** vẫn hiển thị; có nút xóa cuộc trò "
        "chuyện. Thanh bên trái hiện **trạng thái hệ thống** (API, cơ sở dữ liệu, model).",
        "- Nếu LLM không biết, một khung thông báo nói rõ (xem Q11, mục 6).",
        "- Trang thứ hai, **« Exploration »**, đã có trong menu nhưng còn trống: biểu đồ sẽ làm ở bước 7.\n",

        "## 5. Khi có lỗi (Quand quelque chose ne marche pas)",
        "Mỗi lỗi cho một thông báo tiếng Pháp nói **phải làm gì**, không phải lỗi kỹ thuật.",
        table(["Tình huống", "Thông báo hiển thị"], error_rows(vi=True), [30, 70], small=True),
        shot("rapport_erreurs.png", 10.5),
        "*Trên: API tắt. Dưới: server LLM không trả lời.*\n",

        "## 6. Thử nghiệm (Les essais)",
        "Tôi hỏi thật trên giao diện, với API, Ollama và gemma4:e4b (script `check_front.py`). Câu hỏi: Q10, Q08 (bộ "
        "kiểm thử) và **Q11**, câu trả lời không có trong corpus. Model được gỡ khỏi bộ nhớ trước lần thử đầu.",
        table(["Thử", "Thời gian", "Thấy gì", "Giống bước 5?"], trial_rows(F, vi=True), [22, 24, 38, 16],
              small=True),
        shot("rapport_q11.png", 10.5),
        "- **Giao diện không làm thay đổi câu trả lời**: giống hệt từng chữ với bước 5.",
        "- Để mô phỏng « Ollama tắt » mà không tắt Ollama của tôi, tôi chạy API thứ hai trỏ đến một server LLM không "
        "tồn tại. Kết nối thật sự thất bại.",
        f"- **Phát hiện:** cùng câu hỏi hỏi lần hai nhanh hơn nhiều ({repeat_times(F)} giây thay vì {cold_times(F)} "
        "giây). Ollama giữ trong bộ nhớ văn bản vừa đọc. **Nhưng câu trả lời đổi một chút**: cùng ý, cùng trích dẫn, "
        "khác chữ. Ở bước 8, tôi sẽ gỡ model trước khi đánh giá.\n",

        "## 7. Kiểm tra (La vérification)",
        f"- **{F['n_tests']} bài test** tự động đều đạt, trong đó 17 bài mới cho giao diện. Chúng chạy một server HTTP "
        "thật với API và LLM giả, rồi chạy chính giao diện mà không cần trình duyệt (công cụ `AppTest` của "
        "Streamlit): câu trả lời, nguồn, lịch sử, lỗi.",
        "- Tôi cũng xem giao diện trong trình duyệt thật (Edge). Ảnh trong báo cáo lấy từ đó.",
        "- Cách chạy (hai terminal, từ thư mục gốc của dự án):",
        f"<pre>{COMMANDS}</pre>",

        "## 8. Giới hạn và bước tiếp theo (Limites et suite)",
        "- **Không nhớ cuộc trò chuyện**: mỗi câu hỏi được xử lý riêng. « Et pour DKIM ? » sẽ không hiểu. Trang "
        "có ghi rõ.",
        "- Lịch sử mất khi tải lại trang. Gửi câu hỏi mới trong lúc chờ sẽ dừng hiển thị câu trước.",
        "- Câu trả lời đến một lần, sau khoảng 20 giây. Hiện từng chữ cần một route mới trong API.",
        "- **Phát hiện khi thử:** khi khởi động, API liên lạc với trang Hugging Face để kiểm tra model vector, dù model "
        "đã có trên đĩa. Sẽ sửa ở bước 8.",
        "- **Bước 7:** điền trang « Exploration » (định dạng, từ khóa, độ dài đoạn).\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [34, 66], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    script = [
        ("À l'étape 6, j'ai fait une interface de chat dans le navigateur.",
         "Ở bước 6, tôi làm một giao diện chat trong trình duyệt."),
        ("Sous chaque réponse, on voit le fichier, la page et l'éditeur de chaque source.",
         "Dưới mỗi câu trả lời có tên file, số trang và nhà xuất bản của từng nguồn."),
        ("J'ai comparé Streamlit, Gradio et une page HTML/JS. J'ai choisi Streamlit.",
         "Tôi so sánh Streamlit, Gradio và trang HTML/JS. Tôi chọn Streamlit."),
        ("Streamlit est en Python et il est prêt pour les graphiques de l'étape 7.",
         "Streamlit viết bằng Python và sẵn sàng cho biểu đồ của bước 7."),
        ("Streamlit envoie des statistiques par défaut. Je les ai coupées : tout reste local.",
         "Streamlit mặc định gửi thống kê. Tôi đã tắt: mọi thứ vẫn cục bộ."),
        ("L'interface appelle seulement l'API. Un test vérifie qu'elle n'importe pas le code du RAG.",
         "Giao diện chỉ gọi API. Một bài test kiểm tra nó không import code RAG."),
        ("Pendant l'attente, on voit « Réponse en cours » et un chronomètre.",
         "Trong lúc chờ, thấy « Réponse en cours » và đồng hồ."),
        ("Si l'API ou Ollama ne marchent pas, un message dit quoi faire.",
         "Nếu API hoặc Ollama không chạy, thông báo cho biết phải làm gì."),
        ("Pour Q11, hors corpus, l'interface affiche « Pas de réponse dans le corpus ».",
         "Với Q11, ngoài corpus, giao diện hiện « Pas de réponse dans le corpus »."),
        ("Les réponses sont identiques à l'étape 5 : l'interface ne change rien.",
         "Câu trả lời giống hệt bước 5: giao diện không thay đổi gì."),
    ]
    qa = [
        ("Pourquoi Streamlit et pas Gradio ?",
         "Les deux marchent en Python. Avec Streamlit, je mets facilement une boîte par source sous chaque réponse, "
         "et une page de graphiques pour l'étape 7.",
         "Sao chọn Streamlit mà không phải Gradio? — Cả hai đều Python. Với Streamlit, tôi dễ đặt mỗi nguồn một hộp "
         "dưới câu trả lời, và một trang biểu đồ cho bước 7."),
        ("Pourquoi ne pas importer directement le code du RAG ?",
         "La fiche le demande. Et les modèles lourds restent dans l'API : l'interface démarre vite.",
         "Sao không import trực tiếp code RAG? — Fiche yêu cầu. Và model nặng ở lại trong API: giao diện khởi động "
         "nhanh."),
        ("Le système se souvient-il des questions précédentes ?",
         "Non. Chaque question est traitée seule. L'historique est seulement affiché.",
         "Hệ thống có nhớ câu hỏi trước không? — Không. Mỗi câu được xử lý riêng. Lịch sử chỉ để hiển thị."),
        ("Pourquoi la première réponse est-elle plus lente ?",
         f"Ollama charge le modèle en mémoire ({frn(F['E'][('normal', 'Q10')]['duree_chargement_s'])} s). "
         "Ensuite, une réponse prend environ 20 s sur mon processeur.",
         "Sao câu đầu chậm hơn? — Ollama tải model vào bộ nhớ (khoảng 9 giây). Sau đó mỗi câu mất khoảng 20 giây "
         "trên CPU."),
        ("Comment avez-vous testé l'interface ?",
         f"Avec {F['n_tests']} tests automatiques, dont des tests de l'interface sans navigateur, et avec de vraies "
         "questions dans Edge.",
         f"Bạn kiểm tra giao diện thế nào? — Bằng {F['n_tests']} bài test tự động, có test chạy giao diện không cần "
         "trình duyệt, và hỏi thật trong Edge."),
    ]
    L = ["# Aide-mémoire oral — Étape 6",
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


# --------------------------------------------------------------------------- #
# Entry point used by build_report.py
# --------------------------------------------------------------------------- #
def etape6_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        fig = architecture_figure()
        if "rapport" in kinds:
            docs.append((doc_name(6, "rapport"), report_fr(F, fig), "PhishRAG — Rapport de l'Étape 6",
                         FR_CHARS + ["Streamlit", "POST /ask"], 5))
        if "vi" in kinds:
            docs.append((doc_name(6, "vi"), report_vi(F, fig), "PhishRAG — Báo cáo Bước 6 (bản tiếng Việt)",
                         VI_CHARS + ["giao diện", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(6, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 6",
                         ["Étape", "ç", "giao diện", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape6
        docs.append((doc_name(6, "code"), code_etape6(), "PhishRAG — Cấu trúc code, Bước 6 (Étape 6)",
                     VI_CHARS + ["é"], 6))
    return docs

"""Content of the Étape 7 documents (dataviz and analytic mode), written to docs/etape7/.

    1_rapport_etape7_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape7_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape7.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape7_vi.pdf        code structure (content in report_code.py)
    figures/exploration_*.png, rapport_*.png   screenshots of the Exploration page in Edge (19/11)

The numbers are computed from the real base (the same functions as GET /analyse/...), from
data/audit/verification_hors_ligne.json and from the measures of the library comparison (docs/CHOIX.md).
"""
from __future__ import annotations

import json
from datetime import date

import pandas as pd

from build_report import FR_CHARS, VI_CHARS, doc_name, num, table  # noqa: E402
from phishrag.config import path  # noqa: E402

PLOTLY_WHEEL_MB = 9.7     # pip download plotly 7.1.0, 19/11
FIRST_CALL_S = {"corpus": 1.5, "evaluation": 0.06, "projection": 18.7}   # measured with curl, 19/11


def frn(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def shot(name: str, width_cm: float) -> str:
    # Blank lines around the image: otherwise Markdown glues it to the bullet before or after it.
    return f'\n<img src="figures/{name}" style="width: {width_cm}cm" />\n\n'


def facts() -> dict:
    from phishrag.api import Services
    from report_etape2 import count_tests

    s = Services(embedder=object())   # the analyses do not need the embedding model
    corpus, proj = s.analyse("corpus"), s.analyse("projection")
    docs, passages = pd.DataFrame(corpus["documents"]), pd.DataFrame(corpus["passages"])
    kw = pd.DataFrame(corpus["mots_cles"]["par_document"])
    top_phish = kw[kw.mot_cle == "hameçonnage / phishing"].sort_values("pour_1000_mots", ascending=False).iloc[0]
    by_pub = docs.groupby("editeur")["nb_passages"].sum()
    offline = json.loads((path("audit") / "verification_hors_ligne.json").read_text(encoding="utf-8"))
    return {
        "n_docs": corpus["nb_documents"], "n_passages": corpus["nb_passages"], "n_fr_docs": int(docs.langue.eq("fr").sum()),
        "en": 100 * passages.langue.eq("en").mean(), "ietf": int(by_pub.get("IETF", 0)),
        "full": 100 * passages.longueur.ge(280).mean(), "short": 100 * passages.longueur.lt(150).mean(),
        "median": int(passages.longueur.median()), "n_kw": len(corpus["mots_cles"]["mots_cles"]),
        "top_phish": top_phish, "v1": 100 * proj["variance_expliquee"][0], "v2": 100 * proj["variance_expliquee"][1],
        "n_tests": count_tests(), "offline": offline, "taille": corpus["base"]["taille"],
    }


def library_rows(vi: bool = False) -> list[list[str]]:
    if vi:
        return [["Cài đặt", "đã có (đi kèm Streamlit)", f"+1 gói ({frn(PLOTLY_WHEEL_MB)} Mo)", "đã có", "không cần"],
                ["Tương tác (chú thích khi rê chuột, phóng to)", "có", "có", "không (ảnh tĩnh)", "chỉ chú thích"],
                ["Bản đồ nhiệt, đám mây điểm, đường tham chiếu", "có", "có", "có (tĩnh)", "không"],
                ["Chạy không cần Internet", "có", "có", "có", "có"]]
    return [["Installation", "déjà là (avec Streamlit)", f"+1 paquet ({frn(PLOTLY_WHEEL_MB)} Mo)", "déjà là", "rien"],
            ["Interactif (infobulle, zoom)", "oui", "oui", "non (image fixe)", "infobulle seulement"],
            ["Carte de chaleur, nuage de points, ligne de repère", "oui", "oui", "oui (fixes)", "non"],
            ["Fonctionne sans Internet", "oui", "oui", "oui", "oui"]]


def route_rows(vi: bool = False) -> list[list[str]]:
    c = FIRST_CALL_S
    if vi:
        return [["GET /analyse/corpus", "tài liệu (nhà xuất bản, định dạng, ngôn ngữ), độ dài từng đoạn, từ khóa",
                 f"{frn(c['corpus'])} s"],
                ["GET /analyse/projection", "mỗi đoạn thành một điểm 2 chiều (ACP)", f"{frn(c['projection'])} s"],
                ["GET /analyse/evaluation", "kết quả so sánh của bước 3 và bước 5", f"{frn(c['evaluation'], 2)} s"]]
    return [["GET /analyse/corpus", "documents (éditeur, format, langue), longueur de chaque passage, mots-clés",
             f"{frn(c['corpus'])} s"],
            ["GET /analyse/projection", "chaque passage en un point à 2 dimensions (ACP)", f"{frn(c['projection'])} s"],
            ["GET /analyse/evaluation", "résultats des comparaisons des étapes 3 et 5", f"{frn(c['evaluation'], 2)} s"]]


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict) -> str:
    from report_etape4 import today_fr

    tp = F["top_phish"]
    L = [
        "# PhishRAG — Étape 7 : dataviz et mode analytique",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Ce que demande la fiche",
        "- Calculer des **indicateurs** sur le corpus et sur la base vectorielle : formats, mots-clés, taille des "
        "passages.",
        "- Les montrer dans l'interface avec des **graphiques interactifs**.",
        "- Offrir deux regards : le **mode conversationnel** (le chat, pour une question précise) et le **mode "
        "analytique** (une vue d'ensemble du corpus).",
        "- J'ai rempli la page « Exploration », préparée à l'étape 6. Elle a **4 vues** : Corpus, Vecteurs (2D), "
        "Évaluation, Une question.\n",

        "## 2. Choisir la bibliothèque de graphiques",
        table(["Critère", "Altair", "Plotly", "Matplotlib", "st.bar_chart"], library_rows(), [30, 18, 18, 17, 17],
              small=True),
        "- **Je choisis Altair.** Il est interactif, déjà installé avec Streamlit, et il sait faire tous mes "
        "graphiques. Plotly convenait aussi, mais il ajoute un paquet sans rien apporter de plus ici.",
        "- Matplotlib donne des images fixes : je le garde pour les figures des rapports PDF.",
        "- **Règles de lecture** : des barres plutôt qu'un camembert (on compare mieux des longueurs que des angles) ; "
        "une couleur par rôle (français en bleu, anglais en orange, vérifiées pour les daltoniens) ; un seul axe par "
        "graphique ; une infobulle et un tableau de données sous chaque graphique.\n",

        "## 3. D'où viennent les données",
        "L'interface n'importe toujours pas le code du RAG. J'ai ajouté **trois routes** à l'API :",
        table(["Route", "Contenu", "1er appel"], route_rows(), [26, 60, 14], small=True),
        "- L'API calcule chaque résultat une seule fois et le garde. Une nouvelle indexation l'efface.",
        "- Les mots-clés sont comptés dans le texte nettoyé de l'étape 2, pas dans les passages : les passages se "
        "chevauchent, un mot serait parfois compté deux fois.",
        f"- {F['n_kw']} mots-clés du thème (français et anglais) sont dans `config.yaml`.\n",

        "## 4. Vue « Corpus »",
        shot("rapport_editeurs.png", 11),
        f"- **{frn(F['en'])} %** des passages sont en anglais, alors que {F['n_fr_docs']} documents sur {F['n_docs']} "
        f"sont en français. Les RFC de l'IETF sont très longues ({num(F['ietf'])} passages sur {num(F['n_passages'])}).",
        shot("rapport_tailles.png", 11),
        f"- {frn(F['full'])} % des passages font entre 280 et {F['taille']} caractères. {frn(F['short'])} % font moins "
        "de 150 caractères : ce sont des fins de page. Un passage ne dépasse jamais une page, pour que la citation "
        "reste juste.",
        shot("rapport_mots_cles.png", 10),
        "- La carte montre les **thèmes par document**, pour 1 000 mots (sinon, les longues RFC gagnent toujours). "
        f"Exemple : « phishing » revient {frn(tp['pour_1000_mots'])} fois pour 1 000 mots dans « {tp['document']} » "
        "(MITRE). SPF, DKIM et DMARC sont dans les RFC et Wikipédia ; « virement » est presque seulement dans la "
        "fiche sur les faux ordres de virement.\n",

        "## 5. Vue « Vecteurs (2D) »",
        shot("rapport_vecteurs.png", 10.5),
        "- Chaque point est un passage. Ses 768 nombres sont réduits à 2 avec une **ACP** (analyse en composantes "
        "principales) : on garde les deux directions où les passages diffèrent le plus.",
        f"- **Observation : l'axe 1 sépare d'abord les langues** (français à gauche, anglais à droite). Mais il ne "
        f"montre que {frn(F['v1'], 0)} % des différences, et l'axe 2 {frn(F['v2'], 0)} %. La carte est donc très "
        "simplifiée ; la page le dit.",
        "- J'ai choisi l'ACP plutôt que t-SNE ou UMAP : quelques lignes de numpy, pas de bibliothèque, le même "
        "résultat à chaque fois.\n",

        "## 6. Vues « Évaluation » et « Une question »",
        "- **Évaluation** : les comparaisons qui ont justifié mes choix, sur une seule page. Étape 3 : hit@1 et hit@5 "
        "des 18 configurations. Étape 5 : qualité et vitesse des LLM des deux tours.",
        shot("rapport_question.png", 10.5),
        "- **Une question** : pour une question du chat, on voit la similarité des passages trouvés et ceux que le "
        "LLM a cités [n]. On peut aussi faire une recherche sans LLM (moins d'une seconde).",
        "- Exemple (Q15) : les 5 passages viennent de la même section ; le LLM cite les deux meilleurs. Les scores sont "
        "très proches : la similarité seule ne dit pas si la réponse est dans le corpus.\n",

        "## 7. Sans Internet",
        "- À l'étape 6, j'avais vu que l'API contactait le site Hugging Face au démarrage.",
        "- **Mesure** : j'ai lancé l'API et l'interface derrière un petit programme qui refuse toute connexion vers "
        "Internet et note les adresses demandées. Je n'ai pas coupé le réseau de l'ordinateur.",
        "- **Avant** : 2 tentatives vers Hugging Face, puis **échec du chargement du modèle**. Sans Internet, l'API "
        "ne démarrait pas. La page demandait aussi son icône à Google (3 requêtes).",
        "- **Correction** : le modèle est lu sur le disque d'abord ; il n'est téléchargé que la première fois. "
        "L'icône est un fichier local.",
        "- **Après** : 0 requête vers Internet (API, chat avec Ollama, 4 vues). Pour la démonstration, je referai le "
        "test en coupant le Wi-Fi.\n",

        "## 8. Vérification et limites",
        f"- **{F['n_tests']} tests** passent, dont 15 nouveaux : indicateurs comptés à la main, routes `/analyse`, "
        "chargement du modèle sans réseau, chaque vue de la page, règles de couleur.",
        "- J'ai regardé chaque vue dans Edge. Les captures ont montré des noms coupés et un nom sur deux caché : "
        "corrigé.",
        "- **Limites** : les mots-clés ne comptent pas les synonymes ; la carte 2D est très simplifiée ; la "
        "projection prend 19 s la première fois.",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("dataviz (visualisation de données)", "trực quan hóa dữ liệu: biểu đồ"),
    ("mode analytique / conversationnel", "chế độ phân tích (tổng quan) / chế độ trò chuyện (chat)"),
    ("indicateur", "chỉ số (con số tóm tắt)"),
    ("infobulle", "chú thích hiện ra khi rê chuột lên biểu đồ"),
    ("histogramme", "biểu đồ phân bố (đếm số đoạn theo từng khoảng độ dài)"),
    ("carte de chaleur", "bản đồ nhiệt: ô càng đậm, giá trị càng lớn"),
    ("camembert", "biểu đồ tròn (hình bánh)"),
    ("ACP (analyse en composantes principales)", "PCA: giảm 768 chiều xuống 2 chiều, giữ các hướng khác nhau nhiều nhất"),
    ("nuage de points", "biểu đồ phân tán (mỗi điểm một đoạn)"),
    ("pour 1 000 mots", "trên 1 000 từ: để tài liệu dài không thắng chỉ vì dài"),
    ("hors ligne", "không cần Internet (offline)"),
    ("proxy", "chương trình trung gian; ở đây: chặn mọi kết nối Internet và ghi lại"),
    ("daltonien", "người mù màu"),
    ("similarité cosinus", "độ tương đồng cosin giữa câu hỏi và đoạn"),
]


def report_vi(F: dict) -> str:
    tp = F["top_phish"]
    L = [
        "# PhishRAG — Bước 7 (Étape 7): dataviz và chế độ phân tích",
        f"*Bản tiếng Việt của 1_rapport_etape7_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Fiche yêu cầu gì (Ce que demande la fiche)",
        "- Tính các **chỉ số** trên corpus và trên cơ sở dữ liệu vector: định dạng, từ khóa, độ dài đoạn.",
        "- Hiển thị trong giao diện bằng **biểu đồ tương tác**.",
        "- Có hai cách nhìn: **chế độ trò chuyện** (chat, cho câu hỏi cụ thể) và **chế độ phân tích** (tổng quan "
        "corpus).",
        "- Tôi điền trang « Exploration » đã chuẩn bị ở bước 6. Trang có **4 phần**: Corpus, Vecteurs (2D), "
        "Évaluation, Une question.\n",

        "## 2. Chọn thư viện biểu đồ (Choisir la bibliothèque)",
        table(["Tiêu chí", "Altair", "Plotly", "Matplotlib", "st.bar_chart"], library_rows(vi=True),
              [30, 18, 18, 17, 17], small=True),
        "- **Tôi chọn Altair.** Tương tác, đã cài sẵn cùng Streamlit, vẽ được mọi biểu đồ tôi cần. Plotly cũng được, "
        "nhưng thêm một gói mà không có lợi gì thêm ở đây.",
        "- Matplotlib cho ảnh tĩnh: tôi giữ nó cho hình trong báo cáo PDF.",
        "- **Quy tắc đọc**: dùng cột thay vì biểu đồ tròn (so độ dài dễ hơn so góc); mỗi màu một vai trò (tiếng Pháp "
        "xanh dương, tiếng Anh cam, đã kiểm tra cho người mù màu); mỗi biểu đồ một trục; mỗi biểu đồ có chú thích "
        "khi rê chuột và bảng dữ liệu.\n",

        "## 3. Dữ liệu lấy từ đâu (D'où viennent les données)",
        "Giao diện vẫn không import code RAG. Tôi thêm **ba route** vào API:",
        table(["Route", "Nội dung", "Lần gọi đầu"], route_rows(vi=True), [26, 60, 14], small=True),
        "- API tính mỗi kết quả một lần rồi giữ lại. Index lại thì xóa.",
        "- Từ khóa được đếm trong văn bản sạch của bước 2, không phải trong các đoạn: các đoạn chồng lên nhau, một từ "
        "có thể bị đếm hai lần.",
        f"- {F['n_kw']} từ khóa của chủ đề (Pháp và Anh) nằm trong `config.yaml`.\n",

        "## 4. Phần « Corpus »",
        shot("rapport_editeurs.png", 11),
        f"- **{frn(F['en'])} %** số đoạn là tiếng Anh, dù {F['n_fr_docs']}/{F['n_docs']} tài liệu là tiếng Pháp. Các "
        f"RFC của IETF rất dài ({num(F['ietf'])} đoạn trên {num(F['n_passages'])}).",
        shot("rapport_tailles.png", 11),
        f"- {frn(F['full'])} % đoạn dài 280 đến {F['taille']} ký tự. {frn(F['short'])} % ngắn hơn 150 ký tự: đó là "
        "cuối trang. Một đoạn không bao giờ vượt qua một trang, để trích dẫn vẫn đúng.",
        shot("rapport_mots_cles.png", 10),
        "- Bản đồ nhiệt cho thấy **chủ đề của từng tài liệu**, tính trên 1 000 từ. Ví dụ: « phishing » xuất hiện "
        f"{frn(tp['pour_1000_mots'])} lần trên 1 000 từ trong « {tp['document']} » (MITRE). SPF, DKIM, DMARC nằm "
        "trong RFC và Wikipédia; « virement » gần như chỉ có trong fiche về lệnh chuyển tiền giả.\n",

        "## 5. Phần « Vecteurs (2D) »",
        shot("rapport_vecteurs.png", 10.5),
        "- Mỗi điểm là một đoạn. 768 số của nó được giảm còn 2 bằng **ACP** (PCA): giữ hai hướng mà các đoạn khác "
        "nhau nhiều nhất.",
        f"- **Nhận xét: trục 1 tách trước hết theo ngôn ngữ** (Pháp bên trái, Anh bên phải). Nhưng nó chỉ thể hiện "
        f"{frn(F['v1'], 0)} % khác biệt, trục 2 thể hiện {frn(F['v2'], 0)} %. Bản đồ rất đơn giản hóa; trang có ghi rõ.",
        "- Tôi chọn ACP thay vì t-SNE hay UMAP: vài dòng numpy, không cần thư viện, kết quả luôn giống nhau.\n",

        "## 6. Phần « Évaluation » và « Une question »",
        "- **Évaluation**: các so sánh đã dùng để chọn, trên một trang. Bước 3: hit@1 và hit@5 của 18 cấu hình. "
        "Bước 5: chất lượng và tốc độ của các LLM ở hai vòng.",
        shot("rapport_question.png", 10.5),
        "- **Une question**: với một câu hỏi trong chat, thấy độ tương đồng của các đoạn tìm được và đoạn nào LLM đã "
        "trích [n]. Cũng có thể tìm kiếm không cần LLM (dưới 1 giây).",
        "- Ví dụ (Q15): 5 đoạn cùng một mục; LLM trích hai đoạn tốt nhất. Điểm rất gần nhau: chỉ nhìn độ tương đồng "
        "thì không biết câu trả lời có trong corpus hay không.\n",

        "## 7. Không cần Internet (Sans Internet)",
        "- Ở bước 6, tôi thấy API liên lạc với trang Hugging Face khi khởi động.",
        "- **Cách đo**: chạy API và giao diện qua một chương trình nhỏ chặn mọi kết nối Internet và ghi lại địa chỉ. "
        "Tôi không tắt mạng của máy.",
        "- **Trước**: 2 lần gọi đến Hugging Face, rồi **không tải được model**. Không có Internet thì API không khởi "
        "động được. Trang web cũng xin biểu tượng từ Google (3 lần).",
        "- **Sửa**: model được đọc từ đĩa trước; chỉ tải về lần đầu tiên. Biểu tượng là file trên máy.",
        "- **Sau**: 0 lần gọi ra Internet (API, chat với Ollama, 4 phần). Để demo, tôi sẽ thử lại bằng cách tắt Wi-Fi.\n",

        "## 8. Kiểm tra và giới hạn (Vérification et limites)",
        f"- **{F['n_tests']} bài test** đạt, trong đó 15 bài mới: chỉ số đếm tay, route `/analyse`, tải model không cần "
        "mạng, từng phần của trang, quy tắc màu.",
        "- Tôi xem từng phần trong Edge. Ảnh chụp cho thấy tên bị cắt và một nửa tên bị ẩn: đã sửa.",
        "- **Giới hạn**: từ khóa không đếm từ đồng nghĩa; bản đồ 2D rất đơn giản hóa; phép chiếu mất 19 giây lần đầu.\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [36, 64], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    script = [
        ("À l'étape 7, j'ai ajouté un mode analytique à côté du chat.",
         "Ở bước 7, tôi thêm chế độ phân tích bên cạnh chat."),
        ("La page Exploration a quatre vues : corpus, vecteurs, évaluation et une question.",
         "Trang Exploration có bốn phần: corpus, vector, đánh giá và một câu hỏi."),
        ("J'ai choisi Altair : il est interactif et déjà installé avec Streamlit.",
         "Tôi chọn Altair: tương tác và đã cài sẵn cùng Streamlit."),
        ("Les données viennent de trois nouvelles routes de l'API.",
         "Dữ liệu đến từ ba route mới của API."),
        (f"{frn(F['en'], 0)} % des passages sont en anglais : les RFC sont très longues.",
         f"{frn(F['en'], 0)} % số đoạn là tiếng Anh: các RFC rất dài."),
        ("La carte de chaleur montre les thèmes de chaque document, pour 1 000 mots.",
         "Bản đồ nhiệt cho thấy chủ đề của từng tài liệu, trên 1 000 từ."),
        ("Sur la carte en 2D, l'axe 1 sépare d'abord le français et l'anglais.",
         "Trên bản đồ 2D, trục 1 tách trước hết tiếng Pháp và tiếng Anh."),
        ("Pour une question, on voit les passages trouvés et ceux que le LLM a cités.",
         "Với một câu hỏi, thấy các đoạn tìm được và đoạn nào LLM đã trích."),
        ("L'API ne contacte plus Internet : le modèle est lu sur le disque.",
         "API không còn liên lạc Internet: model được đọc từ đĩa."),
        ("Chaque graphique a une infobulle et son tableau de données.",
         "Mỗi biểu đồ có chú thích khi rê chuột và bảng dữ liệu."),
    ]
    qa = [
        ("Pourquoi pas un camembert, comme dans la fiche ?",
         "On compare mieux des longueurs que des angles. Avec 4 formats ou 11 éditeurs, les barres sont plus "
         "lisibles.",
         "Sao không dùng biểu đồ tròn như fiche? — So độ dài dễ hơn so góc. Với 4 định dạng hay 11 nhà xuất bản, "
         "cột dễ đọc hơn."),
        ("Pourquoi Altair et pas Plotly ?",
         "Les deux sont interactifs et locaux. Altair est déjà installé avec Streamlit ; Plotly ajoute un paquet sans "
         "rien de plus pour mes graphiques.",
         "Sao Altair mà không Plotly? — Cả hai đều tương tác và cục bộ. Altair đã có sẵn; Plotly thêm một gói mà "
         "không có lợi thêm."),
        ("Que montre la carte en deux dimensions ?",
         f"Chaque point est un passage. L'axe 1 sépare surtout les langues. Elle ne montre que {frn(F['v1'] + F['v2'], 0)} "
         "% des différences : c'est une vue simplifiée.",
         f"Bản đồ 2D cho thấy gì? — Mỗi điểm là một đoạn. Trục 1 chủ yếu tách ngôn ngữ. Chỉ thể hiện "
         f"{frn(F['v1'] + F['v2'], 0)} % khác biệt: đây là hình đơn giản hóa."),
        ("Comment avez-vous vérifié que tout marche sans Internet ?",
         "J'ai lancé l'API et l'interface derrière un programme qui refuse toute connexion et note les adresses. "
         "Avant : Hugging Face et Google. Après : aucune.",
         "Làm sao kiểm tra chạy không cần Internet? — Chạy API và giao diện qua chương trình chặn mọi kết nối và ghi "
         "địa chỉ. Trước: Hugging Face và Google. Sau: không có."),
        ("Pourquoi compter les mots-clés pour 1 000 mots ?",
         "Sinon les longues RFC sont toujours en tête, seulement parce qu'elles sont longues.",
         "Sao đếm từ khóa trên 1 000 từ? — Nếu không, RFC dài luôn đứng đầu chỉ vì dài."),
    ]
    L = ["# Aide-mémoire oral — Étape 7",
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


def etape7_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = facts()
        if "rapport" in kinds:
            docs.append((doc_name(7, "rapport"), report_fr(F), "PhishRAG — Rapport de l'Étape 7",
                         FR_CHARS + ["Altair", "GET /analyse/corpus"], 5))
        if "vi" in kinds:
            docs.append((doc_name(7, "vi"), report_vi(F), "PhishRAG — Báo cáo Bước 7 (bản tiếng Việt)",
                         VI_CHARS + ["biểu đồ", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(7, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 7",
                         ["Étape", "ç", "biểu đồ", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape7
        docs.append((doc_name(7, "code"), code_etape7(), "PhishRAG — Cấu trúc code, Bước 7 (Étape 7)",
                     VI_CHARS + ["é"], 6))
    return docs

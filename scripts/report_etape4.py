"""Content of the Étape 4 documents (vector store and REST API), written to docs/etape4/.

    1_rapport_etape4_fr.pdf     report for the teacher, simple French (B1), at most 5 pages
    2_rapport_etape4_vi.pdf     same content in Vietnamese
    3_aide_memoire_etape4.pdf   oral script FR/VI, likely questions, FR-VI glossary
    4_code_etape4_vi.pdf        code structure (content in report_code.py)
    figures/architecture_etape4.png   the two paths: indexing and search

Numbers come from data/audit/comparaison_bases.json (scripts/compare_vectorstores.py),
data/audit/api_recherche.json (scripts/check_api.py), data/audit/parsing.json, data/chunks/meta.json,
data/eval/resultats_boucle_k.json and docs/etape4/exemple_api.json (a real answer of the API).
The sentences are written by hand.
"""
from __future__ import annotations

import json
from datetime import date

from build_report import FR_CHARS, MOIS, VI_CHARS, doc_name, fig_ref, num, table  # noqa: E402
from phishrag.config import get_config, path  # noqa: E402

# Measures made by hand on 15/11 and written in docs/CHOIX.md (not saved by a script).
FIRST_SEARCH_S = 9.9      # first search when the model is loaded at that moment
STARTUP_S = 11            # server start with model preloading
Q11_SCORE, Q01_SCORE = 0.868, 0.876
DECORATIONS = 89          # also in data/audit/parsing.json (decorations_retirees, pdf04)


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def fr2(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def frn(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def today_fr() -> str:
    t = date.today()
    return f"{t.day} {MOIS[t.month - 1]} {t.year}"


def collect_facts() -> dict:
    from report_etape2 import count_tests

    comp = load(path("audit") / "comparaison_bases.json")
    api = load(path("audit") / "api_recherche.json")
    parsing = {r["id"]: r for r in load(path("audit") / "parsing.json")}
    meta = load(path("chunks") / "meta.json")
    boucle = load(path("questions").parent / "resultats_boucle_k.json")
    example = load(path("docs") / "etape4" / "exemple_api.json")
    bases = {b["base"].split()[0]: b for b in comp["bases"]}  # numpy, FAISS, Chroma
    step3_mrr = bases["numpy"]["mrr"]  # exact search of Étape 3, same questions
    return {"comp": comp, "bases": bases, "api": api, "pdf04": parsing["pdf04"], "meta": meta,
            "best": boucle["meilleure"], "example": example, "hit": example["search_Q01"]["resultats"][0],
            "q01": example["search_Q01"]["question"], "n_tests": count_tests(),
            "step3_mrr": step3_mrr, "top_k": get_config()["retrieval"]["top_k"], "max_k": get_config()["retrieval"]["max_k"]}


def architecture_figure():
    from report_code import flow_diagram

    return flow_diagram([
        [("data/chunks/", "passages + vecteurs de l'étape 3", "data"),
         ("Question de l'utilisateur", "texte en français ou en anglais", "data")],
        [("POST /index", "range les passages dans la base", "script"),
         ("POST /search", "vectorise la question (même modèle e5)", "script")],
        [("Chroma (data/chroma/)", "vecteur + texte + métadonnées ; nom du modèle", "module")],
        [("K passages les plus proches", "texte, fichier, page ou section, titre, score", "data")],
    ], "architecture_etape4", etape=4, labels=["requête HTTP", "vecteurs", "similarité cosinus"])


# --------------------------------------------------------------------------- #
# Shared tables
# --------------------------------------------------------------------------- #
def bases_rows(F: dict, vi: bool = False) -> list[list[str]]:
    yes, no = ("có", "không") if vi else ("oui", "non")
    label = {"numpy": "numpy (bước 3)" if vi else "numpy (étape 3)", "FAISS": "FAISS", "Chroma": "**Chroma**"}
    exact = "chính xác" if vi else "exacte"
    approx = "gần đúng" if vi else "approchée"
    rows = []
    for key in ("numpy", "FAISS", "Chroma"):
        b = F["bases"][key]
        rows.append([label[key], exact if b["recherche"] == "exacte" else approx,
                     f"{frn(b['indexation_s'], 2)} s", f"{frn(b['taille_disque_mo'])} Mo",
                     f"{frn(b['recherche_ms_mediane'], 2)} ms", f"{frn(100 * b['accord_top5_avec_exacte'])} %",
                     f"{fr2(b['hit@5'])} / {b['mrr']:.3f}".replace(".", ","),
                     yes if key == "Chroma" else no, no])
    server = ["Qdrant", approx, "—", "—", "—", "—", "—", yes, "có (Docker)" if vi else "oui (Docker)"]
    pg = ["pgvector", f"{exact} / {approx}", "—", "—", "—", "—", "—", yes,
          "có (PostgreSQL)" if vi else "oui (PostgreSQL)"]
    return rows + [server, pg]


def passage_rows(F: dict, vi: bool = False) -> list[list[str]]:
    h = F["hit"]
    text = h["texte"].replace("\n", " ")
    text = text[:120] + "…" if len(text) > 120 else text
    if vi:
        return [["id", h["id"], "tên file (không đuôi) + số thứ tự"],
                ["embedding", f"{F['meta']['dimension']} số", "vector của bước 3 (multilingual-e5-base)"],
                ["document", text, "văn bản của đoạn, trả lại cho người dùng"],
                ["metadata", f"source = {h['source']} ; format = {h['format']} ; page = {h['page']} ; "
                             f"titre = « {h['titre']} »", "để trích dẫn: file + trang (hoặc mục)"]]
    return [["id", h["id"], "nom du fichier sans extension + numéro"],
            ["embedding", f"{F['meta']['dimension']} nombres", "le vecteur de l'étape 3 (multilingual-e5-base)"],
            ["document", text, "le texte du passage, rendu à l'utilisateur"],
            ["metadata", f"source = {h['source']} ; format = {h['format']} ; page = {h['page']} ; "
                         f"titre = « {h['titre']} »", "pour citer : fichier + page (ou section)"]]


def routes_rows(F: dict, vi: bool = False) -> list[list[str]]:
    if vi:
        return [["POST /index", "—", "số đoạn đã index (nb_passages_indexes), số tài liệu, model, thời gian"],
                ["GET /stats", "—", "số đoạn và tài liệu theo định dạng, model, cách cắt, ngày index"],
                ["POST /search", f"question, k (mặc định {F['top_k']}, tối đa {F['max_k']})",
                 "K đoạn: văn bản, file, trang hoặc mục, tiêu đề, điểm cosin"]]
    return [["POST /index", "—", "nombre de passages indexés (nb_passages_indexes), documents, modèle, durée"],
            ["GET /stats", "—", "passages et documents par format, modèle, découpage, date d'indexation"],
            ["POST /search", f"question, k (défaut {F['top_k']}, au plus {F['max_k']})",
             "K passages : texte, fichier, page ou section, titre, score cosinus"]]


def api_scores(F: dict) -> dict:
    g = F["api"]["resultats"]["global"]
    q18 = next(q for q in F["api"]["resultats"]["questions"] if q["id"] == "Q18")["rang"]
    return {**g, "q18": q18, "med": F["api"]["temps_recherche_ms"]["mediane"],
            "max": F["api"]["temps_recherche_ms"]["max"], "n": g["n"]}


# --------------------------------------------------------------------------- #
# 1. French report
# --------------------------------------------------------------------------- #
def report_fr(F: dict, fig) -> str:
    b, m, s = F["bases"], F["meta"], api_scores(F)
    ch, npy = b["Chroma"], b["numpy"]
    st = F["example"]["stats"]
    L = [
        "# PhishRAG — Étape 4 : base vectorielle et API REST",
        f"**Auteur :** ..............................................  **Date :** {today_fr()}\n",

        "## 1. Le but de l'étape",
        "- À l'étape 3, j'ai produit des **passages** et leurs **vecteurs** (listes de nombres qui représentent le "
        "sens). Ils sont dans des fichiers.",
        "- À l'étape 4, je les range dans une **base vectorielle** : un logiciel qui garde les vecteurs et retrouve "
        "vite les plus proches d'une question.",
        "- Ensuite, je crée une **API REST** : un programme qui reçoit des requêtes par le réseau (HTTP) et répond "
        "en JSON. Le front-end de l'étape 6 passera seulement par elle.",
        f"- **Entrée :** `data/chunks/` ({num(m['nb_passages'])} passages, {m['dimension']} nombres chacun). "
        "**Sortie :** la base `data/chroma/` et une API avec trois routes, comme dans la fiche exemple.",
        f"![Architecture]({fig_ref(fig)})\n",

        "## 2. Une correction de l'étape 2 avant de commencer",
        "- En relisant des passages à l'étape 3, j'ai vu deux défauts dans le **guide d'hygiène de l'ANSSI**.",
        table(["Défaut", "Avant", "Après"], [
            ["Badges de niveau et numéros de chapitre lus comme des titres",
             "titre « /RENFORcé » donné aux passages suivants", f"{DECORATIONS} éléments retirés"],
            ["Numéro de la mesure au milieu du titre",
             "« Limiter au strict besoin 29 opérationnel… »",
             "« 29 Limiter au strict besoin opérationnel… »"],
        ], [36, 34, 30], small=True),
        "- Les **42 mesures** ont maintenant leur numéro au début du titre. Un test le vérifie.",
        "- J'ai relancé la comparaison de l'étape 3 : **le choix ne change pas** (e5-base, taille fixe de 300 "
        "caractères, mêmes scores). Une seule configuration sur 18 change un peu.\n",

        "## 3. Choisir la base vectorielle",
        "La fiche propose Chroma, FAISS, Qdrant et pgvector. J'ai **mesuré** les bases qui fonctionnent dans "
        f"Python, sur les mêmes {num(m['nb_passages'])} passages et les mêmes {F['comp']['nb_questions']} questions "
        "(script `compare_vectorstores.py`). « Accord » : part du top 5 identique à la recherche exacte.",
        table(["Base", "Recherche", "Indexation", "Disque", "1 recherche", "Accord", "hit@5 / MRR",
               "Textes + métadonnées", "Serveur"], bases_rows(F), [13, 11, 10, 9, 11, 8, 13, 13, 12], small=True),
        "- **Je choisis Chroma.** Il garde dans une seule base le vecteur, le texte et les **métadonnées** "
        "(fichier, page). Avec FAISS, il faut relier soi-même chaque vecteur à son texte.",
        "- Chroma est **embarqué** : un `pip install` suffit, sans serveur. Qdrant et pgvector demandent un "
        "serveur (Docker ou PostgreSQL). Je ne les ai donc pas mesurés.",
        f"- **Le prix du choix :** Chroma est plus lent ({frn(ch['recherche_ms_mediane'], 1)} ms contre "
        f"{frn(npy['recherche_ms_mediane'], 2)} ms). C'est négligeable : vectoriser la question prend environ 50 ms, "
        "et le LLM de l'étape 5 plusieurs secondes.",
        f"- Chroma fait une recherche **approchée** (HNSW, un graphe de voisins). Le top 5 est identique à "
        f"{frn(100 * ch['accord_top5_avec_exacte'])} %. Les scores hit@K ne changent pas.\n",

        "## 4. Ce que la base garde pour chaque passage",
        "Exemple réel : le meilleur passage pour la question Q01.",
        table(["Champ", "Exemple", "Rôle"], passage_rows(F), [13, 55, 32], small=True),
        "- La **collection** (l'ensemble des passages) garde aussi le **nom du modèle**, la dimension, le découpage "
        "et la date d'indexation.",
        "- `POST /index` **supprime et reconstruit** toute la base, comme le conseille la fiche après chaque "
        f"changement. Mesure : {num(st['nb_passages'])} passages indexés en 2,9 s.\n",

        "## 5. Deux pièges de la fiche, et ce que je fais",
        "- **« Deux modèles différents ».** Indexer avec un modèle et chercher avec un autre donne des résultats "
        "absurdes. À chaque recherche, l'API compare le modèle de la question au modèle écrit dans la base. "
        "S'ils sont différents, elle répond par une **erreur claire** au lieu de mauvais résultats.",
        "- **Ce que j'ai découvert :** si on donne un **texte** à Chroma, il télécharge **sans prévenir** son "
        "propre modèle, all-MiniLM-L6-v2, celui que la fiche déconseille en français. Mon code donne donc "
        "**seulement des vecteurs** à Chroma.",
        "- **« Métadonnées oubliées ».** Chaque passage a son fichier, son format et sa page (ou section). Un test "
        f"le vérifie sur les {num(m['nb_passages'])} passages. Chroma refuse une valeur vide : un passage HTML n'a "
        "pas de page, il a un numéro de section.",
        "- J'ai aussi coupé la **télémétrie** de Chroma (envoi de statistiques d'usage) : le projet reste local.\n",

        "## 6. L'API (FastAPI et Uvicorn)",
        table(["Route", "Entrée", "Sortie"], routes_rows(F), [16, 30, 54], small=True),
        "- **FastAPI** vérifie chaque requête : une question vide ou `k = 500` donne une erreur 422 claire. Il crée "
        "aussi une page de test, `/docs`, utile pour la démonstration.",
        "- Si la base est vide, ou si le modèle n'est pas le bon, l'API répond par une erreur 409 avec la solution "
        "(« lancer POST /index »).",
        f"- **Mesure :** sans préparation, la première recherche prend {frn(FIRST_SEARCH_S)} s (chargement du "
        f"modèle). Je charge donc le modèle au démarrage du serveur ({STARTUP_S} s). Ensuite, une recherche prend "
        f"**{s['med']:.0f} ms** (médiane).",
        f"- Réponse réelle pour Q01 (« {F['q01'][:70]}… ») : 1er passage = {F['hit']['source']}, "
        f"{F['hit']['localisation']}, score {frn(F['hit']['score'], 3)}. C'est la bonne page.\n",

        "## 7. La vérification",
        f"- J'envoie mes **{s['n']} questions** à l'API, comme le fera le front-end (script `check_api.py`).",
        f"- Résultat : hit@1 **{fr2(s['hit@1'])}**, hit@5 **{fr2(s['hit@5'])}**, MRR {frn(s['mrr'], 3)} "
        f"(étape 3 : {frn(F['step3_mrr'], 3)}). "
        f"C'est le même résultat qu'à l'étape 3 : la chaîne fichier → base → API ne perd rien. Seule Q18 "
        f"change de rang (de 5 à {s['q18']}), à cause de la recherche approchée.",
        f"- **{F['n_tests']} tests** automatiques (pytest) passent, dont des tests des trois routes. Ils utilisent "
        "un faux modèle et une base temporaire : ils durent quelques secondes.\n",

        "## 8. Ce que je retiens pour l'étape 5",
        f"- **Q11** (réponse absente du corpus) obtient un score de {frn(Q11_SCORE, 3)}, presque comme Q01 "
        f"({frn(Q01_SCORE, 3)}). Avec ce modèle, tous les scores sont proches. **Un seuil sur le score ne peut pas "
        "détecter une question hors sujet.** Le LLM devra dire « je ne sais pas » grâce au prompt.",
        "- **Questions de test finales.** J'écris moi-même un nouveau jeu de questions "
        "(`data/eval/questions_test.md`). Il ne sert jamais à choisir un réglage. Je l'utiliserai une seule fois à "
        "l'étape 5 et une seule fois à l'étape 8. Raison : mes 21 questions ont servi à choisir ; un score mesuré "
        "sur elles est donc trop optimiste.",
        "- **Limites :** deux petits défauts de lecture restent (un titre du rapport CERT-FR, une ligne du CERT "
        "Santé). Les passages de 300 caractères sont souvent coupés en pleine phrase : à l'étape 5, je comparerai "
        "les réponses du LLM avec des passages plus longs (paragraphes de 800 caractères).",
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 2. Vietnamese version
# --------------------------------------------------------------------------- #
GLOSSARY = [
    ("base vectorielle", "cơ sở dữ liệu vector: lưu vector và tìm nhanh các vector gần nhất"),
    ("API REST", "chương trình nhận yêu cầu qua HTTP và trả lời bằng JSON"),
    ("route (point d'accès)", "một địa chỉ của API, ví dụ POST /search"),
    ("requête / réponse", "yêu cầu / phản hồi"),
    ("indexer, indexation", "đưa các đoạn và vector vào cơ sở dữ liệu"),
    ("collection", "tập hợp các đoạn trong Chroma (giống một bảng)"),
    ("métadonnées", "metadata: thông tin đi kèm (file, trang, tiêu đề) để trích dẫn"),
    ("embarquée", "nhúng: chạy bên trong Python, không cần server riêng"),
    ("recherche exacte / approchée", "tìm kiếm chính xác / gần đúng"),
    ("HNSW", "đồ thị các điểm lân cận, giúp tìm nhanh (gần đúng)"),
    ("score cosinus", "điểm tương đồng cosin, từ 0 đến 1"),
    ("préchargement", "tải trước model khi khởi động server"),
    ("télémétrie", "gửi thống kê sử dụng về nhà phát triển"),
    ("erreur 409 / 422", "lỗi xung đột (ví dụ: chưa index) / lỗi dữ liệu gửi lên sai"),
    ("questions de test finales", "bộ câu hỏi kiểm tra cuối, không dùng để chọn cấu hình"),
]


def report_vi(F: dict, fig) -> str:
    b, m, s = F["bases"], F["meta"], api_scores(F)
    ch, npy = b["Chroma"], b["numpy"]
    st = F["example"]["stats"]
    L = [
        "# PhishRAG — Bước 4 (Étape 4): cơ sở dữ liệu vector và API REST",
        f"*Bản tiếng Việt của 1_rapport_etape4_fr.pdf, để tác giả hiểu nội dung. Ngày {date.today():%d/%m/%Y}.*\n",

        "## 1. Mục tiêu của bước này (Le but de l'étape)",
        "- Ở bước 3, tôi đã tạo **các đoạn** (*passages*) và **vector** của chúng (dãy số biểu diễn ý nghĩa). "
        "Chúng nằm trong các file.",
        "- Ở bước 4, tôi đưa chúng vào một **cơ sở dữ liệu vector** (*base vectorielle*): phần mềm lưu vector và "
        "tìm nhanh các vector gần câu hỏi nhất.",
        "- Sau đó, tôi tạo một **API REST**: chương trình nhận yêu cầu qua mạng (HTTP) và trả lời bằng JSON. "
        "Front-end của bước 6 sẽ chỉ đi qua API này.",
        f"- **Đầu vào:** `data/chunks/` ({num(m['nb_passages'])} đoạn, mỗi đoạn {m['dimension']} số). "
        "**Đầu ra:** cơ sở dữ liệu `data/chroma/` và một API có ba route, giống fiche ví dụ.",
        f"![Architecture]({fig_ref(fig)})\n",

        "## 2. Sửa lỗi của bước 2 trước khi bắt đầu (Une correction de l'étape 2)",
        "- Khi đọc lại các đoạn ở bước 3, tôi thấy hai lỗi trong **hướng dẫn vệ sinh tin học của ANSSI** "
        "(*guide d'hygiène*).",
        table(["Lỗi", "Trước", "Sau"], [
            ["Nhãn mức độ (STANDARD / RENFORCÉ) và số chương bị đọc thành tiêu đề",
             "tiêu đề « /RENFORcé » gán cho các đoạn sau đó", f"bỏ {DECORATIONS} phần tử"],
            ["Số của biện pháp nằm giữa tiêu đề", "« Limiter au strict besoin 29 opérationnel… »",
             "« 29 Limiter au strict besoin opérationnel… »"],
        ], [36, 34, 30], small=True),
        "- Bây giờ **42 biện pháp** đều có số ở đầu tiêu đề. Có một bài test kiểm tra điều này.",
        "- Tôi chạy lại so sánh của bước 3: **lựa chọn không đổi** (e5-base, độ dài cố định 300 ký tự, cùng điểm "
        "số). Chỉ một cấu hình trong 18 thay đổi một chút.\n",

        "## 3. Chọn cơ sở dữ liệu vector (Choisir la base)",
        "Fiche đề xuất Chroma, FAISS, Qdrant và pgvector. Tôi **đo** các cơ sở dữ liệu chạy được trong Python, "
        f"trên cùng {num(m['nb_passages'])} đoạn và cùng {F['comp']['nb_questions']} câu hỏi (script "
        "`compare_vectorstores.py`). « Khớp »: tỉ lệ top 5 giống tìm kiếm chính xác.",
        table(["Cơ sở dữ liệu", "Tìm kiếm", "Index", "Đĩa", "1 lần tìm", "Khớp", "hit@5 / MRR",
               "Văn bản + metadata", "Server"], bases_rows(F, vi=True), [13, 11, 10, 9, 11, 8, 13, 13, 12],
              small=True),
        "- **Tôi chọn Chroma.** Nó giữ trong một chỗ: vector, văn bản và **metadata** (file, trang). Với FAISS, "
        "phải tự nối mỗi vector với văn bản của nó.",
        "- Chroma là **nhúng** (*embarquée*): chỉ cần `pip install`, không cần server. Qdrant và pgvector cần server "
        "(Docker hoặc PostgreSQL). Vì vậy tôi không đo chúng.",
        f"- **Cái giá của lựa chọn:** Chroma chậm hơn ({frn(ch['recherche_ms_mediane'], 1)} ms so với "
        f"{frn(npy['recherche_ms_mediane'], 2)} ms). Không đáng kể: vector hóa câu hỏi mất khoảng 50 ms, còn LLM ở "
        "bước 5 mất vài giây.",
        f"- Chroma tìm **gần đúng** (HNSW, một đồ thị các điểm lân cận). Top 5 giống tìm chính xác "
        f"{frn(100 * ch['accord_top5_avec_exacte'])} %. Điểm hit@K không đổi.\n",

        "## 4. Cơ sở dữ liệu lưu gì cho mỗi đoạn (Ce que la base garde)",
        "Ví dụ thật: đoạn tốt nhất cho câu hỏi Q01.",
        table(["Trường", "Ví dụ", "Vai trò"], passage_rows(F, vi=True), [13, 55, 32], small=True),
        "- **Collection** (tập hợp các đoạn) còn lưu **tên model**, số chiều, cách cắt và ngày index.",
        "- `POST /index` **xóa và tạo lại** toàn bộ cơ sở dữ liệu, như fiche khuyên sau mỗi thay đổi. Đo được: "
        f"{num(st['nb_passages'])} đoạn được index trong 2,9 giây.\n",

        "## 5. Hai cái bẫy của fiche, và cách tôi tránh (Deux pièges)",
        "- **« Hai model khác nhau ».** Index bằng một model rồi tìm bằng model khác sẽ cho kết quả vô nghĩa. Mỗi "
        "lần tìm, API so sánh model của câu hỏi với model ghi trong cơ sở dữ liệu. Nếu khác nhau, API trả về **lỗi "
        "rõ ràng** thay vì kết quả sai.",
        "- **Điều tôi phát hiện:** nếu đưa **văn bản** cho Chroma, nó **tự tải mà không báo** model riêng của nó, "
        "all-MiniLM-L6-v2, chính là model fiche khuyên không dùng cho tiếng Pháp. Vì vậy code của tôi **chỉ đưa "
        "vector** cho Chroma.",
        "- **« Quên metadata ».** Mỗi đoạn có file, định dạng và trang (hoặc mục). Một bài test kiểm tra trên cả "
        f"{num(m['nb_passages'])} đoạn. Chroma không nhận giá trị rỗng: một đoạn HTML không có trang, nó có số mục.",
        "- Tôi cũng tắt **telemetry** của Chroma (gửi thống kê sử dụng): dự án vẫn hoàn toàn cục bộ.\n",

        "## 6. API (FastAPI và Uvicorn)",
        table(["Route", "Đầu vào", "Đầu ra"], routes_rows(F, vi=True), [16, 30, 54], small=True),
        "- **FastAPI** kiểm tra mỗi yêu cầu: câu hỏi rỗng hoặc `k = 500` sẽ cho lỗi 422 rõ ràng. Nó cũng tạo trang "
        "thử `/docs`, tiện cho buổi demo.",
        "- Nếu cơ sở dữ liệu rỗng, hoặc model không đúng, API trả lỗi 409 kèm cách sửa (« lancer POST /index »).",
        f"- **Đo được:** nếu không chuẩn bị, lần tìm đầu tiên mất {frn(FIRST_SEARCH_S)} giây (tải model). Vì vậy tôi "
        f"tải model khi khởi động server ({STARTUP_S} giây). Sau đó, một lần tìm chỉ mất **{s['med']:.0f} ms** "
        "(trung vị).",
        f"- Phản hồi thật cho Q01: đoạn đầu tiên = {F['hit']['source']}, {F['hit']['localisation']}, điểm "
        f"{frn(F['hit']['score'], 3)}. Đúng trang.\n",

        "## 7. Kiểm tra (La vérification)",
        f"- Tôi gửi **{s['n']} câu hỏi** của mình đến API, giống như front-end sẽ làm (script `check_api.py`).",
        f"- Kết quả: hit@1 **{fr2(s['hit@1'])}**, hit@5 **{fr2(s['hit@5'])}**, MRR {frn(s['mrr'], 3)} "
        f"(bước 3: {frn(F['step3_mrr'], 3)}). Giống kết quả "
        "bước 3: chuỗi file → cơ sở dữ liệu → API không mất gì. Chỉ Q18 đổi hạng (từ 5 thành "
        f"{s['q18']}), do tìm kiếm gần đúng.",
        f"- **{F['n_tests']} bài kiểm thử** (pytest) đều đạt, gồm các test cho ba route. Chúng dùng model giả và cơ "
        "sở dữ liệu tạm: chạy trong vài giây.\n",

        "## 8. Điều cần nhớ cho bước 5 (Ce que je retiens)",
        f"- **Q11** (câu trả lời không có trong corpus) có điểm {frn(Q11_SCORE, 3)}, gần bằng Q01 "
        f"({frn(Q01_SCORE, 3)}). Với model này, mọi điểm đều gần nhau. **Không thể dùng ngưỡng điểm để phát hiện "
        "câu hỏi ngoài chủ đề.** LLM phải nói « je ne sais pas » nhờ prompt.",
        "- **Bộ câu hỏi kiểm tra cuối** (*questions de test finales*). Tôi tự viết một bộ câu hỏi mới "
        "(`data/eval/questions_test.md`). Nó không bao giờ dùng để chọn cấu hình. Tôi chỉ dùng nó một lần ở bước 5 "
        "và một lần ở bước 8. Lý do: 21 câu hỏi của tôi đã dùng để chọn, nên điểm đo trên chúng quá lạc quan.",
        "- **Giới hạn:** còn hai lỗi đọc nhỏ (một tiêu đề của báo cáo CERT-FR, một dòng của CERT Santé). Đoạn 300 "
        "ký tự thường bị cắt giữa câu: ở bước 5, tôi sẽ so sánh câu trả lời của LLM với đoạn dài hơn (theo đoạn "
        "văn, 800 ký tự).\n",

        "## Bảng thuật ngữ Pháp – Việt (Glossaire)",
        table(["Tiếng Pháp", "Nghĩa tiếng Việt"], [[a, b] for a, b in GLOSSARY], [34, 66], small=True),
    ]
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# 3. Oral aide-mémoire
# --------------------------------------------------------------------------- #
def aide_memoire(F: dict) -> str:
    s, ch = api_scores(F), F["bases"]["Chroma"]
    script = [
        ("À l'étape 4, je range mes passages et leurs vecteurs dans une base vectorielle.",
         "Ở bước 4, tôi đưa các đoạn và vector vào một cơ sở dữ liệu vector."),
        ("J'ai choisi Chroma : il garde le vecteur, le texte et la page au même endroit.",
         "Tôi chọn Chroma: nó giữ vector, văn bản và số trang ở cùng một chỗ."),
        ("Chroma ne demande pas de serveur. Qdrant et pgvector en demandent un.",
         "Chroma không cần server. Qdrant và pgvector thì cần."),
        (f"J'ai mesuré : Chroma est plus lent que numpy, mais une recherche prend {frn(ch['recherche_ms_mediane'])} ms.",
         f"Tôi đã đo: Chroma chậm hơn numpy, nhưng một lần tìm chỉ mất {frn(ch['recherche_ms_mediane'])} ms."),
        ("Le nom du modèle est écrit dans la base. Un autre modèle donne une erreur claire.",
         "Tên model được ghi trong cơ sở dữ liệu. Model khác sẽ báo lỗi rõ ràng."),
        ("Je donne seulement des vecteurs à Chroma. Sinon, il utilise son propre modèle anglais.",
         "Tôi chỉ đưa vector cho Chroma. Nếu không, nó dùng model tiếng Anh của riêng nó."),
        ("Mon API a trois routes : POST /index, GET /stats et POST /search.",
         "API của tôi có ba route: POST /index, GET /stats và POST /search."),
        (f"Avec les {s['n']} questions, l'API donne les mêmes résultats qu'à l'étape 3 : hit@5 = {fr2(s['hit@5'])}.",
         f"Với {s['n']} câu hỏi, API cho cùng kết quả như bước 3: hit@5 = {fr2(s['hit@5'])}."),
        ("Un seuil sur le score ne détecte pas une question hors sujet : le LLM devra dire « je ne sais pas ».",
         "Ngưỡng điểm không phát hiện được câu hỏi ngoài chủ đề: LLM phải nói « je ne sais pas »."),
        ("J'ai écrit des questions de test finales. Elles ne servent jamais à choisir.",
         "Tôi đã viết bộ câu hỏi kiểm tra cuối. Chúng không bao giờ dùng để chọn."),
    ]
    qa = [
        ("Pourquoi pas FAISS, qui est plus rapide ?",
         "FAISS garde seulement les vecteurs. Je devrais gérer moi-même les textes et les pages. La différence de "
         "vitesse est de 2 millisecondes : c'est négligeable.",
         "Sao không dùng FAISS, nhanh hơn? — FAISS chỉ lưu vector; tôi phải tự quản lý văn bản và trang. Chênh lệch "
         "tốc độ chỉ 2 ms: không đáng kể."),
        ("La recherche approchée de Chroma n'est-elle pas un risque ?",
         f"J'ai mesuré : le top 5 est identique à {frn(100 * ch['accord_top5_avec_exacte'])} % à la recherche exacte, "
         "et les scores hit@K ne changent pas.",
         "Tìm kiếm gần đúng có rủi ro không? — Tôi đã đo: top 5 giống tìm chính xác 99,9 %, điểm hit@K không đổi."),
        ("Que se passe-t-il si on change de modèle d'embedding ?",
         "La recherche donne une erreur 409. Il faut recalculer les vecteurs (chunk_embed.py), puis appeler "
         "POST /index.",
         "Đổi model embedding thì sao? — Tìm kiếm báo lỗi 409. Phải tính lại vector (chunk_embed.py), rồi gọi "
         "POST /index."),
        ("Pourquoi la première recherche était-elle lente ?",
         f"Le modèle se chargeait à ce moment ({frn(FIRST_SEARCH_S)} s). Maintenant, il se charge au démarrage du "
         "serveur.",
         "Vì sao lần tìm đầu chậm? — Model được tải lúc đó (9,9 giây). Bây giờ model được tải khi khởi động server."),
        ("Comment vérifiez-vous l'API ?",
         f"Avec {F['n_tests']} tests pytest, et en envoyant mes {s['n']} questions à l'API, comme le front-end.",
         f"Bạn kiểm tra API thế nào? — Bằng {F['n_tests']} bài test pytest, và gửi {s['n']} câu hỏi đến API, giống "
         "front-end."),
    ]
    L = ["# Aide-mémoire oral — Étape 4",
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
def etape4_docs(kinds: set[str]) -> list[tuple]:
    docs = []
    if kinds & {"rapport", "vi", "aide"}:
        F = collect_facts()
        fig = architecture_figure()
        if "rapport" in kinds:
            docs.append((doc_name(4, "rapport"), report_fr(F, fig), "PhishRAG — Rapport de l'Étape 4",
                         FR_CHARS + ["Chroma", "POST /index"], 5))
        if "vi" in kinds:
            docs.append((doc_name(4, "vi"), report_vi(F, fig), "PhishRAG — Báo cáo Bước 4 (bản tiếng Việt)",
                         VI_CHARS + ["cơ sở dữ liệu", "é"], 6))
        if "aide" in kinds:
            docs.append((doc_name(4, "aide"), aide_memoire(F), "PhishRAG — Aide-mémoire oral, Étape 4",
                         ["Étape", "ç", "vector", "ệ", "đ"], 2))
    if "code" in kinds:
        from report_code import code_etape4
        docs.append((doc_name(4, "code"), code_etape4(), "PhishRAG — Cấu trúc code, Bước 4 (Étape 4)",
                     VI_CHARS + ["é"], 6))
    return docs

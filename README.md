# PhishRAG

**Assistant de sensibilisation et de réponse à l'hameçonnage et à la sécurité de la messagerie**, fondé sur
un système RAG (*Retrieval-Augmented Generation*) **entièrement local et open source**.

**Thème, en une phrase :** « l'hameçonnage en France : comment le reconnaître, s'en protéger (bons réflexes,
SPF, DKIM, DMARC) et réagir après une attaque ».

L'utilisateur pose une question (« J'ai cliqué sur un lien, que faire ? », « Quelle politique DMARC
choisir ? ») ; le système cherche les passages pertinents dans un corpus de documents officiels (ANSSI,
CERT-FR, Cybermalveillance.gouv.fr, CNIL, RFC…) et répond **en citant le fichier et la page ou la section**.

Projet réalisé dans le cadre du cours Hypermédia (M1), en 8 étapes réparties sur 5 séances.

## État d'avancement

| Étape | Contenu | Séance | État |
|---|---|---|---|
| 1 | Cadrage, corpus, ingestion | S1 | ✅ terminée — 28 documents valides, audit, 10 questions (+ 1 bonus), rapport |
| 2 | Parsing et prétraitement | S2 | ✅ terminée — un JSON propre par document (`data/clean/`), 2 colonnes, en-têtes |
| 3 | Chunking et vectorisation | S2 | ✅ terminée — 18 configurations comparées (hit@K, 21 questions), passages + vecteurs dans `data/chunks/` |
| 4 | Base vectorielle + API REST (FastAPI) | S3 | ✅ terminée — Chroma (comparée à numpy et FAISS), routes `POST /index`, `GET /stats`, `POST /search` |
| 5 | Moteur de recherche et RAG | S3 | ⏳ à faire (`rag.py`) |
| 6 | Front-end (chat + sources) | S4 | ⏳ à faire (`app/streamlit_app.py`) |
| 7 | Dataviz et analyse exploratoire | S4 | ⏳ à faire |
| 8 | Finalisation, tests, évaluation, démo | S5 | ⏳ à faire |

## Le corpus (Étape 1)

| Format | Valides | Exemples |
|---|---|---|
| PDF | 10 | fiches réflexes Cybermalveillance, guides ANSSI, fiches CERT-FR, CERT Santé, CNIL |
| HTML | 9 | Wikipédia (révisions figées), MITRE ATT&CK T1566, CNIL, DGCCRF, Cybermalveillance |
| TXT | 5 | RFC 7208 (SPF), 6376 (DKIM), 7489 et 9989 (DMARC), 8617 (ARC) |
| DOCX | 4 | séquences pédagogiques Éduscol STI, modèle de charte informatique (GHR) |

22 documents en français, 6 en anglais (normes de référence). La liste des sources (titre, éditeur, URL,
date d'accès, licence, statut) est dans [`sources.csv`](sources.csv) ; [`sources.json`](sources.json) contient
la même liste avec plus de détails (empreinte SHA-256, nombre de pages) et sert aux scripts. Les mesures d'audit
sont dans [`data/audit/`](data/audit/).

Les **10 questions de validation** (et une question bonus) sont dans
[`data/eval/questions.md`](data/eval/questions.md). Leur réponse se trouve dans le corpus, à une page précise.
À l'étape 3, **11 questions complémentaires** (Q12–Q22) ont été ajoutées pour rendre la mesure plus stable.

## Parsing et nettoyage (Étape 2)

`scripts/parse.py` lit les 28 documents valides (PDF, HTML, DOCX, TXT) et écrit **un fichier JSON par
document** dans `data/clean/` : `source` (nom du fichier), `format`, `date_traitement`, `nb_caracteres`,
`texte`, et la liste des `pages` (PDF, RFC) ou des `sections` (HTML, DOCX, RFC 9989) pour citer la source.
Le texte propre est en Markdown léger : `## titre` et paragraphes séparés par une ligne vide.

Nettoyage : en-têtes et pieds de page (ligne présente sur au moins la moitié des pages), numéros de page,
césures, `(cid:NN)`, espaces manquants des PDF ANSSI/CERT-FR, **lecture colonne par colonne** des fiches
à deux colonnes, menus et listes de références des pages web, zones de texte Word en double.
Le résumé de ce qui a changé est dans [`data/audit/parsing.json`](data/audit/parsing.json).

```bash
python scripts/parse.py                       # data/raw/ -> data/clean/ (~90 s) + vérification des 10 questions
python scripts/verify_questions.py --clean    # les extraits sont-ils toujours à la bonne page / section ?
python scripts/compare_html.py                # comparaison BeautifulSoup + règles / trafilatura
```

## Découpage et vectorisation (Étape 3)

Les textes propres sont découpés en **passages** (*chunks*) qui ne dépassent jamais une page ou une section
(sinon la citation serait fausse). Trois stratégies de la fiche « découpage » sont comparées : **taille fixe**
avec chevauchement, **paragraphes**, **titres** ; trois tailles (300, 500, 800 caractères) ; deux modèles
d'embedding multilingues locaux (paraphrase-multilingual-MiniLM-L12-v2, multilingual-e5-base avec les préfixes
`query: ` / `passage: `). bge-m3 a été comparé une première fois puis retiré (le plus lent, le moins bon).
Chaque passage est vectorisé sous la forme « [éditeur – titre court du document] titre : texte ».

La mesure est le **hit@K** (K = 1, 3, 5) sur les 21 questions : la part des questions dont un bon passage (bon
fichier, bonne page ou section) est dans les K premiers résultats. Les résultats sont dans
[`data/eval/resultats_boucle_k.json`](data/eval/resultats_boucle_k.json) (première comparaison :
`resultats_boucle_k_v1.json`) ; la configuration retenue est écrite dans `config.yaml`.

```bash
python scripts/boucle_k.py        # compare les 18 configurations (1re fois : téléchargement des modèles et calcul, ~1 h sur CPU)
python scripts/chunk_embed.py     # construit la configuration retenue -> data/chunks/ (hors Git) + 5 passages au hasard
```

## Base vectorielle et API REST (Étape 4)

Les passages et leurs vecteurs sont rangés dans **Chroma**, une base vectorielle locale et persistante
(`data/chroma/`, hors Git). Chaque passage garde son texte et ses métadonnées pour citer : fichier, format,
page (ou section), titre. Le nom du modèle d'embedding est écrit dans la base : une recherche faite avec un
autre modèle est refusée. Chroma a été comparée à numpy et à FAISS sur les mêmes données
([`data/audit/comparaison_bases.json`](data/audit/comparaison_bases.json)).

L'API (FastAPI + Uvicorn) a trois routes :

| Route | Rôle |
|---|---|
| `POST /index` | range `data/chunks/` dans Chroma ; renvoie le nombre de passages indexés |
| `GET /stats` | nombre de passages et de documents par format, modèle, découpage |
| `POST /search` | `{"question": "...", "k": 5}` → les K passages les plus proches, avec fichier, page et score |

```bash
python scripts/serve.py                         # démarre l'API sur http://127.0.0.1:8000 (page de test : /docs)
curl -X POST http://127.0.0.1:8000/index        # construit data/chroma/ (~3 s)
curl -X POST http://127.0.0.1:8000/search -H "Content-Type: application/json" \
     -d '{"question": "Que faire après un hameçonnage ?", "k": 3}'
python scripts/check_api.py                     # envoie les 21 questions à l'API et mesure hit@K
python scripts/compare_vectorstores.py          # compare numpy, FAISS et Chroma
```

## Installation

Prérequis : Python 3.11 ou plus récent, git. Testé sous Windows 11.

```bash
git clone <url-du-depot> phishrag
cd phishrag
python -m venv .venv            # sous Windows : py -3.11 -m venv .venv
# Activation
source .venv/Scripts/activate   # Git Bash sous Windows
# .venv\Scripts\Activate.ps1    # PowerShell
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

## Reproduire le corpus

Les documents bruts (`data/raw/`, environ 22 Mo) **ne sont pas dans Git**. Après un clone, il faut les
télécharger une fois. Le script lit `sources.json` et vérifie l'empreinte SHA-256 de chaque fichier :

```bash
python scripts/download_corpus.py                       # télécharge data/raw/ (étape obligatoire après un clone)
python scripts/download_corpus.py --dest /tmp/copie     # reconstruit une copie complète ailleurs et compare les SHA-256
python scripts/audit_corpus.py                          # audit : format, scan, langue, pertinence, intégrité, doublons
python scripts/verify_questions.py                      # vérifie que chaque extrait des questions est à la bonne page
python scripts/export_readable.py                       # régénère sources.csv et data/eval/questions.md
python scripts/parse.py                                 # étape 2 : textes nettoyés dans data/clean/
python -m pytest -q                                     # tests (corpus, parsing, découpage, base, API)
```

Le téléchargement est poli : User-Agent explicite, une seconde entre deux requêtes, `robots.txt` respecté.
Les pages HTML « vivantes » (Cybermalveillance, CNIL, DGCCRF) peuvent avoir changé depuis : le script le
signale par un avertissement, sans échec. Les pages Wikipédia sont figées sur une révision.

> Sous Windows, si la console affiche mal les accents : `set PYTHONIOENCODING=utf-8` (cmd) ou
> `$env:PYTHONIOENCODING="utf-8"` (PowerShell).

## Configuration du LLM local

Par défaut, le projet utilise **Ollama** avec le modèle **Mistral**. Ollama est open source et il est proposé
par les consignes du cours. Installation : <https://ollama.com>, puis :

```bash
ollama pull mistral      # télécharge le modèle (une seule fois)
ollama serve             # démarre le serveur local sur http://localhost:11434
```

Le choix du serveur se fait dans [`config.yaml`](config.yaml) :

```yaml
llm:
  active: ollama        # ou : lmstudio
```

| Serveur | Adresse | Licence |
|---|---|---|
| Ollama (par défaut) | `http://localhost:11434/v1` | open source (MIT) |
| LM Studio (alternative) | `http://localhost:1234/v1` | gratuit mais **non open source** |

On peut aussi changer de serveur sans modifier le fichier : `PHISHRAG_LLM=lmstudio`.

## Organisation du dépôt

```
config.yaml          paramètres du projet           sources.json / .csv  catalogue des sources
data/raw/            documents bruts (hors Git)      data/audit/          résultats de l'audit
data/eval/           questions de validation         scripts/             téléchargement, audit, exports
data/clean/          textes nettoyés (étape 2)       data/chroma/         base vectorielle (étape 4)
data/chunks/         passages + vecteurs (étape 3)
src/phishrag/        code du RAG (étapes 2 à 5)      app/                 interface (étapes 6-7)
tests/               tests pytest
```

`data/raw/`, `data/clean/`, `data/chunks/` et `data/chroma/` ne sont pas dans Git : les scripts les reconstruisent.
La justification des choix techniques sera ajoutée à ce README à l'étape 8.

## Licences

Le code est un travail universitaire. Les documents du corpus restent sous la licence de leur éditeur
(Licence Ouverte Etalab, CC BY-SA, CC BY-ND, CC BY-NC-SA, licence MITRE, IETF Trust…), indiquée pour
chacun dans `sources.json` ; un document est marqué « à vérifier » (modèle de charte du GHR).

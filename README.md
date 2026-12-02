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
| 5 | Moteur de recherche et RAG | S3 | ✅ terminée — `POST /ask` (Ollama, gemma4:e4b), 2 tours de comparaison de LLM sur 22 questions, test final |
| 6 | Front-end (chat + sources) | S4 | ✅ terminée — interface Streamlit (chat, sources sous chaque réponse), appelle seulement l'API ; page Exploration réservée à l'étape 7 |
| 7 | Dataviz et analyse exploratoire | S4 | ✅ terminée — page Exploration (mode analytique) : corpus, vecteurs en 2D, évaluation, analyse d'une question ; routes `GET /analyse/...` ; fonctionne sans Internet |
| 7b | Reformulation de la question (complémentaire) | — | ✅ terminée — option de `POST /ask` et de l'interface (désactivée par défaut) : le LLM corrige la question et sépare la demande de forme |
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

## Recherche et réponse par un LLM local (Étape 5)

Pour une question, l'API cherche les 5 passages les plus proches (300 caractères), les numérote [1] à [5] et
les donne à un LLM local (Ollama) avec cette consigne : « À partir uniquement du contexte fourni ci-dessous,
réponds précisément à la question. Si la réponse n'y est pas, indique que tu ne sais pas. » Chaque passage est
donné au LLM avec son voisin d'avant et d'après sur la même page (« contexte élargi », ~780 caractères). Le LLM
cite un numéro après chaque phrase (un court exemple dans le prompt montre la forme) ; le programme affiche le
fichier et la page de chaque passage (les sources ne sont jamais écrites par le LLM).

Deux tours de comparaison sur les 22 questions de validation, avec les 4 critères du cours (taille, langue,
vitesse, obéissance) et la même règle de choix :
1. mistral 7B et llama3.2:3b × deux découpages ([`data/eval/reponses_rag.md`](data/eval/reponses_rag.md),
   [`data/eval/resultats_rag.json`](data/eval/resultats_rag.json)) : llama3.2:3b gagne (10/21 réponses justes et
   sourcées) ;
2. nouveau prompt, contexte élargi, deux modèles récents qwen3.5:4b et gemma4:e4b
   ([`data/eval/reponses_rag_tour2.md`](data/eval/reponses_rag_tour2.md),
   [`data/eval/resultats_rag_tour2.json`](data/eval/resultats_rag_tour2.json)). Choix : **gemma4:e4b**
   (16/21, ~19 s par réponse sur CPU, ~6,6 Go de mémoire) ; qwen3.5:4b (17/21, 28 s, ~3,5 Go) est à égalité selon
   la règle mais plus lent.
Un jeu de questions de test écrit par l'auteur n'a servi qu'une fois, après le choix
([`data/eval/reponses_test_final_etape5.md`](data/eval/reponses_test_final_etape5.md)).

```bash
ollama pull gemma4:e4b                          # le LLM retenu (6,6 Go) ; llama3.2:3b, qwen3.5:4b, mistral pour comparer
python scripts/serve.py                         # Ollama doit être lancé
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
     -d '{"question": "Que faire après un hameçonnage ?"}'   # option : "reformulation": true (étape 7b)
python scripts/compare_rag.py                   # 1er tour : 2 LLM x 2 découpages (~45 min sur CPU)
python scripts/compare_rag.py --tour 2          # 2e tour : prompt v2, contexte élargi, qwen3.5 / gemma4 (~35 min)
```

## Interface de chat (Étape 6)

Une interface web **Streamlit** (`app/`) : on écrit une question, on lit la réponse avec ses citations [n], et sous
la réponse, une boîte par source (fichier, page ou section, éditeur), qu'on ouvre pour lire le passage. L'interface
garde l'historique de la page, affiche « Réponse en cours… » avec un chronomètre, le temps de réponse, et un message
clair si l'API ou Ollama ne répondent pas. Elle **n'appelle que l'API** (`GET /stats`, `POST /ask`) : il faut
lancer les deux, dans deux terminaux, depuis la racine du projet.

```bash
# Terminal 1 : l'API (Ollama doit être lancé, le modèle gemma4:e4b téléchargé)
python scripts/serve.py                         # http://127.0.0.1:8000
# Terminal 2 : l'interface
streamlit run app/streamlit_app.py              # http://127.0.0.1:8501 (s'ouvre dans le navigateur)
```

Streamlit ne publie rien sur Internet : `.streamlit/config.toml` limite l'interface à cet ordinateur et coupe ses
statistiques d'usage. Streamlit a été comparé à Gradio et à une page HTML/JS. Essais réels (Q10, Q08, Q11 hors
corpus, API arrêtée, LLM arrêté) : [`data/audit/essais_interface.json`](data/audit/essais_interface.json)
(`python scripts/check_front.py`, API lancée).

## Exploration du corpus : le mode analytique (Étape 7)

À côté du chat (mode conversationnel), la page **Exploration** donne une vue d'ensemble, en 4 vues :
- **Corpus** : passages par éditeur et par langue, documents et passages par format, taille des passages,
  fréquence de 13 mots-clés du thème (liste dans `config.yaml`, section `analyse`) par document ;
- **Vecteurs (2D)** : les 4 613 vecteurs des passages projetés en 2 dimensions (ACP) ; on peut mettre un document
  en évidence ;
- **Évaluation** : les comparaisons qui ont justifié les choix (hit@K de l'étape 3, LLM de l'étape 5) ;
- **Une question** : pour une question du chat ou une nouvelle recherche, les passages trouvés, leur similarité, et
  ceux que le LLM a cités.

Graphiques **Altair** (déjà installé avec Streamlit, comparé à Plotly, Matplotlib et `st.bar_chart`) ; chaque
graphique a une infobulle et son tableau de données. Les données viennent de l'API (l'interface n'importe toujours
pas le code du RAG) :

| Route | Contenu |
|---|---|
| `GET /analyse/corpus` | documents (éditeur, format, langue, nombre de passages), longueur de chaque passage, mots-clés |
| `GET /analyse/projection` | chaque passage en 2 dimensions (ACP calculée avec numpy), ~20 s au 1er appel |
| `GET /analyse/evaluation` | résultats de `data/eval/resultats_boucle_k.json` et `resultats_rag*.json` |

**Sans Internet.** Le modèle d'embedding est chargé depuis le disque (il n'est téléchargé que la première fois),
et l'interface n'utilise aucune ressource en ligne. Vérification : [`data/audit/verification_hors_ligne.json`](data/audit/verification_hors_ligne.json).

## Reformulation de la question (étape complémentaire 7b)

Une question écrite vite (« liste moi les conisgnes pour détecter un phishing, je veux la réponse est sous forme
liste - ») recevait « Je ne sais pas. ». Le diagnostic ([`data/audit/diagnostic_reformulation.json`](data/audit/diagnostic_reformulation.json))
montre deux causes : surtout la **recherche** (les fautes de la question ressemblent aux fautes des exemples de faux
messages, la bonne section n'est pas trouvée), et le **prompt** (il impose 2 à 5 phrases, la demande de liste n'a
pas de place).

Option **désactivée par défaut** : le même LLM (gemma4:e4b, aucun modèle en plus) sépare d'abord la question en
JSON `{"recherche": …, "consigne": …}`. « recherche » (fautes corrigées, même langue, rien d'ajouté) sert à la
recherche ; « consigne » (liste, tableau, court…) est donnée seulement au LLM final, avec un rappel : elle change
la forme, pas les règles (citations [n] obligatoires, « Je ne sais pas » si le corpus ne contient pas la réponse).
Si le JSON est invalide, vide, trop long ou trop lent (60 s), la question d'origine est utilisée.

```bash
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
     -d '{"question": "liste moi les conisgnes pour détecter un phishing, en liste", "reformulation": true}'
# Interface : interrupteur « Reformuler la question » dans la barre latérale ; la question reformulée,
# la consigne et le temps de la reformulation s'affichent au-dessus de la réponse.
python scripts/diagnostic_question.py          # diagnostic : recherche ou LLM ? (~2 min)
python scripts/compare_reformulation.py        # mesures avec / sans (~11 min sur CPU ; --petit-modele llama3.2:1b : ~16 min)
```

Mesures ([`data/eval/reponses_reformulation.md`](data/eval/reponses_reformulation.md), 12 questions bruitées dans
[`data/eval/questions_bruitees.json`](data/eval/questions_bruitees.json)) : sur les questions bruitées, hit@1
0,45 → 0,64 ; sur les 21 questions propres, hit@5 1,00 → 0,90 (deux questions sur les RFC perdues) ; ~9 s de plus
par question ; les questions hors corpus restent refusées. D'où le choix « désactivé par défaut ». Un modèle de
1 B (llama3.2:1b) a été mesuré : plus rapide, mais il invente des faits dans la consigne.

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

Par défaut, le projet utilise **Ollama** avec le modèle **gemma4:e4b** (choisi à l'étape 5, comparé à llama3.2:3b,
qwen3.5:4b et Mistral 7B).
Ollama est open source et il est proposé par les consignes du cours. Installation : <https://ollama.com>
(sous Windows : `winget install Ollama.Ollama`), puis :

```bash
ollama pull gemma4:e4b   # télécharge le modèle (une seule fois, 6,6 Go) ; llama3.2:3b (2,0 Go) si la RAM manque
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
src/phishrag/        code du RAG (étapes 2 à 5)      app/                 interface Streamlit (étapes 6-7)
tests/               tests pytest
```

`data/raw/`, `data/clean/`, `data/chunks/` et `data/chroma/` ne sont pas dans Git : les scripts les reconstruisent.
La justification des choix techniques sera ajoutée à ce README à l'étape 8.

## Licences

Le code est un travail universitaire. Les documents du corpus restent sous la licence de leur éditeur
(Licence Ouverte Etalab, CC BY-SA, CC BY-ND, CC BY-NC-SA, licence MITRE, IETF Trust…), indiquée pour
chacun dans `sources.json` ; un document est marqué « à vérifier » (modèle de charte du GHR).

Les modèles utilisés ont leur propre licence : multilingual-e5-base (MIT), Mistral 7B (Apache 2.0),
Llama 3.2 3B (« Llama 3.2 Community License » : poids ouverts, mais pas une licence open source au sens de
l'OSI), Ollama (MIT).

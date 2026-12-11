# PhishRAG

**Assistant de sensibilisation et de réponse à l'hameçonnage et à la sécurité de la messagerie**, fondé sur
un système RAG (*Retrieval-Augmented Generation*) **entièrement local et open source**.

**Thème, en une phrase :** « l'hameçonnage en France : comment le reconnaître, s'en protéger (bons réflexes,
SPF, DKIM, DMARC) et réagir après une attaque ».

L'utilisateur pose une question (« J'ai cliqué sur un lien, que faire ? », « Quelle politique DMARC
choisir ? ») ; le système cherche les passages pertinents dans un corpus de documents officiels (ANSSI,
CERT-FR, Cybermalveillance.gouv.fr, CNIL, RFC…) et répond **en citant le fichier et la page ou la section**.

Projet réalisé dans le cadre du cours Hypermédia (M1), en 8 étapes réparties sur 5 séances.

## Architecture

Tout tourne sur un seul ordinateur, sans service payant et sans clé d'API. Deux chemins :

```
Préparation (une fois)                                                     
  sources.json ─download_corpus.py─> data/raw/ ─parse.py─> data/clean/ ─chunk_embed.py─> data/chunks/
                                    (28 documents)       (1 JSON par doc)  (4 613 passages + vecteurs e5)
                                                                                     │ POST /index
                                                                                     v
Question (à chaque fois)                                                        data/chroma/
  navigateur ─> Streamlit (app/) ──HTTP──> API FastAPI (src/phishrag/api.py)        │
                 chat + Exploration          │ 1. vecteur de la question (multilingual-e5-base)
                                             │ 2. 5 passages les plus proches (Chroma, cosinus) + voisins
                                             │ 3. prompt « uniquement le contexte » ─> Ollama (gemma4:e4b)
                 <── réponse + [n] + fichier et page de chaque source (métadonnées, jamais le texte du LLM)
```

| Partie | Outil | Fichiers |
|---|---|---|
| Lecture et nettoyage | pdfplumber, BeautifulSoup, python-docx | `src/phishrag/parsing.py`, `scripts/parse.py` |
| Découpage et vecteurs | sentence-transformers, `intfloat/multilingual-e5-base` | `src/phishrag/chunking.py`, `embeddings.py` |
| Base vectorielle | Chroma (embarquée, `data/chroma/`) | `src/phishrag/vectorstore.py` |
| API REST | FastAPI + Uvicorn | `src/phishrag/api.py`, `scripts/serve.py` |
| RAG | Ollama + gemma4:e4b (prompt, citations [n]) | `src/phishrag/rag.py` |
| Interface | Streamlit + Altair | `app/` |
| Mesures | hit@K, MRR, grille d'éléments clés | `src/phishrag/evaluation.py`, `data/eval/` |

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
| 8 | Finalisation, tests, évaluation, démo | S5 | ✅ terminée — 22 questions sur toute la chaîne par l'API (9/10 officielles justes et sourcées, Q11 refusée), test final unique (6/9), test de bout en bout réel, README complet |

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
Un jeu de questions de test écrit par l'auteur n'a servi qu'une fois à cette étape, après le choix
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

**Style « dossier d'enquête » (09/12).** L'hameçonnage est une fraude, et une réponse RAG doit montrer ses preuves.
L'interface ressemble donc à un bureau d'enquête : un bureau sombre éclairé par une lampe, une feuille de papier
quadrillé posée dessus (fort contraste fond / contenu), une barre latérale couleur chemise cartonnée avec le tampon
« CONFIDENTIEL ». Chaque question est un post-it numéroté, chaque réponse est un « rapport » avec un badge (sourcé,
à vérifier, sans réponse), les citations [n] sont surlignées en jaune, les sources sont des « pièces du dossier »,
et une question hors corpus reçoit un tampon rouge « HORS DOSSIER ». Sur la page vide, trois « dossiers » (Q10, Q08
et la question piège Q11) se lancent en un clic. Des animations courtes montrent les étapes : cartes distribuées,
ligne de lecture rouge et étapes chronométrées pendant l'attente (recherche, lecture, rédaction), rapport posé sur
la feuille, surligneur qui passe sur les citations, tampon qui frappe. Seul le dernier échange est animé ; les
animations sont coupées si le système demande « réduire les animations ». Le logo (un hameçon dans une loupe) et les
avatars sont dessinés pour le projet. Tout reste local : polices du système (Georgia, Consolas, Segoe UI, Cambria),
animations en CSS seul, aucune ressource en ligne (vérifié dans le navigateur et par un test). Le style est dans
`app/theme.py` et `.streamlit/config.toml` ; le fonctionnement ne change pas.

**Défilement du chat.** Par défaut, Streamlit garde la page collée en bas : après une longue réponse, on voyait
seulement la liste des sources, et le texte de la réponse restait au-dessus de l'écran. Un petit script local
(`theme.follow`) fait maintenant glisser la page : pendant l'attente, la question reste visible ; à l'arrivée de
la réponse, la fin de la question et le début du rapport sont à l'écran. La réponse remplace le panneau d'attente
au même endroit, et la page garde sa hauteur pendant ce changement : elle ne saute plus. La zone de saisie est
posée sur une bande sombre, et le contenu passe dessous au lieu d'apparaître autour.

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

## Évaluation finale (Étape 8)

**Sur toute la chaîne.** `scripts/evaluation_finale.py` envoie chaque question de validation à l'API HTTP
(`POST /ask`), comme l'interface, avec la configuration figée (gemma4:e4b, e5-base, passages de 300 caractères, K = 5,
contexte élargi, reformulation désactivée). Le LLM est déchargé avant (le cache d'Ollama change un peu le texte).
Notation : la grille de l'étape 5, écrite avant les réponses — **réponse juste** = tous les éléments clés présents ;
**source juste** = un passage cité [n] est au fichier et à la page/section attendus.

| Questions | Justes et sourcées | Justes | Source citée juste | Citations au bon endroit | Refus de Q11 | Nombre inventé | s / question |
|---|---|---|---|---|---|---|---|
| Q01–Q10 (officielles) + Q11 | **9/10** | 9/10 | 10/10 | 19/25 | oui | 0 | 22 |
| Q12–Q22 (complémentaires) | 7/11 | 7/11 | 11/11 | 20/23 | — | 0 | 19 |
| Toutes | **16/21** | 16/21 | **21/21** | 39/48 | oui | 0 | 20 |

- Ratée : **Q07** (jeton de 90 jours) — le bon passage n'est pas dans les 5 trouvés (limite de la recherche).
  Partielles : Q14, Q16, Q21, Q22.
- « Citations au bon endroit » : 39 passages cités sur 48 sont à une page attendue ; les 9 autres disent souvent la
  même chose ailleurs (ex. le numéro d'Info Escroqueries est aussi sur la page CNIL). La source attendue est toujours
  citée (21/21).
- **Reproductibilité** : deux exécutions donnent les 22 mêmes réponses mot pour mot. Par rapport à l'étape 5
  (18/11), les notes et les citations sont identiques, mais le texte de 15 réponses a un peu changé : **Ollama s'est
  mis à jour tout seul** (0.40.16 → 0.40.19). La version d'Ollama est maintenant écrite dans les résultats.
- Détail : [`data/eval/reponses_etape8.md`](data/eval/reponses_etape8.md), [`resultats_etape8.json`](data/eval/resultats_etape8.json).

**Test final (questions de l'auteur, jamais utilisées pour choisir).** 9 questions, exécutées une fois à l'étape 5 et
une fois à l'étape 8 (`scripts/test_final.py --etape 8`), résultats tels quels :

| Mesure | Étape 5 (llama3.2:3b) | Étape 8 (gemma4:e4b) |
|---|---|---|
| Justes et sourcées | 2 | **6** |
| Justes / partielles | 4 / 3 | 6 / 0 |
| Refus | 2 | 3 (dont 1 correct : document hors du corpus) |
| Réponses avec un nombre inventé | 1 | 0 |

Les deux autres refus sont prudents : une partie de la réponse n'est pas dans les passages trouvés, et gemma refuse
au lieu d'inventer. Détail : [`data/eval/reponses_test_final_etape8.md`](data/eval/reponses_test_final_etape8.md).

**Tests automatiques.** `pytest` vérifie chaque étape sans Ollama (faux LLM, base temporaire) ; `tests/test_e2e.py`
teste la vraie chaîne (interface → API → Chroma → gemma4) : Q10 juste avec la source DGCCRF affichée, Q11 refusée.

**Ragas (option de la fiche) : non utilisé.** Raisons mesurées : 36 paquets en plus (LangChain, LangGraph, OpenAI…) ;
statistiques d'usage envoyées par défaut à un serveur externe (contraire au « 100 % local ») ; Ragas note avec un LLM
juge, et le seul juge local serait gemma4 lui-même (il noterait ses propres réponses) ; plusieurs heures sur CPU. La
grille d'éléments clés couvre l'essentiel sans LLM : justesse, source citée, nombres absents du contexte, refus.

**Limites.** ~20 s par réponse sur processeur ; Q07 ratée par la recherche (piste : recherche hybride mots + vecteurs) ;
la grille ne voit pas une invention sans chiffre (relecture à la main) ; peu de questions (21 + 9) ; la RFC 7489
(DMARC) est obsolète depuis la RFC 9989 mais reste dans le corpus ; la mise à jour automatique d'Ollama peut changer
le texte des réponses.

**Vitesse (après le test final).** Ces réglages ont été faits **après** le test final de l'étape 8. Ils ne changent
ni le modèle, ni le prompt, ni K, ni les passages.
- **Préchauffage** : l'API charge le LLM dans Ollama au démarrage, en arrière-plan. Le journal de l'API écrit
  « Préchauffage du LLM terminé en X s ». La 1re question passe de 30 s à 19 s (le chargement de ~12 s disparaît).
- **keep_alive « 1h »** : Ollama garde le modèle en mémoire 1 heure (au lieu de 5 minutes) après une question.
- **Nombre de threads** : 6, 8 et 12 threads ont été comparés au choix d'Ollama (11). 6 et 8 sont plus lents ;
  12 est aussi rapide, mais il change le texte d'une réponse. Le choix d'Ollama est donc gardé.
- **Qualité recontrôlée** sur Q01–Q22 (`scripts/evaluation_finale.py --sortie vitesse`) : les 22 réponses sont
  identiques mot pour mot à celles de l'étape 8 (mêmes notes, mêmes sources [n]). Mesures :
  [`data/audit/vitesse.json`](data/audit/vitesse.json) (`python scripts/mesure_vitesse.py`).
- Une réponse prend toujours ~18 s : le LLM passe ~12 s à **lire** le prompt (~1 400 tokens) et ~4 s à écrire.

## Perspectives

Chaque ligne : le problème actuel → une solution possible.

- **Recherche hybride** : la recherche par vecteurs rate Q07 et les termes exacts (« p=none », « pct ») → ajouter
  une recherche par mots (BM25) et combiner les deux listes de passages.
- **Reranker** : les 5 passages trouvés ont des scores très proches, l'ordre est fragile → un petit modèle relit
  ces passages et les classe à nouveau.
- **Question d'origine + question réécrite** : la reformulation aide les questions avec des fautes, mais fait perdre
  2 questions propres sur 21 → chercher avec les deux questions et garder les meilleurs passages.
- **Réponses partielles** : si une partie de la réponse manque, le LLM refuse tout (test final, Q3) → répondre à la
  partie trouvée et dire clairement ce qui manque.
- **Mémoire de conversation** : chaque question est traitée seule, « et pour DKIM ? » n'est pas compris → envoyer
  les questions précédentes au LLM, ou réécrire la question avec elles.
- **Streaming** : l'utilisateur attend ~18 s sans voir le texte → afficher la réponse mot à mot (keep_alive et
  préchauffage : faits, voir « Vitesse » ci-dessus).
- **Évaluation plus fine** : la grille vérifie le bon fichier et la bonne page, mais pas chaque passage cité, et il
  y a seulement 21 + 9 questions → noter chaque passage cité (utile ou non) et écrire plus de questions de test.

## Installation pas à pas (de zéro à la démo)

Prérequis : Python 3.11 ou plus récent, git, ~10 Go de disque, 16 Go de mémoire conseillés (gemma4:e4b utilise
~6,6 Go). Testé sous Windows 11, processeur seulement (pas de carte graphique). Internet n'est nécessaire que
pour l'installation (étapes 1 à 4) ; ensuite tout fonctionne hors ligne.

**1. Environnement Python**

```bash
git clone https://github.com/TriNGUYEN0/phishrag.git phishrag
cd phishrag
python -m venv .venv            # sous Windows : py -3.11 -m venv .venv
source .venv/Scripts/activate   # Git Bash sous Windows
# .venv\Scripts\Activate.ps1    # PowerShell
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

**2. Le corpus** — les documents bruts (`data/raw/`, ~22 Mo) **ne sont pas dans Git**. Le script lit
`sources.json`, télécharge chaque fichier et vérifie son empreinte SHA-256 :

```bash
python scripts/download_corpus.py      # data/raw/ (~1 min)
```

Le téléchargement est poli : User-Agent explicite, une seconde entre deux requêtes, `robots.txt` respecté.
Les pages HTML « vivantes » (Cybermalveillance, CNIL, DGCCRF) peuvent avoir changé depuis : le script le
signale par un avertissement, sans échec. Les pages Wikipédia sont figées sur une révision.

**3. Textes propres, passages et vecteurs**

```bash
python scripts/parse.py                # data/raw/ -> data/clean/ (~90 s)
python scripts/chunk_embed.py          # data/clean/ -> data/chunks/ (~6 min sur CPU ; 1re fois : télécharge e5, 1,1 Go)
```

**4. Le LLM local (Ollama)** — Ollama est open source et proposé par les consignes du cours. Installation :
<https://ollama.com> (sous Windows : `winget install Ollama.Ollama`), puis :

```bash
ollama pull gemma4:e4b   # le LLM retenu (une seule fois, 6,6 Go) ; repli si la mémoire manque : qwen3.5:4b (3,3 Go)
ollama serve             # serveur local sur http://localhost:11434 (sous Windows, l'application le lance déjà)
```

**5. L'API, la base et l'interface** (deux terminaux, depuis la racine du projet) :

```bash
# Terminal 1
python scripts/serve.py                         # API sur http://127.0.0.1:8000 (page de test : /docs)
# Terminal 2
curl -X POST http://127.0.0.1:8000/index        # une seule fois : construit data/chroma/ (~3 s)
streamlit run app/streamlit_app.py              # interface sur http://127.0.0.1:8501
```

**6. Démo** — dans le chat, poser par exemple :
- « Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ? »
  → le numéro et les horaires, avec [n] ; la source DGCCRF (section 2) s'ouvre sous la réponse ;
- « Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ? » → p=none,
  pour analyser d'abord les statistiques ; source : guide d'interconnexion ANSSI ;
- « Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ? » → réponse
  en français tirée d'une RFC en anglais ;
- une question hors corpus (« Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation
  de données dont le vecteur initial est l'hameçonnage ? ») → « Je ne sais pas. » ;
- page **Exploration** : la répartition du corpus, les vecteurs en 2D, les mesures des étapes 3 et 5.

**7. Tests**

```bash
python -m pytest -q                              # tests rapides (~2 min), sans Ollama : faux LLM, base temporaire
PHISHRAG_E2E=1 python -m pytest -q tests/test_e2e.py   # bout en bout réel : interface -> API -> Chroma -> gemma4 (~1,5 min)
# PowerShell : $env:PHISHRAG_E2E=1; python -m pytest -q tests/test_e2e.py
```

> Sous Windows, si la console affiche mal les accents : `set PYTHONIOENCODING=utf-8` (cmd) ou
> `$env:PYTHONIOENCODING="utf-8"` (PowerShell).

Scripts de contrôle du corpus (déjà exécutés, résultats dans `data/audit/`) :

```bash
python scripts/download_corpus.py --dest /tmp/copie     # reconstruit une copie complète ailleurs et compare les SHA-256
python scripts/audit_corpus.py                          # audit : format, scan, langue, pertinence, intégrité, doublons
python scripts/verify_questions.py                      # vérifie que chaque extrait des questions est à la bonne page
python scripts/export_readable.py                       # régénère sources.csv et data/eval/questions.md
```

## Configuration du LLM local

Par défaut, le projet utilise **Ollama** avec le modèle **gemma4:e4b** (choisi à l'étape 5, comparé à llama3.2:3b,
qwen3.5:4b et Mistral 7B). Le choix du serveur se fait dans [`config.yaml`](config.yaml) :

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

## Justification des choix

Chaque choix a été comparé à d'autres options, avec une mesure quand c'était possible. Le journal complet (options,
raisons, chiffres, erreurs corrigées) a été tenu pendant le projet ; voici l'essentiel, étape par étape.
**Règle suivie partout** : les choix sont faits seulement avec les 21 questions de validation
(`data/eval/questions.json`). Les questions de test écrites par l'auteur n'ont servi que deux fois, comme contrôle
final (étapes 5 et 8), sans rien régler après.

### Étape 1 — Corpus

| Choix | Options comparées | Raison |
|---|---|---|
| Thème : l'hameçonnage en France | RGPD, hygiène informatique générale | menace n° 1 (Cybermalveillance) ; sources ouvertes en français dans 4 formats ; le RGPD est trop juridique, l'hygiène générale trop large |
| 28 documents, 4 formats (10 PDF, 9 HTML, 5 TXT, 4 DOCX) | — | consigne : 20 à 50 documents variés ; 3 candidats rejetés par l'audit (trop courts, hors sujet) |
| `sources.json` = source de vérité, `sources.csv` généré | un CSV écrit à la main | un seul endroit à modifier ; les champs calculés (SHA-256, pages) sont écrits par le script |
| RFC anglaises gardées (SPF, DKIM, DMARC, ARC) | seulement des documents français | ce sont les normes de référence ; risque mesuré : 54,5 % des passages sont en anglais |
| Pages Wikipédia figées sur une révision | page vivante | le corpus doit pouvoir être retéléchargé à l'identique |
| Audit automatique (format réel, PDF scanné, langue, pertinence, doublons) | contrôle à la main | répétable ; il a trouvé 3 documents à rejeter |

### Étape 2 — Lecture et nettoyage

| Choix | Options comparées | Raison |
|---|---|---|
| pdfplumber, lecture colonne par colonne | moitié de page fixe | l'encadré des fiches à 2 colonnes est plus large qu'une colonne : détection de la marge par zone |
| En-têtes et pieds de page : ligne présente sur ≥ 50 % des pages | — | règle de la fiche exemple ; 894 lignes retirées |
| HTML : BeautifulSoup + règles | trafilatura | extraits des questions 3/3 contre 2/3, bruit 0 contre 74 traces ; trafilatura rend un seul texte, sans les sections pour citer ([`comparaison_html.json`](data/audit/comparaison_html.json)) |
| Texte en Markdown léger (`## titre`, paragraphes) | texte brut | les stratégies « paragraphes » et « titres » de l'étape 3 en ont besoin |
| Numéros de page / section jamais décalés | renuméroter après nettoyage | la citation « fichier + page » doit rester vraie |

### Étape 3 — Découpage et vecteurs

| Choix | Options comparées | Raison (mesure) |
|---|---|---|
| **multilingual-e5-base** (préfixes `query:` / `passage:`) | MiniLM-L12 multilingue, bge-m3 | hit@5 moyen 0,97 contre 0,84 (MiniLM) ; MiniLM coupe 48 % des passages (128 jetons) ; bge-m3 le plus lent et le moins bon |
| **Taille fixe 300 caractères, chevauchement 60** | paragraphes, titres ; 300 / 500 / 800 | meilleur des 18 essais : hit@1 0,81, hit@5 1,00, MRR 0,88 |
| Texte vectorisé « [éditeur – titre court] titre : texte » | « titre : texte » | aide e5 à trouver le bon document (Q03 trouvée 9/9 au lieu de 0/9) |
| Mesure hit@K + lecture de 5 passages au hasard | une seule mesure | les chiffres ne voient pas les passages coupés en pleine phrase |

### Étape 4 — Base vectorielle et API

| Choix | Options comparées | Raison (mesure) |
|---|---|---|
| **Chroma** (embarquée, `data/chroma/`) | numpy, FAISS (mesurés) ; Qdrant, pgvector (sur papier) | garde vecteur + texte + métadonnées ensemble, sans serveur ; plus lente (2,3 ms contre 0,25 ms) mais c'est négligeable à côté du LLM |
| Nom du modèle d'embedding dans la base | — | une recherche avec un autre modèle est refusée (erreur 409) : piège cité par la fiche |
| FastAPI + Uvicorn, routes de la fiche (`/index`, `/stats`, `/search`) | — | validation des données (pydantic), page de test `/docs` |
| Pas de seuil de score pour refuser | seuil sur la similarité | la question hors corpus a un score (0,868) proche d'une bonne question (0,876) : le refus doit venir du prompt |

### Étape 5 — RAG et LLM

| Choix | Options comparées | Raison (mesure sur 21 questions) |
|---|---|---|
| **Ollama** | LM Studio | open source, proposé par le cours ; LM Studio reste possible (`PHISHRAG_LLM=lmstudio`) |
| **gemma4:e4b** | llama3.2:3b, mistral 7B (tour 1) ; qwen3.5:4b (tour 2) | 16/21 réponses justes et sourcées, 0 invention chiffrée, refuse Q11, 18,7 s ; qwen 17/21 (égalité) mais 28,1 s ; llama 10/21 ; mistral invente une réponse à Q11 |
| K = 5, contexte élargi (passage + voisins de la même page, ≤ 900 car.) | passages de 800 car. à l'indexation | garde des vecteurs précis (300 car.) et donne des listes complètes au LLM |
| Prompt v2 : « à partir uniquement du contexte… », « Je ne sais pas. », [n] après chaque phrase, exemple hors thème | prompt v1 | gemma et qwen citent 100 % de leurs réponses |
| Température 0,1, graine 42 | — | mêmes réponses à chaque exécution (vérifié : 22 réponses identiques mot pour mot) |
| Sources = métadonnées des passages, jamais le texte du LLM | sources écrites par le LLM | le LLM ne peut pas inventer un fichier ou une page |
| CPU seulement | carte Intel Arc (Vulkan) | essayé : plus lent, mistral en échec |

### Étapes 6 et 7 — Interface et dataviz

| Choix | Options comparées | Raison |
|---|---|---|
| **Streamlit** | Gradio, page HTML/JS | une boîte par source sous chaque réponse, pages pour la dataviz, Python seulement |
| L'interface n'appelle que l'API | importer le code du RAG | séparation demandée par la fiche ; vérifiée par un test |
| Statistiques d'usage coupées, adresse 127.0.0.1 | réglages par défaut | Streamlit et Gradio envoient des statistiques par défaut |
| **Altair** | Plotly, Matplotlib, `st.bar_chart` | déjà installé avec Streamlit, interactif (infobulles) ; Plotly = un paquet de plus |
| ACP avec numpy pour les vecteurs en 2D | t-SNE, UMAP | pas de dépendance en plus ; résultat stable |
| Modèle chargé depuis le disque | téléchargement à chaque démarrage | tout fonctionne sans Internet (vérifié derrière un proxy qui refuse tout) |

### Étape 7b — Reformulation de la question (option)

| Choix | Options comparées | Raison (mesure) |
|---|---|---|
| Même LLM (gemma4:e4b), JSON imposé, repli sur la question d'origine | petit modèle llama3.2:1b | le modèle de 1 B invente des faits dans la consigne et ajoute 1,5 Go |
| **Désactivée par défaut** | activée | +8,9 s par question ; perd 2 questions propres sur 21 au top 5 ; aide les questions avec des fautes (hit@1 0,45 → 0,64) |

### Étape 8 — Évaluation

| Choix | Options comparées | Raison |
|---|---|---|
| Grille d'éléments clés écrite avant les réponses + contrôle de la source citée | **Ragas** | Ragas ajoute 36 paquets, envoie des statistiques d'usage et ferait noter gemma4 par lui-même (voir « Évaluation finale ») |
| Évaluation par l'API HTTP réelle, LLM déchargé avant | appel direct du code | mesure toute la chaîne ; le cache d'Ollama peut changer un peu le texte |
| Test de bout en bout réel à la demande (`PHISHRAG_E2E=1`) | toujours lancé | `pytest` doit rester rapide et marcher sans Ollama |

## Licences

Le code est un travail universitaire. Les documents du corpus restent sous la licence de leur éditeur
(Licence Ouverte Etalab, CC BY-SA, CC BY-ND, CC BY-NC-SA, licence MITRE, IETF Trust…), indiquée pour
chacun dans `sources.json` ; un document est marqué « à vérifier » (modèle de charte du GHR).

Les modèles utilisés ont leur propre licence (lue avec `ollama show --license <modèle>` pour les LLM) :

| Modèle | Rôle | Licence |
|---|---|---|
| intfloat/multilingual-e5-base | vecteurs (retenu) | MIT |
| **gemma4:e4b** | LLM (retenu) | Apache 2.0 |
| qwen3.5:4b | LLM (repli si la mémoire manque) | Apache 2.0 |
| mistral (7B) | LLM comparé à l'étape 5 | Apache 2.0 |
| llama3.2:3b | LLM comparé à l'étape 5 | « Llama 3.2 Community License » : poids ouverts, mais pas une licence open source au sens de l'OSI |

Logiciels : Ollama (MIT), Chroma (Apache 2.0), FastAPI (MIT), Streamlit (Apache 2.0).

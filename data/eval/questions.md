<!-- Fichier généré par scripts/export_readable.py à partir de questions.json : ne pas modifier à la main. -->
# Questions de validation — PhishRAG

La consigne demande **10 questions** dont la réponse se trouve dans les documents du corpus.
Pour chaque question, l'extrait exact est copié du document. Le script `scripts/verify_questions.py`
vérifie que cet extrait se trouve bien à la page ou dans la section indiquée.
La question **Q11** est un bonus : sa réponse n'est **pas** dans le corpus. L'assistant doit dire qu'il ne sait pas.

| N° | Type | Question | Source |
|---|---|---|---|
| Q01 | factuelle | Selon Cybermalveillance.gouv.fr, quelle place l'hameçonnage occupe-t-il parmi les menaces en 2025 et de combien a-t-il progressé ? | `cybermalveillance_communique-tendances-menace_2026.pdf` (page 2) |
| Q02 | factuelle | Quelle peine encourt l'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) ? | `cybermalveillance_fiche-reflexe-hameconnage_2026.pdf` (page 2) |
| Q03 | factuelle | Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ? | `anssi_guide-interconnexion-internet_2020.pdf` (page 51) |
| Q04 | factuelle | Combien de mécanismes ou modificateurs provoquant une requête DNS une évaluation SPF peut-elle traiter au maximum, et que se passe-t-il si la limite est dépassée ? | `ietf_rfc7208-spf_2014.txt` (page 17) |
| Q05 | factuelle | Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ? | `ietf_rfc9989-dmarc_2026.txt` (section 14) |
| Q06 | factuelle | D'après la note d'alerte du C4 de mars 2026, comment un QR code reçu par message permet-il de prendre le contrôle d'un compte de messagerie instantanée ? | `certfr_alerte-messageries-instantanees_2026.pdf` (page 1) |
| Q07 | multi-documents | Un collaborateur a saisi son mot de passe Office 365 sur une page d'hameçonnage. Pourquoi réinitialiser le mot de passe ne suffit-il pas, et quelles règles de la boîte aux lettres faut-il contrôler ? | `certsante_fiche-campagne-hameconnage_2023.pdf` (page 1) + `certfr_fiche-reflexe-compromission-messagerie_2025.pdf` (page 8) |
| Q08 | multi-documents | Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de messagerie, et qu'ajoute DMARC ? | `anssi_guide-interconnexion-internet_2020.pdf` (page 49) + `wikipedia_dmarc_2026.html` (section 2) |
| Q09 | définition | Qu'est-ce que l'ingénierie sociale en sécurité de l'information ? | `wikipedia_ingenierie-sociale_2026.html` (section 1) |
| Q10 | factuelle | Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ? | `dgccrf_hameconnage-comment-faire_2026.html` (section 2) |
| Q11 | bonus, hors corpus | Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage ? | — |

## Détail des réponses attendues

### Q01 — factuelle, facile

**Question :** Selon Cybermalveillance.gouv.fr, quelle place l'hameçonnage occupe-t-il parmi les menaces en 2025 et de combien a-t-il progressé ?

**Réponse attendue :** L'hameçonnage est la menace n°1, tous publics confondus, en hausse de 70 % en 2025, alimenté par l'exploitation des données issues de fuites.

**Source :** `cybermalveillance_communique-tendances-menace_2026.pdf` — page 2

> L’exploitation malveillante de ces données fuitées conduit à faire figurer l’hameçonnage au premier rang des menaces, tous publics confondus, en augmentation de 70 %.


### Q02 — factuelle, moyenne

**Question :** Quelle peine encourt l'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) ?

**Réponse attendue :** Cinq ans d'emprisonnement et 300 000 euros d'amende.

**Source :** `cybermalveillance_fiche-reflexe-hameconnage_2026.pdf` — page 2

> une telle collecte constitue un délit passible d’une peine d’emprisonnement de cinq ans et de 300 000 euros d’amende.


### Q03 — factuelle, moyenne

**Question :** Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ?

**Réponse attendue :** Commencer par p=none (acceptation de tous les courriels) pour analyser les statistiques d'utilisation (rapports), avant d'activer une politique plus stricte (quarantine puis reject) — recommandation R48.

**Source :** `anssi_guide-interconnexion-internet_2020.pdf` — page 51

> Dans un premier temps, il est recommandé d’analyser les statistiques d’utilisation sur la base d’une politique d’acceptation de tous les courriels (p=none), avant d’activer une politique plus stricte.


### Q04 — factuelle, difficile

**Question :** Combien de mécanismes ou modificateurs provoquant une requête DNS une évaluation SPF peut-elle traiter au maximum, et que se passe-t-il si la limite est dépassée ?

**Réponse attendue :** Au plus 10 termes générant des requêtes DNS (include, a, mx, ptr, exists, redirect) ; au-delà, l'évaluation doit renvoyer le résultat « permerror ».

**Source :** `ietf_rfc7208-spf_2014.txt` — page 17

> SPF implementations MUST limit the total number of those terms to 10 during SPF evaluation, to avoid unreasonable load on the DNS. If this limit is exceeded, the implementation MUST return "permerror".


### Q05 — factuelle, difficile

**Question :** Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ?

**Réponse attendue :** La balise « pct » est supprimée et remplacée par la balise « t » (pour « testing »), dont les valeurs possibles sont « y » et « n », équivalentes à pct=0 et pct=100.

**Source :** `ietf_rfc9989-dmarc_2026.txt` — section 14 — Appendix A. Technology Considerations (A.6)

> This version of the DMARC mechanism, therefore, introduces the "t" tag as shorthand for "testing", with the valid values of "y" and "n"


### Q06 — factuelle, moyenne

**Question :** D'après la note d'alerte du C4 de mars 2026, comment un QR code reçu par message permet-il de prendre le contrôle d'un compte de messagerie instantanée ?

**Réponse attendue :** Le message, qui usurpe l'identité d'un tiers, invite à rejoindre un groupe en scannant un QR code ; en réalité le scan associe le compte à un appareil contrôlé par l'attaquant (détournement de la fonction « appareils associés »).

**Source :** `certfr_alerte-messageries-instantanees_2026.pdf` — page 1

> invitant à rejoindre un groupe de discussion en scannant un QR code, ce qui aura en réalité pour effet d’associer le compte de messagerie à un appareil contrôlé par l’attaquant


### Q07 — multi-documents, difficile

**Question :** Un collaborateur a saisi son mot de passe Office 365 sur une page d'hameçonnage. Pourquoi réinitialiser le mot de passe ne suffit-il pas, et quelles règles de la boîte aux lettres faut-il contrôler ?

**Réponse attendue :** Le jeton d'actualisation Office 365 a une durée de vie de 90 jours et peut rester valide après la réinitialisation : il faut couper les sessions et révoquer les jetons (CERT Santé). Il faut aussi rechercher des règles illégitimes : transfert automatique vers un compte tiers, délégations, suppression ou lecture automatique des messages (CERT-FR).

**Source :** `certsante_fiche-campagne-hameconnage_2023.pdf` — page 1

> jeton/token d'actualisation a une durée de vie de 90 jours

**Source :** `certfr_fiche-reflexe-compromission-messagerie_2025.pdf` — page 8

> Règle de transfert automatique à un compte tiers ?


### Q08 — multi-documents, moyenne

**Question :** Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de messagerie, et qu'ajoute DMARC ?

**Réponse attendue :** SPF vérifie seulement que l'adresse IP d'envoi est autorisée : il ne détecte pas la fraude si l'attaquant contrôle un serveur SMTP autorisé ou usurpe son adresse IP, ni si une IP est partagée entre domaines (ANSSI). DMARC exige en plus que le domaine authentifié par SPF ou DKIM corresponde au domaine affiché, et indique au destinataire quoi faire en cas d'échec (Wikipédia).

**Source :** `anssi_guide-interconnexion-internet_2020.pdf` — page 49

> si un attaquant a pris le contrôle d’un serveur SMTP, ou usurpe l’adresse IP d’un serveur SMTP légitime, SPF ne peut pas distinguer la fraude.

**Source :** `wikipedia_dmarc_2026.html` — section 2 — Principe

> DMARC nécessite que le message ait satisfait aux validations SPF et/ou DKIM et que les noms de domaines correspondent.


### Q09 — définition, facile

**Question :** Qu'est-ce que l'ingénierie sociale en sécurité de l'information ?

**Réponse attendue :** Une pratique de manipulation psychologique à des fins d'escroquerie (on parle aussi de piratage ou fraude psychologique), qui exploite les faiblesses humaines et organisationnelles pour obtenir frauduleusement un bien, un accès ou des informations.

**Source :** `wikipedia_ingenierie-sociale_2026.html` — section 1 — (introduction)

> L'ingénierie sociale (social engineering en anglais) est, dans le contexte de la sécurité de l'information, une pratique de manipulation psychologique à des fins d'escroquerie.


### Q10 — factuelle, facile

**Question :** Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ?

**Réponse attendue :** Le 0 805 805 817 (numéro vert, appel gratuit depuis la France), du lundi au vendredi de 9 h à 18 h 30.

**Source :** `dgccrf_hameconnage-comment-faire_2026.html` — section 2 — Je suis victime, que faire ? Comment signaler les tentatives d’escroquerie sur internet ?

> contacter Info Escroqueries au 0 805 805 817 Numéro vert (appel gratuit depuis la France). Du lundi au vendredi de 9h à 18h30.


### Q11 — bonus, hors corpus, moyenne

**Question :** Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage ?

**Réponse attendue :** Le corpus ne contient pas cette information : le système doit répondre qu'il ne la trouve pas dans ses sources, sans inventer de chiffre.

**Source :** aucune. Vérification : « IBM », « Cost of a Data Breach » n'apparaissent dans aucun document du corpus.

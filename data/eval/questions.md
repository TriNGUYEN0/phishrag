<!-- Fichier généré par scripts/export_readable.py à partir de questions.json : ne pas modifier à la main. -->
# Questions de validation — PhishRAG

La consigne demande **10 questions** dont la réponse se trouve dans les documents du corpus.
Pour chaque question, l'extrait exact est copié du document. Le script `scripts/verify_questions.py`
vérifie que cet extrait se trouve bien à la page ou dans la section indiquée.
La question **Q11** est un bonus : sa réponse n'est **pas** dans le corpus. L'assistant doit dire qu'il ne sait pas.
Les questions **Q12 à Q22** (11 questions) sont complémentaires, ajoutées à l'étape 3 : avec 10 questions, une seule question change le score de 0,1.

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
| Q12 | factuelle | Une entreprise est victime d'une escroquerie aux faux ordres de virement et le virement est déjà parti. Que doit-elle faire auprès de sa banque ? | `cybermalveillance_fiche-reflexe-fovi_2023.pdf` (page 1) |
| Q13 | factuelle | D'après le guide d'hygiène informatique de l'ANSSI, pourquoi faut-il interdire la redirection des messages professionnels vers une messagerie personnelle ? | `anssi_guide-hygiene-informatique_2017.pdf` (page 34) |
| Q14 | factuelle | Selon l'ANSSI, comment le groupe Scattered Spider a-t-il utilisé l'hameçonnage pour attaquer des environnements cloud ? | `certfr_etat-menace-cloud_2025.pdf` (page 13) |
| Q15 | factuelle | Un particulier victime d'hameçonnage veut porter plainte. Quelle association peut l'aider gratuitement, et à quel numéro ? | `cybermalveillance_que-faire-phishing_2026.html` (section 6) |
| Q16 | factuelle | Selon la CNIL, que faut-il faire d'un message douteux reçu sur sa messagerie professionnelle ? | `cnil_phishing-detecter-message-malveillant_2015.html` (section 3) |
| Q17 | factuelle | Qui a créé le mot « hameçonnage », et en quelle année ? | `wikipedia_hameconnage_2026.html` (section 2) |
| Q18 | factuelle | Dans la RFC 7489 (DMARC, 2015), à quoi sert la balise « pct » et quelle est sa valeur par défaut ? | `ietf_rfc7489-dmarc_2015.txt` (page 18) |
| Q19 | factuelle | Dans le modèle de charte informatique du GHR, quand un courriel est-il considéré comme personnel, et sinon comment est-il considéré ? | `ghr_modele-charte-informatique_2024.docx` (section 19) |
| Q20 | définition | Selon MITRE ATT&CK, qu'est-ce que le « spearphishing » ? | `mitre_attack-t1566-phishing_2026.html` (section 1) |
| Q21 | multi-documents | Comment un serveur qui reçoit un courriel signé avec DKIM trouve-t-il la clé publique, et sous quel nom DNS cette clé est-elle publiée ? | `wikipedia_dkim_2026.html` (section 3) + `ietf_rfc6376-dkim_2011.txt` (page 29) |
| Q22 | multi-documents | Pourquoi une liste de diffusion peut-elle casser une signature DKIM, et quel protocole permet de garder le résultat de l'authentification à travers les intermédiaires ? | `wikipedia_dkim_2026.html` (section 5) + `ietf_rfc8617-arc_2019.txt` (page 5) |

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

### Q12 — factuelle, facile

**Question :** Une entreprise est victime d'une escroquerie aux faux ordres de virement et le virement est déjà parti. Que doit-elle faire auprès de sa banque ?

**Réponse attendue :** Contacter au plus vite sa banque pour demander le retour des fonds ; la banque peut exiger le dépôt de plainte pour récupérer les sommes.

**Source :** `cybermalveillance_fiche-reflexe-fovi_2023.pdf` — page 1

> votre banque pour demander le retour des fonds


### Q13 — factuelle, moyenne

**Question :** D'après le guide d'hygiène informatique de l'ANSSI, pourquoi faut-il interdire la redirection des messages professionnels vers une messagerie personnelle ?

**Réponse attendue :** Parce que cette redirection constitue une fuite irrémédiable d'informations de l'entité (mesure 24, « Protéger sa messagerie professionnelle »).

**Source :** `anssi_guide-hygiene-informatique_2017.pdf` — page 34

> la redirection de messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable


### Q14 — factuelle, moyenne

**Question :** Selon l'ANSSI, comment le groupe Scattered Spider a-t-il utilisé l'hameçonnage pour attaquer des environnements cloud ?

**Réponse attendue :** Il a créé des noms de domaine qui usurpent l'identité de fournisseurs de services PaaS et SaaS (comme ServiceNow) pour récolter des identifiants de connexion ; il a aussi appelé le support technique en se faisant passer pour un employé à haut privilège.

**Source :** `certfr_etat-menace-cloud_2025.pdf` — page 13

> ils auraient également créé des noms de domaine usurpant l’identité de fournisseurs de services PaaS et SaaS, tel que SERVICENOW, pour récolter des identifiants de connexion


### Q15 — factuelle, facile

**Question :** Un particulier victime d'hameçonnage veut porter plainte. Quelle association peut l'aider gratuitement, et à quel numéro ?

**Réponse attendue :** Une association de France Victimes, au 116 006 (appel et service gratuits, 7 jours sur 7 de 9 h à 19 h).

**Source :** `cybermalveillance_que-faire-phishing_2026.html` — section 6 — Victime d’hameçonnage, que faire ?

> vous pouvez être accompagné gratuitement dans cette démarche par une association de France Victimes au 116 006 (appel et service gratuits)


### Q16 — factuelle, facile

**Question :** Selon la CNIL, que faut-il faire d'un message douteux reçu sur sa messagerie professionnelle ?

**Réponse attendue :** Ne pas ouvrir les pièces jointes ni répondre ; le transférer au service informatique et au responsable de la sécurité des systèmes d'information (RSSI) pour vérification, et attendre leur réponse avant de le supprimer.

**Source :** `cnil_phishing-detecter-message-malveillant_2015.html` — section 3 — Comment réagir ?

> transférez-le au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification


### Q17 — factuelle, facile

**Question :** Qui a créé le mot « hameçonnage », et en quelle année ?

**Réponse attendue :** L'Office québécois de la langue française, en avril 2004 (néologisme québécois). En France, « hameçonnage » remplace « filoutage » au Journal officiel du 14 septembre 2021.

**Source :** `wikipedia_hameconnage_2026.html` — section 2 — Terminologie

> « Hameçonnage » est un néologisme québécois créé en avril 2004 par l'Office québécois de la langue française


### Q18 — factuelle, moyenne

**Question :** Dans la RFC 7489 (DMARC, 2015), à quoi sert la balise « pct » et quelle est sa valeur par défaut ?

**Réponse attendue :** Elle donne le pourcentage des messages du domaine auxquels la politique DMARC s'applique (entier de 0 à 100) ; la valeur par défaut est 100.

**Source :** `ietf_rfc7489-dmarc_2015.txt` — page 18

> pct: (plain-text integer between 0 and 100, inclusive; OPTIONAL; default is 100). Percentage of messages from the Domain Owner's mail stream to which the DMARC policy is to be applied.


### Q19 — factuelle, moyenne

**Question :** Dans le modèle de charte informatique du GHR, quand un courriel est-il considéré comme personnel, et sinon comment est-il considéré ?

**Réponse attendue :** Il est personnel s'il porte la mention expresse ou manifeste de son caractère personnel (il est alors protégé par le secret des correspondances) ; sinon, il est présumé professionnel.

**Source :** `ghr_modele-charte-informatique_2024.docx` — section 19 — Conditions d’utilisation

> Tout message qui comportera la mention expresse ou manifeste de son caractère personnel bénéficiera du droit au respect de la vie privée et du secret des correspondances. A défaut, le message est présumé professionnel.


### Q20 — définition, facile

**Question :** Selon MITRE ATT&CK, qu'est-ce que le « spearphishing » ?

**Réponse attendue :** C'est un hameçonnage ciblé : l'attaquant vise une personne, une entreprise ou un secteur précis, à la différence des campagnes de masse non ciblées.

**Source :** `mitre_attack-t1566-phishing_2026.html` — section 1 — (introduction)

> Phishing can be targeted, known as spearphishing. In spearphishing, a specific individual, company, or industry will be targeted by the adversary.


### Q21 — multi-documents, difficile

**Question :** Comment un serveur qui reçoit un courriel signé avec DKIM trouve-t-il la clé publique, et sous quel nom DNS cette clé est-elle publiée ?

**Réponse attendue :** Il lit dans l'en-tête le domaine signataire (d=, SDID) et le sélecteur (s=), puis récupère la clé publique dans le DNS de ce domaine (Wikipédia). La clé est dans un sous-domaine « _domainkey » : pour d=example.com et s=foo.bar, la requête porte sur foo.bar._domainkey.example.com (RFC 6376).

**Source :** `wikipedia_dkim_2026.html` — section 3 — Principe

> afin de récupérer la clé publique publiée dans le serveur DNS du SDID

**Source :** `ietf_rfc6376-dkim_2011.txt` — page 29

> All DKIM keys are stored in a subdomain named "_domainkey".


### Q22 — multi-documents, difficile

**Question :** Pourquoi une liste de diffusion peut-elle casser une signature DKIM, et quel protocole permet de garder le résultat de l'authentification à travers les intermédiaires ?

**Réponse attendue :** La liste de diffusion ajoute des annotations au message, ce qui casse la signature DKIM (Wikipédia). Le protocole ARC (Authenticated Received Chain, RFC 8617) permet à chaque intermédiaire d'ajouter son évaluation d'authentification, qui survit au transit par les intermédiaires.

**Source :** `wikipedia_dkim_2026.html` — section 5 — Faiblesses

> Le système DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion, l'ajout d'une signature tierce cassant le code de la signature DKIM.

**Source :** `ietf_rfc8617-arc_2019.txt` — page 5

> ARC extends this mechanism to survive transit through intermediary Administrative Management Domains (ADMDs).

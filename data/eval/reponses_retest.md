# Retest — exécution unique
*2026-12-09 20:57. Configuration figée : {'llm': 'gemma4:e4b', 'embedding': 'intfloat/multilingual-e5-base', 'strategie': 'taille_fixe', 'taille': 300, 'k': 5, 'temperature': 0.1, 'seed': 42, 'contexte_elargi': True, 'prompt': 'v2', 'reformulation': False, 'version_ollama': '0.40.21'}. Questions : `data/eval/questions_retest.md` (écrites par l'étudiant). Résultats rapportés tels quels.*

**Totaux (14 questions)** : justes et sourcées 12 ; justes 14 ; partielles 0 ; refus 0 ; bonne source dans le contexte 14 ; réponses avec nombres hors contexte 0.

## Q1 — D'après le guide d'hygiène informatique de l'ANSSI, que doit faire un utilisateur lorsqu'il quitte son poste de travail ?
*Réponse attendue :* Il doit verrouiller systématiquement sa session.  
*Source attendue :* `anssi_guide-hygiene-informatique_2017.pdf` — page 8

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 33.42 s

> Le verrouillage systématique de la session est une mesure de sécurité disponible pour les utilisateurs [1]. Les procédures d'arrivée et de départ doivent être définies en lien avec les ressources humaines [3][5]. Ces procédures doivent inclure la gestion des accès physiques aux locaux, comme la restitution des badges et des clés [3][5].

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 8; [3] anssi_guide-hygiene-informatique_2017.pdf page 13; [5] anssi_guide-hygiene-informatique_2017.pdf page 13  
Contexte (5 passages) : [1] anssi_guide-hygiene-informatique_2017.pdf page 8; [2] anssi_guide-hygiene-informatique_2017.pdf page 13; [3] anssi_guide-hygiene-informatique_2017.pdf page 13; [4] anssi_guide-hygiene-informatique_2017.pdf page 41; [5] anssi_guide-hygiene-informatique_2017.pdf page 13

## Q2 — Quelles fonctions de sécurité le guide d'interconnexion à Internet de l'ANSSI attribue-t-il au serveur mandataire Web ?
*Réponse attendue :* L'authentification, le contrôle d'accès, l'analyse de contenus et la journalisation.  
*Source attendue :* `anssi_guide-interconnexion-internet_2020.pdf` — page 32

**Note** : éléments 4/4 ; juste ; source citée juste ; refus non ; langue fr ; 18.46 s

> Le serveur mandataire Web doit assurer le rôle de relais et mettre en œuvre des fonctions de sécurité [1][2]. Ces fonctions incluent l'authentification, le contrôle d'accès, l'analyse de contenus et la journalisation [1][2].

Sources citées : [1] anssi_guide-interconnexion-internet_2020.pdf page 32; [2] anssi_guide-interconnexion-internet_2020.pdf page 32  
Contexte (5 passages) : [1] anssi_guide-interconnexion-internet_2020.pdf page 32; [2] anssi_guide-interconnexion-internet_2020.pdf page 32; [3] anssi_guide-interconnexion-internet_2020.pdf page 45; [4] anssi_guide-interconnexion-internet_2020.pdf page 37; [5] anssi_guide-interconnexion-internet_2020.pdf page 32

## Q3 — Dans sa note d'alerte de mars 2026 sur les messageries instantanées, à quels organismes le C4 invite-t-il les administrations publiques et les organisations critiques à signaler tout ciblage constaté ?
*Réponse attendue :* À l'ANSSI ou à la DGSI.  
*Source attendue :* `certfr_alerte-messageries-instantanees_2026.pdf` — page 2

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 18.31 s

> Les administrations publiques et les organisations critiques sont invitées à signaler tout ciblage constaté à l’ANSSI [4]. Elles peuvent le faire par téléphone au 3218 ou par courriel à cert-fr@ssi.gouv.fr [4]. Elles peuvent également signaler le ciblage à la DGSI [4].

Sources citées : [4] certfr_alerte-messageries-instantanees_2026.pdf page 2  
Contexte (5 passages) : [1] certfr_alerte-messageries-instantanees_2026.pdf page 1; [2] certfr_alerte-messageries-instantanees_2026.pdf page 3; [3] certfr_alerte-messageries-instantanees_2026.pdf page 3; [4] certfr_alerte-messageries-instantanees_2026.pdf page 2; [5] certfr_alerte-messageries-instantanees_2026.pdf page 1

## Q4 — Selon le rapport du CERT-FR sur les menaces dans le cloud, quelles données sensibles figuraient dans certains fichiers HAR déposés sur la plateforme d'assistance d'Okta ?
*Réponse attendue :* Des cookies et des jetons de session.  
*Source attendue :* `certfr_etat-menace-cloud_2025.pdf` — page 9

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 22.75 s

> Certains fichiers d'archives HTTP (« .HAR ») téléversés par les clients de OKTA contenaient des cookies et des jetons de session [1][4]. Cette intrusion a permis aux attaquants d'obtenir ces fichiers [1][4]. D'après OKTA, 134 clients ont été affectés par cette campagne d'attaques [16, 17][4].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 9; [4] certfr_etat-menace-cloud_2025.pdf page 9  
Contexte (5 passages) : [1] certfr_etat-menace-cloud_2025.pdf page 9; [2] certfr_etat-menace-cloud_2025.pdf page 9; [3] certfr_etat-menace-cloud_2025.pdf page 9; [4] certfr_etat-menace-cloud_2025.pdf page 9; [5] certfr_etat-menace-cloud_2025.pdf page 42

## Q5 — Quel identifiant faut-il rappeler lorsqu'on recontacte le CERT-FR au sujet d'un signalement déjà effectué ?
*Réponse attendue :* Le numéro de référence attribué au moment du signalement.  
*Source attendue :* `certfr_fiche-reflexe-compromission-messagerie_2025.pdf` — page 17

**Note** : éléments 1/1 ; juste ; source citée juste ; refus non ; langue fr ; 19.8 s

> Il faut rappeler le numéro de référence qui vous est attribué lors de votre signalement auprès du CERT-FR [1]. Ce numéro peut être rappelé lors d'un nouveau contact ou inclus dans l'en-tête de vos messages pour faciliter le suivi du cas [1].

Sources citées : [1] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 17  
Contexte (5 passages) : [1] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 17; [2] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 7; [3] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 12; [4] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 18; [5] certfr_fiche-reflexe-compromission-messagerie_2025.pdf page 7

## Q6 — Quels services et contact de signalement sont cités dans la rubrique « Alerter des tiers » de la fiche du CERT Santé sur les campagnes d'hameçonnage ?
*Réponse attendue :* PhishTank, Signal Spam et le contact `@abuse` du domaine émetteur des courriels.  
*Source attendue :* `certsante_fiche-campagne-hameconnage_2023.pdf` — page 1

**Note** : éléments 3/3 ; juste ; source citée juste ; refus non ; langue fr ; 19.71 s

> Les services cités pour alerter des tiers sont Phishtank et Signal Spam [1][3]. Il faut également contacter @abuse du domaine émetteur des courriels [1][3]. Si la campagne vient d'une adresse légitime, il faut informer l'organisation concernée ou l'hébergeur du domaine [1][3].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1  
Contexte (5 passages) : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [4] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [5] certsante_fiche-campagne-hameconnage_2023.pdf page 1

## Q7 — Selon la CNIL, pourquoi l'adresse de l'expéditeur ne suffit-elle pas à établir qu'un courriel est authentique ?
*Réponse attendue :* L'adresse peut être usurpée, même si elle semble appartenir à un ami, à l'entreprise ou à un collaborateur.  
*Source attendue :* `cnil_phishing-detecter-message-malveillant_2015.html` — section 2

**Note** : éléments 1/1 ; juste ; source citée juste ; refus non ; langue fr ; 20.39 s

> L'adresse de messagerie source n'est pas un critère fiable pour déterminer l'authenticité d'un courriel [1]. Une adresse provenant d'un ami, d'une entreprise ou d'un collaborateur peut être facilement usurpée [1]. Seule une investigation approfondie permet de confirmer ou d'infirmer la source d'un courrier électronique [1].

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 2  
Contexte (5 passages) : [1] cnil_phishing-detecter-message-malveillant_2015.html section 2; [2] anssi_guide-interconnexion-internet_2020.pdf page 47; [3] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 4; [4] cnil_phishing-detecter-message-malveillant_2015.html section 2; [5] anssi_guide-interconnexion-internet_2020.pdf page 47

## Q8 — D'après la fiche réflexe sur les faux ordres de virement, quelles preuves faut-il conserver en priorité ?
*Réponse attendue :* Les numéros de téléphone, les messages reçus, les ordres de virement et les factures.  
*Source attendue :* `cybermalveillance_fiche-reflexe-fovi_2023.pdf` — page 1

**Note** : éléments 4/4 ; juste ; source citée juste ; refus non ; langue fr ; 18.47 s

> Il faut conserver les preuves telles que les numéros de téléphones, les messages reçus, les ordres de virement, les factures et toute autre information utile pour signaler l'escroquerie aux autorités [3]. Il est également conseillé de conserver toutes les preuves en fournissant un dépôt de plainte au commissariat de police ou à la gendarmerie [1][5].

Sources citées : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [3] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [5] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1  
Contexte (5 passages) : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [3] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [4] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [5] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

## Q9 — D'après la fiche réflexe de Cybermalveillance.gouv.fr sur l'hameçonnage, que faire immédiatement après avoir communiqué des informations sur ses moyens de paiement ?
*Réponse attendue :* Faire opposition immédiatement auprès de son organisme bancaire ou financier.  
*Source attendue :* `cybermalveillance_fiche-reflexe-hameconnage_2026.pdf` — page 1

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 20.29 s

> Si vous avez communiqué des éléments sur vos moyens de paiement, vous devez faire opposition immédiatement auprès de votre organisme bancaire ou financier [2][3][5]. Il est également conseillé de contacter directement l'organisme concerné en cas de doute sur un message ou un appel reçu [1][5]. Vous devez aussi conserver les preuves, notamment le message d'hameçonnage reçu [1][2][3][5].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [3] cybermalveillance_que-faire-phishing_2026.html section 6; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1  
Contexte (5 passages) : [1] cybermalveillance_que-faire-phishing_2026.html section 6; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [3] cybermalveillance_que-faire-phishing_2026.html section 6; [4] cybermalveillance_que-faire-phishing_2026.html section 6; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

## Q10 — Selon Cybermalveillance.gouv.fr, quel renseignement faut-il vérifier dans son compte, si le site le permet, pour repérer un accès illégitime après un hameçonnage ?
*Réponse attendue :* La date et l'heure de la dernière connexion au compte.  
*Source attendue :* `cybermalveillance_que-faire-phishing_2026.html` — section 5

**Note** : éléments 2/2 ; juste ; source citée fausse/absente ; refus non ; langue fr ; 17.98 s

> Il faut vérifier les dates et heures de dernière connexion à votre compte si le site le permet [2]. Cela permet de repérer si des accès illégitimes ont été réalisés [2]. De plus, il est conseillé d'activer la double authentification pour sécuriser vos accès si le site le permet [2].

Sources citées : [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1  
Contexte (5 passages) : [1] cybermalveillance_que-faire-phishing_2026.html section 5; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [3] cybermalveillance_que-faire-phishing_2026.html section 6; [4] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [5] cybermalveillance_que-faire-phishing_2026.html section 5

## Q11 — Dans la séquence de cybersécurité de 5e d'Éduscol, quel outil est conseillé pour stocker les mots de passe et dans quel but ?
*Réponse attendue :* Un gestionnaire de mots de passe, pour les stocker de manière sécurisée.  
*Source attendue :* `eduscol_sequence-cybersecurite-5e_2024.docx` — section 1

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 18.23 s

> Il est conseillé d'utiliser un gestionnaire de mots de passe pour les stocker de manière sécurisée [1]. Ceci est recommandé pour renforcer la sécurité [1].

Sources citées : [1] eduscol_sequence-cybersecurite-5e_2024.docx section 1  
Contexte (5 passages) : [1] eduscol_sequence-cybersecurite-5e_2024.docx section 1; [2] eduscol_sequence-cybersecurite-5e_2024.docx section 1; [3] eduscol_sequence-cybersecurite-5e_2024.docx section 1; [4] eduscol_sequence-cybersecurite-5e_2024.docx section 1; [5] eduscol_sequence-cybersecurite-5e_2024.docx section 1

## Q12 — According to RFC 6376, which DKIM canonicalization algorithm applies to the header and body when the signer does not specify one?
*Réponse attendue :* The `simple` canonicalization algorithm applies to both the header and the body.  
*Source attendue :* `ietf_rfc6376-dkim_2011.txt` — page 15

**Note** : éléments 3/3 ; juste ; source citée juste ; refus non ; langue fr ; 18.68 s

> Si le Signer ne spécifie aucun algorithme de canonicalisation, l'algorithme "simple" est utilisé pour l'en-tête et le corps [1][2]. Les Vérificateurs doivent implémenter les deux algorithmes de canonicalisation [2].

Sources citées : [1] ietf_rfc6376-dkim_2011.txt page 15; [2] ietf_rfc6376-dkim_2011.txt page 15  
Contexte (5 passages) : [1] ietf_rfc6376-dkim_2011.txt page 15; [2] ietf_rfc6376-dkim_2011.txt page 15; [3] ietf_rfc6376-dkim_2011.txt page 15; [4] ietf_rfc6376-dkim_2011.txt page 20; [5] ietf_rfc6376-dkim_2011.txt page 15

## Q13 — According to RFC 7208, what are the two conditions that can produce an SPF result of `none`?
*Réponse attendue :* Either no syntactically valid DNS domain name can be extracted from the SMTP session for authorization, or no SPF records are retrieved from DNS.  
*Source attendue :* `ietf_rfc7208-spf_2014.txt` — page 10

**Note** : éléments 2/2 ; juste ; source citée fausse/absente ; refus non ; langue fr ; 18.91 s

> Un résultat de "none" signifie soit qu'aucun nom de domaine DNS syntaxiquement valide n'a été extrait de la session SMTP pour être autorisé [2.6.1]. Soit aucun enregistrement SPF n'a été récupéré depuis le DNS [2.6.1].

Sources citées : (aucune)  
Contexte (5 passages) : [1] ietf_rfc7208-spf_2014.txt page 34; [2] ietf_rfc7208-spf_2014.txt page 10; [3] ietf_rfc7208-spf_2014.txt page 34; [4] ietf_rfc7208-spf_2014.txt page 35; [5] ietf_rfc7208-spf_2014.txt page 37

## Q14 — According to RFC 8617, what does the ARC-Authentication-Results header field record, and when is that assessment made?
*Réponse attendue :* It records the message authentication assessment made by an ARC-participating ADMD when the message arrives.  
*Source attendue :* `ietf_rfc8617-arc_2019.txt` — page 9

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 18.66 s

> Le champ d'en-tête ARC-Authentication-Results (AAR) enregistre l'évaluation d'authentification du message telle que traitée par un ADMD participant à ARC au moment de l'arrivée du message [2][4]. En termes conceptuels généraux, ce champ est l'endroit où un dépositaire enregistre des preuves [2].

Sources citées : [2] ietf_rfc8617-arc_2019.txt page 9; [4] ietf_rfc8617-arc_2019.txt page 9  
Contexte (5 passages) : [1] ietf_rfc8617-arc_2019.txt page 9; [2] ietf_rfc8617-arc_2019.txt page 9; [3] ietf_rfc8617-arc_2019.txt page 5; [4] ietf_rfc8617-arc_2019.txt page 9; [5] ietf_rfc8617-arc_2019.txt page 11


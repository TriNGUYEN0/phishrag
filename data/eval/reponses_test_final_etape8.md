# Test final, étape 8 — exécution unique
*2026-12-02 17:22. Configuration figée : {'llm': 'gemma4:e4b', 'embedding': 'intfloat/multilingual-e5-base', 'strategie': 'taille_fixe', 'taille': 300, 'k': 5, 'temperature': 0.1, 'seed': 42, 'contexte_elargi': True, 'prompt': 'v2', 'reformulation': False, 'version_ollama': '0.40.19'}. Questions : `data/eval/questions_test.md` (écrites par l'étudiant). Résultats rapportés tels quels.*

**Totaux (9 questions)** : justes et sourcées 6 ; justes 6 ; partielles 0 ; refus 3 ; bonne source dans le contexte 8 ; réponses avec nombres hors contexte 0.

## Q1 — Selon Andersson et Reimers (2014), quelles sont les 5 étapes à suivre pour gérer la culture de la sécurité de l'information au sein d'une organisation ?
*Réponse attendue :* Les 5 étapes sont : 1) la pré-évaluation (comprendre la culture et le fonctionnement actuels), 2) la planification stratégique (définir les objectifs et les publics cibles), 3) la planification opérationnelle (communication interne et programmes de formation comme l'inoculation psychologique), 4) l'exécution en 4 étapes (engagement de la direction, communication officielle, formation de tout le personnel et engagement des employés), et 5) la post-évaluation (réévaluer la culture et les activités après la mise en œuvre).  
*Source attendue :* `wikipedia_ingenierie-sociale_2026.html` — section sur la gestion de la culture de la sécurité de l'information

**Note** : éléments 0/5 ; fausse/absente ; source citée fausse/absente ; refus oui ; langue fr ; 31.19 s

> Je ne sais pas.

Sources citées : (aucune)  
Contexte (5 passages) : [1] wikipedia_ingenierie-sociale_2026.html section 3; [2] wikipedia_ingenierie-sociale_2026.html section 3; [3] wikipedia_ingenierie-sociale_2026.html section 3; [4] anssi_guide-hygiene-informatique_2017.pdf page 7; [5] anssi_guide-hygiene-informatique_2017.pdf page 62

## Q2 — In MITRE ATT&CK technique T1566 (Phishing), which mitigation addresses email authentication mechanisms such as SPF, DKIM, and DMARC, and what are the four sub-techniques listed under T1566?
*Réponse attendue :* The mitigation is M1054 (*Software Configuration*). The four sub-techniques are T1566.001 (*Spearphishing Attachment*), T1566.002 (*Spearphishing Link*), T1566.003 (*Spearphishing via Service*), and T1566.004 (*Spearphishing Voice*).  
*Source attendue :* `mitre_attack-t1566-phishing_2026.html` — sections Sub-techniques & Mitigations (M1054)

**Note** : éléments 5/5 ; juste ; source citée juste ; refus non ; langue fr ; 22.15 s

> La mitigation M1054 utilise des mécanismes d'authentification par e-mail comme SPF et DKIM pour filtrer les messages [1][2]. L'activation de ces mécanismes via des politiques telles que DMARC permet aux destinataires d'effectuer un filtrage et une validation similaires [1][2][3]. Les quatre sous-techniques listées sous T1566 sont Spearphishing Attachment (T1566.001), Spearphishing Link (T1566.002), Spearphishing via Service (T1566.003) et Spearphishing Voice (T1566.004) [4].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 3; [2] mitre_attack-t1566-phishing_2026.html section 3; [3] mitre_attack-t1566-phishing_2026.html section 3; [4] mitre_attack-t1566-phishing_2026.html section 1  
Contexte (5 passages) : [1] mitre_attack-t1566-phishing_2026.html section 3; [2] mitre_attack-t1566-phishing_2026.html section 3; [3] mitre_attack-t1566-phishing_2026.html section 3; [4] mitre_attack-t1566-phishing_2026.html section 1; [5] mitre_attack-t1566-phishing_2026.html section 3

## Q3 — Quelle faille informatique permet l'exécution d'une attaque de type « in-session phishing » et à quelle date le terme « hameçonnage » a-t-il officiellement remplacé « filoutage » dans le Journal officiel en France ?
*Réponse attendue :* L'attaque « in-session phishing » repose sur une faille de type *Cross-site scripting* (XSS). Le terme « hameçonnage » a officiellement remplacé « filoutage » dans le *Journal officiel* en France le 14 septembre 2021.  
*Source attendue :* `wikipedia_hameconnage_2026.html` — sections sur la terminologie (Journal officiel) et les techniques (in-session phishing)

**Note** : éléments 0/2 ; fausse/absente ; source citée fausse/absente ; refus oui ; langue fr ; 14.9 s

> Je ne sais pas.

Sources citées : (aucune)  
Contexte (5 passages) : [1] wikipedia_hameconnage_2026.html section 2; [2] wikipedia_hameconnage_2026.html section 2; [3] wikipedia_hameconnage_2026.html section 1; [4] cybermalveillance_que-faire-phishing_2026.html section 4; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

## Q4 — Dans la fiche pédagogique « Gare à l'hameçonnage ! », quels sont les « 5 réflexes anti hameçonnage » à adopter face à un message suspect ?
*Réponse attendue :* Les 5 réflexes sont : 1) ne pas cliquer sur les liens suspects, 2) vérifier l'expéditeur du message, 3) ne jamais donner de mot de passe ou d'informations personnelles, 4) montrer le message à un adulte en cas de doute, et 5) supprimer le message suspect.[cite: 65]  
*Source attendue :* `cnil_fiche-gare-a-l-hameconnage_2026_2.pdf` — Étape 3 : Institutionnalisation - Trace écrite (p. 3)[cite: 65]

**Note** : éléments 5/5 ; juste ; source citée juste ; refus non ; langue fr ; 21.84 s

> Les cinq réflexes anti hameçonnage sont de ne pas cliquer sur les liens suspects [1]. Il faut également vérifier l'expéditeur du message [1]. De plus, il ne faut jamais donner de mot de passe ou d'informations personnelles [1]. En cas de doute, il faut montrer le message à un adulte [1]. Enfin, il est conseillé de supprimer le message suspect [1].

Sources citées : [1] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 3  
Contexte (5 passages) : [1] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 3; [2] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 2; [3] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [4] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 2; [5] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 1

## Q5 — Selon le rapport de l'ANSSI sur l'état de la menace informatique dans le cloud computing, pourquoi le seul chiffrement des données n'offre-t-il pas une protection adéquate face à l'application de lois extraterritoriales par un prestataire cloud non européen ?
*Réponse attendue :* Parce que les clés de chiffrement sont également hébergées dans le cloud, ce qui est généralement le cas lorsque les données chiffrées y font l'objet d'un traitement et non d'un simple stockage.[cite: 78]  
*Source attendue :* `certfr_etat-menace-cloud_2025_2.pdf` — section 2.3 — Enjeux de protection face à l'application de lois-extraterritoriales (p. 6–7)[cite: 77, 78]

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 20.67 s

> Le seul chiffrement des données n'offre pas une protection adéquate si les clés de chiffrement sont également dans le cloud [1]. Ceci est particulièrement vrai lorsque les données chiffrées font l'objet d'un traitement dans le cloud, et non d'un simple stockage [1]. Les lois extraterritoriales peuvent imposer aux hébergeurs l'obligation de transmettre les données de leurs clients à leurs autorités [4].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 7; [4] certfr_etat-menace-cloud_2025.pdf page 6  
Contexte (5 passages) : [1] certfr_etat-menace-cloud_2025.pdf page 7; [2] certfr_etat-menace-cloud_2025.pdf page 7; [3] certfr_etat-menace-cloud_2025.pdf page 7; [4] certfr_etat-menace-cloud_2025.pdf page 6; [5] certfr_etat-menace-cloud_2025.pdf page 7

## Q6 — According to RFC 8461, what HTTP response code is required for an MTA-STS policy fetched via HTTPS to be considered valid, and how must Sending MTAs handle HTTP 3xx redirects and HTTP caching?
*Réponse attendue :* The HTTP response code must be 200 (OK); HTTP 3xx redirects MUST NOT be followed, and HTTP caching (as specified in RFC 7234) MUST NOT be used.[cite: 118]  
*Source attendue :* `ietf_rfc8461-mta-sts_2018.txt` — Section 3.3 — HTTPS Policy Fetching (p. 10)[cite: 118] — **document hors de la base (écarté à l'étape 1)**

**Note** : éléments 0/3 ; fausse/absente ; source citée fausse/absente ; refus oui ; langue fr ; 15.41 s

> Je ne sais pas.

Sources citées : (aucune)  
Contexte (5 passages) : [1] ietf_rfc7489-dmarc_2015.txt page 26; [2] ietf_rfc6376-dkim_2011.txt page 50; [3] ietf_rfc7208-spf_2014.txt page 45; [4] ietf_rfc6376-dkim_2011.txt page 50; [5] ietf_rfc6376-dkim_2011.txt page 50

## Q7 — According to RFC 7208, which SPF mechanisms and modifiers count toward the DNS lookup limit during evaluation, what is the maximum number allowed, and what result MUST an implementation return if this limit is exceeded?
*Réponse attendue :* The mechanisms `include`, `a`, `mx`, `ptr`, and `exists`, as well as the `redirect` modifier, count toward a maximum limit of 10 DNS-querying terms; if this limit is exceeded, the implementation MUST return `permerror`.[cite: 119]  
*Source attendue :* `ietf_rfc7208-spf_2014_2.txt` — Section 4.6.4 — DNS Lookup Limits (p. 17)[cite: 119]

**Note** : éléments 3/3 ; juste ; source citée juste ; refus non ; langue fr ; 21.99 s

> Les mécanismes et modificateurs qui provoquent des requêtes DNS lors de l'évaluation sont "include", "a", "mx", "ptr", "exists" et le modificateur "redirect" [1][2][4]. Les implémentations SPF DOIVENT limiter le nombre total de ces termes à 10 pendant l'évaluation SPF [1][2][4]. Si cette limite est dépassée, l'implémentation DOIT retourner "permerror" [1][2][4].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17; [4] ietf_rfc7208-spf_2014.txt page 17  
Contexte (5 passages) : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17; [3] ietf_rfc7208-spf_2014.txt page 18; [4] ietf_rfc7208-spf_2014.txt page 17; [5] ietf_rfc7208-spf_2014.txt page 17

## Q8 — Dans le document professeur « Comment s’assurer d’un usage raisonné des objets communicants ? », avec qui X partage-t-il sa position sur Snapchat dans la Situation 3 et quelle conséquence subit-il devant son bar préféré ?
*Réponse attendue :* X partage sa position avec tous ses contacts, et son vélo tout neuf a disparu devant son bar préféré.[cite: 120]  
*Source attendue :* `eduscol_situations-objets-communicants_2025_2.docx` — Situation 3[cite: 120]

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 12.38 s

> X partage sa position sur « snapchat » avec tous ses contacts [1]. Il subit la disparition de son vélo tout neuf devant son bar préféré [1].

Sources citées : [1] eduscol_situations-objets-communicants_2025.docx section 4  
Contexte (5 passages) : [1] eduscol_situations-objets-communicants_2025.docx section 4; [2] eduscol_situations-objets-communicants_2025.docx section 5; [3] eduscol_situations-objets-communicants_2025.docx section 3; [4] eduscol_situations-objets-communicants_2025.docx section 9; [5] eduscol_situations-objets-communicants_2025.docx section 3

## Q9 — Dans la Séance 3 de la séquence pédagogique « Comment protéger d’une cyberattaque deux robots interagissant dans une zone de dépôt ? », quel identifiant unique et quels blocs de programmation les élèves utilisent-ils pour permettre à la carte A d'envoyer son identité avec chaque message ?
*Réponse attendue :* Ils utilisent le numéro de série unique de la carte micro-bit, relevé à l'aide du bloc « numéro de série du périphérique », puis activent le bloc « radio régler le numéro de série de transmission vrai » afin que la carte A envoie automatiquement ce numéro avec chaque message.[cite: 121]  
*Source attendue :* `eduscol_sequence-cybersecurite-4e_2025_2.docx` — Séance 3, Investigations — Partie 2 : identification de l’émetteur et filtrage[cite: 121]

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 23.37 s

> Les élèves découvrent que chaque carte micro-bit possède un numéro de série unique [2]. Pour que la carte A envoie son numéro de série avec chaque message, ils activent " radio régler le numéro de série de transmission vrai " [2][3]. Ils utilisent le bloc " numéro de série du périphérique " pour relever ce numéro [2].

Sources citées : [2] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [3] eduscol_sequence-cybersecurite-4e_2025.docx section 1  
Contexte (5 passages) : [1] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [2] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [3] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [4] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [5] eduscol_sequence-cybersecurite-4e_2025.docx section 1


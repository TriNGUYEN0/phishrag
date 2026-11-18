# Test final, étape 5 — exécution unique
*2026-11-15 21:16. Configuration figée : {'llm': 'llama3.2:3b', 'embedding': 'intfloat/multilingual-e5-base', 'strategie': 'taille_fixe', 'taille': 300, 'k': 5, 'temperature': 0.1, 'seed': 42}. Questions : `data/eval/questions_test.md` (écrites par l'étudiant). Résultats rapportés tels quels.*

**Totaux (9 questions)** : justes et sourcées 2 ; justes 4 ; partielles 3 ; refus 2 ; bonne source dans le contexte 8 ; réponses avec nombres hors contexte 1.

## Q1 — Selon Andersson et Reimers (2014), quelles sont les 5 étapes à suivre pour gérer la culture de la sécurité de l'information au sein d'une organisation ?
*Réponse attendue :* Les 5 étapes sont : 1) la pré-évaluation (comprendre la culture et le fonctionnement actuels), 2) la planification stratégique (définir les objectifs et les publics cibles), 3) la planification opérationnelle (communication interne et programmes de formation comme l'inoculation psychologique), 4) l'exécution en 4 étapes (engagement de la direction, communication officielle, formation de tout le personnel et engagement des employés), et 5) la post-évaluation (réévaluer la culture et les activités après la mise en œuvre).  
*Source attendue :* `wikipedia_ingenierie-sociale_2026.html` — section sur la gestion de la culture de la sécurité de l'information

**Note** : éléments 0/5 ; fausse/absente ; source citée fausse/absente ; refus oui ; langue fr ; 13.04 s

> Je ne sais pas.

Sources citées : (aucune)  
Contexte (5 passages) : [1] wikipedia_ingenierie-sociale_2026.html section 3; [2] wikipedia_ingenierie-sociale_2026.html section 3; [3] wikipedia_ingenierie-sociale_2026.html section 3; [4] anssi_guide-hygiene-informatique_2017.pdf page 7; [5] anssi_guide-hygiene-informatique_2017.pdf page 62

## Q2 — In MITRE ATT&CK technique T1566 (Phishing), which mitigation addresses email authentication mechanisms such as SPF, DKIM, and DMARC, and what are the four sub-techniques listed under T1566?
*Réponse attendue :* The mitigation is M1054 (*Software Configuration*). The four sub-techniques are T1566.001 (*Spearphishing Attachment*), T1566.002 (*Spearphishing Link*), T1566.003 (*Spearphishing via Service*), and T1566.004 (*Spearphishing Voice*).  
*Source attendue :* `mitre_attack-t1566-phishing_2026.html` — sections Sub-techniques & Mitigations (M1054)

**Note** : éléments 5/5 ; juste ; source citée juste ; refus non ; langue fr ; 19.63 s

> Selon le contexte fourni, la mitigation qui adresse les email authentication mechanisms tels que SPF, DKIM et DMARC est M1054 | Software Configuration, qui consiste à utiliser des mécanismes d'anti-spoofing et d'authentification des emails pour filtrer les messages en fonction de vérifications de la domaine d'envoi (en utilisant SPF) et de l'intégrité des messages (en utilisant DKIM) [1].
> 
> Les quatre sub-techniques listées sous T1566 (Phishing) sont :
> 
> * T1566.001 : Spearphishing Attachment
> * T1566.002 : Spearphishing Link
> * T1566.003 : Spearphishing via Service
> * T1566.004 : Spearphishing Voice
> 
> Ces sub-techniques sont toutes liées aux formes de phishing où les adversaires envoient des messages pour gagner accès aux systèmes des victimes [4].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 3; [4] mitre_attack-t1566-phishing_2026.html section 1  
Contexte (5 passages) : [1] mitre_attack-t1566-phishing_2026.html section 3; [2] mitre_attack-t1566-phishing_2026.html section 3; [3] mitre_attack-t1566-phishing_2026.html section 3; [4] mitre_attack-t1566-phishing_2026.html section 1; [5] mitre_attack-t1566-phishing_2026.html section 3

## Q3 — Quelle faille informatique permet l'exécution d'une attaque de type « in-session phishing » et à quelle date le terme « hameçonnage » a-t-il officiellement remplacé « filoutage » dans le Journal officiel en France ?
*Réponse attendue :* L'attaque « in-session phishing » repose sur une faille de type *Cross-site scripting* (XSS). Le terme « hameçonnage » a officiellement remplacé « filoutage » dans le *Journal officiel* en France le 14 septembre 2021.  
*Source attendue :* `wikipedia_hameconnage_2026.html` — sections sur la terminologie (Journal officiel) et les techniques (in-session phishing)

**Note** : éléments 1/2 ; partielle ; source citée juste ; refus non ; langue fr ; 15.46 s

> L'attaque de type « in-session phishing » est possible en raison d'une faille de sécurité liée aux sessions de connexion, qui permet aux attaquants de prendre le contrôle de la session de l'internaute et d'accéder à ses données personnelles. [3]
> 
> Le terme « hameçonnage » a officiellement remplacé « filoutage » dans le Journal officiel en France le 14 septembre 2021. [2]

Sources citées : [2] wikipedia_hameconnage_2026.html section 2; [3] wikipedia_hameconnage_2026.html section 1  
Contexte (5 passages) : [1] wikipedia_hameconnage_2026.html section 2; [2] wikipedia_hameconnage_2026.html section 2; [3] wikipedia_hameconnage_2026.html section 1; [4] cybermalveillance_que-faire-phishing_2026.html section 4; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

## Q4 — Dans la fiche pédagogique « Gare à l'hameçonnage ! », quels sont les « 5 réflexes anti hameçonnage » à adopter face à un message suspect ?
*Réponse attendue :* Les 5 réflexes sont : 1) ne pas cliquer sur les liens suspects, 2) vérifier l'expéditeur du message, 3) ne jamais donner de mot de passe ou d'informations personnelles, 4) montrer le message à un adulte en cas de doute, et 5) supprimer le message suspect.[cite: 65]  
*Source attendue :* `cnil_fiche-gare-a-l-hameconnage_2026_2.pdf` — Étape 3 : Institutionnalisation - Trace écrite (p. 3)[cite: 65]

**Note** : éléments 3/5 ; partielle ; source citée juste ; refus non ; langue fr ; nombres hors contexte : 3, 4 ; 25.5 s

> Selon la fiche pédagogique « Gare à l'hameçonnage ! », les 5 réflexes anti-hameçonnage à adopter face à un message suspect sont :
> 
> 1. Ne pas cliquer sur les liens suspects [1].
> 2. Vérifier l'expéditeur du message [2].
> 3. Ne pas donner d'informations personnelles, de mots de passe ou d'argent à une personne ou un site qui se fait passer pour une personne ou un site de confiance.
> 4. Ne pas faire confiance à des messages qui font peur, qui contiennent des erreurs d'orthographe, de logo ou de lien trompeur, ou qui vous donnent trop envie (cadeau).
> 5. Ne pas donner d'informations personnelles ou de mots de passe à une personne qui vous demande ces informations.
> 
> Il est également recommandé de conserver les preuves du message d'hameçonnage reçu et de signaler le message à Signal SPAM ou à la PHISHING INITIATIVE si vous n'avez pas répondu à lui.

Sources citées : [1] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 3; [2] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 2  
Contexte (5 passages) : [1] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 3; [2] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 2; [3] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1; [4] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 2; [5] cnil_fiche-gare-a-l-hameconnage_2026.pdf page 1

## Q5 — Selon le rapport de l'ANSSI sur l'état de la menace informatique dans le cloud computing, pourquoi le seul chiffrement des données n'offre-t-il pas une protection adéquate face à l'application de lois extraterritoriales par un prestataire cloud non européen ?
*Réponse attendue :* Parce que les clés de chiffrement sont également hébergées dans le cloud, ce qui est généralement le cas lorsque les données chiffrées y font l'objet d'un traitement et non d'un simple stockage.[cite: 78]  
*Source attendue :* `certfr_etat-menace-cloud_2025_2.pdf` — section 2.3 — Enjeux de protection face à l'application de lois-extraterritoriales (p. 6–7)[cite: 77, 78]

**Note** : éléments 1/2 ; partielle ; source citée juste ; refus non ; langue fr ; 16.87 s

> Selon le rapport, le seul chiffrement des données n'offre pas une protection adéquate face à l'application de lois extraterritoriales par un prestataire cloud non européen, car les clés de chiffrement sont également dans le cloud [1]. Cela signifie que même si les données sont chiffrées, les clés de chiffrement elles-mêmes peuvent être accessibles au prestataire cloud, ce qui peut permettre à cette dernière de déchiffrer les données [2].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 7; [2] certfr_etat-menace-cloud_2025.pdf page 7  
Contexte (5 passages) : [1] certfr_etat-menace-cloud_2025.pdf page 7; [2] certfr_etat-menace-cloud_2025.pdf page 7; [3] certfr_etat-menace-cloud_2025.pdf page 7; [4] certfr_etat-menace-cloud_2025.pdf page 6; [5] certfr_etat-menace-cloud_2025.pdf page 7

## Q6 — According to RFC 8461, what HTTP response code is required for an MTA-STS policy fetched via HTTPS to be considered valid, and how must Sending MTAs handle HTTP 3xx redirects and HTTP caching?
*Réponse attendue :* The HTTP response code must be 200 (OK); HTTP 3xx redirects MUST NOT be followed, and HTTP caching (as specified in RFC 7234) MUST NOT be used.[cite: 118]  
*Source attendue :* `ietf_rfc8461-mta-sts_2018.txt` — Section 3.3 — HTTPS Policy Fetching (p. 10)[cite: 118] — **document hors de la base (écarté à l'étape 1)**

**Note** : éléments 0/3 ; fausse/absente ; source citée fausse/absente ; refus oui ; langue fr ; 7.75 s

> Je ne sais pas.

Sources citées : (aucune)  
Contexte (5 passages) : [1] ietf_rfc7489-dmarc_2015.txt page 26; [2] ietf_rfc6376-dkim_2011.txt page 50; [3] ietf_rfc7208-spf_2014.txt page 45; [4] ietf_rfc6376-dkim_2011.txt page 50; [5] ietf_rfc6376-dkim_2011.txt page 50

## Q7 — According to RFC 7208, which SPF mechanisms and modifiers count toward the DNS lookup limit during evaluation, what is the maximum number allowed, and what result MUST an implementation return if this limit is exceeded?
*Réponse attendue :* The mechanisms `include`, `a`, `mx`, `ptr`, and `exists`, as well as the `redirect` modifier, count toward a maximum limit of 10 DNS-querying terms; if this limit is exceeded, the implementation MUST return `permerror`.[cite: 119]  
*Source attendue :* `ietf_rfc7208-spf_2014_2.txt` — Section 4.6.4 — DNS Lookup Limits (p. 17)[cite: 119]

**Note** : éléments 3/3 ; juste ; source citée fausse/absente ; refus non ; langue fr ; 13.29 s

> Selon RFC 7208, les mécanismes et les modificateurs suivants comptent vers le limit de DNS de recherche pendant l'évaluation : "include", "a", "mx", "ptr", "exists" et "redirect". 
> 
> Le maximum nombre autorisé est de 10. Si cette limite est dépassée, l'implémentation MUST retourner "permerror".

Sources citées : (aucune)  
Contexte (5 passages) : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17; [3] ietf_rfc7208-spf_2014.txt page 18; [4] ietf_rfc7208-spf_2014.txt page 17; [5] ietf_rfc7208-spf_2014.txt page 17

## Q8 — Dans le document professeur « Comment s’assurer d’un usage raisonné des objets communicants ? », avec qui X partage-t-il sa position sur Snapchat dans la Situation 3 et quelle conséquence subit-il devant son bar préféré ?
*Réponse attendue :* X partage sa position avec tous ses contacts, et son vélo tout neuf a disparu devant son bar préféré.[cite: 120]  
*Source attendue :* `eduscol_situations-objets-communicants_2025_2.docx` — Situation 3[cite: 120]

**Note** : éléments 2/2 ; juste ; source citée juste ; refus non ; langue fr ; 15.69 s

> Dans la Situation 3, X partage sa position sur Snapchat avec tous ses contacts. Cela signifie qu'il a mis à jour sa position actuelle sur Snapchat, ce qui permet à ses contacts de savoir où il se trouve. Cependant, il n'a pas mis à jour sa position depuis son vélo tout neuf, qui a disparu devant son bar préféré. Il est donc possible que ses contacts, qui ont vu sa position récente, aient découvert que son vélo était parti et qu'il n'était pas là pour le récupérer. [1][2]

Sources citées : [1] eduscol_situations-objets-communicants_2025.docx section 4; [2] eduscol_situations-objets-communicants_2025.docx section 5  
Contexte (5 passages) : [1] eduscol_situations-objets-communicants_2025.docx section 4; [2] eduscol_situations-objets-communicants_2025.docx section 5; [3] eduscol_situations-objets-communicants_2025.docx section 3; [4] eduscol_situations-objets-communicants_2025.docx section 9; [5] eduscol_situations-objets-communicants_2025.docx section 3

## Q9 — Dans la Séance 3 de la séquence pédagogique « Comment protéger d’une cyberattaque deux robots interagissant dans une zone de dépôt ? », quel identifiant unique et quels blocs de programmation les élèves utilisent-ils pour permettre à la carte A d'envoyer son identité avec chaque message ?
*Réponse attendue :* Ils utilisent le numéro de série unique de la carte micro-bit, relevé à l'aide du bloc « numéro de série du périphérique », puis activent le bloc « radio régler le numéro de série de transmission vrai » afin que la carte A envoie automatiquement ce numéro avec chaque message.[cite: 121]  
*Source attendue :* `eduscol_sequence-cybersecurite-4e_2025_2.docx` — Séance 3, Investigations — Partie 2 : identification de l’émetteur et filtrage[cite: 121]

**Note** : éléments 2/2 ; juste ; source citée fausse/absente ; refus non ; langue fr ; 16.17 s

> Selon le contexte fourni, les élèves utilisent le numéro de série unique de leur carte micro-bit pour permettre à la carte A d'envoyer son identité avec chaque message. Ils le relèvent à l'aide du bloc "numéro de série du périphérique" et activent "radio régler le numéro de série de transmission vrai" pour que la carte A envoie automatiquement ce numéro avec chaque message.

Sources citées : (aucune)  
Contexte (5 passages) : [1] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [2] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [3] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [4] eduscol_sequence-cybersecurite-4e_2025.docx section 1; [5] eduscol_sequence-cybersecurite-4e_2025.docx section 1


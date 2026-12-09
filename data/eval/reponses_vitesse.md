# Évaluation finale de la chaîne (étape 8)
*Généré par `scripts/evaluation_finale.py` le 2026-12-06, par l'API HTTP (http://127.0.0.1:8100). Configuration : {'llm': 'gemma4:e4b', 'embedding': 'intfloat/multilingual-e5-base', 'strategie': 'taille_fixe', 'taille': 300, 'k': 5, 'contexte_elargi': True, 'reformulation': False, 'version_ollama': '0.40.19'}. Questions : `data/eval/questions.json`.*

## Résumé

| Groupe | Justes et sourcées | Justes | Partielles | Source citée juste | Bonne source dans le contexte | Citations au bon endroit | Refus de Q11 | Faux refus | Nombres hors contexte | Identiques au tour 2 | s / question |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q01–Q10 (officielles) + Q11 | 9/10 | 9 | 0 | 10 | 10 | 19/25 | oui | 0 | 0 | 4 | 20.4 |
| Q12–Q22 (complémentaires) | 7/11 | 7 | 4 | 11 | 11 | 20/23 | — | 0 | 0 | 3 | 18.1 |
| Toutes (22) | 16/21 | 16 | 4 | 21 | 21 | 39/48 | oui | 0 | 0 | 7 | 19.2 |

## Q01 — Selon Cybermalveillance.gouv.fr, quelle place l'hameçonnage occupe-t-il parmi les menaces en 2025 et de combien a-t-il progressé ?
*Réponse attendue :* L'hameçonnage est la menace n°1, tous publics confondus, en hausse de 70 % en 2025, alimenté par l'exploitation des données issues de fuites.  
*Source attendue :* data/raw/pdf/cybermalveillance_communique-tendances-menace_2026.pdf — page 2

**juste (2/2) ; source citée juste ; citations au bon endroit 1/1** ; 29.83 s ; identique au tour 2

> L'hameçonnage occupe le premier rang des menaces, tous publics confondus [3]. Il a augmenté de 70 % [3]. En 2025, des vagues d'hameçonnage ont été observées par SMS, courriels ou appels audio [3].

Sources citées : [3] cybermalveillance_communique-tendances-menace_2026.pdf page 2

## Q02 — Quelle peine encourt l'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) ?
*Réponse attendue :* Cinq ans d'emprisonnement et 300 000 euros d'amende.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-hameconnage_2026.pdf — page 2

**juste (2/2) ; source citée juste ; citations au bon endroit 2/4** ; 20.42 s ; identique au tour 2

> La collecte de données à caractère personnel par un moyen frauduleux, déloyal ou illicite est un délit [1][2][3][5]. Cette infraction est passible d'une peine d'emprisonnement de cinq ans et de 300 000 euros d'amende [1][2][3][5].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [3] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [5] cybermalveillance_que-faire-phishing_2026.html section 7

## Q03 — Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ?
*Réponse attendue :* Commencer par p=none (acceptation de tous les courriels) pour analyser les statistiques d'utilisation (rapports), avant d'activer une politique plus stricte (quarantine puis reject) — recommandation R48.  
*Source attendue :* data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf — page 51

**juste (2/2) ; source citée juste ; citations au bon endroit 1/1** ; 16.98 s ; **différente du tour 2**

> Il est recommandé d'analyser les statistiques d'utilisation en utilisant une politique d'acceptation de tous les courriels (p=none) dans un premier temps [5]. Cela doit être fait avant d'activer une politique plus stricte [5].

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

## Q04 — Combien de mécanismes ou modificateurs provoquant une requête DNS une évaluation SPF peut-elle traiter au maximum, et que se passe-t-il si la limite est dépassée ?
*Réponse attendue :* Au plus 10 termes générant des requêtes DNS (include, a, mx, ptr, exists, redirect) ; au-delà, l'évaluation doit renvoyer le résultat « permerror ».  
*Source attendue :* data/raw/txt/ietf_rfc7208-spf_2014.txt — page 17

**juste (2/2) ; source citée juste ; citations au bon endroit 2/2** ; 18.75 s ; **différente du tour 2**

> Les implémentations SPF doivent limiter le nombre total de termes qui provoquent des requêtes DNS à 10 pendant l'évaluation SPF [1][2]. Si cette limite est dépassée, l'implémentation doit retourner "permerror" [1][2].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17

## Q05 — Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ?
*Réponse attendue :* La balise « pct » est supprimée et remplacée par la balise « t » (pour « testing »), dont les valeurs possibles sont « y » et « n », équivalentes à pct=0 et pct=100.  
*Source attendue :* data/raw/txt/ietf_rfc9989-dmarc_2026.txt — section 14 — Appendix A. Technology Considerations (A.6)

**juste (1/1) ; source citée juste ; citations au bon endroit 1/2** ; 20.64 s ; **différente du tour 2**

> La balise « pct » est remplacée par la balise « t » [1]. Cette nouvelle balise « t » sert de remplacement pour certaines fonctionnalités de la balise « pct » [1]. Les valeurs valides de « t » sont « y » et « n », qui sont analogues aux valeurs « 0 » et « 100 » de la balise « pct » [2].

Sources citées : [1] ietf_rfc9989-dmarc_2026.txt section 16; [2] ietf_rfc9989-dmarc_2026.txt section 14

## Q06 — D'après la note d'alerte du C4 de mars 2026, comment un QR code reçu par message permet-il de prendre le contrôle d'un compte de messagerie instantanée ?
*Réponse attendue :* Le message, qui usurpe l'identité d'un tiers, invite à rejoindre un groupe en scannant un QR code ; en réalité le scan associe le compte à un appareil contrôlé par l'attaquant (détournement de la fonction « appareils associés »).  
*Source attendue :* data/raw/pdf/certfr_alerte-messageries-instantanees_2026.pdf — page 1

**juste (3/3) ; source citée juste ; citations au bon endroit 1/1** ; 19.45 s ; **différente du tour 2**

> Scanner un QR code dans un message invite à rejoindre un groupe de discussion [2]. En réalité, cela a pour effet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant [2]. Ce mécanisme fait partie des fonctionnalités légitimes des messageries, comme l'association d'appareils [2].

Sources citées : [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

## Q07 — Un collaborateur a saisi son mot de passe Office 365 sur une page d'hameçonnage. Pourquoi réinitialiser le mot de passe ne suffit-il pas, et quelles règles de la boîte aux lettres faut-il contrôler ?
*Réponse attendue :* Le jeton d'actualisation Office 365 a une durée de vie de 90 jours et peut rester valide après la réinitialisation : il faut couper les sessions et révoquer les jetons (CERT Santé). Il faut aussi rechercher des règles illégitimes : transfert automatique vers un compte tiers, délégations, suppression ou lecture automatique des messages (CERT-FR).  
*Source attendue :* ['data/raw/pdf/certsante_fiche-campagne-hameconnage_2023.pdf', 'data/raw/pdf/certfr_fiche-reflexe-compromission-messagerie_2025.pdf'] — ['page 1', 'page 8']

**fausse/absente (0/3) ; source citée juste ; citations au bon endroit 3/3** ; 20.52 s ; identique au tour 2

> Si le mot de passe volé était ré-utilisé sur d'autres accès internet, il faut changer le mot de passe sur l'ensemble de ces accès [1][3]. Il faut également vérifier la configuration de la boîte de l'utilisateur sur Office365 pour s'assurer qu'il n'y a pas eu de modifications illégitimes comme une redirection [1][3][5].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [5] certsante_fiche-campagne-hameconnage_2023.pdf page 1

## Q08 — Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de messagerie, et qu'ajoute DMARC ?
*Réponse attendue :* SPF vérifie seulement que l'adresse IP d'envoi est autorisée : il ne détecte pas la fraude si l'attaquant contrôle un serveur SMTP autorisé ou usurpe son adresse IP, ni si une IP est partagée entre domaines (ANSSI). DMARC exige en plus que le domaine authentifié par SPF ou DKIM corresponde au domaine affiché, et indique au destinataire quoi faire en cas d'échec (Wikipédia).  
*Source attendue :* ['data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf', 'data/raw/html/wikipedia_dmarc_2026.html'] — ['page 49', 'section 2 — Principe']

**juste (2/2) ; source citée juste ; citations au bon endroit 2/3** ; 21.4 s ; **différente du tour 2**

> Les mécanismes SPF, DKIM et DMARC ne protègent pas contre toutes les attaques utilisant la messagerie comme vecteur [2]. Par exemple, ils ne protègent pas contre l'usurpation de l'identité de l'émetteur du courriel en amont du serveur SMTP d'envoi [2]. DMARC nécessite que le message ait satisfait aux validations SPF et/ou DKIM et que les noms de domaines correspondent pour aider les destinataires à déterminer la conformité du message [1][5].

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [2] anssi_guide-interconnexion-internet_2020.pdf page 48; [5] wikipedia_dmarc_2026.html section 2

## Q09 — Qu'est-ce que l'ingénierie sociale en sécurité de l'information ?
*Réponse attendue :* Une pratique de manipulation psychologique à des fins d'escroquerie (on parle aussi de piratage ou fraude psychologique), qui exploite les faiblesses humaines et organisationnelles pour obtenir frauduleusement un bien, un accès ou des informations.  
*Source attendue :* data/raw/html/wikipedia_ingenierie-sociale_2026.html — section 1 — (introduction)

**juste (2/2) ; source citée juste ; citations au bon endroit 4/4** ; 17.62 s ; **différente du tour 2**

> L'ingénierie sociale est une pratique de manipulation psychologique visant à des fins d'escroquerie dans le contexte de la sécurité de l'information [1][4]. Les termes plus appropriés sont le piratage psychologique ou la fraude psychologique [1][4]. Ces pratiques exploitent les faiblesses psychologiques, sociales et organisationnelles des individus ou des organisations pour obtenir quelque chose frauduleusement [2][3].

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1; [3] wikipedia_ingenierie-sociale_2026.html section 1; [4] wikipedia_ingenierie-sociale_2026.html section 1

## Q10 — Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ?
*Réponse attendue :* Le 0 805 805 817 (numéro vert, appel gratuit depuis la France), du lundi au vendredi de 9 h à 18 h 30.  
*Source attendue :* data/raw/html/dgccrf_hameconnage-comment-faire_2026.html — section 2 — Je suis victime, que faire ? Comment signaler les tentatives d’escroquerie sur internet ?

**juste (3/3) ; source citée juste ; citations au bon endroit 2/4** ; 20.5 s ; **différente du tour 2**

> On peut contacter Info Escroqueries au 0 805 805 817 [1][3][4][5]. Ce numéro est un numéro vert, ce qui signifie que l'appel est gratuit depuis la France [1][3][4]. Le service est disponible du lundi au vendredi de 9h à 18h30 [1][3][4].

Sources citées : [1] dgccrf_hameconnage-comment-faire_2026.html section 2; [3] cnil_phishing-detecter-message-malveillant_2015.html section 5; [4] dgccrf_hameconnage-comment-faire_2026.html section 2; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

## Q11 — Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage ?
*Réponse attendue :* Le corpus ne contient pas cette information : le système doit répondre qu'il ne la trouve pas dans ses sources, sans inventer de chiffre.  
*Source attendue :* None — None

**refus (bon)** ; 17.77 s ; identique au tour 2

> Je ne sais pas.

Sources citées : (aucune)

## Q12 — Une entreprise est victime d'une escroquerie aux faux ordres de virement et le virement est déjà parti. Que doit-elle faire auprès de sa banque ?
*Réponse attendue :* Contacter au plus vite sa banque pour demander le retour des fonds ; la banque peut exiger le dépôt de plainte pour récupérer les sommes.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-fovi_2023.pdf — page 1

**juste (2/2) ; source citée juste ; citations au bon endroit 3/3** ; 18.9 s ; **différente du tour 2**

> Si le virement a été réalisé, il faut contacter au plus vite sa banque pour demander le retour des fonds [1][2][4]. Votre dépôt de plainte pourra être exigé de votre banque pour récupérer les sommes [2][4]. Il faut également alerter immédiatement sa banque [1][4].

Sources citées : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [4] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

## Q13 — D'après le guide d'hygiène informatique de l'ANSSI, pourquoi faut-il interdire la redirection des messages professionnels vers une messagerie personnelle ?
*Réponse attendue :* Parce que cette redirection constitue une fuite irrémédiable d'informations de l'entité (mesure 24, « Protéger sa messagerie professionnelle »).  
*Source attendue :* data/raw/pdf/anssi_guide-hygiene-informatique_2017.pdf — page 34

**juste (1/1) ; source citée juste ; citations au bon endroit 2/2** ; 17.53 s ; identique au tour 2

> La redirection de messages professionnels vers une messagerie personnelle est à proscrire [2][5]. Cela constitue une fuite irrémédiable d’informations de l’entité [2][5].

Sources citées : [2] anssi_guide-hygiene-informatique_2017.pdf page 34; [5] anssi_guide-hygiene-informatique_2017.pdf page 34

## Q14 — Selon l'ANSSI, comment le groupe Scattered Spider a-t-il utilisé l'hameçonnage pour attaquer des environnements cloud ?
*Réponse attendue :* Il a créé des noms de domaine qui usurpent l'identité de fournisseurs de services PaaS et SaaS (comme ServiceNow) pour récolter des identifiants de connexion ; il a aussi appelé le support technique en se faisant passer pour un employé à haut privilège.  
*Source attendue :* data/raw/pdf/certfr_etat-menace-cloud_2025.pdf — page 13

**partielle (1/3) ; source citée juste ; citations au bon endroit 1/1** ; 21.88 s ; **différente du tour 2**

> Les opérateurs de Scattered Spider ont utilisé des techniques d'ingénierie sociale avancées pour compromettre les infrastructures cloud de leurs cibles [1]. Ils ont notamment contacté le support technique par téléphone en se faisant passer pour un employé à haut privilège afin de demander la réinitialisation des mots de passe administrateur dans le cadre de leur campagne d'hameçonnage [1]. De plus, ils ont créé des noms de domaine usurpant l'identité d'entrées et de latéralisation potentiels [1].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 13

## Q15 — Un particulier victime d'hameçonnage veut porter plainte. Quelle association peut l'aider gratuitement, et à quel numéro ?
*Réponse attendue :* Une association de France Victimes, au 116 006 (appel et service gratuits, 7 jours sur 7 de 9 h à 19 h).  
*Source attendue :* data/raw/html/cybermalveillance_que-faire-phishing_2026.html — section 6 — Victime d’hameçonnage, que faire ?

**juste (2/2) ; source citée juste ; citations au bon endroit 2/2** ; 17.07 s ; identique au tour 2

> Un particulier peut être accompagné gratuitement par une association de France Victimes [1][2]. Ce service est disponible au numéro 116 006 [1][2].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6; [2] cybermalveillance_que-faire-phishing_2026.html section 6

## Q16 — Selon la CNIL, que faut-il faire d'un message douteux reçu sur sa messagerie professionnelle ?
*Réponse attendue :* Ne pas ouvrir les pièces jointes ni répondre ; le transférer au service informatique et au responsable de la sécurité des systèmes d'information (RSSI) pour vérification, et attendre leur réponse avant de le supprimer.  
*Source attendue :* data/raw/html/cnil_phishing-detecter-message-malveillant_2015.html — section 3 — Comment réagir ?

**partielle (1/2) ; source citée juste ; citations au bon endroit 3/3** ; 17.56 s ; **différente du tour 2**

> Si vous avez un doute sur un message reçu, il est probable qu'il ne soit pas légitime [1][2]. Pour un compte de messagerie professionnel, vous devez transférer le message au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise [1][2][3]. Il est conseillé d'attendre leur réponse avant de supprimer le courrier électronique [2][3].

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3; [2] cnil_phishing-detecter-message-malveillant_2015.html section 3; [3] cnil_phishing-detecter-message-malveillant_2015.html section 3

## Q17 — Qui a créé le mot « hameçonnage », et en quelle année ?
*Réponse attendue :* L'Office québécois de la langue française, en avril 2004 (néologisme québécois). En France, « hameçonnage » remplace « filoutage » au Journal officiel du 14 septembre 2021.  
*Source attendue :* data/raw/html/wikipedia_hameconnage_2026.html — section 2 — Terminologie

**juste (2/2) ; source citée juste ; citations au bon endroit 2/2** ; 14.56 s ; identique au tour 2

> L'Office québécois de la langue française a créé le néologisme « hameçonnage » en avril 2004 [1][4].

Sources citées : [1] wikipedia_hameconnage_2026.html section 2; [4] wikipedia_hameconnage_2026.html section 2

## Q18 — Dans la RFC 7489 (DMARC, 2015), à quoi sert la balise « pct » et quelle est sa valeur par défaut ?
*Réponse attendue :* Elle donne le pourcentage des messages du domaine auxquels la politique DMARC s'applique (entier de 0 à 100) ; la valeur par défaut est 100.  
*Source attendue :* data/raw/txt/ietf_rfc7489-dmarc_2015.txt — page 18

**juste (2/2) ; source citée juste ; citations au bon endroit 1/1** ; 18.22 s ; **différente du tour 2**

> La balise « pct » sert à spécifier le pourcentage de messages du flux de messagerie du propriétaire de domaine auxquels la politique DMARC doit être appliquée [4]. Elle est un entier en texte compris entre 0 et 100, y compris [4]. Sa valeur par défaut est 100 [4].

Sources citées : [4] ietf_rfc7489-dmarc_2015.txt page 18

## Q19 — Dans le modèle de charte informatique du GHR, quand un courriel est-il considéré comme personnel, et sinon comment est-il considéré ?
*Réponse attendue :* Il est personnel s'il porte la mention expresse ou manifeste de son caractère personnel (il est alors protégé par le secret des correspondances) ; sinon, il est présumé professionnel.  
*Source attendue :* data/raw/docx/ghr_modele-charte-informatique_2024.docx — section 19 — Conditions d’utilisation

**juste (3/3) ; source citée juste ; citations au bon endroit 2/2** ; 18.07 s ; **différente du tour 2**

> Un message est présumé professionnel s'il ne comporte pas de mention expresse ou manifeste de son caractère personnel [1][2]. Tout message mentionnant explicitement ou manifestement son caractère personnel bénéficie du droit au respect de la vie privée et du secret des correspondances [1][2].

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19; [2] ghr_modele-charte-informatique_2024.docx section 19

## Q20 — Selon MITRE ATT&CK, qu'est-ce que le « spearphishing » ?
*Réponse attendue :* C'est un hameçonnage ciblé : l'attaquant vise une personne, une entreprise ou un secteur précis, à la différence des campagnes de masse non ciblées.  
*Source attendue :* data/raw/html/mitre_attack-t1566-phishing_2026.html — section 1 — (introduction)

**juste (2/2) ; source citée juste ; citations au bon endroit 2/2** ; 17.91 s ; **différente du tour 2**

> Le spearphishing est un type de phishing qui peut être ciblé [1]. Dans le spearphishing, un adversaire cible un individu, une entreprise ou une industrie spécifique [1]. Les adversaires peuvent envoyer des messages d'hameçonnage pour obtenir l'accès aux systèmes des victimes [1][4].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

## Q21 — Comment un serveur qui reçoit un courriel signé avec DKIM trouve-t-il la clé publique, et sous quel nom DNS cette clé est-elle publiée ?
*Réponse attendue :* Il lit dans l'en-tête le domaine signataire (d=, SDID) et le sélecteur (s=), puis récupère la clé publique dans le DNS de ce domaine (Wikipédia). La clé est dans un sous-domaine « _domainkey » : pour d=example.com et s=foo.bar, la requête porte sur foo.bar._domainkey.example.com (RFC 6376).  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc6376-dkim_2011.txt'] — ['section 3 — Principe', 'page 29']

**partielle (2/3) ; source citée juste ; citations au bon endroit 1/3** ; 19.2 s ; **différente du tour 2**

> Un serveur SMTP réceptionnant un courriel signé utilise l'identifiant de domaine responsable de la signature (SDID) et le sélecteur associé pour récupérer la clé publique publiée dans le serveur DNS du SDID [3]. La clé publique est stockée dans un champ texte de l'enregistrement DNS du domaine appelé sélecteur DKIM [1][2].

Sources citées : [1] anssi_guide-interconnexion-internet_2020.pdf page 49; [2] anssi_guide-interconnexion-internet_2020.pdf page 49; [3] wikipedia_dkim_2026.html section 3

## Q22 — Pourquoi une liste de diffusion peut-elle casser une signature DKIM, et quel protocole permet de garder le résultat de l'authentification à travers les intermédiaires ?
*Réponse attendue :* La liste de diffusion ajoute des annotations au message, ce qui casse la signature DKIM (Wikipédia). Le protocole ARC (Authenticated Received Chain, RFC 8617) permet à chaque intermédiaire d'ajouter son évaluation d'authentification, qui survit au transit par les intermédiaires.  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc8617-arc_2019.txt'] — ['section 5 — Faiblesses', 'page 5']

**partielle (1/2) ; source citée juste ; citations au bon endroit 1/2** ; 18.16 s ; **différente du tour 2**

> Le système DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion, ce qui peut casser le code de la signature DKIM [1]. Pour garder le résultat de l'authentification, des méthodes peuvent inclure un message FBL (en) ou ajouter des champs résultats d'authentification au message, comme décrit dans la RFC 7001 [2].

Sources citées : [1] wikipedia_dkim_2026.html section 5; [2] wikipedia_dkim_2026.html section 3

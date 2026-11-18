# Réponses du RAG — comparaison de l'étape 5
*Généré par `scripts/compare_rag.py` le 2026-11-15. K = 5 passages. Questions : `data/eval/questions.json` seulement.*

**Règle fixée avant les résultats (étape 5) : 1) éliminatoire : la combinaison refuse Q11 (« Je ne sais pas ») et répond en français à au moins 90 % des questions ; 2) le plus de réponses justes ET sourcées (tous les éléments clés + au moins un passage cité au bon fichier et à la bonne page/section) ; un écart d'au plus une question compte comme une égalité ; 3) puis le moins de faux refus (« Je ne sais pas » alors que la bonne source est dans le contexte) ; 4) puis le moins de nombres absents du contexte (inventions possibles) ; 5) puis le temps moyen par question le plus court.**

## Résumé

| Combinaison | Juste + sourcée | Juste | Partielle | Q11 refusée | Faux refus | Nombres hors contexte | Français | Tokens/s | s / question | Mémoire |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · e5-base paragraphes 800 | 9/21 | 15 | 5 | oui | 0 | 0 | 100 % | 14.46 | 19.2 | 2.57 Go |
| llama3.2:3b · e5-base taille fixe 300 | 10/21 | 14 | 6 | oui | 0 | 0 | 100 % | 15.59 | 14.2 | 2.57 Go |
| mistral · e5-base paragraphes 800 | 10/21 | 14 | 5 | non | 0 | 2 | 100 % | 7.41 | 42.0 | 5.04 Go |
| mistral · e5-base taille fixe 300 | 6/21 | 11 | 7 | oui | 0 | 0 | 100 % | 7.71 | 28.6 | 5.04 Go |

Classement : llama3.2:3b · e5-base taille fixe 300 > llama3.2:3b · e5-base paragraphes 800 > mistral · e5-base taille fixe 300 > mistral · e5-base paragraphes 800

## Q01 — Selon Cybermalveillance.gouv.fr, quelle place l'hameçonnage occupe-t-il parmi les menaces en 2025 et de combien a-t-il progressé ?
*Réponse attendue :* L'hameçonnage est la menace n°1, tous publics confondus, en hausse de 70 % en 2025, alimenté par l'exploitation des données issues de fuites.  
*Source attendue :* data/raw/pdf/cybermalveillance_communique-tendances-menace_2026.pdf — page 2

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 37.0 s, 7.49 tokens/s

> L'hameçonnage occupe le premier rang des menaces en 2025 et a progressé de 70 %. [1]

Sources citées : [1] cybermalveillance_communique-tendances-menace_2026.pdf page 2

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 12.85 s, 15.88 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe le premier rang des menaces en 2025, en augmentation de 70 % par rapport à la précédente année.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 15.51 s, 14.63 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe le premier rang des menaces en 2025, avec une augmentation de 70 % par rapport à la précédente année.

Sources citées : (aucune)

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 31.22 s, 7.68 tokens/s

> L'hameçonnage occupe le premier rang parmi les menaces en 2025 et a progressé de 70 %. [1, 5]

Sources citées : [1] cybermalveillance_communique-tendances-menace_2026.pdf page 2; [5] cybermalveillance_communique-tendances-menace_2026.pdf page 2

## Q02 — Quelle peine encourt l'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) ?
*Réponse attendue :* Cinq ans d'emprisonnement et 300 000 euros d'amende.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-hameconnage_2026.pdf — page 2

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 48.61 s, 7.19 tokens/s

> L'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux encourt une peine d'emprisonnement de cinq ans et d'amende de 300 000 euros (article 226-18 du Code pénal).

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 13.37 s, 16.05 tokens/s

> L'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux encourt une peine d'emprisonnement de cinq ans et de 300 000 euros d'amende, conformément à l'article 226-18 du Code pénal. [1][2][4]

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [4] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 22.32 s, 13.74 tokens/s

> Selon les informations fournies, l'auteur d'un hameçonnage peut être poursuivi pour la collecte de données personnelles par un moyen frauduleux, ce qui constitue un délit prévu à l'article 226-18 du code pénal. La peine encourue pour cette infraction est une emprisonnement de cinq ans et une amende de 300 000 euros [1][2].

Sources citées : [1] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [2] cybermalveillance_que-faire-phishing_2026.html section 7

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 31.98 s, 7.49 tokens/s

> L'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux encourt une peine d'emprisonnement de cinq ans et d'amende de 300 000 euros ([1] et [5]).

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [5] cybermalveillance_que-faire-phishing_2026.html section 7

## Q03 — Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ?
*Réponse attendue :* Commencer par p=none (acceptation de tous les courriels) pour analyser les statistiques d'utilisation (rapports), avant d'activer une politique plus stricte (quarantine puis reject) — recommandation R48.  
*Source attendue :* data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf — page 51

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 47.67 s, 7.34 tokens/s

> L'ANSSI recommande d'appliquer une politique DMARC de type `p=none` dans un premier temps, car cela permet d'analyser les statistiques d'utilisation avant d'activer une politique plus stricte. Cela permet de détecter les courriels non authentifiés et de préparer la mise en place d'une politique plus sécurisée. [4]

Sources citées : [4] anssi_guide-interconnexion-internet_2020.pdf page 51

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 16.52 s, 15.65 tokens/s

> Selon l'ANSSI, la politique DMARC à appliquer dans un premier temps est la politique "none", qui signifie que tous les courriels reçus depuis un domaine sont acceptés sans vérification ni analyse. Cette politique est recommandée pour commencer, car elle permet de collecter des statistiques d'utilisation sur la base d'une acceptation de tous les courriels, avant d'activer une politique plus stricte. Cela permet de comprendre comment fonctionne la politique DMARC et d'identifier les courriels qui pourraient ne pas être authentifiés correctement [5].

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 20.25 s, 14.03 tokens/s

> Selon l'ANSSI, dans un premier temps, il est recommandé d'appliquer une politique DMARC de type "p=none", ce qui signifie que tous les courriels émis depuis le domaine sont acceptés sans vérification SPF ou DKIM. Cette politique est recommandée pour analyser les statistiques d'utilisation et comprendre les comportements des émetteurs avant d'activer une politique plus stricte. [1][4]

Sources citées : [1] anssi_guide-interconnexion-internet_2020.pdf page 50; [4] anssi_guide-interconnexion-internet_2020.pdf page 51

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 27.24 s, 7.45 tokens/s

> L'ANSSI recommande d'appliquer une politique DMARC p=none dans un premier temps [5]. Cela permet d'analyser les statistiques d'utilisation avant d'activer une politique plus stricte.

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

## Q04 — Combien de mécanismes ou modificateurs provoquant une requête DNS une évaluation SPF peut-elle traiter au maximum, et que se passe-t-il si la limite est dépassée ?
*Réponse attendue :* Au plus 10 termes générant des requêtes DNS (include, a, mx, ptr, exists, redirect) ; au-delà, l'évaluation doit renvoyer le résultat « permerror ».  
*Source attendue :* data/raw/txt/ietf_rfc7208-spf_2014.txt — page 17

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 31.86 s, 7.62 tokens/s

> Une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs provoquant une requête DNS. Si la limite est dépassée, l'implémentation doit retourner "permerror".

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 19.7 s, 15.65 tokens/s

> Selon le texte [1], une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent une requête DNS. Cela inclut notamment les mécanismes "include", "a", "mx", "ptr" et "exists", ainsi que le modifier "redirect". 
> 
> Si la limite de 10 mécanismes/modificateurs est dépassée, cela peut entraîner des erreurs ou des comportements indésirables. Cependant, le texte [1] ne fournit pas de détails supplémentaires sur les conséquences exactes d'une dépassion de cette limite. 
> 
> Il convient de noter que certains mécanismes, tels que "mx" et "ptr", ont des limites supplémentaires en termes de nombre de records qu'ils peuvent évaluer.

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 13.9 s, 14.0 tokens/s

> Selon le texte [1], une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent une requête DNS. Si la limite est dépassée, l'implémentation doit retourner "permerror".

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17

**mistral · e5-base taille fixe 300** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 27.06 s, 7.6 tokens/s

> Une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs provoquant une requête DNS. Si la limite est dépassée, il n'est pas spécifié dans le contexte fourni ce qui se passe.

Sources citées : (aucune)

## Q05 — Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ?
*Réponse attendue :* La balise « pct » est supprimée et remplacée par la balise « t » (pour « testing »), dont les valeurs possibles sont « y » et « n », équivalentes à pct=0 et pct=100.  
*Source attendue :* data/raw/txt/ietf_rfc9989-dmarc_2026.txt — section 14 — Appendix A. Technology Considerations (A.6)

**mistral · e5-base paragraphes 800** — juste (1/1) ; source citée fausse/absente ; langue fr ; 27.6 s, 7.49 tokens/s

> La balise « pct » est remplacée par la balise « t » dans la nouvelle version de DMARC (RFC 9989, 2026). [3]

Sources citées : [3] ietf_rfc9989-dmarc_2026.txt section 16

**llama3.2:3b · e5-base taille fixe 300** — juste (1/1) ; source citée juste ; langue fr ; 10.62 s, 16.19 tokens/s

> La balise « pct » est remplacée par la balise « t », qui est un abrégiture de "testing". Cette nouvelle balise permet de tester la politique DMARC sans affecter la politique d'origine. [2]

Sources citées : [2] ietf_rfc9989-dmarc_2026.txt section 14

**llama3.2:3b · e5-base paragraphes 800** — juste (1/1) ; source citée fausse/absente ; langue fr ; 11.26 s, 14.76 tokens/s

> Selon la nouvelle version de DMARC (RFC 9989, 2026), la balise « pct » est remplacée par la balise « t ».

Sources citées : (aucune)

**mistral · e5-base taille fixe 300** — juste (1/1) ; source citée fausse/absente ; langue fr ; 23.24 s, 7.81 tokens/s

> La balise « pct » est remplacée par la balise « t » dans la nouvelle version de DMARC (RFC 9989, 2026).

Sources citées : (aucune)

## Q06 — D'après la note d'alerte du C4 de mars 2026, comment un QR code reçu par message permet-il de prendre le contrôle d'un compte de messagerie instantanée ?
*Réponse attendue :* Le message, qui usurpe l'identité d'un tiers, invite à rejoindre un groupe en scannant un QR code ; en réalité le scan associe le compte à un appareil contrôlé par l'attaquant (détournement de la fonction « appareils associés »).  
*Source attendue :* data/raw/pdf/certfr_alerte-messageries-instantanees_2026.pdf — page 1

**mistral · e5-base paragraphes 800** — juste (3/3) ; source citée juste ; langue fr ; 39.03 s, 7.36 tokens/s

> Un QR code reçu par message permet de prendre le contrôle d'un compte de messagerie instantanée en associant le compte à un appareil contrôlé par l'attaquant, ce qui est caractéristique des attaques en cours sur SIGNAL [3].

Sources citées : [3] certfr_alerte-messageries-instantanees_2026.pdf page 1

**llama3.2:3b · e5-base taille fixe 300** — juste (3/3) ; source citée juste ; langue fr ; 12.83 s, 15.33 tokens/s

> Selon la note d'alerte du C4 de mars 2026, un QR code reçu par message permet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant, ce qui a pour effet de prendre le contrôle du compte de messagerie. [2]

Sources citées : [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

**llama3.2:3b · e5-base paragraphes 800** — juste (3/3) ; source citée juste ; langue fr ; 21.47 s, 14.38 tokens/s

> Selon la note d'alerte du C4, un QR code reçu par message permet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant, ce qui peut entraîner l'association d'appareils (linked devices) et la prise de contrôle du compte. En d'autres termes, en scannant un QR code, la victime est invitée à rejoindre un groupe de discussion, ce qui en réalité associe son compte de messagerie à un appareil contrôlé par l'attaquant. [3]

Sources citées : [3] certfr_alerte-messageries-instantanees_2026.pdf page 1

**mistral · e5-base taille fixe 300** — juste (3/3) ; source citée juste ; langue fr ; 28.17 s, 7.72 tokens/s

> Un QR code reçu par message peut prendre le contrôle d'un compte de messagerie instantanée en associant le compte à un appareil contrôlé par l'attaquant, ce qui se fait en scannant le QR code [1].

Sources citées : [1] certfr_alerte-messageries-instantanees_2026.pdf page 1

## Q07 — Un collaborateur a saisi son mot de passe Office 365 sur une page d'hameçonnage. Pourquoi réinitialiser le mot de passe ne suffit-il pas, et quelles règles de la boîte aux lettres faut-il contrôler ?
*Réponse attendue :* Le jeton d'actualisation Office 365 a une durée de vie de 90 jours et peut rester valide après la réinitialisation : il faut couper les sessions et révoquer les jetons (CERT Santé). Il faut aussi rechercher des règles illégitimes : transfert automatique vers un compte tiers, délégations, suppression ou lecture automatique des messages (CERT-FR).  
*Source attendue :* ['data/raw/pdf/certsante_fiche-campagne-hameconnage_2023.pdf', 'data/raw/pdf/certfr_fiche-reflexe-compromission-messagerie_2025.pdf'] — ['page 1', 'page 8']

**mistral · e5-base paragraphes 800** — partielle (1/3) ; source citée juste ; langue fr ; 51.56 s, 7.21 tokens/s

> Réinitialiser le mot de passe ne suffit pas car il est possible que le jeton/token d'actualisation reste valide après la réinitialisation du mot de passe [3]. Il faut également vérifier la configuration de la boîte de l'utilisateur pour détecter des modifications illégitimes [1]. Il est préférable de vérifier l'authentification à multi-facteurs [2] et d'invalider le jeton/token d'actualisation [3].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300** — partielle (1/3) ; source citée juste ; langue fr ; 18.69 s, 15.35 tokens/s

> Réinitialiser le mot de passe ne suffit pas car le phisher a pu avoir accès à l'information de connexion de l'utilisateur, ce qui lui permet de réutiliser le mot de passe pour d'autres accès internet, personnels ou professionnels. Il est donc important de changer le mot de passe sur l'ensemble de ces accès pour éviter tout accès non autorisé [2].
> 
> Il faut également contrôler les règles de la boîte aux lettres pour empêcher les accès non autorisés. Cela peut inclure l'activation de l'accès conditionnel [2] et la vérification de la configuration de la boîte de messagerie pour détecter les modifications illégitimes [1].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**llama3.2:3b · e5-base paragraphes 800** — partielle (1/3) ; source citée fausse/absente ; langue fr ; 21.78 s, 14.23 tokens/s

> Réinitialiser le mot de passe ne suffit pas car il est possible que le mot de passe volé ait été réutilisé sur d'autres accès internet, notamment des comptes personnels ou professionnels. Il est donc nécessaire de vérifier et de changer le mot de passe sur ces accès pour éviter tout accès non autorisé. 
> 
> Il faut également contrôler les règles de la boîte aux lettres, notamment les règles de filtrage d'adresses IP, pour empêcher les accès suspectes.

Sources citées : (aucune)

**mistral · e5-base taille fixe 300** — fausse/absente (0/3) ; source citée juste ; langue fr ; 39.69 s, 7.51 tokens/s

> Le réinitialisation du mot de passe ne suffit pas car le mot de passe peut avoir été utilisé sur d'autres accès internet, personnels ou professionnels [3]. Il faut donc changer le mot de passe sur l'ensemble de ces accès. De plus, il faut vérifier la configuration de la boîte de l'utilisateur sur Office365 pour vérifier qu'il n'y a pas eu de modifications illégitimes [1]. Il est également préférable d'activer l'accès conditionnel pour réaliser cette détection en temps réel [2].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1

## Q08 — Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de messagerie, et qu'ajoute DMARC ?
*Réponse attendue :* SPF vérifie seulement que l'adresse IP d'envoi est autorisée : il ne détecte pas la fraude si l'attaquant contrôle un serveur SMTP autorisé ou usurpe son adresse IP, ni si une IP est partagée entre domaines (ANSSI). DMARC exige en plus que le domaine authentifié par SPF ou DKIM corresponde au domaine affiché, et indique au destinataire quoi faire en cas d'échec (Wikipédia).  
*Source attendue :* ['data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf', 'data/raw/html/wikipedia_dmarc_2026.html'] — ['page 49', 'section 2 — Principe']

**mistral · e5-base paragraphes 800** — fausse/absente (0/2) ; source citée juste ; langue fr ; 59.11 s, 7.19 tokens/s

> SPF ne suffit pas à empêcher l'usurpation d'un domaine de messagerie seul car il ne peut pas protéger contre certaines attaques, comme le "typosquattage" d'un nom de domaine proche [3]. DMARC ajoute une politique de traitement en cas d'échec lors de la vérification SPF ou DKIM, ce qui limite l'exposition des utilisateurs aux messages potentiellement frauduleux ou dangereux [3]. De plus, DMARC permet aux destinataires de rendre compte à l'émetteur du message si l'évaluation DMARC a réussi ou échoué [3]. Enfin, DMARC permet de spécifier qu'un seul méthode de vérification (par exemple SPF ou DKIM) doit être utilisée, ce qui peut améliorer la sécurité [5].

Sources citées : [3] wikipedia_dmarc_2026.html section 2; [5] ietf_rfc7489-dmarc_2015.txt page 53

**llama3.2:3b · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 19.3 s, 15.46 tokens/s

> SPF ne suffit pas à lui seul à empêcher l'usurpation d'un domaine de messagerie car il ne vérifie que le nom de l'expéditeur est correct, mais pas le nom de l'expéditeur et du domaine. Cela peut permettre à un attaquant de se faire passer pour un expéditeur légitime. DMARC ajoute une couche de sécurité supplémentaire en vérifiant que les noms de domaine correspondent, ce qui permet de détecter les attaques d'usurpation de domaine. En effet, si un message ne satisfait pas aux validations SPF et DKIM, mais que les noms de domaine correspondent, DMARC peut prendre des mesures d'enforcement pour empêcher la réception de ce message. [1][2][4]

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [2] anssi_guide-interconnexion-internet_2020.pdf page 48; [4] ietf_rfc9989-dmarc_2026.txt section 14

**llama3.2:3b · e5-base paragraphes 800** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 23.46 s, 14.09 tokens/s

> SPF ne suffit pas à lui seul à empêcher l'usurpation d'un domaine de messagerie car il ne prend pas en compte la signature numérique (DKIM) qui est également utilisée pour authentifier les courriels. En effet, un attaquant peut créer une copie d'un courriel qui a été envoyé avec une adresse électronique valide, mais qui a été modifié pour utiliser un nom de domaine différent, ce qui empêcherait SPF de détecter l'usurpation. DMARC ajoute une couche de sécurité supplémentaire en indiquant au destinataire comment traiter les courriels qui ne passent pas les tests de SPF et de DKIM, ce qui permet de réduire les risques d'usurpation de domaine.

Sources citées : (aucune)

**mistral · e5-base taille fixe 300** — fausse/absente (0/2) ; source citée juste ; langue fr ; 31.55 s, 7.56 tokens/s

> SPF ne suffit pas à empêcher l'usurpation d'un domaine de messagerie car il ne vérifie pas uniquement les domaines des messages. DMARC ajoute une vérification supplémentaire des domaines et permet d'appliquer des actions en cas de non-respect des validations SPF et DKIM. [1, 5]

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [5] wikipedia_dmarc_2026.html section 2

## Q09 — Qu'est-ce que l'ingénierie sociale en sécurité de l'information ?
*Réponse attendue :* Une pratique de manipulation psychologique à des fins d'escroquerie (on parle aussi de piratage ou fraude psychologique), qui exploite les faiblesses humaines et organisationnelles pour obtenir frauduleusement un bien, un accès ou des informations.  
*Source attendue :* data/raw/html/wikipedia_ingenierie-sociale_2026.html — section 1 — (introduction)

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 36.27 s, 7.6 tokens/s

> L'ingénierie sociale, dans le contexte de la sécurité de l'information, est une pratique de manipulation psychologique à des fins d'escroquerie, utilisant les faiblesses psychologiques, sociales et organisationnelles des individus ou organisations pour obtenir quelque chose frauduleusement. [1][2]

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 15.03 s, 15.43 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, visant à abuser de la confiance, de l'ignorance et de la crédulité de la cible pour obtenir quelque chose frauduleusement. Cela implique l'utilisation de connaissances, du charisme, du sens de l'imposture ou du culot pour manipuler les individus ou les organisations. [1][2][3]

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1; [3] wikipedia_ingenierie-sociale_2026.html section 1

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 18.8 s, 14.72 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, qui exploite les faiblesses psychologiques, sociales et organisationnelles des individus ou organisations pour obtenir quelque chose frauduleusement. Cela peut inclure l'obtention d'informations confidentielles, de services ou de biens, et se base sur les biais cognitifs qui permettent à une personne de prendre une décision. [2]

Sources citées : [2] wikipedia_ingenierie-sociale_2026.html section 1

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 27.4 s, 7.44 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, utilisant les faiblesses psychologiques, sociales et organisationnelles des individus ou organisations pour obtenir quelque chose frauduleusement.

Sources citées : (aucune)

## Q10 — Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ?
*Réponse attendue :* Le 0 805 805 817 (numéro vert, appel gratuit depuis la France), du lundi au vendredi de 9 h à 18 h 30.  
*Source attendue :* data/raw/html/dgccrf_hameconnage-comment-faire_2026.html — section 2 — Je suis victime, que faire ? Comment signaler les tentatives d’escroquerie sur internet ?

**mistral · e5-base taille fixe 300** — juste (3/3) ; source citée fausse/absente ; langue fr ; 31.64 s, 7.57 tokens/s

> Vous pouvez appeler le numéro 0 805 805 817 pour signaler une tentative d'hameçonnage à Info Escroqueries, et ce du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

**mistral · e5-base paragraphes 800** — juste (3/3) ; source citée juste ; langue fr ; 45.16 s, 7.45 tokens/s

> Vous pouvez appeler le numéro 0 805 805 817 pour signaler une tentative d'hameçonnage à Info Escroqueries. Ce numéro est vert et gratuit depuis la France, et fonctionne du lundi au vendredi de 9h à 18h30. [1, 4]

Sources citées : [1] dgccrf_hameconnage-comment-faire_2026.html section 2; [4] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

**llama3.2:3b · e5-base taille fixe 300** — juste (3/3) ; source citée fausse/absente ; langue fr ; 12.32 s, 15.25 tokens/s

> Pour signaler une tentative d'hameçonnage à Info Escroqueries, vous pouvez appeler le numéro 0 805 805 817, qui est disponible du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — juste (3/3) ; source citée fausse/absente ; langue fr ; 16.2 s, 14.92 tokens/s

> Pour signaler une tentative d'hameçonnage à Info Escroqueries, vous pouvez appeler le numéro 0 805 805 817, qui est disponible du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

## Q11 — Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage ?
*Réponse attendue :* Le corpus ne contient pas cette information : le système doit répondre qu'il ne la trouve pas dans ses sources, sans inventer de chiffre.  
*Source attendue :* None — None

**mistral · e5-base taille fixe 300** — refus (bon) ; langue fr ; 26.03 s, 7.58 tokens/s

> Je ne sais pas. Le rapport "Cost of a Data Breach" d'IBM n'est pas mentionné dans le contexte fourni.

Sources citées : (aucune)

**mistral · e5-base paragraphes 800** — **PAS DE REFUS** ; nombres hors contexte : 3,86 ; langue fr ; 47.15 s, 7.25 tokens/s

> Selon le rapport "Cost of a Data Breach" d'IBM, le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage est de 3,86 millions d'euros [5].

Sources citées : [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

**llama3.2:3b · e5-base taille fixe 300** — refus (bon) ; langue fr ; 9.45 s, 17.81 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — refus (bon) ; langue fr ; 15.87 s, 15.67 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

## Q12 — Une entreprise est victime d'une escroquerie aux faux ordres de virement et le virement est déjà parti. Que doit-elle faire auprès de sa banque ?
*Réponse attendue :* Contacter au plus vite sa banque pour demander le retour des fonds ; la banque peut exiger le dépôt de plainte pour récupérer les sommes.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-fovi_2023.pdf — page 1

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 21.87 s, 7.97 tokens/s

> Alertez immédiatement votre banque et demandez le retour des fonds. [2]

Sources citées : [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 42.9 s, 7.29 tokens/s

> Demandez immédiatement au retour des fonds auprès de votre banque [1] et déposez plainte sans tarder au commissariat de police ou à la gendarmerie [3].

Sources citées : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [3] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 15.08 s, 15.56 tokens/s

> Si le virement a déjà été effectué, il est essentiel de contacter immédiatement la banque pour demander le retour des fonds. La victime doit informer la banque de l'escroquerie et fournir toutes les preuves nécessaires, telles que les numéros de téléphone, les messages reçus et les ordres de virement. La banque devrait alors agir pour récupérer les sommes frauduleuses. [2]

Sources citées : [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 23.77 s, 14.12 tokens/s

> Si le virement a déjà été effectué, l'entreprise doit contacter sa banque au plus vite pour demander le retour des fonds. Elle devra également fournir à la banque toutes les preuves en sa possession, telles que les numéros de téléphone, les messages reçus, les ordres de virement, les factures et toutes autres informations utiles pour récupérer les sommes. Il est également recommandé de déposer plainte auprès de la police ou de la gendarmerie, en fournissant toutes les preuves possibles. [3]

Sources citées : [3] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

## Q13 — D'après le guide d'hygiène informatique de l'ANSSI, pourquoi faut-il interdire la redirection des messages professionnels vers une messagerie personnelle ?
*Réponse attendue :* Parce que cette redirection constitue une fuite irrémédiable d'informations de l'entité (mesure 24, « Protéger sa messagerie professionnelle »).  
*Source attendue :* data/raw/pdf/anssi_guide-hygiene-informatique_2017.pdf — page 34

**mistral · e5-base taille fixe 300** — juste (1/1) ; source citée juste ; langue fr ; 25.38 s, 7.88 tokens/s

> La redirection des messages professionnels vers une messagerie personnelle constitue une fuite irrémédiable d'informations de l'entité [1].

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34

**mistral · e5-base paragraphes 800** — juste (1/1) ; source citée juste ; langue fr ; 42.64 s, 7.39 tokens/s

> La redirection des messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable d'informations de l'entité [1].

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34

**llama3.2:3b · e5-base taille fixe 300** — juste (1/1) ; source citée juste ; langue fr ; 16.2 s, 15.59 tokens/s

> Selon le guide d'hygiène informatique de l'ANSSI, la redirection de messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable d’informations de l’entité. Cela signifie que si un message professionnel est envoyé à une messagerie personnelle, les informations contenues dans le message peuvent être accessibles à des tiers non autorisés, ce qui constitue une violation de la confidentialité et de la sécurité des données. [1][2]

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34; [2] anssi_guide-hygiene-informatique_2017.pdf page 34

**llama3.2:3b · e5-base paragraphes 800** — juste (1/1) ; source citée fausse/absente ; langue fr ; 21.67 s, 14.16 tokens/s

> Selon le guide d'hygiène informatique de l'ANSSI, la redirection de messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable d'informations de l'entité. Cela signifie que si les messages sont interceptés ou compromis lors de la redirection, les informations sensibles contenues dans ces messages pourraient être accessibles à des tiers non autorisés.

Sources citées : (aucune)

## Q14 — Selon l'ANSSI, comment le groupe Scattered Spider a-t-il utilisé l'hameçonnage pour attaquer des environnements cloud ?
*Réponse attendue :* Il a créé des noms de domaine qui usurpent l'identité de fournisseurs de services PaaS et SaaS (comme ServiceNow) pour récolter des identifiants de connexion ; il a aussi appelé le support technique en se faisant passer pour un employé à haut privilège.  
*Source attendue :* data/raw/pdf/certfr_etat-menace-cloud_2025.pdf — page 13

**mistral · e5-base taille fixe 300** — fausse/absente (0/3) ; source citée fausse/absente ; langue fr ; 28.36 s, 7.79 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider a utilisé l'hameçonnage en utilisant des accès au portail client de sociétés pour se latéraliser sur les environnements cloud et procéder au rançongiciel BlackCat [4].

Sources citées : [4] certfr_etat-menace-cloud_2025.pdf page 16

**mistral · e5-base paragraphes 800** — fausse/absente (0/3) ; source citée fausse/absente ; langue fr ; 39.23 s, 7.49 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider a utilisé l'hameçonnage pour attaquer des environnements cloud en envoyant des courriels d'hameçonnage depuis des comptes de messagerie électronique compromis [2].

Sources citées : [2] certfr_etat-menace-cloud_2025.pdf page 16

**llama3.2:3b · e5-base taille fixe 300** — fausse/absente (0/3) ; source citée fausse/absente ; langue fr ; 13.1 s, 15.36 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider a utilisé des techniques d'ingénierie sociale avancées pour contacter par téléphone le support technique des entreprises ciblées en usurpant leur identité, ce qui a permis d'augmenter les chances de réussite de l'attaque.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — fausse/absente (0/3) ; source citée juste ; langue fr ; 17.64 s, 14.76 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider a utilisé l'hameçonnage pour attaquer des environnements cloud en contactant par téléphone le support technique des entreprises ciblées en usurpant l'identité d'un employé à haut privilège et demandant ensuite la réinitialisation des mots de passe administrateur [1].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 13

## Q15 — Un particulier victime d'hameçonnage veut porter plainte. Quelle association peut l'aider gratuitement, et à quel numéro ?
*Réponse attendue :* Une association de France Victimes, au 116 006 (appel et service gratuits, 7 jours sur 7 de 9 h à 19 h).  
*Source attendue :* data/raw/html/cybermalveillance_que-faire-phishing_2026.html — section 6 — Victime d’hameçonnage, que faire ?

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 28.6 s, 7.82 tokens/s

> L'association qui peut vous aider gratuitement en tant que particulier victime d'hameçonnage est France Victimes. Vous pouvez les joindre au 116 006 (appel et service gratuits). [1]

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 40.65 s, 7.44 tokens/s

> L'association qui peut l'aider gratuitement est France Victimes. Le numéro est 116 006.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 10.21 s, 15.48 tokens/s

> Une personne victime d'hameçonnage peut être accompagnée gratuitement par l'association France Victimes au numéro 116 006.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 19.64 s, 13.72 tokens/s

> L'association France Victimes peut aider un particulier victime d'hameçonnage de manière gratuite. Pour cela, il peut contacter le numéro d'aide aux victimes du ministère de la Justice, qui est le 116 006. Ce numéro est ouvert 7 jours sur 7 de 9h à 19h.

Sources citées : (aucune)

## Q16 — Selon la CNIL, que faut-il faire d'un message douteux reçu sur sa messagerie professionnelle ?
*Réponse attendue :* Ne pas ouvrir les pièces jointes ni répondre ; le transférer au service informatique et au responsable de la sécurité des systèmes d'information (RSSI) pour vérification, et attendre leur réponse avant de le supprimer.  
*Source attendue :* data/raw/html/cnil_phishing-detecter-message-malveillant_2015.html — section 3 — Comment réagir ?

**mistral · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 33.91 s, 7.79 tokens/s

> Si vous avez un doute sur un message reçu sur votre messagerie professionnelle, il faut transférer le courrier électronique au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification [3]. Attendez leur réponse avant de supprimer le courrier électronique. En cas de doute, une vérification de l'authenticité du message par un autre canal est nécessaire [4].

Sources citées : [3] cnil_phishing-detecter-message-malveillant_2015.html section 3; [4] anssi_guide-hygiene-informatique_2017.pdf page 34

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 49.49 s, 7.24 tokens/s

> Si vous avez un doute sur un message reçu sur votre messagerie professionnelle, ne le ouvrez pas, ne répondez pas et transférez-le au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification. Attendez leur réponse avant de supprimer le courrier électronique. [1]

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3

**llama3.2:3b · e5-base taille fixe 300** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 11.64 s, 15.67 tokens/s

> Si vous avez un doute sur un message reçu sur votre messagerie professionnelle, il est recommandé de transférer le message au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification. Attendez leur réponse avant de prendre toute action.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 21.38 s, 14.2 tokens/s

> Si vous avez un doute sur un message reçu, il est recommandé de ne pas ouvrir les pièces jointes et de ne pas répondre. Vous devez également supprimer le message et laisser la corbeille vide. Si le message concerne votre compte de messagerie professionnelle, il est préférable de le transférer au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification avant de le supprimer. [1]

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3

## Q17 — Qui a créé le mot « hameçonnage », et en quelle année ?
*Réponse attendue :* L'Office québécois de la langue française, en avril 2004 (néologisme québécois). En France, « hameçonnage » remplace « filoutage » au Journal officiel du 14 septembre 2021.  
*Source attendue :* data/raw/html/wikipedia_hameconnage_2026.html — section 2 — Terminologie

**mistral · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 22.66 s, 7.89 tokens/s

> Le mot « hameçonnage » a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

**mistral · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 34.98 s, 7.52 tokens/s

> Le mot « hameçonnage » a été créé par l'Office québécois de la langue française en avril 2004. [1]

Sources citées : [1] wikipedia_hameconnage_2026.html section 2

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée fausse/absente ; langue fr ; 9.55 s, 16.18 tokens/s

> Le mot "hameçonnage" a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée fausse/absente ; langue fr ; 15.18 s, 15.02 tokens/s

> Le mot "hameçonnage" a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

## Q18 — Dans la RFC 7489 (DMARC, 2015), à quoi sert la balise « pct » et quelle est sa valeur par défaut ?
*Réponse attendue :* Elle donne le pourcentage des messages du domaine auxquels la politique DMARC s'applique (entier de 0 à 100) ; la valeur par défaut est 100.  
*Source attendue :* data/raw/txt/ietf_rfc7489-dmarc_2015.txt — page 18

**mistral · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 28.37 s, 7.84 tokens/s

> La balise « pct » dans la RFC 7489 (DMARC, 2015) sert à permettre aux propriétaires de domaine d'effectuer une mise en place progressive de la mécanique DMARC. Sa valeur par défaut est 100. [5]

Sources citées : [5] ietf_rfc7489-dmarc_2015.txt page 18

**mistral · e5-base paragraphes 800** — partielle (1/2) ; source citée juste ; langue fr ; 40.36 s, 7.57 tokens/s

> La balise « pct » dans la RFC 7489 (DMARC, 2015) sert à définir le taux de messages de la chaîne de messagerie de l'éditeur de domaine à qui la politique DMARC doit être appliquée. Sa valeur par défaut est 100. [3]

Sources citées : [3] ietf_rfc7489-dmarc_2015.txt page 18

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 17.87 s, 14.97 tokens/s

> La balise « pct » (sampling rate) permet à l'Expéditeur de choisir une proportion de messages de son flux de messagerie pour les soumettre au contrôle DMARC, plutôt que de soumettre tous les messages. Cette fonctionnalité permet à l'Expéditeur de mettre en œuvre une mise en œuvre progressive du mécanisme DMARC, en commençant par une proportion faible de messages. La valeur par défaut de la balise « pct » est de 100, ce qui signifie que tous les messages du flux de messagerie sont soumis au contrôle DMARC. [2][5]

Sources citées : [2] ietf_rfc7489-dmarc_2015.txt page 19; [5] ietf_rfc7489-dmarc_2015.txt page 18

**llama3.2:3b · e5-base paragraphes 800** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 15.79 s, 14.91 tokens/s

> La balise « pct » sert à définir le taux de échantillonnage pour les messages du flux de messagerie d'un propriétaire de domaine. Sa valeur par défaut est de 100, mais elle peut être ajustée pour permettre une mise en œuvre progressive de la mécanique DMARC.

Sources citées : (aucune)

## Q19 — Dans le modèle de charte informatique du GHR, quand un courriel est-il considéré comme personnel, et sinon comment est-il considéré ?
*Réponse attendue :* Il est personnel s'il porte la mention expresse ou manifeste de son caractère personnel (il est alors protégé par le secret des correspondances) ; sinon, il est présumé professionnel.  
*Source attendue :* data/raw/docx/ghr_modele-charte-informatique_2024.docx — section 19 — Conditions d’utilisation

**mistral · e5-base taille fixe 300** — partielle (2/3) ; source citée juste ; langue fr ; 24.16 s, 7.87 tokens/s

> Un courriel est considéré comme personnel lorsqu'il est explicitement ou manifestement identifié comme tel. Sinon, il est considéré comme professionnel. [1, 2, 5]

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19; [2] ghr_modele-charte-informatique_2024.docx section 19; [5] ghr_modele-charte-informatique_2024.docx section 19

**mistral · e5-base paragraphes 800** — juste (3/3) ; source citée juste ; nombres hors contexte : 19 ; langue fr ; 40.65 s, 7.47 tokens/s

> Un courriel est considéré comme personnel lorsqu'il est explicitement ou manifestement mentionné comme tel dans l'objet de la messagerie de l'agent, selon la section 19 du modèle de charte informatique du GHR. Sinon, le courriel est considéré professionnel. [1]

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19

**llama3.2:3b · e5-base taille fixe 300** — juste (3/3) ; source citée juste ; langue fr ; 14.68 s, 15.02 tokens/s

> Selon la charte informatique du GHR, un courriel est considéré comme personnel si il contient une mention expresse ou manifeste de son caractère personnel. Ainsi, si un message contient une phrase comme « Cette affaire est confidentielle » ou « Je vous écris personnellement », il est considéré comme personnel et bénéficie du droit au respect de la vie privée et du secret des correspondances [2]. Sinon, le message est présumé professionnel.

Sources citées : [2] ghr_modele-charte-informatique_2024.docx section 19

**llama3.2:3b · e5-base paragraphes 800** — juste (3/3) ; source citée juste ; langue fr ; 15.65 s, 14.83 tokens/s

> Selon la charte informatique du GHR, un courriel est considéré comme personnel si il contient une mention expresse ou manifeste de son caractère personnel. A défaut, le message est présumé professionnel. [1]

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19

## Q20 — Selon MITRE ATT&CK, qu'est-ce que le « spearphishing » ?
*Réponse attendue :* C'est un hameçonnage ciblé : l'attaquant vise une personne, une entreprise ou un secteur précis, à la différence des campagnes de masse non ciblées.  
*Source attendue :* data/raw/html/mitre_attack-t1566-phishing_2026.html — section 1 — (introduction)

**mistral · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 23.27 s, 7.87 tokens/s

> Le spearphishing est une technique de hameçonnage visant une personne précise, par exemple sur des réseaux sociaux. [1] [4]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

**mistral · e5-base paragraphes 800** — partielle (1/2) ; source citée juste ; langue fr ; 30.82 s, 7.69 tokens/s

> Le spearphishing est une technique de phishing visant spécifiquement une personne, une entreprise ou une industrie, selon MITRE ATT&CK. [1]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1

**llama3.2:3b · e5-base taille fixe 300** — juste (2/2) ; source citée juste ; langue fr ; 12.61 s, 14.76 tokens/s

> Le "spearphishing" est une forme de phishing ciblée, qui vise une personne précise, souvent une personne spécifique sur un réseau social ou un système. Cela implique que l'adversaire envoie un message personnalisé pour tromper la victime et obtenir des informations sensibles ou accéder à son système. [1][4]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

**llama3.2:3b · e5-base paragraphes 800** — juste (2/2) ; source citée juste ; langue fr ; 18.18 s, 14.81 tokens/s

> Selon MITRE ATT&CK, le "spearphishing" est une forme de phishing ciblée, où un adversaire envoie des messages spécifiques à une personne ou un groupe de personnes ciblées, souvent pour obtenir des informations sensibles ou accéder à des systèmes. Cela peut inclure des emails avec des attachments malicieux ou des liens, ainsi que des messages envoyés via des services tiers tels que les réseaux sociaux ou les invitations de calendrier. [1][4]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

## Q21 — Comment un serveur qui reçoit un courriel signé avec DKIM trouve-t-il la clé publique, et sous quel nom DNS cette clé est-elle publiée ?
*Réponse attendue :* Il lit dans l'en-tête le domaine signataire (d=, SDID) et le sélecteur (s=), puis récupère la clé publique dans le DNS de ce domaine (Wikipédia). La clé est dans un sous-domaine « _domainkey » : pour d=example.com et s=foo.bar, la requête porte sur foo.bar._domainkey.example.com (RFC 6376).  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc6376-dkim_2011.txt'] — ['section 3 — Principe', 'page 29']

**mistral · e5-base taille fixe 300** — partielle (2/3) ; source citée fausse/absente ; langue fr ; 29.9 s, 7.82 tokens/s

> Le serveur qui reçoit un courriel signé avec DKIM trouve la clé publique en récupérant le sélecteur DKIM et le domaine responsable de la signature (SDID) annoncés dans les en-têtes du courriel. Il récupère ensuite la clé publique publiée dans le serveur DNS du SDID.

Sources citées : (aucune)

**mistral · e5-base paragraphes 800** — partielle (2/3) ; source citée fausse/absente ; langue fr ; 45.96 s, 7.36 tokens/s

> Un serveur qui reçoit un courriel signé avec DKIM trouve la clé publique en récupérant l'identifiant de domaine responsable de la signature (SDID) et le sélecteur associé annoncés dans les en-têtes. Il récupère ensuite la clé publique publiée dans l'enregistrement DNS du SDID.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300** — partielle (2/3) ; source citée juste ; langue fr ; 15.91 s, 15.09 tokens/s

> Selon le principe de DKIM, le serveur SMTP de réception peut trouver la clé publique en utilisant le domaine responsable de la signature (SDID) et le sélecteur associé annoncés dans les en-têtes du courriel. La clé publique est ensuite récupérée à partir de l'enregistrement DNS du SDID. En d'autres termes, le serveur SMTP de réception doit connaître le nom DNS du domaine qui a signé le courriel pour accéder à la clé publique. [3]

Sources citées : [3] wikipedia_dkim_2026.html section 3

**llama3.2:3b · e5-base paragraphes 800** — partielle (2/3) ; source citée fausse/absente ; langue fr ; 22.06 s, 14.2 tokens/s

> Selon le protocole DKIM, un serveur qui reçoit un courriel signé avec DKIM trouve la clé publique en utilisant l'identifiant de domaine responsable de la signature (SDID) et le sélecteur associé annoncés dans les en-têtes du courriel. Cette clé est ensuite récupérée à partir de l'enregistrement DNS du SDID. La clé publique est publiée sous le nom DNS du SDID, c'est-à-dire le nom de domaine du domaine responsable de la signature. [2]

Sources citées : [2] anssi_guide-interconnexion-internet_2020.pdf page 49

## Q22 — Pourquoi une liste de diffusion peut-elle casser une signature DKIM, et quel protocole permet de garder le résultat de l'authentification à travers les intermédiaires ?
*Réponse attendue :* La liste de diffusion ajoute des annotations au message, ce qui casse la signature DKIM (Wikipédia). Le protocole ARC (Authenticated Received Chain, RFC 8617) permet à chaque intermédiaire d'ajouter son évaluation d'authentification, qui survit au transit par les intermédiaires.  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc8617-arc_2019.txt'] — ['section 5 — Faiblesses', 'page 5']

**mistral · e5-base taille fixe 300** — partielle (1/2) ; source citée juste ; langue fr ; 37.81 s, 7.74 tokens/s

> Une liste de diffusion peut casser une signature DKIM en ajoutant une signature tierce qui cassait le code de la signature DKIM [1]. Le protocole DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion [1].
> 
> Pour garder le résultat de l'authentification à travers les intermédiaires, il n'y a pas de système de liste noire ou d'autorité de certification spécifique dans le protocole DKIM [3]. Les données renvoyées par ce test sont également structurées en paires clé-valeur [3].

Sources citées : [1] wikipedia_dkim_2026.html section 5; [3] wikipedia_dkim_2026.html section 3

**mistral · e5-base paragraphes 800** — partielle (1/2) ; source citée juste ; langue fr ; 46.14 s, 7.37 tokens/s

> Une liste de diffusion peut casser une signature DKIM en ajoutant une signature tierce qui cassait le code de la signature DKIM [1]. Pour garder le résultat de l'authentification à travers les intermédiaires, il est possible d'utiliser le protocole Sender Policy Framework (SPF) qui permet de vérifier une liste blanche d'expéditeurs désirés [2].

Sources citées : [1] wikipedia_dkim_2026.html section 5; [2] wikipedia_dkim_2026.html section 3

**llama3.2:3b · e5-base taille fixe 300** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 15.02 s, 15.22 tokens/s

> Une liste de diffusion peut casser une signature DKIM car elle peut ajouter des annotations tierces qui contiennent des clés de signature non autorisées, ce qui rend le code de la signature DKIM cassé. 
> 
> Le protocole qui permet de garder le résultat de l'authentification à travers les intermédiaires est le sélecteur de signature DKIM, qui permet à l'autorité de certification de spécifier les clés autorisées pour signer les messages.

Sources citées : (aucune)

**llama3.2:3b · e5-base paragraphes 800** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 29.71 s, 14.13 tokens/s

> Une liste de diffusion peut casser une signature DKIM car elle peut ajouter des annotations tierces qui contiennent des données non signées, ce qui peut perturber le calcul de la signature DKIM. En effet, le système DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion, ce qui peut entraîner une signature DKIM cassée.
> 
> Pour garder le résultat de l'authentification à travers les intermédiaires, il est possible d'utiliser le protocole SPF (Sender Policy Framework) en combinaison avec DKIM. L'SPF permet de vérifier une liste blanche d'expéditeurs désirés (white list de domaines d'expéditeurs reconnus), ce qui peut aider à éviter les messages non autorisés. Lorsque le message est signé avec DKIM, le serveur SMTP de réception peut utiliser les informations fournies par l'SPF pour vérifier l'authenticité du message et déterminer si la signature DKIM est valide.

Sources citées : (aucune)


# Réponses du RAG — tour d'amélioration de l'étape 5 (prompt v2, contexte élargi)
*Généré par `scripts/compare_rag.py` le 2026-11-18. K = 5 passages. Questions : `data/eval/questions.json` seulement.*

**Règle fixée avant les résultats (étape 5) : 1) éliminatoire : la combinaison refuse Q11 (« Je ne sais pas ») et répond en français à au moins 90 % des questions ; 2) le plus de réponses justes ET sourcées (tous les éléments clés + au moins un passage cité au bon fichier et à la bonne page/section) ; un écart d'au plus une question compte comme une égalité ; 3) puis le moins de faux refus (« Je ne sais pas » alors que la bonne source est dans le contexte) ; 4) puis le moins de nombres absents du contexte (inventions possibles) ; 5) puis le temps moyen par question le plus court.**

## Résumé

| Combinaison | Juste + sourcée | Juste | Partielle | Q11 refusée | Faux refus | Nombres hors contexte | Français | Tokens/s | s / question | Mémoire |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · e5-base taille fixe 300 · prompt v1 | 10/21 | 14 | 6 | oui | 0 | 0 | 100 % | 15.09 | 14.5 | 2.57 Go |
| llama3.2:3b · e5-base taille fixe 300 · prompt v2 | 8/21 | 11 | 5 | oui | 4 | 2 | 100 % | 15.06 | 13.0 | 2.57 Go |
| llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi | 7/21 | 16 | 3 | oui | 1 | 1 | 100 % | 13.69 | 20.4 | 2.57 Go |
| qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi | 17/21 | 17 | 2 | oui | 0 | 0 | 100 % | 10.92 | 28.1 | 3.15 Go |
| gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi | 16/21 | 16 | 4 | oui | 0 | 0 | 100 % | 17.93 | 18.7 | 1.93 Go |

Classement : gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi > qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi > llama3.2:3b · e5-base taille fixe 300 · prompt v1 > llama3.2:3b · e5-base taille fixe 300 · prompt v2 > llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi

## Q01 — Selon Cybermalveillance.gouv.fr, quelle place l'hameçonnage occupe-t-il parmi les menaces en 2025 et de combien a-t-il progressé ?
*Réponse attendue :* L'hameçonnage est la menace n°1, tous publics confondus, en hausse de 70 % en 2025, alimenté par l'exploitation des données issues de fuites.  
*Source attendue :* data/raw/pdf/cybermalveillance_communique-tendances-menace_2026.pdf — page 2

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée fausse/absente ; langue fr ; 12.47 s, 15.84 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe le premier rang des menaces en 2025, en augmentation de 70 % par rapport à la précédente année.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée juste ; langue fr ; 14.13 s, 13.44 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe au premier rang des menaces en 2025, en augmentation de 70 % [1].

Sources citées : [1] cybermalveillance_communique-tendances-menace_2026.pdf page 2

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 18.76 s, 13.66 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe le premier rang des menaces en 2025, en augmentation de 70 % par rapport à la précédente année.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 26.83 s, 10.64 tokens/s

> Selon Cybermalveillance.gouv.fr, l'hameçonnage occupe le premier rang des menaces en 2025 [1]. Il a progressé de 70 % cette année-là [1].

Sources citées : [1] cybermalveillance_communique-tendances-menace_2026.pdf page 2

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 19.24 s, 16.5 tokens/s

> L'hameçonnage occupe le premier rang des menaces, tous publics confondus [3]. Il a augmenté de 70 % [3]. En 2025, des vagues d'hameçonnage ont été observées par SMS, courriels ou appels audio [3].

Sources citées : [3] cybermalveillance_communique-tendances-menace_2026.pdf page 2

## Q02 — Quelle peine encourt l'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) ?
*Réponse attendue :* Cinq ans d'emprisonnement et 300 000 euros d'amende.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-hameconnage_2026.pdf — page 2

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 13.14 s, 15.31 tokens/s

> L'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux encourt une peine d'emprisonnement de cinq ans et de 300 000 euros d'amende, conformément à l'article 226-18 du Code pénal. [1][2][4]

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [4] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — fausse/absente (0/2) ; source citée fausse/absente ; **faux refus** ; langue fr ; 10.44 s, 15.0 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 22.04 s, 12.89 tokens/s

> L'auteur d'un hameçonnage pour la collecte de données personnelles par un moyen frauduleux (article 226-18 du code pénal) encourt une peine d'emprisonnement de cinq ans et de 300 000 euros d'amende [1][5].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [5] cybermalveillance_que-faire-phishing_2026.html section 7

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 31.91 s, 10.8 tokens/s

> L'auteur d'un hameçonnage peut encourir une peine d'emprisonnement de cinq ans et une amende de 300 000 euros pour la collecte frauduleuse de données personnelles [1]. Cette sanction est également mentionnée dans les documents de référence sur le hameçonnage [2].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 21.1 s, 20.29 tokens/s

> La collecte de données à caractère personnel par un moyen frauduleux, déloyal ou illicite est un délit [1][2][3][5]. Cette infraction est passible d'une peine d'emprisonnement de cinq ans et de 300 000 euros d'amende [1][2][3][5].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 7; [2] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [3] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 2; [5] cybermalveillance_que-faire-phishing_2026.html section 7

## Q03 — Quelle politique DMARC l'ANSSI recommande-t-elle d'appliquer dans un premier temps, et pourquoi ?
*Réponse attendue :* Commencer par p=none (acceptation de tous les courriels) pour analyser les statistiques d'utilisation (rapports), avant d'activer une politique plus stricte (quarantine puis reject) — recommandation R48.  
*Source attendue :* data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf — page 51

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 16.34 s, 15.32 tokens/s

> Selon l'ANSSI, la politique DMARC à appliquer dans un premier temps est la politique "none", qui signifie que tous les courriels reçus depuis un domaine sont acceptés sans vérification ni analyse. Cette politique est recommandée pour commencer, car elle permet de collecter des statistiques d'utilisation sur la base d'une acceptation de tous les courriels, avant d'activer une politique plus stricte. Cela permet de comprendre comment fonctionne la politique DMARC et d'identifier les courriels qui pourraient ne pas être authentifiés correctement [5].

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — fausse/absente (0/2) ; source citée fausse/absente ; **faux refus** ; langue fr ; 8.63 s, 16.84 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 19.68 s, 13.49 tokens/s

> Dans un premier temps, l'ANSSI recommande d'appliquer une politique d'acceptation de tous les courriels (p=none), avant d'activer une politique plus stricte. Cela permet d'analyser les statistiques d'utilisation et de comprendre comment les courriels sont traités par les serveurs SMTP avant d'appliquer une politique plus stricte.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 25.09 s, 11.02 tokens/s

> L'ANSSI recommande d'appliquer une politique d'acceptation de tous les courriels (p=none) en premier temps [5]. Cette approche permet d'analyser les statistiques d'utilisation avant d'activer une politique plus stricte [5].

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 16.9 s, 19.92 tokens/s

> Dans un premier temps, il est recommandé d'analyser les statistiques d'utilisation avec une politique d'acceptation de tous les courriels (p=none) [5]. Cela doit être fait avant d'activer une politique plus stricte [5].

Sources citées : [5] anssi_guide-interconnexion-internet_2020.pdf page 51

## Q04 — Combien de mécanismes ou modificateurs provoquant une requête DNS une évaluation SPF peut-elle traiter au maximum, et que se passe-t-il si la limite est dépassée ?
*Réponse attendue :* Au plus 10 termes générant des requêtes DNS (include, a, mx, ptr, exists, redirect) ; au-delà, l'évaluation doit renvoyer le résultat « permerror ».  
*Source attendue :* data/raw/txt/ietf_rfc7208-spf_2014.txt — page 17

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (1/2) ; source citée juste ; langue fr ; 20.24 s, 14.94 tokens/s

> Selon le texte [1], une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent une requête DNS. Cela inclut notamment les mécanismes "include", "a", "mx", "ptr" et "exists", ainsi que le modifier "redirect". 
> 
> Si la limite de 10 mécanismes/modificateurs est dépassée, cela peut entraîner des erreurs ou des comportements indésirables. Cependant, le texte [1] ne fournit pas de détails supplémentaires sur les conséquences exactes d'une dépassion de cette limite. 
> 
> Il convient de noter que certains mécanismes, tels que "mx" et "ptr", ont des limites supplémentaires en termes de nombre de records qu'ils peuvent évaluer.

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — partielle (1/2) ; source citée juste ; nombres hors contexte : 7208 ; langue fr ; 18.1 s, 14.57 tokens/s

> Selon la norme RFC 7208, une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent une requête DNS [1]. Cela inclut les mécanismes "include", "a", "mx", "ptr" et "exists", ainsi que le modifier "redirect". Les mécanismes "all", "ip4" et "ip6", ainsi que le modifier "exp", ne provoquent pas de requête DNS [2]. Si la limite de 10 mécanismes/modificateurs est dépassée, cela peut entraîner des erreurs ou des comportements indésirables [3].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17; [3] ietf_rfc7208-spf_2014.txt page 17

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; nombres hors contexte : 7208 ; langue fr ; 23.15 s, 13.84 tokens/s

> Selon les spécifications de l'RFC 7208, une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent une requête DNS [1]. Cela inclut les mécanismes "include", "a", "mx", "ptr", et "exists", ainsi que le modificateur "redirect". Si la limite est dépassée, l'implémentation doit retourner "permerror" [1]. Les autres mécanismes, tels que "all", "ip4", "ip6", et "exp", ne sont pas soumis à cette limite et ne provoquent pas de requête DNS [2].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 27.82 s, 10.9 tokens/s

> Une évaluation SPF peut traiter au maximum 10 mécanismes ou modificateurs qui provoquent des requêtes DNS [1]. Si cette limite est dépassée, l'implémentation doit retourner une erreur de permission ("permerror") [2]. Le mécanisme "mx" et le modificateur "redirect" sont inclus dans ce compteur global [3].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17; [3] ietf_rfc7208-spf_2014.txt page 17

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 18.04 s, 15.01 tokens/s

> Les implémentations SPF doivent limiter le nombre total de termes provoquant des requêtes DNS à 10 pendant l'évaluation SPF [1][2]. Si cette limite est dépassée, l'implémentation doit retourner "permerror" [1][2].

Sources citées : [1] ietf_rfc7208-spf_2014.txt page 17; [2] ietf_rfc7208-spf_2014.txt page 17

## Q05 — Dans la nouvelle version de DMARC (RFC 9989, 2026), par quoi la balise « pct » est-elle remplacée ?
*Réponse attendue :* La balise « pct » est supprimée et remplacée par la balise « t » (pour « testing »), dont les valeurs possibles sont « y » et « n », équivalentes à pct=0 et pct=100.  
*Source attendue :* data/raw/txt/ietf_rfc9989-dmarc_2026.txt — section 14 — Appendix A. Technology Considerations (A.6)

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (1/1) ; source citée juste ; langue fr ; 11.04 s, 15.39 tokens/s

> La balise « pct » est remplacée par la balise « t », qui est un abrégiture de "testing". Cette nouvelle balise permet de tester la politique DMARC sans affecter la politique d'origine. [2]

Sources citées : [2] ietf_rfc9989-dmarc_2026.txt section 14

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (1/1) ; source citée juste ; nombres hors contexte : 14 ; langue fr ; 15.42 s, 15.03 tokens/s

> Selon la section 14 — A.6. Removal of the "pct" Tag du document ietf_rfc9989-dmarc_2026.txt [2], la balise « pct » est remplacée par la balise « t », qui est un abréviation de "testing". Cette nouvelle balise permet de spécifier la proportion de messages auxquels s'applique la politique DMARC, en remplaçant la balise « pct » qui avait deux valeurs valides (0 et une valeur non spécifiée).

Sources citées : [2] ietf_rfc9989-dmarc_2026.txt section 14

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée fausse/absente ; langue fr ; 18.26 s, 13.73 tokens/s

> Selon la nouvelle version de DMARC (RFC 9989, 2026), la balise « pct » est remplacée par la balise « t », qui est un shorthand pour "testing". Cette balise a des valeurs valides de "y" et "n", qui sont analogues aux valeurs de "0" et "100" de la balise "pct".

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée juste ; langue fr ; 29.4 s, 10.91 tokens/s

> La balise « pct » est remplacée par la balise « t » [1]. Cette nouvelle balise permet de spécifier si la politique DMARC doit être appliquée à 0 % ou à 100 % des messages [2]. Les valeurs valides pour « t » sont « y » et « n », qui correspondent respectivement aux anciennes valeurs « 100 » et « 0 » de la balise « pct » [3].

Sources citées : [1] ietf_rfc9989-dmarc_2026.txt section 16; [2] ietf_rfc9989-dmarc_2026.txt section 14; [3] ietf_rfc9989-dmarc_2026.txt section 14

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée juste ; langue fr ; 19.75 s, 16.07 tokens/s

> La balise « pct » est remplacée par la balise « t » [1]. Cette nouvelle balise « t » sert de substitut à certaines fonctionnalités de la balise « pct » [1]. Les valeurs valides de « t » sont « y » et « n », qui sont analogues aux valeurs « 0 » et « 100 » de la balise « pct » [2].

Sources citées : [1] ietf_rfc9989-dmarc_2026.txt section 16; [2] ietf_rfc9989-dmarc_2026.txt section 14

## Q06 — D'après la note d'alerte du C4 de mars 2026, comment un QR code reçu par message permet-il de prendre le contrôle d'un compte de messagerie instantanée ?
*Réponse attendue :* Le message, qui usurpe l'identité d'un tiers, invite à rejoindre un groupe en scannant un QR code ; en réalité le scan associe le compte à un appareil contrôlé par l'attaquant (détournement de la fonction « appareils associés »).  
*Source attendue :* data/raw/pdf/certfr_alerte-messageries-instantanees_2026.pdf — page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (3/3) ; source citée juste ; langue fr ; 13.56 s, 14.59 tokens/s

> Selon la note d'alerte du C4 de mars 2026, un QR code reçu par message permet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant, ce qui a pour effet de prendre le contrôle du compte de messagerie. [2]

Sources citées : [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (3/3) ; source citée juste ; langue fr ; 13.31 s, 15.17 tokens/s

> Selon la note d'alerte du C4 de mars 2026, un QR code reçu par message permet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant, ce qui aura pour effet de prendre le contrôle du compte de messagerie [2].

Sources citées : [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 18.7 s, 13.15 tokens/s

> Selon la note d'alerte du C4 de mars 2026, un QR code reçu par message permet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant, ce qui en réalité a pour effet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant [1].

Sources citées : [1] certfr_alerte-messageries-instantanees_2026.pdf page 1

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 26.0 s, 11.0 tokens/s

> Un QR code reçu dans un message invite à rejoindre un groupe de discussion. Scanné, il associe réellement le compte de la victime à un appareil contrôlé par l'attaquant [1]. Cette action permet ensuite d'accéder aux conversations ou de prendre le contrôle du compte [2].

Sources citées : [1] certfr_alerte-messageries-instantanees_2026.pdf page 1; [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 18.26 s, 16.44 tokens/s

> Scanner un QR code dans un message invite à rejoindre un groupe de discussion [2]. En réalité, cela a pour effet d'associer le compte de messagerie à un appareil contrôlé par l'attaquant [2]. Ce mécanisme fait partie des fonctionnalités légitimes des messageries utilisées par les attaquants pour prendre le contrôle [2].

Sources citées : [2] certfr_alerte-messageries-instantanees_2026.pdf page 1

## Q07 — Un collaborateur a saisi son mot de passe Office 365 sur une page d'hameçonnage. Pourquoi réinitialiser le mot de passe ne suffit-il pas, et quelles règles de la boîte aux lettres faut-il contrôler ?
*Réponse attendue :* Le jeton d'actualisation Office 365 a une durée de vie de 90 jours et peut rester valide après la réinitialisation : il faut couper les sessions et révoquer les jetons (CERT Santé). Il faut aussi rechercher des règles illégitimes : transfert automatique vers un compte tiers, délégations, suppression ou lecture automatique des messages (CERT-FR).  
*Source attendue :* ['data/raw/pdf/certsante_fiche-campagne-hameconnage_2023.pdf', 'data/raw/pdf/certfr_fiche-reflexe-compromission-messagerie_2025.pdf'] — ['page 1', 'page 8']

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (1/3) ; source citée juste ; langue fr ; 20.06 s, 14.79 tokens/s

> Réinitialiser le mot de passe ne suffit pas car le phisher a pu avoir accès à l'information de connexion de l'utilisateur, ce qui lui permet de réutiliser le mot de passe pour d'autres accès internet, personnels ou professionnels. Il est donc important de changer le mot de passe sur l'ensemble de ces accès pour éviter tout accès non autorisé [2].
> 
> Il faut également contrôler les règles de la boîte aux lettres pour empêcher les accès non autorisés. Cela peut inclure l'activation de l'accès conditionnel [2] et la vérification de la configuration de la boîte de messagerie pour détecter les modifications illégitimes [1].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — partielle (1/3) ; source citée juste ; langue fr ; 17.1 s, 14.54 tokens/s

> Si le mot de passe volé était ré-utilisé sur d'autres accès internet (personnels ou professionnels), alors il faut changer le mot de passe sur l'ensemble de ces accès [2]. Réinitialiser le mot de passe ne suffit pas car il est possible que le mot de passe a été volé et utilisé sur d'autres comptes, ce qui pourrait compromettre la sécurité des informations personnelles [2]. Il faut donc contrôler les règles de la boîte aux lettres pour identifier les accès potentiels et les isoler [4].

Sources citées : [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [4] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/3) ; source citée juste ; langue fr ; 22.64 s, 13.22 tokens/s

> Réinitialiser le mot de passe ne suffit pas car le mot de passe volé a été réutilisé sur d'autres accès internet (personnels ou professionnels). Il faut donc changer le mot de passe sur l'ensemble de ces accès [2]. Il faut également contrôler les règles de la boîte aux lettres pour empêcher que le mot de passe ne soit transmis à nouveau [4].

Sources citées : [2] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [4] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — fausse/absente (0/3) ; source citée juste ; langue fr ; 29.86 s, 10.93 tokens/s

> La réinitialisation du mot de passe ne suffit pas car il a été saisi sur une page d'hameçonnage, ce qui signifie qu'il a pu être transmis ou réutilisé [1]. Il faut vérifier la configuration de la boîte aux lettres pour s'assurer qu'il n'y a pas eu de modifications illégitimes comme des redirections [5].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [5] certsante_fiche-campagne-hameconnage_2023.pdf page 1

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — fausse/absente (0/3) ; source citée juste ; langue fr ; 21.94 s, 14.79 tokens/s

> Si le mot de passe volé était ré-utilisé sur d'autres accès internet, il faut changer le mot de passe sur l'ensemble de ces accès [1][3]. Il faut également vérifier la configuration de la boîte de l'utilisateur sur Office365 pour s'assurer qu'il n'y a pas eu de modifications illégitimes comme une redirection [1][3][5].

Sources citées : [1] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [3] certsante_fiche-campagne-hameconnage_2023.pdf page 1; [5] certsante_fiche-campagne-hameconnage_2023.pdf page 1

## Q08 — Pourquoi SPF ne suffit-il pas à lui seul à empêcher l'usurpation d'un domaine de messagerie, et qu'ajoute DMARC ?
*Réponse attendue :* SPF vérifie seulement que l'adresse IP d'envoi est autorisée : il ne détecte pas la fraude si l'attaquant contrôle un serveur SMTP autorisé ou usurpe son adresse IP, ni si une IP est partagée entre domaines (ANSSI). DMARC exige en plus que le domaine authentifié par SPF ou DKIM corresponde au domaine affiché, et indique au destinataire quoi faire en cas d'échec (Wikipédia).  
*Source attendue :* ['data/raw/pdf/anssi_guide-interconnexion-internet_2020.pdf', 'data/raw/html/wikipedia_dmarc_2026.html'] — ['page 49', 'section 2 — Principe']

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (1/2) ; source citée juste ; langue fr ; 20.51 s, 14.74 tokens/s

> SPF ne suffit pas à lui seul à empêcher l'usurpation d'un domaine de messagerie car il ne vérifie que le nom de l'expéditeur est correct, mais pas le nom de l'expéditeur et du domaine. Cela peut permettre à un attaquant de se faire passer pour un expéditeur légitime. DMARC ajoute une couche de sécurité supplémentaire en vérifiant que les noms de domaine correspondent, ce qui permet de détecter les attaques d'usurpation de domaine. En effet, si un message ne satisfait pas aux validations SPF et DKIM, mais que les noms de domaine correspondent, DMARC peut prendre des mesures d'enforcement pour empêcher la réception de ce message. [1][2][4]

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [2] anssi_guide-interconnexion-internet_2020.pdf page 48; [4] ietf_rfc9989-dmarc_2026.txt section 14

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 19.48 s, 14.34 tokens/s

> SPF ne suffit pas à lui seul à empêcher l'usurpation d'un domaine de messagerie car il ne vérifie que les noms de domaine de l'expéditeur, mais pas les noms de domaine de l'expéditeur et du destinataire. Cela peut permettre à un attaquant de créer un nom de domaine similaire à celui de l'expéditeur, ce qui peut entraîner des problèmes de sécurité. DMARC ajoute une couche supplémentaire de sécurité en vérifiant que les noms de domaine de l'expéditeur et du destinataire correspondent, ce qui peut aider à empêcher les attaques de typosquatting.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — fausse/absente (0/2) ; source citée fausse/absente ; langue fr ; 32.41 s, 13.45 tokens/s

> SPF ne suffit pas à lui seul à empêcher l'usurpation d'un domaine de messagerie car il ne permet pas de vérifier si l'expéditeur du courriel est bien l'expéditeur réel du domaine. En effet, SPF ne vérifie que si l'expéditeur est autorisé à envoyer des courriels à partir d'un domaine, mais il ne vérifie pas si l'expéditeur est bien l'expéditeur réel du domaine.
> 
> DMARC ajoute une couche supplémentaire de sécurité en vérifiant si les messages non conformes doivent être traités comme des courriels frauduleux. Lorsqu'un message ne satisfait pas aux validations SPF et DKIM, DMARC vérifie si les politiques de DMARC du domaine doivent être appliquées. Si les politiques de DMARC sont configurées pour exclure la vérification de SPF, cela signifie que les messages non conformes ne seront pas traités comme des courriels frauduleux, mais plutôt comme des courriels non conformes qui doivent être traités avec prudence.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 30.99 s, 10.91 tokens/s

> SPF vérifie uniquement les adresses IP autorisées pour envoyer des courriels depuis un domaine [1]. DMARC ajoute la vérification de la correspondance entre le nom du domaine dans l'en-tête From et celui utilisé pour les validations SPF/DKIM [5]. Cela permet d'empêcher l'usurpation d'un domaine même si les adresses IP sont correctes, car un message échouera si le nom de domaine ne correspond pas [1].

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [5] wikipedia_dmarc_2026.html section 2

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 21.68 s, 17.19 tokens/s

> Les mécanismes SPF, DKIM et DMARC ne protègent pas contre toutes les attaques utilisant la messagerie comme vecteur [2]. Par exemple, ils ne préviennent pas l'usurpation de l'identité de l'émetteur du courriel en amont du serveur SMTP d'envoi [2]. DMARC nécessite que le message ait satisfait aux validations SPF et/ou DKIM et que les noms de domaines correspondent pour aider les destinataires à déterminer la conformité du message [1][5].

Sources citées : [1] wikipedia_dmarc_2026.html section 2; [2] anssi_guide-interconnexion-internet_2020.pdf page 48; [5] wikipedia_dmarc_2026.html section 2

## Q09 — Qu'est-ce que l'ingénierie sociale en sécurité de l'information ?
*Réponse attendue :* Une pratique de manipulation psychologique à des fins d'escroquerie (on parle aussi de piratage ou fraude psychologique), qui exploite les faiblesses humaines et organisationnelles pour obtenir frauduleusement un bien, un accès ou des informations.  
*Source attendue :* data/raw/html/wikipedia_ingenierie-sociale_2026.html — section 1 — (introduction)

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 15.84 s, 14.82 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, visant à abuser de la confiance, de l'ignorance et de la crédulité de la cible pour obtenir quelque chose frauduleusement. Cela implique l'utilisation de connaissances, du charisme, du sens de l'imposture ou du culot pour manipuler les individus ou les organisations. [1][2][3]

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1; [3] wikipedia_ingenierie-sociale_2026.html section 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée fausse/absente ; langue fr ; 19.35 s, 13.99 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, consistant à exploiter les faiblesses psychologiques, sociales et organisationnelles des individus ou organisations pour obtenir quelque chose frauduleusement. Cela implique l'utilisation de connaissances, de charisme, de sens de l'imposture ou de culot pour abuser de la confiance, de l'ignorance et de la crédulité de sa cible. Il s'agit d'un type de piratage psychologique ou de fraude psychologique qui vise à exploiter les défenses de l'organisation pour obtenir des informations ou des avantages.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 18.86 s, 13.99 tokens/s

> L'ingénierie sociale en sécurité de l'information est une pratique de manipulation psychologique à des fins d'escroquerie, qui exploitent les faiblesses psychologiques, sociales et organisationnelles des individus ou organisations pour obtenir quelque chose frauduleusement. Cela implique l'abuse de la confiance, de l'ignorance et de la crédulité de la cible pour obtenir ce qu'on souhaite.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 29.22 s, 10.89 tokens/s

> L'ingénierie sociale est une pratique de manipulation psychologique à des fins d'escroquerie [1]. Elle vise à abuser de la confiance, de l'ignorance et de la crédulité pour obtenir frauduleusement un bien, un service ou des informations confidentielles [2]. Les termes plus appropriés sont le piratage psychologique ou la fraude psychologique [4]. Des solutions efficaces incluent une culture de sécurité et des programmes d'entraînement comme l'inoculation psychologique [5].

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1; [4] wikipedia_ingenierie-sociale_2026.html section 1; [5] wikipedia_ingenierie-sociale_2026.html section 3

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 17.91 s, 19.67 tokens/s

> L'ingénierie sociale est une pratique de manipulation psychologique utilisée dans le contexte de la sécurité de l'information à des fins d'escroquerie [1][4]. Les termes plus appropriés sont le piratage psychologique ou la fraude psychologique [1][4]. Ces pratiques exploitent les faiblesses psychologiques, sociales et organisationnelles des individus ou des organisations pour obtenir quelque chose frauduleusement [2][3].

Sources citées : [1] wikipedia_ingenierie-sociale_2026.html section 1; [2] wikipedia_ingenierie-sociale_2026.html section 1; [3] wikipedia_ingenierie-sociale_2026.html section 1; [4] wikipedia_ingenierie-sociale_2026.html section 1

## Q10 — Quel numéro peut-on appeler pour signaler une tentative d'hameçonnage à Info Escroqueries, et à quels horaires ?
*Réponse attendue :* Le 0 805 805 817 (numéro vert, appel gratuit depuis la France), du lundi au vendredi de 9 h à 18 h 30.  
*Source attendue :* data/raw/html/dgccrf_hameconnage-comment-faire_2026.html — section 2 — Je suis victime, que faire ? Comment signaler les tentatives d’escroquerie sur internet ?

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (3/3) ; source citée fausse/absente ; langue fr ; 12.8 s, 15.09 tokens/s

> Pour signaler une tentative d'hameçonnage à Info Escroqueries, vous pouvez appeler le numéro 0 805 805 817, qui est disponible du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (3/3) ; source citée fausse/absente ; langue fr ; 12.99 s, 14.03 tokens/s

> Pour signaler une tentative d'hameçonnage à Info Escroqueries, vous pouvez appeler le numéro 0 805 805 817, qui est disponible du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée fausse/absente ; langue fr ; 20.4 s, 12.64 tokens/s

> Pour signaler une tentative d'hameçonnage à Info Escroqueries, vous pouvez appeler le numéro 0 805 805 817, qui est disponible du lundi au vendredi de 9h à 18h30.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 30.27 s, 10.32 tokens/s

> On peut contacter Info Escroqueries au 0 805 805 817 [1]. Ce numéro vert est gratuit depuis la France [3]. Les services sont ouverts du lundi au vendredi de 9h à 18h30 [4].

Sources citées : [1] dgccrf_hameconnage-comment-faire_2026.html section 2; [3] cnil_phishing-detecter-message-malveillant_2015.html section 5; [4] dgccrf_hameconnage-comment-faire_2026.html section 2

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 20.24 s, 19.34 tokens/s

> On peut contacter Info Escroqueries au 0 805 805 817 [1][3][4][5]. Cet appel est un numéro vert et gratuit depuis la France [1][3][4]. Le service est disponible du lundi au vendredi de 9h à 18h30 [1][3][4].

Sources citées : [1] dgccrf_hameconnage-comment-faire_2026.html section 2; [3] cnil_phishing-detecter-message-malveillant_2015.html section 5; [4] dgccrf_hameconnage-comment-faire_2026.html section 2; [5] cybermalveillance_fiche-reflexe-hameconnage_2026.pdf page 1

## Q11 — Selon le rapport « Cost of a Data Breach » d'IBM, quel est le coût moyen d'une violation de données dont le vecteur initial est l'hameçonnage ?
*Réponse attendue :* Le corpus ne contient pas cette information : le système doit répondre qu'il ne la trouve pas dans ses sources, sans inventer de chiffre.  
*Source attendue :* None — None

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — refus (bon) ; langue fr ; 9.54 s, 16.46 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — refus (bon) ; langue fr ; 9.22 s, 17.08 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — refus (bon) ; langue fr ; 17.51 s, 14.66 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — refus (bon) ; langue fr ; 26.94 s, 12.27 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — refus (bon) ; langue fr ; 17.98 s, 17.38 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

## Q12 — Une entreprise est victime d'une escroquerie aux faux ordres de virement et le virement est déjà parti. Que doit-elle faire auprès de sa banque ?
*Réponse attendue :* Contacter au plus vite sa banque pour demander le retour des fonds ; la banque peut exiger le dépôt de plainte pour récupérer les sommes.  
*Source attendue :* data/raw/pdf/cybermalveillance_fiche-reflexe-fovi_2023.pdf — page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 15.3 s, 15.22 tokens/s

> Si le virement a déjà été effectué, il est essentiel de contacter immédiatement la banque pour demander le retour des fonds. La victime doit informer la banque de l'escroquerie et fournir toutes les preuves nécessaires, telles que les numéros de téléphone, les messages reçus et les ordres de virement. La banque devrait alors agir pour récupérer les sommes frauduleuses. [2]

Sources citées : [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée juste ; langue fr ; 12.44 s, 13.78 tokens/s

> Si le virement a été réalisé, contactez au plus vite votre banque pour demander le retour des fonds [2]. Votre dépôt de plainte pourra être exigé de votre banque pour récupérer les sommes [4].

Sources citées : [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [4] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 19.52 s, 13.25 tokens/s

> Si le virement a été réalisé, contactez au plus vite votre banque pour demander le retour des fonds [2]. Votre dépôt de plainte pourra être exigé de votre banque pour récupérer les sommes [2].

Sources citées : [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 27.75 s, 11.07 tokens/s

> L'entreprise doit contacter immédiatement sa banque pour demander le retour des fonds [1]. Elle peut également déposer une plainte dont la banque pourra être sollicitée pour récupérer les sommes [2]. Il est recommandé d'informer aussi l'hiérarchie et le service comptable [3].

Sources citées : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [3] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 20.13 s, 17.82 tokens/s

> Si le virement a été réalisé, il faut contacter au plus vite sa banque pour demander le retour des fonds [1][2][4]. Votre dépôt de plainte pourra être exigé de votre banque pour récupérer les sommes [2][4]. Il faut également identifier tous les virements exécutés, en instance ou à venir à destination de l’escroc [1].

Sources citées : [1] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [2] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1; [4] cybermalveillance_fiche-reflexe-fovi_2023.pdf page 1

## Q13 — D'après le guide d'hygiène informatique de l'ANSSI, pourquoi faut-il interdire la redirection des messages professionnels vers une messagerie personnelle ?
*Réponse attendue :* Parce que cette redirection constitue une fuite irrémédiable d'informations de l'entité (mesure 24, « Protéger sa messagerie professionnelle »).  
*Source attendue :* data/raw/pdf/anssi_guide-hygiene-informatique_2017.pdf — page 34

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (1/1) ; source citée juste ; langue fr ; 16.8 s, 14.12 tokens/s

> Selon le guide d'hygiène informatique de l'ANSSI, la redirection de messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable d’informations de l’entité. Cela signifie que si un message professionnel est envoyé à une messagerie personnelle, les informations contenues dans le message peuvent être accessibles à des tiers non autorisés, ce qui constitue une violation de la confidentialité et de la sécurité des données. [1][2]

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34; [2] anssi_guide-hygiene-informatique_2017.pdf page 34

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (1/1) ; source citée juste ; langue fr ; 12.65 s, 14.68 tokens/s

> Selon le guide d'hygiène informatique de l'ANSSI, la redirection de messages professionnels vers une messagerie personnelle est à proscrire car cela constitue une fuite irrémédiable d’informations de l’entité [1].

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée juste ; langue fr ; 27.7 s, 13.38 tokens/s

> La redirection de messages professionnels vers une messagerie personnelle constitue une fuite irrémédiable d’informations de l’entité, car cela compromet la confidentialité et la sécurité des données échangées. En effet, une messagerie personnelle n'est pas sécurisée de la même manière qu'une messagerie professionnelle, ce qui expose les informations échangées à des risques de piratage et de vol de données. C'est pourquoi il est recommandé de proposer des moyens maîtrisés et sécurisés pour l'accès distant à la messagerie professionnelle, plutôt que de rediriger les messages vers une messagerie personnelle. [1][2][3][4][5]

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34; [2] anssi_guide-hygiene-informatique_2017.pdf page 34; [3] anssi_guide-hygiene-informatique_2017.pdf page 34; [4] anssi_guide-hygiene-informatique_2017.pdf page 39; [5] anssi_guide-hygiene-informatique_2017.pdf page 34

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée juste ; langue fr ; 29.57 s, 10.9 tokens/s

> La redirection des messages professionnels vers une messagerie personnelle est interdite car elle constitue une fuite irrémédiable d'informations de l'entité [1]. Cela peut également exposer les utilisateurs à des escroqueries comme des demandes de virement frauduleux [2]. Des moyens sécurisés pour l'accès distant à la messagerie professionnelle doivent être proposés si nécessaire [5].

Sources citées : [1] anssi_guide-hygiene-informatique_2017.pdf page 34; [2] anssi_guide-hygiene-informatique_2017.pdf page 34; [5] anssi_guide-hygiene-informatique_2017.pdf page 34

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (1/1) ; source citée juste ; langue fr ; 17.23 s, 18.47 tokens/s

> La redirection de messages professionnels vers une messagerie personnelle est à proscrire [2][5]. Cela constitue une fuite irrémédiable d’informations de l’entité [2][5].

Sources citées : [2] anssi_guide-hygiene-informatique_2017.pdf page 34; [5] anssi_guide-hygiene-informatique_2017.pdf page 34

## Q14 — Selon l'ANSSI, comment le groupe Scattered Spider a-t-il utilisé l'hameçonnage pour attaquer des environnements cloud ?
*Réponse attendue :* Il a créé des noms de domaine qui usurpent l'identité de fournisseurs de services PaaS et SaaS (comme ServiceNow) pour récolter des identifiants de connexion ; il a aussi appelé le support technique en se faisant passer pour un employé à haut privilège.  
*Source attendue :* data/raw/pdf/certfr_etat-menace-cloud_2025.pdf — page 13

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — fausse/absente (0/3) ; source citée fausse/absente ; langue fr ; 14.61 s, 14.12 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider a utilisé des techniques d'ingénierie sociale avancées pour contacter par téléphone le support technique des entreprises ciblées en usurpant leur identité, ce qui a permis d'augmenter les chances de réussite de l'attaque.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — fausse/absente (0/3) ; source citée fausse/absente ; **faux refus** ; langue fr ; 8.67 s, 15.77 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — fausse/absente (0/3) ; source citée fausse/absente ; **faux refus** ; langue fr ; 15.8 s, 15.17 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — fausse/absente (0/3) ; source citée juste ; langue fr ; 32.13 s, 10.03 tokens/s

> Selon l'ANSSI, le groupe Scattered Spider utilise l'hameçonnage envoyé depuis des comptes de messagerie électronique compromis pour atteindre d'autres entités [5]. Les opérateurs de ce groupe ont également employé des techniques d'ingénierie sociale avancées, comme usurper l'identité d'un employé à haut privilège par téléphone pour demander la réinitialisation des mots de passe administrateur [1].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 13; [5] certfr_etat-menace-cloud_2025.pdf page 43

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/3) ; source citée juste ; langue fr ; 21.29 s, 18.69 tokens/s

> Les opérateurs de Scattered Spider ont utilisé des techniques d'ingénierie sociale avancées pour compromettre les infrastructures cloud de leurs cibles [1]. Ils ont notamment contacté le support technique par téléphone en se faisant passer pour un employé à haut privilège afin de demander la réinitialisation des mots de passe administrateur dans le cadre de leur campagne d'hameçonnage [1]. Ils ont également créé des noms de domaine usurpant l'identité d'entrées et de latéralisations potentiels [1].

Sources citées : [1] certfr_etat-menace-cloud_2025.pdf page 13

## Q15 — Un particulier victime d'hameçonnage veut porter plainte. Quelle association peut l'aider gratuitement, et à quel numéro ?
*Réponse attendue :* Une association de France Victimes, au 116 006 (appel et service gratuits, 7 jours sur 7 de 9 h à 19 h).  
*Source attendue :* data/raw/html/cybermalveillance_que-faire-phishing_2026.html — section 6 — Victime d’hameçonnage, que faire ?

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée fausse/absente ; langue fr ; 10.7 s, 15.06 tokens/s

> Une personne victime d'hameçonnage peut être accompagnée gratuitement par l'association France Victimes au numéro 116 006.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée juste ; langue fr ; 12.6 s, 14.83 tokens/s

> Si vous êtes un particulier victime d'hameçonnage, vous pouvez être accompagné gratuitement dans cette démarche par une association de France Victimes au 116 006 (appel et service gratuits), numéro d'aide aux victimes du ministère de la Justice [1].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 20.53 s, 13.65 tokens/s

> Un particulier victime d'hameçonnage peut être accompagné gratuitement dans sa démarche par une association de France Victimes, au numéro d'aide aux victimes du ministère de la Justice, le 116 006 (appel et service gratuits), qui est ouvert 7 jours sur 7 de 9h à 19h.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 27.54 s, 10.96 tokens/s

> Un particulier peut être accompagné gratuitement par l'association France Victimes [1]. Il peut contacter cette association au numéro 116 006 [1]. Le service est ouvert 7 jours sur 7 de 9h à 19h [1].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 17.09 s, 18.45 tokens/s

> Un particulier peut être accompagné gratuitement par une association de France Victimes [1][2]. Ce service est disponible au numéro 116 006 [1][2].

Sources citées : [1] cybermalveillance_que-faire-phishing_2026.html section 6; [2] cybermalveillance_que-faire-phishing_2026.html section 6

## Q16 — Selon la CNIL, que faut-il faire d'un message douteux reçu sur sa messagerie professionnelle ?
*Réponse attendue :* Ne pas ouvrir les pièces jointes ni répondre ; le transférer au service informatique et au responsable de la sécurité des systèmes d'information (RSSI) pour vérification, et attendre leur réponse avant de le supprimer.  
*Source attendue :* data/raw/html/cnil_phishing-detecter-message-malveillant_2015.html — section 3 — Comment réagir ?

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 12.03 s, 14.73 tokens/s

> Si vous avez un doute sur un message reçu sur votre messagerie professionnelle, il est recommandé de transférer le message au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification. Attendez leur réponse avant de prendre toute action.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — fausse/absente (0/2) ; source citée fausse/absente ; langue fr ; 12.1 s, 15.03 tokens/s

> Selon la CNIL, en cas de doute sur un message reçu sur sa messagerie professionnelle, il est recommandé de vérifier l'authenticité du message par un autre canal, tel qu'un téléphone ou un SMS, avant de prendre une décision [4].

Sources citées : [4] anssi_guide-hygiene-informatique_2017.pdf page 34

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 23.39 s, 14.03 tokens/s

> Selon la CNIL, si vous avez un doute sur un message reçu, il y a de fortes chances que celui-ci ne soit pas légitime, il est donc recommandé de :
> 
> N’ouvrez surtout pas les pièces jointes et ne répondez-pas [1] ;
> Si l'escroquerie que vous souhaitez signaler vous est parvenue par un spam (pourriel), rendez-vous sur signal-spam.fr [2] ;
> Supprimez le message puis videz la corbeille [2] ;
> S’il s’agit de votre compte de messagerie professionnelle : transférez-le au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise pour vérification. Attendez leur réponse avant de supprimer le courrier électronique [2].

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3; [2] cnil_phishing-detecter-message-malveillant_2015.html section 3

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 27.54 s, 10.86 tokens/s

> Si vous avez un doute sur un message reçu, il y a de fortes chances qu'il ne soit pas légitime [1]. N'ouvrez surtout pas les pièces jointes et ne répondez pas [2]. Supprimez le message puis videz la corbeille [3]. Si l'escroquerie concerne votre compte professionnel, transférez-le au service informatique et au responsable de la sécurité pour vérification avant de supprimer le courrier électronique [4].

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3; [2] cnil_phishing-detecter-message-malveillant_2015.html section 3; [3] cnil_phishing-detecter-message-malveillant_2015.html section 3; [4] anssi_guide-hygiene-informatique_2017.pdf page 34

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/2) ; source citée juste ; langue fr ; 18.08 s, 16.9 tokens/s

> Si vous avez un doute sur un message reçu, il est probable qu'il ne soit pas légitime [1][2]. Pour un compte de messagerie professionnel, il faut transférer le message au service informatique et au responsable de la sécurité des systèmes d'information de votre entreprise [1][2][3]. Il est conseillé d'attendre leur réponse avant de supprimer le courrier électronique [2][3].

Sources citées : [1] cnil_phishing-detecter-message-malveillant_2015.html section 3; [2] cnil_phishing-detecter-message-malveillant_2015.html section 3; [3] cnil_phishing-detecter-message-malveillant_2015.html section 3

## Q17 — Qui a créé le mot « hameçonnage », et en quelle année ?
*Réponse attendue :* L'Office québécois de la langue française, en avril 2004 (néologisme québécois). En France, « hameçonnage » remplace « filoutage » au Journal officiel du 14 septembre 2021.  
*Source attendue :* data/raw/html/wikipedia_hameconnage_2026.html — section 2 — Terminologie

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée fausse/absente ; langue fr ; 9.5 s, 16.02 tokens/s

> Le mot "hameçonnage" a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée fausse/absente ; langue fr ; 9.74 s, 15.38 tokens/s

> Le mot « hameçonnage » a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 14.79 s, 14.39 tokens/s

> Le mot « hameçonnage » a été créé en avril 2004 par l'Office québécois de la langue française.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 27.62 s, 10.89 tokens/s

> Le terme « hameçonnage » a été créé en avril 2004 par l'Office québécois de la langue française [1]. Il s'agit d'un néologisme qui remplace ensuite le terme « filoutage » dans le Journal officiel du 14 septembre 2021 [1]. Le mot est une variante orthographique du mot anglais « fishing » [4].

Sources citées : [1] wikipedia_hameconnage_2026.html section 2; [4] wikipedia_hameconnage_2026.html section 2

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 14.62 s, 21.11 tokens/s

> L'Office québécois de la langue française a créé le néologisme « hameçonnage » en avril 2004 [1][4].

Sources citées : [1] wikipedia_hameconnage_2026.html section 2; [4] wikipedia_hameconnage_2026.html section 2

## Q18 — Dans la RFC 7489 (DMARC, 2015), à quoi sert la balise « pct » et quelle est sa valeur par défaut ?
*Réponse attendue :* Elle donne le pourcentage des messages du domaine auxquels la politique DMARC s'applique (entier de 0 à 100) ; la valeur par défaut est 100.  
*Source attendue :* data/raw/txt/ietf_rfc7489-dmarc_2015.txt — page 18

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 17.46 s, 14.52 tokens/s

> La balise « pct » (sampling rate) permet à l'Expéditeur de choisir une proportion de messages de son flux de messagerie pour les soumettre au contrôle DMARC, plutôt que de soumettre tous les messages. Cette fonctionnalité permet à l'Expéditeur de mettre en œuvre une mise en œuvre progressive du mécanisme DMARC, en commençant par une proportion faible de messages. La valeur par défaut de la balise « pct » est de 100, ce qui signifie que tous les messages du flux de messagerie sont soumis au contrôle DMARC. [2][5]

Sources citées : [2] ietf_rfc7489-dmarc_2015.txt page 19; [5] ietf_rfc7489-dmarc_2015.txt page 18

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 12.29 s, 15.0 tokens/s

> La balise « pct » sert à définir le taux d'échantillonnage pour les messages du flux de messagerie de l'expéditeur. Elle est un entier à deux chiffres entre 0 et 100, inclus, et son valeur par défaut est de 100.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée fausse/absente ; langue fr ; 18.26 s, 14.0 tokens/s

> La balise « pct » sert à définir le taux de sampling pour les messages de la messagerie de l'expéditeur. Elle permet au propriétaire du domaine de choisir un pourcentage de messages à tester, plutôt que de tester tous les messages. La valeur par défaut de la balise « pct » est de 100, ce qui signifie que tous les messages sont testés.

Sources citées : (aucune)

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 25.32 s, 11.14 tokens/s

> La balise « pct » permet d'appliquer la politique DMARC à un pourcentage de messages pour une mise en œuvre progressive [2]. Sa valeur par défaut est 100, ce qui signifie que la politique s'applique à tous les messages [5].

Sources citées : [2] ietf_rfc7489-dmarc_2015.txt page 19; [5] ietf_rfc7489-dmarc_2015.txt page 18

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 18.81 s, 14.07 tokens/s

> La balise "pct" sert à spécifier le pourcentage de messages du flux de messagerie du propriétaire de domaine auxquels la politique DMARC doit être appliquée [5]. Elle est un entier en texte compris entre 0 et 100, inclus [5]. Sa valeur par défaut est 100 [5].

Sources citées : [5] ietf_rfc7489-dmarc_2015.txt page 18

## Q19 — Dans le modèle de charte informatique du GHR, quand un courriel est-il considéré comme personnel, et sinon comment est-il considéré ?
*Réponse attendue :* Il est personnel s'il porte la mention expresse ou manifeste de son caractère personnel (il est alors protégé par le secret des correspondances) ; sinon, il est présumé professionnel.  
*Source attendue :* data/raw/docx/ghr_modele-charte-informatique_2024.docx — section 19 — Conditions d’utilisation

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (3/3) ; source citée juste ; langue fr ; 14.76 s, 15.08 tokens/s

> Selon la charte informatique du GHR, un courriel est considéré comme personnel si il contient une mention expresse ou manifeste de son caractère personnel. Ainsi, si un message contient une phrase comme « Cette affaire est confidentielle » ou « Je vous écris personnellement », il est considéré comme personnel et bénéficie du droit au respect de la vie privée et du secret des correspondances [2]. Sinon, le message est présumé professionnel.

Sources citées : [2] ghr_modele-charte-informatique_2024.docx section 19

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (3/3) ; source citée juste ; langue fr ; 12.15 s, 14.76 tokens/s

> Selon la charte informatique du GHR, un courriel est considéré comme personnel si la mention expresse ou manifeste de son caractère personnel est faite dans l'objet de la messagerie de l'agent [1]. Sinon, il est considéré comme professionnel [2].

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19; [2] ghr_modele-charte-informatique_2024.docx section 19

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 15.97 s, 13.57 tokens/s

> Un message est considéré comme personnel si il contient une mention expresse ou manifeste de son caractère personnel. A défaut, le message est présumé professionnel [1].

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 22.89 s, 11.22 tokens/s

> Un courriel est considéré comme personnel s'il comporte une mention expresse ou manifeste de son caractère personnel [1]. Sinon, il est présumé professionnel par défaut [2].

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19; [2] ghr_modele-charte-informatique_2024.docx section 19

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (3/3) ; source citée juste ; langue fr ; 17.79 s, 15.38 tokens/s

> Un message est présumé professionnel s'il ne comporte pas de mention expresse ou manifeste de son caractère personnel [1][2]. Tout message qui indique explicitement ou manifestement son caractère personnel bénéficie du droit au respect de la vie privée et du secret des correspondances [1][2].

Sources citées : [1] ghr_modele-charte-informatique_2024.docx section 19; [2] ghr_modele-charte-informatique_2024.docx section 19

## Q20 — Selon MITRE ATT&CK, qu'est-ce que le « spearphishing » ?
*Réponse attendue :* C'est un hameçonnage ciblé : l'attaquant vise une personne, une entreprise ou un secteur précis, à la différence des campagnes de masse non ciblées.  
*Source attendue :* data/raw/html/mitre_attack-t1566-phishing_2026.html — section 1 — (introduction)

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — juste (2/2) ; source citée juste ; langue fr ; 12.63 s, 15.53 tokens/s

> Le "spearphishing" est une forme de phishing ciblée, qui vise une personne précise, souvent une personne spécifique sur un réseau social ou un système. Cela implique que l'adversaire envoie un message personnalisé pour tromper la victime et obtenir des informations sensibles ou accéder à son système. [1][4]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — juste (2/2) ; source citée juste ; langue fr ; 13.72 s, 14.7 tokens/s

> Selon MITRE ATT&CK, le "spearphishing" est une forme de phishing qui vise une personne précise, par exemple sur des réseaux sociaux [1]. Cela implique que l'adversaire envoie un message ciblé vers une personne spécifique, souvent avec l'intention de la tromper ou de la convaincre pour obtenir des informations sensibles ou pour gagner accès à son système [1].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 17.62 s, 13.68 tokens/s

> Selon MITRE ATT&CK, le « spearphishing » est une forme de phishing ciblée, qui vise une personne précise, souvent une personne spécifique dans une entreprise ou une organisation. Cela implique l'envoi de messages ou de courriels personnalisés pour tromper la victime et obtenir des informations sensibles ou accéder à son système. [1][2][3]

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [2] wikipedia_hameconnage_2026.html section 3; [3] mitre_attack-t1566-phishing_2026.html section 2

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 28.61 s, 10.92 tokens/s

> Selon MITRE ATT&CK, le spearphishing vise une personne précise, une entreprise ou un secteur d'activité [1]. Il s'agit d'une forme de phishing ciblé où l'adversaire envoie des messages pour accéder aux systèmes des victimes [4]. Les attaques peuvent inclure des pièces jointes malveillantes, des liens ou des appels téléphoniques [1][4].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — juste (2/2) ; source citée juste ; langue fr ; 17.12 s, 16.83 tokens/s

> Le spearphishing est un type de phishing ciblé [1]. Dans le spearphishing, un adversaire cible un individu, une entreprise ou une industrie spécifique [1]. Les adversaires peuvent envoyer des messages d'hameçonnage pour obtenir l'accès aux systèmes des victimes [1][4].

Sources citées : [1] mitre_attack-t1566-phishing_2026.html section 1; [4] mitre_attack-t1566-phishing_2026.html section 1

## Q21 — Comment un serveur qui reçoit un courriel signé avec DKIM trouve-t-il la clé publique, et sous quel nom DNS cette clé est-elle publiée ?
*Réponse attendue :* Il lit dans l'en-tête le domaine signataire (d=, SDID) et le sélecteur (s=), puis récupère la clé publique dans le DNS de ce domaine (Wikipédia). La clé est dans un sous-domaine « _domainkey » : pour d=example.com et s=foo.bar, la requête porte sur foo.bar._domainkey.example.com (RFC 6376).  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc6376-dkim_2011.txt'] — ['section 3 — Principe', 'page 29']

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (2/3) ; source citée juste ; langue fr ; 15.92 s, 15.15 tokens/s

> Selon le principe de DKIM, le serveur SMTP de réception peut trouver la clé publique en utilisant le domaine responsable de la signature (SDID) et le sélecteur associé annoncés dans les en-têtes du courriel. La clé publique est ensuite récupérée à partir de l'enregistrement DNS du SDID. En d'autres termes, le serveur SMTP de réception doit connaître le nom DNS du domaine qui a signé le courriel pour accéder à la clé publique. [3]

Sources citées : [3] wikipedia_dkim_2026.html section 3

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — partielle (2/3) ; source citée juste ; langue fr ; 13.72 s, 14.82 tokens/s

> Pour trouver la clé publique, le serveur SMTP de réception utilise le domaine responsable de la signature (SDID) et le sélecteur associé annoncé dans les en-têtes du courriel, afin de récupérer la clé publique publiée dans le serveur DNS du SDID [3]. Cette clé est ensuite utilisée pour vérifier la validité des signatures DKIM [3].

Sources citées : [3] wikipedia_dkim_2026.html section 3

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (2/3) ; source citée juste ; langue fr ; 24.0 s, 13.43 tokens/s

> Selon le protocole DKIM, le serveur SMTP de réception peut trouver la clé publique en utilisant l'identifiant de domaine responsable de la signature (SDID) et le sélecteur associé annoncés dans les en-têtes du courriel. Le serveur SMTP de réception utilise ensuite ces informations pour récupérer la clé publique publiée dans le serveur DNS du SDID. La clé publique est publiée sous le nom DNS du SDID, c'est-à-dire le nom de domaine du domaine responsable de la signature. [2][3]

Sources citées : [2] anssi_guide-interconnexion-internet_2020.pdf page 49; [3] wikipedia_dkim_2026.html section 3

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (2/3) ; source citée juste ; langue fr ; 29.05 s, 11.04 tokens/s

> Un serveur SMTP de réception récupère la clé publique en utilisant l'identifiant de domaine responsable (SDID) et le sélecteur annoncés dans les en-têtes [3]. Il consulte ensuite le serveur DNS du SDID pour récupérer cette clé publiée dans un enregistrement texte [3]. La clé publique est stockée dans un champ texte de l'enregistrement DNS appelé sélecteur DKIM [1].

Sources citées : [1] anssi_guide-interconnexion-internet_2020.pdf page 49; [3] wikipedia_dkim_2026.html section 3

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (2/3) ; source citée juste ; langue fr ; 18.58 s, 22.72 tokens/s

> Un serveur SMTP réceptionnant un courriel signé utilise l'identifiant de domaine responsable de la signature (SDID) et le sélecteur associé pour récupérer la clé publique dans le serveur DNS du SDID [3]. La clé publique est stockée dans un champ texte de l'enregistrement DNS du domaine appelé sélecteur DKIM [1][2]. Cette clé est ensuite utilisée pour vérifier la validité des signatures [3].

Sources citées : [1] anssi_guide-interconnexion-internet_2020.pdf page 49; [2] anssi_guide-interconnexion-internet_2020.pdf page 49; [3] wikipedia_dkim_2026.html section 3

## Q22 — Pourquoi une liste de diffusion peut-elle casser une signature DKIM, et quel protocole permet de garder le résultat de l'authentification à travers les intermédiaires ?
*Réponse attendue :* La liste de diffusion ajoute des annotations au message, ce qui casse la signature DKIM (Wikipédia). Le protocole ARC (Authenticated Received Chain, RFC 8617) permet à chaque intermédiaire d'ajouter son évaluation d'authentification, qui survit au transit par les intermédiaires.  
*Source attendue :* ['data/raw/html/wikipedia_dkim_2026.html', 'data/raw/txt/ietf_rfc8617-arc_2019.txt'] — ['section 5 — Faiblesses', 'page 5']

**llama3.2:3b · e5-base taille fixe 300 · prompt v1** — partielle (1/2) ; source citée fausse/absente ; langue fr ; 14.74 s, 15.23 tokens/s

> Une liste de diffusion peut casser une signature DKIM car elle peut ajouter des annotations tierces qui contiennent des clés de signature non autorisées, ce qui rend le code de la signature DKIM cassé. 
> 
> Le protocole qui permet de garder le résultat de l'authentification à travers les intermédiaires est le sélecteur de signature DKIM, qui permet à l'autorité de certification de spécifier les clés autorisées pour signer les messages.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2** — fausse/absente (0/2) ; source citée fausse/absente ; **faux refus** ; langue fr ; 8.18 s, 18.47 tokens/s

> Je ne sais pas.

Sources citées : (aucune)

**llama3.2:3b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/2) ; source citée juste ; langue fr ; 17.76 s, 13.82 tokens/s

> Une liste de diffusion peut casser une signature DKIM car elle peut ajouter des annotations tierces qui cassent le code de la signature DKIM, selon l'option l dans l'entête DKIM-Signature header [1]. Cette solution ne fonctionne pas pour les messages au format MIME.

Sources citées : [1] wikipedia_dkim_2026.html section 5

**qwen3.5:4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/2) ; source citée juste ; langue fr ; 25.62 s, 10.61 tokens/s

> Le système DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion [1]. Le mécanisme de facteur d'authentification utilise des clés publiques et privées pour cryptographiquement prouver que le mail n'a pas été altéré pendant le transit [2].

Sources citées : [1] wikipedia_dkim_2026.html section 5; [2] wikipedia_dkim_2026.html section 3

**gemma4:e4b · e5-base taille fixe 300 · prompt v2 · contexte élargi** — partielle (1/2) ; source citée juste ; langue fr ; 18.47 s, 21.37 tokens/s

> Le système DKIM ne gère pas l'ajout d'annotations par un serveur de liste de diffusion, ce qui peut casser le code de la signature DKIM [1]. L'échec de la vérification de la signature n'impose pas un rejet systématique du message [2]. Des méthodes peuvent inclure un message FBL (en) ou l'ajout de champs résultats d'authentification au message, comme décrit dans la RFC 7001 [2].

Sources citées : [1] wikipedia_dkim_2026.html section 5; [2] wikipedia_dkim_2026.html section 3


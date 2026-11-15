### Q1 — factuelle, moyenne

**Question :** Selon Andersson et Reimers (2014), quelles sont les 5 étapes à suivre pour gérer la culture de la sécurité de l'information au sein d'une organisation ?

**Réponse attendue :** Les 5 étapes sont : 1) la pré-évaluation (comprendre la culture et le fonctionnement actuels), 2) la planification stratégique (définir les objectifs et les publics cibles), 3) la planification opérationnelle (communication interne et programmes de formation comme l'inoculation psychologique), 4) l'exécution en 4 étapes (engagement de la direction, communication officielle, formation de tout le personnel et engagement des employés), et 5) la post-évaluation (réévaluer la culture et les activités après la mise en œuvre).

**Source :** `wikipedia_ingenierie-sociale_2026.html` — section sur la gestion de la culture de la sécurité de l'information

> *(Extrait exact non disponible dans ce tour sans le fichier brut — à copier-coller depuis la section correspondante du document.)*

---

### Q2 — factuelle, moyenne

**Question :** In MITRE ATT&CK technique T1566 (Phishing), which mitigation addresses email authentication mechanisms such as SPF, DKIM, and DMARC, and what are the four sub-techniques listed under T1566?

**Réponse attendue :** The mitigation is M1054 (*Software Configuration*). The four sub-techniques are T1566.001 (*Spearphishing Attachment*), T1566.002 (*Spearphishing Link*), T1566.003 (*Spearphishing via Service*), and T1566.004 (*Spearphishing Voice*).

**Source :** `mitre_attack-t1566-phishing_2026.html` — sections Sub-techniques & Mitigations (M1054)

> *(Extrait exact non disponible dans ce tour sans le fichier brut — à copier-coller depuis la section correspondante du document.)*

---

### Q3 — factuelle, moyenne

**Question :** Quelle faille informatique permet l'exécution d'une attaque de type « in-session phishing » et à quelle date le terme « hameçonnage » a-t-il officiellement remplacé « filoutage » dans le Journal officiel en France ?

**Réponse attendue :** L'attaque « in-session phishing » repose sur une faille de type *Cross-site scripting* (XSS). Le terme « hameçonnage » a officiellement remplacé « filoutage » dans le *Journal officiel* en France le 14 septembre 2021.

**Source :** `wikipedia_hameconnage_2026.html` — sections sur la terminologie (Journal officiel) et les techniques (in-session phishing)

> *(Extrait exact non disponible dans ce tour sans le fichier brut — à copier-coller depuis la section correspondante du document.)*

### Q4 — factuelle, moyenne

**Question :** Dans la fiche pédagogique « Gare à l'hameçonnage ! », quels sont les « 5 réflexes anti hameçonnage » à adopter face à un message suspect ?

**Réponse attendue :** Les 5 réflexes sont : 1) ne pas cliquer sur les liens suspects, 2) vérifier l'expéditeur du message, 3) ne jamais donner de mot de passe ou d'informations personnelles, 4) montrer le message à un adulte en cas de doute, et 5) supprimer le message suspect.[cite: 65]

**Source :** `cnil_fiche-gare-a-l-hameconnage_2026_2.pdf` — Étape 3 : Institutionnalisation - Trace écrite (p. 3)[cite: 65]

> "5 réflexes anti hameçonnage":
> 1. Je ne clique pas sur les liens suspects.
> 2. Je vérifie l'expéditeur du message.
> 3. Je ne donne jamais de mot de passe ou d'informations personnelles.
> 4. Je montre à un adulte en cas de doute.
> 5. Je supprime le message suspect.

---

### Q5 — factuelle, moyenne

**Question :** Selon le rapport de l'ANSSI sur l'état de la menace informatique dans le cloud computing, pourquoi le seul chiffrement des données n'offre-t-il pas une protection adéquate face à l'application de lois extraterritoriales par un prestataire cloud non européen ?

**Réponse attendue :** Parce que les clés de chiffrement sont également hébergées dans le cloud, ce qui est généralement le cas lorsque les données chiffrées y font l'objet d'un traitement et non d'un simple stockage.[cite: 78]

**Source :** `certfr_etat-menace-cloud_2025_2.pdf` — section 2.3 — Enjeux de protection face à l'application de lois-extraterritoriales (p. 6–7)[cite: 77, 78]

> Le seul chiffrement des données n'offre d'ailleurs pas une protection adéquate contre ces risques, dès lors que les clés de chiffrement sont également dans le cloud (ce qui est généralement le cas lorsque les données chiffrées font l'objet de traitement dans le cloud, et non d'un simple stockage).

---

### Q6 — factuelle, moyenne

**Question :** According to RFC 8461, what HTTP response code is required for an MTA-STS policy fetched via HTTPS to be considered valid, and how must Sending MTAs handle HTTP 3xx redirects and HTTP caching?

**Réponse attendue :** The HTTP response code must be 200 (OK); HTTP 3xx redirects MUST NOT be followed, and HTTP caching (as specified in RFC 7234) MUST NOT be used.[cite: 118]

**Source :** `ietf_rfc8461-mta-sts_2018.txt` — Section 3.3 — HTTPS Policy Fetching (p. 10)[cite: 118]

> Policies fetched via HTTPS are only valid if the HTTP response code is 200 (OK).  HTTP 3xx redirects MUST NOT be followed, and HTTP caching (as specified in [RFC7234]) MUST NOT be used.

---

### Q7 — factuelle, moyenne

**Question :** According to RFC 7208, which SPF mechanisms and modifiers count toward the DNS lookup limit during evaluation, what is the maximum number allowed, and what result MUST an implementation return if this limit is exceeded?

**Réponse attendue :** The mechanisms `include`, `a`, `mx`, `ptr`, and `exists`, as well as the `redirect` modifier, count toward a maximum limit of 10 DNS-querying terms; if this limit is exceeded, the implementation MUST return `permerror`.[cite: 119]

**Source :** `ietf_rfc7208-spf_2014_2.txt` — Section 4.6.4 — DNS Lookup Limits (p. 17)[cite: 119]

> The following terms cause DNS queries: the "include", "a", "mx", "ptr", and "exists" mechanisms, and the "redirect" modifier.  SPF implementations MUST limit the total number of those terms to 10 during SPF evaluation, to avoid unreasonable load on the DNS.  If this limit is exceeded, the implementation MUST return "permerror".

### Q8 — factuelle, moyenne

**Question :** Dans le document professeur « Comment s’assurer d’un usage raisonné des objets communicants ? », avec qui X partage-t-il sa position sur Snapchat dans la Situation 3 et quelle conséquence subit-il devant son bar préféré ?

**Réponse attendue :** X partage sa position avec tous ses contacts, et son vélo tout neuf a disparu devant son bar préféré.[cite: 120]

**Source :** `eduscol_situations-objets-communicants_2025_2.docx` — Situation 3[cite: 120]

> X partage sa position sur « snapchat » avec tous ses contacts. C’est tellement plus simple pour se retrouver quand on a un rendez-vous. Aujourd’hui son vélo tout neuf a disparu devant son bar préféré.

---

### Q9 — factuelle, moyenne

**Question :** Dans la Séance 3 de la séquence pédagogique « Comment protéger d’une cyberattaque deux robots interagissant dans une zone de dépôt ? », quel identifiant unique et quels blocs de programmation les élèves utilisent-ils pour permettre à la carte A d'envoyer son identité avec chaque message ?

**Réponse attendue :** Ils utilisent le numéro de série unique de la carte micro-bit, relevé à l'aide du bloc « numéro de série du périphérique », puis activent le bloc « radio régler le numéro de série de transmission vrai » afin que la carte A envoie automatiquement ce numéro avec chaque message.[cite: 121]

**Source :** `eduscol_sequence-cybersecurite-4e_2025_2.docx` — Séance 3, Investigations — Partie 2 : identification de l’émetteur et filtrage[cite: 121]

> Les élèves sont amenés à découvrir que chaque carte micro-bit possède un numéro de série unique. À l’aide du bloc " numéro de série du périphérique ", ils relèvent celui de leur carte. En activant " radio régler le numéro de série de transmission vrai ", la carte A envoie automatiquement ce numéro avec chaque message.
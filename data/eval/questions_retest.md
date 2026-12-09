### Q1 — factuelle, moyenne

**Question :** D'après le guide d'hygiène informatique de l'ANSSI, que doit faire un utilisateur lorsqu'il quitte son poste de travail ?

**Réponse attendue :** Il doit verrouiller systématiquement sa session.

**Source :** `anssi_guide-hygiene-informatique_2017.pdf` — page 8

> verrouillage systématique de la session lorsque l’utilisateur quitte son poste

---

### Q2 — factuelle, moyenne

**Question :** Quelles fonctions de sécurité le guide d'interconnexion à Internet de l'ANSSI attribue-t-il au serveur mandataire Web ?

**Réponse attendue :** L'authentification, le contrôle d'accès, l'analyse de contenus et la journalisation.

**Source :** `anssi_guide-interconnexion-internet_2020.pdf` — page 32

> authentification, contrôle d’accès, analyse de contenus, journalisation

---

### Q3 — factuelle, moyenne

**Question :** Dans sa note d'alerte de mars 2026 sur les messageries instantanées, à quels organismes le C4 invite-t-il les administrations publiques et les organisations critiques à signaler tout ciblage constaté ?

**Réponse attendue :** À l'ANSSI ou à la DGSI.

**Source :** `certfr_alerte-messageries-instantanees_2026.pdf` — page 2

> à l’ANSSI (par téléphone au 3218 ou par courriel : cert-fr@ssi.gouv.fr) ou à la DGSI.

---

### Q4 — factuelle, moyenne

**Question :** Selon le rapport du CERT-FR sur les menaces dans le cloud, quelles données sensibles figuraient dans certains fichiers HAR déposés sur la plateforme d'assistance d'Okta ?

**Réponse attendue :** Des cookies et des jetons de session.

**Source :** `certfr_etat-menace-cloud_2025.pdf` — page 9

> contenaient des cookies et jetons de session

---

### Q5 — factuelle, moyenne

**Question :** Quel identifiant faut-il rappeler lorsqu'on recontacte le CERT-FR au sujet d'un signalement déjà effectué ?

**Réponse attendue :** Le numéro de référence attribué au moment du signalement.

**Source :** `certfr_fiche-reflexe-compromission-messagerie_2025.pdf` — page 17

> Quand vous effectuez un signalement auprès du CERT-FR, un numéro de référence vous est attribué.

---

### Q6 — factuelle, moyenne

**Question :** Quels services et contact de signalement sont cités dans la rubrique « Alerter des tiers » de la fiche du CERT Santé sur les campagnes d'hameçonnage ?

**Réponse attendue :** PhishTank, Signal Spam et le contact `@abuse` du domaine émetteur des courriels.

**Source :** `certsante_fiche-campagne-hameconnage_2023.pdf` — page 1

> Phishtank & Signal Spam / @abuse du domaine émetteur des courriels.

---

### Q7 — factuelle, moyenne

**Question :** Selon la CNIL, pourquoi l'adresse de l'expéditeur ne suffit-elle pas à établir qu'un courriel est authentique ?

**Réponse attendue :** L'adresse peut être usurpée, même si elle semble appartenir à un ami, à l'entreprise ou à un collaborateur.

**Source :** `cnil_phishing-detecter-message-malveillant_2015.html` — section 2

> une adresse de messagerie provenant d’un ami, de votre entreprise, d’un collaborateur peut facilement être usurpée.

---

### Q8 — factuelle, moyenne

**Question :** D'après la fiche réflexe sur les faux ordres de virement, quelles preuves faut-il conserver en priorité ?

**Réponse attendue :** Les numéros de téléphone, les messages reçus, les ordres de virement et les factures.

**Source :** `cybermalveillance_fiche-reflexe-fovi_2023.pdf` — page 1

> les numéros de téléphones, les messages reçus, les ordres de virement, les factures

---

### Q9 — factuelle, moyenne

**Question :** D'après la fiche réflexe de Cybermalveillance.gouv.fr sur l'hameçonnage, que faire immédiatement après avoir communiqué des informations sur ses moyens de paiement ?

**Réponse attendue :** Faire opposition immédiatement auprès de son organisme bancaire ou financier.

**Source :** `cybermalveillance_fiche-reflexe-hameconnage_2026.pdf` — page 1

> FAITES OPPOSITION IMMÉDIATEMENT auprès de votre organisme bancaire ou financier.

---

### Q10 — factuelle, moyenne

**Question :** Selon Cybermalveillance.gouv.fr, quel renseignement faut-il vérifier dans son compte, si le site le permet, pour repérer un accès illégitime après un hameçonnage ?

**Réponse attendue :** La date et l'heure de la dernière connexion au compte.

**Source :** `cybermalveillance_que-faire-phishing_2026.html` — section 5

> vérifiez les date et heure de dernière connexion à votre compte afin de repérer si des accès illégitimes ont été réalisés.

---

### Q11 — factuelle, moyenne

**Question :** Dans la séquence de cybersécurité de 5e d'Éduscol, quel outil est conseillé pour stocker les mots de passe et dans quel but ?

**Réponse attendue :** Un gestionnaire de mots de passe, pour les stocker de manière sécurisée.

**Source :** `eduscol_sequence-cybersecurite-5e_2024.docx` — section 1

> utiliser un gestionnaire de mots de passe pour les stocker de manière sécurisée.

---

### Q12 — factuelle, moyenne

**Question :** According to RFC 6376, which DKIM canonicalization algorithm applies to the header and body when the signer does not specify one?

**Réponse attendue :** The `simple` canonicalization algorithm applies to both the header and the body.

**Source :** `ietf_rfc6376-dkim_2011.txt` — page 15

> If no canonicalization algorithm is specified by the Signer, the "simple" algorithm defaults for both header and body.

---

### Q13 — factuelle, moyenne

**Question :** According to RFC 7208, what are the two conditions that can produce an SPF result of `none`?

**Réponse attendue :** Either no syntactically valid DNS domain name can be extracted from the SMTP session for authorization, or no SPF records are retrieved from DNS.

**Source :** `ietf_rfc7208-spf_2014.txt` — page 10

> A result of "none" means either (a) no syntactically valid DNS domain name was extracted from the SMTP session that could be used as the one to be authorized, or (b) no SPF records were retrieved from the DNS.

---

### Q14 — factuelle, moyenne

**Question :** According to RFC 8617, what does the ARC-Authentication-Results header field record, and when is that assessment made?

**Réponse attendue :** It records the message authentication assessment made by an ARC-participating ADMD when the message arrives.

**Source :** `ietf_rfc8617-arc_2019.txt` — page 9

> The ARC-Authentication-Results (AAR) header field records the message authentication assessment as processed by an ARC-participating ADMD at message arrival time.

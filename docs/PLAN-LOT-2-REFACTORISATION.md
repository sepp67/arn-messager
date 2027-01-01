# Plan d'exécution — Lot 2 : refactorisation du fork ARN-Messager

| Champ | Valeur |
|---|---|
| Date de rédaction | 2026-09-28 |
| Dernière mise à jour | 2027-01-01 — clôture documentaire d'E10 (E10-CLOSE-01 : C10 `3b0c74a`, E10-R1-FINAL-01, avancement 12/19) : en-tête, §2, E10, E11, §8, §10.2 ; précédente : 2027-01-01 — alignement sur l'implémentation d'E10 (E10-R1 : D-E10-1 à D-E10-3, AUD-E10-TYPE, AUD-E10-W2, IC-3, IC-6) : en-tête, §3, §5.1, E10, E12 ; précédente : 2026-12-31 — consolidation des décisions résiduelles Q-E10-01 à Q-E10-04 et E10-DOC-01 (E10-PREP-01.2-R1) : en-tête, §1.4, E10, E11, E12, E15, E17, §7.2, §7.6 (I-10), §10.2, §10.7, §10.9, §11 ; alignement de la référence `matrix-stack-docs` sur `fb804ba` (E10-PREP-01.2-R2) : §1.4, §10.9.5 ; précédente : 2026-12-30, E10-ARCH-01 à E10-ARCH-06 (E10-PREP-01.2) |
| Statut | Plan validé — **E0 à E10 validées et clôturées** (12 étapes sur 19, 63,2 %) ; E9bis clôturée et publiée (C9bis `498de81`, commit documentaire `8f72266`) ; **E10 clôturée** (C10 `3b0c74a`, qualification E10-R1 acceptée, E10-R1-FINAL-01, option A, 2027-01-01 ; publication en attente) ; **prochaine étape : E11**, sous réserve de sa préparation et d'une autorisation explicite d'implémentation ; arbitrages ARB-E10-01 à ARB-E10-08, E10-ARCH-01 à E10-ARCH-06, Q-E10-01 à Q-E10-04 et décisions E9bis-D01 à E9bis-D05 validés |
| Commit analysé | `8705fa8840f2192ff270f795c17da695fd6f1c92` |
| Branche analysée | `lot-2-refactorisation` (identique à `master` et `upstream/master`) |
| Verdict | **GO LOT 2 SOUS CONDITIONS** (voir section 11) |

Toutes les références de lignes `arn-messager.py:NNN` visent le fichier au
commit `8705fa8`, sauf mention explicite de `upstream/testing`.

### Historique des révisions

| Date | Révision | Auteur de la décision |
|---|---|---|
| 2026-09-28 | Rédaction initiale (proposition) | — |
| 2026-11-06 | Synchronisation vérifiée par le propriétaire : `origin/lot-2-refactorisation` = HEAD = `8705fa8`, aucun commit distant en avance | Propriétaire |
| 2026-11-06 | Clôture de E0 : arbitrages A-01 à A-08 validés (§10.1), orientations P1 à P5 acceptées (§10.3), codes de sortie 0/1/2/3 confirmés (§10.4), contrat runtime à harmoniser avant E6, faux objets `matrix-nio` reportés de E1 à E3 | Propriétaire |
| 2026-11-08 | Clôture de E3 : §7.1 aligné sur le comportement caractérisé (C-04, C-05, C-17 : `sleep(3)` ; C-04, C-06, C-17 : `legacy_defect` ; C-20 : traitement complet du message ; C-21 : reformulé) ; décision sur `uv.lock` reportée à E4 | Propriétaire |
| 2026-11-08 | Arbitrages A-09 (dépendances) et A-10 (verrouillage) validés (§10.1) | Propriétaire |
| 2026-11-14 | Clôture de E5 : politique d'autorisation de `is_allowed()` validée (ports exacts, IP textuelles, casse ASCII ignorée pour l'hôte, pas de sous-domaine, entrée invalide = erreur) ; package importable mais non installable ; limites à réexaminer en E11 | Propriétaire |
| 2026-11-15 | Arbitrages D-01 à D-13 validés (§10.6) ; harmonisation du contrat runtime (§3.1, §12, §13, RT-AM-013/014/016/019/020/069), du cdc (§4.2, §12) et du préflight ; E6, E10, E11, E13, E16, §7.4 à §7.6 alignés ; retrait de `dnspython` déplacé d'E6 à E16 | Propriétaire |
| 2026-11-15 | Arbitrage D-06-C validé (domaine des ghost puppets = domaine du bot du réseau) ; point ouvert D-06 fermé ; contrat §3.1/RT-AM-052/§12/§13, cdc §2.1/§12.1, préflight et plan (E6, E11, §7.7, §10.6, §11) alignés | Propriétaire |
| 2026-11-15 | Revue documentaire finale avant E6 : B-01 (formulation D-06 alignée sur D-06-C), B-02 (`owner < technical` règle générale, 50/100 valeurs de référence), B-03 (cas des réseaux désactivés et de `shared_number`) ; RT-AM-026 `CONFIRMED` ; états P1, §10.5, L2-AM-028, §2, §10.2 et §11 actualisés | Propriétaire |
| 2026-12-03 | Arbitrages ARB-E10-01 à ARB-E10-03 validés (gestion des réseaux désactivés, §10.7), en réponse au point E9-A03 de l'audit indépendant d'E9 ; §2, §5.1, E10, E12, §7.2, §7.3, C10, S-15, §10.2 et §11 alignés ; points du §10.7.9 laissés ouverts | Propriétaire |
| 2026-12-03 | Arbitrages ARB-E10-04 à ARB-E10-08 validés (option A) et corrections DOC-E10-01 à DOC-E10-04 ; points du §10.7.9 tranchés ; nouvelle étape E9bis et commit C9bis (validation des préfixes) ; S-16 ; contrat runtime §3.1, RT-AM-051 et §13 alignés ; points résiduels R-01 et R-02 consignés (§10.7.9) | Propriétaire |
| 2026-12-03 | Références documentaires actualisées : cahier des charges, contrat runtime et préflight déplacés dans le dépôt `matrix-stack-docs` (`../8-matrix-stack-docs/`, révision `baffb5b`) ; §1.4 et §10.5 alignés ; contenu des exigences et arbitrages inchangé | Propriétaire |
| 2026-12-03 | Identités Author et Committer corrigées dans les commits du Lot 2 de `5-arn-messager` et dans le commit initial de `matrix-stack-docs` : SHA réécrits, arbres, sujets et contenu inchangés ; `8705fa8` inchangé. Références actualisées (§1.4, §2, §10.2, §10.3, §10.7, §11) : E0 `18b98b3` à E9 `c8b14ef`, consolidation `0383462`, référentiel documentaire `baffb5b` | Propriétaire |
| 2026-12-29 | Consolidation des réserves issues des journaux de reprise non versionnés (décisions CONSOL-01 à CONSOL-09) : réserves RES-E6-01 à RES-E6-05 (E6, §10.2), correction du commentaire de `pyproject.toml` reportée à E16, étude de faisabilité de l'environnement d'intégration (§7.6), écarts documentaires résiduels (§10.8). Aucune exigence, aucun arbitrage ni critère de sortie modifié ; aucune réserve résolue | Propriétaire |
| 2026-12-29 | Corrections CONSOL-R1-01 à CONSOL-R1-06 : échéances de réexamen non ratifiées de RES-E6-02 à RES-E6-05 signalées comme propositions ; statut d'E9bis précisé dans RES-E6-03 ; §7.6 (isolation du réseau NAT, contrôles `ansible-inventory` et `--syntax-check`) ; noms des fichiers de tests d'E6 et E8 ; commandes uv de référence (§7) ; ECD-02 à ECD-05 corrigés dans le préflight, ECD-01 ouvert ; identifiants ANO-01 et ECD-01 à ECD-05 ratifiés. Aucune exigence, aucun arbitrage ni critère de sortie modifié | Propriétaire |
| 2026-12-29 | Référence active du dépôt `matrix-stack-docs` actualisée (§1.4) : révision précédente `baffb5b`, nouvelle révision `d005f0a` (« docs: consolider le référentiel documentaire Matrix Stack »), qui consolide le contrat runtime (chemin relatif du plan), le README (dépôt Element Web) et le préflight (correction des écarts ECD-02 à ECD-05, §10.8). Aucune exigence normative modifiée ; mentions historiques de `baffb5b` conservées | Propriétaire |
| 2026-12-29 | Décisions E9bis-D01 (caractère d'espacement défini par `str.isspace()`) et E9bis-D02 (`runtime_contract_version` maintenu à `1`, restriction assumée pendant la construction du contrat) validées (option A) ; consolidation documentaire préalable à E9bis (E9bis.3) : statut, décisions, règles, exclusions, matrice de qualification P01 à P19, critères d'acceptation et condition de passage vers E10 (E9bis) ; S-16, §10.2, §10.7.2 et §11 alignés ; contrat runtime §3.1, RT-AM-051, RT-AM-069 et §13 alignés. ARB-E10-08 inchangé ; implémentation d'E9bis non commencée ; aucune réserve clôturée | Propriétaire |
| 2026-12-29 | Décisions E9bis-D03 (erreur d'unicité unique sur le chemin `networks`), E9bis-D04 (comparaison d'unicité limitée aux préfixes présents et individuellement valides, agrégation E6 inchangée) et E9bis-D05 (actualisation du seul commentaire obsolète de `tests/unit/test_mautrix.py`) validées (option A) ; complément documentaire E9bis.3-R1 : registre des décisions, fichiers autorisés, diagnostics, matrice (P04, P05, P09, P19 complétés ; P20 et P21 ajoutés), critères d'acceptation d'E9bis ; C9bis (§8), §10.2, §10.7.2 et §11 alignés. Contrat runtime non modifié ; implémentation d'E9bis non commencée | Propriétaire |
| 2026-12-29 | Référence active du dépôt `matrix-stack-docs` actualisée (§1.4) après le commit humain du contrat runtime consolidé (E9bis-D01, E9bis-D02) : révision précédente `d005f0a`, nouvelle révision `5ce0ef2` (« docs: préciser la validation des préfixes de commande (E9bis-D01, E9bis-D02) »). Aucune exigence normative modifiée ; mentions historiques de `d005f0a` conservées | Propriétaire |
| 2026-12-30 | Consolidation finale d'E9bis (E9bis.5-R1) : C9bis `498de81` (2026-12-29, 3 fichiers, +271/−2) enregistré ; qualification (713 tests sous Python 3.12.16 et 3.14.4, 633 tests de référence préservés, 80 cas ajoutés, `config.py` couvert à 100 %, 122 branches, P01 à P21) ; arbitrages E9bis.5-AUD-01 (option A ; AUD-E9B-OBS-01 et AUD-E9B-OBS-02), E9B-REPRISE-01 à E9B-REPRISE-03 (option A) ; qualification du code de sortie 2 et de l'arrêt avant connexion Matrix reportée à E14 ; partie `command_prefix` de RES-E6-03 traitée. §2, E6, E9bis, E14, §8, §10.2 et §11 alignés. S-06, S-16 et autres réserves inchangés ; E10 non autorisée | Propriétaire |
| 2026-12-30 | Clôture d'E9bis enregistrée : rapport E9bis.5-R1 validé, commit documentaire `8f72266`, publication vérifiée par le propriétaire (`git ls-remote`). Décisions architecturales E10-ARCH-01 à E10-ARCH-06 validées par le propriétaire (option A ; E10-ARCH-02 option C ; E10-ARCH-04 option A révision 1) et consignées (E10-PREP-01.2) : nouveau §10.9 ; E10 (périmètre, limites de la liste statique, critères E10-CA-01 à E10-CA-10), E11, E12 (arrêt au premier échec définitif, changement intentionnel), E15 et I-10 (R-02), §10.2 et §10.7.9 (R-01 résolu au plan architectural, implémentation en E11 ; R-02 ouvert opérationnellement), §10.9.3 (changements fonctionnels du Lot 3). Avancement inchangé (11/19) ; implémentation d'E10 non autorisée | Propriétaire |
| 2026-12-31 | Décisions résiduelles validées par le propriétaire (option A) et consignées (E10-PREP-01.2-R1) : Q-E10-01 (qualification répartie entre E10 et E12), Q-E10-02 (séparation stricte E10/E11 ; L2-AM-004 et L2-AM-005 transférés en E11), Q-E10-03 (exception au filtre initial de domaine des invitations limitée aux MXID exacts `networks.*.bot`), Q-E10-04 (I-10 test d'intégration transversal obligatoire avant la clôture d'E17 ; E15 rendue à son périmètre d'origine), E10-DOC-01 (clarification du contrat runtime, §3.1 et RT-AM-046, modification autorisée non commitée à cette date). §1.4, E10, E11, E12, E15, E17, §7.2, §7.6, §10.2, §10.7, §10.9, §11 alignés. Q-LOT3-01 reportée au Lot 3. Avancement inchangé (11/19) ; implémentation d'E10 non autorisée | Propriétaire |
| 2026-12-31 | Référence active du dépôt `matrix-stack-docs` actualisée (§1.4, §10.9.5) après le commit humain du contrat runtime (E10-DOC-01) : révision précédente `5ce0ef2`, nouvelle révision `fb804ba` (« docs(contract): clarify technical accounts, invitation exception and admin authorization (E10-DOC-01) »). Aucune exigence modifiée ; mentions historiques de `5ce0ef2` conservées (E10-PREP-01.2-R2) | Propriétaire |
| 2027-01-01 | Implémentation d'E10 autorisée (E10-PREP-FINAL-01) et réalisée (E10, E10-R1). Décisions du propriétaire (option A) : D-E10-1 (interface du moteur fondée sur un contexte précalculé, §3 et §5.1 alignés), D-E10-2 (choix d'implémentation IC-1 à IC-9 acceptés), D-E10-3 (artefact local `.coverage` conservé), AUD-E10-TYPE (annotations `str \| None`, union `Action`, annotations des fonctions publiques), AUD-E10-W2 (limite de l'oracle relative au compte technique Mautrix conservée ; obligation de qualification en E11), IC-6 (traitement historique d'un numéro partagé Signal absent conservé ; limite UX reportée au Lot 3). Contraintes IC-3 consignées pour E12. Exigences fonctionnelles inchangées ; avancement inchangé (11/19) jusqu'à la validation et au commit humain d'E10 | Propriétaire |
| 2027-01-01 | Clôture d'E10 : rapport E10-R1 accepté (E10-R1-FINAL-01, option A) ; commit humain C10 `3b0c74aabb70f5288c68dd6244b6aa1a7fb1f77e` (« refactor: extract pure decision functions from callbacks », parent `ce7b44e`, 6 fichiers, 1 415 insertions, 21 suppressions). Qualification acceptée : 858 tests sous Python 3.12.16 et 3.14.4 (713 tests de référence et 850 identifiants d'E10 conservés), `decisions.py` couvert à 100 % (lignes et branches), sorties du moteur identiques avant et après E10-R1. Avancement : 12/19 (63,2 %). Prochaine étape : E11, sous réserve de sa préparation et d'une autorisation explicite d'implémentation ; publication en attente (E10-CLOSE-01) | Propriétaire |

Les recommandations d'origine sont conservées dans les tableaux pour la
traçabilité ; la colonne « État » ou la mention « Décision » indique ce qui a
été validé.

---

## 1. Objet et périmètre

### 1.1 Objectif du Lot 2

Remettre en état le fork d'ARN-Messager pour qu'il puisse recevoir, au Lot 3,
le parcours de revendication par identifiant et code, **sans implémenter ce
parcours**. Concrètement, à la sortie du Lot 2 :

- le comportement historique utile est figé par des tests de caractérisation,
  puis préservé (ou modifié intentionnellement et explicitement) par la
  refactorisation ;
- le code ne contient plus aucune valeur propre à l'installation d'origine
  (`sans-nuage.fr`, résolveur DNS, préfixes `!wa`/`!sg` en dur) ;
- les MXID et domaines sont analysés structurellement, jamais par suffixe ;
- la configuration suit le schéma du contrat runtime et échoue explicitement
  si elle est invalide ;
- la session Matrix est gérée de façon non interactive, hors du fichier de
  configuration, conformément à RT-AM-020/022/044 ;
- aucun secret n'est journalisé ;
- le code asynchrone ne contient plus d'attente bloquante ;
- la logique de décision est testable sans client Matrix.

### 1.2 Éléments inclus

- Suppression des valeurs codées en dur (domaines, MXID, résolveur DNS,
  préfixes de commande des bridges).
- Analyse et validation des identifiants Matrix (MXID, nom de serveur).
- Nouveau chargement de configuration strict, aligné sur le contrat runtime
  (contrat runtime §3.1 et §12), y compris la lecture des secrets par
  fichiers montés.
- Journalisation sans secrets (filtre de rédaction, suppression des
  journalisations brutes).
- Remplacement des 7 appels `time.sleep()` par des attentes asynchrones.
- Séparation décision / exécution : fonctions pures de décision, adaptateur
  Matrix mince, constructeur de commandes Mautrix.
- Gestion de session : `SessionStore` dans `/data/session/`, login par
  fichier de mot de passe, réauthentification unique, codes de sortie.
- Démarrage propre : `asyncio.run`, arrêt sur `SIGTERM`, non-rejeu des
  événements antérieurs au démarrage.
- Gestion d'erreurs des appels Matrix existants.
- Refus explicite des salons chiffrés (décision PF-AM-011).
- Mise à jour et épinglage des dépendances, retrait du support E2EE.
- Tests de caractérisation, unitaires, asynchrones, de configuration et de
  non-divulgation ; CI minimale.
- Documentation technique de la configuration et de la session.

### 1.3 Éléments explicitement exclus

| Exclu | Lot |
|---|---|
| Commandes `!am code`, `!am codes`, `!am revoke`, `!am admin`, saisie `<identifiant> <code>` | 3 |
| Antichambres (`matrix_lobbies`), création/reconnaissance, PF-AM-013 | 3 |
| Machine à états des autorisations et des salons-portails | 3 |
| Génération d'identifiants/codes, hachage, trois tentatives, verrouillages | 3 |
| TTL, expiration et fermeture autonome des portails | 3 |
| Passage du niveau de pouvoir du propriétaire de 100 à 50 | 3 |
| Dépendance et accès PostgreSQL, migrations | 3 (migrations livrées au Lot 3/4) |
| `Dockerfile`, utilisateur non root, healthcheck, publication d'image | 4 |
| `tasks/arn_messager.yml`, templates, Vault, intégration dans le rôle | 5 |
| Pilote | 6 |
| Support E2EE (store Olm, appareils, clés) | Hors POC (PF-AM-011) |

Le Lot 2 peut **préparer une interface** pour ces éléments (par exemple
valider syntaxiquement les sections `claims`, `power_levels` et `postgresql`
de la configuration), mais n'en implémente aucun comportement.

### 1.4 Documents de référence

| Document | Emplacement | Rôle |
|---|---|---|
| Cahier des charges | `../8-matrix-stack-docs/cahier-des-charges-arn-messager.md` | Référence fonctionnelle normative (cité « cdc §N ») |
| Contrat runtime (v4, fichier nommé v3) | `../8-matrix-stack-docs/CONTRACT-ARN-MESSAGER-RUNTIME-ANSIBLE-v3.md` | Interface image ↔ Ansible (cité « RT-AM-NNN ») |
| Préflight croisé (v4, fichier nommé v3) | `../8-matrix-stack-docs/PREFLIGHT-CROISE-ARN-MESSAGER-ANSIBLE-v3.md` | Audit à vérifier (cité « PF-AM-NNN ») |

Depuis le 2026-12-03, ces trois documents sont versionnés dans le dépôt
`matrix-stack-docs` (cloné dans `../8-matrix-stack-docs/`), source de
référence des documents transversaux ; ils se trouvaient auparavant à la
racine du projet. La préparation d'E9bis s'est appuyée sur la révision
`5ce0ef2` de ce dépôt (« docs: préciser la validation des préfixes de
commande (E9bis-D01, E9bis-D02) »). Révision active depuis le 2026-12-31 :
`fb804ba43065e10f0d69fb176aa79ee5549518bc` (« docs(contract): clarify
technical accounts, invitation exception and admin authorization
(E10-DOC-01) », 2026-12-31 18:16:51 +0100, commit du propriétaire, parent
`5ce0ef2`) : clarification E10-DOC-01 du contrat runtime (§3.1, RT-AM-046 ;
comptes techniques, exception d'invitation, autorisation administrative).

Les trois documents ont été lus intégralement. Ils ne sont pas modifiés par
cette intervention (rédaction initiale du 2026-09-28). Ils ont depuis été
harmonisés le 2026-11-15 avant E6 (§10.5, §10.6). Les noms de fichiers
`…-v3.md` sont conservés ; la version documentaire fait foi par le titre
interne (v4).

---

## 2. État Git et état initial du dépôt

Les sous-sections 2.1 à 2.6 décrivent l'**état initial audité** lors de la
rédaction (2026-09-28), conservé pour la traçabilité (chemin et
environnement de l'ancien poste compris, actualisation reportée).

**État du Lot 2 au 2026-12-03, lignes E9bis et E10 actualisées le 2026-12-30, ligne E10 le 2027-01-01**
(relevé par `git log` sur `lot-2-refactorisation`) :

| Étape | Commit |
|---|---|
| E0 | `18b98b3` |
| E1 | `5261169` |
| E2 | `241cd14` |
| E3 | `feb95df` |
| E4 | `21233ad` |
| E5 | `5da2b97` |
| E6 | `8cc431b` |
| E7 | `c2b3704` |
| E8 | `b36a19a` |
| E9 | `c8b14ef` |
| E9bis | `498de81` (C9bis) ; commit documentaire `8f72266` — clôturée et publiée (2026-12-30) |
| E10 | `3b0c74aabb70f5288c68dd6244b6aa1a7fb1f77e` (C10) — clôturée (2027-01-01, E10-R1-FINAL-01) ; publication en attente |

### 2.1 Commit, branche, working tree

| Élément | Constat |
|---|---|
| Chemin | `~/Documents/repos/2-projet-matrix-stack/5-arn-messager` (conforme) |
| Commit courant | `8705fa8840f2192ff270f795c17da695fd6f1c92` — « make arn bot admin in the room (again) not sure it's needed » (2024-10-24) |
| Correspondance avec la référence `8705fa8` | **Exacte** (HEAD = référence) |
| Branche courante | `lot-2-refactorisation` — **déjà créée et déjà publiée** sur `origin` (`origin/lot-2-refactorisation` = `8705fa8`) |
| Autres branches locales | `master` (= `8705fa8`) |
| Working tree | Propre avant cette intervention (aucune modification, aucun fichier non suivi) |
| Historique | Présent, 35 commits sur `master` — résout PF-AM-001 côté bot |

### 2.2 Remotes

| Remote | URL | Branches |
|---|---|---|
| `origin` | `git@github.com:sepp67/arn-messager.git` | `master`, `lot-2-refactorisation` |
| `upstream` | `https://code.ffdn.org/arn/arn-messager.git` | `master` (= `8705fa8`), `testing`, `telegram` |

Aucun identifiant n'apparaît dans les URL.

### 2.3 Branches amont non intégrées — constat majeur

`upstream/testing` contient **31 commits absents de `master`**, du
2024-02-26 au **2026-01-28** (auteurs « gaut », « ljf », « Gredin 67 »).
Leur diff par rapport à `8705fa8` touche 425 lignes de `arn-messager.py`.
Ces commits apportent notamment :

- `a01ae4a` « rework and remove sans-nuage » ;
- un renommage des clés de configuration (`supervisor_botadmin` →
  `relaybot_admin`, `botusers` → `bot_users`, `server` → `public_baseurl`) ;
- `bffb302` « get botpassword from config at first start » (mot de passe en
  clair dans le fichier de configuration) ;
- `9f28b5b` « matrix modo level 50 » (seuil `> 49` pour les modérateurs, mais
  la promotion reste à 100) ;
- `cc2593c` « bump matrix-nio 25.2 » et retrait de `[e2e]` des dépendances
  de base ;
- de nouvelles commandes Mautrix (`create-group`, `sync-portal`,
  `sync group`, `join <lien>`) et un regex de puppet
  `@whatsapp_lid-[0-9]+`, qui suggèrent un alignement sur les bridges
  Mautrix « bridgev2 » récents ;
- mais aussi une régression de sécurité : `logger.debug(f"{room.room_id}#{event.sender}: {event.body}")`
  est réactivé (`upstream/testing:arn-messager.py:362`) et journaliserait les
  codes secrets au Lot 3.

`upstream/telegram` diverge également (ajout Telegram, 104 lignes).

Le préflight et le contrat ont été établis sur `master`. Le choix de la base
du fork est traité au point **A-01** (section 10) : il conditionne les tests
de caractérisation.

### 2.4 Fichiers suivis

```text
.gitignore                    3 lignes
LICENSE                       AGPLv3
README.md                     98 lignes — installation systemd, interactive
arn-messager.py               462 lignes — unique fichier source
arn-messager_domain.tld.yml   0 octet — exemple de configuration VIDE
requirements.txt              5 lignes
```

Il y a un seul module Python, sans package, et le nom de fichier contient un
tiret, donc il n'est pas importable par `import`.

### 2.5 Dépendances

| Dépendance | Version déclarée | Observation |
|---|---|---|
| `wheel` | non épinglée | Inutile à l'exécution |
| `PyYAML` | `==6.0` | 6.0 a des problèmes connus de construction avec Cython 3 / Python ≥ 3.12 ; 6.0.1+ requis |
| `python-olm` | non épinglée | Nécessite `libolm` (déprécié en amont) ; utile seulement pour E2EE, hors POC |
| `matrix-nio[e2e]` | `==0.20.1` | 2022 ; dernière version publiée : 0.26.0 ; `upstream/testing` utilise 0.25.2 |
| `dnspython` | `==2.3.0` | Utilisé seulement pour la découverte SRV à supprimer (L2-AM-006) |

Il n'y a ni `pyproject.toml`, ni fichier de verrouillage, ni dépendances de
développement, ni version de Python déclarée. L'environnement local dispose
de Python 3.10.12, sans `matrix-nio` installé.

### 2.6 Tests et automatisations

| Élément | Présent |
|---|---|
| Tests | Non |
| CI (`.github/`, `.gitlab-ci.yml`, `.woodpecker*`) | Non |
| `Dockerfile` | Non |
| Documentation technique | Non (seulement le `README.md`, obsolète) |
| Linter/formatter configuré | Non |

`.gitignore` contient `*.yml`, ce qui ignorerait les futurs workflows CI, le
fichier Compose et les exemples de configuration (L2-AM-002).

---

## 3. Architecture actuelle du bot

### 3.1 Point d'entrée

`arn-messager.py:462` exécute `asyncio.get_event_loop().run_until_complete(main())`
**au niveau module**, sans garde `if __name__ == "__main__"`. Importer le
fichier lance le bot. `get_event_loop()` hors boucle est déprécié depuis
Python 3.10 et échoue sur les versions récentes.

`main()` (`:411-460`) enchaîne : configuration par défaut → `parse_args()` →
`load_config()` → langue → `AsyncClient` → enregistrement des callbacks →
login ou token → `set_displayname` → `sync_forever(timeout=30000, full_state=True)`.

### 3.2 Chargement de la configuration

- `parse_args()` (`:309-336`) : `-u` fournit le MXID et dérive le chemin
  `USER_SERVER.yml` ; `-c` force le chemin ; `-v`/`-vv` configure le logging
  racine (sinon aucun `basicConfig`).
- `load_config()` (`:354-389`) : lit le YAML avec `yaml.FullLoader`, fusionne
  dans un dictionnaire par défaut. Un fichier absent est ignoré silencieusement.
  La seule validation porte sur `supervisor_botadmin`. `server` est déduit par
  une résolution DNS SRV (`search_matrix_server`, `:338-351`). `botusers` vaut
  par défaut le domaine du bot.
- Clés effectivement lues ailleurs sans validation : `botusers`,
  `supervisor_botadmin`, `whatsapp.{bot,command_prefix,puppet}`,
  `signal.{bot,command_prefix,puppet}`, `admins`, `bot_number`,
  `device_name`, `bot_name`, `lang`, `access_token`, `device_id`.

### 3.3 Authentification Matrix

- Si `access_token` est présent dans la configuration, il est injecté
  directement (`:448-453`), sans vérification (pas de `whoami`).
- Sinon, `ask_password()` (`:391-409`) demande le mot de passe par `getpass`,
  **en boucle infinie** jusqu'au succès, puis **réécrit tout le fichier de
  configuration** (`yaml.dump(config)`), `access_token` et `device_id`
  compris, avec les permissions par défaut.
- Il n'y a aucune gestion d'un token révoqué en cours de fonctionnement.

### 3.4 Traitement des événements

`Callbacks` (`:97-301`) enregistre deux callbacks :

- `invite(room, event)` sur `InviteMemberEvent` (`:115-175`) : filtre
  l'expéditeur par suffixe de domaine, rejoint le salon (3 essais), envoie
  `!wa reconnect`, puis :
  - si l'invitation vient d'un bot de bridge : `set-relay` et message
    `ask_portal_admin` (création côté WhatsApp/Signal) ;
  - sinon, si l'invitant est l'unique humain `:sans-nuage.fr` : liste des
    commandes (`ask_im`) ;
  - sinon : message en français codé en dur, puis départ et oubli du salon.
- `message(room, event)` sur `RoomMessageText` (`:178-300`) :
  - commandes réservées à un expéditeur d'un domaine `botusers` et « seul
    humain sans-nuage du salon » : `!am reset`, `!am whatsapp`,
    `!am ciao whatsapp`, `!am ping whatsapp`, `!am signal`,
    `!am unbridge signal`, `!am ciao signal`, `!am sync signal` ;
  - relais de toute commande `!wa …`/`!sg …` pour les `admins` ;
  - puis, **pour tout expéditeur** (puppet WhatsApp compris),
    `!am <mxid>` : invitation du MXID et promotion à 100 via le bridge.

### 3.5 Parsing des commandes

Il est fait par comparaison exacte de chaînes (`msg == "!am whatsapp"`) dans
une longue chaîne `if/elif`, et par une regex construite à chaud pour
`!am <mxid>` (`:262-268`), puis par des `str.replace` (`:271-275`). Aucune
fonction de parsing n'est isolée.

### 3.6 Interactions Matrix et Mautrix

| Appel | Lignes |
|---|---|
| `client.join` | `:128` |
| `client.room_send` (via `send`) | `:104-112` |
| `client.room_invite` | `:205`, `:286` |
| `client.room_leave` / `room_forget` | `:174-175` |
| `client.login`, `set_displayname`, `sync_forever` | `:397`, `:456`, `:460` |

Commandes Mautrix envoyées sous forme de messages texte :

| Commande | Préfixe | Lignes | Déclencheur |
|---|---|---|---|
| `reconnect` | `!wa` codé en dur | `:137` | Toute invitation acceptée, même Signal |
| `set-relay` | config | `:144`, `:146`, `:196`, `:215` | Invitation par un bot, `!am reset`, `!am whatsapp` |
| `create` | config | `:213` | `!am whatsapp` |
| `invite-link` | config | `:217`, `:233` | `!am whatsapp`, `!am signal` |
| `delete-portal` | config | `:222`, `:245` | `!am ciao …` |
| `ping` | config | `:227` | `!am ping whatsapp` |
| `unbridge` | config | `:240` | `!am unbridge signal` |
| `sync` | config | `:250` | `!am sync signal` |
| `set-pl <bot> 100` | `!wa` codé en dur | `:284` | `!am <mxid>` |
| `set-pl <user> 100` | `!wa` **et** `!sg` codés en dur | `:299-300` | `!am <mxid>` réussi |
| Relais brut `!wa …`/`!sg …` | — | `:253-255` | Membre de `admins` |

### 3.7 Persistance actuelle

Il n'y a aucune base de données. La seule persistance est le fichier de
configuration YAML, réécrit par le bot avec le token d'accès. L'état des
salons est lu depuis le cache de `matrix-nio` (`room.users`,
`room.power_levels`). Le jeton de synchronisation (`next_batch`) n'est pas
persisté.

### 3.8 Principaux couplages

1. `Callbacks.message` mêle parsing, autorisation (analyse des membres et
   niveaux), chaînes Mautrix, appels réseau, temporisations et messages i18n.
2. Le bloc de calcul `bots`/`users_sansnuage` est dupliqué (`:156-160` et
   `:184-189`), avec les mêmes valeurs en dur.
3. L'état global mutable `_.lang` (attribut de fonction) est utilisé par l'i18n.
4. La configuration est un `dict` libre, partagé et muté par `ask_password`.
5. Le démarrage est effectué à l'import (non testable).

---

## 4. Constats vérifiés

Légende des priorités : **P0** bloque la testabilité ou la sécurité ;
**P1** est une exigence explicite du cdc ou du contrat ; **P2** relève de la
robustesse ou de la maintenabilité ; **P3** est mineur.

Légende de vérification : **CONF** = constat du préflight confirmé ;
**INF** = infirmé ou corrigé ; **NEW** = nouveau constat ; **INT** = nécessite
un test d'intégration.

### 4.1 Tableau des constats

| ID | Priorité | Fichier ou composant | Constat vérifié | Exigence liée | Traitement proposé | Lot |
|---|---|---|---|---|---|---|
| L2-AM-001 | P0 | Dépôt / branches | **NEW** — `master` (`8705fa8`, 2024-10) a 31 commits de retard sur `upstream/testing` (2026-01), qui refond le même fichier | cdc §2.2 ; PF-AM-001 | Base arbitrée : `8705fa8`, sans fusion de `upstream/testing` (A-01, validé le 2026-11-06) | 2 (E0) |
| L2-AM-002 | P1 | `.gitignore:2` | **NEW** — `*.yml` ignore tous les YAML ; l'exemple suivi `arn-messager_domain.tld.yml` est vide (0 octet) | cdc §11 (pipeline), §13 (tests) | Remplacer par des exclusions ciblées (`/config.yml`, `/*_*.yml` locaux, `venv/`, `__pycache__/`, `.pytest_cache/`) ; supprimer l'exemple vide au profit de `config.example.yml` | 2 |
| L2-AM-003 | P0 | `arn-messager.py:462` | **NEW** — exécution à l'import, nom de fichier non importable, `get_event_loop()` déprécié | cdc §13 (tests) | Garde `__main__` immédiate, puis package importable et `asyncio.run` | 2 |
| L2-AM-004 | P1 | `Callbacks.invite:158`, `Callbacks.message:187` | **CONF** — MXID `@mautrix_admin:sans-nuage.fr` codé en dur | cdc §13 ; PF-AM §2 | Remplacer par `matrix.technical_accounts` | 2 |
| L2-AM-005 | P1 | `Callbacks.invite:159-162,171`, `Callbacks.message:188-191` | **CONF** — domaine `:sans-nuage.fr` codé en dur (filtre et message FR) | cdc §13 | Remplacer par `matrix.allowed_domains` et un message i18n | 2 |
| L2-AM-006 | P1 | `search_matrix_server:338-351`, `load_config:373-377` | **NEW** — résolveur DNS externe codé en dur `89.234.141.66`, découverte par SRV `_matrix._tcp` (qui désigne la fédération, pas l'API client), `except:` nus, appel DNS bloquant dans `main()` | cdc §12.1 ; RT-AM-041 (`homeserver_url` explicite) | Supprimer la découverte ; `matrix.homeserver_url` obligatoire (E6) ; retirer `dnspython` en E16, avec le script historique (D-08) | 2 |
| L2-AM-007 | P1 | `invite:137`, `message:284,299,300` | **NEW** — préfixes `!wa`/`!sg` codés en dur malgré `command_prefix` ; `!wa reconnect` envoyé aussi dans les salons Signal | cdc §12.1 (`command_prefix` par réseau) | Constructeur de commandes par réseau (`networks.*.command_prefix`) | 2 |
| L2-AM-008 | P0 | `invite:119`, `message:192` | **CONF** — autorisation par `event.sender.endswith(botuser)` : `@x:evilsans-nuage.fr` passe si `botusers = ["sans-nuage.fr"]` | cdc §13 (« parser les MXID ») | `parse_mxid()` puis comparaison exacte du nom de serveur à `allowed_domains` | 2 |
| L2-AM-009 | P1 | `message:262-275` | **CONF + NEW** — regex `!am @?[^ ]+[:@]{domaine} *$` : seuls les points sont échappés ; `[^ ]+` accepte `:` (`@a:b:domaine`) ; `replace("!am ", "")` remplace toutes les occurrences ; conversion « e-mail » qui remplace tous les `@` | cdc §13 | Fonction `parse_mxid()` conforme à la grammaire Matrix, avec `re.escape` et un parsing en jetons ; forme `user@domaine` conservée avec parsing strict (A-05) | 2 |
| L2-AM-010 | P2 | `load_config:379`, `search_matrix_server:339` | **NEW** — `split(':')[1]` : un nom de serveur avec port (`@bot:hote:8448`) donne `hote` | cdc §13 | Découpage sur le premier `:` via `parse_mxid()` | 2 |
| L2-AM-011 | P2 | `invite:160`, `message:189` | **NEW + INT** — `re.match(puppet)` non ancré en fin, recompilé à chaque utilisateur et à chaque message ; clé `puppet` au lieu de `puppet_regex` ; motif historique `@whatsapp_[0-9]+` probablement obsolète (bridgev2 : `@whatsapp_lid-…`, cf. `upstream/testing`) | cdc §12.1 ; RT-AM-052 ; PF-AM-007 | Compiler une fois au chargement (E6) ; appliquer `re.fullmatch` au localpart après `parse_mxid` et contrôle du domaine du bot du réseau (D-06, D-06-C, E11) ; valeur réelle validée au Lot 3 | 2 (mécanisme) / 3 (valeur) |
| L2-AM-012 | P1 | `invite:138,173`, `message:206,212,214,216,285` | **CONF, compte corrigé** — **7** appels `time.sleep()` (le préflight en annonçait 4), jusqu'à 16 s de blocage de la boucle pour `!am whatsapp` | cdc §13 ; PF-AM-008 | Attentes `asyncio.sleep` exécutées par l'adaptateur ; délais en constantes nommées | 2 |
| L2-AM-013 | P2 | `nio.AsyncClient.sync_forever` | **NEW + INT** — `matrix-nio` attend les callbacks séquentiellement pendant la synchronisation : même avec `asyncio.sleep`, un traitement long retarde les suivants | cdc §13 | Documenter ; ne pas paralléliser au Lot 2 ; remplacer les délais fixes par l'attente des réponses du bot de bridge au Lot 3 si PF-AM-007 le permet | 2 (doc) / 3 |
| L2-AM-014 | P1 | `load_config:354-389` | **CONF** — seule `supervisor_botadmin` est validée ; `KeyError` différés (`whatsapp`, `signal`, `admins`, `bot_number`) ; fichier absent ignoré ; fichier vide → `AttributeError` ; `FullLoader` ; clés inconnues acceptées | cdc §13 ; RT-AM-018/019 | Chargeur strict (`yaml.safe_load`, dataclasses figées, erreurs agrégées, sortie non nulle) | 2 |
| L2-AM-015 | P1 | Schéma de configuration | **NEW** — le schéma actuel (`supervisor_botadmin`, `server`, `botusers`, `bot_number`, `whatsapp.puppet`…) diffère du schéma du contrat runtime §12 (`matrix.*`, `secrets.*`, `networks.*`, `claims.*`, `power_levels.*`, `postgresql.*`) ; `bot_name`, `lang`, `device_name` n'existent pas dans le contrat | RT-AM-014/015/017 | Adopter le schéma du contrat ; clés supplémentaires regroupées dans une section optionnelle `bot.*` (A-04) ; sections `claims`, `power_levels`, `postgresql` validées mais inutilisées | 2 |
| L2-AM-016 | P0 | `ask_password:405-409` | **NEW** — le bot réécrit tout le fichier de configuration avec `access_token` et `device_id` en clair, sans écriture atomique ni permissions restreintes | RT-AM-022/024 ; PF-AM-010 (config immuable, session 0600 dans `/data/session/`) | `SessionStore` dédié : écriture atomique (fichier temporaire + `os.replace`), 0600/0700 ; configuration jamais écrite | 2 |
| L2-AM-017 | P1 | `ask_password:391-403` | **CONF** — login interactif `getpass`, boucle infinie sans délai en cas d'échec | cdc §10, §11 ; RT-AM-020/044 | Login non interactif depuis `secrets.matrix_password_file`, une tentative, code de sortie non nul | 2 |
| L2-AM-018 | P1 | `ask_password:403` | **INF partiel** — `logger.debug(resp)` n'est atteint que si `resp` n'est **pas** un `LoginResponse` (donc `LoginError`, sans token) ; le risque d'écrire un token dans les journaux ne vient pas de là mais du fichier de configuration (L2-AM-016) et du niveau DEBUG global (L2-AM-027) | cdc §13 ; RT-AM-025/066 ; PF-AM-009 | Supprimer quand même la journalisation d'objets bruts ; ne journaliser que `status_code`/`errcode` | 2 |
| L2-AM-019 | P1 | `message:258` (commenté) et `upstream/testing:362` | **NEW** — la journalisation de `event.body` est commentée sur `master` mais réactivée sur `testing` ; au Lot 3 elle exposerait les codes secrets | cdc §5.3 (« ne journalise jamais un code secret complet ») ; RT-AM-067 | Interdire la journalisation du corps des messages ; test de non-divulgation | 2 |
| L2-AM-020 | P1 | `invite:127-134`, `message:205-213`, `send:104-112`, `main:456,460` | **INF partiel + NEW** — le préflight ne cite que `RoomInviteError:287` ; en réalité, trois cas sont gérés (`JoinError:129`, `RoomInviteError:208`, `:287`), mais : après un échec de `join`, le code continue d'envoyer des messages ; après un échec d'invitation du bot WhatsApp, `create` est quand même envoyé ; les résultats de `room_send`, `room_leave`, `room_forget` et `set_displayname` sont ignorés ; `ARNMessagerError` n'est pas interceptée | cdc §13 | Adaptateur qui vérifie chaque réponse `nio`, arrête la séquence sur erreur et journalise sans secret | 2 |
| L2-AM-021 | P1 | `main:441-460` | **NEW + INT** — les callbacks sont enregistrés avant la première synchronisation et `next_batch` n'est pas persisté : à chaque redémarrage, la timeline récente des salons rejoints est probablement relivrée aux callbacks, ce qui rejouerait les commandes `!am` (réinvitations, `create`, `set-pl`) | cdc §4.5 (reprise sûre), critère 11 | Ignorer les événements antérieurs au démarrage (synchronisation initiale sans callbacks, ou filtre par `server_timestamp`) ; option : persister `next_batch` dans `/data/session/` | 2 |
| L2-AM-022 | P2 | `message:178-300` | **NEW** — un seul bloc mêle parsing, autorisation, chaînes Mautrix, appels réseau, temporisations et messages | cdc §15 lot 2 (« séparation métier/Matrix/stockage ») | Fonctions de décision pures qui renvoient des `Action` ; exécution par un adaptateur | 2 |
| L2-AM-023 | P2 | `_:80-90`, `main:431-435` | **NEW** — état global `_.lang` ; `EXT_TO_LANG` non défini (`NameError` latent, masqué parce que `lang` a toujours une valeur par défaut) ; traduction `help`, `DEFAULT_MAUTRIX_BOT`, `DEFAULT_ANSWER_USERS`, `Callbacks.config_path`, `config['ask_portal_admin']` inutilisés ; `admins` calculé sans être utilisé dans `invite:156` | cdc §13 | Objet `Translator` injecté ; suppression du code mort ; branche d'extension de domaine supprimée | 2 |
| L2-AM-024 | P1 | `requirements.txt`, `main` | **CONF** — `matrix-nio[e2e]` et `python-olm` sont déclarés mais le store n'est jamais configuré ; les messages chiffrés arrivent en `MegolmEvent` et sont ignorés en silence | PF-AM-011 (E2EE hors POC, refus explicite) ; RT-AM-028 | Retirer `[e2e]`/`python-olm` ; callback `MegolmEvent` et détection `room.encrypted` → refus explicite, aucune commande traitée | 2 |
| L2-AM-025 | P1 | `requirements.txt` | **CONF + NEW** — `matrix-nio==0.20.1` ancien, `PyYAML==6.0` fragile, `wheel` inutile, `dnspython` à retirer, aucune version de Python déclarée, aucune dépendance de test | cdc §11, §13 | `pyproject.toml` ; dépendances épinglées (`matrix-nio` 0.25.x/0.26.x, `PyYAML>=6.0.1`) ; extras `test` ; version de Python selon A-06 | 2 |
| L2-AM-026 | P2 | `main` | **NEW** — pas de gestion de `SIGTERM`, `client.close()` n'est jamais appelé | RT-AM-011 (TO_VALIDATE) | `asyncio.run` ; gestionnaire `SIGTERM`/`SIGINT` → arrêt de la synchronisation, fermeture du client, sortie 0 | 2 |
| L2-AM-027 | P1 | `parse_args:323-326` | **NEW** — `basicConfig` au niveau racine : `-vv` active le DEBUG de `nio`/`aiohttp` (requêtes/réponses possibles) ; aucun format ; sans `-v`, niveau WARNING | cdc §13 ; RT-AM-063/064/066 | Configuration de logging dédiée : `nio`/`aiohttp` plafonnés à INFO ; filtre de rédaction (tokens `syt_…`, `Authorization`, clés `password`/`access_token`) | 2 |
| L2-AM-028 | P2 | `parse_args:309-336` | **NEW** — `-u` dérive un chemin de configuration depuis le MXID ; chemin par défaut `config.yml` dans le répertoire courant | RT-AM-014 (`/data/config.yml`, PROPOSED à la rédaction) vs PF-AM-010 (`/config/config.yml`, CONFIRMED) — écart documentaire résolu le 2026-11-15 : RT-AM-014 `CONFIRMED` sur `/config/config.yml` | `--config` avec le chemin par défaut arbitré (A-03, `/config/config.yml`) ; retrait de `-u` (E14) | 2 |
| L2-AM-029 | P1 | `main`, `load_config` | **NEW** — aucun code de sortie défini : une configuration invalide produit une trace Python (code 1 par accident) | RT-AM-013 (TO_VALIDATE) | Codes validés le 2026-11-06 (§10.4) : 0 arrêt normal, 1 erreur inattendue, 2 configuration invalide, 3 échec d'authentification ; reportés dans le contrat (RT-AM-013) le 2026-11-15 | 2 |
| L2-AM-030 | P2 | Commandes Mautrix (§3.6) | **CONF + INT** — les commandes `create`, `invite-link`, `delete-portal`, `unbridge`, `ping`, `sync` et `set-pl` existent bien (déclenchées par un humain) ; `upstream/testing` utilise `create-group`, `sync-portal` et `sync group`, signe d'une évolution des bridges ; le rôle déploie `dock.mau.dev/mautrix/{whatsapp,signal}:latest` | PF-AM-007 ; RT-AM-055 | Centraliser les chaînes sans les modifier ; compatibilité vérifiée avant le Lot 3 | 2 (centralisation) / 3 (validation) |
| L2-AM-031 | P2 | `message:261-300` | **NEW** — `!am <mxid>` est accessible à **tout** expéditeur du salon, puppets WhatsApp/Signal compris (c'est le parcours historique `ask_portal_admin`) : un correspondant externe peut faire inviter n'importe quel MXID d'un domaine autorisé avec le niveau 100 | cdc §4 (remplacé par identifiant + code), §7.1 (niveau 50) | Caractériser tel quel au Lot 2 ; remplacement au Lot 3 (A-02) | 3 |
| L2-AM-032 | P1 | `message:299-300` | **CONF** — promotion du propriétaire à 100 via `set-pl` | cdc §7.1 ; PF-AM §2 (BLOQUANT Lot 3) | D-01 : `power_levels.owner` (50) validé en E6 mais **non utilisé** au Lot 2 ; promotion historique à 100 conservée par une constante nommée (E10) ; passage à 50 dans le parcours de revendication du Lot 3 | 3 |
| L2-AM-033 | P2 | `message:194-199`, `:253-255` | **NEW** — `!am reset` n'exige pas `allowed` et vise toujours WhatsApp ; le relais `!wa`/`!sg` des `admins` lève `KeyError` si `admins` est absent | cdc §7.2 | Caractériser ; `admins` par défaut `[]` ; le sort des commandes historiques relève de A-02 | 2 |
| L2-AM-034 | P3 | `invite:171`, `TRANSLATIONS` | **NEW** — message français codé en dur hors i18n, mentionnant `@sans-nuage.fr` | cdc §13 | Nouvelle clé de traduction paramétrée | 2 |
| L2-AM-035 | P2 | `README.md` | **NEW** — installation systemd, login interactif, `sans-nuage.fr` | cdc §10 (documentation de session) | Réécriture minimale et `docs/CONFIGURATION.md` + `docs/SESSION.md` | 2 (doc) / 4 (conteneur) |
| L2-AM-036 | P3 | `invite:156`, `message:184`, `:232` | **NEW** — « admin » signifie niveau ≥ 100 lu dans le cache `nio`, qui peut être obsolète juste après une jonction | cdc §7 | Caractériser ; seuil lu depuis `power_levels.technical` | 2 / 3 |
| L2-AM-037 | P3 | `LICENSE` | **NEW** — AGPLv3 : la publication d'une image implique de rendre le source disponible | cdc §11 | Conserver la licence et les en-têtes ; rappel pour le Lot 4 | 4 |
| L2-AM-038 | — | `requirements.txt` | **CONF** — aucune dépendance PostgreSQL | cdc §9 | Rien au Lot 2 | 3 |
| L2-AM-039 | — | Commandes `!am code…` | **CONF** — absentes | cdc §4, §8 | Rien au Lot 2 | 3 |

**Total : 39 constats**, dont 32 relèvent (au moins en partie) du Lot 2.

### 4.2 Synthèse par catégorie de vérification

| Catégorie | Constats |
|---|---|
| Confirmés (préflight) | 004, 005, 008, 009, 012 (compte corrigé : 7 au lieu de 4), 014, 017, 024, 025, 030, 032, 038, 039 |
| Infirmés ou corrigés | 012 (nombre de `sleep`), 018 (`logger.debug(resp)` ne peut pas contenir de token), 020 (trois cas d'erreur gérés, pas un seul) |
| Nouveaux | 001, 002, 003, 006, 007, 010, 011, 013, 015, 016, 019, 021, 022, 023, 026, 027, 028, 029, 031, 033, 034, 035, 036, 037 |
| Nécessitent un test d'intégration | 011 (motifs des puppets), 013 (séquencement des callbacks), 021 (rejeu au redémarrage), 030 (commandes Mautrix), comportement de `sync_forever` sur token révoqué (RT-AM-044) |

---

## 5. Architecture cible limitée au Lot 2

L'objectif est minimal : un petit package Python, sans framework
supplémentaire, sans persistance métier. Chaque module a une responsabilité
unique et testable.

```text
pyproject.toml
config.example.yml
src/arn_messager/
  __init__.py
  __main__.py        CLI : arguments, logging, asyncio.run, signaux, codes de sortie
  config.py          chargement YAML strict → dataclasses figées ; lecture des fichiers secrets à la demande
  mxid.py            parse_mxid(), validation du nom de serveur, appartenance à allowed_domains
  logs.py            configuration du logging, filtre de rédaction des secrets
  i18n.py            Translator (langue injectée, sans état global)
  mautrix.py         construction des commandes par réseau (préfixe, verbe, arguments) ; délais nommés
  actions.py         dataclasses figées : Join, Leave, Forget, SendText, SendBridgeCommand, Wait, Invite ; union Action
  decisions.py       fonctions pures : on_invite(config, InviteContext) / on_message(config, MessageContext) → list[Action]
  matrix_gateway.py  adaptateur mince sur nio.AsyncClient : exécute les actions, vérifie les réponses
  session.py         SessionStore : lecture/écriture atomique de /data/session (0600/0700)
  auth.py            stratégie de connexion : session valide → login par fichier → une seule réauthentification
  bot.py             assemblage : callbacks nio → contexte → decisions → gateway ; filtre de démarrage
tests/
  legacy/            tests de caractérisation sur arn-messager.py (supprimés en fin de lot)
  unit/              mxid, config, i18n, mautrix, decisions, session, logs
  async/             gateway, auth, bot (AsyncMock de nio)
  security/          non-divulgation des secrets
  fixtures/          configurations valides et invalides
arn-messager.py      supprimé en fin de lot, sans shim (A-07)
```

### 5.1 Responsabilités

- **`decisions.py`** est le cœur testable (interface alignée le 2027-01-01,
  D-E10-1). `on_invite(config, context: InviteContext)` et
  `on_message(config, context: MessageContext)` reçoivent la configuration
  validée (`Config`, E6) et un contexte immuable portant les résultats des
  contrôles d'identification, d'autorisation et de parsing (Q-E10-02), et
  renvoient une liste statique et ordonnée d'`Action` (`list[Action]`,
  E10-ARCH-01), union des sept dataclasses d'`actions.py` sans classe de
  base commune. Le moteur n'analyse ni n'identifie rien lui-même : en E10,
  ces contrôles restent ceux du script historique ; leur calcul à partir du
  salon et de l'événement est introduit par E11 (identification,
  autorisation, parsing) et assemblé par E12 (`bot.py`). Il n'importe pas
  `nio`. Les délais de bridge y sont des `Wait(seconds)` explicites, ce qui
  permet de vérifier la séquence sans attendre. Il contrôle l'activation des
  réseaux (`networks.*.enabled`) **avant** de produire les actions
  correspondantes : aucune action destinée à un bridge désactivé (§10.7,
  ARB-E10-01 à ARB-E10-03).
- **`mautrix.py`** construit les chaînes de commandes à partir de la
  configuration d'un réseau, sans décider de leur autorisation ni de leur
  exécution (E9).
- **`matrix_gateway.py`** exécute les actions dans l'ordre : `Wait` devient
  `asyncio.sleep`, et chaque réponse `nio` est contrôlée. Une erreur
  interrompt la séquence et est journalisée sans secret. Les commandes
  éventuellement produites lors de la gestion des erreurs sont soumises aux
  mêmes contraintes d'activation (§10.7.3).
- **`auth.py`** implémente exactement RT-AM-044 : session valide (vérifiée par
  `whoami`) → token réutilisé et mot de passe jamais lu ; session absente →
  login avec le fichier secret puis écriture atomique ; token invalide en
  cours de fonctionnement → état non prêt, **une** réauthentification, sinon
  sortie avec le code 3.
- **`bot.py`** n'enregistre les callbacks qu'après une synchronisation
  initiale, ou ignore les événements antérieurs au démarrage (L2-AM-021). Il
  expose un petit objet d'état (dernière synchronisation réussie, session
  prête) qui servira au healthcheck du Lot 4, sans l'implémenter.

### 5.2 Points d'extension préparés pour le Lot 3 (sans implémentation)

- `decisions.py` accueillera les commandes `!am code/codes/revoke/admin`
  comme de nouvelles fonctions pures.
- `config.py` valide déjà `claims`, `power_levels` et `postgresql`.
- La dépendance PostgreSQL (`asyncpg` ou `psycopg`) sera ajoutée au Lot 3,
  derrière une interface de stockage définie à ce moment-là, pas avant.
- Changements fonctionnels décidés pour le Lot 3 (syntaxe canonique stricte
  des commandes et indications données aux utilisateurs, E10-ARCH-04 et
  E10-ARCH-06) : §10.9.3.

### 5.3 Ce que le Lot 2 ne fait pas

Pas d'injection de dépendances par framework, pas de bus d'événements, pas de
plugins, pas de parallélisation des callbacks, pas de base de données.

---

## 6. Plan d'exécution ordonné

Les commits C1 à C17 sont les commits prévus par le plan, un par étape (E1
à E17). Une étape peut exceptionnellement nécessiter plusieurs commits
atomiques ; ils sont alors proposés par Claude et exécutés exclusivement par
l'utilisateur humain (voir §8). Une étape n'est engagée que si les tests de
l'étape précédente passent.

### E0 — Arbitrages préalables (sans commit de code) — **VALIDÉE le 2026-11-06**

- **Objectif** : lever A-01 (base du fork), A-03 (chemin de configuration),
  A-04 (clés optionnelles), A-06 (version de Python) ; prendre acte de A-02,
  A-05 et A-07.
- **Fichiers** : ce document uniquement (consignation des décisions).
- **Prérequis** : validation de ce plan.
- **Critère de validation** : décisions consignées dans ce document ;
  report dans le contrat runtime avant E6 (§10.5).
- **Résultat** : A-01 à A-08 validés (§10.1) ; orientations P1 à P5
  acceptées (§10.3) ; codes de sortie confirmés (§10.4). Le risque d'origine
  (rejouer E2 et E3 si `upstream/testing` était retenu) est levé par A-01.

### E1 — Outillage de test et `.gitignore`

- **Objectif** : pouvoir exécuter `pytest` sans modifier le comportement.
- **Fichiers** : `.gitignore`, `pyproject.toml` (métadonnées,
  `requires-python = ">=3.10"` selon A-06, extras `test` : `pytest`,
  `pytest-asyncio` ; dépendances d'exécution **inchangées** à ce stade),
  `tests/conftest.py` minimal, **sans** faux objets `matrix-nio` (reportés
  en E3, décision du 2026-11-06).
- **Modifications** : `.gitignore` ciblé (L2-AM-002).
- **Prérequis** : E0.
- **Tests** : un test trivial de collecte ; `python -m compileall arn-messager.py`.
- **Validation** : `pytest` est vert ; `git status` montre que les fichiers
  YAML d'exemple ne sont plus ignorés.
- **Risques** : faibles.
- **Dépendances** : aucune.
- **Commit** : C1.

### E2 — Garde d'import

- **Objectif** : rendre `arn-messager.py` chargeable par les tests
  (L2-AM-003) sans rien changer d'autre.
- **Fichiers** : `arn-messager.py` (dernière ligne sous
  `if __name__ == "__main__":`).
- **Tests** : chargement via `importlib.util.spec_from_file_location` sans
  exécution de `main()`.
- **Validation** : le diff fait deux lignes ; le lancement manuel reste
  identique.
- **Risques** : nuls.
- **Commit** : C2.

### E3 — Tests de caractérisation de l'existant

- **Objectif** : figer le comportement historique avant toute refactorisation.
- **Fichiers** : `tests/conftest.py` (ajout des faux objets `matrix-nio` :
  `Room`, événements, réponses ; reportés de E1, décision du 2026-11-06),
  `tests/legacy/test_invite.py`, `test_message.py`, `test_config.py`,
  `test_i18n.py`, `test_login.py`.
- **Méthode** : `AsyncClient` remplacé par un `AsyncMock` qui enregistre les
  appels ; `sleep` du module remplacé par un enregistreur ; configuration
  équivalente à l'installation d'origine (`sans-nuage.fr`) ; assertions sur la
  **séquence exacte** d'appels (`room_send` avec corps, `room_invite`,
  `room_leave`, `room_forget`) et sur les délais demandés.
- **Scénarios minimaux** (voir section 7.1) : 20 à 25 cas, y compris les
  défauts connus. Ces derniers sont marqués `@pytest.mark.legacy_defect` et
  documentés : ils seront inversés par le commit qui corrige le défaut.
- **Validation** : tous les tests sont verts contre `8705fa8` + E2.
- **Risques** : faux objets trop éloignés de l'API réelle de `matrix-nio`,
  couverts par le test d'import d'E4 et par I-1. (Le risque d'origine,
  caractériser une base abandonnée, est levé par A-01.)
- **Commit** : C3.

### E4 — Dépendances

- **Objectif** : sortir de `matrix-nio` 0.20.1 et de l'E2EE avant d'écrire du
  nouveau code (L2-AM-024, L2-AM-025).
- **Fichiers** : `pyproject.toml` (dépendances d'exécution), `uv.lock`
  (versions exactes), `requirements.txt` (export généré), test d'import.
- **Prérequis** : levés le 2026-11-08 par A-09 (`requirements.txt` généré
  depuis `pyproject.toml`) et A-10 (`uv.lock` versionné).
- **Modifications** : `matrix-nio` 0.25.x/0.26.x sans `[e2e]`,
  `PyYAML>=6.0.1,<7`, retrait de `python-olm` et `wheel` ; `dnspython`
  conservé tant que le script historique en dépend, retrait en E16 (D-08,
  2026-11-15 ; initialement prévu en E6).
- **Tests** : les tests de caractérisation doivent rester verts ; test
  d'import de `nio` et des classes utilisées (`AsyncClient`, `LoginResponse`,
  `RoomMessageText`, `InviteMemberEvent`, `JoinError`, `RoomInviteError`,
  `MegolmEvent`).
- **Validation** : installation propre dans un venv neuf sans `libolm`.
- **Risques** : changement d'API de `nio` non couvert par les mocks. On les
  détecte par le test d'intégration I-1 (section 7.6) avant la fin du lot.
- **Commit** : C4.

### E5 — Package et analyse des MXID

- **Objectif** : créer `src/arn_messager/` et le premier module pur (L2-AM-008,
  009, 010).
- **Fichiers** : `src/arn_messager/__init__.py`, `mxid.py`,
  `tests/unit/test_mxid.py`.
- **Modifications** : `parse_mxid(s) -> Mxid(localpart, server_name)` selon la
  grammaire Matrix (localpart `[a-z0-9._=\-/+]`, nom de serveur avec port
  optionnel, IPv6 entre crochets) ; `is_allowed(mxid, allowed_domains)` par
  égalité exacte, insensible à la casse pour le nom d'hôte.
- **Tests** : table de cas valides et invalides, notamment
  `@x:evilsans-nuage.fr`, `@a:b:domaine`, `@bot:hote:8448`, espaces, chaînes
  vides et Unicode.
- **Validation** : couverture ≥ 95 % du module.
- **Risques** : trop de rigueur, qui rejetterait des MXID historiques
  (localparts majuscules). À documenter.
- **Arbitrages validés (2026-11-14)** — choix du projet pour `is_allowed()`,
  à distinguer de la spécification Matrix :
  - *Exigence du protocole Matrix* : un MXID a la forme
    `@localpart:server_name`, où `server_name` = nom d'hôte (DNS, IPv4 ou
    IPv6 entre crochets) suivi d'un port optionnel.
  - *Choix du projet* (la spécification ne fixe pas de règle d'autorisation) :
    1. ports comparés exactement : `example.org` et `example.org:8448` sont
       distincts ;
    2. adresses IPv4 et IPv6 comparées textuellement, sans normalisation de
       leur représentation (`[2001:db8::1]` ≠ `[2001:db8:0:0::1]`) ;
    3. noms d'hôte comparés sans tenir compte de la casse ASCII ;
    4. aucun sous-domaine autorisé implicitement, aucune comparaison par
       suffixe ;
    5. toute entrée invalide de `allowed_domains` provoque une erreur
       explicite (une chaîne seule au lieu d'une liste aussi).
- **Packaging** : `src/arn_messager/` est importable par les tests grâce à
  `pythonpath = ["src"]` (configuration pytest) ; il n'est **pas encore
  installable** (aucun backend de build, projet virtuel pour uv). La décision
  de packaging est reportée à l'étape qui crée le point d'entrée.
- **Limites à réexaminer en E11** : voir E11.
- **Commit** : C5.

### E6 — Configuration stricte (schéma du contrat)

- **Objectif** : L2-AM-006, 014, 015, 028 (partie chemin).
- **Fichiers** : `config.py`, `config.example.yml`,
  `tests/unit/test_config_loader.py`, `tests/fixtures/*.yml`.
- **Référence normative** : schéma et règles du contrat runtime §3.1
  (arbitrages D-01 à D-13, §10.6). Le plan ne les duplique pas.
- **Modifications** : `yaml.safe_load` ; dataclasses figées `MatrixConfig`,
  `SecretsConfig`, `NetworkConfig`, `ClaimsConfig`, `PowerLevelsConfig`,
  `PostgresConfig`, `BotConfig`, `Config` ; toutes les erreurs agrégées dans
  une seule `ConfigError` ; en particulier :
  - `runtime_contract_version` obligatoire, égal à l'entier `1` (D-03) ;
  - clés inconnues refusées à tous les niveaux (A-08) ; `null` refusé pour
    une clé facultative présente ; booléens refusés comme entiers ;
  - `matrix.mxid`, `admins`, `technical_accounts`, `networks.*.bot` par
    `parse_mxid` ; `allowed_domains` non vide, entrées validées par les
    règles d'E5 (D-13) ;
  - `matrix.homeserver_url` : `http` ou `https` explicite, hôte et port
    valides, sans identifiants, requête ni fragment ; aucune connexion
    (D-07) ;
  - `networks` : clés `whatsapp`/`signal`, au moins un réseau activé, seul
    `enabled` exigé pour un réseau désactivé, `shared_number` vide admis
    (D-05) ; `networks.*.bot` validé par `parse_mxid` et `puppet_regex`
    **compilé** seulement — sans accès réseau, sans interroger les bridges,
    sans tester l'existence de puppets ; la reconnaissance des ghost puppets
    relève d'E11 (D-06, D-06-C) ;
  - `claims` : entiers ≥ 1, TTL > 0, aucune borne maximale ;
    `identifier_alphabet` facultatif, défaut cdc §4.2, caractères ASCII
    distincts, au moins 2 (D-04) ;
  - `power_levels.owner < power_levels.technical` (D-01) : règle générale,
    50 et 100 étant les valeurs de la configuration de référence et non des
    valeurs imposées ; `owner` n'est pas utilisé au Lot 2 ;
  - `postgresql.sslmode` dans la liste libpq (§3.1 du contrat) ;
  - `bot.*` facultatif : `display_name` et `device_name` par défaut
    `ARN-Messager`, `lang` par défaut `en_US`, valeurs admises `en_US` et
    `fr_FR` (D-09 à D-11) ;
  - chemins `secrets.*` : syntaxe seulement (absolus, non vides), **ni
    existence ni lisibilité vérifiées** (D-02) ;
  - messages d'erreur : chemin YAML et contrainte attendue, jamais la valeur
    fournie ; les exceptions du parseur YAML sont converties sans reprendre
    leur texte (D-13) ;
  - aucune découverte DNS dans le nouveau code ; `dnspython` reste installé
    pour le script historique jusqu'à E16 (D-08).
- **Hors E6** : profil Matrix (`display_name`), traductions, session et
  `device_id` (E13), reconnaissance des puppets (E11), usage de
  `power_levels.owner` (Lot 3).
- **Tests** : configuration valide minimale, configuration complète du
  contrat runtime §12, valeurs par défaut de `bot.*` et
  `identifier_alphabet`, chacune des erreurs du §3.1 (dont
  `runtime_contract_version` absente, autre valeur, de type booléen ou
  chaîne ; `allowed_domains: []` ; réseau inconnu ; `null` sur une clé
  facultative ; URL avec identifiants, requête ou fragment), fichier absent,
  fichier vide, YAML invalide, clé inconnue, aucun réseau activé ; un chemin
  de secret inexistant est **accepté** au chargement. Niveaux de pouvoir :
  50/100 accepté, autre couple respectant `owner < technical` accepté,
  `owner == technical` et `owner > technical` refusés. Réseaux (D-05),
  cas déterministes :

  | Cas | Attendu |
  |---|---|
  | Réseau activé, tous les champs obligatoires valides | Accepté |
  | Réseau activé sans `bot`, `command_prefix` ou `puppet_regex` | Refusé (chemin YAML du champ manquant) |
  | Réseau désactivé avec seulement `enabled: false` | Accepté |
  | Réseau désactivé avec des champs présents et valides | Accepté |
  | Réseau désactivé avec un champ présent mais invalide (MXID, regex, type) | Refusé |
  | `shared_number: ""` | Accepté |
  | `shared_number` absent | Accepté, sans valeur par défaut normative (représentation interne : détail d'implémentation d'E6) |
  | Tous les réseaux désactivés | Refusé |
  | Réseau inconnu (par exemple `telegram`) | Refusé |
  | `enabled` absent ou non booléen | Refusé |

  Les messages d'erreur ne contiennent ni les valeurs fournies ni le contenu
  d'un secret, y compris pour une clé inconnue portant une valeur sensible.
- **Validation** : l'exemple du contrat runtime §12 se charge sans erreur,
  sans qu'aucun fichier secret n'existe.
- **Prérequis** : contrat runtime harmonisé le 2026-11-15 (§10.5),
  **sous réserve de la revue du propriétaire** ; valeurs par défaut de
  `bot.*` documentées (D-09 à D-11).
- **Risques** : écart entre le schéma retenu et le template Ansible du Lot 5,
  couvert par les règles de génération du contrat runtime §13.
- **Dépendances** : E5.
- **Commit** : C6.
- **Réserves ouvertes** (consignées le 2026-12-29, CONSOL-01 et CONSOL-02) :
  constats du rapport d'implémentation d'E6 (2026-11-15, « points normatifs
  sur lesquels le contrat est muet ») et de l'audit indépendant d'E6,
  vérifiés le 2026-12-29 sur le code de `8cc431b` (`config.py` inchangé
  depuis) avec PyYAML 6.0.3. Leur consignation ne modifie aucun
  comportement du chargeur. Elles sont hors du périmètre d'E9bis, à
  l'exception de la part de RES-E6-03 déjà couverte par ARB-E10-08.
  Seule l'échéance de RES-E6-01 a été fixée par le propriétaire
  (CONSOL-01) ; les échéances de réexamen marquées « proposition » ne sont
  pas ratifiées et ne créent aucune obligation.

  | ID | Objet | Constat | Nature | Couverture existante | Statut et réexamen |
  |---|---|---|---|---|---|
  | RES-E6-01 | Clés YAML dupliquées | `yaml.safe_load` accepte les clés dupliquées, à tous les niveaux ; la dernière valeur écrase les précédentes sans erreur (exemple vérifié : une seconde clé `enabled: false` dans `networks.signal` désactive ce réseau). Le contrat §3.1 ne l'interdit pas ; un rejet demanderait un chargeur sur mesure. Origine : observation A-02 de l'audit indépendant d'E6, distincte de l'arbitrage A-02 du §10.1 (commandes historiques) | Comportement non spécifié par le contrat ; qualification (défaut ou comportement accepté) à arbitrer | Aucune | **Ouverte — arbitrage nécessaire**, avant la stabilisation définitive du chargeur de configuration. Consigne de l'audit : ne pas modifier le chargeur sur ce point avant arbitrage |
  | RES-E6-02 | Booléens selon YAML 1.1 | PyYAML applique la résolution YAML 1.1 : `yes`, `no`, `on`, `off` non quotés sont lus comme des booléens, donc acceptés pour `networks.*.enabled` ; les mêmes mots entre guillemets sont refusés (« booléen attendu », déjà testé) | Durcissement facultatif ; comportement conforme au contrat actuel, muet sur ce point | Aucune | Ouverte — à arbitrer ; proposition de réexamen, non ratifiée : conjointement avec RES-E6-01 (comportements du parseur YAML et non des règles du §3.1) |
  | RES-E6-03 | Chaînes composées uniquement d'espacements | « Non vide » est appliqué au sens strict : une chaîne faite seulement d'espaces est acceptée par les champs validés comme chaîne non vide (`networks.*.command_prefix`, `postgresql.host`, `postgresql.database`, `postgresql.user`, `bot.display_name`, `bot.device_name`) ; vérifié pour `command_prefix` et `bot.display_name` | Durcissement facultatif pour les champs autres que `command_prefix` | Pour `networks.*.command_prefix` : ARB-E10-08 et E9bis-D01, implémentés et qualifiés par C9bis (`498de81`, 2026-12-29) : aucun caractère d'espacement dans un préfixe renseigné (cas P12 à P16 de la table E9bis). Cette partie n'est pas une réserve indépendante | Ouverte pour les autres champs — à arbitrer ; proposition de réexamen, non ratifiée : au plus tard à l'étape qui utilise chaque valeur (profil Matrix, E13 pour `device_name`, Lot 3 pour `postgresql.*`) |
  | RES-E6-04 | Caractères de contrôle dans l'alphabet des codes | `claims.identifier_alphabet` exige au moins deux caractères ASCII distincts (D-04) : l'espace et les caractères de contrôle ASCII sont acceptés (vérifié) | Durcissement facultatif ; conforme à D-04 et au contrat §3.1 ; sans effet au Lot 2 | D-04 (règle actuelle) | Ouverte — à arbitrer ; proposition de réexamen, non ratifiée : avant la génération des identifiants (Lot 3) |
  | RES-E6-05 | `puppet_regex` vide | `puppet_regex: ""` est accepté, l'expression étant compilable (vérifié) ; avec `re.fullmatch` sur le localpart (D-06, D-06-C), elle ne reconnaît aucun localpart valide | Durcissement facultatif ; sans effet tant que la reconnaissance des puppets n'est pas implémentée | D-06, D-06-C (règle d'application, E11) | Ouverte — à arbitrer ; proposition de réexamen, non ratifiée : avant E11 |

### E7 — Journalisation sans secrets

- **Objectif** : L2-AM-018, 019, 027.
- **Fichiers** : `logs.py`, `tests/security/test_logging.py`.
- **Modifications** : `setup_logging(verbosity)` ; loggers `nio`, `aiohttp` et
  `peewee` plafonnés ; `RedactingFilter` (motifs `syt_[A-Za-z0-9_]+`,
  `Bearer …`, `"password": …`, `"access_token": …`) ; format
  `%(asctime)s %(levelname)s %(name)s %(message)s` (RT-AM-064 proposé) ;
  règle : aucun corps de message journalisé.
- **Tests** : `caplog` sur des chaînes contenant des tokens factices ;
  vérification que `nio` n'émet pas de DEBUG avec `-vv`.
- **Validation** : aucun secret factice retrouvé dans les journaux capturés
  pendant toute la suite de tests (fixture globale, cf. 7.5).
- **Commit** : C7.

### E8 — i18n sans état global

- **Objectif** : L2-AM-023, 034.
- **Fichiers** : `i18n.py`, `tests/unit/test_i18n_translator.py`.
- **Modifications** : `Translator(lang)` ; traductions reprises à l'identique ;
  nouvelle clé pour le message de refus (`:171`), paramétrée par les domaines
  autorisés ; suppression de `EXT_TO_LOCALE`, de `help` inutilisé et des
  constantes mortes.
- **Tests** : repli `fr_FR` → `en_US` → identifiant ; paramètres manquants.
- **Commit** : C8.

### E9 — Commandes Mautrix centralisées

- **Objectif** : L2-AM-007, 030 (centralisation).
- **Fichiers** : `mautrix.py`, `tests/unit/test_mautrix.py`.
- **Modifications** : `BridgeCommands(network_cfg)` avec des méthodes
  `set_relay()`, `create()`, `invite_link()`, `delete_portal()`, `ping()`,
  `unbridge()`, `sync()`, `set_power_level(mxid, level)`, `reconnect()`,
  `raw(text)` ; verbes **identiques** à `8705fa8` ; préfixe issu de la
  configuration ; délais historiques (3 s et 7 s) en constantes nommées.
- **Tests** : chaînes produites pour WhatsApp et Signal avec des préfixes
  personnalisés.
- **Commit** : C9.

### E9bis — Durcissement de la validation des préfixes

- **Statut** (2026-12-30) : techniquement terminée, qualifiée et commitée
  (C9bis `498de81`, 2026-12-29). Décisions validées par le propriétaire :
  ARB-E10-08 (2026-12-03), E9bis-D01 à E9bis-D05 (2026-12-29),
  E9bis.5-AUD-01 et E9B-REPRISE-01 à 03 (option A). Consolidation
  documentaire préalable : E9bis.3, E9bis.3-R1, E9bis.3-R2. Consolidation
  documentaire finale : E9bis.5-R1. **Clôturée le 2026-12-30** : rapport
  E9bis.5-R1 validé par le propriétaire, commit documentaire `8f72266`,
  publication vérifiée par le propriétaire (`git ls-remote`). Résultats :
  rubrique « Résultats » ci-dessous.
- **Objectif** : appliquer ARB-E10-08 (§10.7) ; empêcher les ambiguïtés de
  reconnaissance des commandes avant l'extraction des décisions ; résoudre le
  point de vigilance E9-A01 (audit indépendant d'E9) dans le périmètre des
  nouvelles contraintes validées.
- **Décisions validées** :

  | ID | Décision | État | Relation |
  |---|---|---|---|
  | ARB-E10-08 | Registre du §10.7.2, non rouvert et inchangé | VALIDÉ — option A (2026-12-03) | Décision de fond appliquée par E9bis |
  | E9bis-D01 | Définition normative d'un caractère d'espacement : tout caractère pour lequel la méthode Python `str.isspace()` est vraie. Prédicat de référence : `any(char.isspace() for char in prefix)` ; tout préfixe renseigné qui le satisfait est rejeté. Couvre notamment l'espace U+0020, les tabulations, les retours à la ligne, l'espace insécable U+00A0 et les autres caractères reconnus comme espacements par Python. Ne s'étend ni aux autres caractères invisibles ou de contrôle, ni à une politique générale de restriction Unicode : U+200B, que `str.isspace()` ne reconnaît pas, n'est pas visé (son interdiction éventuelle relèverait d'un autre arbitrage, hors E9bis) | VALIDÉ — option A (2026-12-29) | Précise la règle « sans caractère d'espacement » d'ARB-E10-08 |
  | E9bis-D02 | `runtime_contract_version` maintenu à `1`. La restriction de configurations précédemment acceptées par E6 est assumée ; E9bis n'est pas une modification entièrement rétrocompatible. Le maintien de la valeur `1` est un arbitrage explicite, pris pendant la phase de construction du contrat, avant la première publication stable de l'image ARN-Messager fondée sur celui-ci. RT-AM-069 et sa règle générale sont conservés ; ni incrément de version, ni mécanisme de migration, ni modification de la politique générale de versionnement après stabilisation du contrat | VALIDÉ — option A (2026-12-29) | Conséquence contractuelle d'ARB-E10-08 ; consignée dans le contrat runtime (RT-AM-069) |
  | E9bis-D03 | Chemin de l'erreur d'unicité : lorsque deux préfixes individuellement valides sont identiques, une **seule** erreur transversale est produite, associée au chemin YAML `networks`, indiquant que les préfixes de commande doivent être distincts (exemple indicatif : `networks: les préfixes de commande doivent être distincts` ; formulation définitive conforme aux conventions existantes du chargeur). Jamais la valeur des préfixes ; pas d'erreur par réseau ; aucune asymétrie entre WhatsApp et Signal | VALIDÉ — option A (2026-12-29) | Décision d'implémentation d'ARB-E10-08 (règle d'unicité) ; sans effet sur le contrat runtime |
  | E9bis-D04 | Agrégation des erreurs : la comparaison d'unicité n'intervient que si les deux préfixes sont présents et individuellement valides ; un préfixe absent ou individuellement invalide n'entraîne aucun diagnostic d'unicité pour la paire. La validité individuelle des préfixes suffit : la comparaison n'est pas conditionnée à la validité intégrale des configurations réseau (deux préfixes valides identiques produisent l'erreur d'unicité même si un autre champ indépendant est invalide). Principe d'agrégation des erreurs indépendantes d'E6 inchangé | VALIDÉ — option A (2026-12-29) | Décision d'implémentation d'ARB-E10-08 et de D-13 ; sans effet sur le contrat runtime |
  | E9bis-D05 | Actualisation, pendant l'implémentation d'E9bis, du **seul** commentaire devenu obsolète de `tests/unit/test_mautrix.py` (« E6 accepte toute chaîne non vide »), pour distinguer la validation des préfixes par le chargeur de configuration et l'absence de normalisation des préfixes par `BridgeCommands`. Ni assertion, ni donnée de test, ni import, ni comportement testé modifiés | VALIDÉ — option A (2026-12-29) | Périmètre des fichiers d'E9bis ; sans effet sur le contrat runtime |

  Exemples de référence d'E9bis-D04 :

  | WhatsApp | Signal | Résultat |
  |---|---|---|
  | `!wa` | `!sg` | Aucune erreur |
  | `!wa` | `!wa` | Une erreur d'unicité (`networks`) |
  | `!am` | `!am` | Deux erreurs individuelles, sans erreur d'unicité |
  | `!am` | `!sg` | Une erreur individuelle |
  | Deux préfixes identiques contenant un espacement | | Deux erreurs individuelles, sans erreur d'unicité |
  | `!wa` | `!WA` | Aucune erreur |

  La version du document contractuel (v4, titre interne ; nom de fichier
  `…-v3.md` inchangé) est distincte de la valeur `runtime_contract_version`
  du schéma de configuration.
- **Fichiers** (E9bis-D05 compris) :

  | Fichier | Modification autorisée |
  |---|---|
  | `src/arn_messager/config.py` | Validation des préfixes |
  | `tests/unit/test_config_loader.py` | Tests de validation |
  | `tests/unit/test_mautrix.py` | Commentaire obsolète uniquement (E9bis-D05) |

  Tout autre fichier, ou toute autre modification de ces fichiers, nécessite
  une justification et une validation humaine préalables.
- **Modifications** (à réaliser) : extension explicite des règles de
  validation d'E6 pour tout `networks.<réseau>.command_prefix` **renseigné** :
  1. chaîne non vide ;
  2. aucun caractère d'espacement, au sens d'E9bis-D01 (`str.isspace()`) ;
  3. préfixes distincts entre les réseaux ;
  4. unicité appliquée aussi aux réseaux désactivés dont le préfixe est
     renseigné ;
  5. préfixe exact `!am` réservé à ARN-Messager et interdit ;
  6. comparaisons sensibles à la casse (`!AM` n'est pas réservé ; `!wa` et
     `!WA` sont distincts) ;
  7. un réseau désactivé peut toujours omettre son préfixe et ses autres
     champs facultatifs (D-05) ;
  8. aucune normalisation (ni `strip()`, ni conversion de casse, ni
     normalisation Unicode), aucune correction automatique, aucune liste
     supplémentaire de caractères interdits, aucune priorité entre réseaux ;
  9. aucune obligation de commencer par `!` ; les préfixes partageant un
     début commun sont admis lorsqu'ils sont distincts (`!wa`, `!wa2`).

  Diagnostics : les règles 1, 2 et 5 produisent une erreur individuelle sur
  le chemin `networks.<réseau>.command_prefix` ; les règles 3 et 4 produisent
  une seule erreur transversale sur `networks` (E9bis-D03), uniquement
  lorsque les deux préfixes sont présents et individuellement valides
  (E9bis-D04).

  Erreurs agrégées dans `ConfigError` et messages sans valeur fournie (D-13)
  conservés ; autres règles d'E6 inchangées. `BridgeCommands` (E9) n'est pas
  modifié : la construction des commandes et leur autorisation restent deux
  responsabilités distinctes. La logique de reconnaissance des commandes du
  bot historique n'est pas modifiée.
- **Exclusions** : E9bis ne traite que les préfixes de commande et ne
  constitue pas un durcissement général de la configuration. Restent hors
  périmètre : clés YAML dupliquées (RES-E6-01), conversions implicites YAML
  (RES-E6-02), autres chaînes composées uniquement d'espacements (part de
  RES-E6-03 non couverte par ARB-E10-08 ; RES-E6-03 n'est pas clôturée),
  caractères de contrôle de l'alphabet des codes (RES-E6-04), expressions
  régulières vides (RES-E6-05), logique d'autorisation des utilisateurs
  (E11), reconnaissance des ghost puppets (E11), conditions d'exécution des
  invitations Matrix, logique métier d'E10, intégration Ansible du contrat
  (Lot 5).
- **Tests** : matrice minimale de comportements attendus (et non un test par
  ligne). Pour les cas nominaux, toutes les autres exigences du schéma sont
  supposées satisfaites. La colonne « Couverture existante » renvoie aux tests
  d'E6 de `tests/unit/test_config_loader.py` (relevé du 2026-12-29 sur
  `86515b7`), à ne pas dupliquer sans bénéfice concret.

  | Cas | Configuration ou préfixe | Résultat | Couverture existante |
  |---|---|---|---|
  | P01 | WhatsApp `!wa`, Signal `!sg` | Accepté | Oui (`test_two_enabled_networks`, `test_contract_example_file_loads`) |
  | P02 | WhatsApp seul, Signal désactivé sans préfixe | Accepté | Oui (`test_network_cases_accepted`, `test_disabled_network_keeps_absent_fields_absent`) |
  | P03 | Signal seul, WhatsApp désactivé sans préfixe | Accepté | Partielle (`test_only_second_network_enabled` conserve le préfixe de WhatsApp) |
  | P04 | Deux préfixes identiques, réseaux activés | Rejeté : une seule erreur d'unicité, chemin `networks` (E9bis-D03) | Non (accepté par E6) |
  | P05 | Deux préfixes identiques, un réseau désactivé | Rejeté : une seule erreur d'unicité, chemin `networks` (E9bis-D03) | Non (accepté par E6) |
  | P06 | `!wa` et `!wa2` | Accepté | Non |
  | P07 | `!wa` et `!WA` | Accepté | Non |
  | P08 | Préfixe sans caractère initial `!` | Accepté | Non |
  | P09 | Préfixe exact `!am` | Rejeté : erreur individuelle ; avec `!sg` pour l'autre réseau, une seule erreur (E9bis-D04) | Non (accepté par E6) |
  | P10 | Préfixe `!AM` | Accepté | Non |
  | P11 | Chaîne vide | Rejeté | Partielle (réseau désactivé : `test_disabled_network_with_invalid_present_field_is_refused`) |
  | P12 | Espace initial, interne ou final | Rejeté | Non (accepté par E6) |
  | P13 | Tabulation | Rejeté | Non (accepté par E6) |
  | P14 | Retour à la ligne | Rejeté | Non (accepté par E6) |
  | P15 | Espace insécable U+00A0 | Rejeté | Non (accepté par E6) |
  | P16 | Chaîne composée uniquement d'espacements | Rejeté | Non (accepté par E6) |
  | P17 | Préfixe invalide fourni pour un réseau désactivé | Rejeté | Partielle (chaîne vide seulement) |
  | P18 | Préfixe valide fourni pour un réseau désactivé | Accepté | Oui (`test_network_cases_accepted`) |
  | P19 | Plusieurs erreurs simultanées | Erreurs agrégées et assainies : aucune valeur fournie dans les messages, valeurs des préfixes rejetés comprises, erreur d'unicité incluse | Mécanisme couvert pour E6 (`test_errors_are_aggregated_in_deterministic_order`, `test_errors_never_contain_provided_values`) ; erreurs de préfixe à couvrir |
  | P20 | Deux préfixes identiques individuellement invalides (`!am` et `!am` ; deux préfixes identiques contenant un espacement) | Rejeté : deux erreurs individuelles, aucune erreur d'unicité (E9bis-D04) | Non |
  | P21 | Deux préfixes identiques individuellement valides et un autre champ indépendant invalide (par exemple `networks.<réseau>.bot`) | Rejeté : erreur d'unicité sur `networks` et erreur du champ indépendant, agrégées (E9bis-D04) | Non |

  Règles d'E6 dont la préservation est vérifiée : types stricts ; rejet des
  valeurs `null` non autorisées ; distinction entre champ absent et champ
  fourni ; absence de divulgation des valeurs rejetées ; mécanisme existant
  d'agrégation des erreurs. Aucune nouvelle politique de validation des
  champs étrangers aux préfixes.

  Tests historiques et tests E9 de construction des commandes conservés
  (les tests E9 construisent `NetworkConfig` directement, sans passer par le
  chargeur : ils ne sont pas concernés). Le comportement de `BridgeCommands`
  est préservé : les assertions, données, imports et comportements de
  `tests/unit/test_mautrix.py` sont inchangés, seul le commentaire visé par
  E9bis-D05 étant actualisé.
- **Validation** (qualification à réaliser) : tests ciblés de la matrice
  ci-dessus ; couverture à 100 % des nouvelles branches de validation
  (`--cov=arn_messager.config --cov-branch`, forme du §7) ; non-régression de
  la suite existante (633 tests à la dernière qualification rapportée) ;
  suites complètes sous Python 3.12 et 3.14 avec `pytest -W error` et les
  dépendances verrouillées par uv (commandes de référence du §7) ; aucune
  régression sur les configurations précédemment valides non concernées par
  ARB-E10-08 (exemple du contrat runtime §12, `config.example.yml`,
  `tests/fixtures/config-minimal.yml`) ; aucune modification des
  dépendances ; audit indépendant avant commit humain.
- **Critères d'acceptation** : chaque cas P01 à P21 produit le résultat
  attendu, diagnostics compris (E9bis-D03, E9bis-D04) ; les règles 1 à 9 ci-dessus sont appliquées au chargement (code 2
  en cas de rejet, S-06, S-16) ; les règles d'E6 hors périmètre, la
  construction des commandes d'E9, les tests de caractérisation, la
  journalisation d'E7 et les traductions d'E8 sont inchangés ; seuls les
  trois fichiers prévus sont modifiés, dans les limites du tableau
  « Fichiers » (commentaire uniquement pour `tests/unit/test_mautrix.py`).
- **Résultats** (C9bis, enregistrés le 2026-12-30) :
  - *Commit* : `498de8183aadd96cc45b2a758b34f1abf7d76613`, réalisé par le
    propriétaire le 2026-12-29 (parent `fc178ca`) ; `src/arn_messager/config.py`
    (+46/−1), `tests/unit/test_config_loader.py` (+221/−0),
    `tests/unit/test_mautrix.py` (+4/−1, commentaire uniquement) ; 3
    fichiers, 271 insertions, 2 suppressions. Le contenu de C9bis est
    identique, octet pour octet, au diff d'implémentation qualifié en
    E9bis.4 (vérification de Claude, E9bis.5-R1). ARB-E10-08 et E9bis-D01 à
    E9bis-D05 sont implémentés ; `runtime_contract_version` reste égal à `1`.
  - *Tests exécutés par Claude* (E9bis.4, `pytest -W error`, dépendances
    verrouillées) : 633 tests de référence réussis avant modification ; 713
    tests réussis après modification sous Python 3.12.16 et 3.14.4 (codes
    retour 0), dont les 633 tests de référence, inchangés, et 80 cas
    ajoutés ; aucun skip, xfail ni avertissement ; P01 à P21 démontrés ;
    `config.py` couvert à 100 % des lignes et des branches (122 branches).
    Autocontrôle de Claude : 20 PASS, 0 WARN, 0 FAIL. Preuves :
    `2-projet-matrix-stack-audits/E9bis/E9bis.4/`.
  - *Audit communiqué par ChatGPT* (E9bis.5) : 9 PASS, 1 WARN, 0 FAIL ;
    observations AUD-E9B-OBS-01 et AUD-E9B-OBS-02.
  - *Validations du propriétaire* : E9bis.5-AUD-01, option A (acceptation de
    l'audit ; AUD-E9B-OBS-01 : calcul exhaustif de `SPACE_CHARS` à la
    collecte des tests conservé sans correction ; AUD-E9B-OBS-02 :
    qualification effective du code de sortie 2 reportée à E14, exigence
    maintenue ; commit C9bis autorisé) ; qualification post-commit de C9bis
    communiquée : 11 PASS, 0 WARN, 0 FAIL. E9B-REPRISE-01, option A
    (références des dépôts 6 `4eaf923` et 7 `5cdb620`, commits du
    propriétaire) ; E9B-REPRISE-02, option A (E9bis terminée dans
    l'organisation documentaire historique ; nouvelle organisation sous
    `~/Lavallee/Qualification/` à initialiser lors de la préparation d'E10,
    après autorisation) ; E9B-REPRISE-03, option A (futurs messages de commit
    en anglais, historique Git inchangé).
  - *S-06 et S-16* : qualifiés au niveau du chargeur, c'est-à-dire le rejet
    de la configuration au chargement et la levée de `ConfigError`, sans
    valeur divulguée. Ne sont pas qualifiés à ce stade, au niveau du
    processus : la traduction de `ConfigError` en code de sortie 2 et l'arrêt
    avant toute connexion Matrix, reportés à E14 (AUD-E9B-OBS-02). Les
    exigences S-06 et S-16 sont inchangées.
- **Condition de passage vers E10** : E9bis implémentée, qualifiée selon les
  critères ci-dessus, auditée, commitée par le propriétaire (C9bis) et
  validée par lui. Cette condition est nécessaire mais non suffisante : les
  points résiduels R-01 et R-02 (§10.7.9) restent à arbitrer avant
  l'implémentation des chemins concernés d'E10. E10 n'est pas autorisée à
  la date du 2026-12-30 ; son démarrage exige une autorisation explicite du
  propriétaire.
- **Dépendances** : E6, E9.
- **Commit** : C9bis.

### E10 — Extraction des décisions (iso-fonctionnelle, avec exceptions arbitrées)

- **Statut** (2027-01-01) : **terminée et clôturée** ; implémentation
  autorisée (E10-PREP-FINAL-01, 2026-12-31), réalisée et qualifiée (E10,
  E10-R1) ; rapport E10-R1 accepté (E10-R1-FINAL-01, option A) ; commit
  humain C10 `3b0c74a` ; publication en attente. Historique : au
  2026-12-30, non commencée, architecture validée par E10-ARCH-01 à
  E10-ARCH-06 (§10.9), implémentation non autorisée. La qualification
  unitaire d'E10 ne vaut pas qualification opérationnelle (E12, I-10).
- **Objectif** : L2-AM-022, 036 (L2-AM-004 et L2-AM-005, remplacement des
  valeurs codées en dur d'identification et d'autorisation, sont transférés
  en E11 par Q-E10-02) ; application des arbitrages
  ARB-E10-01 à ARB-E10-07 (§10.7) pour les configurations où un seul réseau
  est activé (ARB-E10-08 est appliqué au chargement, en E9bis) ; application
  des décisions E10-ARCH-01, E10-ARCH-03, E10-ARCH-04 et E10-ARCH-05,
  précisées par Q-E10-01, Q-E10-02 et Q-E10-04 (§10.9).
- **Périmètre** : extraction iso-fonctionnelle pour la configuration de
  référence (WhatsApp et Signal activés) ; exceptions **uniquement** celles
  du §10.7 pour les configurations monoréseau. Les quatre cas initialement
  ouverts au §10.7.9 sont tranchés (ARB-E10-04 à ARB-E10-07). Les points
  résiduels R-01 et R-02 (§10.7.9) sont tranchés au plan architectural le
  2026-12-30 : R-01 par E10-ARCH-02, précisé par Q-E10-03 (implémentation
  exclusivement en E11, jamais en E10, Q-E10-02), R-02 par E10-ARCH-03
  (qualification opérationnelle par le test transversal I-10, R-02 restant
  ouvert jusqu'à sa réussite, Q-E10-04).
- **Fichiers** : `actions.py`, `decisions.py`, `tests/unit/test_decisions.py`
  (portage des scénarios de `tests/legacy/` sur des fonctions pures) ;
  `src/arn_messager/i18n.py` et `tests/unit/test_i18n_translator.py`,
  **strictement** pour introduire et tester le message de refus d'un bridge
  désactivé (clé proposée `bridge_disabled`, §10.7.5) ; l'adaptation ciblée
  du test existant `test_catalog_keys` (qui énumère les clés ajoutées au
  catalogue historique) est explicitement autorisée pour inclure cette clé
  (DOC-E10-04), sans autre modification des tests d'E8.
- **Modifications** : `on_invite()` et `on_message()` reproduisent exactement
  la séquence de `Callbacks.invite`/`message` pour la configuration de
  référence, y compris `reconnect` et les `Wait` ; le moteur de décision
  reçoit le contexte nécessaire issu des contrôles historiques
  d'identification, d'autorisation et de parsing, conservés à
  l'identique (Q-E10-02 : ni nouvelle règle d'autorisation par domaine ou
  par compte technique, ni nouvelle reconnaissance des ghost puppets, ni
  nouveau parsing, ni implémentation de R-01 ; le remplacement des valeurs
  codées en dur par `technical_accounts` et `allowed_domains` relève
  d'E11) ; chaînes de commandes
  construites par `BridgeCommands` (E9) et délais par ses constantes
  `LEGACY_DELAY_*`. Les défauts `legacy_defect` sont **conservés** dans ce
  commit. La promotion historique au niveau 100 (`set-pl … 100`) passe par
  une constante nommée propre au comportement legacy ; elle n'utilise pas
  `power_levels.owner` (D-01). L'activation de chaque réseau est contrôlée
  avant la production des actions (§10.7.3) : opérations automatiques vers un
  bridge désactivé ignorées avec leur délai exclusif (ARB-E10-01, ARB-E10-03),
  demandes explicites autorisées refusées par un message internationalisé
  (ARB-E10-02), aucune redirection entre réseaux, aucun `BridgeCommands`
  instancié pour un réseau désactivé. Erreur d'invitation : aucun message
  dans le salon lorsque WhatsApp est désactivé, erreur journalisée selon E7
  (ARB-E10-04) ; commandes techniques des admins reconnues par les seuls
  préfixes configurés suivis d'un espace, sur la chaîne déjà traitée par
  `strip()` (ARB-E10-05) ; invitations par un compte de bridge désactivé
  selon le chemin historique, commandes vers le bridge désactivé et délais
  exclusifs retirés (ARB-E10-06) ; messages d'aide historiques inchangés
  (ARB-E10-07). Fonctions pures, sans dépendance à `nio`.
- **Architecture** (E10-ARCH-01, E10-ARCH-04, §10.9) : le moteur de décision
  produit une liste statique et ordonnée d'`Action` ; il reste pur et
  indépendant de `matrix-nio` ; ni moteur de workflow générique, ni arbre
  d'actions conditionnelles, ni retour des résultats d'exécution vers le
  moteur, ni abstraction superflue. Une liste statique ne peut pas
  représenter seule les chemins historiques dont la suite dépend du résultat
  d'une action (essais de `join`, C-07 ; échec d'invitation, C-09, C-17,
  C-22) : les mécanismes d'exécution historiques concernés sont conservés
  jusqu'à leur remplacement en E12, et aucune équivalence comportementale
  complète n'est revendiquée sur la seule base de la liste statique.
  Configuration Signal seul (E10-ARCH-03) : la promotion historique du bot
  via WhatsApp avant `!am <mxid>` et son délai exclusif sont omis ;
  l'invitation Matrix est directe ; aucune commande de promotion Signal
  n'est substituée ; aucune gestion dynamique des droits. L'arrêt de la
  séquence au premier échec (E12) n'est **pas** introduit en E10.
- **Tests** : chaque scénario de caractérisation a son équivalent pur ; les
  deux suites passent. Tests monoréseau du §10.7.8 (WhatsApp seul, Signal
  seul, réseau désactivé avec ou sans champs facultatifs). Les tests
  historiques de `tests/legacy/` restent inchangés.
- **Validation** : aucune différence non autorisée entre les séquences
  attendues de `legacy` et `unit` : diff vide pour la configuration de
  référence ; pour les configurations monoréseau, seules les différences
  autorisées par le §10.7 et par E10-ARCH-03, chacune documentée et couverte
  par un test. Qualification répartie (Q-E10-01) : E10 qualifie la nature
  des actions produites, leurs paramètres, leur ordre, les parties
  statiquement représentables des scénarios C-01 à C-23 et la préservation
  des tests de caractérisation historiques ; les résultats d'exécution, les
  chemins de succès et d'échec, les nouvelles tentatives, les échecs
  définitifs et les différences intentionnelles de la politique d'arrêt sur
  erreur sont qualifiés en E12. Les scénarios C-07, C-09, C-17 et C-22
  restent obligatoires ; leur qualification est répartie entre E10 et E12
  selon les responsabilités des composants. Les mécanismes d'exécution
  historiques dépendant d'un résultat sont conservés jusqu'à E12. Ni action
  conditionnelle, ni simulation de résultats d'exécution dans le moteur de
  décision, ni moteur de workflow générique ; la qualification complète des
  scénarios dépendant d'un résultat n'est pas revendiquée à la fin d'E10.
- **Critères d'acceptation** (E10-ARCH-05, §10.9) :
  - E10-CA-01 : liste statique et ordonnée d'actions ;
  - E10-CA-02 : indépendance vis-à-vis de `matrix-nio` et de toute
    opération réseau ;
  - E10-CA-03 : conservation des décisions métier historiques, hors
    changements validés ;
  - E10-CA-04 : réutilisation du module de construction des commandes
    Mautrix d'E9 ;
  - E10-CA-05 : aucune commande destinée à un bridge désactivé ;
  - E10-CA-06 : omission des délais exclusivement associés à des commandes
    désactivées ;
  - E10-CA-07 : prise en charge des configurations mixte, WhatsApp seul et
    Signal seul ;
  - E10-CA-08 : messages explicites de refus pour un bridge désactivé,
    conformes aux décisions d'internationalisation validées ;
  - E10-CA-09 : aucune mutation des données d'entrée du moteur de décision ;
  - E10-CA-10 : conformité aux décisions ARB-E10 et E10-ARCH applicables.

  Exigences de qualification : base de non-régression de 713 tests d'E9bis
  préservée ; nouveaux tests qualifiés sous Python 3.12 et 3.14 ; aucun
  avertissement inattendu ; aucune régression non autorisée ; aucune
  dépendance ajoutée ; aucune modification hors périmètre ; scénarios
  historiques C-01 à C-23 qualifiés en configuration mixte (parties
  statiquement représentables, E10-ARCH-01, Q-E10-01) ; qualification ciblée
  des configurations monoréseau, dont l'absence de la commande de promotion
  WhatsApp désactivée et de son délai exclusif (E10-ARCH-03, Q-E10-04) ;
  couverture des branches métier significatives, sans nouvel objectif
  numérique de couverture (le seuil existant de S-09 est maintenu). Les
  critères existants (« Tests », « Validation », §10.7.8, S-09, S-15) restent
  applicables.
- **Risques** : glissement de comportement pendant l'extraction, couvert par
  la double suite ; extension non autorisée des exceptions monoréseau,
  couverte par le §10.7.7.
- **Dépendances** : E6, E8, E9, **E9bis (obligatoire, clôturée)** ;
  décisions architecturales E10-ARCH-01 à E10-ARCH-06 (validées le
  2026-12-30) ; **autorisation explicite d'implémentation du propriétaire**
  (donnée le 2026-12-31, E10-PREP-FINAL-01).
- **Implémentation réalisée** (E10, E10-R1 ; décisions du propriétaire,
  option A, 2027-01-01) :
  - interface (D-E10-1) : `on_invite(config, context: InviteContext)`,
    `on_message(config, context: MessageContext)` → `list[Action]` ;
    contextes immuables de booléens issus des contrôles historiques, texte
    déjà traité par `strip()` et cible `!am <mxid>` déjà analysée ;
  - choix d'implémentation acceptés (D-E10-2) : contexte précalculé (IC-1) ;
    deux types d'envoi, `SendText` (message aux membres) et
    `SendBridgeCommand` (commande destinée au bridge d'un réseau activé)
    (IC-2) ; paramètre statique `Invite.error_prefix` (IC-3) ; refus C-06
    par la clé `not_sole_allowed_member` d'E8 (IC-4) ; instance d'exemple
    `matrix.allowed_domains[0]` (IC-5) ; `bot_number` égal à
    `networks.signal.shared_number`, ou chaîne vide s'il est absent (IC-6) ;
    `Translator(config.bot.lang)` (IC-7) ; commentaires en anglais des
    nouveaux modules (IC-8) ; noms `on_invite`/`on_message` (IC-9) ;
  - annotations (AUD-E10-TYPE) : `str | None` pour `Invite.error_prefix`,
    `InviteContext.sender_bridge` et `MessageContext.invite_target` ; union
    `Action` des sept actions, sans hiérarchie ; fonctions publiques
    annotées ; syntaxe compatible Python 3.10 ; aucune dépendance de
    vérification de types ;
  - IC-6 : numéro partagé Signal absent ou vide conservé selon le
    comportement historique, sans traduction alternative ni
    `shared_number` obligatoire ; le message incomplet est une limite UX
    temporaire acceptée, reportée au Lot 3 ;
  - AUD-E10-W2 : l'oracle des tests différentiels ne reproduit pas le
    compte technique Mautrix codé en dur (L2-AM-004, critère S-02) ; aucune
    équivalence n'est revendiquée pour un salon contenant ce compte ; la
    qualification correspondante est une obligation d'E11 ;
  - D-E10-3 : l'artefact local `.coverage`, ignoré par Git, est conservé.
- **Résultats** (qualification E10-R1 acceptée, E10-R1-FINAL-01, option A,
  2027-01-01) : 858 tests réussis sous Python 3.12.16 et 3.14.4
  (`pytest -W error`, dépendances verrouillées), dont les 713 tests de
  référence d'E9bis et les 850 identifiants de la qualification initiale
  d'E10 ; ni skip, ni xfail, ni avertissement ; couverture de 100 % en
  lignes et en branches pour `decisions.py` (106 instructions, 42
  branches), `actions.py` et `i18n.py` (S-09) ; sorties du moteur
  identiques avant et après E10-R1 sur 11 712 cas ; critères E10-CA-01 à
  E10-CA-10 satisfaits dans le périmètre d'E10. Exécution sous Python 3.10
  non réalisée (syntaxe vérifiée par analyse) : harmonisation de la matrice
  Python (A-06) à traiter avant la clôture d'E17. Obligations reportées :
  E11 (R-01, AUD-E10-W2, cas E10-R1-02), E12 (parties dépendant de
  l'exécution de C-07, C-09, C-17, C-22 ; contraintes IC-3 ; arrêt au
  premier échec définitif), avant la clôture d'E17 (R-02 et I-10), Lot 3
  (IC-6, LOT3-ORIENT-01).
- **Commit** : C10 `3b0c74aabb70f5288c68dd6244b6aa1a7fb1f77e` (2027-01-01,
  commit humain, parent `ce7b44e`).

### E11 — Corrections de sécurité du parsing et de l'autorisation

- **Statut** (2027-01-01) : prochaine étape ; non commencée ; préparation
  et autorisation explicite d'implémentation du propriétaire requises.
  Obligations reçues d'E10 : R-01 (identification des comptes techniques et
  autorisation des invitations, Q-E10-03) ; AUD-E10-W2 (compte technique
  Mautrix non couvert par l'oracle d'E10) ; qualification par MXID exact
  des bots Mautrix configurés, bridges activés et désactivés ; rejet des
  comptes déclarés uniquement dans `matrix.technical_accounts` et des MXID
  non configurés d'un domaine de bridge (cas E10-R1-02).

- **Objectif** : L2-AM-008, 009, 010, 011, 033 (partie `KeyError`) ;
  L2-AM-004 et L2-AM-005, transférés d'E10 (Q-E10-02) ; implémentation de
  la résolution de R-01 (E10-ARCH-02, Q-E10-03).
- **Fichiers** : `decisions.py`, tests.
- **Modifications** : utilisation de `parse_mxid`/`is_allowed` partout ;
  `admins` vide par défaut. Reconnaissance des ghost puppets selon D-06-C
  (contrat runtime §3.1) : pour un réseau activé, candidat valide selon
  `parse_mxid`, MXID du bot du réseau valide, nom de serveur du candidat égal
  à celui du bot (règles d'E5), et `re.fullmatch(puppet_regex, localpart)` ;
  `matrix.allowed_domains` n'est jamais utilisé pour cette reconnaissance.
  **Aucune** modification des règles métier (qui peut faire quoi) en dehors
  de la correction du suffixe, de la reconnaissance des puppets et de
  l'autorisation révisée des comptes techniques décidée par E10-ARCH-02
  (2026-12-30).
- **Décisions applicables** (E10-ARCH-02, E10-ARCH-04, E10-ARCH-06,
  §10.9) : E11 porte l'identification des comptes, l'autorisation, la
  reconnaissance des ghost puppets et l'extraction du parsing existant des
  commandes, sans changement de syntaxe acceptée (la syntaxe canonique
  stricte relève du Lot 3). Autorisation révisée (résolution de R-01,
  Q-E10-03, contrat runtime §3.1 et RT-AM-046 selon E10-DOC-01) : filtre
  initial des invitations admis si le nom de serveur de l'expéditeur figure
  dans `matrix.allowed_domains` **ou** si son MXID est exactement
  `networks.whatsapp.bot` ou `networks.signal.bot` renseigné, réseaux
  désactivés compris (ARB-E10-06) ; expression de la règle, non signature
  d'implémentation imposée. Les comptes déclarés uniquement dans
  `matrix.technical_accounts` ne bénéficient pas de l'exception et restent
  soumis aux règles ordinaires. L'exception n'autorise aucun domaine de
  bridge dans son ensemble, ne confère aucun privilège administratif, ne
  contourne pas les contrôles d'autorisation ultérieurs et n'autorise aucune
  commande vers un bridge désactivé. Aucun privilège supplémentaire n'est
  attribué à `matrix.technical_accounts` sans décision explicite du
  propriétaire. Aucun paramètre de configuration supplémentaire.
- **Tests** : inversion explicite des tests `legacy_defect` concernés
  (message de commit listant chaque test inversé) ; tests positifs et
  négatifs de reconnaissance des ghost puppets, avec les regex de référence
  `whatsapp_.+` et `signal_.+` et les domaines observés sur le déploiement
  actuel :

  | Cas | Résultat attendu |
  |---|---|
  | `@whatsapp_123:matrix-bridges.lavallee.tech`, réseau WhatsApp | Reconnu |
  | `@signal_123:matrix-bridges.lavallee.tech`, réseau Signal | Reconnu |
  | `@whatsapp_123:matrix-users.lavallee.tech` | Rejeté (domaine différent de celui du bot) |
  | `@signal_123:matrix-users.lavallee.tech` | Rejeté |
  | `@whatsappbot:matrix-bridges.lavallee.tech` | Non reconnu comme ghost puppet (localpart hors regex) |
  | `@signalbot:matrix-bridges.lavallee.tech` | Non reconnu comme ghost puppet |
  | `@whatsapp_:matrix-bridges.lavallee.tech` | Rejeté (`whatsapp_.+` exige au moins un caractère) |
  | MXID malformé (par exemple `whatsapp_123:matrix-bridges.lavallee.tech` sans `@`) | Rejeté |
  | `@whatsapp_123:matrix-bridges.lavallee.tech` examiné pour le réseau Signal | Rejeté |
  | Puppet sur un domaine différent de celui du bot configuré (par exemple bot sur `matrix-bridges.lavallee.tech`, candidat `@whatsapp_123:autre.example.org`) | Rejeté |

- **Intégration** : l'invariant « bot et ghost puppets sur le même
  domaine » est vérifié sur le déploiement testé (préflight, exigences
  D-06-C ; §7.7).
- **Limites de `mxid.py` à réexaminer avant de le brancher** (relevées en
  E5, 2026-11-14) :
  - les localparts historiques contenant des majuscules (autorisés par la
    spécification Matrix pour les comptes anciens) sont rejetés, jamais
    normalisés : vérifier si l'installation réelle en contient et décider
    d'une éventuelle tolérance explicite ;
  - la validation des noms DNS (étiquettes de 1 à 63 caractères
    `[A-Za-z0-9-]`, sans tiret initial ou final) est plus stricte que la
    grammaire Matrix (`[A-Za-z0-9.-]`) : confirmer qu'aucun nom de serveur
    réellement utilisé n'est rejeté.
- **Commit** : C11.

### E12 — Adaptateur Matrix, attentes asynchrones et erreurs

- **Objectif** : L2-AM-012, 020.
- **Fichiers** : `matrix_gateway.py`, `tests/async/test_gateway.py`.
- **Modifications** : exécution séquentielle des `Action` ; `Wait` →
  `asyncio.sleep` ; contrôle de chaque réponse (`JoinError`,
  `RoomInviteError`, `RoomSendError`, `RoomLeaveError`…) ; arrêt de la
  séquence sur erreur, avec message de bridge préfixé comme dans l'existant
  (pour ne pas le relayer côté WhatsApp) ; `join` avec 3 essais espacés. La
  gestion des erreurs ne produit **jamais** de commande destinée à un bridge
  désactivé (§10.7.3). Erreur historiquement préfixée par le préfixe
  WhatsApp lorsque WhatsApp est désactivé : aucun message dans le salon,
  ni préfixé ni non préfixé, aucune redirection vers Signal, erreur
  journalisée selon E7 (ARB-E10-04) ; l'absence de retour utilisateur est
  une limite UX acceptée pour le Lot 2.
- **Décision applicable** (E10-ARCH-04, §10.9) : E12 exécute les
  opérations Matrix et les délais et conserve les mécanismes de nouvelle
  tentative existants applicables (`join` à 3 essais) ; la séquence
  s'arrête après le **premier échec définitif** d'une action ; aucune
  annulation automatique des actions déjà exécutées ; aucun cadre générique
  de politique STOP/CONTINUE ; signalement approprié des erreurs et
  journalisation expurgée (E7). Cet arrêt est un **changement intentionnel**
  d'E12 : il remplace la poursuite historique de la séquence après un échec
  (C-07, C-09, `legacy_defect`) et remplace, pour les chemins concernés, les
  mécanismes d'exécution historiques conservés en E10 (E10-ARCH-01). Il ne
  doit pas être introduit avant E12. L'amélioration systématique des
  indications données aux utilisateurs relève du Lot 3.
- **Contraintes issues d'E10** (IC-3, 2027-01-01) : `Invite.error_prefix`
  à `None` supprime uniquement le message d'erreur dans le salon, jamais la
  journalisation technique de l'échec ; ni le message ni le journal ne
  divulguent d'information sensible ; `error_prefix` ne détermine pas la
  poursuite de la séquence : la politique d'échec d'exécution relève
  exclusivement d'E12.
- **Tests** : `AsyncMock` ; `asyncio.sleep` patché pour vérifier les durées ;
  test garde-fou qui échoue si `time.sleep` est importé dans le package
  (analyse AST de `src/`) ; erreurs d'exécution avec un réseau désactivé :
  aucune commande vers ce bridge ; arrêt après le premier échec définitif
  (dont C-07 et C-09) sans annulation des actions déjà exécutées
  (E10-ARCH-04). Qualification de la part d'exécution (Q-E10-01) :
  résultats d'exécution, chemins de succès et d'échec, nouvelles tentatives
  applicables, échecs définitifs et différences intentionnelles introduites
  par la politique d'arrêt sur erreur, notamment pour C-07, C-09, C-17 et
  C-22.
- **Validation** : `grep -rn "time.sleep\|from time import sleep" src/` est
  vide.
- **Commit** : C12.

### E13 — Session et authentification

- **Objectif** : L2-AM-016, 017 ; RT-AM-020/022/024/044.
- **Fichiers** : `session.py`, `auth.py`, `tests/unit/test_session.py`,
  `tests/async/test_auth.py`.
- **Modifications** : `SessionStore(dir)` : `session.json`
  (`user_id`, `device_id`, `access_token`, `homeserver_url`, `created_at`),
  écriture atomique en 0600 dans un répertoire en 0700, contrôle des
  permissions à la lecture (avertissement si trop ouvertes) ; `auth.py` :
  `whoami` pour valider une session, login par fichier secret (contenu retiré
  des espaces de fin, jamais journalisé), une seule réauthentification,
  `AuthError` → code 3 ; `device_name` stable (`bot.device_name`, défaut
  `ARN-Messager`, D-11), distinct du `device_id` attribué par le homeserver
  et conservé dans la session ; le fichier de mot de passe n'est ouvert que
  lorsqu'une authentification est nécessaire, son absence ou son
  illisibilité étant alors un échec d'authentification (D-02, RT-AM-020).
- **Tests** : session absente, valide, invalide avec réauthentification
  réussie, réauthentification échouée (code 3, aucun secret dans les
  journaux), fichier corrompu, permissions ; session valide avec fichier de
  mot de passe absent ou illisible → démarrage sans erreur et sans lecture ;
  session absente avec fichier absent ou illisible → code 3 ; le fichier de
  configuration n'est jamais ouvert en écriture (vérification par mock de
  `open`).
- **Risques** : gestion du token révoqué pendant `sync_forever` (voir
  L2-AM-021 et I-3) ; détection du `M_UNKNOWN_TOKEN` à confirmer contre
  `nio` 0.25+.
- **Dépendances** : E4, E6, E7.
- **Commit** : C13.

### E14 — Boucle principale, arrêt propre, non-rejeu

- **Objectif** : L2-AM-003 (fin), 021, 026, 028, 029.
- **Fichiers** : `__main__.py`, `bot.py`, `tests/async/test_bot.py`,
  `tests/unit/test_cli.py`.
- **Modifications** : `python -m arn_messager --config PATH [-v|-vv]` ;
  `asyncio.run` ; `SIGTERM`/`SIGINT` → arrêt propre ; synchronisation
  initiale, puis enregistrement des callbacks (ou filtre par horodatage) ;
  codes de sortie 0, 1, 2 et 3 (§10.4) ; objet d'état (dernière synchronisation
  réussie).
- **Tests** : configuration invalide → code 2 ; échec d'authentification →
  code 3 ; qualification reportée d'E9bis (AUD-E9B-OBS-02, S-06, S-16) :
  traduction de `ConfigError` en code de sortie 2, et arrêt du processus
  avant toute connexion Matrix en présence d'une configuration invalide,
  préfixes ambigus d'E9bis compris ; événements de la synchronisation initiale non traités ; `SIGTERM`
  simulé → `client.close()` appelé.
- **Commit** : C14.

### E15 — Refus des salons chiffrés

- **Objectif** : L2-AM-024 ; PF-AM-011.
- **Fichiers** : `decisions.py`, `bot.py`, tests.
- **Modifications** : sur `MegolmEvent` ou dans un salon `encrypted`, aucune
  commande n'est traitée et un message explicite, non chiffré, est envoyé
  (au plus une fois par salon et par démarrage). La création d'une
  antichambre de remplacement relève du Lot 3 (PF-AM-013).
- **Tests** : salon chiffré → une seule notification, aucune autre action.
- **Point ouvert (P4, §10.3)** : l'envoi de cette notification n'est pas
  validé techniquement ; il est à trancher par le propriétaire avant E15.
  Seul le non-traitement des commandes est acquis.
- **Commit** : C15.

### E16 — Retrait de l'existant et documentation

- **Objectif** : L2-AM-035 ; clôture de la double suite.
- **Fichiers** : suppression de `arn-messager.py` (sans shim, A-07), de
  `tests/legacy/` et de `arn-messager_domain.tld.yml` ; `README.md`,
  `docs/CONFIGURATION.md`, `docs/SESSION.md` (création du compte, premier
  login, révocation et renouvellement, perte du volume : cdc §10,
  RT-AM-030) ; retrait de `dnspython` de `pyproject.toml`, puis
  `uv lock` et export de `requirements.txt` (D-08), après vérification
  qu'aucun import `dns` ne subsiste (`grep -rn "import dns" src/ tests/`
  vide).
- **Nettoyage reporté** (CONSOL-03, 2026-12-29) : dans `pyproject.toml`,
  le commentaire qui précède `dnspython`, « Utilisé seulement par la
  découverte DNS, supprimée en E6. », est obsolète depuis D-08
  (2026-11-15) : introduit en E4 (`21233ad`), il annonce une suppression en
  E6, alors que `dnspython` reste nécessaire au script historique
  (`import dns.resolver`) jusqu'à E16. Action attendue : supprimer ce
  commentaire en même temps que la dépendance.
- **Tests** : la suite `unit/async/security` reste verte ; les scénarios
  historiques y sont couverts (table de correspondance dans le message de
  commit).
- **Commit** : C16.

### E17 — Intégration continue

- **Objectif** : exécuter automatiquement les tests (cdc §13).
- **Fichiers** : `.github/workflows/tests.yml` (dépôt `origin` sur GitHub) :
  installation, `pytest`, `compileall` ; matrice Python 3.10 et 3.12 (A-06).
- **Validation** : pipeline vert sur la branche `lot-2-refactorisation`.
- **Condition de clôture** (Q-E10-04) : test d'intégration transversal I-10
  (§7.6) réussi et consigné ; R-02 reste ouvert jusqu'à cette réussite.
- **Commit** : C17.

**Total : 19 étapes (E0 à E17 et E9bis), dont 18 donnent lieu à un commit.**

---

## 7. Stratégie de tests

**Commandes de référence** (A-09, A-10 ; consignées le 2026-12-29,
CONSOL-R1-05). Préparation des environnements et exécution des suites sous
Python 3.12 (référence) et 3.14 (en parallèle) :

```bash
uv sync --python 3.12 --extra test --locked
uv sync --python 3.14 --extra test --locked

uv run --python 3.12 --extra test --locked pytest -W error
uv run --python 3.14 --extra test --locked pytest -W error
```

Mesure de couverture des branches, sous la forme utilisée lors des
qualifications d'E5 à E9 (modules ajustés à l'étape) :

```bash
uv run --python 3.12 --extra test --locked pytest -W error \
    --cov=arn_messager.<module> --cov-branch
```

### 7.1 Tests de caractérisation de l'existant (E3)

Ils portent sur `arn-messager.py` au commit `8705fa8` + garde d'import. Le
client est un `AsyncMock` et `sleep` est patché.

| # | Scénario | Résultat attendu (existant) |
|---|---|---|
| C-01 | Invitation par un expéditeur hors `botusers` | Aucune action, WARNING |
| C-02 | Invitation dont `state_key` n'est pas le bot | Aucune action |
| C-03 | Invitation par le bot WhatsApp | `join`, `!wa reconnect`, `sleep(3)`, `!wa set-relay`, `ask_portal_admin` |
| C-04 | Invitation par le bot Signal | `join`, `!wa reconnect`, `sleep(3)`, `!sg set-relay`, `ask_portal_admin` ; `!wa reconnect` envoyé dans un salon Signal (`legacy_defect`, L2-AM-007) |
| C-05 | Invitation par l'unique humain du domaine autorisé | `join`, `!wa reconnect`, `sleep(3)`, `ask_im` |
| C-06 | Invitation par un humain alors qu'un second humain est présent | `join`, `!wa reconnect`, `sleep(3)`, message FR de refus codé en dur hors i18n, `sleep(3)`, `leave`, `forget` (`legacy_defect`, L2-AM-034) |
| C-07 | Échec de `join` trois fois | ERROR journalisé, puis envoi de messages malgré tout (`legacy_defect`) |
| C-08 | `!am whatsapp` autorisé | Invitation du bot, `create`, `set-relay`, `invite-link`, délais 3/3/7 |
| C-09 | `!am whatsapp` avec `RoomInviteError` | Message d'erreur préfixé, puis `create` envoyé quand même (`legacy_defect`) |
| C-10 | `!am whatsapp` non autorisé (deux humains) | Pas de commande de bridge ; retombe dans le parsing `!am <mxid>` sans correspondance |
| C-11 | `!am ciao whatsapp`, `!am ping whatsapp` | `delete-portal`, `ping` |
| C-12 | `!am signal` avec le bot Signal au niveau 100 | `invite-link` |
| C-13 | `!am signal` sans le bot Signal au niveau 100 | Message `signal_missing_bridge` avec `bot_number` |
| C-14 | `!am unbridge signal`, `!am ciao signal`, `!am sync signal` | `unbridge`, `delete-portal`, `sync` |
| C-15 | `!am reset` par un utilisateur non « allowed » | `set-relay` WhatsApp envoyé (`legacy_defect`) |
| C-16 | Relais `!wa …` par un admin ; par un non-admin | Relayé ; ignoré |
| C-17 | `!am @alice:sans-nuage.fr` envoyé par un puppet WhatsApp | Émission de `!wa set-pl <bot> 100`, `sleep(3)`, `invite`, `invited`, émission de `!wa`/`!sg set-pl alice 100` ; un puppet peut déclencher l'invitation et l'émission de ces commandes (`legacy_defect`, L2-AM-031). Le test vérifie l'émission des commandes, pas leur application par Mautrix |
| C-18 | `!am alice@sans-nuage.fr` | Converti en `@alice:sans-nuage.fr` |
| C-19 | `!am @bot:sans-nuage.fr` (le bot lui-même) | Aucune invitation |
| C-20 | `!am @x:evilsans-nuage.fr` / `!am @a:b:sans-nuage.fr` avec `botusers=["sans-nuage.fr"]` | Premier refusé par la regex ; second **accepté** et invité tel quel (`legacy_defect`) — vérifié sur le traitement complet du message (`Callbacks.message`), et non par une exécution isolée de la regex |
| C-21 | Expéditeur `@x:evilsans-nuage.fr` | Passe le filtre `botusers` par `endswith` (`:192`). Avec `!am whatsapp` : le contrôle `allowed` (`:191`, qui exige `:sans-nuage.fr`) empêche toute action. Avec `!am reset` : commande non autorisée exécutée, `!wa set-relay` envoyé (`legacy_defect`, L2-AM-008) |
| C-22 | Invitation échouée (`RoomInviteError`) sur `!am <mxid>` | Message préfixé `!wa` |
| C-23 | Message émis par le bot lui-même | Ignoré |
| C-24 | `load_config` : fichier absent, fichier vide, `server` absent | Valeurs par défaut, `AttributeError`, résolution DNS (mockée) |
| C-25 | `ask_password` : un échec puis un succès | Deux appels à `login` ; configuration réécrite avec le token (`legacy_defect`) |

### 7.2 Tests unitaires

`mxid`, `config`, `i18n`, `mautrix`, `decisions`, `session`, `logs` sont des
fonctions pures ou des E/S locales dans `tmp_path`. `decisions` rejoue les
scénarios C-01 à C-23 sous forme de listes d'`Action`, dans les limites
d'une liste statique (E10-ARCH-01, Q-E10-01, §10.9) : la partie des
scénarios C-07, C-09, C-17 et C-22 qui dépend du résultat d'une action est
qualifiée en E12.

`decisions` couvre aussi, en E10, les configurations monoréseau et les
arbitrages du §10.7 (liste du §10.7.8) : WhatsApp seul et Signal seul ;
réseau désactivé avec seulement `enabled: false` ou avec des champs
facultatifs ; absence de commande et de délai exclusif vers un bridge
désactivé ; conservation des actions et délais indépendants et de leur
ordre ; refus internationalisé des demandes explicites autorisées, sans
autre effet de bord ; absence de redirection entre réseaux ; règles
historiques d'autorisation inchangées ; erreur d'invitation sans message
lorsque WhatsApp est désactivé (ARB-E10-04) ; relais des commandes
techniques par préfixe configuré, refus pour un réseau désactivé dont le
préfixe est renseigné, non-reconnaissance sans préfixe (ARB-E10-05) ;
invitations par un compte de bridge désactivé, MXID renseigné ou non
(ARB-E10-06) ; messages d'aide historiques inchangés (ARB-E10-07). `i18n`
couvre les traductions française et anglaise du message de refus.

### 7.3 Tests asynchrones

Avec `pytest-asyncio` et `AsyncMock` de `nio.AsyncClient` :

- `matrix_gateway` : ordre d'exécution, `asyncio.sleep` appelé avec les bonnes
  durées, arrêt sur chaque type d'erreur ; avec un réseau désactivé, aucune
  commande produite vers ce bridge pendant la gestion des erreurs (§10.7,
  E12) ;
- `auth` : les quatre branches de RT-AM-044 ;
- `bot` : filtre de démarrage, arrêt sur signal, mise à jour de l'état de
  synchronisation ;
- garde-fou : aucun `time.sleep` dans `src/` (analyse AST).

### 7.4 Tests de configuration

Pour chaque champ obligatoire du schéma du contrat runtime §3.1 : absence →
erreur nommée. S'y ajoutent les types (booléen refusé comme entier), les
bornes (TTL > 0, compteurs ≥ 1), `owner < technical`, au moins un réseau
activé, réseau inconnu, le regex invalide, la clé inconnue, `null` sur une
clé facultative, `runtime_contract_version`, `allowed_domains` vide, l'URL
du homeserver (schéma, identifiants, requête, fragment), `sslmode`,
`identifier_alphabet`, les valeurs par défaut de `bot.*`, et le chargement
de l'exemple exact du contrat runtime §12. Un chemin de secret inexistant
est accepté au chargement (D-02) ; le cas du fichier secret absent ou
illisible est testé en E13. En E9bis : contraintes ARB-E10-08 sur
`command_prefix` (table de l'étape E9bis).

### 7.5 Tests de sécurité et de non-divulgation

- Fixture globale : les valeurs secrètes factices (`MOT-DE-PASSE-TEST`,
  `syt_FAUX_TOKEN_TEST`) ne doivent apparaître dans **aucun** enregistrement
  de log capturé, sur toute la suite.
- Les messages de `ConfigError` et `AuthError` ne contiennent pas le contenu
  des fichiers secrets ; ceux de `ConfigError` ne reprennent aucune valeur
  fournie ni le texte des exceptions du parseur YAML (D-13).
- `repr()`/`str()` des dataclasses de configuration et de session masquent le
  token.
- `session.json` est créé en 0600 dans un répertoire 0700, et l'écriture est
  atomique (aucun fichier partiel en cas d'exception simulée).
- Aucun corps de message n'est journalisé (préparation du critère 2 du cdc
  §14).
- Le fichier de configuration n'est jamais ouvert en écriture.

### 7.6 Tests nécessitant un vrai serveur Matrix (protocole futur, non exécutés)

Environnement proposé : Synapse local jetable (`matrixdotorg/synapse`,
inscription par secret partagé) sur un poste de développement, **jamais** sur
les serveurs de staging ou de production sans accord explicite.

| ID | Protocole | Critère |
|---|---|---|
| I-1 | Démarrer le bot avec un fichier de mot de passe et un `/data/session` vide | Login réussi, `session.json` en 0600, aucun secret dans stdout/stderr |
| I-2 | Redémarrer | Token réutilisé, fichier de mot de passe non lu (retirer ses droits de lecture pour le prouver ; possible car E6 ne vérifie pas les secrets au chargement, D-02) |
| I-3 | Révoquer le token par l'API d'administration pendant l'exécution | Une seule réauthentification ; synchronisation reprise ; puis, avec un mauvais mot de passe : sortie avec le code 3 |
| I-4 | Envoyer `!am …` dans un salon, arrêter le bot, le redémarrer | La commande n'est pas rejouée (L2-AM-021) |
| I-5 | Inviter le bot par un compte autorisé, puis par un compte non autorisé | Comportements C-05 et C-01 |
| I-6 | Salon chiffré | Refus explicite, aucune commande traitée |
| I-7 | Configuration invalide | Code 2, message explicite |
| I-8 | `SIGTERM` | Sortie 0 en moins de 10 s, client fermé |
| I-9 | Mesure | Aucun blocage de la boucle > 100 ms pendant `!am whatsapp` (débogage asyncio `loop.slow_callback_duration`) |
| I-10 | Configuration Signal seul (WhatsApp désactivé) ; `!am <mxid>` dans un salon où le bot dispose des permissions Matrix requises (prérequis d'infrastructure) | Invitation Matrix réussie, sans promotion WhatsApp préalable ni délai associé ; ferme R-02 (E10-ARCH-03). Test transversal obligatoire du Lot 2 (Q-E10-04) : exécutable dès que le runtime et l'environnement d'intégration sont opérationnels ; réussite requise avant la clôture d'E17 ; sans gestion dynamique préventive des permissions ; ajouté le 2026-12-30 |

Ces tests doivent être réalisés avant la déclaration de fin du Lot 2 (critère
S-10). Ils ne l'ont pas été à la date de ce document.

#### Environnement d'intégration envisagé — étude de faisabilité

Consignée le 2026-12-29 (CONSOL-04) à partir de l'étude en lecture seule du
2026-11-06, complétée le 2026-11-07. **Il s'agit d'une étude de
faisabilité, et non d'une preuve de déploiement** : aucune VM n'a été
créée, aucun playbook exécuté, aucun test I-1 à I-9 réalisé. S-10 n'est pas
satisfait.

*Contexte et environnement envisagé* (cadre fixé par le propriétaire) :
poste de développement unique (TUXEDO, Ubuntu, 64 Go de RAM) ; VM
KVM/libvirt sur le réseau NAT de libvirt ; dimensionnement initial
4 vCPU, 8 Go de RAM, 40 Go de disque ; déploiement par Ansible en
réutilisant `6-ansible-role-matrix-stack` ; Synapse et sa base PostgreSQL
seulement ; fédération hors périmètre ; tests de fédération et de
préproduction sur la stack de test existante du réseau local.

*Faits vérifiés* :

| Fait | Vérification |
|---|---|
| Le rôle déploie un composant par play selon `matrix_component` (`postgres`, `synapse_users`, `synapse_bridges`, `bridges`) | `tasks/main.yml` du rôle, révision `0a00118` (2026-11-06, revérifié le 2026-12-29) |
| Le rôle cible Debian 12 (`meta/main.yml`) et installe Docker depuis le dépôt Debian de Docker | `meta/main.yml`, `tasks/install_docker.yml` (2026-12-29) |
| Valeurs par défaut : `matrix_bridges_enabled: false`, `matrix_federation_enabled: true`, `matrix_synapse_version: "latest"`, `matrix_postgres_version: "16"`, `docker_bind_address: "0.0.0.0"` | `defaults/main.yml` (2026-12-29) |
| Element Web, Element Call et Keycloak ne font pas partie du rôle (OIDC désactivé par défaut) | Lecture du rôle (2026-11-06) |
| Poste, le 2026-11-06 : `/dev/kvm` présent, `qemu-system-x86` installé, libvirt absent ; `ansible-core` 2.20.1 et collections `community.docker`, `community.general`, `community.postgresql` installées ; `ansible-lint` et `yamllint` absents | Relevé du 2026-11-06 |
| Poste, le 2026-12-29 : `virsh` et `virt-install` présents, service `libvirtd` actif, `/dev/kvm` présent, `ansible-core` 2.20.1 | Relevé du 2026-12-29 ; l'installation de libvirt est postérieure à l'étude |
| L'exemple staging du rôle référence pour PostgreSQL l'adresse de l'exemple production | Anomalie ANO-01 consignée dans le `README.md` du dépôt 6 (2026-12-29) |

*Conclusions d'analyse statique* (lecture du code, non confirmées par une
exécution) :

- aucune modification du rôle n'est indispensable pour déployer Synapse
  et PostgreSQL sur une seule VM Debian 12 : même hôte dans les groupes
  `matrix_db` et `matrix_users`, plays `postgres` puis `synapse_users`,
  aucun hôte dans `matrix_bridges` ;
- `matrix_postgres_host` doit valoir l'adresse de la VM et non
  `127.0.0.1` (dans le conteneur Synapse, `127.0.0.1` désigne le
  conteneur) ; une seule base, `synapse_users` ;
- avec `synapse_users`, les secrets du Synapse des bridges ne sont pas lus ;
  secrets nécessaires : superutilisateur et utilisateur PostgreSQL, trois
  secrets `matrix_users_*` ;
- reverse proxy, DNS et TLS ne sont pas nécessaires : accès direct en HTTP
  à `http://<IP NAT>:8008` depuis le poste ; variables proposées :
  `matrix_federation_enabled: false`, versions d'images épinglées,
  `server_name` propre à l'intégration (domaine en `.test`),
  inventaire et vault propres, sans copie des exemples staging ;
- sans fédération, tous les comptes partagent le même domaine :
  l'autorisation par domaine avec un second serveur réel (C-01, C-21)
  n'est pas testable sur cette VM ; pour I-5, le compte non autorisé est
  simulé par la configuration du bot.

*Hypothèses et propositions* (non validées) : réinitialisation par
snapshots libvirt (S0 système, S1 stack déployée, S2 comptes de test) ;
VM créée par `virt-install` et cloud-init ; réservation DHCP d'une adresse
fixe ; comptes de test créés par l'API d'administration de Synapse
(administrateur, compte ordinaire du bot, deux utilisateurs), mots de passe
hors dépôts ; levée des limites de débit par l'API d'administration (à
vérifier sur la version épinglée) ; salon chiffré d'I-6 créé avec
l'événement d'état `m.room.encryption` ; harnais d'intégration (fixtures,
provisionnement des comptes) dans `5-arn-messager`, le bot tournant depuis
le poste ; règle de pare-feu dans la VM bloquant le réseau local
(souhaitable). Modifications souhaitables, non indispensables, du rôle 6,
toutes soumises à accord : corriger l'exemple staging, variable de
configuration additionnelle de Synapse, adresse d'écoute propre à
PostgreSQL, prise en charge d'Ubuntu pour Docker.

*Limitations et risques non vérifiés* : le port PostgreSQL est publié sur
l'interface de la VM (`docker_bind_address: 0.0.0.0`) ; il est susceptible
d'être joignable depuis le poste et depuis tout autre système disposant
d'une connectivité vers la VM, notamment d'autres VM du même réseau
virtuel : le NAT de libvirt ne garantit pas à lui seul l'isolation entre
les VM de ce réseau. L'accessibilité réelle dépend de la configuration
réseau et du filtrage ; cette isolation reste à vérifier opérationnellement.
Cohabitation des règles de pare-feu de Docker et de libvirt sur le poste
non contrôlée ; un invité Ubuntu demanderait une modification du rôle.

*Validations opérationnelles restant à effectuer* : réseau NAT libvirt
actif et transfert réseau vérifié ; VM de base joignable par Ansible ;
chargement de l'inventaire (`ansible-inventory -i INVENTORY --list`) et
syntaxe du playbook (`ansible-playbook -i INVENTORY PLAYBOOK
--syntax-check`), deux contrôles statiques qui ne prouvent pas le bon
fonctionnement du déploiement ; isolation réseau effective de la VM et de
PostgreSQL ; déploiement des plays `postgres` et `synapse_users` ;
`GET /_matrix/client/versions` → 200 depuis le poste ; création des comptes
de test ; puis exécution d'I-1 à I-9 après E13 et E14, avec résultats
consignés (S-10).

*Questions ouvertes* :

1. Emplacement de l'inventaire d'intégration : dépôt 6
   (`examples/inventories/integration/`, avec accord), dépôt 5 (par exemple
   `tests/integration/infra/`) ou dépôt d'infrastructure externe.
2. Sort des quatre modifications souhaitables du rôle 6 : engager,
   reporter ou écarter.
3. Préparation du poste : l'installation de libvirt, ouverte le
   2026-11-07, est constatée le 2026-12-29 ; la configuration du réseau NAT
   et de la VM reste à décider.

### 7.7 Tests Mautrix reportés avant le Lot 3 (PF-AM-006, PF-AM-007)

À réaliser contre les **versions réellement déployées** des bridges, qui
doivent d'abord être épinglées (le rôle utilise `tag: latest`) :

1. Nom et syntaxe actuels de chaque commande : `set-relay`, `create` ou
   `create-group`, `invite-link`, `delete-portal`, `unbridge`, `ping`, `sync`
   ou `sync-portal`, `set-pl`, `reconnect`.
2. Format réel des puppets WhatsApp et Signal (`puppet_regex`, appliquée au
   localpart) et invariant de domaine D-06-C : domaine du bot, domaine des
   ghost puppets, `homeserver.domain`, `appservice.username_template`,
   namespaces de `registration.yaml`.
3. Création et exposition du salon-portail quand un correspondant contacte le
   numéro partagé ; invitation d'ARN-Messager dans ce salon.
4. Possibilité de déclencher `delete-portal`/`unbridge` sans action humaine
   (expiration, cdc §5.3).
5. Niveaux de pouvoir : protocole en 6 étapes du préflight §6 (promotion par
   `!am admin` uniquement).
6. Réponses textuelles du bot de bridge exploitables pour remplacer les délais
   fixes (L2-AM-013).

---

## 8. Séquence de commits proposée

Aucun de ces commits n'est créé par cette intervention. Les messages de
commit sont proposés par Claude sans ligne Co-Authored-By ni signature
d'assistance IA. Les commits sont exclusivement exécutés par l'utilisateur
humain.

| # | Message proposé | Contenu exact | Tests devant réussir |
|---|---|---|---|
| C1 | `chore: add pytest tooling and narrow .gitignore` | `pyproject.toml` (métadonnées, extras `test`, dépendances d'exécution inchangées), `tests/conftest.py` minimal sans faux objets `matrix-nio`, `.gitignore` | `pytest` (collecte), `compileall` |
| C2 | `refactor: guard entry point to allow importing the module` | `arn-messager.py` : `if __name__ == "__main__":` | Test de chargement du module |
| C3 | `test: characterize legacy bot behaviour at 8705fa8` | `tests/conftest.py` (faux objets `matrix-nio`), `tests/legacy/*` (C-01 à C-25) | Suite `legacy` complète |
| C4 | `build: pin runtime dependencies and drop E2EE extras` | `pyproject.toml`, `requirements.txt` | `legacy` + test d'import `nio` |
| C5 | `feat(mxid): add structured Matrix ID parsing` | `src/arn_messager/__init__.py`, `mxid.py`, `tests/unit/test_mxid.py` | `legacy` + `unit/test_mxid` |
| C6 | `feat(config): strict config loader aligned with runtime contract` | `config.py`, `config.example.yml`, tests et fixtures (`dnspython` conservé jusqu'à C16, D-08) | `legacy` + `unit` |
| C7 | `feat(logs): logging setup with secret redaction` | `logs.py`, `tests/security/test_logging.py` | `legacy` + `unit` + `security` |
| C8 | `refactor(i18n): stateless translator` | `i18n.py`, tests | idem |
| C9 | `refactor(mautrix): centralize bridge command strings per network` | `mautrix.py`, tests | idem |
| C9bis | `feat(config): rejeter les préfixes de commande ambigus (E9bis)` | `src/arn_messager/config.py`, `tests/unit/test_config_loader.py`, `tests/unit/test_mautrix.py` (commentaire uniquement, E9bis-D05) ; ARB-E10-08, E9bis-D01 à E9bis-D05 ; réalisé : `498de81` (2026-12-29) | Toutes les suites ; table de tests E9bis |
| C10 | `refactor: extract pure decision functions from callbacks` | `actions.py`, `decisions.py`, `tests/unit/test_decisions.py` ; `i18n.py` et `tests/unit/test_i18n_translator.py` limités au message de refus d'un bridge désactivé ; arbitrages ARB-E10-01 à ARB-E10-07 (§10.7) | Configuration de référence : `legacy` + `unit`, séquences identiques dans les limites d'une liste statique (E10-ARCH-01) ; configurations monoréseau : seules les différences autorisées par le §10.7 (ARB-E10-01 à ARB-E10-07) et E10-ARCH-03, testées ; critères E10-CA-01 à E10-CA-10 ; prérequis : C9bis et autorisation d'implémentation ; réalisé : `3b0c74aabb70f5288c68dd6244b6aa1a7fb1f77e` (2027-01-01) |
| C11 | `fix: parse MXIDs and domains instead of suffix matching` | `decisions.py`, inversion des tests `legacy_defect` concernés (liste dans le corps du message) | `unit` + `security` ; `legacy` adapté |
| C12 | `refactor: async Matrix gateway without blocking sleeps` | `matrix_gateway.py`, `tests/async/test_gateway.py`, garde-fou AST | Toutes les suites |
| C13 | `feat(session): file-based session store and non-interactive auth` | `session.py`, `auth.py`, tests | Toutes les suites |
| C14 | `feat: asyncio.run entry point, graceful shutdown, no event replay` | `__main__.py`, `bot.py`, tests CLI et bot | Toutes les suites |
| C15 | `feat: refuse commands in encrypted rooms` | `decisions.py`, `bot.py`, tests | Toutes les suites |
| C16 | `chore: remove legacy script and document configuration and session` | Suppression de `arn-messager.py` (sans shim), `tests/legacy/`, exemple vide ; retrait de `dnspython` (`pyproject.toml`, `uv.lock`, `requirements.txt`) ; `README.md`, `docs/CONFIGURATION.md`, `docs/SESSION.md` | `unit` + `async` + `security` |
| C17 | `ci: run test suite on GitHub Actions` | `.github/workflows/tests.yml` | Pipeline vert |

**Total : 18 commits (C1 à C17 et C9bis).**

---

## 9. Critères de sortie du Lot 2

| # | Critère | Moyen de vérification |
|---|---|---|
| S-01 | Les comportements historiques conservés sont couverts par des tests, avec une table de correspondance C-xx → test unitaire | Revue du message de C16 ; `pytest` |
| S-02 | Aucune occurrence de `sans-nuage`, `89.234.141.66` ou `mautrix_admin` dans `src/` et `tests/unit` | `grep -rn` vide |
| S-03 | Aucun préfixe `!wa`/`!sg` en dur dans `src/` (hors exemples et tests) | `grep` + revue |
| S-04 | Aucune comparaison `endswith`/`split(':')` sur des MXID dans `src/` | `grep` + tests `mxid` |
| S-05 | Aucun `time.sleep` dans `src/` | Test garde-fou AST |
| S-06 | Configuration invalide → code de sortie 2 et message explicite, sans trace Python | Tests CLI + I-7 |
| S-07 | Aucun secret factice dans les journaux sur toute la suite ; aucun corps de message journalisé | Fixture de sécurité |
| S-08 | Le fichier de configuration n'est jamais écrit ; session dans `/data/session/` en 0600/0700, écriture atomique | Tests `session` + I-1 |
| S-09 | `decisions.py` n'importe pas `nio` et est couvert à ≥ 90 % | Analyse d'import + couverture |
| S-10 | Tests d'intégration I-1 à I-10 exécutés sur un Synapse local, avec résultats consignés (I-10 ajouté le 2026-12-30, E10-ARCH-03) | Compte rendu joint |
| S-11 | CI verte sur `lot-2-refactorisation` | GitHub Actions |
| S-12 | `docs/CONFIGURATION.md` et `docs/SESSION.md` présents ; le contrat runtime a été harmonisé **avant E6** pour les décisions A-03, A-04, A-08 et les codes de sortie (§10.5), et reste cohérent avec l'implémentation finale | Revue |
| S-13 | Aucune fonctionnalité du Lot 3 introduite (pas de `!am code`, pas de PostgreSQL, niveau du propriétaire inchangé et paramétré) | Revue du diff |
| S-14 | Les points d'extension du Lot 3 sont identifiés dans `decisions.py` et `config.py` | Revue |
| S-15 | Aucun traitement ne produit de commande destinée à un bridge désactivé ; les opérations automatiques ignorées ne génèrent aucun délai associé ; les demandes explicites autorisées concernant un bridge désactivé produisent un refus internationalisé, sans autre effet de bord | Tests unitaires E10, tests asynchrones E12 lorsque pertinents, revue du code |
| S-16 | Toute configuration contenant un préfixe de commande ambigu (vide, contenant un caractère d'espacement au sens de `str.isspace()` (E9bis-D01), égal au préfixe réservé `!am`, ou identique au préfixe d'un autre réseau, même désactivé) est rejetée au chargement (code 2), sans normalisation | Tests de configuration E9bis, revue du code |

---

## 10. Risques, blocages et arbitrages

### 10.1 Arbitrages

Tous les arbitrages ont été validés par le propriétaire le 2026-11-06. La
colonne « Recommandation » est conservée dans sa rédaction d'origine ; la
colonne « État » consigne la décision.

| ID | Point | Exigences en présence | Recommandation | État |
|---|---|---|---|---|
| A-01 | Base du fork : `master`/`8705fa8` ou `upstream/testing` | Consigne : commit de référence `8705fa8` ; préflight et contrat établis sur `master` ; mais `upstream/testing` (31 commits, 2026-01) corrige une partie des défauts et suit les bridges récents | **Rester sur `8705fa8`** (base auditée, plus simple, sans la régression `event.body` ni le mot de passe en clair dans la configuration). Consulter `testing` comme **source d'information** pour PF-AM-007 (noms de commandes bridgev2, motif `@whatsapp_lid-`), sans fusion. | **VALIDÉ (2026-11-06)** — base `8705fa8`, aucune fusion de `upstream/testing` ; ses commits peuvent être étudiés individuellement |
| A-02 | Avenir des commandes historiques (`!am whatsapp/signal/ciao/sync/ping/reset`, relais admin, `!am <mxid>`) | cdc §8 (liste minimale qui ne les mentionne pas) vs objectif du Lot 2 (préserver le comportement) | Les conserver toutes au Lot 2 ; décider au démarrage du Lot 3 lesquelles disparaissent (`!am <mxid>` est a priori remplacé par §4) | **VALIDÉ (2026-11-06)** — commandes historiques conservées et caractérisées pendant le Lot 2 ; leur sort est décidé au Lot 3 |
| A-03 | Chemin du fichier de configuration dans le conteneur | RT-AM-014 (PROPOSED) : `/data/config.yml` ; PF-AM-010 et contrat §4 (CONFIRMED) : `/config/config.yml` | `/config/config.yml` (décision CONFIRMED la plus récente) ; corriger RT-AM-014 | **VALIDÉ (2026-11-06)** — `/config/config.yml` ; correction de RT-AM-014 avant E6 (§10.5) |
| A-04 | Clés absentes du contrat : `bot_name`, `lang`, `device_name` | Contrat §12 (schéma sans ces clés) vs code existant qui les utilise | Ajouter une section optionnelle `bot: {display_name, lang, device_name}` avec valeurs par défaut ; mettre à jour le contrat et le mapping Ansible | **VALIDÉ (2026-11-06)** — section `bot.*` optionnelle ; valeurs par défaut à documenter avant implémentation (E6) ; report dans le contrat avant E6 (§10.5) |
| A-05 | Forme `!am user@domaine` (conversion « e-mail ») | Existant vs cdc §13 (parsing strict) | La conserver, via `parse_mxid` | **VALIDÉ (2026-11-06)** — syntaxe `user@domaine` conservée, parsing strict |
| A-06 | Version de Python cible | Non spécifiée (RT-AM-005 ne traite que le CPU) ; poste local en 3.10.12 | `requires-python >=3.10`, CI en 3.10 et 3.12 ; l'image du Lot 4 fixera la version | **VALIDÉ (2026-11-06)** — Python ≥ 3.10 ; CI en 3.10 et 3.12 |
| A-07 | Conserver un script `arn-messager.py` de compatibilité | Aucun déploiement historique à maintenir pour ce fork | Supprimer, point d'entrée `python -m arn_messager` | **VALIDÉ (2026-11-06)** — suppression sans shim en fin de Lot 2 (E16), une fois le nouveau point d'entrée et les tests validés |
| A-08 | Clé de configuration inconnue | RT-AM-019 (TO_VALIDATE) | Échec au démarrage (code 2) | **VALIDÉ (2026-11-06)** — clé inconnue refusée, erreur de configuration explicite, code 2 ; report dans le contrat avant E6 (§10.5) |
| A-09 | Gestion des dépendances : `pyproject.toml` et `requirements.txt` | Une seule liste à maintenir ; installation historique par `pip install -r requirements.txt` (README) | `pyproject.toml` source unique ; `requirements.txt` généré | **VALIDÉ (2026-11-08)** — `pyproject.toml` est l'unique source de vérité ; `requirements.txt` est conservé comme export généré (`uv export --format requirements-txt --no-emit-project -o requirements.txt`), jamais édité à la main |
| A-10 | Verrouillage des dépendances | Installations reproductibles ; compatibilité Python 3.12 et 3.14 | `uv.lock` versionné | **VALIDÉ (2026-11-08)** — `uv.lock` généré par `uv lock` et versionné ; le projet reste compatible avec Python 3.12 et 3.14 (`requires-python >=3.10` inchangé, A-06) |

### 10.2 Risques et points ouverts

| Point | État | Impact concret sur le Lot 2 |
|---|---|---|
| PF-AM-001 — provenance Git du bot | CONFIRMED (résolu) | Historique présent ; référence vérifiée |
| Branche `lot-2-refactorisation` déjà créée et publiée | CONFIRMED | Aucun ; elle pointe sur `8705fa8`, conformément à A-01 ; synchronisation avec `origin` vérifiée par le propriétaire le 2026-11-06 |
| Divergence `upstream/testing` | Tranché (A-01, 2026-11-06) | Non fusionnée ; consultée comme source d'information uniquement |
| Rejeu des événements au redémarrage (L2-AM-021) | TO_VALIDATE | Correction prévue en E14 ; confirmation par I-4 |
| Comportement de `sync_forever` sur token révoqué avec `nio` 0.25+ | TO_VALIDATE | Détermine l'implémentation d'E13 ; confirmation par I-3 |
| Changement d'API `nio` 0.20 → 0.25/0.26 | Vérification statique faite (E4, `matrix-nio` 0.26.0, `tests/test_nio_compat.py`) ; comportement réel TO_VALIDATE | Signatures et classes confirmées ; I-1 obligatoire avant la sortie |
| Sérialisation des callbacks `nio` (L2-AM-013) | CONFIRMED (limite connue) | Pas de parallélisation au Lot 2 ; documenté |
| Compatibilité des commandes Mautrix (PF-AM-007) | OUT_OF_SCOPE Lot 2 (Lot 3) | Chaînes centralisées sans modification ; bridges en `latest` dans le rôle, à épingler avant les tests |
| Reconnaissance des ghost puppets (D-06-C) | Décision validée et documentée (2026-11-15) ; vérification technique différée (E11, intégration) | Invariant « bot et puppets sur le même domaine » observé sur le déploiement actuel, à vérifier en intégration (préflight) |
| Niveaux de pouvoir (PF-AM-006) | OUT_OF_SCOPE Lot 2 (Lot 3) | Promotion historique à 100 conservée (D-01) ; `owner` validé en E6 mais non utilisé |
| PF-AM-013 — antichambre non chiffrée, absente du cdc | OUT_OF_SCOPE Lot 2 (Lot 3) | Seul le refus des salons chiffrés est fait en E15 |
| PostgreSQL, migrations | OUT_OF_SCOPE | Section `postgresql` validée mais inutilisée |
| Dockerfile, non-root, healthcheck | OUT_OF_SCOPE (Lot 4) | Objet d'état préparé en E14 |
| Serveur Synapse de test local non disponible | TO_VALIDATE | Sans lui, S-10 ne peut pas être satisfait ; le Lot 2 ne peut alors pas être déclaré terminé |
| Codes de sortie (RT-AM-013) | CONFIRMED dans le contrat (2026-11-15) | Codes 0/1/2/3 (§10.4) |
| Incohérences documentaires (fichiers nommés v3, contenu v4 ; « cdc v2 » sans numéro dans le cdc) | Harmonisation effectuée pour v3/v4 (2026-11-15 : noms conservés, version par le titre interne, RT-AM-069 corrigé) ; « cdc v2 » toujours sans numéro dans le cdc | Aucun impact technique ; numérotation du cdc à décider lors d'une prochaine révision |
| Harmonisation du contrat avant E6 (P1, §10.5) | Effectuée le 2026-11-15 ; E6 réalisée depuis (`8cc431b`) | — |
| Gestion des réseaux désactivés (E9-A03) | Décisions validées le 2026-12-03 : ARB-E10-01 à ARB-E10-03 (§10.7) | Exceptions arbitrées à l'iso-fonctionnalité d'E10 pour les configurations monoréseau |
| Erreur historiquement préfixée WhatsApp, WhatsApp désactivé | Tranché : ARB-E10-04 (2026-12-03) | Aucun message dans le salon, erreur journalisée ; absence de retour utilisateur acceptée (limite UX du Lot 2) |
| Commande technique d'un admin vers un réseau désactivé | Tranché : ARB-E10-05 (2026-12-03) | Préfixes configurés seulement ; refus si le préfixe est renseigné, non-reconnaissance sinon |
| Invitation par un compte de bridge désactivé | Tranché : ARB-E10-06 (2026-12-03) | Chemin historique, commandes et délais exclusifs vers le bridge désactivé retirés |
| Messages d'aide historiques | Tranché : ARB-E10-07 (2026-12-03) | Inchangés ; adaptation aux réseaux disponibles reportée au Lot 3 |
| Préfixes ambigus | Décision validée : ARB-E10-08, précisée par E9bis-D01 à E9bis-D05 (2026-12-29) ; implémentée et qualifiée (C9bis `498de81`) ; code de sortie 2 qualifié en E14 (AUD-E9B-OBS-02) | Prérequis d'E10 ; restriction de configurations acceptées par E6 assumée sans changement de `runtime_contract_version` (E9bis-D02) |
| R-01 : filtre historique `botusers` dans l'architecture à deux domaines (§10.7.9) | Résolu au plan architectural par E10-ARCH-02 (2026-12-30), précisé par Q-E10-03 ; implémentation en attente (E11 exclusivement, Q-E10-02) | Exception au filtre initial limitée aux MXID exacts `networks.*.bot` ; `matrix.technical_accounts` exclu ; aucun domaine de bridge autorisé implicitement ; contrat §3.1 et RT-AM-046 (E10-DOC-01) |
| R-02 : nécessité de la promotion du bot avant `!am <mxid>` lorsque WhatsApp est désactivé (§10.7.9) | Comportement fixé par ARB-E10-01, ARB-E10-03 et E10-ARCH-03 (2026-12-30) ; **ouvert opérationnellement** jusqu'à la réussite d'I-10 | Permissions Matrix requises : prérequis d'infrastructure ; qualification par le test transversal I-10, requis avant la clôture d'E17 (Q-E10-04) |
| Réserves du chargeur de configuration RES-E6-01 à RES-E6-05 (E6) | Ouvertes ; RES-E6-01 à arbitrer, RES-E6-02 à RES-E6-05 durcissements facultatifs à arbitrer (consignées le 2026-12-29) | Aucun comportement modifié ; hors périmètre d'E9bis, sauf la part de RES-E6-03 couverte par ARB-E10-08 |
| Écarts documentaires résiduels (§10.8) | Consignés le 2026-12-29 : ECD-01 ouvert (notification en salon chiffré, avant E15) ; ECD-02 à ECD-05 corrigés documentairement le 2026-12-29 | Aucun impact technique ; aucune exigence modifiée |
| Décisions architecturales d'E10 (§10.9) | Validées : E10-ARCH-01 à E10-ARCH-06 (2026-12-30) ; Q-E10-01 à Q-E10-04 et E10-DOC-01 (consignées le 2026-12-31) ; implémentation d'E10 autorisée (E10-PREP-FINAL-01), réalisée et clôturée (C10 `3b0c74a`, E10-R1-FINAL-01) | Liste statique d'actions ; séparation E10/E11 ; qualification répartie E10/E12 ; arrêt au premier échec en E12 ; I-10 transversal ; syntaxe canonique stricte au Lot 3 (Q-LOT3-01 reportée) |

Aucun point n'est `BLOCKING` au sens d'un empêchement technique. E0 à E9bis
sont réalisées. E10 peut porter sur la configuration de référence et, en
monoréseau, sur les chemins tranchés par ARB-E10-01 à ARB-E10-07 et
E10-ARCH-03 ; R-01 est tranché au plan architectural (E10-ARCH-02,
implémentation en E11) et R-02 reste ouvert opérationnellement jusqu'à I-10.
Son implémentation exige l'autorisation explicite du propriétaire (non donnée
au 2026-12-31) ; les questions Q-E10-01 à Q-E10-04 sont tranchées
(§10.9.5) ; seule Q-LOT3-01 reste ouverte, reportée au Lot 3.

### 10.3 Orientations P1 à P5

Acceptées par le propriétaire le 2026-11-06 comme **travaux de
vérification**. Elles ne sont pas toutes considérées comme techniquement
résolues ; chacune est close par les étapes et tests indiqués. (Les
identifiants P1 à P5 désignent ici des orientations et ne se confondent pas
avec les priorités P0 à P3 des constats du §4.)

| ID | Orientation | Rattachement dans ce plan | État |
|---|---|---|---|
| P1 | Harmonisation du contrat runtime | §10.5 ; S-12 | Acceptée — harmonisation effectuée le 2026-11-15 (§10.5, §10.6) et validée ; E6 réalisée (`8cc431b`) ; alignements ultérieurs au §10.7 (DOC-E10-01) |
| P2 | Session Matrix persistante dans `/data/session/` | E13 ; I-1, I-2, I-3 ; S-08 | Acceptée — non résolue |
| P3 | Anti-rejeu des événements au redémarrage | L2-AM-021 ; E14 ; I-4 | Acceptée — non résolue |
| P4 | Salons chiffrés : aucune commande traitée | L2-AM-024 ; E15 ; I-6 | Acceptée — non résolue ; la notification de refus reste à trancher (voir E15) |
| P5 | Tests d'intégration sur Synapse jetable | §7.6 (I-1 à I-10) ; S-10 | Acceptée — non résolue, aucun Synapse jetable disponible à ce jour |

### 10.4 Codes de sortie

Confirmés par le propriétaire le 2026-11-06 :

| Code | Signification |
|---|---|
| 0 | Arrêt normal (y compris sur `SIGTERM`/`SIGINT`) |
| 1 | Erreur inattendue |
| 2 | Configuration invalide (dont clé inconnue, A-08) |
| 3 | Échec d'authentification (après la réauthentification unique) |

Implémentation en E14 ; vérification par les tests CLI, I-3, I-7 et I-8.

### 10.5 Harmonisation du contrat runtime avant E6

Exigence fixée en E0 (2026-11-06) : le contrat runtime
(`../8-matrix-stack-docs/CONTRACT-ARN-MESSAGER-RUNTIME-ANSIBLE-v3.md`, titre interne v4) devait
être harmonisé **avant le démarrage d'E6**, et non en fin de lot, pour
refléter :

- A-03 : `/config/config.yml` (correction de RT-AM-014, qui proposait
  `/data/config.yml`) ;
- A-04 : section optionnelle `bot.*` et ses valeurs par défaut ;
- A-08 : refus des clés inconnues (RT-AM-019) ;
- §10.4 : codes de sortie 0/1/2/3 (RT-AM-013).

Le contrat est un document commun : ses modifications sont proposées
séparément et nécessitent la validation explicite du propriétaire.

**État au 2026-11-15** : harmonisation effectuée (D-01 à D-13, puis D-06-C,
puis corrections de la revue documentaire finale) : RT-AM-013, 014, 016,
019 et 026 `CONFIRMED` ; RT-AM-020, 052 et 069 précisés ; schéma et règles
de validation au §3.1 du contrat ; section `bot` dans l'exemple §12 et le
mapping §13, avec les règles de génération du template. **Validation
humaine attendue** avant E6.

### 10.6 Arbitrages préalables à E6 (D-01 à D-13)

Issus de l'audit préparatoire d'E6 (écarts E6-GAP-001 à 019), validés par le
propriétaire le 2026-11-15. La règle normative de configuration est au
contrat runtime §3.1 ; ce tableau consigne les décisions et leur échéance.

| ID | Décision | Échéance |
|---|---|---|
| D-01 | Lot 2 : promotion historique au niveau 100 conservée (constante nommée en E10) ; E6 valide la règle générale `owner < technical`, la configuration de référence étant `owner: 50`, `technical: 100` (d'autres valeurs respectant l'ordre sont acceptées, contrat runtime §3.1) ; `owner` n'est pas utilisé au Lot 2 ; niveau configuré appliqué au Lot 3 | E6, E10, Lot 3 |
| D-02 | Secrets : syntaxe des chemins seulement au chargement (absolus, non vides) ; secret Matrix lu seulement si une authentification est nécessaire (E13) ; secret PostgreSQL vérifié à son utilisation (Lot 3) ; I-2 préservé | E6, E13, Lot 3 |
| D-03 | `runtime_contract_version: 1` clé racine obligatoire, entier `1` seul admis ; sinon code 2 ; distincte de la version du document et du tag de l'image | E6 |
| D-04 | `claims.identifier_alphabet` facultatif, défaut cdc §4.2 ; valeur personnalisée : caractères ASCII distincts, au moins 2 ; génération au Lot 3 | E6, Lot 3 |
| D-05 | `networks` obligatoire ; ensemble fermé `whatsapp`/`signal` ; au moins un réseau activé ; seul `enabled: false` exigé pour un réseau désactivé, autres champs présents validés ; `shared_number: ""` admis ; aucun mode sans réseau | E6 |
| D-06 | Puppets : `parse_mxid`, contrôle du domaine, puis `re.fullmatch` sur le localpart ; exemples corrigés ; formats réels à vérifier en intégration. Le domaine de référence est précisé par D-06-C (domaine du bot du réseau, comparé selon les règles d'E5) ; la formulation initiale « contrôle du domaine par `is_allowed` » est remplacée par cette règle | E6 (compilation), E11 (application), Lot 3 (valeurs) |
| D-06-C | Domaine de référence des ghost puppets = nom de serveur de `networks.<réseau>.bot` (comparaison selon E5), cumulé avec `re.fullmatch` sur le localpart ; jamais `matrix.allowed_domains` ; aucun champ `puppet_domain(s)` ; double puppeting non reconnu ; invariant « bot et puppets sur le même domaine » vérifié en intégration, pas par le chargeur ; exemples `whatsapp_.+` / `signal_.+` | E6 (validation statique), E11 (reconnaissance), intégration |
| D-07 | `homeserver_url` : `http` ou `https` explicites, jamais ajoutés ; hôte et port valides ; refus des identifiants intégrés, requêtes et fragments ; aucune connexion ; HTTPS recommandé ou imposé en production par le déploiement | E6 |
| D-08 | `dnspython==2.3.0` conservé tant que le script historique en dépend ; aucune découverte DNS en E6 ; retrait en E16 après vérification des imports | E6, E16 |
| D-09 | `bot.display_name` facultatif, défaut `ARN-Messager`, non vide, `null` refusé ; E6 ne modifie pas le profil Matrix | E6 |
| D-10 | `bot.lang` facultatif, défaut `en_US`, valeurs `en_US`/`fr_FR` ; inconnue, vide ou `null` refusée ; aucune traduction en E6 | E6 |
| D-11 | `bot.device_name` facultatif, défaut stable `ARN-Messager`, non vide ; distinct du `device_id` ; session en E13 | E6, E13 |
| D-12 | Le futur rôle omet `bot` par défaut, n'émet que les champs configurés, jamais de `null` ; défauts appliqués par le chargeur Python ; aucune modification du rôle maintenant | Lot 5 |
| D-13 | Clés inconnues refusées (A-08) ; code 2 ; erreurs avec chemin YAML et contrainte, sans valeur ni contenu de secret, sans propagation brute des exceptions (parseur YAML compris) ; `allowed_domains` non vide | E6 |

**Point fermé le 2026-11-15 par D-06-C** : la liste de domaines à utiliser
pour reconnaître les puppets, laissée ouverte par D-06, est le nom de
serveur du bot de chaque réseau ; `matrix.allowed_domains` (domaines des
utilisateurs) n'est pas utilisé. Règle normative : contrat runtime §3.1.

### 10.7 Arbitrages préalables à E10 — Gestion des réseaux désactivés

Arbitrages validés par le propriétaire le 2026-12-03, après la clôture d'E9 (`c8b14ef`), à la suite du point de vigilance E9-A03.

> **Statut des sous-sections** (ajout de consolidation, 2026-12-03) :
> - *Décisions validées* : ARB-E10-01 à ARB-E10-08 (§10.7.2) et les règles
>   qui les déclinent (§10.7.3 à §10.7.8).
> - *Propositions d'implémentation, à confirmer lors d'E10* : clé de
>   traduction `bridge_disabled` et formulation exacte des messages de
>   référence (§10.7.5).
> - *Points ouverts, à arbitrer avant implémentation* : points résiduels
>   R-01 et R-02 (§10.7.9) — tranchés au plan architectural le 2026-12-30
>   par E10-ARCH-02 et E10-ARCH-03 (§10.9) ; R-02 reste ouvert
>   opérationnellement jusqu'à I-10. Les quatre cas initialement ouverts et le cas
>   des préfixes non identifiables (§10.7.5) sont tranchés (ARB-E10-04 à
>   ARB-E10-08, 2026-12-03).
> - E9-A03 désigne le point de vigilance de l'audit indépendant d'E9. La
>   mention de `matrix_gateway.py` (§10.7.3) s'applique à partir d'E12.

#### 10.7.1 Contexte

La décision D-05 autorise les configurations dans lesquelles un seul réseau est activé. Pour un réseau désactivé, seul le champ `enabled: false` est obligatoire.

Le comportement historique de `8705fa8` suppose néanmoins la disponibilité simultanée des bridges WhatsApp et Signal dans plusieurs séquences :

- reconnexion systématique à WhatsApp lors d'une invitation ;
- commande `!am reset` visant systématiquement WhatsApp ;
- promotion du propriétaire via WhatsApp puis Signal ;
- émission de messages d'erreur préfixés par le préfixe WhatsApp.

La reproduction inconditionnelle de ces séquences serait incompatible avec certaines configurations valides selon D-05.

Les arbitrages suivants définissent les exceptions explicitement autorisées à l'iso-fonctionnalité d'E10.

#### 10.7.2 Registre des décisions

| ID | Décision | État | Échéance |
|---|---|---|---|
| ARB-E10-01 | L'activation des bridges est déterminée exclusivement par `networks.*.enabled`. Aucune commande ne doit être produite à destination d'un bridge désactivé. Aucune redirection automatique vers un autre bridge. | VALIDÉ | E10 |
| ARB-E10-02 | Une demande explicite d'opération nécessitant un bridge désactivé produit un message de refus internationalisé invitant l'utilisateur à consulter son administrateur. | VALIDÉ | E10 |
| ARB-E10-03 | Une commande automatique ignorée en raison de la désactivation du bridge entraîne également la suppression du délai exclusivement associé à cette commande. Les délais indépendants sont conservés. | VALIDÉ — option A | E10 |
| ARB-E10-04 | Échec d'une invitation Matrix lorsque WhatsApp est désactivé : aucun message d'erreur préfixé par WhatsApp, aucun message non préfixé dans le salon, aucune redirection vers Signal ; erreur journalisée selon E7. Absence de retour utilisateur acceptée comme limite UX du Lot 2. | VALIDÉ — option A | E10 (action), E12 (gestion des erreurs) |
| ARB-E10-05 | Commandes techniques des admins reconnues par les seuls préfixes configurés, suivis d'un espace, sur la chaîne déjà traitée par `strip()`. Réseau activé : relais historique ; réseau désactivé avec préfixe renseigné : refus internationalisé ; réseau désactivé sans préfixe : commande non reconnue, traitement historique poursuivi. Aucun préfixe par défaut ni codé en dur ; corrections d'autorisation en E11. | VALIDÉ — option A | E10 |
| ARB-E10-06 | Invitation par un compte de bridge désactivé : chemin historique, avec ARB-E10-01 et ARB-E10-03. MXID renseigné et reconnu : chemin d'invitation par un compte de bridge ; MXID absent : chemin des autres invitations, sous les conditions historiques. Reconnexion WhatsApp et son délai conservés si WhatsApp est activé, supprimés sinon ; aucun `set-relay` vers un bridge désactivé ; actions et messages indépendants conservés ; aucun refus systématique ni redirection. | VALIDÉ — option A | E10 |
| ARB-E10-07 | Messages d'aide historiques (`ask_im`, `ask_portal_admin`) conservés, même s'ils mentionnent un bridge désactivé ; adaptation dynamique reportée au Lot 3. | VALIDÉ — option A | E10 |
| ARB-E10-08 | Préfixes ambigus rejetés au chargement : tout préfixe renseigné est non vide, sans caractère d'espacement, différent de `!am`, unique entre réseaux (réseaux désactivés compris), comparé en tenant compte de la casse ; aucune normalisation ni priorité ; pas d'obligation de commencer par `!` ; un réseau désactivé peut omettre son préfixe. Extension des règles d'E6. | VALIDÉ — option A | E9bis (C9bis) |

Décisions d'application d'ARB-E10-08, validées le 2026-12-29 (option A) et
détaillées à l'étape E9bis, sans modification du périmètre de l'arbitrage :
E9bis-D01 (définition d'un caractère d'espacement par `str.isspace()`),
E9bis-D02 (`runtime_contract_version` maintenu à `1`, RT-AM-069), E9bis-D03
(erreur d'unicité unique sur `networks`), E9bis-D04 (comparaison d'unicité
limitée aux préfixes présents et individuellement valides) et E9bis-D05
(actualisation du seul commentaire obsolète de `tests/unit/test_mautrix.py`).

#### 10.7.3 Source de vérité et responsabilités

La configuration introduite en E6 constitue l'unique source de vérité pour déterminer les réseaux activés.

Exemple de configuration partielle illustrant une installation Signal sans WhatsApp :

```yaml
networks:
  whatsapp:
    enabled: false
  signal:
    enabled: true
```

Les autres champs obligatoires du réseau Signal ne sont pas représentés dans cet extrait.

Aucun nouveau fichier de configuration, aucune nouvelle clé YAML et aucune modification du schéma défini par D-05 ne sont nécessaires.

La répartition des responsabilités est la suivante :

- `config.py` : charge et valide la configuration conformément à D-05 ;
- `decisions.py` : contrôle l'activation du réseau avant de produire les actions correspondantes ;
- `mautrix.py` : construit les chaînes de commandes à partir de la configuration du réseau, sans décider de leur autorisation ou de leur exécution ;
- `i18n.py` : fournit les messages de refus internationalisés ;
- `matrix_gateway.py` : exécute les actions produites et respecte les mêmes contraintes d'activation lorsqu'il traite les erreurs d'exécution.

Un réseau désactivé ne doit pas nécessiter l'instanciation d'un objet `BridgeCommands`. L'absence de `bot`, de `command_prefix` ou de `puppet_regex` pour ce réseau ne doit provoquer aucune exception pendant le traitement d'un événement.

La présence de ces champs dans la configuration d'un réseau désactivé ne constitue pas une autorisation d'utilisation du bridge.

#### 10.7.4 Opérations automatiques

Les opérations automatiques destinées à un bridge désactivé sont ignorées silencieusement.

En particulier :

- aucune reconnexion automatique à WhatsApp lorsque WhatsApp est désactivé ;
- aucune promotion automatique via un bridge désactivé ;
- aucune commande de configuration du relais à destination d'un bridge désactivé ;
- aucun délai exclusivement associé à une commande ignorée ;
- aucune substitution d'une commande WhatsApp par une commande Signal, ou inversement.

Les actions indépendantes du bridge désactivé restent exécutables selon les règles historiques.

L'ordre relatif des actions conservées ne doit pas être modifié.

#### 10.7.5 Demandes explicites des utilisateurs

Lorsqu'un utilisateur demande une opération nécessitant un bridge désactivé, et que cette demande satisfait les conditions historiques d'autorisation applicables, le bot refuse l'opération et produit un message explicite.

Message de référence en français :

> Le bridge {network} est désactivé. Consultez votre administrateur.

Message de référence en anglais :

> The {network} bridge is disabled. Please contact your administrator.

Clé de traduction proposée : `bridge_disabled`.

Le paramètre `network` désigne le nom du réseau concerné : WhatsApp ou Signal.

Le message est produit par `Translator`, conformément à l'architecture introduite en E8.

Une demande refusée pour cause de désactivation du bridge ne doit entraîner :

- aucune commande Mautrix ;
- aucune invitation de compte ;
- aucune promotion de niveau de pouvoir ;
- aucune modification de l'état du salon ;
- aucune attente associée à l'opération refusée.

Cette règle ne modifie pas les conditions historiques d'autorisation. Les corrections de parsing et d'autorisation prévues en E11 restent hors du périmètre d'E10.

Le relais des commandes techniques des administrateurs est également soumis à l'activation du bridge concerné. Le traitement des préfixes doit respecter la configuration, sans réintroduire de préfixes codés en dur.

Les cas dans lesquels le réseau visé ne peut pas être identifié de manière non ambiguë, notamment lorsqu'un réseau désactivé ne possède pas de préfixe, doivent être soumis à arbitrage avant implémentation.

*Résolution (DOC-E10-03, 2026-12-03)* : ces cas sont tranchés par ARB-E10-05 (seuls les préfixes configurés, suivis d'un espace, sont reconnus ; sans préfixe renseigné, la commande n'est pas reconnue comme commande technique du réseau et le traitement historique se poursuit) et par ARB-E10-08 (les préfixes renseignés sont non ambigus dès le chargement). Les préfixes personnalisés constituent une substitution autorisée par le plan, et non une exigence de reproduction des anciens préfixes codés en dur.

#### 10.7.6 Matrice fonctionnelle

| Opération | WhatsApp et Signal activés | WhatsApp seul | Signal seul |
|---|---|---|---|
| Reconnexion historique WhatsApp | Commande et délai | Commande et délai | Aucune action |
| Promotion automatique WhatsApp | Commande | Commande | Aucune commande |
| Promotion automatique Signal | Commande | Aucune commande | Commande |
| Demande explicite WhatsApp autorisée | Comportement historique | Comportement historique | Message de refus |
| Demande explicite Signal autorisée | Comportement historique | Message de refus | Comportement historique |
| `!am reset` satisfaisant les conditions historiques | `set-relay` WhatsApp | `set-relay` WhatsApp | Message de refus |
| Redirection automatique vers un autre réseau | Interdite | Interdite | Interdite |
| Promotion du bot avant `!am <mxid>` (`set-pl` du bot via WhatsApp) | Commande et délai | Commande et délai | Aucune commande, aucun délai ; invitation directe, sans promotion Signal substituée (ARB-E10-01, ARB-E10-03, E10-ARCH-03 ; R-02 qualifié par I-10) |
| Erreur d'invitation sur `!am <mxid>` (préfixe WhatsApp historique) | Message préfixé WhatsApp | Message préfixé WhatsApp | Aucun message ; erreur journalisée (ARB-E10-04) |
| Invitation par le bot WhatsApp, MXID renseigné (DOC-E10-02) | Historique | Historique | `join` ; ni reconnexion WhatsApp ni son délai ; aucun `set-relay` WhatsApp ; `ask_portal_admin` conservé (ARB-E10-06) |
| Invitation par le bot Signal, MXID renseigné (DOC-E10-02) | Historique | `join` ; reconnexion WhatsApp et délai ; aucun `set-relay` Signal ; `ask_portal_admin` conservé (ARB-E10-06) | `join` ; ni reconnexion WhatsApp ni son délai ; `set-relay` Signal ; `ask_portal_admin` |
| Invitation par un compte de bridge désactivé dont le MXID n'est pas renseigné | — | Chemin historique des autres invitations, sous les conditions historiques (ARB-E10-06) | Idem |
| Commande technique d'un admin, préfixe configuré d'un réseau activé | Relais historique | Relais historique | Relais historique |
| Commande technique d'un admin, préfixe renseigné d'un réseau désactivé | — | Message de refus | Message de refus |
| Commande technique d'un admin, réseau désactivé sans préfixe renseigné | — | Non reconnue ; traitement historique poursuivi (ARB-E10-05) | Idem |
| Messages d'aide `ask_im` et `ask_portal_admin` | Historiques | Historiques, inchangés (ARB-E10-07) | Historiques, inchangés (ARB-E10-07) |

La configuration dans laquelle tous les réseaux sont désactivés reste invalide selon D-05.

#### 10.7.7 Périmètre de l'iso-fonctionnalité

Deux référentiels de validation sont distingués :

**Configuration de référence avec les deux réseaux activés :**

- conservation des séquences historiques caractérisées en E3 ;
- conservation des défauts `legacy_defect` jusqu'à leur étape de correction respective ;
- maintien des verbes historiques centralisés en E9 ;
- maintien du niveau de promotion historique à 100 conformément à D-01 ;
- aucune correction anticipée de parsing, d'autorisation ou de gestion des erreurs.

**Configuration avec un seul réseau activé :**

- application des arbitrages ARB-E10-01 à ARB-E10-07 (ARB-E10-08 s'applique au chargement, quelle que soit la configuration) ;
- conservation des comportements historiques non affectés par ces arbitrages ;
- documentation et couverture par des tests de chaque différence intentionnelle.

Les adaptations monoréseau constituent des exceptions validées à l'iso-fonctionnalité. Elles ne justifient aucune autre modification fonctionnelle.

#### 10.7.8 Validation

Les tests d'E10 doivent couvrir :

1. Les scénarios historiques C-01 à C-23 avec les deux réseaux activés, en tenant compte des substitutions déjà autorisées par le plan et des limites d'une liste statique d'actions (E10-ARCH-01, §10.9).
2. Les configurations WhatsApp seul et Signal seul.
3. Les réseaux désactivés contenant uniquement `enabled: false`.
4. Les réseaux désactivés contenant également des champs facultatifs valides.
5. L'absence de commande automatique destinée à un réseau désactivé.
6. L'absence des délais exclusivement associés aux commandes ignorées.
7. La conservation des délais et actions indépendants.
8. Le refus des demandes explicites autorisées concernant un bridge désactivé.
9. L'absence d'effets de bord consécutifs à ces demandes refusées.
10. L'absence de redirection automatique entre les réseaux.
11. Les traductions française et anglaise du message de refus.
12. L'absence de modification des règles historiques d'autorisation.
13. L'absence de message dans le salon pour une erreur d'invitation lorsque WhatsApp est désactivé, et la journalisation de l'erreur (ARB-E10-04).
14. La reconnaissance des commandes techniques par les seuls préfixes configurés suivis d'un espace, le refus pour un réseau désactivé dont le préfixe est renseigné et la non-reconnaissance sans préfixe (ARB-E10-05).
15. Les invitations par un compte de bridge désactivé, MXID renseigné ou non, dans chaque configuration (ARB-E10-06).
16. La conservation des messages d'aide historiques (ARB-E10-07).
17. Le rejet des préfixes ambigus au chargement (ARB-E10-08), testé en E9bis.

Les tests historiques de `tests/legacy/` restent inchangés.

Toute différence de comportement non couverte par les arbitrages ARB-E10-01 à ARB-E10-08 ou par une décision antérieure validée doit être signalée au propriétaire avant implémentation.

#### 10.7.9 Limites et points de vigilance

Les quatre cas initialement laissés ouverts sont tranchés le 2026-12-03 :

- erreur d'invitation Matrix historiquement préfixée par le préfixe WhatsApp lorsque WhatsApp est désactivé : ARB-E10-04 ;
- identification d'une commande technique destinée à un réseau désactivé dépourvu de préfixe : ARB-E10-05 et ARB-E10-08 ;
- invitation provenant d'un compte de bridge désactivé, notamment lorsque son MXID n'est plus renseigné : ARB-E10-06 ;
- présentation des commandes disponibles dans les messages d'aide historiques : ARB-E10-07.

Limites acceptées : absence de retour utilisateur après une erreur d'invitation lorsque WhatsApp est désactivé (ARB-E10-04) ; messages d'aide pouvant mentionner un bridge désactivé (ARB-E10-07).

Points résiduels, à arbitrer avant l'implémentation des chemins concernés :

- **R-01 — Filtre historique `botusers` dans l'architecture à deux domaines.** Le script historique n'accepte une invitation que si l'expéditeur termine par un domaine de `botusers` (`invite:119`), avant toute reconnaissance d'un compte de bridge (`invite:142`). Aucun document ne fixe la correspondance de `botusers` dans le schéma du contrat. Si elle est assurée par `matrix.allowed_domains` (domaines des utilisateurs), les invitations par les bots de bridge, situés sur le domaine des bridges dans l'architecture du contrat, seraient rejetées dès ce filtre (scénarios C-03, C-04 et chemin « compte de bridge » d'ARB-E10-06).
- **R-02 — Nécessité de la promotion du bot avant `!am <mxid>`.** Le script envoie `!wa set-pl <bot> 100` puis attend 3 s avant d'inviter (`message:283-286`), avec le commentaire « Not required because the supervisor is now botadmin » ; le commit de référence est intitulé « make arn bot admin in the room (again) not sure it's needed ». Lorsque WhatsApp est désactivé, ARB-E10-01 et ARB-E10-03 suppriment la commande et son délai, sans substitution par Signal. Les sources ne permettent pas d'établir si cette promotion conditionne la réussite de l'invitation ; si l'invitation échoue faute de droits, ARB-E10-04 s'applique (aucun retour utilisateur).

*Résolution (2026-12-30)* : R-01 est tranché au plan architectural par E10-ARCH-02 (comptes humains autorisés par `matrix.allowed_domains` et les règles applicables ; comptes techniques identifiés par leur MXID exact configuré ; aucun domaine de bridge autorisé implicitement) ; son implémentation relève d'E11. R-02 est tranché par E10-ARCH-03 (promotion WhatsApp et délai omis en Signal seul, invitation directe, sans substitution ; permissions Matrix en prérequis d'infrastructure) ; il reste ouvert opérationnellement jusqu'à la réussite du test transversal I-10 (§7.6), requise avant la clôture d'E17 (Q-E10-04). Q-E10-03 précise R-01 : seuls les MXID exacts `networks.whatsapp.bot` et `networks.signal.bot` bénéficient de l'exception au filtre initial de domaine ; `matrix.technical_accounts` n'en bénéficie pas. Détail au §10.9.

Aucune redirection, valeur par défaut, nouvelle règle d'autorisation ou modification de l'interface utilisateur ne doit être introduite sans décision explicite du propriétaire.

La compatibilité effective des commandes avec les versions déployées de Mautrix reste à vérifier avant le Lot 3 (PF-AM-007, RT-AM-055).

### 10.8 Écarts documentaires résiduels

Consignés le 2026-12-29 (CONSOL-07) à l'issue de l'audit des contradictions
documentaires relevées lors de la reprise du 2026-11-06 (identifiants
d'origine C-01 à C-16 du journal de reprise, **distincts des scénarios de
caractérisation C-01 à C-25 du §7.1**). Les contradictions résolues ou
couvertes par une décision ultérieure ne sont pas reprises ici. Ce
registre consigne des constats ; il ne vaut ni décision ni correction. La
correction des documents de `matrix-stack-docs` nécessite l'accord
explicite du propriétaire. Identifiants ECD-01 à ECD-05 et destination de ce
registre ratifiés par le propriétaire le 2026-12-29 (CONSOL-R1-06). ECD-02 à
ECD-05 ont été corrigés documentairement le 2026-12-29 dans le préflight
(CONSOL-R1-03), sans modification des exigences ; le constat d'origine est
conservé ci-dessous pour la traçabilité.

| ID | Origine | Constat | Référence actuelle | Statut |
|---|---|---|---|---|
| ECD-01 | C-03 | Le préflight (PF-AM-011, §9 ; case cochée du §10) et l'étape E15 (« Modifications », « Tests ») décrivent l'envoi d'un message de refus explicite dans un salon chiffré, alors que les instructions du projet interdisent de promettre une notification lisible sans validation technique | E15 « Point ouvert (P4) » ; §10.3 P4 ; §11, condition 3 | **Ouvert** — notification à trancher avant E15 (P4) ; seul le non-traitement des commandes est acquis ; PF-AM-011 non modifié |
| ECD-02 | C-10 | Le préflight (§0, §9) indique PF-AM-001 « toujours ouvert » côté bot, alors que le plan le considère résolu (historique Git présent) | §2.1 ; §10.2 (PF-AM-001 CONFIRMED) | **Corrigé documentairement** le 2026-12-29 : préflight §0 (constat historique conservé, résolution ajoutée) et §9 (PF-AM-001 résolu côté bot, clos) |
| ECD-03 | C-11 | Le préflight (§2) dénombre 4 appels `time.sleep()` ; le plan en relève 7 | §4.1 (L2-AM-012) ; §4.2 (« Infirmés ou corrigés ») | **Corrigé documentairement** le 2026-12-29 : préflight §2, 7 occurrences au commit `8705fa8` (lignes 138, 173, 206, 212, 214, 216, 285) |
| ECD-04 | C-12 | Le préflight (§2, §8) présente `logger.debug(resp)` comme une fuite de token ; le plan établit que cette ligne n'est atteinte qu'avec une réponse d'erreur sans token | §4.1 (L2-AM-018) ; §4.2 | **Corrigé documentairement** le 2026-12-29 : préflight §2 (chemin d'erreur sans token, risque général de la journalisation brute maintenu) et §8 (traitement en E7, vérifications différées en E14) |
| ECD-05 | C-14 | Le préflight (§10, « Avant Lot 2 ») laisse non cochée la case « PF-AM-008, PF-AM-009 planifiés », alors que le plan les planifie (attentes asynchrones, journalisation) | E7, E12 ; §4.1 (L2-AM-012, L2-AM-018) | **Corrigé documentairement** le 2026-12-29 : préflight §10, case cochée pour la seule planification (PF-AM-009 en E7, réalisée ; PF-AM-008 en E12, non commencée) |

### 10.9 Décisions architecturales d'E10 (E10-ARCH-01 à E10-ARCH-06)

Décisions validées par le propriétaire le 2026-12-30, à l'issue de la phase
d'arbitrage architectural préalable à E10 (E10-PREP), et consignées par
E10-PREP-01.2. Elles complètent ARB-E10-01 à ARB-E10-08 (§10.7), qui
restent applicables. Trois niveaux sont distingués : **validation
architecturale** (acquise), **autorisation d'implémentation** (non donnée à
ce jour pour E10) et **qualification opérationnelle** (à réaliser dans les
étapes et tests indiqués).

#### 10.9.1 Registre

| ID | Option | Décision | Étapes |
|---|---|---|---|
| E10-ARCH-01 | A — liste statique d'actions | Le moteur de décision produit une liste statique et ordonnée `list[Action]` ; il reste pur et indépendant de `matrix-nio`. Ni moteur de workflow générique, ni arbre d'actions conditionnelles, ni retour des résultats d'exécution vers le moteur, ni abstraction superflue. Une liste statique ne peut pas représenter seule tous les chemins historiques dépendant du résultat d'une action : les mécanismes d'exécution historiques concernés sont conservés jusqu'à leur remplacement en E12 ; aucune équivalence comportementale complète n'est revendiquée sur la seule base de la liste statique. | E10, E12 |
| E10-ARCH-02 | C — autorisation des comptes techniques | Comptes humains autorisés par `matrix.allowed_domains` et les règles d'autorisation applicables. Comptes techniques autorisés identifiés par leur MXID exact configuré ; aucun domaine de bridge autorisé implicitement. L'autorisation d'inviter ne confère aucun privilège administratif général. Reconnaissance des bots de bridges désactivés explicitement configurés conservée selon ARB-E10-06 ; jamais de commande vers un bridge désactivé. Logique d'autorisation révisée implémentée en E11. Aucune extension des privilèges de `matrix.technical_accounts` sans accord explicite du propriétaire. Résout R-01 au plan architectural ; précisée par Q-E10-03 et E10-DOC-01. | E11 |
| E10-ARCH-03 | A — fonctionnement Signal seul | WhatsApp désactivé : promotion historique du superviseur via WhatsApp omise, ainsi que son délai exclusif ; invitation Matrix directe ; aucune commande de promotion Signal substituée ; aucune gestion dynamique des droits ; permissions Matrix requises : prérequis d'infrastructure. E10 qualifie l'absence de l'opération WhatsApp désactivée et de son délai ; une invitation Matrix réelle réussie sans promotion WhatsApp préalable est démontrée par I-10 (rattachement initial à E15 remplacé par Q-E10-04 : test transversal, requis avant la clôture d'E17). R-02 reste ouvert opérationnellement jusqu'à la réussite de ce test. | E10, I-10 (avant clôture d'E17) |
| E10-ARCH-04 | A, révision 1 — frontières et échecs d'exécution | E10 : moteur de décision métier pur, liste statique ordonnée, comportement historique conservé hors changements validés. E11 : identification des comptes, autorisation, reconnaissance des ghost puppets, extraction du parsing existant des commandes. E12 : exécution des opérations Matrix et des délais, mécanismes de nouvelle tentative existants applicables, arrêt de la séquence après le premier échec définitif d'une action, aucune annulation automatique, aucun cadre générique STOP/CONTINUE, signalement approprié des erreurs et journalisation expurgée. L'arrêt sur erreur est un changement intentionnel d'E12, à ne pas introduire en E10. Amélioration systématique des indications aux utilisateurs : Lot 3. | E10, E11, E12, Lot 3 |
| E10-ARCH-05 | A — qualification proportionnée | Critères E10-CA-01 à E10-CA-10 et exigences de qualification consignés à l'étape E10 (« Critères d'acceptation ») ; aucun objectif numérique de couverture supplémentaire ; exigences de qualification obligatoires existantes conservées sauf remplacement explicite ; aucun critère validé antérieurement supprimé. | E10 |
| E10-ARCH-06 | A — syntaxe canonique stricte | Comportement fonctionnel cible : seules les commandes canoniques valides sont acceptées ; une variante non canonique reconnue n'est jamais exécutée ; elle est rejetée avec un message indiquant la syntaxe attendue ; paramètres absents ou invalides rejetés avec une indication appropriée ; aide pour les commandes inconnues ; la conversation ordinaire n'est pas traitée comme une commande ; aucune correction automatique, aucune correspondance approximative ni moteur de reconnaissance linguistique ; la reconnaissance d'une variante sert exclusivement au diagnostic et à l'indication, par des règles déterministes simples. Calendrier : E10 conserve le comportement historique ; E11 extrait le parsing existant ; E12 applique la politique d'échec validée ; Lot 3 implémente la syntaxe canonique stricte et les indications. | E10, E11, E12, Lot 3 |

#### 10.9.2 Comportement historique conservé et changements intentionnels

| Sujet | Lot 2 jusqu'à l'étape indiquée | Changement intentionnel | Étape du changement |
|---|---|---|---|
| Chemins dépendant du résultat d'une action (C-07, C-09, C-17, C-22) | Mécanismes d'exécution historiques conservés ; liste statique pour les décisions représentables (E10) | Exécution par l'adaptateur ; arrêt au premier échec définitif, sans annulation | E12 (E10-ARCH-01, E10-ARCH-04) |
| Poursuite de la séquence après un échec (C-07, C-09, `legacy_defect`) | Conservée en E10 | Arrêt au premier échec définitif | E12 (E10-ARCH-04) |
| Promotion du bot via WhatsApp avant `!am <mxid>`, Signal seul | — (configuration non historique) | Omise avec son délai ; invitation directe | E10 (ARB-E10-01, ARB-E10-03, E10-ARCH-03) |
| Filtre d'invitation `botusers` (`endswith`) | Conservé jusqu'à E11 (défaut `legacy_defect` L2-AM-008) | Nom de serveur de l'expéditeur dans `allowed_domains`, ou MXID exact `networks.whatsapp.bot` / `networks.signal.bot` renseigné (réseaux désactivés compris) ; `matrix.technical_accounts` sans exception | E11 (E10-ARCH-02, Q-E10-03) |
| Parsing des commandes (`strip()`, correspondances exactes, `!am @?…`, forme `user@domaine`, A-05) | Conservé en E10 ; extrait sans changement de syntaxe en E11, avec les seules corrections de sécurité prévues (L2-AM-009, `parse_mxid`) | Syntaxe canonique stricte, refus explicatif des variantes reconnues, aide pour les commandes inconnues | Lot 3 (E10-ARCH-06) |
| Commande `!am …` inconnue | Ignorée silencieusement après l'échec du motif `!am <mxid>` (C-10) | Aide pour les commandes inconnues | Lot 3 (E10-ARCH-06) |
| Indications données aux utilisateurs après un échec | Messages historiques ; absence de retour en Signal seul acceptée (ARB-E10-04) | Amélioration systématique | Lot 3 (E10-ARCH-04) |

#### 10.9.3 Changements fonctionnels du Lot 3

- Syntaxe canonique stricte des commandes et refus explicatif des variantes
  reconnues, paramètres absents ou invalides signalés, aide pour les
  commandes inconnues, conversation ordinaire non traitée (E10-ARCH-06).
- Amélioration systématique des indications données aux utilisateurs
  (E10-ARCH-04).
- Ces changements ne sont pas implémentés au Lot 2 (S-13). La grammaire
  canonique n'est pas définie par le présent plan : les points non résolus
  sont listés au §10.9.4 et seront arbitrés au Lot 3.

Dispositions remplacées ou précisées par E10-ARCH-06 (pour le comportement
cible du Lot 3 uniquement ; elles restent applicables au Lot 2) :

- A-05 (forme `!am user@domaine` conservée) : son maintien comme forme
  canonique ou son traitement comme variante reconnue, rejetée avec
  indication, est à arbitrer au Lot 3 ;
- tolérances historiques du motif `!am @?[^ ]+[:@]{domaine} *$` (`@`
  facultatif, espaces finaux) et de `msg.strip()` : idem ;
- ignorance silencieuse des commandes `!am` inconnues (C-10) : remplacée par
  une aide au Lot 3.

#### 10.9.4 Questions non résolues

Questions relevées lors de la consolidation du 2026-12-30 (E10-PREP-01.2).
Q-E10-01 à Q-E10-04 sont tranchées le 2026-12-31 (§10.9.5) ; leur énoncé
d'origine est conservé ci-dessous pour la traçabilité.

- **Q-E10-01 — Qualification des scénarios dépendant d'un résultat en
  E10.** *Tranchée (§10.9.5).* E10-ARCH-05 demande la qualification de
  C-01 à C-23 en configuration mixte ; E10-ARCH-01 exclut toute
  revendication d'équivalence complète par la liste statique.
- **Q-E10-02 — Frontière E10/E11 pour l'identification des comptes et le
  parsing.** *Tranchée (§10.9.5).* E10 « Modifications » prévoyait l'usage
  de `technical_accounts` et d'`allowed_domains` à la place des valeurs
  codées en dur, alors qu'E10-ARCH-04 attribue l'identification des
  comptes, l'autorisation et l'extraction du parsing existant à E11.
- **Q-E10-03 — Ensemble des MXID techniques autorisés à inviter.**
  *Tranchée (§10.9.5).* Le contrat runtime (RT-AM-046) désignait comme
  comptes techniques `matrix.technical_accounts` et `networks.*.bot`, sans
  leur attribuer de droit d'invitation.
- **Q-E10-04 — Rattachement du test d'intégration de R-02.** *Tranchée
  (§10.9.5).* E10-ARCH-03 rattachait la démonstration à E15, étape des
  salons chiffrés ; les tests d'intégration relèvent du §7.6 et de S-10.
- **Q-LOT3-01 — Grammaire canonique.** *Ouverte, reportée au Lot 3.* Forme
  canonique de `!am <mxid>` (`@utilisateur:domaine`, `user@domaine`,
  `!am admin @utilisateur:domaine` du cdc §8) ; traitement de la casse, des
  espaces multiples ou finaux ; liste des variantes reconnues ; frontière
  entre commande et conversation ordinaire ; interaction entre le refus
  d'une variante et le décompte des saisies mal formées du cdc §5.2.

#### 10.9.5 Décisions résiduelles (Q-E10-01 à Q-E10-04, E10-DOC-01)

Décisions validées par le propriétaire (option A pour chacune) et
consignées le 2026-12-31 (E10-PREP-01.2-R1). Elles précisent E10-ARCH-01 à
E10-ARCH-06, qui restent validées, sans remettre en cause ARB-E10-01 à
ARB-E10-08. Elles relèvent de la validation architecturale et de la
consolidation documentaire ; elles ne valent ni autorisation
d'implémentation ni qualification opérationnelle.

| ID | Option | Décision | Étapes |
|---|---|---|---|
| Q-E10-01 | A — qualification séparée des décisions et de l'exécution | E10 qualifie la nature des actions produites, leurs paramètres, leur ordre, les parties statiquement représentables des scénarios C-01 à C-23 et la préservation des tests de caractérisation historiques ; les mécanismes d'exécution historiques dépendant d'un résultat sont conservés jusqu'à E12. E12 qualifie les résultats d'exécution, les chemins de succès et d'échec, les nouvelles tentatives applicables, les échecs définitifs et les différences intentionnelles de la politique d'arrêt sur erreur. C-07, C-09, C-17 et C-22 restent obligatoires, leur qualification étant répartie entre E10 et E12 selon les responsabilités des composants. Ni action conditionnelle, ni simulation de résultats d'exécution dans le moteur de décision, ni moteur de workflow générique ; aucune revendication de qualification complète de ces scénarios à la fin d'E10. | E10, E12 |
| Q-E10-02 | A — séparation stricte E10/E11 | E10 conserve les comportements existants d'autorisation, d'identification et de parsing ; le moteur de décision reçoit le contexte nécessaire issu des contrôles historiques. E10 n'introduit ni nouvelle règle d'autorisation par domaine, ni nouvelle règle d'autorisation des comptes techniques, ni nouvelle reconnaissance des ghost puppets, ni nouveau parsing, ni l'implémentation de R-01. E11 porte l'identification des comptes, l'autorisation, l'autorisation par MXID exact des bots Mautrix configurés, la reconnaissance des ghost puppets, l'extraction du parsing existant et l'implémentation de la résolution de R-01. Syntaxe canonique stricte : Lot 3. Aucune abstraction superflue ni interface d'implémentation figée prématurément. | E10, E11 |
| Q-E10-03 | A — exception d'invitation limitée aux bots Mautrix configurés | Seuls les MXID exacts explicitement configurés par `networks.whatsapp.bot` et `networks.signal.bot`, y compris pour un bridge désactivé (ARB-E10-06), bénéficient d'une exception au filtre initial de domaine des invitations. Règle visée : `domaine de l'expéditeur ∈ allowed_domains` **ou** `MXID de l'expéditeur ∈ bots de bridges configurés` (expression de la règle, non signature d'implémentation imposée). Les comptes déclarés uniquement dans `matrix.technical_accounts` n'en bénéficient pas et restent soumis aux règles ordinaires. L'exception n'autorise aucun domaine de bridge, ne confère aucun privilège administratif général, ne contourne pas les contrôles ultérieurs et n'autorise aucune commande vers un bridge désactivé. Aucun paramètre de configuration supplémentaire. Implémentation exclusivement en E11. | E11 |
| Q-E10-04 | A — qualification d'intégration I-10 transversale | I-10 est un test d'intégration transversal obligatoire du Lot 2 : invitation Matrix réelle réussie en configuration Signal seul, sans promotion préalable du superviseur via WhatsApp. Rattachement spécifique à E15 retiré ; E15 conserve son périmètre d'origine (salons chiffrés). I-10 est exécutable dès que le runtime et l'environnement d'intégration sont opérationnels ; sa réussite est requise avant la clôture d'E17. S-10 et P5 couvrent I-1 à I-10. R-02 reste ouvert opérationnellement jusqu'à la réussite d'I-10. E10 conserve son exigence de qualification unitaire de l'absence de la commande de promotion WhatsApp désactivée et de son délai exclusif. Aucune gestion dynamique préventive des permissions. | E10, I-10, E17 |
| E10-DOC-01 | A — consolidation documentaire complète | Modification ciblée autorisée du contrat runtime (dépôt `matrix-stack-docs`) : identification des comptes techniques, exception au filtre initial de domaine des invitations et autorisation administrative, distinctes, conformes à Q-E10-03 ; sans nouveau paramètre, sans modification du schéma, sans autre modification normative, sans modification d'implémentation. Réalisée le 2026-12-31 au contrat §3.1 (« Comptes techniques, invitations et autorisation administrative »), à RT-AM-046 et dans l'en-tête ; `runtime_contract_version` maintenu à `1`, compatible avec RT-AM-069 (aucune modification du schéma) ; commitée par le propriétaire le 2026-12-31 (`fb804ba`). | Contrat runtime |

---

## 11. Verdict final

**GO LOT 2 SOUS CONDITIONS**

Justification :

- À la rédaction, le dépôt réel correspondait exactement à la référence
  auditée (`8705fa8`), avec son historique. Le Lot 2 en est parti : E0 à E9
  sont commitées (`18b98b3` à `c8b14ef`, §2), E10 n'est pas commencée.
- À l'état initial audité, le code était petit (462 lignes, un seul
  fichier, `arn-messager.py`) ; cette description ne reflète pas l'état
  actuel après E0–E9 (package `src/arn_messager/`, tests, outillage). Tous
  les défauts du préflight y étaient confirmés, localisés et traitables
  sans réécriture ni framework.
- Aucun constat ne révèle d'incompatibilité avec le cahier des charges ou le
  contrat runtime. Les écarts sont additifs ou correctifs.
- Les nouveaux constats (rejeu au redémarrage, réécriture de la configuration
  avec le token, préfixes en dur, résolveur DNS en dur, `.gitignore`) élargissent
  le lot sans en changer la nature.
- La divergence avec `upstream/testing` a été tranchée par A-01 (base
  `8705fa8`, sans fusion).

Conditions levées le 2026-11-06 (E0) : A-01 à A-08 validés, codes de sortie
confirmés, orientations P1 à P5 acceptées.

Conditions restantes, dans l'ordre :

1. Avant E1 : disposer d'un environnement de test isolé avec Python 3.10 et
   3.12 (A-06), sur autorisation du propriétaire — levée pour 3.12 (3.14
   testé en parallèle) ; Python 3.10 non testé localement, à couvrir par la
   CI (E17).
2. Avant E6 : harmoniser le contrat runtime (§10.5) et documenter les valeurs
   par défaut de `bot.*` (A-04) — réalisé le 2026-11-15 (§10.5, §10.6) ;
   E6 réalisée depuis (`8cc431b`).
2 bis. Avant E11 : préciser la liste de domaines utilisée pour reconnaître
   les puppets — levée le 2026-11-15 par D-06-C (§10.6).
2 ter. Avant E10 : décider de la gestion des réseaux désactivés — levée le
   2026-12-03 par ARB-E10-01 à ARB-E10-08 (§10.7). Les points résiduels
   R-01 et R-02 (§10.7.9) sont tranchés au plan architectural le 2026-12-30
   (E10-ARCH-02, E10-ARCH-03, §10.9), précisés le 2026-12-31 par Q-E10-03
   et Q-E10-04 ; R-01 reste à implémenter en E11 ; R-02 reste ouvert
   opérationnellement jusqu'à I-10, requis avant la clôture d'E17.
2 quater. Avant E10 : réaliser E9bis (C9bis, validation des préfixes,
   ARB-E10-08) — réalisée et clôturée : C9bis `498de81` (2026-12-29),
   commit documentaire `8f72266`, publication vérifiée par le propriétaire.
2 quinquies. Avant E10 : valider son architecture — réalisé le 2026-12-30
   (E10-ARCH-01 à E10-ARCH-06), complété le 2026-12-31 (Q-E10-01 à
   Q-E10-04, E10-DOC-01, §10.9). L'implémentation d'E10 reste soumise à une
   autorisation explicite du propriétaire.
3. Avant E15 : trancher la notification de refus dans les salons chiffrés
   (P4).
4. Avant la déclaration de fin du lot : disposer d'un Synapse local jetable
   pour les tests I-1 à I-10 (S-10, P5).

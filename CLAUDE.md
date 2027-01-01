# ARN-Messager — instructions du dépôt Python

Ce fichier complète `~/.claude/CLAUDE.md` (méthodologie METH-01 à METH-06) et `../CLAUDE.md` (instructions communes du projet Matrix Stack). Il ne contient que les contraintes propres à ARN-Messager ; les règles de gouvernance, de cycle de travail, de qualification, de rapport et de Git y sont définies et ne sont pas répétées ici.

Lire d'abord `../CLAUDE.md` si présent, puis `docs/PLAN-LOT-2-REFACTORISATION.md` et les trois documents communs cités par ce plan. Si les fichiers parents sont absents (clone autonome), demander les documents nécessaires avant toute décision architecturale.

## Documents transversaux
Le dépôt Git `matrix-stack-docs` (cloné dans `../8-matrix-stack-docs/`) est la source de référence des documents transversaux ; ils ne sont pas dupliqués dans ce dépôt :
- `../8-matrix-stack-docs/cahier-des-charges-arn-messager.md` ;
- `../8-matrix-stack-docs/CONTRACT-ARN-MESSAGER-RUNTIME-ANSIBLE-v3.md` (titre interne v4) ;
- `../8-matrix-stack-docs/PREFLIGHT-CROISE-ARN-MESSAGER-ANSIBLE-v3.md` (titre interne v4).
Toute modification de ces documents se fait dans ce dépôt, avec l'accord explicite du propriétaire.

## Suivi et rapports
- Point de reprise et registre des décisions : `~/Lavallee/Qualification/5-arn-messager/STATUS.md` et `DECISIONS.md`. Ils renvoient au plan, qui reste la source de référence pour l'avancement (§2), les critères des étapes (§6), les arbitrages (§10) et les réserves (E6, §10.2, §10.8).
- Les nouveaux rapports sont conservés dans `~/Lavallee/Qualification/5-arn-messager/`, à partir de la préparation d'E10 (E9B-REPRISE-02).
- Les rapports antérieurs restent dans `../../2-projet-matrix-stack-audits/` (CONSOL-2026-12-29, E9bis) ; ils ne sont ni migrés ni dupliqués.
- Langue : le plan du Lot 2 et les documents existants restent en français ; les nouveaux rapports techniques sont en anglais ; les messages de commit sont en anglais (E9B-REPRISE-03).

## Lot en cours
Branche `lot-2-refactorisation`, base validée `8705fa8`. Ne pas fusionner `upstream/testing` ; ses changements peuvent être étudiés individuellement.

État : E0 à E9bis terminées, commitées et publiées (E9bis : C9bis `498de81`, documentation `8f72266`) ; E10 terminée et clôturée (C10 `3b0c74a`, E10-R1-FINAL-01), publication en attente ; avancement 12/19. Prochaine étape : E11, qui nécessite une préparation et une autorisation explicite d'implémentation du propriétaire. R-01 est résolu au plan architectural (E10-ARCH-02, Q-E10-03), son implémentation relevant d'E11 ; R-02 reste ouvert opérationnellement jusqu'au test d'intégration I-10 (§10.7.9 et §10.9 du plan). Suivre les étapes dans l'ordre du plan, avec validation humaine à chaque étape.

## Arbitrages validés A-01 à A-08
- A-01 : conserver la base `8705fa8`.
- A-02 : conserver et caractériser les commandes historiques pendant le Lot 2.
- A-03 : utiliser `/config/config.yml`.
- A-04 : ajouter une section de configuration `bot.*` optionnelle ; documenter les valeurs par défaut avant implémentation.
- A-05 : conserver la syntaxe `user@domaine` avec parsing strict.
- A-06 : Python >=3.10 ; CI Python 3.10 et 3.12.
- A-07 : supprimer `arn-messager.py` à la fin du Lot 2, une fois le nouveau point d'entrée et les tests validés.
- A-08 : rejeter les clés YAML inconnues ; erreur de configuration explicite (sortie 2).

Les arbitrages ultérieurs (A-09, A-10, D-01 à D-13, ARB-E10-01 à 08, E9bis-D01 à D05) sont consignés au §10 et à la section E9bis du plan, et indexés dans `DECISIONS.md`.

## Frontières du Lot 2
Refactoriser, sécuriser et tester le comportement historique ; ne pas implémenter les codes de revendication, antichambres, migrations PostgreSQL, droits du propriétaire à 50, image Docker, déploiement Ansible ou pilote. Préparer les interfaces nécessaires sans activer de comportement du Lot 3.

Conserver les secrets hors YAML et des logs. Authentification non interactive, réutilisation du token vérifié, réauthentification bornée, gestion du SIGTERM et absence de rejeu d'événements. Dépendances E2EE exclues du Lot 2 ; aucune commande traitée dans un salon chiffré. Ne pas supposer que le bot peut expliquer son refus dans un salon chiffré sans test réel.

Ne pas modifier `arn-messager.py`, les tests `legacy` ni les dépendances sans autorisation.

## Exécution et validation
- Lire les critères exacts de chaque étape E1–E17 dans le plan ; ne pas anticiper une étape ultérieure.
- D'abord tests de caractérisation, puis changements contrôlés ; distinguer comportements historiques et défauts de sécurité à corriger explicitement.
- Commandes de test (plan §7) : `uv run --python 3.12 --extra test --locked pytest -W error`, puis la même commande avec `--python 3.14`. Les scripts qui importent le paquet sans l'installer nécessitent `PYTHONPATH=src`.
- Ne pas déclarer le Lot 2 terminé avant les tests d'intégration sur Synapse jetable prévus au plan.

## Harmonisation documentaire
L'harmonisation du contrat runtime prévue avant E6 (chemin `/config/config.yml`, section `bot.*`, clés inconnues, codes de sortie) a été réalisée le 2026-11-15 (§10.5 et §10.6 du plan). Les modifications des documents communs nécessitent une validation explicite.

## Gouvernance Git du dépôt

La section « Gouvernance Git » de `../CLAUDE.md` s'applique intégralement à ce dépôt. Si ce fichier parent est absent (clone autonome), demander ces règles au propriétaire avant toute opération Git autre qu'une consultation ; en tout état de cause, Claude ne crée jamais de commit.

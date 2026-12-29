# ARN-Messager — instructions du dépôt Python

Lire d'abord `../CLAUDE.md` si présent, puis `docs/PLAN-LOT-2-REFACTORISATION.md` et les trois documents communs cités par ce plan. Si les fichiers parents sont absents (clone autonome), demander les documents nécessaires avant toute décision architecturale.

## Documents transversaux
Le dépôt Git `matrix-stack-docs` (cloné dans `../8-matrix-stack-docs/`) est la source de référence des documents transversaux ; ils ne sont pas dupliqués dans ce dépôt :
- `../8-matrix-stack-docs/cahier-des-charges-arn-messager.md` ;
- `../8-matrix-stack-docs/CONTRACT-ARN-MESSAGER-RUNTIME-ANSIBLE-v3.md` (titre interne v4) ;
- `../8-matrix-stack-docs/PREFLIGHT-CROISE-ARN-MESSAGER-ANSIBLE-v3.md` (titre interne v4).
Toute modification de ces documents se fait dans ce dépôt, avec l'accord explicite du propriétaire.

## Lot en cours
Branche `lot-2-refactorisation`, base validée `8705fa8`. Ne pas fusionner `upstream/testing` ; ses changements peuvent être étudiés individuellement.

État : E0 à E9 terminées et commitées ; E9bis préparée mais non démarrée ; E10 non démarrée. E9bis est obligatoire avant E10. Les points résiduels R-01 et R-02 (§10.7.9 du plan) restent ouverts et doivent être arbitrés avant l'implémentation des chemins concernés. Suivre les étapes dans l'ordre du plan, avec validation humaine à chaque étape. Le plan `docs/PLAN-LOT-2-REFACTORISATION.md` est la source de référence pour l'état d'avancement détaillé (§2) et les arbitrages (§10).

## Arbitrages validés A-01 à A-08
- A-01 : conserver la base `8705fa8`.
- A-02 : conserver et caractériser les commandes historiques pendant le Lot 2.
- A-03 : utiliser `/config/config.yml`.
- A-04 : ajouter une section de configuration `bot.*` optionnelle ; documenter les valeurs par défaut avant implémentation.
- A-05 : conserver la syntaxe `user@domaine` avec parsing strict.
- A-06 : Python >=3.10 ; CI Python 3.10 et 3.12.
- A-07 : supprimer `arn-messager.py` à la fin du Lot 2, une fois le nouveau point d'entrée et les tests validés.
- A-08 : rejeter les clés YAML inconnues ; erreur de configuration explicite (sortie 2).

## Frontières du Lot 2
Refactoriser, sécuriser et tester le comportement historique ; ne pas implémenter les codes de revendication, antichambres, migrations PostgreSQL, droits du propriétaire à 50, image Docker, déploiement Ansible ou pilote. Préparer les interfaces nécessaires sans activer de comportement du Lot 3.

Conserver les secrets hors YAML et des logs. Authentification non interactive, réutilisation du token vérifié, réauthentification bornée, gestion du SIGTERM et absence de rejeu d'événements. Dépendances E2EE exclues du Lot 2 ; aucune commande traitée dans un salon chiffré. Ne pas supposer que le bot peut expliquer son refus dans un salon chiffré sans test réel.

## Exécution et validation
- Lire les critères exacts de chaque étape E1–E17 dans le plan ; ne pas anticiper une étape ultérieure.
- D'abord tests de caractérisation, puis changements contrôlés ; distinguer comportements historiques et défauts de sécurité à corriger explicitement.
- Exécuter les tests prévus, conserver les résultats et indiquer les tests non exécutés.
- Ne pas déclarer le Lot 2 terminé avant les tests d'intégration sur Synapse jetable prévus au plan.

## Harmonisation documentaire
L'harmonisation du contrat runtime prévue avant E6 (chemin `/config/config.yml`, section `bot.*`, clés inconnues, codes de sortie) a été réalisée le 2026-11-15 (§10.5 et §10.6 du plan). Les modifications des documents communs nécessitent une validation explicite.

## Gouvernance Git du dépôt

La section « Gouvernance Git » de `../CLAUDE.md` s'applique intégralement à ce dépôt. Si ce fichier parent est absent (clone autonome), demander ces règles au propriétaire avant toute opération Git autre qu'une consultation ; en tout état de cause, Claude ne crée jamais de commit.

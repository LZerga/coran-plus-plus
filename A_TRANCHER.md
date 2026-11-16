# A_TRANCHER.md — Étude des المتشابهات : ce qui attend votre décision

Le seul fichier à lire pour cette étude. Répondez dans la conversation ; Claude Code reporte la
réponse dans `JOURNAL.md` et retire la question. Mis à jour le 2026-11-16.

## À trancher (2)

| N° | Question | Défaut appliqué en attendant |
|---|---|---|
| M-11 / M-13 | Critère d'entrée d'une paire. Proposition issue de la mesure M-13 : les mots communs quelle que soit leur place (sans واو, pesés par la rareté, seuil donné par le hasard), puis notés sans rejet : groupés ou dispersés, ordre, part des mots identiques, nombre de zones. D'accord ? | critère actuel (60 % + inclusion + filtre de 6 cases) |
| M-08 | Un groupe trop étendu (jusqu'à 80 textes reliés de proche en proche) : découpé en noyaux, ou lu comme un réseau de variations (axes, carrés ; mesure M-10) ? | noyaux autour du texte qui a le plus de voisins |

## Décidé, reste à coder
- **M-11** : compter les changements par zones « milieu » (après le choix du critère d'admission).
- **M-12** : marquer les liens « la grammaire décide », comptes avec et sans (lot 3).

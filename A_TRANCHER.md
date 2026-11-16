# A_TRANCHER.md — Étude des المتشابهات : ce qui attend votre décision

Le seul fichier à lire pour cette étude. Répondez dans la conversation ; Claude Code reporte la
réponse dans `JOURNAL.md` et retire la question. Mis à jour le 2026-11-16.

## À trancher (2)

| N° | Question | Défaut appliqué en attendant |
|---|---|---|
| M-11 / M-14 | Critère d'entrée d'une paire. Proposition issue des mesures M-13 et M-14 : 4 mots communs ou plus, quelle que soit leur place ; les حروف et les mots fréquents (présents dans 2 % des textes ou plus, dont ٱللَّه) ne comptent que pris dans une structure commune (hasard 1,3 %, 18 232 paires). Puis notés sans rejet : groupés ou dispersés, ordre, part des mots identiques, nombre de zones. D'accord ? Faut-il mesurer un seuil de 3 pour les textes courts ? | critère actuel (60 % + inclusion + filtre de 6 cases) |
| M-08 | Un groupe trop étendu (jusqu'à 80 textes reliés de proche en proche) : découpé en noyaux, ou lu comme un réseau de variations (axes, carrés ; mesure M-10) ? | noyaux autour du texte qui a le plus de voisins |

## Décidé, reste à coder
- **M-11** : compter les changements par zones « milieu » (après le choix du critère d'admission).
- **M-12** : marquer les liens « la grammaire décide », comptes avec et sans (lot 3).

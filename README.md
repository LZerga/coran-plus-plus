# Étude des المتشابهات dans tout le Coran

On recense, dans tout le Coran, les segments presque identiques : ceux qui ne diffèrent que
par une ou deux opérations (ajout, remplacement, inversion). On les range selon les
opérations O1 à O5 du document, on les réunit en groupes, et on en tire un **catalogue des
règles de variation** : quel élément varie, dans quel cadre, et lequel ne varie jamais. On
compare enfin ce catalogue avec ce que la tradition a relevé (الإسكافي، الكرماني، ابن الزبير).

Cette étude est indépendante du projet initial (`../src/`) et de la reconstruction v2
(`../v2/`) : elle a son dossier, sa branche git (`mutashabihat`), son code, son journal et
ses pages. Elle partage avec eux les données brutes (`../data/raw/`, en lecture seule) et les
règles du projet.

## Fichiers
| Fichier | Rôle |
|---|---|
| `A_TRANCHER.md` | ce qui attend votre décision, pour cette étude seulement |
| `JOURNAL.md` | décisions et questions de l'étude (M-01, M-02…) |
| `CLAUDE.md` | consignes de travail pour Claude Code dans ce dossier |
| `etude/` | le code (socle copié de la v2, commit b3b6884) |
| `tests/` | les tests |
| `sorties/` | les pages et graphiques produits (non versionnés) |

## Avancement
| Lot | Contenu | État |
|---|---|---|
| 0 | Mise en place : dossier, branche, socle, contrôle (2 079 paires) | fait |
| 1 | Recensement selon M-01 à M-04 et M-07 (niveaux A/B/C, un texte par sourate, verset, inclusions) | fait |
| 1 bis | Porte (union des portes 1, 2 et 3), fiche de chaque paire, vues « variation », « formule » et « à vérifier », hasard par case (M-13 à M-20) | fait |
| 2 | Groupes, noyaux, matrices, gabarits (A + B et A seul) ; cadres cherchés dans tout le Coran — sur l'ancien recensement, caduc | fait |
| 2 bis | Groupes, cadres et réseau (flèches, axes, carrés) sur la vue « variation » ; noyaux pour l'affichage seulement (M-08, M-18) | fait |
| 3 | Règles : points de choix, liberté, liens cherchés sur une moitié des sourates et confirmés sur l'autre (M-21 à M-23) | fait (M-23 à M-25, marques « la grammaire décide » comprises) |
| 4 | Cadres courts (niveau C) dans tout le Coran : répétition contre le hasard, points de choix, liens (M-26) | fait |
| 5 | Catalogue, changements liés et indépendants, invariants (M-28) ; tradition et validation humaine selon l'auteur | fait (sans la tradition) |
| 7 | Surgénération et prédiction à l'aveugle : règles apprises sur A, vérifiées sur B (M-29) | fait |
| 6 | Classes de substitution : chaque remplacement compté une fois par paire de textes, confirmé sur l'autre moitié (M-30 bis) | fait |
| — | Typologie, أجزاء, cadres « x … y », arbres (M-33 à M-41) ; A6 (M-56) ; la typologie par la forme (M-57, M-58) ; le tableau général et les vues proposées (M-59) | fait ; vues à décider |
| — | Couverture, pourcentages sur le Coran entier, échelle des portes (bases, racines), porte courte (M-42 à M-46) | fait |
| — | Validations à l'aveugle : vues de la porte (M-31), nouvelles portes (M-47), seuil de 3 mots (M-48 bis), vue « à vérifier » par sous-type (M-50) | fait |
| — | La formule : un seul sens, page « Formules » ; vue « partage » scindée (M-48) | fait |
| — | Pages lisibles : navigation par étages, accueil en carte, archives (M-51) | fait |
| — | Deux logiques : أجزاء et ensembles des صيغ, deux moteurs, une fiche commune (M-49) ; ensembles des صيغ par racine (M-52), cases et ensembles (M-53) | en cours |

## Voir les pages
Double-clic sur `ouvrir_pages.bat` : les pages s'ouvrent dans le navigateur, sans recalcul, à partir de l'accueil
(la carte des étages). La petite fenêtre « serveur » enregistre les réponses aux validations à l'aveugle.

## Recalculer
Double-clic sur `lancer.bat` (environ 20 minutes), ou :
```bash
../.venv/Scripts/python.exe -m etude --ouvrir
```

## Lancer les tests
```bash
../.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests
```

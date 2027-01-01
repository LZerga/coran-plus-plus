# Étude des المتشابهات dans tout le Coran

On recense, dans tout le Coran, les paires de textes presque identiques (segments ou versets), et on les décrit sans
rien interpréter. L'étude se lit en deux niveaux (JOURNAL M-73, M-91) :

1. **Décrire** (arrêtée en M-95) : un objet à la fois, avec les seules notions du document (forme, racine), sans classe
   ni seuil.
   - **Le matériau** : le texte et son annotation, la forme des mots, les découpages, les textes et leurs répétitions,
     la porte qui trouve les paires, la couverture.
   - **Les paires** : un registre complet, sourate par sourate, dans l'ordre du texte. Chaque texte est à sa place, avec
     toutes ses paires. Chaque paire est en couleur : ce qui est commun (mots identiques en suite, mot seul partagé, même
     base ou même racine), ce qui diffère ; avec ses marques (la واو seule, la place non unique, l'ordre inverse,
     « à vérifier (A3) »).
   - **Les racines** : chaque racine et l'ensemble de ses صيغ.
2. **Analyser** : ranger et regrouper les paires (la typologie, les vues, les parties communes, les formules, les
   أجزاء, les squelettes, les familles, les règles, les cases). Rien n'y est comparé au hasard (M-96).

Vos jugements à l'aveugle (les validations) contrôlent l'une et l'autre.

Cette étude est indépendante du projet initial (`../src/`) et de la reconstruction v2 (`../v2/`). Elle a son dossier, sa
branche git (`mutashabihat`), son code, son journal et ses pages. Elle partage avec eux les données brutes
(`../data/raw/`, en lecture seule) et les règles du projet.

## Fichiers
| Fichier | Rôle |
|---|---|
| `A_TRANCHER.md` | ce qui attend votre décision, pour cette étude seulement |
| `JOURNAL.md` | décisions, protocoles et constats de l'étude (M-01, M-02…) |
| `CLAUDE.md` | consignes de travail pour Claude Code dans ce dossier |
| `etude/` | le code (socle copié de la v2, commit b3b6884) |
| `tests/` | les tests |
| `sorties/` | les pages, les tables (`sorties/tables/`) et les graphiques produits (non versionnés) |

## Voir les pages
Double-clic sur `ouvrir_pages.bat` : les pages s'ouvrent dans le navigateur, sans recalcul, depuis l'accueil (la carte
des étages). La petite fenêtre « serveur » enregistre les réponses aux validations à l'aveugle. Chaque page dit en bas
d'où viennent ses chiffres (le texte, l'annotation, la forme, la version du code, la date).

## Recalculer
Le calcul entier tient en une seule commande (M-95), environ 45 minutes. Il refuse de partir si le code n'est pas
enregistré dans git, et il note chaque étape dans `sorties/tables/calcul_entier.json`. Double-clic sur `lancer.bat`, ou :
```bash
../.venv/Scripts/python.exe -m etude.tout --ouvrir
```

## Lancer les tests
```bash
../.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests
```

## À la fin de chaque lot
`../.venv/Scripts/python.exe -m etude.envoi` recopie les réponses de l'auteur dans `reponses/` et dit ce qui manque sur GitHub (M-150).

## Historique
Les lots 0 à 7 (recensement, porte, familles, règles, catalogue, surgénération, classes) et tout ce qui a suivi (la
typologie par la forme, les formules, les parties communes, les ensembles des صيغ, les validations) sont décrits pas à
pas dans `JOURNAL.md`.

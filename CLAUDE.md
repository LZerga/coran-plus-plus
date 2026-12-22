# CLAUDE.md — Étude des المتشابهات

Lis ce fichier, puis `README.md`, `A_TRANCHER.md` et `JOURNAL.md` avant toute action.

## Indépendance
- Cette étude est séparée du projet initial (`../src/`) et de la reconstruction v2 (`../v2/`).
  Depuis ce dossier, on ne modifie ni `../src/`, ni `../v2/`, ni les fichiers de pilotage du
  projet (`../QUESTIONS.md`, `../A_TRANCHER.md`, `../DECISIONS.md`, `../SPEC.md`,
  `../CHANGELOG.md`), sauf demande explicite de l'auteur.
- Le dossier est un worktree git sur la branche orpheline `mutashabihat`. Les commits se font
  ici, sur cette branche seulement.
- Les décisions et questions vont dans `JOURNAL.md` (M-01, M-02…) ; ce qui attend l'auteur va
  aussi dans `A_TRANCHER.md` (le tenir à jour : ajouter la question, la retirer une fois
  tranchée, changer la date).

## Règles du projet, qui valent ici
Celles de `../CLAUDE.md`, en particulier :
1. le texte coranique n'est jamais modifié ; `../data/raw/` est en lecture seule ;
2. aucune donnée inventée ; source introuvable ou licence peu claire → on s'arrête et on demande ;
3. la forme est prise telle qu'écrite (seule la واو collée est mise à part, D-02) ;
4. seulement les notions du document (forme, racine, lettre, pronom) ; toute nouvelle notion
   est d'abord validée par l'auteur ;
5. pas d'interprétation : le programme décrit, il ne dit jamais ce qu'un mot signifie ;
6. toute sortie est traçable (sourate:verset:mot, découpage, version du code) ;
7. aucun résultat n'est présenté comme significatif : on décrit et on compte, par la seule logique interne du
   Coran ; aucune comparaison au hasard (M-96, décision de l'auteur) ; on ne sort pas du Coran ;
8. documentation et messages en français, code en anglais ou en français, termes arabes en
   graphie arabe.

## Façon de travailler
- Avancer lot par lot (`README.md`) ; un lot se termine par des tests verts,
  un résumé et la liste de ce qui reste incertain, puis l'avis de l'auteur.
- Pas de graphiques en colonnes (« bâtiments ») dans les pages (M-118, M-119, décision de l'auteur) ; les autres dessins
  (cartes, courbes, points, barres couchées) sont permis ; l'arabe est affiché dans des pages HTML, où le navigateur le met en forme.
- Environnement : `../.venv` (projet). Tests : `../.venv/Scripts/python.exe -m pytest -q tests`.

# A_TRANCHER.md — Étude des المتشابهات : ce qui attend votre décision

Le seul fichier à lire pour cette étude. Répondez dans la conversation ; Claude Code reporte la
réponse dans `JOURNAL.md` et retire la question. Mis à jour le 2026-11-30.

## À trancher (1)

| N° | Question | Défaut appliqué en attendant |
|---|---|---|
| M-55 (M-33) | **À discuter** : la page `typologie_exemples.html` (chaque type avec 3 paires). Les noms et frontières des types vous conviennent-ils ? Faut-il en fusionner ou en séparer ? La frontière entre C (construction partagée) et D (partage faible) par le cadre ancré vous paraît-elle juste ? | classement actuel |

## Décidé, reste à coder
- **M-56 fait (2026-11-30)** : « A6 l'ouverture change » est un type à part (206 paires ; A1 garde 274 paires, changées au milieu).
- **Tranché le 2026-11-30, appliqué** : M-50 (A4, A5 dans « variation », A3 reste « à vérifier » ; la porte 3 construit les familles : pas de problème réel, le grand groupe est coupé en 261 noyaux) ; M-48 (la واو seule en fin de formule est coupée) ; M-30 (2) (pas d'étiquettes) ; M-39 / M-41 (fondus dans M-49) ; M-52 (une صيغة écrite autrement est une autre صيغة ; cas signalés sur la page).
- **M-54 fait (2026-11-30)** : les remplissages de plusieurs mots lus par toutes leurs racines (page `cases.html`) : 20,5 % des couples de remplissages d'une case partagent une racine, contre 1,7 % au hasard.
- **M-40 bis tranché (2026-11-29)** : la surgénération reste comme elle est (moitiés de sourates).
- **M-50 fait (2026-11-28)** : la vue « à vérifier » jugée par sous-type, à l'aveugle (témoins 10 sur 10). « oui » parmi les réponses tranchées : A4 plusieurs changements 17 sur 19, A5 un mot déplacé 15 sur 16, A3 ajout ou retrait 5 sur 7 (13 incertains). Les trois passent dans la vue « variation » (règle fixée d'avance : 2 sur 3), la fiche garde la marque « porte 3 » ; par défaut, elles ne construisent pas les familles (question ci-dessus). Page `validation_m50_resultats.html`.
- **Remaniements en attente (2026-11-24)**, à traiter dans l'ordre que vous choisirez : (1) la formule : faite (M-48, M-48 bis) ; (2) unifier cadres et أجزاء (une seule liste, l'arbre du dégradé) ; (3) l'analyse propre au جزء (avant, après, place, clôture : la méthode de lecture M-41) ; (4) les cadres C passés par les règles ; (5) « à vérifier » : fait (M-50) ; (6) la typologie M-33 ; (7) la présentation des pages (matrices, navigation par étages).
- **M-53 fait (2026-11-30), deuxième pas de M-49** : page `cases.html` : 4 035 cases de cadres et 4 404 cases autour des formules, chacune lue par les ensembles (racines, صيغ) où elle puise. Deux remplissages différents d'une case sont de même racine dans 27 % des couples (cadres) et 12 % (formules), contre 0,7 % au hasard. Suite possible : lire les remplissages de plusieurs mots.
- **M-52 fait (2026-11-29), premier pas de M-49** : page `ensembles.html` : l'ensemble des صيغ de chaque racine (1 651 racines, 7 685 صيغ) ; dans les متشابهات, même صيغة 34 % des substitutions de même racine, contre 21 % attendus. Suite : la page « cases ».
- **M-49 décidé (2026-11-28), reste à coder** : deux logiques, deux moteurs séparés sur une même base (formes, racines, références), une fiche commune : la partie fixe (formule, جزء, cadre), puis chaque case avec l'ensemble des صيغ où elle puise. Départ proposé : les ensembles des صيغ de chaque racine sur tout le Coran.
- **M-48 bis fait (2026-11-28)** : le seuil de 3 mots est confirmé à l'aveugle (bloc de 3 mots ou plus : 15 oui sur 16 ; bloc plus court : 7 sur 16). La vue « partage » est scindée en « formule partagée » et « partage faible ». Page `validation_m48_resultats.html`.
- **M-48 fait (2026-11-28)** : la formule a un seul sens (M-43) : une suite fixe de mots identiques qui revient, d'au moins 3 mots (5 556), ou de 2 mots dont un non surveillé (formule courte, 4 170). Page `formules_souple.html` (une fiche par formule : place, fin de verset, avant, après, dégradé, versets). La vue « formule » s'appelle « partage ».
- **M-47 fait (2026-11-28)** : validation à l'aveugle des nouvelles portes. « oui » parmi les réponses tranchées : bases 15 sur 16, racines 13 sur 16, courte 19 sur 19 ; témoins : variation 9 sur 9, partage faible 3 sur 8. Les trois portes restent dans la vue « variation » (règle fixée d'avance : 2 sur 3). Page `sorties/validation_m47_resultats.html`.
- **M-46 fait (2026-11-27)** : l'échelle des portes (formes → bases → racines), M-03 assouplie (porte « courte »), la composition de chaque paire ; table `tachabuh_souple.csv` des couples de formes (matière pour l'étude des صيغ).
- **M-44 fait (2026-11-24)** : les règles et le catalogue se lisent en pourcentages (plus de « toujours », « parfois ») ; colonne « b dans tout le Coran ».
- **M-42 fait (2026-11-24)** : couverture (74 % des cases des segments souples sont en paire, 22 % dans rien) ; références cliquables vers le texte du verset.
- **M-41 fait (2026-11-24)** : essai de lecture de trois arbres (clôture `عَلِيم`, `و عَمِلُوا ٱلصَّٰلِحَٰت`, `مُوسَى`).
- **M-40 fait (2026-11-24)** : règles, catalogue et classes en تكرارات sur le Coran entier ; le hasard n'est plus qu'une marque.
- **Validation humaine (M-31)** : faite le 2026-11-20 (résultats au journal, page `sorties/validation_resultats.html`).
- **Lots 1 bis à 5 faits** (M-16 à M-28), étape 7 faite (surgénération, M-29). Pas de tradition (décision du 2026-11-20). Étape 6 faite (classes de substitution, M-30 bis). Restent, selon vos réponses : la comparaison des classes avec les étiquettes, la validation humaine. Le hasard reste un garde-fou, jamais un filtre (M-22).
- **Lot 3** : carrés comparés au hasard à l'échelle d'un cadre ; seuils fixés sur une moitié des sourates, confirmés sur l'autre, la liste des mots surveillés calculée sur cette moitié (M-19) ; versets : hasard plus élevé toléré à la porte (M-18) ; sur les pages, la marque « par suites surveillées » dit par où la paire est entrée, pas qu'elle est moins intéressante (M-19).

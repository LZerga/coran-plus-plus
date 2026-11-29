# A_TRANCHER.md — Étude des المتشابهات : ce qui attend votre décision

Le seul fichier à lire pour cette étude. Répondez dans la conversation ; Claude Code reporte la
réponse dans `JOURNAL.md` et retire la question. Mis à jour le 2026-11-29.

## À trancher (7)

| N° | Question | Défaut appliqué en attendant |
|---|---|---|
| M-50 (familles) | Les 2 786 paires de la porte 3 passées dans « variation » doivent-elles aussi construire les familles ? Au premier calcul, elles collaient les familles : le plus grand groupe passait de 807 à 1 727 textes ; et le hasard produit 20 % de la vue « variation » au lieu de 2 %. | dans la vue « variation », mais hors des familles (comme les ponts « bases » et « racines », M-46) |
| M-50 (A3) | Les paires « ajout ou retrait » de la vue « à vérifier » (120) passent la règle (5 oui sur 7 réponses tranchées), mais vous avez répondu « incertain » 13 fois sur 20. Les garder dans « variation », comme la règle le dit, ou les remettre « à vérifier » (et les reprendre par la lecture par cases et ensembles, M-49) ? | la règle : dans « variation », marquées « porte 3 » |
| M-52 | La base coupe parfois une même صيغة en deux : la ة devient ت devant un pronom (`ءَالِهَة` / `ءَالِهَتنَا`, au moins 89 صيغ) et `لِلَّه` est séparé de `ٱللَّه`. Unifier ces cas dans la base ? Cela change aussi la porte « bases » (M-46) et demande un nouveau calcul. | inchangé (signalé sur la page `ensembles.html`) |
| M-48 | Formules et واو : 591 formules finissent par la واو seule (ex. `ٱلَّذِين ءَامَنُوا و`), 1 458 commencent par elle (effet de D-02). Couper une formule avant sa واو finale ? | gardées telles quelles |
| M-39 / M-41 | Arbres : après l'essai de lecture de trois arbres (page `lecture_arbres_souple.html`), en faire la colonne vertébrale du moteur (un arbre construit à la demande, lu avec la méthode en 9 étapes, plus la jointure et la lecture par lettre) ? Votre jugement : la lecture vous a-t-elle appris quelque chose ? | pages exploratoires seulement |
| M-33 | Typologie des متشابهات (journal M-33) : corriger la liste proposée (8 types de structure, 5 natures de changement), puis ranger des paires par type sur une page, à l'aveugle ? | rien |
| M-30 (2) | Comparer les classes de substitution (faites à partir du texte seul) avec les étiquettes du corpus (nom, verbe, adjectif…), comme une information à côté, sans les faire entrer dans l'analyse (règle 4) ? | non |

## Décidé, reste à coder
- **M-40 bis tranché (2026-11-29)** : la surgénération reste comme elle est (moitiés de sourates).
- **M-50 fait (2026-11-28)** : la vue « à vérifier » jugée par sous-type, à l'aveugle (témoins 10 sur 10). « oui » parmi les réponses tranchées : A4 plusieurs changements 17 sur 19, A5 un mot déplacé 15 sur 16, A3 ajout ou retrait 5 sur 7 (13 incertains). Les trois passent dans la vue « variation » (règle fixée d'avance : 2 sur 3), la fiche garde la marque « porte 3 » ; par défaut, elles ne construisent pas les familles (question ci-dessus). Page `validation_m50_resultats.html`.
- **Remaniements en attente (2026-11-24)**, à traiter dans l'ordre que vous choisirez : (1) la formule : faite (M-48, M-48 bis) ; (2) unifier cadres et أجزاء (une seule liste, l'arbre du dégradé) ; (3) l'analyse propre au جزء (avant, après, place, clôture : la méthode de lecture M-41) ; (4) les cadres C passés par les règles ; (5) « à vérifier » : fait (M-50) ; (6) la typologie M-33 ; (7) la présentation des pages (matrices, navigation par étages).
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

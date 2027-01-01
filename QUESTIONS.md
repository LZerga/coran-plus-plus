# QUESTIONS.md — Journal des questions (index)

Règle (CLAUDE.md) : en cas de doute sur la méthode, on ne tranche pas seul. La question
est notée ici et le programme applique le paramètre par défaut, réglable dans `config.yaml`.

**Trois fichiers, trois usages :**
- `A_TRANCHER.md` : la seule liste à lire pour l'auteur, qui donne ce qui attend sa décision.
- Ce fichier : une ligne par question, avec son état, et le détail des seules questions actives.
- `docs/archives/QUESTIONS_archive.md` : le journal complet de Q1 à Q66, copié mot pour mot le
  2026-11-13 (mesures, tableaux, références). Rien n'y est supprimé.

Quand une question active est réglée, son détail passe dans l'archive et seule sa ligne reste
dans l'index.

États : **ouverte** (attend l'auteur) · **à coder** (décidée, pas encore dans le code) ·
**reportée** (par l'auteur) · **réglée** (décision de l'auteur) · **appliquée** (défaut en
place, jamais contesté) · **faite** (étude réalisée) · **close** (plus d'objet).

---

## Index

| N° | Sujet | État | Où |
|---|---|---|---|
| Q1 | Définition du segment | réglée : découpage souple, extraits pris par références | D-01 |
| Q2 | Forme de référence | réglée : mot écrit, seule la واو collée à part | D-02 |
| Q3 | Échelle d'équivalence 0 à 3 | close : remplacée par E0–E4 | D-06, SPEC §2.2 |
| Q4 | Cas non tranchés de la comparaison | close : remplacé par SPEC §2.3 | Q23 |
| Q5 | Forme seule / comparaison entre formes | renvoyée à D-13 | D-13 (ouverte) |
| Q6 | Lectures : sources et format | reportée | D-12, Q47 |
| Q7 | Homographes sans voyelles | réglée : le الشكل intérieur les sépare | D-03, D-04 |
| Q8 | Cas de test en orthographe courante | appliquée : cas stockés par références | Q24 |
| Q9 | MASAQ sans racines | appliquée : contrôle des clitiques seulement ; suite en Q46 | Q46 |
| Q10 | Contrôle aléatoire | appliquée : permutation, corpus et sourate, BH | — |
| Q11 | Identifiants de mots entre sources | appliquée : positions Tanzil 1.1 ; basmala = verset 0, exclue | — |
| Q12 | Assimilations dans la vocalisation | réglée | Q21 |
| Q13 | Mots à deux radicaux | réglée : plus de lemme, un mot sous chacune de ses racines | règle 4 |
| Q14 | Ce qui compte comme clitique | réglée : rien n'est retiré | D-02 |
| Q15 | « قوم environ 150 fois » | réglée : قوم et ٱلقوم sont deux formes (2026-11-08) | D-02 |
| Q16 | Marques ∴ ∴ et sakt | réglée : ne ferment pas de segment | D-01 |
| Q17 | Blocs A et B de la fiche | close : nouvelle fiche en trois couches | — |
| Q18 | Interface web | appliquée : FastAPI, une page, en arabe | — |
| Q19 | Résumé par l'IA | close : code retiré le 2026-10-16 | — |
| Q20 | Quelle واو est mise à part | réglée : les six sortes, en tête de mot | D-02 |
| Q21 | Signes d'assimilation, alif suscrit | réglée : hors de la forme | D-03 |
| Q22 | « Même base » sans lemme | appliquée : radical du corpus sans sa dernière voyelle | — |
| Q23 | Pivot dans les cas 4 et 5 | réglée : seuil des familles | D-08 |
| Q24 | Citations approximatives du document | appliquée : stockées par références | — |
| Q25 | Gabarit attendu et découpage | appliquée : colonnes en plus listées | — |
| Q26 | باب et وزن au niveau 0 | appliquée : lu sur le الشكل, sinon « غير محدد » | — |
| Q27 | Ce qui compte comme voyelle finale | réglée, corrigée en v2 (تَ / تُ / كَ / كِ gardés) | D-04 |
| Q28 | Types de noms absents du corpus | à faire : attend l'extraction des dictionnaires | — |
| Q29 | Règles de l'alignement | appliquée (fixées par Claude Code) | — |
| Q30 | Règles de la matrice | appliquée ; v2 : cinq comportements de colonne | D-09 |
| Q31 | Formule et covariation | réglée (2026-10-19) | — |
| Q32 | Recherche en orthographe courante | appliquée : aide de saisie seulement | — |
| Q33 | Dictionnaires sans voyelles | **ouverte** | A_TRANCHER |
| Q34 | Version « primaire » d'OpenITI | appliquée | — |
| Q35 | Écriture des racines faibles | à faire : table de correspondance, rien n'est forcé | — |
| Q36 | Une seule famille pour toute la racine | réglée : حروف exclues des liens | D-08 |
| Q37 | Contraintes entre colonnes | appliquée | — |
| Q38 | قلب annoté au féminin | réglée : genre retiré du niveau 0 | D-21 |
| Q39 | Associations sur 2 segments | réglée : minimum 3 | D-10 |
| Q40 | Contrôle des cadres par Poisson | appliquée | — |
| Q41 | Synthèse du rapport | **à coder** : plus de plafond | détail ci-dessous |
| Q42 | Voyelle du pronom collé en ه | réglée : une seule forme (2026-11-08) | D-04 |
| Q43 | يقدر : 9 + 2 + 1 | close : retrouvé en v2 | — |
| Q44 | Langue ou Coran | close : « on ne sort pas du Coran » | — |
| Q45 | Confrontation avec la tradition | faite (rapport v2, §12) | — |
| Q46 | Racines divergentes (29 cas) | **reportée** : cas par cas | détail ci-dessous |
| Q47 | Écarts entre riwāyāt | **reportée** | détail ci-dessous |
| Q48 | Variations à fenêtre libre | faite (rapport v2, §13) | — |
| Q49 | Récits parallèles, rime | faite, validée (2026-11-03) | — |
| Q50 | Lois d'ordre et exclusions | faite (rapport v2, §15) | — |
| Q51 | Transformation comme opérateur | faite (rapport v2, §16) | — |
| Q52 | Ce qui décide la clôture | faite (rapport v2, §17) | — |
| Q53 | Identité formelle et narrative | faite, validée ; lien rejeté | Q59 |
| Q54 | Comparaison hors Coran | close : retirée à la demande de l'auteur | Q44 |
| Q55 | La pause comme frontière | faite (rapport v2, §19) | — |
| Q56 | Force des signes de pause | faite : pas d'échelle | D-01 |
| Q57 | Formule et rime | faite ; défaut corrigé | — |
| Q58 | Obligations et interdits de formes | faite (rapport v2, §20) | — |
| Q59 | Erreurs de lecture de l'annotation | corrigée (2026-11-03) | — |
| Q60 | Validations du 2026-11-03 | enregistrées | — |
| Q61 | Décisions reportées le 2026-11-08 | enregistrées | DECISIONS |
| Q62 | Réponses de l'auteur du 2026-11-08 | enregistrées | DECISIONS |
| Q63 | Cadre de l'étude des المتشابهات | déplacée : étude indépendante | `mutashabihat/JOURNAL.md`, M-01 |
| Q64 | E3 compte pour une opération | déplacée : étude indépendante | `mutashabihat/JOURNAL.md`, M-02 |
| Q65 | Seuil de longueur A / B / C | déplacée : étude indépendante | `mutashabihat/JOURNAL.md`, M-03 |
| Q66 | Refrain : une fois par sourate | déplacée : étude indépendante | `mutashabihat/JOURNAL.md`, M-04 |

---

## Questions actives

### Q41 — Synthèse du rapport : plus de plafond (à coder)
Décision de l'auteur (2026-11-08) : « on ne limite pas le nombre ici ; tu me donnes toutes les
remarques qui sont intéressantes ». À retirer dans `src/quran_harness/study.py` (`_synthesis`) :
le plafond de 10 phrases et ceux de chaque sorte (3 cadres, 2 cases, 2 formules,
2 covariations, 2 associations, 1 concept). Les filtres de qualité restent (statut établi,
au moins 3 occurrences). Le rapport v2 n'a pas ce plafond.

### Q46 — Racines divergentes (reportée)
Le corpus d'origine (QAC) et sa version corrigée donnent une racine différente pour 757 mots,
regroupés en 29 cas (C01 = `ٱلنَّاس`, نوس ou أنس, 241 mots). L'auteur tranche **cas par cas, au
moment où un cas se présente** (confirmé le 2026-11-08). En attendant : racine du QAC.
Outils : encadré « تنبيه » dans la fiche, bouton « عرض الاحتمالين والحسم », commandes
`racines-divergentes`, `cas-racine`, `arbitrer` ; décisions dans `data/arbitrages_racines.yaml`
(aucune à ce jour). La v2 lit les racines du corpus sans ces décisions.

### Q47 — Écarts entre riwāyāt (reportée)
1 435 écarts de lettres, regroupés en 311 types, à classer en « lecture » ou « prononciation ».
Reportée par l'auteur le 2026-11-03 : rien n'est calculé sur les riwāyāt, aucun résultat n'a le
statut « robuste ». Les outils existent (`reading_checks.py`, commandes `ecarts`, `classer`).

---

## Étude des المتشابهات : dossier à part (2026-11-13)
À la demande de l'auteur, l'étude des المتشابهات dans tout le Coran est indépendante du projet
initial et de la v2 : dossier `mutashabihat/` (branche git `mutashabihat`), avec son journal
(`mutashabihat/JOURNAL.md`, M-01…) et sa liste `mutashabihat/A_TRANCHER.md`. Q63 à Q66 y sont
reprises (M-01 à M-04) ; leur texte d'origine reste dans `docs/archives/QUESTIONS_archive.md`.
Ce journal ne suit plus cette étude.

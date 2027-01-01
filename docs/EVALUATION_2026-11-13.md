# Évaluation du projet Coran++ (2026-11-13)

Rédigée par Claude Code à la demande de l'auteur, à partir des fichiers du dépôt : le document
de recherche (`docs/document_de_recherche.pdf`), `SPEC.md`, `DECISIONS.md`, les 66 questions du
journal, le rapport de la reconstruction v2 (`v2/sorties/rapport.html`, calcul du 2026-11-03),
le journal de l'étude des المتشابهات (`mutashabihat/JOURNAL.md`) et l'historique git (44 commits
du 2026-10-16 au 2026-11-03, plus le lot 0 de l'étude).

Les conversations de claude.ai que vous citez (« commence », « reconstruction du projet coran »,
« avis sur deux documents », « variations minimales dans le Coran ») ne sont pas accessibles
depuis ce poste de travail. Leur contenu est passé dans les fichiers du projet (spécification,
décisions, journal, prompt de la v2) : c'est sur ces traces que je m'appuie.

**Lisez la première partie seulement (une page). Le reste est le détail.**

---

## 1. En une page

**Verdict.** Oui, le projet est intéressant, et plus qu'une curiosité : c'est un programme de
recherche bien posé, avec une unité d'analyse propre au texte (le مقطع), une discipline de
preuve rare dans ce domaine (texte jamais modifié, contrôle aléatoire, hypothèses rejetées
publiées), et déjà cinq ou six résultats qui tiendraient dans un article.

**Ce qui marche.**
- La discipline : traçabilité, provenance des données, statuts des résultats, journal des
  décisions. C'est l'ossature qui rend tout le reste crédible.
- La méthode a été réparée là où elle échouait (familles par seuil tiré du hasard : يقدر en
  9 + 2 + 1, comme votre lecture manuelle).
- Les résultats de la v2 à l'échelle de tout le Coran : la clôture comme lieu du changement
  (53 % contre 12 % au hasard), des ensembles fermés sans grammaire (قدير ، شهيد ، وكيل ، حفيظ
  contre عليم ، بصير ، خبير ، محيط, séparés par على / ب), l'ordre figé de « X و Y » (77 couples
  sur 100), la pause comme vraie frontière, une transformation propre à chaque racine, des
  préférences de forme stables d'un groupe de sourates à l'autre (r = 0,78 à 0,91).
- La confrontation avec الإسكافي ، الكرماني ، ابن الزبير : la tradition compare des passages,
  pas des segments, et traite 12 % des variations minimales. C'est le résultat le plus facile
  à communiquer et le plus solidement ancré dans la tradition savante.

**Ce qui ne marche pas, ou pas encore.**
- Le but s'est dispersé : trois codes (`src/`, `v2/`, `mutashabihat/`), 23 sections de rapport,
  une vingtaine d'explorations en une semaine de délégation. Il y a beaucoup de résultats et
  pas encore une question qui les ordonne.
- La méthode « une forme, ses segments, ses matrices » (niveaux 1 à 5) donne peu à l'échelle
  d'une forme (12 segments, implications à 2 lignes). Vous l'avez senti (« la démarche ne donne
  rien »). Sa valeur apparaît seulement à l'échelle de tout le texte, ou sur beaucoup de racines.
- Le plafond épistémique : rester dans le Coran (votre décision) empêche de distinguer ce qui
  vient de l'arabe de ce qui vient du texte. Il faut l'écrire dans le but, pas le laisser en note.
- Le mode de communication : vous lisez mal les longs fichiers, et le projet en produit beaucoup.

**Le but que je propose** (une phrase) :
> Décrire, sans l'interpréter, ce que le texte coranique fait **là où la langue arabe lui laisse
> le choix** : quel mot, quelle forme, quelle place, quelle clôture. On part des passages qui se
> répètent presque (المتشابهات), parce qu'une variation minimale est un choix observé dans des
> conditions contrôlées ; on en tire un catalogue de règles, chacune avec son domaine ; puis
> on mesure ce que la tradition du متشابه en a vu.

**Le plan en bref** : geler la v2 comme rapport de référence, faire de `mutashabihat/` la ligne
principale, livrer le catalogue de règles (lots 1 à 5 déjà planifiés), définir la **fiche de
règle** comme unité de résultat, valider les règles sur une moitié des sourates tenue à part,
revenir ensuite aux racines (niveau 5) avec le catalogue comme preuve, et écrire un article de
vingt pages. Détail en §7.

---

## 2. Ce que le projet est devenu

| Partie | Contenu | État |
|---|---|---|
| Document de recherche | Critique du « العقل اللغوي العربي » ; proposition d'un niveau d'étude ni صرف ni نحو ni بلاغة : la logique d'association des racines, par leurs formes, dans le مقطع ; la « machine » imaginaire ; typologie تطابق / تشابه / اختلاف ; mathématiques (ensembles, fonctions, matrices, catégories, contraintes) ; forme prise telle qu'écrite ; trois types de compagnons ; comparaison de deux formes ; idée finale : lier تحويل صرفي et منطق الارتباط | Programme, pas théorie (le document le dit : la taxonomie viendra après beaucoup de racines) |
| `src/quran_harness/` (v1) | Données (Tanzil, QAC, MASAQ, 8 riwāyāt, dix dictionnaires OpenITI, lisan345), SQLite, niveaux 0 à 5, statistique, interface web en arabe | Fonctionnel ; plus développé depuis le 2026-10-24 ; modifications non commises dans l'arbre de travail |
| `v2/` (reconstruction sur délégation, 2026-10-27 → 11-03) | 20 modules, rapport de 23 sections, 12 hypothèses rejetées listées | Rapport de référence ; décisions révisables par vous |
| `mutashabihat/` (2026-11-13) | Étude indépendante des variations minimales dans tout le Coran ; M-01 à M-05 décidées ; lot 0 fait | Ligne la plus récente, la plus claire dans ses décisions |
| Gouvernance | SPEC, DECISIONS (25), QUESTIONS (66), CHANGELOG (12 versions), A_TRANCHER, catalogue des abréviations, SOURCES avec licences et hashes | Lourde pour une personne, mais c'est elle qui rend les résultats défendables |
| Tests | 618 tests collectés (`tests/` + `v2/tests/`) | Non relancés pour cette évaluation |

Rythme : cinq semaines, du 2026-10-10 au 2026-11-13. Trois phases nettes : construction fidèle
à la spécification (10-10 → 10-24), délégation et exploration large (10-27 → 11-03), recentrage
sur les المتشابهات avec vos décisions (11-08 → 11-13).

---

## 3. Forces

**3.1 Une unité d'analyse propre au texte.** Le مقطع terminé par une pause n'est ni le mot ni
la phrase grammaticale ni le verset : c'est une unité de la tradition de lecture. La v2 a testé
que cette coupe est une vraie frontière (l'association de deux mots voisins est divisée par
deux quand une pause les sépare) et que les signes de pause coupent tous autant, sauf la fin de
verset qui coupe plus. Peu de projets testent leur propre unité ; celui-ci l'a fait.

**3.2 Une discipline de preuve.** Texte brut en lecture seule ; aucune donnée reconstruite de
mémoire ; chaque chiffre renvoie à des références ; contrôle aléatoire obligatoire avant le
statut مثبت ; correction pour tests multiples ; hypothèses rejetées publiées (section 21 du
rapport, douze rejets, plusieurs étant celles de l'outil lui-même) ; erreur de lecture de
l'annotation trouvée et le résultat retiré (Q59). C'est la partie du projet qui le distingue
le plus nettement d'une exploration libre.

**3.3 La méthode réparée.** La règle initiale (un élément commun suffit) faisait une famille
géante de 132 segments pour قدر et réunissait les deux groupes de يقدر que vous aviez séparés
à la main (Q36, Q43). Le seuil tiré du hasard et le regroupement en moyenne retrouvent 9 + 2 + 1
sous les trois découpages. C'est une validation réelle, mais partielle : votre analyse manuelle
de يقدر a servi à écrire la spécification, donc la retrouver n'est pas une preuve indépendante.
La preuve viendra d'autres racines analysées à la main avant de regarder l'outil.

**3.4 Des résultats qui tiennent.** Les résultats de la v2 qui me semblent les plus solides,
parce qu'ils ont un contrôle propre et une taille d'effet nette :
- La clôture est le lieu de la transformation ; l'ordre ne change presque jamais (19 inversions
  sur 3 207 opérations).
- Les ensembles fermés (paradigmes) tirés des seules substitutions, sans grammaire, et stables
  quand on change la coupe (segments ou fenêtres libres).
- L'ordre figé dans « X و Y » là où la grammaire permet les deux ordres ; hiérarchie des racines
  presque sans cycle (1 % contre 25 %) ; 250 couples que la place habituelle n'explique pas.
- La transformation d'une forme à l'autre est propre à la racine (part commune 0,2 à 13 %,
  contre plus de 52 % dans un monde de pure règle construit comme contrôle).
- Les choix de forme de chaque racine (119 interdits, 121 obligations) se répètent d'un groupe
  de sourates à l'autre et survivent au retrait des formules, contrairement aux lois de clôture.
- La confrontation avec la tradition : unité différente (passage contre segment), rappel
  33 % puis 64 % avec les fenêtres libres, 12 % des variations minimales traitées, et surtout
  les petites opérations de construction ; les grandes séries de clôture laissées de côté.

**3.5 Un ancrage dans la tradition savante.** Comparer la machine à الإسكافي، الكرماني،
ابن الزبير donne au projet un interlocuteur. Il ne remplace pas la tradition ; il mesure ce
qu'elle a vu et ce qu'elle n'a pas regardé. C'est la formulation la plus recevable pour un
lecteur formé classiquement.

---

## 4. Faiblesses et risques

**4.1 Dispersion.** Trois codes vivants, un rapport de 23 sections, des décisions prises sur
délégation puis en partie reprises par vous. Chaque résultat est honnête, mais l'ensemble est
une enquête, pas un argument. Un lecteur extérieur ne saurait pas dire en une phrase ce que le
projet a trouvé.

**4.2 Le niveau « une forme » rend peu.** Avec 12 segments, les matrices montrent des
implications à 2 lignes, qui ne passent aucun contrôle. Les matrices sont un outil de
représentation, pas de découverte, tant qu'on reste à l'échelle d'une forme. Le document le
pressent (« لا يمكن نمذجة كل الحالات الممكنة إلا بعد دراسة عدد كبير من الجذور »). Les
découvertes de la v2 viennent toutes de l'échelle du texte entier ou de centaines de racines.

**4.3 Le plafond « on ne sort pas du Coran ».** Tous les contrôles comparent le Coran à
lui-même mélangé. « Plus étroit que le hasard » peut venir de l'arabe (تعدية : قدير على،
عليم ب ; جاء à l'accompli seulement). Le rapport le dit en limite ; il faut le dire dans le but.
Deux conséquences :
- aucun résultat ne pourra être présenté comme « propre au Coran » ;
- la question de la « machine » doit être reformulée : non pas « ce que le texte fait que la
  langue ne ferait pas », mais « ce que le texte choisit là où la langue laisse le choix ».
  Cette seconde question est mesurable dans le Coran seul : « X و Y » dans les deux ordres,
  آية / آيات dans un même cadre, قدير / قديرا, formule ou rime pour la clôture.
Reste possible à l'intérieur du Coran : vérifier qu'une régularité tient dans plusieurs
registres du texte (sourates longues et courtes, récits et prescriptions, groupes de sourates
tirés au hasard). Une régularité qui tient partout ressemble plus à la langue ; une régularité
qui change de registre à registre ressemble plus au texte. Ce n'est pas une preuve, c'est un
indice, et il faut le présenter comme tel.

**4.4 Multiplicité des tests à l'échelle du projet.** Chaque section corrige ses propres tests ;
rien ne corrige l'ensemble (une vingtaine d'explorations, chacune avec ses choix de seuils).
La v2 a parfois appris sur certaines sourates et prédit sur d'autres (clôture, choix de
formes) ; ce n'est pas systématique. Il faut une règle unique : les seuils se fixent sur une
moitié des sourates, les résultats annoncés se confirment sur l'autre.

**4.5 La segmentation est un héritage éditorial.** Les marques de pause du texte Tanzil sont
celles du mushaf du Caire, placées par des savants sur des critères de sens et de syntaxe. Le
résultat « la pause est une vraie frontière » mesure donc aussi le jugement de ceux qui ont placé
les marques. Le contrôle « même mot écrit après la frontière » (rapport §19) réduit l'écart
mais ne l'annule pas. À écrire dans le but : le مقطع est une unité de la tradition de lecture,
assumée comme telle.

**4.6 Dépendance à l'annotation.** Les racines viennent du Quranic Arabic Corpus (29 cas
divergents, 757 mots, racine du QAC par défaut). La couche d'analyse utilise ses étiquettes
grammaticales. Les erreurs d'annotation passent dans les résultats ; une a déjà coûté un
résultat (Q59). Documenté, acceptable, à rappeler dans chaque rapport.

**4.7 Description et sens.** Le document dit que ces règles « تكون أساسا لفهم الدلالة », et le
programme interdit toute interprétation. Ce n'est pas une contradiction si le partage est
explicite : l'outil décrit, l'auteur interprète, dans un texte séparé. Aujourd'hui ce partage
est implicite.

**4.8 Les riwāyāt.** Reportées par vous. Conséquence : le statut « robuste » est inatteignable,
et les segments Hafs sont appliqués à des lectures qui ont parfois d'autres divisions de versets
(6 214 à 6 236). À garder reporté, mais à écrire comme limite.

**4.9 Lisibilité.** Vous lisez mal les longs fichiers ; le projet produit un rapport de 23
sections, un journal de 1 847 lignes, une spécification de 41 Ko. La réforme du 2026-11-13
(A_TRANCHER d'une page, index des questions) va dans le bon sens. La même réforme manque pour
les résultats : il n'existe pas encore de format d'une page pour « une règle ».

---

## 5. Est-ce intéressant ?

Oui, pour trois raisons, et avec une réserve.

1. **Le programme est original dans son unité et sa posture.** Les études computationnelles
   du Coran existantes portent surtout sur la morphologie et la syntaxe annotées (le corpus de
   Leeds), sur la densité formulaire (Bannister, 2014, étude orale-formulaire), sur la rime et
   la structure des versets (Neuwirth ; Stewart sur le سجع), ou sur les collocations. Le vôtre
   prend le مقطع comme unité, la racine comme objet, et pose la question des contraintes au-delà
   de la grammaire. Je ne connais pas de travail qui combine les trois. (Ces références sont des
   pistes de lecture à vérifier, pas des affirmations sur leur contenu.)
2. **Il a déjà produit des résultats falsifiables et reproductibles**, avec leurs contrôles,
   et il publie ce qui a échoué. C'est le critère qui sépare une recherche d'une opinion.
3. **La confrontation avec le متشابه اللفظي** donne au projet une portée au-delà de la
   statistique : il dit quelque chose de précis sur ce que la tradition a regardé.

La réserve : tant que le but n'est pas fixé, le projet restera un ensemble de constats
intéressants. Un article ne se construit pas sur 23 sections ; il se construit sur une
question, cinq résultats et une limite assumée.

À noter pour l'ordre figé de « X و Y » : le phénomène des binômes irréversibles est connu en
linguistique générale (Malkiel, 1959, pour l'anglais et d'autres langues). Cela ne retire rien
au résultat ; cela indique que l'arabe hors Coran en a sûrement aussi, et que la part propre au
texte ne peut pas être établie de l'intérieur (voir 4.3).

---

## 6. Préciser le but

Vos intuitions, telles que je les lis dans le document et dans les décisions, tournent autour
de quatre questions. Elles sont compatibles ; il faut en choisir une comme question principale
et faire des autres des instruments ou des suites.

| Candidat | Question | Pour | Contre |
|---|---|---|---|
| **A. Catalogue des variations (المتشابهات)** | Quand deux passages se répètent presque, qu'est-ce qui change, où, selon quelles régularités, et qu'en a vu la tradition ? | Finie, mesurable, déjà commencée, ancrée dans la tradition, décisions prises (M-01 à M-04) | Reste descriptive ; le lien aux racines vient après |
| **B. La « machine » : les choix libres** | Là où la grammaire laisse le choix, le texte choisit-il toujours pareil ? | C'est votre intuition la plus profonde ; mesurable dans le Coran seul si on la formule ainsi | Formulée comme « ce que la langue ne ferait pas », elle est hors de portée (4.3) |
| **C. Identité narrative des racines** | Quel est le champ d'association de chaque racine, et comment des racines proches (قلب / فؤاد / صدر) se distinguent-elles ? | Exemple central du document ; parle au lecteur du تفسير | Résultats sous forme de listes ; frontière de l'interprétation toute proche |
| **D. Transformation de la forme ↔ transformation du contexte** | Quand on passe d'une forme à une autre de la même racine, le contexte change-t-il, et comment ? | Idée finale du document ; deux résultats déjà (échelle flexion / dérivation ; part propre à la racine) | Demande beaucoup de racines ; dépend de l'annotation grammaticale |

**Proposition.** B comme question, A comme instrument principal, C et D comme suites.

> **But du projet.** Décrire, sans l'interpréter, ce que le texte coranique fait là où la langue
> arabe lui laisse le choix : quel mot, quelle forme, quelle place, quelle clôture. On part des
> passages qui se répètent presque (المتشابهات), parce qu'une variation minimale est un choix
> observé dans des conditions contrôlées ; on en tire un catalogue de règles, chacune avec son
> domaine (le cadre où elle vaut) ; puis on mesure ce que la tradition du متشابه اللفظي en a vu
> et ce qu'elle a laissé. Le travail reste dans le Coran : il ne dit jamais ce qui serait propre
> au Coran, seulement ce que le texte fait, comparé à lui-même.

Pourquoi A sert B : une paire de variation minimale est exactement un point de choix. Même
cadre, même place, un élément change. Le catalogue des variations est le catalogue des choix.

**Ce qu'est un résultat.** Vous avez trouvé « floue » la suite de l'analyse (Q63). La raison est
que l'unité de résultat n'est pas définie. Je propose la **fiche de règle**, une page :

| Champ | Exemple (M-04) |
|---|---|
| Cadre (domaine) | `إِنّ فِى ذَٰلِك لَـ…`, en tête de segment, 51 occurrences, 25 textes |
| Case variable | `لَـَٔايَة` / `لَـَٔايَٰت` |
| Ensemble fermé des remplissages | {آية, آيات} |
| Ce qui co-varie | clôture : `لِقَوْم يُؤْمِنُون` avec آيات (6/6) ; `لِلْمُؤْمِنِين` avec آية (4/4) |
| Ce qui ne varie jamais | `إِنّ`, `فِى ذَٰلِك`, `لَـ` |
| Support, contrôle, statut | 10 segments, Fisher p = 0,005, مثبت dans ce cadre |
| Hors domaine | 45:3 `لَـَٔايَٰت لِلْمُؤْمِنِين` : la règle ne vaut que dans son cadre |
| Tradition | traitée / non traitée, par qui |
| Références | sourate:verset:mot, lecture, version du code |

Une règle a toujours un domaine. C'est la leçon de M-04, et c'est ce qui distingue une règle
d'une corrélation globale.

---

## 7. Plan pour la suite

Chaque lot se termine par : tests verts, une page de résultats, liste de ce qui reste incertain.

**Lot 0 bis : fixer le cadre (une session).**
- Écrire le but (§6) en tête de `mutashabihat/README.md`, en français et en arabe.
- Geler `v2/` : le rapport du 2026-11-03 devient le « rapport de référence », cité, plus modifié.
- `src/` reste l'outil de consultation (identité d'une racine, fiche d'une forme) ; plus de
  développement. Commettre ou abandonner les modifications en attente dans l'arbre de travail.
- Trancher ou clore les six questions de `A_TRANCHER.md` (D-06, D-09, D-10, D-13, D-15, Q33) :
  un « défaut accepté » vaut mieux qu'une question portée six semaines.
- Décider la règle de validation : seuils fixés sur une moitié des sourates (tirée au sort, graine
  fixe), règles annoncées confirmées sur l'autre moitié. À inscrire dans `parametres.yaml`.

**Lot 1 : recensement (M-01 à M-04).** Toutes les paires de variation minimale, niveaux A / B / C,
un texte par sourate, segment souple puis verset. Livrable : tables et une page par niveau,
avec le graphique longueur contre hasard déjà fait.

**Lot 2 : groupes et cadres.** Groupes de segments reliés ; pour chaque groupe, toutes les
occurrences du cadre (pas seulement celles trouvées par les paires, leçon de M-04) ; gabarits
calculés deux fois (A seul, A + B). Livrable : liste des cadres avec leur nombre d'occurrences.

**Lot 3 : règles.** Pour chaque cadre : cases variables, ensembles fermés, co-variations,
invariants, contrôle aléatoire, domaine. Livrable : les fiches de règle (format §6), triées par
solidité. C'est le cœur ; c'est là que le but B reçoit sa réponse.

**Lot 4 : cadres courts (niveau C).** `أُولَٰئِك هُم ___`, `و بِئْس ___` : étude des cadres et des
cases, répétition du cadre comparée au hasard.

**Lot 5 : confrontation avec la tradition.** Reprendre la méthode de la v2 (passages cités
retrouvés dans le texte) sur le catalogue : quelles règles la tradition a vues, lesquelles elle
a laissées, et pourquoi (unité, type d'opération, série de formules). Livrable : un texte de
dix pages, en arabe, lisible par un lecteur formé classiquement.

**Lot 6 : retour aux racines (C et D).** Pour cinq à dix racines de tailles variées (قدر, قلب,
علم, رزق, أمن…), relire le niveau 5 avec le catalogue comme preuve : quelles règles du catalogue
passent par cette racine, comment ses formes se partagent les cadres, ce que la transformation
d'une forme à l'autre déplace. Deux racines doivent être analysées à la main par vous **avant**
de regarder l'outil, pour une validation qui ne soit pas circulaire.

**Lot 7 : écriture.** Un article de vingt pages : la question, la méthode (unité, codes,
contrôles), cinq résultats au plus, la confrontation avec la tradition, les limites (dans le
Coran ; segments éditoriaux ; annotation ; riwāyāt). Chaque chiffre renvoie au code et aux
tables. Un graphique par résultat.

Hors plan, à garder reportés tant que vous le décidez : riwāyāt (Q47, D-12), racines divergentes
(Q46), toute comparaison hors du Coran (Q44).

---

## 8. Ce qui vous attend

- Valider ou corriger le but (§6). C'est la seule décision qui change la suite.
- Choisir : `mutashabihat/` comme ligne principale, v2 gelée, src en consultation (§7, lot 0 bis).
- Trancher les six questions de `A_TRANCHER.md`, ou accepter leurs défauts d'un mot.
- Dire si la validation sur deux moitiés de sourates vous convient.
- Nommer les deux racines que vous analyserez à la main pour le lot 6.

## 9. Ce que cette évaluation n'a pas fait

- Les conversations claude.ai n'ont pas été lues (inaccessibles d'ici).
- Aucun calcul n'a été relancé ; les chiffres cités sont ceux du rapport du 2026-11-03 et du
  journal. Les 618 tests ont été collectés, pas exécutés.
- Les références bibliographiques du §5 sont des pistes à vérifier avant d'être citées.

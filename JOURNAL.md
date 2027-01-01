# JOURNAL.md — Décisions et questions de l'étude des المتشابهات

Journal propre à cette étude (identifiants **M-01, M-02…**). Le journal du projet
(`../QUESTIONS.md`, identifiants Qn) et la liste `../A_TRANCHER.md` ne la suivent plus.
Ce qui attend votre décision pour cette étude est dans `A_TRANCHER.md` (ce dossier).

Les quatre premières entrées viennent du journal du projet (Q63 à Q66, 2026-11-13), copiées
mot pour mot ; seuls les titres et les chemins des graphiques ont changé. Les mesures de ces
entrées ont été faites avec des scripts de travail, avant la création de ce dossier ; elles
seront refaites par le code de l'étude au lot 1.

États : **ouverte** · **réglée** (décision de l'auteur) · **à coder** · **faite**.

| N° | Sujet | État |
|---|---|---|
| M-01 | Cadre de l'étude (segment souple, verset en second ; sans pivot, hors racine ; 1 ou 2 opérations ; voyelle finale et basmala écartées) | réglée ; faite (lot 1) |
| M-02 | Le changement de forme dans la même racine compte pour une opération (O2-E3) | réglée ; déjà dans le socle |
| M-03 | Seuil de longueur dégradé A / B / C et règle des croisements | réglée ; faite (lots 1 et 2) |
| M-04 | Un texte compte une fois par sourate ; exemple `إِنّ فِى ذَٰلِك لَـ…` | réglée ; faite (lot 1) |
| M-05 | Organisation : étude indépendante (dossier, branche, journal, pages) | réglée ; faite (lot 0) |
| M-06 | Lot 1 : le recensement | fait |
| M-07 | Admission d'une paire : 60 % du plus long, ou inclusion | réglée (2026-11-14) ; faite |
| M-08 | Découper un groupe trop étendu en noyaux | **ouverte** (défaut : noyaux autour d'un centre) |
| M-09 | Lot 2 : groupes, matrices, gabarits, cadres | fait |
| M-10 | Mesure des carrés (réseau de variations), proposition pour M-08 | mesuré ; à discuter |
| M-11 | Compter les changements (zones) au lieu des opérations | zones « milieu » : réglée (2026-11-15) ; critère d'admission **ouvert** |
| M-12 | Filtre « la grammaire décide » | réglée (2026-11-15) : marquer, ne pas retirer |

---

### M-01 (ex-Q63) — Décisions de l'auteur sur le cadre de l'étude (2026-11-13)
L'auteur reprend le plan de travail proposé le 2026-10-25 (variations minimales entre segments
presque identiques, rangées selon O1 à O5, puis catalogue des règles de variation et
confrontation avec la tradition) et le juge « dans l'ensemble bon ». Décisions :
- **Ouvrages de la tradition** : à télécharger, pour comparer avec ce que fait l'outil, sans
  préjuger de leur utilité. *Déjà fait* : الإسكافي، الكرماني، ابن الزبير sont dans
  `data/raw/openiti/` depuis le 2026-10-27 (`data/SOURCES.md`, lot G ; Q45). Rien à retélécharger.
- **Unité de comparaison** : le segment **souple** ; le **verset** comme second découpage.
- **Sans pivot** (conforme à D-11) et **hors racine** : toutes les paires de segments de tout le
  Coran, quelles que soient leurs racines. Ce n'est pas une comparaison de racines au sens de
  D-17 (niveau 5) ; les remplacements entre racines (E4) sont seulement décrits.
- **Variation minimale** : la paire diffère par **1 ou 2 opérations**.
- **Voyelle finale** : ses variations ne sont pas prises en compte (D-04).
- **Basmala exclue** ; un **refrain** (texte de segment répété à l'identique) ne compte
  **qu'une fois** : le balayage porte sur les textes distincts, la répétition forme un
  catalogue à part avec son nombre d'occurrences.
- **Riwāyāt** : la phase « lectures » du plan de 2026-10-25 est retirée, Q47 étant reportée
  par l'auteur (Q60).

Ces choix coïncident en grande partie avec ceux de la v2 faits sur délégation
(`v2/coranpp2/variations.py` : souple, sans pivot, au plus 2 opérations, basmala exclue,
textes distincts) ; ils sont désormais **décidés par l'auteur**. Écarts avec la v2 à régler :
le seuil de longueur (la v2 n'a pas de nombre minimal de mots, seulement 60 % de cases
communes ; voir Q65) et le verset comme second découpage complet (la v2 ne s'en sert que
comme vérification).

Restaient ouverts ce jour-là : Q64 (changement de forme dans la même racine),
Q65 (seuil de longueur) et la suite de l'analyse des variations (le catalogue), que l'auteur
trouve floue.

### M-02 (ex-Q64) — Compter le changement de forme dans la même racine (E3) ? (tranchée le 2026-11-13)
Crainte de l'auteur : compter تغير الصيغ داخل نفس الجذر parmi les opérations ferait exploser
le nombre de paires. Mesure (découpage souple, textes distincts, basmala exclue, au plus
2 opérations, 60 % de cases communes ; script dans le dossier de travail de la session) :
| Règle | Paires (souple) | Paires (verset) |
|---|---|---|
| E3 compté comme une opération (O2-E3), règle actuelle | 2 079 | 354 |
| E3 non reconnu (traité comme une autre racine, O2-E4) | 2 081 | 357 |
| E3 non compté (comme une voyelle finale) | 2 236 (+7,5 %) | 373 |
Le nombre ne dépend presque pas de l'étiquette : un remplacement compte pour une opération,
qu'il soit E3 ou E4. Il n'augmente (un peu) que si E3 n'est **pas** compté. 158 paires
contiennent un E3, 51 ne diffèrent **que** par E3 (`يَعْمَلُون / تَعْمَلُون`, `ٱلْفَسَاد /
ٱلْمُفْسِدِين`, `ذِكْرَى / ذِكْر`, `نُزِّل / أُنزِل`, `ءَايَة / ءَايَٰت`).
Constat à part : quelques E3 sont deux écritures du même mot (`بِظَلَّام / بِظَلَّٰم`,
`عَامِل / عَٰمِل`) ; selon la règle 3, ce sont deux formes.
**Recommandation** : compter E3 comme une opération, avec son étiquette propre (O2-E3).
**Décision de l'auteur (2026-11-13)** : E3 compte pour une opération (O2-E3), comme prévu.
C'est déjà la règle du code v2 ; rien ne change.

### M-03 (ex-Q65) — Longueur minimale des segments comparés (tranchée le 2026-11-13)
Proposition de l'auteur : 3 mots et plus, ou un seuil dégradé (5 et plus, puis 4, puis 3).
Mesure : paires de variation minimale selon la longueur du plus court des deux segments
(en cases, la واو mise à part compte pour une case), dans le texte réel et dans le texte aux
mots mélangés entre segments (longueurs gardées, 3 tirages) :
| Longueur | 2 | 3 | 4 | 5-6 | 7-9 | 10+ |
|---|---|---|---|---|---|---|
| Texte réel | 19 | 127 | 498 | 957 | 350 | 128 |
| Hasard (moyenne) | 81 | 176 | 38 | 21 | 0 | 0 |
À 2 et 3 cases, le texte mélangé donne **autant ou plus** de « variations minimales » que
le texte réel : le critère ne distingue plus une variation d'une rencontre de mots
fréquents. À 4 cases, le hasard fait 8 % du réel ; à 5-6, 2 % ; au-delà, rien.
Graphique : `sorties/2026-11-13_seuil_longueur.png`.
**Recommandation** : seuil dégradé à trois niveaux. 5 cases et plus : catalogue principal.
4 cases : gardé, marqué (bruit de l'ordre de 8 %). 3 cases et moins : pas de paires une à
une ; ces segments courts (`أُولَٰئِك هُم ___`, `و بِئْس ___`) passent par l'étude des
cadres et des cases, où c'est la répétition du cadre qui est comparée au hasard.
**Décision de l'auteur (2026-11-13)** : seuil dégradé. Niveau A = 5 cases et plus ; niveau B =
4 cases ; niveau C = 3 cases et moins.

Question de l'auteur : que faire quand les niveaux se croisent ? Mesure (souple) :
| Paire (plus court × plus long) | A × A | B × A | B × B | C × C | C × A ou C × B |
|---|---|---|---|---|---|
| Paires | 1 435 | 249 | 249 | 146 | 0 |
Groupes de segments reliés (589) : 365 tout en A, 89 mêlant A et B, 62 tout en B, 73 tout
en C. Le niveau C ne se croise jamais avec les autres : avec au plus 2 opérations et 60 %
de cases communes, un segment de 3 cases ne peut ressembler qu'à un segment de 3 cases au
plus (ou 4 ou 5 en théorie, jamais observé).
Règle des croisements, **validée par l'auteur le 2026-11-13** :
1. une paire prend le niveau de son **plus court** segment (B × A → B) ;
2. un groupe garde tous ses segments, chacun avec son niveau ; tout résultat de groupe
   (gabarit, case variable, règle) est calculé deux fois, **A seul** puis **A + B**, côte à
   côte ; un résultat qui tient sur A seul est le plus sûr, un résultat qui n'existe
   qu'avec B est marqué ;
3. le niveau C est une étude à part (cadres et cases) ; le cadre est compté partout où il
   apparaît, y compris à l'intérieur des segments plus longs, avec un renvoi vers le
   groupe A ou B où il se trouve ; il n'est jamais compté deux fois dans un même test.

### M-04 (ex-Q66) — Exemple travaillé : le cadre `إِنّ فِى ذَٰلِك لَـ…` (2026-11-13, tranchée le même jour)
Fait à la demande de l'auteur, pour juger les étages 2 et 3 sur pièce avant de coder. Page :
`sorties/2026-11-13_exemple_inna_fi_dhalika.html` (scripts dans le dossier de
travail de la session ; rien n'est ajouté au code du projet).
- **Étage 2** : les paires minimales (niveaux A et B) relient 21 textes distincts ; le cadre
  lui-même apparaît 51 fois (25 textes distincts), toujours en tête de segment. Les 4 textes
  manquants (`لِكُلّ صَبَّار شَكُور`, `لِمَن خَاف عَذَاب ٱلْـَٔاخِرَة`…) diffèrent de 3 opérations.
  Constat de méthode : le groupe se trouve par les paires, mais les règles se comptent mieux
  sur **toutes les occurrences du cadre**.
- **Étage 3, règle 1** : dans ce cadre, quand la clôture porte la racine أمن, `لَـَٔايَٰت` va
  avec `لِقَوْم يُؤْمِنُون` (6 sur 6) et `لَـَٔايَة` avec `لِلْمُؤْمِنِين` / `إِن كُنتُم مُؤْمِنِين`
  (4 sur 4). Fisher, p = 0,005. مثبت إحصائيا dans ce cadre, test unique et exploratoire. Hors
  du cadre, contre-exemple `لَـَٔايَٰت لِلْمُؤْمِنِين` (45:3) : une règle a un **domaine**, son cadre.
- **Étage 3, règle 2, rejetée** : le choix آية / آيات suit-il la sourate ? Un texte par
  sourate : 17 sur 23 suivent la majorité, hasard 17,0, p = 0,64. Chaque occurrence comptée :
  28 sur 34, hasard 23,5, p = 0,017. L'effet venait du refrain de الشعراء (8 fois).

**Question pour l'auteur** : quelle unité pour « compter le refrain une fois » ? J'ai pris
**un texte par sourate** : le refrain de الشعراء compte une fois, mais
`إِنّ فِى ذَٰلِك لَـَٔايَٰت لِقَوْم يُؤْمِنُون`, présent dans 6 sourates, compte 6 fois.
L'autre choix, **un texte pour tout le Coran**, le compterait une fois, et la règle 1
tomberait à 1 contre 2 (aucun test possible). Défaut proposé : un texte par sourate
(répété dans une sourate = refrain ; présent dans plusieurs sourates = formule).
Complément (2026-11-13), à la question de l'auteur « et si on comptait tous les refrains ? » :
499 textes de segment reviennent à l'identique (1 447 occurrences) ; 77 seulement restent dans
une sourate (refrains au sens strict), 422 passent d'une sourate à l'autre (formules :
`و ٱللَّه غَفُور رَحِيم` 13 fois dans 11 sourates). Paires de variation minimale : 2 079 (un texte
une fois), 4 247 (une fois par sourate), 5 453 (chaque occurrence). Compté à chaque
occurrence, une paire entre deux formules répétées pèse le produit de leurs nombres
(`و ٱللَّه عَلَى كُلّ شَىْء قَدِير` 9 fois × `إِنّ ٱللَّه عَلَى كُلّ شَىْء قَدِير` 8 fois = 72) ; la
part des remplacements entre racines passe de 30 % à 36 %. Graphique :
`sorties/2026-11-13_comptage_refrains.png`.
**Décision de l'auteur (2026-11-13)** : un texte compte **une fois par sourate** (tests et
comptes du catalogue). Le nombre d'occurrences reste affiché à côté de chaque texte ; les
répétitions forment leur propre catalogue.

### M-05 — Organisation de l'étude (2026-11-13, réglée et faite)
Demande de l'auteur : que l'étude soit indépendante, dans sa forme et ses discussions, du projet
initial (`src/`) et de la reconstruction v2 (`v2/`) ; le contenu, lui, se croise.
Mise en place (lot 0) :
- **Dossier** `mutashabihat/` à la racine du projet ; c'est un *worktree* git sur la branche
  **`mutashabihat`**, créée sans histoire commune (orpheline) : ses commits ne se mêlent ni à
  `main` ni à `v2-reconstruction`. Le dossier est ignoré par le dépôt principal
  (`.git/info/exclude`, réglage local).
- **Code** dans `etude/` : socle copié de `v2/coranpp2/` (commit b3b6884) — text, corpus,
  pairs, families, matrix, variations, tradition. Seuls les chemins changent (`chemins.py`).
  Les deux copies évoluent séparément.
- **Données** : celles du projet (`../data/raw/`), en lecture seule ; provenance et licences
  dans `../data/SOURCES.md`. Rien n'est retéléchargé.
- **Environnement** : celui du projet (`../.venv`).
- **Contrôle** : le socle redonne les chiffres de la v2 (10 515 segments, 9 567 textes
  distincts, 2 079 paires de variation minimale dont 951 à une opération) ; `tests/test_socle.py`.
- **Pages** : produites par le code dans `sorties/` (non versionné), à ouvrir d'un double-clic ;
  pas de serveur.

### M-06 — Lot 1 : le recensement (2026-11-13, fait)
Code : `etude/recensement.py`, `etude/pages.py`, `python -m etude` (ou `lancer.bat`) ; réglages
`parametres.yaml` ; tests `tests/test_recensement.py`. Sorties : `sorties/index.html` (accueil),
`paires_souple.html`, `paires_aya.html`, `repetitions.html`, tables CSV, `journal_calcul.json`
(date, version du code, réglages, empreintes des sources).

| | segment souple | verset |
|---|---|---|
| Segments (basmala exclue) | 10 515 | 6 236 |
| Textes distincts | 9 567 | 6 056 |
| Textes répétés (refrains / formules) | 499 (77 / 422) | 96 (24 / 72) |
| Paires A (dont 1 opération) | 1 435 (505) | 267 (120) |
| Paires B (dont 1 opération) | 498 (303) | 64 (44) |
| Paires C (renvoyées au lot 4) | 146 | 23 |
| Hasard, moyenne A / B / C (min–max, 10 tirages) | 18.3 / 44.3 / 282.3 | 1.7 / 6.9 / 38.6 |

Constats (statut ملاحظ) :
- Le hasard fait environ 1 % des paires A, 9 % des paires B, et **plus** que le réel au niveau C :
  le seuil dégradé de M-03 se confirme sur 10 tirages.
- **Segment et verset ne voient pas la même chose.** 306 des 331 paires de versets
  portent aussi une paire de segments ; mais 303 seulement des 1 933 paires de segments
  se trouvent dans deux versets presque identiques. La plupart des variations entre segments ont lieu
  dans des versets qui diffèrent davantage ailleurs.
- Opérations (segments, niveau A) : l'ajout (O1) domine, puis le remplacement par une autre racine ;
  l'inversion reste rare (voir le graphique de l'accueil).
- Le cas du document : en découpage souple, 34:39 forme une paire avec 29:62, mais pas avec 34:36,
  dont le segment continue jusqu'à `و لكن أكثر الناس لا يعلمون` (effet connu du découpage, Q25 du projet).

Incertain :
- **M-07** : la part commune minimale (60 % des cases du plus long texte) vient de la v2 et n'a pas
  été décidée par l'auteur ; elle change le nombre de paires.
- Le contrôle au hasard varie beaucoup d'un tirage à l'autre au niveau A (de 7 à 43) ; la conclusion ne
  change pas, mais 10 tirages restent peu.
- La page des paires de segments pèse environ 1 Mo : elle s'ouvre dans un navigateur, pas dans
  l'aperçu de l'application.

### M-07 — Part commune minimale (2026-11-13, réglée le 2026-11-14)
Une paire n'est retenue que si les cases appariées couvrent au moins 60 % du plus long des deux
textes. Ce seuil vient de la v2 (choix sur délégation). Il écarte deux textes qui ne diffèrent que
par une ou deux opérations mais dont une opération porte sur un long bloc (ajout de 4 cases dans
un texte de 6, par exemple). **Défaut : 60 %**, gardé en attendant l'avis de l'auteur.


**Mesure du 2026-11-14** (segment souple, niveaux A et B, code 1fcd693). Une opération n'a pas de
taille : un ajout (O1) d'un mot ou de vingt mots compte pour une. Sans part commune minimale,
5:106 et 66:6 (3 cases communes sur 27, seulement يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا) formeraient une
paire à deux opérations. Paires retenues selon le seuil (part du plus long) :

| seuil | 0 | 40 % | 50 % | **60 %** | 70 % | 80 % |
|---|---|---|---|---|---|---|
| A | 5 295 | 3 108 | 2 409 | **1 435** | 814 | 575 |
| B | 917 | 775 | 656 | **498** | 297 | 60 |

Juste sous 60 % (58 %), le seuil écarte des paires où le texte court est contenu en entier dans le
long : 2:208 / 24:21 (ٱدْخُلُوا فِى ٱلسِّلْم كَافَّة ajouté), 2:255 / 20:110 (و لَا يُحِيطُون بِه
عِلْما ajouté). 69 paires A et 111 paires B de ce genre (inclusion) sont écartées. Mesure
alternative, part du plus *court* : 60 % → A 2 931, B 917 ; 100 % (inclusion) → A 404, B 220.

**Décision de l'auteur (2026-11-14) : 60 % + inclusions.** Une paire à 1 ou 2 opérations est
admise si les cases communes couvrent au moins 60 % du plus long texte, **ou** si le plus court est
apparié en entier (inclusion), pour les niveaux A et B seulement (le niveau C reste aux cadres).
Paramètre `variation.inclusions` ; chaque paire porte sa raison d'admission (`admise` : part /
inclusion), filtrable dans les pages.

Résultat (calcul du 2026-11-14) :

| | segment souple | verset |
|---|---|---|
| Paires A (dont par inclusion) | 1 504 (69) | 277 (10) |
| Paires B (dont par inclusion) | 609 (111) | 76 (12) |
| Inclusions au hasard, moyenne (min–max), A / B | 0,2 (0–1) / 2,2 (0–5) | 0 (0–0) / 0,7 (0–3) |

Statut ملاحظ. Les inclusions sont presque absentes du texte aux mots mélangés : ce ne sont pas des
rencontres fortuites. Incertitudes :
- « contenu en entier » tolère, comme la règle des 60 %, un changement de forme sur une case
  appariée : 44 des 180 inclusions en segments portent aussi un O2-E1, E2, E3 ou un O3
  (ex. شَهِيد / شَهِيدا, 6:19 / 17:96) ;
- en B, beaucoup d'inclusions sont une formule courte prise dans un texte plus long
  (لَا إِلَٰه إِلَّا هُو dans 40:65) : elles touchent aux cadres du lot 4.

### M-08 — Découper un groupe trop étendu en noyaux (2026-11-14, ouverte)
Les paires A et B relient les textes de proche en proche. La plupart des groupes sont petits
(346 de 2 textes sur 551), mais quelques-uns s'étendent par chaînes : le plus grand (80 textes)
va de `و ٱللَّه غَفُور حَلِيم` à `و ٱعْلَمُوا أَنّ ٱللَّه شَدِيد ٱلْعِقَاب`, chaque maillon ne différant du
suivant que par une ou deux opérations. Une seule matrice pour un tel groupe n'a aucune colonne fixe :
elle ne dit rien.
**Défaut appliqué** : le groupe reste entier (règle M-03), mais il est découpé en **noyaux**. On prend
pour centre le texte qui a le plus de voisins non encore placés (voisin = texte en paire avec lui,
pondéré par ses sourates) ; le noyau est ce centre et ses voisins ; on recommence avec le reste. Un
texte dont tous les voisins sont déjà placés rejoint le noyau de son premier voisin. Chaque ligne d'un
noyau est donc à une ou deux opérations du texte central (sauf ces rattachés). 23 groupes sont
découpés ; 598 noyaux en tout (segments).
Autres choix possibles : garder les groupes entiers (matrices illisibles pour une dizaine de groupes) ;
couper les groupes au hasard près (méthode des familles de la v2, liens plus forts que le hasard) ;
ou des noyaux qui se recouvrent (un texte dans plusieurs noyaux, au risque de compter deux fois).
Exemple (2026-11-14, à la demande de l'auteur) : `sorties/2026-11-14_exemple_noyaux.html` (script dans
le dossier de travail de la session). Groupe de 20 textes `… لَا يَهْدِى ٱلْقَوْم …` / `… لَا يُحِبّ …` :
une seule matrice garde 1 colonne fixe sur 7 ; trois noyaux (`لَا يَهْدِى ٱلْقَوْم`, `ٱللَّه لَا يُحِبّ`,
`إِنّه لَا يُحِبّ`), reliés par 3 paires seulement. Point faible : le noyau `ٱللَّه لَا يُحِبّ` prend aussi
`لَا يُخْلِف ٱلْمِيعَاد` et `لَا يُصْلِح عَمَل ٱلْمُفْسِدِين` (en paire avec son centre), et son cadre tombe à
`ٱللَّه لَا` (2 cases). Groupe de 80 textes : une matrice, 0 colonne fixe sur 21 ; 13 noyaux.

### M-09 — Lot 2 : groupes, matrices, gabarits, cadres (2026-11-14, fait)
Code : `etude/groupes.py`, `etude/pages_groupes.py` ; réglages `groupes:` dans `parametres.yaml` ;
tests `tests/test_groupes.py`. Pages : `groupes_souple.html`, `groupes_aya.html` (matrice de chaque
noyau, gabarit A + B et A seul, filtres), `cadres_souple.html`, `cadres_aya.html` ; section « Lot 2 » de
l'accueil (graphiques) ; tables `noyaux_*.csv`, `cadres_*.csv`.

Méthode :
- **Matrice** : chaque texte du noyau est aligné sur le texte qui partage le plus de cases avec les
  autres (pas forcément le centre du noyau : un texte court contenu dans tous les autres en est le
  centre, mais alignerait mal les clôtures). Entre deux cases appariées, les cases restantes se
  remplacent de gauche à droite ; en fin de texte, depuis la droite (les clôtures s'alignent). Les
  ajouts de même forme partagent une colonne ; sinon, par rang. L'ordre des mots de chaque ligne est
  gardé (vérifié par les tests).
- **Sortes de colonnes** (chaque ligne pèse le nombre de sourates de son texte, M-04) : fixe,
  quasi-fixe (75 %), alternance (2 ou 3 formes, présente dans 75 % des lignes), facultatif, libre.
- **Gabarit** calculé sur A + B et sur A seul (M-03).
- **Cadre** : les colonnes fixes, en chaîne (au plus 2 cases d'écart entre deux formes fixes) ; on le
  cherche dans tous les textes du Coran. Un cadre de moins de 3 cases relève du lot 4.

| | segment souple | verset |
|---|---|---|
| Groupes (textes) | 551 (1 782) | 184 (439) |
| Plus grand groupe | 80 textes | 13 textes |
| Groupes découpés → noyaux | 23 → 598 noyaux | 2 → 186 noyaux |
| Noyaux avec au moins deux textes A | 461 | 145 |
| … même gabarit sur A seul / même cadre | 407 / 426 | 136 / 138 |
| Noyaux qui n'existent qu'avec B | 137 | 41 |
| Cadres de 3 cases et plus (plus courts, lot 4) | 533 (56) | 184 (2) |
| Textes distincts retrouvés par un cadre seulement (aucune paire) | 465 | 227 |
| Cadres au-dessus du maximum du hasard | 531 sur 533 | 183 sur 184 |

Constats (statut ملاحظ) :
- **L'exemple est retrouvé.** Le noyau `إِنّ فِى ذَٰلِك …` (22 textes) donne la matrice faite à la main
  le 2026-11-13 : `إِنّ فِى ذَٰلِك*` puis l'alternance `{لَـَٔايَٰت|لَـَٔايَة|لَرَحْمَة}`, puis le
  destinataire (`لِقَوْم`…), puis la clôture. Le cadre `إِنّ فِى ذَٰلِك` porte 25 textes distincts dans
  le Coran, comme à la main.
- Les matrices sont faites surtout de **colonnes fixes** (59 %) et de **cases facultatives** (21 %,
  les ajouts) ; les alternances (12 %) sont les cases où une forme en remplace une autre.
- **A seul change peu** : 88 % des noyaux qui ont deux textes A gardent le même gabarit.
- **Les cadres retrouvent ce que les paires manquent** : 465 textes, reliés à aucun autre par une
  paire, portent pourtant le cadre d'un noyau (trop d'opérations ou trop peu de cases communes pour
  former une paire). Les cadres les plus étendus sont des formules : `ٱلسَّمَٰوَٰت و ٱلْأَرْض`
  (120 textes), `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` (89).

Incertain :
- **M-08** (le découpage en noyaux) attend l'avis de l'auteur.
- Le contrôle au hasard des cadres est faible : il montre que le cadre est une vraie suite de mots, pas
  une rencontre de mots fréquents ; presque tous le passent. Deux cadres ne le passent pas
  (`و إِلَى ٱللَّه`, `و ٱلسَّمَاء و`), faits de mots très fréquents. Le vrai test viendra avec les
  règles (lot 3).
- Le cadre ne prend que les colonnes **fixes** : une colonne quasi fixe (`ذَٰلِك` / `ذَٰلِكُم` en 6:99)
  le coupe. Le noyau `إِنّ فِى ذَٰلِك لَـَٔايَٰت…` a ainsi pour cadre `إِنّ فِى` (2 cases, renvoyé au lot 4) ;
  c'est le petit noyau voisin (`لَعِبْرَة` / `لَذِكْرَى`) qui donne `إِنّ فِى ذَٰلِك`.
- L'alignement est une heuristique : quand plusieurs mots différents tombent dans le même écart, leur
  colonne est choisie par rang ; une case « libre » peut ainsi mêler deux fonctions.
- Les grands cadres-formules (`ٱلسَّمَٰوَٰت و ٱلْأَرْض`) touchent des textes très divers : ils relèvent
  peut-être plus des répétitions et des cadres courts (lot 4) que des règles de variation.

### M-10 — Mesure des carrés : le réseau de variations (2026-11-15)
Origine : deux propositions faites hors de cette session (Claude Fable) pour M-08. D'abord des « concepts »
définis par le cadre (treillis des cadres) ; puis, plus loin, **ne pas découper** : lire le groupe comme un
réseau dont les paires sont les flèches (étiquetées par leur case et leur changement), un **axe** étant
l'ensemble des flèches qui touchent la même case, et un **carré** deux flèches parties du même texte sur deux
axes : si le quatrième coin existe dans le Coran, les deux changements sont libres ; s'il manque, ils sont
peut-être liés (changement indépendant / changement lié). L'auteur a demandé la mesure avant de décider.
Page : `sorties/2026-11-15_mesure_carres.html` ; scripts dans le dossier de travail de la session (rien
n'est ajouté au code de l'étude). Segments souples, code 5ea88a3.

Méthode : un coin est construit en appliquant au texte une seule des deux opérations (vérifié : les deux
ensemble redonnent l'autre texte dans 100 % des cas). Il « existe » s'il est un texte de segment, ou une suite
contiguë d'un verset ailleurs que dans les textes de départ. Un coin manquant n'est jamais écrit comme une
phrase : il est décrit par ses deux changements et leurs références. Test d'un couple d'axes dans un groupe :
khi-deux de la table des remplissages, permutation (2 000 tirages, graine 20261113), un texte par sourate.

Résultats (statut ملاحظ) :
- **Deux paires « à deux opérations » sur trois ne portent qu'un seul changement** (796 sur 1 195) : un mot
  remplacé par deux (`ٱلْمُفْلِحُون → وَقُود ٱلنَّار`), un remplacement avec un retrait collé
  (`إِنّ ٱللَّه → إِنّكَ`). Le compte d'opérations du socle surestime le nombre de changements ; cela touche
  aussi la lecture des chiffres du lot 1 (paires « à 2 opérations »).
- Vrais carrés (diagonales) : 383 — fermés 30, à moitié 130, ouverts 223. Exemple ouvert :
  `إِنّ ٱللَّه عَلَى كُلّ شَىْء قَدِير` / `إِنّ ٱللَّه كَان عَلَى كُلّ شَىْء شَهِيدا` (`كَان` et la clôture
  changent toujours ensemble) ; 2:12 / 2:13 (`ٱلْمُفْسِدُون … يَشْعُرُون` / `ٱلسُّفَهَاء … يَعْلَمُون`).
- Réseau : 3 416 flèches (dont 1 587 blocs), 974 carrés, 158 fermés, 816 ouverts. Groupe 6 : 8 axes, 42
  carrés (12 fermés) ; groupe de 80 : 24 axes, 128 carrés (26 fermés).
- **Le test ne trouve pas de lien au-delà du hasard** : 1 couple d'axes sur 141 sous p = 0,05 (le hasard en
  donnerait environ 7). Mais il a **peu de puissance** : 98 couples ont p ≥ 0,8, les tables (4 à 30 unités)
  sont trop petites. Exemple : verbe × objet dans le groupe 6 (`يَهْدِى ٱلْقَوْم` ne prend que trois objets,
  `يُحِبّ` beaucoup) : p = 0,18 sur 19 unités. On ne peut ni affirmer ni exclure un lien à l'échelle d'un
  groupe.

Ce que cela suggère (à discuter avec l'auteur) : le carré est un outil sûr et sans grammaire ; mais pour
qu'il parle, il faut réunir les unités d'un même cadre dans tout le Coran (dans tout le Coran,
`لَا يَهْدِى ٱلْقَوْم` est suivi de 3 objets en 17 unités, `لَا يُحِبّ` de 12 en 22), et fixer d'avance la
statistique. M-08 reste ouverte.

Complément (2026-11-15) : test de **raréfaction** proposé par Fable, essayé sur le seul exemple du groupe 6
(choisi parce qu'il paraissait fermé : test exploratoire, biais de sélection). Objets après
`لَا يَهْدِى ٱلْقَوْم` tirés au hasard parmi les objets réunis de `لَا يَهْدِى ٱلْقَوْم` et `لَا يُحِبّ` (dans
tout le Coran, sans filtre ; 20 000 tirages, graine 20261113) :
- unité texte × sourate (M-04) : 17 tirés sur 39, 3 objets distincts observés, 8,9 attendus, p < 0,001 ;
- unité texte distinct : 7 tirés sur 27, 3 observés, 5,7 attendus, p = 0,006.
La clôture ne vient donc pas seulement de la répétition des formules. Points à fixer avant tout usage :
l'unité ; le choix des remplissages comparés (après `لَا يُحِبّ` on trouve aussi `كُلّ`, `مَن`, `ٱللَّه`) ;
la correction sur tout le catalogue et la confirmation sur l'autre moitié des sourates.
Par ailleurs, `جزء` dans SPEC.md est le **bloc identique** (2 mots consécutifs au moins, répétés).
**Précision de l'auteur (2026-11-15)** : dans son document, الجزء peut être le bloc identique, le bloc différent
ou le bloc المتشابه ; « c'est juste une façon de voir », dont il ne sait pas si elle est pertinente. La « zone
de différence » proposée par Fable est donc un جزء au sens de l'auteur (le bloc différent).

### M-11 — Compter les changements (zones) au lieu des opérations (2026-11-15, ouverte)
Origine : la mesure des carrés (M-10) a montré que deux paires « à deux opérations » sur trois ne portent qu'un
seul changement ; Fable propose de compter des zones de différence (un جزء différent, au sens de l'auteur).
Une paire est minimale aujourd'hui si elle a 1 ou 2 **opérations** (M-01) ; or un seul changement peut faire
plusieurs opérations (`لَهم أَجْر غَيْر مَمْنُون → أُولَٰئِك هُم خَيْر ٱلْبَرِيَّة`, 41:8 / 98:7 : 4 opérations, 1 bloc,
paire exclue). Mesure à la demande de l'auteur ; page `sorties/2026-11-15_M-11_zones.html` ; scripts dans le
dossier de travail de la session ; segments souples ; mêmes règles d'admission (60 % ou inclusion) ; hasard :
10 tirages, graine 20261113.

Deux façons de compter les zones : **milieu** (un ajout ou un retrait collé à un autre changement fait une seule
zone ; deux remplacements sur deux cases voisines restent deux zones) ; **stricte** (tout ce qu'aucune case
fixe ne sépare fait une seule zone).

| | lot 1 (actuel) | sans filtre de longueur | zones (milieu) | zones (stricte) |
|---|---|---|---|---|
| Paires A (hasard, moyenne) | 1 504 (18,5) | 1 626 (18,7) | 2 546 (51,9) | 2 610 (52,5) |
| Paires B (hasard, moyenne) | 609 (46,5) | 742 (51,4) | 794 (80,0) | 794 (80,0) |

Constats (statut ملاحظ) :
- **Un second filtre caché**, hérité de la v2 : une paire est écartée si ses deux textes diffèrent de plus de
  6 cases en longueur (`variations.scan`, `max_ops × 3`), même avec une seule opération. Le lever fait entrer
  122 paires A et 133 B, presque toutes des formules courtes prises dans un long texte
  (`و أُولَٰئِك هُم ٱلْمُفْلِحُون` dans 7:157) : ce filtre protégeait, sans le dire, contre ces inclusions.
- Avec les zones (milieu), 972 paires de plus (3 à 8 opérations, en 1 ou 2 zones), et le hasard reste bas
  (2,0 % en A, 10,1 % en B). Des متشابهات connues entrent : 41:8 / 98:7, 14:21 / 40:47 ; avec les zones strictes
  aussi 2:35 / 7:19 et 2:57 / 7:160.
- Mais une zone n'a pas de taille, comme une opération (M-07) : avec l'admission par inclusion, une formule
  courte dans un long texte entre aussi (7:185 / 42:49 ; 13:16 / 17:55).
- Strict et milieu diffèrent peu (64 paires A) ; strict fond deux cases voisines en un seul changement, ce
  qui fait disparaître les carrés verbe × objet (`لَا يُحِبّ ٱلظَّٰلِمِين`).

**Question pour l'auteur** : (1) compter les changements par zones, et lesquelles (milieu ou strictes) ?
(2) garder une limite de longueur, ou la remplacer par une règle explicite sur les inclusions (par exemple :
inclusion admise seulement si le texte court a au moins 5 cases, ou si la zone ajoutée est plus courte que
le texte commun) ? **Défaut en attendant** : rien ne change (opérations, filtre de 6 cases).

**Décision de l'auteur (2026-11-15)** : on compte les changements par **zones « milieu »**. Reste ouvert : le
critère d'admission d'une paire (60 % + inclusion + filtre de longueur aujourd'hui ; proposition de Fable :
« la partie commune au moins aussi longue que ce qui change » ; l'auteur doute qu'un critère de longueur soit
bon et demande si le critère principal peut être l'existence d'une partie commune).

### M-12 — Filtre « la grammaire décide » (2026-11-15, réglée)
Proposé dans `../docs/CONCEPTION_2026-11-14.md` (étape 5) : quand l'annotation montre que la langue impose
l'option (`كَان … شَهِيدا`), la règle serait marquée مفسر نحويا et sortie du compte des choix.
**Décision de l'auteur** : ces liens sont **marqués**, pas retirés ; les comptes sont donnés avec et sans eux
(règle 4 : aucune catégorie grammaticale n'entre dans l'analyse des niveaux 1 à 5 ; la marque est une
information à côté, pas un filtre). À coder au lot 3.

Mesure du critère d'admission (2026-11-15, segments souples, zones « milieu », hasard 10 tirages, graine 20261113 ;
scripts dans le dossier de travail de la session) :

| Critère | Paires A (hasard) | Paires B (hasard) | 7:185 / 42:49 | 13:16 / 17:55 | 16:11 / 13:3 |
|---|---|---|---|---|---|
| actuel : 60 % ou inclusion | 2 546 (52) | 794 (80) | gardée | gardée | gardée |
| Fable : commun ≥ ce qui change (= 50 % du plus long) | 4 982 (202) | 670 (87) | écartée | gardée | gardée |
| auteur : un bloc commun ≥ 4 mots, rien sur la différence | 7 234 (55) | 211 (2) | écartée | écartée | écartée |
| bloc ≥ 4 (≥ 3 en B) + Fable | 2 658 (6) | 670 (87) | écartée | écartée | **écartée** |

Partie commune seule, sans zones : paires de textes qui partagent une suite identique d'au moins 2 mots :
653 490 (hasard 509 468, 78 %) ; 3 mots : 45 690 (6 515, 14 %) ; 4 mots : 10 417 (51, 0,5 %) ; 5 mots : 4 071 (2).
Constat : la partie commune n'a de sens qu'à partir de 4 mots ; elle prouve alors que le partage n'est pas
fortuit, mais pas que les textes se ressemblent (`و قَال ٱلَّذِين كَفَرُوا …` suivi de deux suites sans rapport).
Le bloc de 4 mots écarte aussi l'exemple du document 16:11 / 13:3 (le changement au milieu coupe le bloc en 3 + 2).

### M-13 — Le sac de mots : partage, ordre, dispersion, zones (2026-11-16, protocole fixé avant calcul)
Origine : discussion de l'auteur avec Fable sur le critère d'admission (M-11). L'auteur propose de partir des
**mots communs, quelle que soit leur place** (au moins 4 mots, « 4 et plus »), puis de regarder leur ordre et
leur distribution dans les deux textes, puis la logique de variation, sans comparer d'avance le commun et le
différent. Fable ajoute : poids selon la rareté, noter un degré au lieu d'admettre, commun compté en mots
identiques seulement. Mesure à la demande de l'auteur (« oui tu mesures »), hors du code de l'étude.

Constat préalable (vérifié dans `etude/pairs.py`) : le « commun » du comparateur compte aussi les mots
semblables (E1–E3), déjà comptés comme changements. Recompté en mots identiques (E0) seulement :
16:11 / 13:3 garde 5 sur 6, 13:16 / 17:55 tombe à 3 sur 8 (moins que ce qui change).

**Protocole, fixé avant le calcul** (segments souples ; unité = texte distinct, 9 567 textes ; hasard : mots
mélangés entre les textes, longueurs gardées, graine 20261113, 10 tirages) :
1. **Partage** : S = formes distinctes communes aux deux textes ; paire retenue si |S| ≥ 4. Deux versions : avec
   et sans la واو de conjonction (forme prise dans les données, mot à part par D-02). Comptes réels et hasard par
   tranche de longueur du plus long texte : 4–6, 7–10, 11–15, 16–25, 26 et plus.
2. **Rareté** : poids d'une forme = −log2(ses occurrences / toutes les occurrences du Coran) ; score d'une paire
   = somme des poids de S. Pour chaque tranche, seuil = le plus petit score entier où le hasard ne dépasse pas
   5 % du réel (on donne aussi 1 %).
3. **Ordre et dispersion** (sur les paires retenues sans واو ; échantillon fixe de 50 000 paires si elles sont
   plus nombreuses) : chaque texte est réduit aux mots de S ; part dans le même ordre = plus longue sous-suite
   commune / Σ min(occurrences dans A, dans B) ; « même ordre » si cette part vaut 1. Les mots de S sont
   **groupés** dans un texte si rien d'autre ne s'intercale entre le premier et le dernier, **dispersés**
   sinon ; trois cas : groupés dans les deux, dispersés dans un seul, dispersés dans les deux. Deux contrôles,
   un mélange par paire : (a) mots mélangés dans chaque texte ; (b) mélange par couples de mots voisins (le
   texte coupé en morceaux de deux mots depuis le début, les morceaux mélangés). Résultat : part « même ordre »
   selon |S| (4, 5, 6, 7, 8 et plus) et selon le cas.
4. **Degré et zones** (même échantillon) : alignement du comparateur ; commun = mots identiques (E0) ; zones
   « milieu » (M-11) ; degré = commun / plus long texte (et / plus court : 1 = inclusion). Hasard : jusqu'à
   5 000 paires retenues par tirage, comptes ramenés au total. Tableau par degré (0–0,25, 0,25–0,5, 0,5–0,75,
   0,75–1) × zones (1, 2, 3, 4 et plus).
On suit à chaque étape 16:11 / 13:3, 13:16 / 17:55, 41:8 / 98:7, 7:185 / 42:49, 14:21 / 40:47, 2:35 / 7:19.

Précisions de l'auteur (2026-11-16) : « 4 mots et plus » ; « dispersés » s'entend dans les deux textes, pas dans
un seul ; demande s'il faut mettre la واو hors du compte, ce que devient لَآيَة / لَآيَات et ce que devient
l'inclusion. Les trois cas (groupés dans les deux, dispersés dans un seul, dispersés dans les deux) sont donnés
séparément, et la واو est mesurée avec et sans.

**Résultats** (page `sorties/2026-11-16_M-13_sac.html` ; scripts `sac1.py`, `sac1b.py`, `sac2.py`, `page_m13.py` dans
le dossier de travail de la session ; statut ملاحظ) :
1. Partage de 4 mots ou plus, réel (hasard, moyenne) par longueur du plus long texte :

   | | 4–6 | 7–10 | 11–15 | 16–25 | 26 + |
   |---|---|---|---|---|---|
   | avec واو | 646 (5,6) | 5 699 (623) | 26 260 (8 134) | 70 086 (36 307) | 35 465 (31 282) |
   | sans واو | 373 (0,6) | 2 089 (40) | 6 575 (837) | 17 253 (5 413) | 10 705 (8 028) |

   Avec la واو, le partage ne dit plus rien au-delà de 10 mots ; sans elle, il reste parlant jusqu'à 10 mots,
   puis le hasard monte avec la longueur (mots fréquents).
2. Rareté (sans واو) : seuils trouvés 0, 0, 29, 36, 51 bits ; **10 974 paires** gardées à hasard ≤ 5 %, contre
   5 035 avec le compte simple (seuils 4, 4, 5, 6, 9 mots ; le compte avance par mots entiers, son hasard au
   seuil est souvent sous 5 %). La rareté sépare mieux, surtout pour les textes longs.
3. Ordre (10 974 paires) : tous les mots communs dans le même ordre — groupés dans les deux 96 % (mélange 4 %,
   couples 17 %), dispersés dans un seul 81 % (3 %, 10 %), **dispersés dans les deux 62 % (2 %, 7 %)** ; 6 234 paires
   dispersées dans les deux. Un ordre différent vient le plus souvent d'un mot fréquent placé ailleurs (مِن),
   rarement de l'inversion d'un bloc.
4. Part des mots identiques (du plus long) : < 25 % : 602 (hasard 64) ; 25–50 % : 7 181 (338) ; **50 % et plus :
   3 191 (17)**. Au-dessus de 50 %, des variations d'un même texte ; au-dessous, des formules partagées par des
   textes différents (`ٱلَّذِين ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت` dans 18:30 / 22:14). Parmi les 3 191 : 1 zone 1 252,
   2 zones 1 237, 3 zones 553, 4 et plus 149, hasard presque nul partout ; des paires connues ont 3 ou 4 zones
   (2:35 / 7:19, 2:136 / 3:84).
5. Inclusions : 525 paires où tout le texte court est dans le long (part du plus court = 100 %), dont 378 d'un
   seul bloc : un cas du degré, sans règle à part.
6. Paires suivies : 16:11 / 13:3 entre (5 mots communs, dispersés dans les deux, même ordre, 83 %, 1 zone) ;
   41:8 / 98:7, 14:21 / 40:47, 2:35 / 7:19 entrent ; 13:16 / 17:55 et 7:185 / 42:49 n'entrent pas (2 mots communs
   hors واو). لَآيَة / لَآيَات n'est pas un mot commun : c'est le contenu de la zone, décrit à l'étape de la logique
   de variation (code E du comparateur).

**Proposition pour M-11** (à trancher par l'auteur) : porte d'entrée = sac de mots sans واو, pesé par la rareté,
seuil fixé par le hasard selon la longueur ; puis, notés sans plafond ni rejet : le cas (groupés / dispersés),
la part dans le même ordre, la part des mots identiques (du plus long et du plus court) et le nombre de zones.
Les seuils d'affichage (par exemple 50 % de mots identiques pour les « variations d'un même texte ») sont des
paramètres, avec le hasard par tranche à côté. **Défaut en attendant** : rien ne change dans le code de l'étude.

### M-14 — Mots fréquents comptés seulement dans une structure commune (2026-11-16, protocole fixé avant calcul)
Origine : l'auteur doute de la porte d'entrée M-13 (retirer la واو, peser par la rareté) et propose : les حروف
ne comptent parmi les 4 mots que s'ils sont pris dans une structure commune ; de même pour les mots à racine très
fréquents, identifiés statistiquement. ٱللَّه n'était pas exclu en M-13 (poids faible : 5,2 bits) ; il a une
racine dans l'annotation.

**Protocole, fixé avant le calcul** (segments souples ; 9 567 textes distincts ; hasard : mots mélangés entre les
textes, graine 20261113, 10 tirages ; la واو est traitée comme les autres حروف, plus mise à part) :
- **Mot fréquent** : présent dans au moins s des textes, s = 5 %, 2 % ou 1 % (12, 41 ou 88 formes ; liste prise
  sur le texte réel et gardée pour le hasard).
- **حرف** = mot sans racine dans l'annotation (notion de racine du document).
- **Deux variantes** : (R) les حروف et les mots fréquents à racine sont « surveillés » ; (F) seuls les mots
  fréquents sont surveillés, racine ou non.
- **Structure commune** : suite d'au moins 2 mots identiques, dans le même ordre, présente dans les deux textes.
  Un mot surveillé commun ne compte que s'il est pris dans une telle suite ; un autre mot commun compte toujours.
  Une forme compte une fois.
- **Entrée** : au moins 4 mots comptés. Réel et hasard par tranche de longueur du plus long texte (4–6, 7–10,
  11–15, 16–25, 26 et plus). Si le hasard dépasse 5 % dans une tranche, on donne aussi le plus petit nombre de
  mots comptés où il ne dépasse pas 5 %, et les paires gardées.
- **Repère** : la porte M-13 (rareté, sans واو : 10 974 paires à hasard ≤ 5 %) ; recouvrement des paires gardées.
- **Ordre et dispersion** (paires gardées, mots comptés) : mêmes définitions et contrôles qu'en M-13.
- Paires suivies : 16:11 / 13:3, 41:8 / 98:7, 14:21 / 40:47, 2:35 / 7:19, 2:136 / 3:84, 13:16 / 17:55, 7:185 / 42:49.

**Résultats** (page `sorties/2026-11-16_M-14_structure.html` ; scripts `m14.py`, `m14b.py` dans le dossier de travail
de la session ; statut ملاحظ) :

| Variante (mots surveillés) | Paires, 4 mots comptés ou plus (hasard) | Gardées à hasard ≤ 5 % | Nombre requis par tranche |
|---|---|---|---|
| R 5 % (462) | 19 900 (413 ; 2,1 %) | 17 997 | 4 / 4 / 4 / 4 / 5 |
| **R 2 % (472)** | **18 232 (237 ; 1,3 %)** | **18 232** | **4 partout** |
| R 1 % (495) | 17 690 (189 ; 1,1 %) | 17 690 | 4 partout |
| F 5 % (12) | 23 372 (1 352 ; 5,8 %) | 13 571 | 4 / 4 / 4 / 5 / 6 |
| F 2 % (41) | 19 068 (368 ; 1,9 %) | 17 166 | 4 / 4 / 4 / 4 / 5 |
| F 1 % (88) | 17 976 (217 ; 1,2 %) | 17 976 | 4 partout |
| repère M-13 (rareté, sans واو) | — | 10 974 | seuils en bits |

- La règle de l'auteur sépare mieux du hasard que la rareté : plus de paires (18 232 contre 10 974) avec moins de
  hasard (1,3 % contre 5 %), et le seuil de 4 mots tient dans toutes les tranches (R 2 %, R 1 %, F 1 %) : ni bits ni
  seuil par longueur. R 2 %, tranche par tranche : 0 %, 0,2 %, 0,6 %, 1,4 %, 3,6 %.
- R et F donnent presque la même chose à 1–2 % (presque tous les حروف sont fréquents) ; à 5 %, F laisse passer les
  mots à racine assez fréquents (قَال، ٱلْأَرْض…) et le hasard monte.
- Ordre (R 2 %) : même ordre — groupés dans les deux 98 % (mélange 3 %, couples 22 %), dispersés dans un seul 88 %
  (5 %, 18 %), dispersés dans les deux 66 % (5 %, 12 %) ; 10 479 paires dispersées dans les deux.
- Paires suivies : 16:11 / 13:3 (5 mots comptés, grâce au bloc `إِنّ فِى ذَٰلِك`), 41:8 / 98:7, 14:21 / 40:47,
  2:35 / 7:19, 2:136 / 3:84 entrent dans les six variantes ; 13:16 / 17:55 et 7:185 / 42:49 restent dehors (3).
- Ce qui entre en plus : surtout des formules prises dans des textes différents (`يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا لَا`,
  `مُلْك ٱلسَّمَٰوَٰت و ٱلْأَرْض`), que le degré (M-13) sépare des variations.
- **Ce qui sort, à regarder** : des متشابهات courtes où un mot surveillé a changé de voisin et ne compte plus :
  `إِنّ ٱللَّه لَا يُحِبّ مَن …` / `إِنّ ٱللَّه لَا يَهْدِى مَن …` (4:107 / 40:28 : مَن isolé, 3 mots comptés),
  `ٱللَّه يَبْدَؤُا ٱلْخَلْق ثُمّ يُعِيده` / `يُبْدِئ ٱللَّه ٱلْخَلْق ثُمّ يُعِيده` (10:34 / 29:19). Pour les textes courts,
  le hasard est nul à 4 mots (0 en 4–6, 5 sur 2 448 en 7–10) : un seuil de 3 y serait peut-être possible ; non
  mesuré (hors protocole), à fixer d'avance si l'auteur le demande.

**Question pour l'auteur** : adopter comme porte d'entrée « 4 mots comptés, les حروف et les mots fréquents (2 %) ne
comptant que dans une structure commune » (R 2 %) ? Et mesurer un seuil de 3 pour les textes courts ?
**Défaut en attendant** : rien ne change dans le code de l'étude.

### M-15 — Seconde porte, mots sans racine seuls, blocs, vues, moitiés (2026-11-16, protocole fixé avant calcul)
Origine : vision d'ensemble de Fable (`VISION_PAIRES_2026-11-16`, trois étages : porte, fiche, vues) et constat
vérifié : la porte M-14 (seuil 2 %) ne garde que 1 213 des 2 113 paires du lot 1 (B : 115 sur 609) ; elle perd
les clôtures courtes (`و هُو ٱلسَّمِيع ٱلْعَلِيم / … ٱلْبَصِير`, 3 mots comptés). Précision de vocabulaire : ce que
M-14 appelait حرف est le **mot sans racine** dans l'annotation (ذَٰلِك، ٱلَّذِين، هُم en font partie). L'auteur
demande si les chiffres portent sur tout le Coran : oui, tous les chiffres de M-10 à M-14 portent sur les 114
sourates ; aucune moitié n'a encore été mise à part.

**Protocole, fixé avant le calcul** (segments souples ; hasard : mots mélangés entre les textes, longueurs
gardées, graine 20261113, 10 tirages) :
1. **Porte 2** : le texte le plus court a au moins 4 mots ; l'alignement du comparateur donne **une seule zone**
   (« milieu »), sans déplacement (O3), et au moins 3 mots identiques ; tout le reste est donc identique et à
   la même place. Réel et hasard par tranche de longueur du plus court texte (4, 5, 6, 7–10, 11 et plus).
2. **Porte 1, variante « mots sans racine seuls »** (aucun seuil de fréquence ; ٱللَّه compte librement),
   comparée à la variante M-14 « mots sans racine + mots présents dans 2 % des textes ».
3. **Blocs de mots surveillés** : parmi les paires de la porte 1 (2 %), celles qui n'atteignent plus 4 mots si
   l'on ne compte un mot surveillé que dans une suite commune contenant au moins un mot non surveillé ; réel et
   hasard. Elles restent dans la porte ; elles reçoivent une marque.
4. **Union des portes 1 (2 %) et 2** : ce qu'elle garde du catalogue du lot 1, par niveau et longueur.
5. **Fiche et vue « variation d'un même texte »** sur l'union : part des mots identiques (E0) du plus long texte
   ≥ 50 % ; nombre de zones ; réel et hasard ; recouvrement avec la même vue en M-13 (3 191 paires).
6. **Moitiés** : les 114 sourates tirées en deux moitiés de 57 (graine 20261113) ; un texte appartient à une
   moitié s'il y a au moins une occurrence. Dans chaque moitié, refaire 1, 4 (sans le lot 1) et 5 avec son propre
   hasard. Les seuils (4 mots, 2 %, 50 %) ont été choisis sur tout le Coran : c'est une vérification de
   stabilité, pas une confirmation à l'aveugle.

**Résultats** (page `sorties/2026-11-16_M-15_portes.html` ; scripts `m15.py`, `m15b.py` dans le dossier de travail
de la session ; statut ملاحظ) :
1. **Porte 2** (une zone, le reste identique) : 9 461 paires, hasard 391 (4,1 %). Par longueur du plus court :
   4 mots 1 197 (9,9 %), 5 : 2 155 (4,7 %), 6 : 1 652 (4,1 %), 7–10 : 3 261 (2,7 %), 11 et plus : 1 196 (1,4 %). Elle
   fait aussi entrer des cadres à grand trou (`قُل … إِن كُنتُم صَٰدِقِين`, 3:168 / 10:38), que le degré met en bas.
2. **Mots sans racine seuls** (sans seuil de fréquence) : 23 621 paires, hasard 960 (**4,1 %**), contre 18 232 et
   1,3 % avec la liste à 2 %. Le résultat n'est pas égal : les mots à racine fréquents (ٱللَّه…) font monter le
   hasard surtout dans les textes longs (16–25 mots : 4,0 % contre 1,4 %). La liste à 2 % reste meilleure.
3. **Blocs de mots surveillés** : 6 867 des 18 232 paires de la porte 1 n'atteignent 4 mots que par des suites
   faites seulement de mots surveillés ; elles portent presque tout le hasard de la porte (232 sur 237). Hors
   d'elles : 11 365 paires, hasard 5. La réserve de Fable est fondée : la marque est nécessaire.
4. **Catalogue du lot 1** (2 113 paires) : porte 1 1 213, porte 2 1 710, **union 1 975** (A 5 mots 591 / 654,
   A 6 : 314 / 362, A 7 + : 487 / 488, B : 583 / 609). Restent dehors surtout des paires courtes à deux zones
   (`إِنّ ٱللَّه بِمَا تَعْمَلُون بَصِير / و ٱللَّه بِمَا تَعْمَلُون عَلِيم`, `و ٱللَّه لَا يُحِبّ ٱلْفَسَاد / إِنّ ٱللَّه لَا يُحِبّ ٱلْمُفْسِدِين`).
5. **Union et vue** : 25 100 paires, hasard 628 (2,5 %). Part des mots identiques : < 25 % 6 078 (3,8 %), 25–50 %
   13 846 (2,3 %), 50–75 % 4 203 (1,8 %), ≥ 75 % 973 (0,9 %). Avec la porte 2, le hasard baisse régulièrement : il
   n'y a plus de coupure nette à 50 % (en M-13 : 4,7 % puis 0,5 %). Vue « variation » (≥ 50 %) : 5 176 paires,
   hasard 84 (1,6 %) ; 1 zone 3 082, 2 zones 1 451, 3 zones 504, 4 et plus 139 ; elle garde 2 877 des 3 191 paires
   de la vue M-13.
6. **Moitiés** (A : 5 315 textes, B : 4 526) : hasard de la porte 1 1,5 % / 1,0 % (tout : 1,3 %) ; porte 2 3,8 % /
   3,7 % (4,1 %) ; vue ≥ 50 % 1,4 % / 1,6 % (1,6 %). Les taux tiennent dans chaque moitié.

**Questions pour l'auteur** : (1) adopter les trois étages (porte, fiche, vues) ; (2) porte = union de la porte 1
(4 mots comptés ; mots sans racine et mots présents dans 2 % des textes comptés seulement dans une suite commune)
et de la porte 2 (une zone, le reste identique, plus court ≥ 4 mots) ; marques sur la fiche : « par des suites de
mots surveillés seulement », niveau B ; (3) les paires courtes à deux zones (138 paires du lot 1 hors de l'union) :
les laisser dehors, ou ouvrir la porte 2 à deux zones (à mesurer) ; (4) M-08 : réseau, noyaux pour l'affichage.
**Défaut en attendant** : rien ne change dans le code de l'étude.

### M-16 — Décisions de l'auteur et lot 1 bis (2026-11-17)
**Décisions de l'auteur (2026-11-17)** :
- les **trois étages** sont adoptés : porte (quelles paires on examine), fiche (tout est noté, rien n'est rejeté),
  vues (tris de la table ; seuils en paramètres ; hasard à côté). La règle de M-07 (60 %, inclusion) et le filtre
  caché de 6 cases ne sont plus des règles d'admission ;
- la **porte** est l'union de la porte 1 (4 mots comptés ; un mot surveillé ne compte que dans une suite commune
  d'au moins 2 mots) et de la porte 2 (une zone, le reste identique, plus court ≥ 4 mots, au moins 3 mots
  identiques) ; mots surveillés = mots sans racine dans l'annotation + mots présents dans au moins 2 % des textes ;
- **M-08 : le réseau** ; les noyaux ne servent plus qu'à l'affichage ;
- les **notions nouvelles** sont validées (règle 4) : porte, mot commun, mot sans racine, mot surveillé, suite
  commune, zone, degré, fiche, vue.

**Décision 3 (les 138 paires courtes à deux zones), proposée par Claude Code à la demande de l'auteur** : ces
paires portent deux changements à la fois (`إِنّ ٱللَّه … بَصِير / و ٱللَّه … عَلِيم`) ; ce sont les diagonales des
carrés du réseau (M-10), donc utiles pour les changements liés. Proposition : la porte 2 accepte aussi **deux
zones si chacune ne touche qu'un mot de chaque côté** (un mot remplacé, ajouté ou retiré), le reste identique,
au moins 3 mots identiques ; ces paires portent la marque « deux zones ». **Critère fixé avant le calcul** :
elles entrent si leur hasard ne dépasse pas 10 % (le taux déjà accepté pour la porte 2 à 4 mots) ; sinon elles
restent dehors et la question revient à l'auteur.

**Lot 1 bis : ce qui sera fait.** Nouveau module `etude/portes.py` : mots surveillés, porte 1, porte 2, fiche de
chaque paire (mots communs, mots comptés, suites communes, ordre, groupés ou dispersés, zones et leur contenu,
degré du plus long et du plus court, inclusion, niveau, poids, marques), hasard par porte et par tranche de
longueur, vues « variation d'un même texte » (degré ≥ 50 %) et « formule partagée » (degré < 50 %), pour les deux
découpages. L'ancien recensement (M-07) reste calculé tant que le lot 2 n'est pas refait sur la vue
« variation » (lot 2 bis) : ses pages sont marquées « ancien ». Les chiffres de M-06, M-07 et M-09 deviendront
caducs au lot 2 bis.

**Tests fixés avant le code** (comportements) : un mot surveillé isolé ne compte pas, un mot surveillé pris dans
une suite commune compte ; les mots sans racine et ٱللَّه sont surveillés ; 16:11 / 13:3, 41:8 / 98:7, 2:35 / 7:19,
2:136 / 3:84 entrent ; 2:7 / 3:188 (`و لَهم عَذَاب …`) entre par la porte 2 seulement ; 13:16 / 17:55 et
7:185 / 42:49 n'entrent pas ; chaque paire de la porte a une fiche complète ; le hasard est reproductible.

### M-17 — Défaut du comparateur corrigé : un mot apparié deux fois (2026-11-17, réglé)
Trouvé par un test du lot 1 bis (une fiche avait plus de mots identiques que son texte court n'a de mots). Dans
`etude/pairs.py` (`_maximal_blocks`, copié de la v2), quand le début d'une suite identique était déjà pris par une
suite plus longue, la fonction contrôlait la partie libre mais enregistrait la suite entière : un mot du second
texte pouvait être apparié deux fois, ce qui créait une fausse inversion (O3). Exemple : 4:22 / 17:32
(`إِنّه كَان فَٰحِشَة و مَقْتا و سَاء سَبِيلا` / `… و سَاء سَبِيلا`) : avant O3 + O1, après un seul ajout. Corrigé dans la
copie de l'étude seulement (la v2 n'est pas touchée). Effet : l'ancien recensement est inchangé (1 504 / 609 ;
versets 277 / 76) ; le socle passe de 951 à 952 paires à une opération (test mis à jour avec la raison) ; les
mesures M-13 à M-15 utilisaient l'ancien comparateur : quelques degrés et zones y étaient faux (paires à plus de
deux opérations), d'où de petits écarts avec les chiffres du lot 1 bis.

**Lot 1 bis : résultats** (code de ce commit ; pages `portes_*.html`, `vue_variation_*.html`, `vue_formule_*.html` ;
tables `fiches_*.csv` ; 34 tests verts, dont 12 nouveaux) :

| | segments souples | versets |
|---|---|---|
| mots surveillés | 472 | 483 |
| paires (fiches) | 25 100 (hasard 628 ; 2,5 %) | 39 422 (hasard 1 980 ; 5,0 %) |
| porte 1 seulement / porte 2 seulement / les deux | 15 638 / 6 868 / 2 594 | 36 597 / 1 811 / 1 014 |
| vue « variation » (≥ 50 % identiques) | 5 177 (hasard 84 ; 1,6 %) | 1 372 (hasard 12 ; 0,8 %) |
| vue « formule » | 19 923 (2,7 %) | 38 050 (5,2 %) |
| marque « par suites surveillées » | 6 867 (hasard 232) | 23 618 (hasard 1 824) |
| inclusions | 667 | 118 |
| deux zones (porte 2 élargie) | hasard 21,9 % : **écartées** | hasard 28,2 % : **écartées** |

- **Décision 3** : le critère fixé avant le calcul (hasard ≤ 10 %) n'est pas rempli : 21,9 % (segments), 28,2 %
  (versets). Les paires à deux zones d'un mot restent hors de la porte (`porte2_deux_zones` reste dans les
  paramètres ; le calcul l'essaie puis l'écarte). La question revient à l'auteur (A_TRANCHER).
- Porte 2 seulement, textes de 4 mots : hasard 11,4 % (segments) — c'est le niveau B, marqué.
- **Versets** : la porte 1 laisse plus de hasard (5,4 % pour les versets de 11 mots et plus ; marque « par suites
  surveillées » : 7,7 %) : les versets sont longs et partagent plus de suites de mots surveillés. La vue
  « variation » reste propre (0,8 %). À regarder au lot 2 bis ; aucun seuil n'est changé.
- Le lot 2 travaille encore sur l'ancien recensement (M-07) ; ses pages et l'ancienne liste de paires sont
  marquées « ancien ». Le lot 2 bis refera groupes, cadres et réseau sur la vue « variation ».

### M-18 — Réponses de l'auteur au lot 1 bis ; lot 2 bis (2026-11-17)
**Décisions de l'auteur** :
- les paires à deux zones d'un mot (hasard 21,9 %) vont dans une **liste à part**, avec leur hasard, sans entrer
  dans la porte ni dans les comptes ;
- **versets** : on peut tolérer un hasard plus élevé à la porte ; ce qui prime est l'analyse et la vue des versets.
  Avis de Claude Code : d'accord, parce que la porte ne conclut rien et que chaque fiche porte le hasard de sa
  tranche ; la vue « variation » des versets reste propre (0,8 %). La tolérance ne vaut pas pour les résultats
  du lot 3 : une règle reste comparée au hasard avant d'être présentée.
- l'auteur demande à continuer dans l'ordre : lot 2 bis.

**Question de l'auteur : un mot commun répété, seul dans un texte ou dans les deux, pris ou non dans un جزء, fréquent
ou non.** Ce que fait le code aujourd'hui :
- un mot **non surveillé** commun compte une fois, qu'il soit seul ou dans une suite, dans un texte ou dans les deux ;
- un mot **surveillé** commun compte une fois si au moins une de ses occurrences est prise dans une suite commune
  aux deux textes ; s'il est seul partout, il ne compte pas ; une occurrence seule de plus ne change rien au compte ;
- mais l'**ordre** et la **disposition** de la fiche prennent toutes les occurrences des mots comptés : une
  occurrence seule d'un mot surveillé (مِن ailleurs dans le texte) peut faire baisser l'ordre et rendre les mots
  « dispersés » ;
- la **part des mots identiques** et les **zones** viennent de l'alignement du comparateur, qui apparie aussi les
  mots surveillés isolés : c'est la ressemblance des deux textes entiers.
**Proposition (M-18, à trancher)** : pour l'ordre et la disposition, ne garder d'un mot surveillé que ses occurrences
prises dans une suite commune. **Défaut en attendant** : le calcul actuel.

**Question de l'auteur : les groupes font-ils toujours partie de l'analyse ?** Oui, comme parties du réseau (M-08) :
un groupe est un ensemble de textes reliés de proche en proche par des paires de la vue « variation » ; le réseau
(flèches, axes, carrés) s'y lit ; les noyaux ne servent qu'à afficher un grand groupe en matrices lisibles. Mesure
préalable : sur la vue « variation » (segments), 744 groupes, dont un de 807 textes ; 3 082 paires à une zone (les
flèches).

**Lot 2 bis : résultats** (pages `reseau_*.html`, `groupes_*.html`, `cadres_*.html`, `deux_zones_*.html` ; tables
`carres_*.csv`, `deux_zones_*.csv` ; 39 tests verts) :

| | segments souples | versets |
|---|---|---|
| liste à part « deux zones » (hors porte) | 409 paires (hasard 21,9 %) | hasard 28,2 % |
| groupes (vue « variation ») | 744, 3 083 textes ; le plus grand : 807 | 438, 1 307 textes ; le plus grand : 109 |
| noyaux (affichage) | 920 (35 groupes découpés) | 472 |
| cadres de 3 cases et plus | 706 (704 au-dessus du hasard) | 409 (408) |
| textes retrouvés par un cadre hors de tout groupe | 517 | 464 |
| flèches (paires à une zone, deux sens) | 5 846 ; 2 929 places de changement | 981 |
| carrés | 1 925 dans 84 groupes : 230 fermés (202 segment, 28 verset), 1 695 ouverts | 96 : 4 fermés, 92 ouverts |

- Le groupe de 807 textes porte à lui seul 1 430 carrés : c'est le réseau des formules du type
  `إِنّ ٱللَّه عَلَى كُلّ شَىْء قَدِير` / `… شَهِيد` / `و ٱللَّه …`. Ses noyaux (affichage) restent lisibles un par un.
- **Corrections en chemin** : (1) l'aligneur des matrices rangeait un mot ajouté dans une colonne de même forme
  sans garder l'ordre des mots (2 lignes sur 3 083, grand groupe) : la colonne de même forme n'est plus choisie
  que si elle vient après les mots déjà placés ; (2) le test de l'exemple `إِنّ فِى ذَٰلِك` (lot 2) vérifiait une
  matrice de noyau ; le noyau de 13:3 compte maintenant 22 textes et sa matrice range la 4e case parmi les cases
  libres. Les noyaux n'étant plus qu'un affichage (M-08), le test vérifie désormais l'alternance dans le réseau :
  13:3 → 16:11 est une flèche qui ne change que la 4e case (cherché par référence, sans littéral arabe).
- Les chiffres du lot 2 sur l'ancien recensement (551 groupes, 598 noyaux) sont caducs, comme ceux de M-06, M-07
  et M-09. L'ancien recensement reste calculé (page « ancien recensement ») ; il ne sert plus qu'à la comparaison.
- Aucun test statistique sur les carrés : ils seront comparés au hasard à l'échelle d'un cadre au lot 3 (M-10).

### M-19 — Suite « ancrée ou de 3 mots » (2026-11-17, protocole fixé avant calcul)
Origine : relecture des deux règles de la porte 1 par une autre session (Claude Opus), relayée par l'auteur. Une
suite commune faite seulement de mots surveillés (`و مَا`, `و لَا`) prouve peu : les 6 867 paires qui n'entrent que
par de telles suites portent presque tout le hasard de la porte 1 (232 sur 237). Comptage préalable : 91 % d'entre
elles tombent dans la vue « formule » ; 613 sont dans la vue « variation » (489 par la seule porte 1). Proposition
mesurée : une suite commune fait compter ses mots surveillés si elle contient un mot non surveillé **ou** si elle a
au moins 3 mots (`إِنّ فِى ذَٰلِك` reste ; `و مَا` seul ne compte plus). Rectification de lecture : le « 78 % » de M-11
est le rapport hasard / réel des paires qui partagent une suite de 2 mots, pas une part des paires.

**Protocole, fixé avant le calcul** (porte du lot 1 bis, paires à deux zones hors porte ; hasard : graine
20261113, 10 tirages ; segments et versets) : les deux règles sont calculées avec le même code ; on compare la porte 1
(paires, hasard), l'union des portes, la vue « variation » (paires, hasard), les paires de la vue « variation »
perdues, le catalogue du lot 1 gardé, et les paires suivies (16:11 / 13:3, 41:8 / 98:7, 2:35 / 7:19, 2:136 / 3:84,
2:7 / 3:188 entrent ; 13:16 / 17:55, 7:185 / 42:49 restent dehors).
**Critère d'adoption, fixé avant le calcul** (segments) : (a) le hasard de la porte 1 baisse d'au moins un tiers ;
(b) la vue « variation » perd au plus 2 % de ses paires ; (c) les paires suivies se comportent comme attendu. Si
les trois sont remplis, la précision est proposée à l'auteur ; sinon la règle actuelle reste.

**Résultats M-19** (page `sorties/2026-11-17_M-19_suites.html` ; scripts `m19.py`, `m19b.py` dans le dossier de
travail de la session ; statut ملاحظ) :

| | règle | porte 1 (hasard) | toutes les paires (hasard) | vue « variation » (hasard) | lot 1 gardé |
|---|---|---|---|---|---|
| segments | actuelle | 18 232 (1,3 %) | 25 100 (2,5 %) | 5 177 (84 ; 1,6 %) | 1 975 / 2 113 |
| segments | ancrée ou 3 mots | 12 051 (0,13 %) | 19 003 (2,1 %) | 4 786 (81,5 ; 1,7 %) | 1 968 |
| versets | actuelle | 37 611 (5,0 %) | 39 422 (5,0 %) | 1 372 (0,8 %) | — |
| versets | ancrée ou 3 mots | 18 431 (0,55 %) | 20 263 (1,1 %) | 1 294 (0,8 %) | — |

**Critère (segments)** : (a) hasard de la porte 1 : −90 %, rempli ; (b) la vue « variation » perd 391 paires sur
5 177 (7,6 %), **non rempli** (limite 2 %) ; (c) paires suivies : rempli. **La règle actuelle reste.**
- Les paires perdues sont souvent de vraies متشابهات faites surtout de mots surveillés :
  `إِنّ ٱللَّه بِمَا تَعْمَلُون بَصِير / إِنّ ٱللَّه خَبِير بِمَا تَعْمَلُون`, `إِنّ ٱللَّه عَلَى كُلّ شَىْء قَدِير / إِنّ ٱللَّه كَان عَلَى كُلّ شَىْء شَهِيدا`,
  `فَأُولَٰئِك هُم ٱلظَّٰلِمُون / … ٱلْفَٰسِقُون` (toutes par la porte 1 ; 2 zones ou plus pour 370 d'entre elles).
- Le hasard de la vue « variation » ne baisse presque pas (84 → 81,5) : il vient surtout de la porte 2 (textes
  courts), pas des suites de mots surveillés. La précision nettoierait surtout la vue « formule » (et la porte des
  versets), au prix de vraies variations.
- Versets : 2:7 / 3:188 n'entre avec aucune des deux règles (le critère (c) est défini sur les segments ; en
  versets, les deux textes sont longs et diffèrent ailleurs).
- La marque « par suites surveillées » (qui exige un mot non surveillé) reste le moyen de repérer ces paires ; elle
  dit par où la paire est entrée, pas qu'elle est moins intéressante (mention ajoutée au plan du lot 3 : pages).
- Point retenu de la relecture : au lot 3, la liste des mots surveillés sera calculée sur la moitié de travail
  des sourates seulement.

### M-20 — Ne pas perdre de vraies متشابهات : une porte 3 par la structure (2026-11-17, protocole fixé avant calcul)
Demande de l'auteur : « je ne veux pas perdre de vraies متشابهات ; trouve-moi la meilleure solution ».
Ce qui se perd aujourd'hui, compté sur le catalogue du lot 1 (2 113 paires, segments) : 138 paires hors de la
porte, dont 120 dans la liste à part (deux zones d'un mot) et **18 nulle part** : deux zones dont une de plusieurs
mots (`قَالُوا سُبْحَٰنكَ لَا عِلْم لَنَا إِلَّا مَا عَلَّمْتَنَا / قَالُوا لَا عِلْم لَنَا`, 2:32 / 5:109 ; `تِلْك حُدُود ٱللَّه فَلَا تَقْرَبُوهَا /
و تِلْك حُدُود ٱللَّه`), ou un mot déplacé (`إِنّ ٱللَّه كَان بِكُلّ شَىْء عَلِيما / و كَان ٱللَّه …`, 4:32 / 33:40). Hors du lot 1,
des paires comme 4:107 / 40:28 (`إِنّ ٱللَّه لَا يُحِبّ مَن … / إِنّ ٱللَّه لَا يَهْدِى مَن …`) n'entrent nulle part.

Principe proposé : la porte ne conclut rien (M-16) et l'auteur accepte un hasard plus élevé pour voir (M-18) ; une
paire dont la **structure** est celle d'une variation doit donc entrer, avec son hasard affiché, plutôt que d'être
écartée par un seuil de hasard.

**Porte 3, mesurée** : le plus court texte a au moins 4 mots ; l'alignement donne **au plus deux zones** (« milieu »),
de n'importe quelle taille, un déplacement (O3) comptant comme une zone ; tout le reste est identique ; au moins 3
mots identiques ; au moins une suite commune de 2 mots identiques (une structure commune, idée de l'auteur). Elle
contient la porte 2 et la liste à part.
**Protocole, fixé avant le calcul** (segments et versets ; hasard : graine 20261113, 10 tirages) : paires de la
porte 3 seulement (hors portes 1 et 2), par nombre de zones et par longueur du plus court, réel et hasard ; ce
que l'union des trois portes garde du lot 1 ; paires suivies : 2:32 / 5:109, 4:32 / 33:40, 4:107 / 40:28 et
2:7 / 3:188 entrent ; 13:16 / 17:55 et 7:185 / 42:49 restent dehors. Aucun seuil de hasard n'écarte la porte 3 :
son hasard est donné par case (porte, zones, longueur) ; la décision revient à l'auteur.

**Révision du protocole M-20 après un premier calcul (dit ici avant le second)** : la porte 3 telle que définie
ci-dessus est beaucoup trop large : 150 406 paires, dont 131 927 hors des portes 1 et 2 ; le hasard en produit
environ 35 000 par tirage (27 %, deux tirages). Deux zones de toute taille peuvent avaler presque tout le texte
(un début et une fin communs suffisent). Révision : la porte 3 demande en plus qu'**au moins la moitié des mots du
plus long texte soient identiques** (le seuil de la vue « variation », M-16). Elle n'ajoute ainsi que des paires
qui seraient des « variations d'un même texte ». Le reste du protocole est inchangé ; les chiffres de la première
définition restent notés ici.

**Résultats M-20 (porte 3 révisée)** (page `sorties/2026-11-17_M-20_porte3.html` ; scripts `m20.py`, `m20b.py`,
`m20c.py` dans le dossier de travail de la session ; statut ملاحظ) :
- Ce qu'elle récupère : le catalogue du lot 1 passe de 1 975 à **2 110 paires sur 2 113** (segments) et de 336 à
  353 sur 353 (versets) ; 2:32 / 5:109, 4:32 / 33:40 et 4:107 / 40:28 entrent ; 13:16 / 17:55 et 7:185 / 42:49 restent
  dehors.
- Ce qu'elle coûte : elle ajoute 2 787 paires (segments), et le hasard en produit 1 811 (65 %) ; versets : 241 pour
  224 au hasard. Par case (segments, zones × longueur du plus court) : deux zones, 4 mots : 302 pour 411 au hasard ;
  5 mots : 959 / 638 ; 6 mots : 827 / 367 ; 7–10 mots : 317 / 110 ; une zone (mot déplacé surtout) : 370 / 279.
- **Mesure complémentaire** (décidée après avoir vu ce hasard) : parmi les paires à deux zones ajoutées, celles dont
  un coin intermédiaire (un seul changement appliqué) est un texte de segment : 158 (hasard 75) ; sans coin écrit :
  1 824 (594) ; avec un mot déplacé : 435 (**863**, le hasard en produit plus que le texte).
- **Constat** : pour les textes courts à deux zones, la forme seule ne distingue pas une متشابهة d'une coïncidence ;
  aucune règle sur la paire seule ne peut à la fois ne rien perdre et ne rien laisser passer. Ce qui peut trier ces
  paires vient d'ailleurs : la répétition de leur cadre et de leurs changements dans tout le Coran (lot 3, contrôlée
  par le hasard), et la lecture de l'auteur (validation à l'aveugle).

**Proposition (M-20, à trancher)** : rien n'est perdu, tout est marqué. La porte devient l'union des portes 1, 2
et 3 ; les paires de la seule porte 3 (la liste à part « deux zones » y entre) forment une vue « variation à
vérifier », séparée de la vue « variation » ; chaque fiche porte le hasard de sa case ; au lot 3, chaque résultat
est donné avec et sans ces paires (comme les marques de M-12). **Défaut en attendant** : portes 1 et 2, liste à part.

**Décision de l'auteur (2026-11-17)** : la porte 3 est ajoutée, comme vue séparée « variation à vérifier » (M-20).
Mise en œuvre : la porte est l'union des portes 1, 2 et 3 ; une paire qui n'entre que par la porte 3 porte la
marque « 3 » et va dans la vue « à vérifier » ; la vue « variation » garde les paires des portes 1 et 2 (au moins
50 % de mots identiques) ; chaque fiche porte le hasard de sa case ; la liste à part « deux zones » est remplacée
par la porte 3 (`porte2_deux_zones` passe à faux) ; les groupes et le réseau (lot 2 bis) restent construits sur la
vue « variation » ; au lot 3, chaque résultat sera donné avec et sans la vue « à vérifier ».

**Porte 3 codée (2026-11-17)** : `etude/portes.py` (`porte3`, vue « a_verifier »), paramètres `porte3`,
`porte3_zones_max` ; page `vue_a_verifier_*.html` ; la liste à part « deux zones » est retirée (ses paires sont dans la
porte 3). Chiffres : segments 27 887 fiches (portes 1 et 2 : 25 100 ; porte 3 seule : 2 787, hasard 1 811) ; versets
39 663 (porte 3 seule : 241, hasard 224). Vue « variation », groupes et réseau inchangés (5 177 paires, 744 groupes,
1 925 carrés). 42 tests verts (3 nouveaux : 2:32 / 5:109, 4:32 / 33:40, 4:107 / 40:28 entrent par la porte 3).

**Décision de l'auteur sur M-18 (2026-11-19)** : **afficher les deux**. La fiche garde l'ordre et la disposition
calculés sur toutes les occurrences des mots comptés, et ajoute l'ordre et la disposition « blocs » : un mot
surveillé n'y garde que ses occurrences prises dans une suite commune. Raison de l'auteur : garder en vue les
occurrences qui ne font pas bloc ; il y a peut-être des relations à trouver plus tard.

### M-21 — Plan du lot 3 : les règles (2026-11-19, proposition, à valider avant le code)
Le lot 3 cherche, dans chaque cadre, les **choix du texte qui vont ensemble**, et vérifie qu'ils dépassent le
hasard. Il introduit des notions nouvelles, à valider par l'auteur (règle 4) avant tout code :
- **point de choix** : une case d'un cadre où le texte a écrit au moins deux remplissages différents ;
- **contexte** d'une occurrence : la clôture (le segment finit-il le verset ?), la dernière lettre du verset (la
  rime) et la sourate ;
- **liberté** d'une case : combien de choix il reste, mesuré en bits (0 = toujours le même remplissage ; 1 = deux
  remplissages à parts égales), chaque texte comptant une fois par sourate (M-04) ;
- **règle** : dans un cadre, un lien entre le remplissage d'une case et celui d'une autre case (ou le contexte), plus
  fort que le hasard ; sa **fiche de règle** donne le cadre, la case, les remplissages, le lien, les exceptions avec
  leurs références, le domaine et le statut.

**Démarche proposée** (chaque étape avec son protocole écrit avant le calcul) :
1. Tirer les 114 sourates en deux moitiés (graine 20261113) : la moitié A sert à chercher, la moitié B à confirmer ;
   la liste des mots surveillés est recalculée sur A (M-19).
2. Pour chaque cadre du lot 2 bis (3 cases et plus, trouvé dans tout le Coran) : la table de ses occurrences, une
   ligne par texte et par sourate, une colonne par case variable, plus le contexte.
3. La liberté de chaque case, en bits.
4. Les liens entre deux cases, ou entre une case et le contexte : test exact par permutation dans le cadre, correction
   sur tout le catalogue (pas cadre par cadre), sur la moitié A ; une règle est **confirmée** si le même lien se
   retrouve sur la moitié B.
5. Les carrés du réseau réunis par cadre dans tout le Coran : un coin manquant est-il plus rare que le hasard ne le
   prévoit (M-10) ?
6. Chaque résultat donné avec et sans la vue « à vérifier » (M-20) ; les liens que la grammaire impose (M-12) marqués,
   comptes avec et sans ; les versets tolérés avec un hasard plus élevé à la porte, pas dans les règles (M-18).
**Défaut en attendant** : rien n'est codé pour le lot 3.

**M-18 codé (2026-11-19)** : champs `ordre_blocs` et `disposition_blocs` dans la fiche, la table CSV et les pages
(les deux lignes côte à côte) ; 43 tests verts (1 nouveau). Effet chiffré dans `journal_calcul.json`
(`disposition_blocs`, `ordre_different_blocs`).

**Décision de l'auteur sur M-21 (2026-11-19)** : les notions (point de choix, contexte, liberté, règle) et la
démarche du lot 3 sont **validées**. L'auteur exprime une crainte : que l'idée de hasard occulte quelque chose dans
le projet.

**Réponse et proposition (M-22, à confirmer)** : le hasard reste un garde-fou, jamais un filtre qui efface. Au lot 3 :
(1) tout ce qui est observé est montré, avec trois statuts lisibles côte à côte : « observé », « au-dessus du hasard »,
« confirmé sur l'autre moitié » ; une règle qui ne dépasse pas le hasard n'est pas supprimée, elle est dite « non
distincte du hasard » ; (2) « non distinct du hasard » ne veut pas dire « inexistant » : la page donne pour chaque test
le nombre d'occurrences, pour qu'on voie quand le test n'avait pas assez de cas pour conclure ; (3) les cas uniques
(une seule occurrence) ne peuvent pas être testés : ils sont listés à part, comme observations ; (4) plusieurs
contrôles (mots mélangés entre les textes, remplissages échangés dans le cadre, mélange à l'intérieur de la sourate)
pour voir si une conclusion dépend du contrôle choisi ; (5) le hasard ne dit jamais ce qu'un choix signifie : il dit
seulement si une régularité pourrait venir de la fréquence des mots.

### M-23 — Lot 3, première partie : cases, liberté, liens (2026-11-19, protocole fixé avant calcul)
L'auteur valide M-22 et demande de commencer (« Oui, commence »). Cette première partie couvre les étapes 1 à 4 de
M-21 ; les carrés réunis par cadre (étape 5), les marques de grammaire (M-12) et le calcul « avec la vue à
vérifier » viendront ensuite, chacun avec son protocole.

**Protocole, fixé avant le calcul** :
- **Moitiés** : les 114 sourates tirées en deux moitiés de 57 (graine 20261113, la même qu'en M-15) ; A cherche, B
  confirme. La liste des mots surveillés n'intervient pas ici (elle sert à la porte, qui n'est pas refaite dans
  cette partie ; la porte calculée sur la moitié A viendra avec le calcul « avec la vue à vérifier »).
- **Cadres** : ceux du lot 2 bis (3 formes fixes et plus), avec tous les textes du Coran qui les portent.
- **Lignes** : une ligne par texte et par sourate (M-04) ; contexte de la ligne pris sur la première occurrence du
  texte dans cette sourate : **clôture** (le segment finit-il le verset ?) et **rime** (dernière lettre du verset).
- **Cases** d'un cadre : le mot juste avant la première forme fixe (« avant », ^ au début du texte) ; chaque écart
  entre deux formes fixes qui peut contenir des mots (« écart i », Ø s'il est vide) ; le mot juste après la dernière
  forme fixe (« après », $ à la fin) ; le dernier mot du texte s'il vient plus loin (« fin », Ø sinon). Un **point de
  choix** est une case qui a au moins deux remplissages.
- **Liberté** d'une case : entropie des remplissages en bits, chaque ligne pesant un.
- **Liens** : dans chaque cadre, entre deux points de choix, et entre un point de choix et la clôture ou la rime.
  Statistique : G (rapport de vraisemblance) de la table croisée. **Contrôle principal** : remplissages échangés entre
  les lignes du cadre (999 permutations, graine 20261113) ; **second contrôle** : échanges seulement entre lignes de
  la même sourate. Test sur la moitié A ; correction sur tout le catalogue (Benjamini-Hochberg, taux 5 %).
- **Statuts** (M-22, rien n'est effacé) : « pas assez de cas » (moins de 4 lignes dans A, ou une seule valeur d'un
  côté) ; « observé » (testé, non distinct du hasard) ; « au-dessus du hasard » (corrigé, moitié A) ; « confirmé » (au-
  dessus du hasard dans A, et dans B : p ≤ 0,05 et la combinaison la plus sur-représentée dans A l'est aussi dans B).
  Le second contrôle est donné à côté (« tient aussi dans la sourate » ou non).
- **Fiche de règle** : cadre, cases, la combinaison la plus sur-représentée (« quand la case X porte a, la case Y porte
  b »), nombre de lignes qui la suivent et exceptions, avec leurs références ; c'est une description, jamais une
  interprétation.

**Correction du protocole M-23, avant le calcul complet** : un test fixé d'avance (l'exemple du document) échoue sur
un premier essai : aucun cadre du lot 2 bis ne porte à la fois 13:3 et 16:11. Ces cadres viennent des matrices des
noyaux ; le noyau de 13:3 compte 22 textes et seul `إِنّ فِى` y reste fixe (2 formes, renvoyé au lot 4). Or les
noyaux ne servent qu'à l'affichage (M-08) ; l'analyse passe par le réseau. Ajout, cohérent avec M-08 : les **cadres
des flèches** — chaque paire de la vue « variation » à une seule zone donne un cadre : ses mots identiques, dans
l'ordre, la zone devenant une case (écart égal à la plus longue des deux zones) ; ce cadre est cherché dans tout le
Coran comme les autres. Les cadres de moins de 3 formes restent au lot 4. Premier essai (avant cette correction,
segments) : 706 cadres, 13 liens confirmés, 4 au-dessus du hasard, 674 observés, 3 755 sans assez de cas ; il a aussi
montré un lien forcé par construction entre « après » et « fin », corrigé (seules les lignes qui ont un mot dans les
deux cases comptent pour ce couple).

**Seconde correction, avant les résultats** : avec les cadres des flèches, les segments ont 1 674 cadres et 1 648 liens
testés, et aucun ne passe la correction. Cause : avec 999 permutations, la plus petite valeur p possible est 0,001 ;
avec la correction de Benjamini-Hochberg sur 1 648 tests, il faudrait qu'au moins 33 tests touchent ce plancher pour
qu'un seul passe. C'est un effet de la résolution du test, pas des données. Correction : un test qui touche le
plancher (p ≤ 2 / 1 000) est refait avec 19 999 permutations (paramètre `permutations_fines`), avant la correction.

**Résultats du lot 3, première partie** (code de ce commit ; pages `regles_*.html` ; tables `cases_*.csv`,
`regles_*.csv` ; 51 tests verts, dont 9 nouveaux ; statut ملاحظ) :

| | segments | versets |
|---|---|---|
| cadres (lot 2 bis + flèches) / lignes | 1 753 / 8 277 | 627 / 2 547 |
| points de choix (liberté moyenne) | 3 290 (1,33 bit) | 1 227 (1,31 bit) |
| remplissages qui n'apparaissent qu'une fois | 8 583 | 3 470 |
| liens : pas assez de cas / observés | 7 340 / 1 619 | 3 191 / 294 |
| au-dessus du hasard (dont par construction) | 13 (3) | 5 (2) |
| confirmés sur la moitié B (dont par construction) | 16 (2) | 9 (2) |
| tiennent aussi dans la sourate | 21 | 12 |

- Hors construction : segments 14 confirmés et 10 au-dessus du hasard ; versets 7 et 3. Exemples confirmés
  (segments) : `و لَا هُم` — quand le mot avant est `عَلَيهم`, le mot après est `يَحْزَنُون` (12 lignes, aucune exception) ;
  `و مَا …2 إِلَّا` — `ٱلْبَلَٰغ` suivi de `ٱلْمُبِين` ; `و مَن …2 ٱللَّه` — `يُضْلِل` suivi de `فَمَا` ; `… فِى ٱلْأَرْض` — après
  `ٱلسَّمَٰوَٰت`, l'écart porte `مَا` ; `ٱلسَّمَٰوَٰت و ٱلْأَرْض` à la fin d'un segment : le segment ne finit jamais le verset
  (46 lignes, aucune exception : un fait des pauses, pas un choix de mot).
- **Marque « par construction »** (ajoutée après lecture des premiers résultats, rien n'est effacé) : un lien avec la
  rime est forcé quand la case porte le dernier mot du verset (`و ٱللَّه …2 عَلِيم` : quand le cadre finit le verset,
  la rime est م). 5 liens forts (segments) et 4 (versets) portent cette marque.
- **Ce que la mesure apprend** : la grande majorité des liens n'ont pas assez de cas pour un test (82 % pour les
  segments) ; les cadres sont nombreux mais portent peu de lignes chacun. « Pas assez de cas » ne veut pas dire
  « pas de lien » (M-22) : ces liens sont listés dans les tables.
- **Reste du lot 3** : carrés réunis par cadre (étape 5), marques de grammaire (M-12), calcul avec la vue « à
  vérifier » (et la liste des mots surveillés recalculée sur la moitié A), chacun avec son protocole.

### M-24 — Lot 3, suite : coins manquants, vue « à vérifier », mots surveillés sur la moitié A (2026-11-19, protocole fixé avant calcul)
L'auteur demande de continuer (« Oui, continue »).
1. **Coins manquants par cadre (les carrés réunis, M-10, étape 5 de M-21)** : dans la table d'un lien (deux cases, ou
   une case et le contexte), un coin manquant est une combinaison de deux remplissages, chacun écrit dans le cadre,
   jamais écrits ensemble. Statistique : le nombre de combinaisons écrites ; sous le même contrôle (remplissages
   échangés entre les lignes du cadre), on compte combien de tirages en écrivent aussi peu ou moins (« raréfaction »).
   Moitié A, correction sur tout le catalogue, confirmation sur la moitié B, mêmes statuts que les liens (M-22).
2. **Vue « à vérifier » (M-20)** : ses paires à une zone donnent aussi des cadres (comme les flèches, M-23) ; les liens
   de ces cadres sont marqués « source : à vérifier ». Les statuts sont donnés **sans** elles (correction sur les seuls
   cadres de la vue « variation » et du lot 2 bis) et **avec** elles (correction sur tout).
3. **Mots surveillés sur la moitié A (M-19)** : on mesure d'abord l'écart entre la liste calculée sur tout le Coran et
   celle calculée sur les textes de la moitié A. Si les deux listes diffèrent de moins de 2 % de leurs mots, la porte
   n'est pas refaite (l'effet sur les cadres est négligeable) et c'est noté ; sinon, la porte est refaite sur la
   liste de la moitié A avant le calcul des règles.
4. **Marques « la grammaire décide » (M-12)** : elles demandent de choisir quelles informations de l'annotation disent
   que la langue impose l'option ; ce choix revient à l'auteur (question à part, rien n'est codé ici).

**Mesure préalable (point 3)** : les deux listes diffèrent de 19 % de leurs mots (segments 472 / 388), mais surtout
par des mots sans racine absents de la moitié A ; or « sans racine » vient de l'annotation, pas d'un seuil appris. Sur
la seule partie apprise (mots à racine présents dans 2 % des textes), l'écart est de 4 mots sur 11 à 13 (segments :
`رَبّكَ` sort ; `كَفَرُوا`, `ٱلنَّاس`, `ٱلْكِتَٰب` entrent) et de 5 pour les versets : il n'est pas négligeable. Application :
le lot 3 a sa **porte de travail** : mots sans racine (annotation, tout le Coran) + mots présents dans 2 % des textes
**de la moitié A** ; vue « variation », vue « à vérifier », groupes et cadres du lot 3 sont refaits sur cette porte. Les
pages des lots 1 bis et 2 bis gardent la liste de tout le Coran (description).

**Résultats M-24** (porte de travail sur la moitié A ; pages `regles_*.html` ; tables `regles_*.csv` ; 51 tests verts ;
statut ملاحظ) :

| | segments | versets |
|---|---|---|
| cadres / lignes / points de choix | 1 897 / 9 525 / 3 553 | 642 / 2 653 / 1 243 |
| liens sans la vue « à vérifier » : confirmés / au-dessus du hasard | 16 / 14 (hors construction : 14 / 11) | 10 / 5 (8 / 3) |
| coins manquants : confirmés / au-dessus du hasard | 13 / 11 | 11 / 4 |
| liens venus de cadres « à vérifier » | 846 | 51 |
| liens avec la vue « à vérifier » : confirmés / au-dessus du hasard | 24 / 25 | 13 / 8 |

- Avec la porte de travail (mots fréquents appris sur la moitié A), les liens confirmés sont les mêmes qu'en M-23 :
  le choix de la liste ne change pas les résultats forts.
- Les coins manquants confirmés tombent surtout dans les mêmes tables que les liens confirmés (`و لَا هُم`,
  `ٱلْبَلَٰغ ٱلْمُبِين`, `يُضْلِل … فَمَا`, `… فِى ٱلْأَرْض`) : un lien fort laisse des combinaisons vides. La raréfaction ne
  trouve pas, à cette échelle, de familles de coins manquants que le lien G n'aurait pas vues.
- La vue « à vérifier » ajoute 8 liens confirmés (segments) ; ils sont marqués « source : à vérifier » dans la table.
- **Reste du lot 3** : les marques « la grammaire décide » (M-12), dont le choix revient à l'auteur (A_TRANCHER).

### M-25 — Marques « la grammaire décide » (M-12) (2026-11-20, protocole fixé avant calcul)
**Décision de l'auteur (2026-11-20)** : la proposition est adoptée.
**Protocole** : pour chaque forme du Coran, l'annotation donne sa base et le cas (NOM, ACC, GEN) ou le mode (MOOD:IND,
SUBJ, JUS) de son radical, lus par `corpus.stem_feats` (jamais sur `ann_feats` entier, Q59). Deux remplissages d'une
même case sont des **variantes grammaticales** s'ils ont le même nombre de mots et ne diffèrent que par un mot, et si
ces deux mots ont la même base et des cas ou modes différents (`قَدِير` / `قَدِيرا`). Un lien est marqué « la grammaire
décide » si le remplissage de sa combinaison (case x ou case y) forme une variante grammaticale avec un autre
remplissage de la même case dans le cadre. La marque s'affiche à côté du lien ; rien n'est retiré ; les comptes sont
donnés avec et sans les liens marqués (règle 4 : c'est une information, pas une catégorie de l'analyse).

**Précision avant les résultats (M-25)** : un premier calcul marque aussi `ٱلْمُبِين` / `مُبِين` : la base ne garde pas
l'article, et les deux mots ont des cas différents. Or la décision vise la seule **terminaison** grammaticale. Ajout :
les deux mots doivent être identiques sauf à la fin (au plus deux caractères en fin de mot : `قَدِير` / `قَدِيرا`,
`يَنظُرُون` / `يَنظُرُوا`). Premier calcul, pour mémoire : segments 184 liens marqués (dont 2 forts), versets 66 (3 forts).

**Résultats M-25** (pages `regles_*.html`, colonne `la_grammaire_decide` des tables `regles_*.csv` ; statut ملاحظ) :
- Segments : 67 liens marqués (dont 1 au-dessus du hasard, aucun confirmé) ; les 16 liens confirmés et 13 des 14 liens
  au-dessus du hasard ne portent pas la marque.
- Versets : 23 liens marqués, dont 2 confirmés ; sans la marque : 8 confirmés, 5 au-dessus du hasard.
- Exemples de variantes reconnues : `عَظِيم` / `عَظِيما`, `شَهِيد` / `شَهِيدا`, `يَرَوْن` / `يَرَوْا`.
- Constat : les régularités fortes trouvées par le lot 3 ne sont presque jamais des alternances que la grammaire
  impose ; elles portent sur des mots différents (`يَحْزَنُون`, `ٱلْمُبِين`, `فَمَا`, `مَا`).

**Lot 3 terminé** (M-21 à M-25). Reste : lot 4 (cadres courts, niveau C), lot 5 (catalogue, changements liés,
tradition si l'auteur le souhaite), validation humaine (100 paires à l'aveugle).

### M-26 — Lot 4 : les cadres courts (2026-11-20, protocole fixé avant calcul)
L'auteur demande le lot 4 (« Oui, lot 4 »). Les textes de 3 mots ou moins (niveau C, M-03) ne passent par aucune
porte (le plus court texte doit avoir 4 mots) ; leurs variations sont étudiées par des **cadres courts** : deux formes
fixes, dans l'ordre, avec leur écart.
**Protocole, fixé avant le calcul** :
1. **Sources** : (a) les cadres de 2 formes que donnent les noyaux du lot 2 bis ; (b) les paires de textes courts (2 ou 3
   mots chacun) qui n'ont qu'une zone de changement et au moins 2 mots identiques : leurs mots identiques forment le
   cadre, la zone devient une case (comme les flèches, M-23). Chaque cadre est cherché dans tout le Coran.
2. **Répétition contre le hasard** : nombre de textes qui portent le cadre, réel contre texte aux mots mélangés entre
   les textes (graine 20261113, 10 tirages) ; statut du cadre : « au-dessus du hasard » si le réel dépasse le
   maximum des tirages, sinon « non distinct du hasard ». Rien n'est retiré (M-22) : les deux sortes sont analysées.
3. **Points de choix et liens** : la même analyse qu'au lot 3 (cases, liberté, liens avec la clôture et la rime, coins
   manquants, marque « la grammaire décide », « par construction »), moitié A pour chercher, moitié B pour confirmer,
   correction sur le seul catalogue du lot 4 ; la porte de travail du lot 3 (mots fréquents appris sur la moitié A)
   n'intervient pas ici (aucune porte).

**Résultats du lot 4** (pages `cadres_courts_*.html` ; tables `cases_courts_*.csv`, `regles_courts_*.csv` ; 53 tests
verts, dont 1 nouveau ; statut ملاحظ) :

| | segments | versets |
|---|---|---|
| cadres courts (noyaux / textes courts) | 195 (96 / 99) | 41 (21 / 20) |
| répétés plus que le hasard | 178 | 39 |
| textes qui les portent / lignes | 7 352 / 8 067 | 2 398 / 2 424 |
| points de choix / liens | 471 / 1 363 | 89 / 250 |
| liens : confirmés / au-dessus du hasard | 127 / 48 | 26 / 6 |
| … hors construction | 119 / 40 | 21 / 4 |
| … sans la marque « la grammaire décide » | 113 / 44 | 21 / 6 |
| coins manquants : confirmés / au-dessus du hasard | 106 / 38 | 32 / 2 |

- Les cadres courts portent beaucoup plus de lignes que ceux du lot 3 : les tests ont de quoi conclure, d'où bien
  plus de liens confirmés. Exemples (segments) : `عَلَى ٱللَّه` — `ٱفْتَرَى` avant, `كَذِبا` après (10 lignes, 2
  exceptions) ; `فَلْيَتَوَكَّل` puis `ٱلْمُؤْمِنُون` ; `إِن …1 إِلَّا` — `هَٰذَا` puis `سِحْر` ; `إِن كُنتُم` en fin de segment : le
  segment finit le verset (60 lignes, 1 exception) ; `كُلّ شَىْء` précédé de `عَلَى` finit le texte (46 / 1).
- **Limite de la marque M-25** : `إِنّ ٱللَّه` suivi de `كَان` va avec une rime en ا (20 lignes) ; c'est la terminaison de
  l'attribut de `كَان`, donc une contrainte de grammaire, mais la marque ne la voit pas : elle ne compare que deux
  mots de même base. Une marque plus large (la rime qui vient de la terminaison casuelle) demanderait une décision
  de l'auteur.
- Temps de calcul : le test par permutation calcule maintenant G sur les seules combinaisons écrites, par paquets de
  tirages (résultats identiques) ; les lectures des occurrences et des rimes sont faites une fois par découpage.
  Le calcul complet prend environ 10 minutes.

### M-27 — Marque « la grammaire décide » élargie à la rime (2026-11-20, protocole fixé avant calcul)
**Décision de l'auteur (2026-11-20)** : élargir la marque (question M-26).
**Protocole** : la rime d'un verset est dite **casuelle** quand son dernier mot est, selon `stem_feats`, à l'accusatif
(ACC) et indéfini (INDEF), sans pronom collé, et que sa forme ne dépasse sa base que d'une seule lettre (l'alif du
tanwin : `عَلِيما` / base `عَلِيم`) ; mesure préalable : 901 des 958 derniers mots à l'accusatif qui prolongent leur base
le font d'un alif, les autres par un pronom (exclus). Un lien avec la rime est marqué « la grammaire décide » si
toutes les lignes qui suivent sa combinaison ont une rime casuelle. Comme en M-25 : marque, pas filtre ; comptes
avec et sans.

**Résultats M-27** (54 tests verts, dont 1 nouveau ; statut ملاحظ) : 900 versets sur 6 236 ont une rime casuelle.
Liens forts (confirmés ou au-dessus du hasard) **sans** la marque, après élargissement :

| | lot 3 segments | lot 3 versets | lot 4 segments | lot 4 versets |
|---|---|---|---|---|
| confirmés / au-dessus du hasard | 16 / 12 | 8 / 6 | 110 / 44 | 20 / 6 |
| liens forts marqués | 1 | 2 | 21 | 6 |

- Liens nouvellement marqués par la rime casuelle : `إِنّ ٱللَّه` suivi de `كَان` → rime ا (20 lignes, aucune exception) ;
  `و …1 ٱللَّه` avec `كَان` → ا (29 / 0) ; `و مَن` … `عَظِيما` → ا.
- Les liens avec une rime en ر ou م (`قَدِير`, `رَحِيم`) restent marqués par M-25 quand leur case porte aussi la
  variante en ا (`قَدِيرا`, `رَحِيما`).

### M-28 — Lot 5 : le catalogue, les changements liés, les invariants (2026-11-20, protocole fixé avant calcul)
L'auteur demande le lot 5 (« Oui, lot 5 »). La confrontation avec la tradition (الإسكافي، الكرماني، ابن الزبير) n'est pas
faite ici : dans la v2, l'auteur avait fait retirer cette comparaison ; elle attend sa décision (A_TRANCHER).
**Protocole, fixé avant le calcul** (rien n'est recalculé : le lot 5 réunit les résultats des lots 3 et 4) :
1. **Catalogue** : une fiche par cadre qui porte au moins un lien confirmé ou au-dessus du hasard (lots 3 et 4, sans la
   vue « à vérifier » ; les cadres « à vérifier » sont listés à part). La fiche donne : le cadre, son lot, ses lignes,
   ses points de choix (liberté, remplissages les plus fréquents), ses liens forts (combinaison, lignes qui la
   suivent, exceptions avec références, statut, « tient dans la sourate »), ses coins manquants, et les marques
   (« par construction », « la grammaire décide »). Ordre : confirmés d'abord, puis par nombre de lignes.
2. **Changements liés** : un lien entre deux cases (pas avec la clôture ou la rime) confirmé ou au-dessus du hasard.
   **Changements indépendants** : deux cases testées, non distinctes du hasard, avec au moins 16 lignes dans chaque
   moitié (un test qui avait de quoi conclure). Les autres : « on ne sait pas ».
3. **Invariants** : une case d'un cadre qui porte toujours le même remplissage sur au moins 4 lignes (`lignes_min`) :
   le texte ne varie pas là où il pourrait (« le cadre continue »). Description, sans test.
Une page par découpage et une table ; aucune interprétation (règle 5).

**Résultats du lot 5** (pages `catalogue_*.html` ; tables `catalogue_*.csv` ; 55 tests verts, dont 1 nouveau ; statut
ملاحظ) :

| | segments | versets |
|---|---|---|
| fiches (lot 3 / lot 4) | 54 (13 / 41) ; + 7 « à vérifier » | 13 (6 / 7) ; + 1 |
| fiches avec au moins un lien confirmé | 38 | 10 |
| liens forts (dont marqués) | 204 (37) | 48 (15) |
| changements liés / indépendants / sans conclusion | 109 / 116 / 2 938 | 33 / 21 / 1 082 |
| invariants | 809 | 132 |

- **De quoi parlent les liens forts** (segments) : 58 relient un mot à un autre mot (48 sans marque, dont 32 confirmés) ;
  110 relient un mot au contexte (clôture, rime) ; 36 touchent un bord du texte (le cadre ouvre ou ferme le texte,
  un écart vide). Ces derniers décrivent surtout le découpage des pauses (par exemple : quand `و ٱللَّه` ouvre le
  texte, le segment finit le verset, 260 lignes) plus qu'un choix de mot. Versets : 23 mot avec mot (17 confirmés
  sans marque), 19 avec le contexte, 6 avec un bord.
- **Changements indépendants** : 116 couples de cases testés avec assez de lignes ne montrent pas de lien ; c'est la
  première mesure de « ce qui varie librement » dans un même cadre.
- **Invariants** : 809 cases portent toujours le même mot sur au moins 4 lignes ; le cadre y continue au-delà de ses
  formes fixes.
- **Non fait** : la confrontation avec la tradition (décision de l'auteur, A_TRANCHER) ; la validation humaine.

**Décision de l'auteur (2026-11-20)** : pas de confrontation avec la tradition (M-28 (1)). L'auteur demande un avis
sur deux étapes proposées par Fable dans la conception : les classes de substitution (étape 6) et le test de
surgénération (étape 7).

### M-29 — Étape 7 : le test de surgénération et la prédiction à l'aveugle (2026-11-20, protocole fixé avant calcul)
L'auteur choisit de commencer par la surgénération (« Surgénération d'abord »).
**Protocole, fixé avant le calcul** (cadres des lots 3 et 4, sans la vue « à vérifier » ; une ligne = un texte par
sourate ; **tout est appris sur la moitié A**, rien sur B) :
1. **Règles d'un cadre (apprises sur A)** : les mots de chaque case vus dans A ; les liens entre deux cases dont la
   valeur p corrigée sur A est ≤ 5 % (statuts « au-dessus du hasard » et « confirmé » : ils ne dépendent que de A ;
   la confirmation sur B n'est pas utilisée ici). Une combinaison est **permise** si chaque case porte un mot vu dans
   A et si, pour chaque lien, le couple de mots a été écrit ensemble dans A.
2. **Surgénération** : nombre de combinaisons permises, comparé au nombre de combinaisons écrites dans A.
3. **Couverture** : part des lignes de B dont la combinaison est permise ; les refus sont rangés en deux causes : un mot
   jamais vu dans A, ou un couple qu'un lien exclut.
4. **Prédiction à l'aveugle** : pour chaque ligne de B et chaque point de choix (au moins deux mots dans A), on prédit le
   mot de la case de trois façons : (a) **hasard** : un mot tiré selon les fréquences de A (taux attendu Σ p²) ;
   (b) **fréquence** : le mot le plus fréquent de la case dans A ; (c) **règles** : si la case a un lien (avec une autre
   case, la clôture ou la rime), le mot le plus fréquent dans A parmi les lignes qui ont la même valeur à l'autre bout
   du lien le plus fort (plus petite valeur p) ; sinon, comme (b). Taux de réussite de chaque façon ; erreurs rangées en
   « mot jamais vu dans A » et « autre ». Les règles font-elles mieux que la fréquence ? Test du signe sur les
   prédictions où les deux diffèrent (binomial exact).
5. **Lecture** : le taux d'erreur des règles est « ce que nos règles ne devinent pas » ; il mêle la liberté du texte et
   les limites de l'outil (cadres, cas rares) ; on ne le présente pas comme la liberté du texte seule.

**Résultats M-29** (pages `surgeneration_*.html` ; tables `surgeneration_cadres_*.csv`, `predictions_*.csv` ; 58 tests
verts, dont 3 nouveaux ; statut ملاحظ) :

| | segments | versets |
|---|---|---|
| cadres (avec liens significatifs sur A) | 1 270 (39) | 352 (9) |
| lignes de B / couverture | 6 798 / 26 % | 2 021 / 11 % |
| refus : mot jamais vu dans A / couple exclu par un lien | 4 852 / 193 | 1 684 / 105 |
| prédictions | 17 488 | 5 353 |
| réussite : hasard / fréquence / règles | 25 % / 33 % / **36 %** | 13 % / 19 % / **23 %** |
| règles gagnent / perdent (test du signe) | 761 / 204 (p < 10⁻⁷⁵) | 318 / 86 (p < 10⁻³⁰) |
| erreurs des règles, dont mot jamais vu dans A | 11 198, dont 6 904 (62 %) | 4 104, dont 2 579 (63 %) |

- Lot 3 (cadres longs) : fréquence 38 %, règles 40 % (609 prédictions par un lien) ; lot 4 (cadres courts) :
  fréquence 30 %, règles 34 % (6 045 par un lien).
- **Ce que la mesure apprend** : (1) les règles apprises sur A devinent mieux que la fréquence sur B, nettement et dans
  les deux découpages ; (2) la plus grande part de ce qu'elles ne devinent pas est un **mot jamais vu dans A** : dans
  un même cadre, le texte de l'autre moitié emploie souvent un mot nouveau ; sur les mots déjà vus, les règles en
  devinent environ 59 % (segments) ; (3) la couverture est basse pour la même raison (mots nouveaux), les couples
  exclus par un lien sont rares (193 lignes) ; (4) la surgénération est faible pour la plupart des cadres (médiane :
  toutes les combinaisons permises sont écrites), parce que peu de cadres ont des liens et peu de mots par case.
- Lecture (règle 5) : ces chiffres décrivent ce que nos règles devinent ; ils ne disent pas pourquoi le texte choisit.

### M-30 — Étape 6 : les classes de substitution (2026-11-20, protocole fixé avant calcul)
L'auteur demande l'étape 6 (« Oui, étape 6 »). Les classes sont faites **à partir du texte seul** ; la comparaison avec
les étiquettes du corpus (nom, verbe, adjectif…) fait entrer des catégories de grammaire (règle 4) : elle n'est pas
faite, elle attend l'accord de l'auteur (A_TRANCHER).
**Protocole, fixé avant le calcul** (cadres des lots 3 et 4, sans la vue « à vérifier ») :
1. **Places** : une place est une case d'un cadre (lot, cadre, case). Un mot occupe une place s'il est le remplissage
   d'un seul mot de cette case dans au moins une ligne (les remplissages de plusieurs mots, Ø, ^ et $ sont laissés
   de côté). Les places sont faites séparément sur la moitié A et sur la moitié B des sourates.
2. **Couples** : deux mots se remplacent s'ils occupent les mêmes places. Pour chaque couple, S = nombre de places
   partagées. Attendu selon les fréquences : chaque mot a une chance d'occuper une place qui dépend de sa fréquence
   (places occupées) et de la taille de la place (mots distincts qu'elle reçoit) ; E = Σ sur les places de
   p(a)·p(b), avec p(a) = 1 − exp(−fₐ·nₛ/N) (fₐ : places occupées par a ; nₛ : mots de la place ; N : total des
   occupations) ; valeur p de Poisson P(X ≥ S). Couples testés : S ≥ 2 dans A. Correction de Benjamini-Hochberg sur
   tous les couples testés (5 %).
3. **Statuts** (M-22) : « au-dessus du hasard » sur A ; « confirmé » si, dans B, S > E et p ≤ 0,05 ; sinon « observé » ;
   S < 2 : « pas assez de cas ». Rien n'est retiré.
4. **Classes** : les parties reliées du graphe des couples confirmés (et, à part, de ceux au-dessus du hasard). Pour
   chaque classe : ses mots, et des exemples de cadres où ils se remplacent.

**Premier calcul M-30 : un artefact (statut : non présentable comme résultat)** (62 tests verts ; code de ce commit) :
segments : 1 557 places, 3 675 mots ; 256 348 couples, dont 2 495 confirmés et **63 845 au-dessus du hasard** ; 33
classes, dont une de **460 mots**. Versets : 0 couple au-dessus du hasard. Diagnostic : un même texte porte souvent
plusieurs cadres qui se chevauchent (lot 3 et lot 4, cadres longs et courts) ; le même remplacement entre les deux
mêmes textes est alors compté dans plusieurs places, et l'attendu de Poisson suppose les places indépendantes. Le
nombre de places partagées est donc gonflé, et la classe géante en vient. Les petites classes paraissent parlantes
(`ٱلْعَلِيم · ٱلْحَكِيم · ٱلْخَبِير · ٱلْعَزِيز · ٱلرَّحِيم · ٱللَّطِيف` ; `حَٰفِظُون · رَٰعُون · يُحَافِظُون` ; `يُطِع · يَعْص · يُضْلِل` ;
`أَجْر · رِزْق` ; `أَسَٰطِير · سِحْر` ; `إِبْرَٰهِيم · إِسْمَٰعِيل`), mais elles viennent du même comptage.

**Correction proposée (M-30 bis, à valider)** : compter chaque remplacement **une fois par paire de textes** : les
remplacements observés sont ceux des flèches (paires de la vue « variation » à une seule zone où un mot en remplace un
autre) ; S(a, b) = nombre de paires de textes distinctes où a et b se remplacent (un texte comptant une fois par
sourate, M-04) ; attendu par permutation (les mots remplaçants échangés entre les flèches, chaque mot gardant sa
fréquence ; graine 20261113, 999 tirages) ; chercher sur A, confirmer sur B, comme ailleurs. Les pages et la table de
ce premier calcul portent la mention « artefact, à refaire ».

### M-30 bis — Classes de substitution, chaque remplacement compté une fois (2026-11-20, protocole fixé avant calcul)
**Décision de l'auteur** : refaire (« Oui, refaire »).
**Protocole** :
1. **Remplacements** : les flèches de la vue « variation » (porte de travail du lot 3, M-24) qui n'ont qu'une zone faite
   d'un seul mot remplacé par un seul mot (une opération O2) ; un remplacement = une paire de textes et ses deux mots.
2. **Moitiés** : un remplacement compte dans A si ses deux textes ont une occurrence dans les sourates de A ; dans B si
   ses deux textes en ont une dans B **et** si cette paire de textes n'a pas déjà compté dans A (la confirmation ne
   réutilise jamais une paire de textes de A).
3. **S(a, b)** : nombre de paires de textes distinctes où a et b se remplacent. **Attendu** : les mots des remplacements
   sont rebattus (chaque mot garde son nombre de remplacements) et réappariés, 999 tirages, graine 20261113 ; valeur
   p = part des tirages avec un S au moins aussi grand. Couples testés : S ≥ 2 dans A ; correction de
   Benjamini-Hochberg (5 %).
4. **Statuts** : « au-dessus du hasard » (A) ; « confirmé » si, dans B, S ≥ 1 et p ≤ 0,05 ; « observé » ; « pas assez de
   cas » (S < 2 dans A). **Classes** : parties reliées des couples confirmés (et, à part, au-dessus du hasard).

**Résultats M-30 bis** (pages `classes_*.html`, tables `classes_*.csv` ; 61 tests verts ; statut ملاحظ) :
- Segments : 284 remplacements d'un mot par un mot dans A, 183 nouveaux dans B ; 243 couples de mots ; 17 au-dessus du
  hasard sur A, dont **7 confirmés** sur B ; **6 classes** confirmées : `إِنّ · إِنّه · و` ; `أَلِيم · مُهِين` ; `بَصِير · عَلِيم` ;
  `شَهِيد · قَدِير` ; `هُو · ٱللَّه` ; `ٱلْعَزِيز · ٱلْعَلِيم`. Sans la confirmation : 13 classes, 30 mots (entre autres
  `ٱلظَّٰلِمِين · ٱلْفَٰسِقِين · ٱلْمُجْرِمِين`, `حَلِيم · رَحِيم`, `عَزِيزا · عَلِيما`, `سَمِيع · وَٰسِع`).
- Versets : 39 remplacements dans A ; aucun couple n'a assez de cas.
- **Ce que la mesure apprend** : compté une fois par paire de textes, le matériau est mince (284 remplacements) ; les
  classes confirmées sont petites et portent surtout sur les clôtures (attributs en fin de verset, châtiment
  `أَلِيم / مُهِين`) et sur le début de phrase (`إِنّ / إِنّه / و`). La grande classe du premier calcul venait bien de
  l'artefact. Les classes ne disent pas ce que les mots signifient.
- **Non fait** : la comparaison avec les étiquettes du corpus (règle 4, accord de l'auteur nécessaire) ; l'usage des
  classes dans la prédiction (étape 7) : un mot jamais vu dans A ne peut pas appartenir à une classe apprise sur A.

### M-31 — Validation humaine : 100 paires à l'aveugle (2026-11-20, protocole fixé avant le tirage)
**Décision de l'auteur** : faire la validation humaine (M-28 (2)).
**Protocole, fixé avant le tirage** :
1. **Tirage** (segments souples ; fiches du lot 1 bis) : 40 paires de la vue « variation », 30 de la vue « à vérifier »,
   30 de la vue « formule », tirées au sort (graine 20261113), puis mêlées dans un ordre tiré au sort. La page ne dit
   pas de quelle vue vient une paire ; elle montre les deux textes et leurs références, sans marquer les différences.
   La clé (quelle paire vient de quelle vue) est écrite dans `sorties/tables/validation_cle.csv`, que l'auteur
   n'ouvre pas avant d'avoir répondu.
2. **Question** : « Ces deux textes forment-ils une vraie متشابهة ? » — oui / non / incertain, avec un commentaire libre.
   Les réponses restent dans le navigateur et sont téléchargées par l'auteur dans un fichier qu'il transmet.
3. **Mesures, fixées d'avance** : pour chaque vue, la part de « oui » (intervalle de Wilson à 95 %) ; l'accord entre
   l'outil (variation = oui, formule = non) et l'auteur sur les réponses oui / non (kappa de Cohen) ; la vue « à
   vérifier » est donnée à part (son statut est justement à vérifier). Les « incertain » sont comptés à part. Les
   paires où l'auteur et l'outil divergent sont listées, avec le commentaire de l'auteur.

**Tirage fait (2026-11-20)** : `sorties/validation_100.html` (100 paires : 40 « variation », 30 « à vérifier », 30
« formule », mêlées) ; clé dans `sorties/tables/validation_cle.csv`. Outil : `python -m etude.validation tirer` /
`lire FICHIER` (mesures de M-31, écrites dans `sorties/tables/validation_resultats.json`). 3 tests nouveaux. En attente :
les réponses de l'auteur (fichier `validation_reponses.csv` téléchargé depuis la page).

**Résultats M-31** (réponses de l'auteur lues dans la page le 2026-11-20 et enregistrées dans
`sorties/validation_reponses.csv` ; page `sorties/validation_resultats.html` ; statut ملاحظ) :

| vue de l'outil | paires | oui | non | incertain | part de oui (sans incertains) | marge à 95 % |
|---|---|---|---|---|---|---|
| variation | 40 | 38 | **0** | 2 | **100 %** | 91–100 % |
| à vérifier | 30 | 13 | 3 | 14 | 81 % | 57–93 % |
| formule | 30 | **14** | 7 | 9 | **67 %** | 45–83 % |

- **La vue « variation » est validée** : aucune de ses 40 paires n'est jugée « non ».
- **La vue « formule » contient beaucoup de متشابهات au sens de l'auteur** (14 oui pour 7 non). Kappa de Cohen entre
  l'outil et l'auteur : 0,39 ; les 14 désaccords vont tous dans ce sens. La notion de l'auteur est plus large que
  « variation d'un même texte ».
- **La vue « à vérifier »** : 81 % de oui parmi les réponses tranchées, mais près de la moitié « incertain » ; rien ne
  sépare les oui des non (degré, zones, bloc commun).
- **Observation faite après coup (à confirmer, non prévue au protocole)** : dans la vue « formule », l'auteur dit oui
  quand les deux textes partagent un bloc d'au moins 3 mots identiques à la suite (13 oui sur 14), et non quand le plus
  long bloc commun n'a que 2 mots (6 non sur 7) ; 5 des 7 « non » sont des paires marquées « par suites surveillées »
  (contre 1 des 14 « oui »). C'est l'idée de l'auteur de M-11 (la partie commune comme critère).
**Proposition (M-32, à trancher)** : séparer la vue « formule » en deux : « formule partagée » (bloc commun d'au moins 3
mots, sans la marque « par suites surveillées ») et « partage faible » ; puis confirmer ce critère sur un second
échantillon à l'aveugle (40 paires de la vue « formule », moitié de chaque côté, tirées avec une autre graine), avec le
critère écrit avant le tirage.

### M-33 — Une typologie des متشابهات plutôt que des seuils (2026-11-21, proposition, à corriger par l'auteur)
Remarque de l'auteur après la lecture des 100 paires : il y a plusieurs types de متشابه à creuser ; ce n'est peut-être
pas une question de nombre de mots ou de seuils, mais de typologie (principe du projet : la typologie d'abord, SPEC
§2.1). Il demande une liste. Proposition en deux axes (une paire = un type de structure + la nature de chaque
changement) :
- **Axe 1, la structure** : T1 un mot change, le reste identique ; T2 la clôture change ; T3 ajout ou retrait (un texte
  contient l'autre) ; T4 plusieurs changements dans un même texte ; T5 l'ordre change ; T6 même construction, autres
  mots (parallèle) ; T7 formule partagée dans des textes différents ; T8 partage faible (mots fréquents seulement).
- **Axe 2, la nature de chaque changement** (codes O et E du comparateur, typologie تطابق / تشابه / اختلاف du document) :
  même racine, autre forme (E3) ; une lettre ou un pronom (E1, E2) ; autre racine (E4) ; mot ajouté ou retiré (O1) ;
  mot déplacé (O3).
Essai exploratoire (rangement automatique grossier des 100 paires, hors du code de l'étude ; réponses de l'auteur) :
T1 5 (5 oui) ; T2 5 (5 oui) ; T3 19 (17 oui, 2 incertains) ; T4 31 (19 oui, 11 incertains, 1 non) ; T5 10 (5 oui,
2 non, 3 incertains ; la détection de l'ordre par l'outil est peu fiable) ; T6 3 (aucun oui) ; T7 20 (13 oui,
6 incertains, 1 non) ; T8 7 (1 oui, 4 non). Le rangement automatique fait des erreurs visibles : il sert seulement
à donner des exemples. **Suite proposée** : l'auteur corrige la liste ; une page lui permet de ranger des paires par
type, à l'aveugle ; on regarde ensuite quelles lignes des fiches séparent ses types.

### M-34 — Les أجزاء et les cadres « جزء … جزء » (2026-11-21, protocole fixé avant calcul)
**Décisions de l'auteur (2026-11-21)** : faire des أجزاء un objet d'étude ; un cadre « x … y » où x et y sont des أجزاء
(un mot ou plusieurs) ; conditions : même ordre, remplissages variés (au moins 2), trou libre (on regarde après le
calcul), au moins 2 répétitions, sans condition de sourate ; les deux conditions proposées par Claude Code sont
retenues avec la précision de l'auteur : **dégradé** (`و مَا` est gardé s'il apparaît aussi sans `كَان`, sinon seul
`و مَا كَان` compte) et **marque** (et non filtre) pour les cadres faits seulement de mots fréquents. Un mot seul est le
plus petit جزء.
**Protocole, fixé avant le calcul** (textes distincts des deux découpages ; un texte compte une fois) :
1. **أجزاء** : toute suite de mots consécutifs présente dans au moins 2 textes ; elle est **fermée** (gardée) s'il
   n'existe pas de suite plus longue (un mot de plus à gauche ou à droite) présente dans exactement les mêmes textes.
   C'est le dégradé : un جزء court qui n'apparaît jamais sans son prolongement n'est pas gardé.
2. **Cadres « x … y »** : dans un même texte, un mot x puis plus loin un mot y (trou libre : de 0 à tous les mots
   entre eux ; pour chaque texte, l'occurrence au trou le plus court) ; le cadre est gardé s'il est dans au moins 2
   textes et si son trou porte au moins 2 remplissages différents (« Ø » quand x et y se touchent). Puis **fermeture** :
   tant que toutes les occurrences ont le même mot juste avant x, juste après y, juste après x (dans le trou) ou juste
   avant y (dans le trou), x ou y est prolongé de ce mot ; les cadres qui deviennent identiques sont réunis. Un cadre
   court reste s'il a des occurrences que son prolongement n'a pas (dégradé).
3. **Marque** : « mots fréquents » si x et y ne contiennent que des mots surveillés (liste de la porte, M-16).
4. **Description** (pas de test ici ; le hasard n'est donné qu'à titre d'information, M-22) : nombre de أجزاء et de
   cadres ; répartition par nombre de textes, par longueur de x et de y, par taille du trou ; exemples de dégradés ;
   pour chaque cadre, ses textes, ses remplissages et ses références.

**Résultats M-34** (pages `ajza_*.html` ; tables `ajza_*.csv`, `cadres_xy_*.csv` ; 68 tests verts, dont 4 nouveaux ;
statut ملاحظ) :

| | segments | versets |
|---|---|---|
| أجزاء fermés (1 / 2 / 3 / 4 / 5 / 6+ mots) | 14 460 (4 295 / 5 008 / 2 687 / 1 185 / 554 / 731) | 15 338 |
| cadres « x … y » | 26 586 | 52 084 |
| dont marqués « mots fréquents » | 5 343 | 10 230 |
| dont x et y d'un seul mot | 19 305 | 36 921 |
| trou habituel (médiane) : 0 / 1–3 / 4–5 / 6 et plus | 1 986 / 11 165 / 5 238 / 8 197 | 2 302 / 11 799 / 7 654 / 30 329 |

- **Le dégradé** : `و مَا` (545 textes) se ramifie en `و مَا كَان` (41), `و مَا بَيْنهمَا` (20), `و مَا كَانُوا` (16),
  `و مَا نَحْن` (13), `و مَا أَدْرَىٰكَ مَا` (12)… ; chaque niveau garde ses propres textes.
- **Le trou libre** (l'auteur voulait le voir après calcul) : un tiers des cadres des segments, et plus de la moitié
  de ceux des versets, ont un trou habituel de 6 mots ou plus (x et y éloignés, souvent sans lien de construction) ;
  les cadres dont le trou porte d'habitude 1 à 3 mots ressemblent le plus à des constructions
  (`ٱلسَّمَٰوَٰت … ٱلْأَرْض` : `و` / `و مَا فِى` / `و لَا فِى` / `و مَن فِى` ; `و … عَذَاب` : `لَهم` ; `و … ٱلنَّاس` :
  `لَٰكِنّ أَكْثَر` / `مِن`).
**Question pour l'auteur (M-34)** : borner le trou après ce calcul (par exemple : trou habituel de 1 à 3 mots), ou le
laisser libre et seulement trier l'affichage par taille de trou ? **Défaut** : trou libre, affichage trié.

**Décision de l'auteur sur le trou (2026-11-22)** : borner le trou de 1 à 3 mots dans chaque occurrence ; on élargira
peut-être si l'analyse se précise (paramètres `ajza.trou_min`, `ajza.trou_max`). Résultats (69 tests verts) :

| | segments | versets |
|---|---|---|
| cadres « x … y » (trou de 1 à 3 mots) | 10 910 (contre 26 586 avec le trou libre) | 13 551 (contre 52 084) |
| dont marqués « mots fréquents » | 2 821 | 3 958 |
| dont x et y d'un seul mot | 7 751 | 9 584 |
| dans 2 textes / 3–5 / 6–10 / 11 et plus | 4 906 / 3 836 / 1 260 / 908 | 6 031 / 4 740 / 1 568 / 1 212 |

Exemples (segments, sans la marque) : `ٱلسَّمَٰوَٰت … ٱلْأَرْض` (151 textes : `و` / `و مَا فِى` / `و لَا فِى` / `و مَن فِى`) ;
`و … مُوسَى` (62 : `لَقَد ءَاتَيْنَا` / `قَال` / `إِذ قَال` / `أَوْحَيْنَا إِلَى`) ; `و … عَذَاب` (60 : `لَهم`…) ;
`ٱللَّه … رَسُوله` (54 : `و` / `عَلَى`…). Remarque : la fermeture peut prolonger x ou y dans le trou ; 213 cadres finissent
avec un trou souvent vide (par exemple `ءَامَنُوا … و عَمِلُوا ٱلصَّٰلِحَٰت`, 48 fois collés, une fois `مِنكُم`) : ce sont
des أجزاء continus avec un ajout rare.

### M-35 — Classement des paires par types et matrice des types (2026-11-22, protocole fixé avant calcul)
**Décision de l'auteur** : classer (« oui tu classe »). Question de l'auteur : le classement résout-il les trois
conventions de l'inventaire (M-34) ? Réponse : en partie — au niveau d'une paire, l'alignement des deux textes situe
exactement les أجزاء communs (la convention de « l'occurrence la plus proche » ne joue plus) ; une règle choisit le
cadre qui relie la paire (le chevauchement des cadres reste dans l'inventaire, pas dans le classement) ; un cadre au
trou presque toujours vide devient, pour la paire, un ajout (type A3).
**Protocole, fixé avant le calcul** (toutes les fiches du lot 1 bis : portes 1, 2 et 3 ; segments et versets ; les
paires hors de la porte ne sont pas classées) :
- **Type A, variation d'un même texte** : au moins la moitié des mots du plus long texte identiques (le seuil de la vue
  « variation », validé à l'aveugle, M-31). Sous-types, dans cet ordre : **A5** un mot déplacé (O3) ; **A4** deux zones
  ou plus ; **A3** ajout ou retrait (la zone ne contient que des ajouts ou retraits) ; **A2** la clôture change (la
  zone touche le dernier mot des deux textes) ; **A1** un mot ou un bloc remplacé ailleurs. Les paires de la seule
  porte 3 portent la marque « à vérifier ».
- Sinon, **type B, formule partagée** : un bloc identique d'au moins 3 mots à la suite dans les deux textes (critère
  tiré de la validation M-31, donc à confirmer : marqué comme tel).
- Sinon, **type C, construction partagée** : les deux textes portent un même cadre « x … y » de l'inventaire (trou de 1
  à 3 mots, M-34) avec des remplissages différents ; si plusieurs, celui dont x et y ont le plus de mots, puis le plus
  répandu ; marque « mots fréquents » reprise du cadre.
- Sinon, **type D, partage faible**.
- **Axe 2, la nature** (les changements de la paire, d'après les opérations du comparateur ; pour C, le remplissage du
  trou) : un mot remplacé de même racine (E3) ; une lettre ou un pronom (E1, E2) ; un mot d'une autre racine (E4) ; un
  ajout ou un retrait (O1) ; un déplacement (O3) ; « plusieurs mots » quand le trou d'un cadre C n'est pas un mot contre
  un mot.
- **Matrice** : types × natures (une paire compte dans chaque nature qu'elle porte) ; pour les 100 paires de la
  validation, les réponses de l'auteur par type.

**Résultats M-35** (pages `typologie_*.html` ; tables `typologie_*.csv` ; 72 tests verts, dont 3 nouveaux ; statut ملاحظ) :

| type | segments | versets |
|---|---|---|
| A1 un mot ou un bloc remplacé | 441 | 70 |
| A2 la clôture change | 497 | 102 |
| A3 ajout ou retrait | 2 138 | 327 |
| A4 plusieurs changements (dont « à vérifier ») | 3 552 (1 982) | 611 (149) |
| A5 un mot déplacé (dont « à vérifier ») | 1 336 (684) | 503 (90) |
| B formule partagée | 14 389 | 22 918 |
| C construction partagée (dont cadres de mots fréquents) | 3 786 (2 567) | 12 206 (10 351) |
| D partage faible | 1 748 | 2 926 |

**Les réponses de l'auteur (M-31) par type** (segments, 100 paires) : A1-A3 : 27 oui, 2 incertains ; A4 : 19 oui,
11 incertains, 1 non ; A5 : 5 oui, 2 non, 3 incertains ; B : 13 oui, 6 incertains, 1 non (critère tiré de ces mêmes
réponses) ; **C : 1 oui, 3 non, 1 incertain** ; D : 3 non, 2 incertains.
- Les types A1 à A3 sont des متشابهات sans hésitation ; A4 est la zone d'hésitation ; A5 dépend d'une détection de
  l'ordre peu fiable.
- **C, tel qu'il est défini, n'est pas reconnu** sur les 5 paires jugées : la plupart des paires C passent par un cadre
  de mots fréquents (2 567 sur 3 786). Trop peu de cas pour conclure ; à regarder avec l'auteur (C sans la marque
  « mots fréquents », C par cadres plus longs).
- Limites : les mots sans racine (`لَهم / لَكُم`) sortent comme « autre racine » (annotation) ; un bloc ne compte que
  des mots identiques (`أُولَٰئِك / فَأُولَٰئِك هُم ٱلْمُفْلِحُون` tombe en D) ; les paires hors de la porte ne sont pas classées.

### M-36 — Type C redéfini : cadres ancrés, tous les cadres d'une paire notés (2026-11-22, protocole fixé avant calcul)
**Réponse de l'auteur** : il s'est peut-être trompé dans sa première lecture du type C ; il adopte ce qui est fait sans
en être satisfait et demande de redéfinir C ; sur les cadres qui se chevauchent, son intuition : si une paire partage
« x … y » et « z … s », pourquoi ne pas les recenser tous les deux ? Il juge que le type C gagne à être travaillé.
**Protocole** :
- **C** : la paire partage au moins un cadre « x … y » de l'inventaire (trou de 1 à 3 mots, M-34), avec des remplissages
  différents, et **ancré** : x ou y contient au moins un mot non surveillé (le cadre ne porte pas la marque « mots
  fréquents »). **Tous** les cadres ancrés partagés par la paire sont notés (proposition de l'auteur) ; le plus long
  (x et y ayant le plus de mots, puis le plus répandu) sert seulement à l'affichage.
- Une paire qui ne partage que des cadres de mots fréquents passe en **D**, avec la marque « cadres de mots fréquents ».
- Le reste (ordre A > B > C > D, natures) est inchangé. On regarde ensuite les 100 paires de la validation sous cette
  définition (sans conclusion : trop peu de paires C).

**Résultats M-36** (72 tests verts ; statut ملاحظ) : segments — C 1 784 paires (au lieu de 3 786), en moyenne 1,73 cadre
ancré par paire, tous notés (`tous_les_cadres` dans `typologie_souple.csv`) ; D 3 750, dont 2 002 qui ne partagent que
des cadres de mots fréquents. Versets — C 3 807 (au lieu de 12 206), D 11 325 (dont 8 399 par cadres de mots fréquents).
Validation (100 paires) sous cette définition : les 3 paires C jugées « non » passent en D ; D réunit 6 non,
3 incertains et aucun oui ; la seule paire C qui reste est un « oui » (trop peu de cas pour conclure).

**Typologie des mots (idée de l'auteur, à partir de `لَهم / لَكُم`) — mesure exploratoire, hors du code** : 678
remplacements d'un mot par un mot (flèches, segments) : autre racine 466 ; mots sans racine 133 (surtout `إِنّ ↔ و` 30,
`هو ↔ لله` 9, `و ↔ قل` 5, `ثم ↔ و` ; les noms propres sont sans racine dans l'annotation : `نوح ↔ لوط`) ; même racine,
autre forme 45 (`ة ↔ ت` en fin de mot, `ي ↔ ت` en début) ; même base, une lettre 23 (`ف` ajouté ou retiré au début) ;
même base, un pronom 11. **Proposition (M-37, à trancher)** : détailler l'axe 2 à partir des seules notions du document
(forme, racine, lettre, pronom) : pour chaque mot remplacé, les lettres qui changent et leur place (début, fin,
milieu, mot entier), et séparer les mots sans racine (particules et pronoms) des noms propres.

### M-37 — La typologie des mots, par lettres (2026-11-22, protocole fixé avant calcul)
**Décision de l'auteur** : détailler (« Oui, détaille »).
**Protocole** (paires classées A1 à A5 et C, M-35, M-36 ; segments et versets) :
1. **Remplacements** : dans chaque paire, chaque mot remplacé par un mot (opération O2 du comparateur) ; pour C, le trou
   quand il porte un mot contre un mot. Une paire compte une fois pour chaque remplacement qu'elle porte.
2. **Sorte de chaque mot**, d'après l'annotation (déjà utilisée pour la racine) : mot à racine ; sans racine — nom
   (`نوح`, `لوط` : l'annotation les marque comme noms) ; sans racine — autre (particules, pronoms : `إِنّ`, `و`, `لَهم`).
3. **Catégorie du remplacement** : même base, pronom changé ; même base, lettre ajoutée ou retirée ; même racine, autre
   forme ; autre racine (deux mots à racine) ; deux mots sans racine ; deux noms ; mélange (un mot à racine et un mot
   sans racine).
4. **Lettres** (lettres seules, sans les signes) : ce qui change de l'un à l'autre une fois ôtés le début et la fin
   communs (`هم → كم`, `ة → ت`, `Ø → ف`), et la **place** : début, fin, milieu, ou mot entier (rien en commun).
5. **Description** : comptes par catégorie et par place ; les changements de lettres les plus fréquents avec des
   exemples ; une matrice catégorie × type de paire. Aucun test, aucune interprétation (règle 5).

**Résultats M-37** (pages `mots_*.html` ; tables `mots_*.csv` ; 74 tests verts, dont 2 nouveaux ; statut ملاحظ) :

| catégorie du remplacement | segments | versets |
|---|---|---|
| même base, pronom changé | 205 | 149 |
| même base, lettre ajoutée ou retirée | 635 | 268 |
| même racine, autre forme | 842 | 308 |
| autre racine | 2 167 | 636 |
| deux mots sans racine | 466 | 215 |
| deux noms | 17 | 14 |
| mélange (un mot à racine, un sans racine) | 416 | 243 |
| **total** (place : début / fin / milieu / mot entier) | **4 748** (1 091 / 1 097 / 628 / 1 932) | 1 833 |

Les changements de lettres les plus fréquents (segments, hors « autre racine ») : `ف` ajouté au début 143
(`أُولَٰئِك / فَأُولَٰئِك`, `مَا / فَمَا`) ; `إِنّ ↔ و` 125 ; `ٱ` ajouté au début 69 (`تَبِع / ٱتَّبَع`, `ٱللَّه / لِلَّه`) ;
`ة ↔ ت` en fin 67 (`مَعْدُودَة / مَعْدُودَٰت`, `ءَايَة / ءَايَٰت`) ; `ب` au début 66 (`بِٱلْيَوْم / ٱلْيَوْم`) ; `ل` au début 65
(`قَدِير / لَقَدِير`) ; `اء ↔ وت` 57 (`ٱلسَّمَاء / ٱلسَّمَٰوَٰت`) ; `ا ↔ م` en fin 56 (`تَحْتهَا / تَحْتهم`) ; `ت ↔ ي` au début 47
(`تَعْمَلُون / يَعْمَلُون`) ; `Ø ↔ ا` en fin 45 (`قَدِير / قَدِيرا`) ; `لَهم / لَكُم` : deux mots sans racine, `ه ↔ ك` au milieu.
- Correction en chemin : le premier filtre des lettres ne gardait que la plage des lettres arabes de base et perdait
  l'alif de liaison (`تَبِع / ٱتَّبَع` sortait sans changement) ; il retire maintenant seulement les signes posés sur les
  lettres (catégorie Unicode Mn) et le trait d'allongement.

### M-38 — État des lieux (2026-11-22)
À la demande de l'auteur (la vision globale lui échappe ; plusieurs entrées ; quelle méthode ; quelles relations ; que
lui reste-t-il à faire ?), page `sorties/2026-11-22_etat_des_lieux.html` : trois échelles emboîtées (la paire de textes,
le جزء et le cadre, le mot) ; la carte du texte au mot (porte → fiche → typologie → familles par type → mots → règles et
contrôles) ; chaque entrée avec sa question ; les relations ; une méthode de lecture du général au particulier ; ce que
fait la machine (remplir, compter, ranger, contrôler) et ce qui reste à l'auteur (lire par types et par familles,
choisir des questions de recherche, corriger la typologie, écrire l'interprétation).

### M-39 — Les متشابهات vus comme des arbres (2026-11-24, protocole fixé avant calcul)
**Idée de l'auteur** : un début commun comme tronc et des suites différentes comme branches ; une fin commune comme
tronc d'un arbre inversé ; le type C comme deux arbres dont les branches se font face. Demande : dessiner les arbres,
voir en profondeur si l'idée est pertinente et quels problèmes elle pose. Mesure exploratoire, segments souples (les
versets en contrôle de quelques chiffres) ; **sans hasard ni moitiés de sourates** : seulement des تكرارات et des
pourcentages par rapport au Coran entier (souhait de l'auteur exprimé le même jour, décision formelle à venir).
**Protocole** :
1. **Arbre** : un tronc (suite de formes identiques) et, pour chacune de ses occurrences, la suite du texte après le
   tronc (arbre droit), ou avant (arbre inversé, lu à l'envers), jusqu'au bord du segment. Les nœuds sont des formes
   telles qu'écrites ; chaque nœud porte son nombre de textes distincts et de sourates. Une chaîne sans division est
   écrite en un seul nœud. Les branches d'un seul texte sont réunies en « n textes seuls ».
2. **Les quatre dessins**, troncs choisis dans les données par une règle (aucune forme tapée) :
   (a) arbre droit : le début de segment de 2 mots porté par le plus de textes, avec au moins un mot non surveillé ;
   (b) arbre inversé : la fin de segment de 2 mots portée par le plus de textes, avec au moins un mot non surveillé ;
   (c) arbre à deux faces (B) : le جزء fermé d'au moins 4 mots porté par le plus de textes ;
   (d) fuseau (C) : le cadre « x … y » dont x et y portent chacun un mot non surveillé, d'au moins 20 textes, qui a
   le plus de remplissages différents.
   Dessin de droite à gauche (sens de la lecture) : ce qui suit est à gauche, ce qui précède à droite.
3. **Les types sont-ils des arbres ?** Pour chacune des 27 887 paires classées (M-35, M-36), son alignement par le
   comparateur : les troncs sont les suites de mots identiques côte à côte dans les deux textes. Formes : « croisé »
   (l'ordre change : pas d'arbre) ; un tronc au début des deux textes (arbre droit), à la fin (arbre inversé), au
   début de l'un et à la fin de l'autre ou au milieu (arbre à deux faces), un texte inclus dans l'autre ; deux troncs
   (un fuseau) ; trois troncs ou plus (chaîne de fuseaux). Tableau forme × type.
4. **Couverture** : part des 9 567 textes qui partagent avec un autre texte au moins leurs k premiers mots, ou leurs
   k derniers (k = 1 à 4) ; part des أجزاء fermés d'au moins 2 mots qui sont toujours au début du segment, toujours à
   la fin, ou ailleurs.
5. **Les أجزاء fermés comme nœuds** : vérifier que chaque جزء fermé se divise des deux côtés (au moins deux suites
   différentes, le bord du segment comptant comme une suite) ; nombre d'arbres (أجزاء fermés d'au moins 2 mots) qui
   passent par un même texte.
6. **Problèmes à mesurer** : taille d'un arbre partant d'un mot surveillé contre un mot ancré ; dans un fuseau, part
   des branches d'un seul texte, et pourcentages « x est suivi de y » et « y est précédé de x » sur le Coran entier ;
   branches qui ne diffèrent que par une lettre (`ف`, pronom) et restent séparées.
Description seulement : aucun test, aucune interprétation (règle 5).

**Résultats M-39** (page `sorties/arbres_souple.html` ; tables `arbres_formes_souple.csv`, `arbres_fuseaux_souple.csv`,
`arbres.json` ; calcul à part : `python -m etude.calcul_arbres`, environ 1 minute ; 7 tests nouveaux ; statut ملاحظ) :
- **Les quatre arbres** (troncs choisis par la règle) : (a) `يَٰأَيُّهَا ٱلَّذِين` ouvre 91 segments (89 continuent par
  `ءَامَنُوا`, puis `لَا` 27, `إِذَا` 11, `ٱتَّقُوا ٱللَّه` 7…) ; (b) `لَا يَعْلَمُون` ferme 32 segments (précédé de `أَكْثَرهم` 10,
  `و لَٰكِنّ أَكْثَر ٱلنَّاس` 10…) ; (c) `ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت`, 48 textes, précédé de `ٱلَّذِين` dans 45 ;
  (d) `ٱلدُّنْيَا … ٱلْـَٔاخِرَة`, 31 textes, 12 remplissages (`و` 15, `و فِى` 3…).
- **Forme d'arbre des 27 887 paires** (mot identique isolé compté comme tronc / variante sans les mots surveillés
  isolés) : A1, A2, A3 : 0 paire croisée ; A2 : arbre droit 100 % ; A1 : arbre inversé 42 %, fuseau 58 % ; A3 : arbre
  droit 45 %, inversé 21 %, inclus 11 %, fuseau 23 % ; A4 : fuseau 68 %, chaîne 12 %, deux faces 18 %, croisé 0 ;
  A5 : croisé 88 % / 13 % ; B : croisé 21 % / 5 % ; C : 51 % / 24 % ; D : 48 % / 29 %.
- **Couverture** : 60 % des 9 567 textes partagent leurs 2 premiers mots avec un autre texte, 41 % leurs 2 derniers,
  74 % l'un ou l'autre ; avec un mot non surveillé : début 22 %, fin 39 %. Versets : début 57 %, fin 50 % (toutes les
  fins communes de 2 mots y portent un mot non surveillé).
- **أجزاء fermés = nœuds** : sur 10 165 أجزاء fermés d'au moins 2 mots, 8 892 se divisent à droite et les 1 273 autres
  finissent toujours le segment ; 8 748 se divisent à gauche et les 1 417 autres l'ouvrent toujours ; 7 475 des deux
  côtés. La pause est le bord où les arbres s'arrêtent. Un texte est dans une médiane de 4 de ces arbres (2 ancrés),
  maximum 68 ; 991 textes dans aucun.
- **Problèmes** : un mot surveillé a une médiane de 9 suites différentes, un mot non surveillé 2 ; l'arbre complet de
  `و` a 2 635 nœuds d'au moins 2 textes, celui de `كَفَرُوا` 53. Fuseaux ancrés d'au moins 10 textes (449) : x est suivi de
  y dans 1 % de ses textes, y précédé de x dans 28 % (médianes) : les deux arbres sont inégaux ; 34 % des textes d'un
  fuseau sont sur une branche d'un seul texte (médiane). Branches sœurs autour d'un جزء : sur 387 702 couples, 1 641 ne
  diffèrent que par une lettre, 1 198 par un pronom, 4 050 sont deux formes d'une même racine.
- En chemin : deux attendus des tests jouets corrigés avant le premier calcul (longueur du début commun, sens de
  l'arbre inversé, rangé désormais du tronc vers le début du segment) ; la **variante sans mots surveillés isolés** a
  été ajoutée après le premier calcul, en voyant que les croisements de B, C, D et A5 venaient surtout de `و`, `ٱللَّه`
  isolés (comme à la porte, M-14).

### M-40 — Règles et classes en تكرارات, sur le Coran entier (2026-11-24, protocole fixé avant calcul)
**Décision de l'auteur** : abandonner la comparaison des deux moitiés de sourates et parcourir le Coran entier ;
remplacer le contenu des règles par les تكرارات et leur pourcentage dans le Coran ; les classes par de simples comptes
de remplacements (« oui passe-les »). Le hasard reste une marque consultable, jamais un filtre (M-22).
**Protocole** (paramètre `regles.mode: tikrar` ; segments et versets) :
1. **Cadres** : ceux du lot 3 viennent de la vue « variation » et de la vue « à vérifier » du Coran entier (plus de
   porte de travail apprise sur la moitié A ; mots surveillés du Coran entier) ; lot 4 inchangé.
2. **Un lien** (deux cases d'un cadre, ou une case et la clôture ou la rime) : sur toutes ses lignes, la combinaison
   (a, b) la plus sur-représentée, comme avant ; puis des comptes : `lignes` (lignes du lien), `quand_x` (lignes où x
   porte a), `suivent` (x porte a et y porte b), `exceptions`, `part` = suivent / quand_x, `part_dans_le_cadre` =
   lignes où y porte b / lignes, `sourates` des lignes qui suivent, `coins_manquants` (combinaisons possibles jamais
   écrites).
3. **Lecture** (une étiquette, pas un test) : « pas assez de cas » si quand_x < `lignes_min` (4) ou si x ou y n'ont
   qu'un remplissage ; « toujours » si aucune exception ; « le plus souvent » si part ≥ `souvent_min` (0,5) ;
   « parfois » sinon.
4. **Marques** : « par construction », « la grammaire décide » (inchangées) ; **marque du hasard** : une permutation
   sur toutes les lignes du lien (999 tirages), correction sur tous les liens testés ; « au-delà du hasard » si la
   valeur corrigée ≤ 0,05. Marque seulement.
5. **Catalogue** : une fiche par cadre qui porte au moins un lien « toujours » ou « le plus souvent » suivi par au moins
   `catalogue_suivent_min` (4) lignes dans au moins `catalogue_sourates_min` (2) sourates ; invariants inchangés.
6. **Classes** : les remplacements (flèches de la vue « variation » du Coran entier, un mot contre un mot), comptés une
   fois par paire de textes ; pour chaque couple : paires de textes, sourates, part du couple parmi les remplacements de
   chacun des deux mots. Une **classe** : les mots reliés de proche en proche par des couples d'au moins
   `classes_paires_min` (2) paires de textes dans au moins 2 sourates. Marque du hasard : la permutation des mots
   (chaque mot garde son nombre de remplacements), corrigée, marque seulement.
7. **Surgénération (étape 7)** : seule exception, inchangée, car deviner un texte demande une partie cachée ; elle
   garde ses règles apprises sur la moitié A (calcul à part). Son sort reste à décider (l'abandonner ou cacher une
   sourate à la fois).

**Résultats M-40** (calcul complet 910 s ; 84 tests verts, dont 3 nouveaux ; les anciens tests des règles, du catalogue
et des classes sont maintenant lancés en mode « test », toujours utilisé par l'étape 7) :
- **Lot 3** (segments) : 1 895 cadres, 9 521 lignes, 3 548 points de choix ; 8 988 liens hors « à vérifier » :
  « toujours » 240, « le plus souvent » 270, « parfois » 198, « pas assez de cas » 8 280 ; 184 portent la marque du
  hasard (116 « toujours », 57 « le plus souvent », 11 « parfois ») ; parmi les liens nets, 38 par construction,
  10 « la grammaire décide », 463 sans marque. Avant (moitiés A / B) : 16 confirmés, 13 au-dessus du hasard.
  Versets : 27 « toujours », 25 « le plus souvent », 39 « parfois ».
- **Lot 4** (segments) : 195 cadres courts ; « toujours » 156, « le plus souvent » 218, « parfois » 151 ; marque du
  hasard 269.
- **Catalogue** : 225 fiches (143 du lot 3, 82 du lot 4) et 35 venues de « à vérifier » ; 738 liens nets, dont 393
  « toujours » ; 368 portent la marque du hasard.
- **Classes** : 678 remplacements, 553 couples ; 59 « se remplacent » (au moins 2 paires de textes dans au moins 2
  sourates), 493 une seule fois ; 25 classes (79 mots, la plus grande 8). En tête : `إِنّ / و` 30 paires de textes,
  `هُو / ٱللَّه` 9, `إِنّه / و` 7, `رَبّكَ / ٱللَّه` 6, `بَصِير / عَلِيم` 5, `قُل / و` 5, `يَعْقِلُون / يَعْلَمُون` 5. Les sourates
  d'un couple sont celles de ses textes (un texte répété en compte plusieurs).
- **Ce qu'il faut savoir pour lire** : « toujours » ne suffit pas seul ; la colonne « b dans tout le cadre » dit si b
  était déjà presque partout (`تَجْرِى مِن …1 ٱلْأَنْهَٰر` : après `جَنَّٰت`, `تَحْتهَا` 26 fois sur 26, mais 92 % dans tout le
  cadre). Les liens « toujours » les plus nombreux restent ceux de la pause (le cadre finit le segment → le segment est
  à l'intérieur du verset), comme avant.
- **Surgénération** : inchangée (règles de la moitié A, en mode « test ») : 36 % de réussite contre 33 % pour la
  fréquence.
- En chemin : la fin du calcul plantait sur l'écriture de « → » quand la sortie est redirigée (console Windows) ;
  sortie mise en UTF-8. Un test oubliait ses imports (corrigé).

### M-41 — Essai de lecture de trois arbres (2026-11-24, protocole fixé avant calcul)
**Demande de l'auteur** : « Oui, testons-la » : lire trois arbres avec une méthode fixée à l'avance, pour juger si
l'idée des arbres (M-39) apprend quelque chose de plus que les familles et le catalogue. Exploratoire, segments souples,
Coran entier, en تكرارات (M-40) ; aucun test, aucune interprétation (règle 5).
**Les trois troncs** (fixés avant la lecture ; aucune forme arabe tapée, chacune est prise dans une table) :
1. **la clôture** : `عَلِيم`, le mot de clôture du premier couple des classes qui relie deux mots de fin de verset
   (`بَصِير / عَلِيم`, table `classes_souple.csv`) ; arbre à deux faces ;
2. **l'ajout d'une lettre** : la lettre collée qui sépare le plus souvent deux branches sœurs (même base, une forme =
   lettre + l'autre) après un جزء fermé ancré d'au moins 2 mots (calculée : `فَ`, 17 fois), et le جزء qui porte le plus
   de ces sœurs, à égalité celui qui a le plus de textes : `ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت` ; arbre à deux faces ;
3. **le fuseau inégal** : `مُوسَى`, le y de `و … مُوسَى` (table `arbres_fuseaux_souple.csv`), l'exemple du problème 3
   déjà montré à l'auteur ; arbre à deux faces et fuseau.
**La méthode de lecture** (la même pour les trois, calculée par `etude/lecture.py`) ; une ligne = une occurrence du
tronc dans un texte distinct :
1. **Tronc** : textes, occurrences dans le Coran (répétitions comprises), sourates ; place dans le segment (début, fin,
   milieu, tout le segment) ; part des occurrences en fin de verset.
2. **Premier nœud**, de chaque côté : les branches (mot suivant ou précédent, ou le bord du segment), leurs textes et
   sourates, la branche dominante et sa part, la liberté (bits).
3. **Variété des successeurs** (Harris) : en partant du tronc et en suivant la branche dominante, à chaque pas le
   nombre de suites différentes et la liberté ; jusqu'à 6 pas, arrêt quand moins de 2 textes ou au bord du segment.
   Un pic de variété marque une jointure.
4. **Chemins** : le tableau croisé du mot d'avant et du mot d'après (premiers nœuds des deux faces), en lignes ; pour
   chaque mot d'avant qui a au moins `lignes_min` (4) lignes : le mot d'après dominant, « toujours » / « le plus
   souvent » / « parfois » comme en M-40 ; à côté, la part de ce mot d'après dans tout l'arbre.
5. **Contexte** de chaque branche du premier nœud : part en fin de verset, rime dominante (dernière lettre du verset),
   sourates.
6. **Jumelles** : branches sœurs d'un même nœud qui ne diffèrent que par une lettre ou un pronom (codes E1, E2 du
   comparateur), avec la lettre ajoutée quand une forme est l'autre plus des lettres devant ; liberté du nœud par
   formes et par bases (les jumelles réunies).
7. **Absences** : dans le tableau croisé, les combinaisons jamais écrites dont la ligne et la colonne ont chacune au
   moins 3 lignes, avec le nombre attendu si les deux côtés étaient indépendants (simple produit des parts, pas de
   test).
8. **Retour au texte** : la concordance (avant | tronc | après), triée par branches, avec les références.
9. **Face aux autres vues** : en combien de familles (groupes de l'étage 2, `noyaux_souple.csv`) se dispersent les
   textes de l'arbre, combien n'y sont dans aucune ; combien de fiches du catalogue ont un cadre qui contient le tronc.
**Jugement** : l'auteur juge si la lecture lui apprend quelque chose ; je note seulement ce que l'arbre montre et que
ces deux vues ne montrent pas (des comptes, pas un sens).

**Résultats M-41** (page `sorties/lecture_arbres_souple.html` ; table `lecture_arbres.json` ; calcul à part :
`python -m etude.calcul_lecture`, environ 70 s ; module `etude/lecture.py`, 7 tests nouveaux ; statut ملاحظ) :
- **Écart au protocole** : la règle du tronc 2, appliquée telle qu'écrite (à égalité de sœurs, le plus de textes),
  donne `و عَمِلُوا ٱلصَّٰلِحَٰت` (51 lignes) et non `ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت` que le protocole nommait par
  erreur ; la règle est gardée.
- **Arbre 1, `عَلِيم`** (54 textes, 106 occurrences, 32 sourates ; toujours dans un segment qui finit le verset) :
  avant 20 branches (3,70 bits ; `ٱللَّه` 15, `سَمِيع` 6, `شَىْء` 6) ; après 10 branches (1,94 bit ; bord du segment
  65 %). Chemins : après `سَمِيع` et après `شَىْء`, bord du segment 6 sur 6 (« toujours ») ; après `ٱللَّه` directement,
  jamais le bord (0 ligne pour 9,7 attendues), mais `بِمَا` 5, `بِذَات`, `حَكِيم`… Formes jumelles du tronc :
  `ٱلْعَلِيم` 19 textes, `عَلِيما` 13 (arbres séparés). Autres vues : 4 familles + 11 textes hors familles ; 7 fiches du
  catalogue.
- **Arbre 2, `و عَمِلُوا ٱلصَّٰلِحَٰت`** (50 textes, 33 sourates) : variété des successeurs avant le tronc 3, 4, puis 16
  (la jointure : la formule est `ٱلَّذِين ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت`) ; après, 29 branches dès le premier pas
  (4,43 bits par formes, 4,11 par bases). Jumelles `لَهم` 7 / `فَلَهم` 2. À la jointure, **lu par lettre** : 6 lignes
  sur 45 ont un mot en `فَ` après ; les 5 lignes avec `أَمَّا` ou `فَأَمَّا` avant en ont toutes un, la 6e est 95:6
  (`إِلَّا`). C'est le lien de la grammaire après `أَمَّا` ; invisible par formes. Autres vues : 2 familles (la plus grande
  42) + 7 hors familles ; 3 fiches.
- **Arbre 3, `مُوسَى`** (107 textes, 34 sourates) : avant 48 branches (4,90 bits), après 50 (4,85) : pas une formule.
  Chemins locaux : `ءَاتَيْنَا` → `ٱلْكِتَٰب` 9 sur 13, `قَال` → `لِقَوْمه` 6 sur 17, `إِلَى` → `أَن` 4 sur 7,
  `أَرْسَلْنَا` → `بِـَٔايَٰتنَا` 3 sur 4. 71 textes sur 107 hors de toute famille ; 3 fiches. Forme jumelle `يَٰمُوسَى` 24.
- **Ajoutés après la première lecture** (hors protocole, marqués sur la page) : le tronc prolongé jusqu'à la jointure
  (suite dominante ≥ 90 % des lignes) et le tableau croisé relu à cet endroit ; la lecture du nœud par lettre ; les
  formes jumelles du tronc.
- **Ce que l'essai suggère** (à juger par l'auteur) : la lecture apporte par les **chemins** (étape 4) et par la
  **variété des successeurs** (étape 3), que ni les familles ni le catalogue ne donnaient ; peu par la liberté seule
  (gonflée par les branches d'une ligne) et par les absences (presque toutes attendues à moins de 1,5 ligne, sauf
  `ٱللَّه` → bord) ; les jumelles se lisent par lettre ; sur un mot libre, l'arbre est une concordance qui trouve de
  nouveaux troncs.

### M-42 — Couverture du Coran et paires manquées (2026-11-24, protocole fixé avant calcul)
**Demandes de l'auteur** : « combien représentent ces segments de tout le Coran ? » ; « je veux revoir le choix des
paires : est-il pertinent ? y a-t-il des paires qu'on peut louper ? ». Description, sans test ; segments souples et
versets ; Coran entier (porte du Coran entier, comme M-40).
**1. Couverture.** Unité de compte : la case (un mot du texte, la واو collée mise à part, D-02), hors basmala ; aussi
le mot du texte et le verset. Pour chaque occurrence de segment : son texte est-il (a) dans au moins une paire de la
porte, par vue (variation, formule, à vérifier) ; (b) répété à l'identique ailleurs (التكرار) ; (c) trop court pour
les paires (moins de 4 cases, niveau C, traité seulement par les cadres) ; (d) rien de cela. Parts des cases, des mots
et des versets (un verset est touché si au moins une de ses cases est dans un segment en paire). Par sourate : la part
des cases en paire (graphique).
**2. Paires manquées : quatre sondes**, chacune comptée et illustrée d'exemples (les paires qui ont le plus de mots
communs), aucune n'entre dans l'analyse sans décision de l'auteur :
- (a) **par bases** : la porte 1 refaite en remplaçant chaque forme par sa base (même forme sans pronom ni lettre
  collée ; un mot surveillé reste surveillé) ; les paires qui y entrent et pas dans la porte par formes, et parmi elles
  celles où au moins la moitié des bases du plus long texte sont communes (une « variation » qui ne se voit qu'aux
  bases, ex. une clôture à l'accusatif) ;
- (b) **trop courts** : textes de 2 ou 3 cases et leurs occurrences (exclus des paires par M-03) ;
- (c) **mots surveillés seuls** : paires d'au moins 4 formes communes distinctes qui n'atteignent pas 4 mots comptés
  (les mots surveillés hors suites) ;
- (d) **coupure des segments** : paires de la porte des versets dont aucun couple de segments n'est en paire dans la
  porte des segments souples.

**Résultats M-42** (page `sorties/couverture.html` ; table `couverture.json` ; calcul à part :
`python -m etude.calcul_couverture`, environ 135 s ; 1 test nouveau ; statut ملاحظ) :
- **Couverture, segments souples** (86 968 cases, 77 433 mots, 6 236 versets) : 74 % des cases (73 % des mots) sont
  dans un segment qui a au moins une paire ; 2 % seulement répétés à l'identique ; 3 % dans des segments trop courts ;
  **22 % dans rien**. 71 % des versets ont au moins une case en paire, 19 % aucune case touchée. Par vue : variation
  34 % des cases, formule 64 %, à vérifier 13 % (un segment peut être dans plusieurs). Par sourate : de 0 % (102, 106,
  108, 109) à 91 % (61). **Versets pris comme textes** : 86 % des cases en paire, 12 % dans rien.
- **(a) Par bases** : la porte 1 refaite sur les bases compte 25 764 paires ; **7 663** n'étaient pas dans la porte par
  formes, dont **498** où au moins la moitié des bases du plus long texte sont communes : de vraies variations
  manquées, surtout la clôture à l'accusatif avec `كَان` (`إِنّ ٱللَّه غَفُور رَحِيم` / `إِنّ ٱللَّه كَان غَفُورا رَحِيما`),
  l'article (`صِرَٰطا مُسْتَقِيما` / `ٱلصِّرَٰط ٱلْمُسْتَقِيم`), la lettre ou le pronom collés (`لَا يَسْتَأْخِرُون` /
  `فَلَا يَسْتَـْٔخِرُون`, `لَهنّ` / `لَكُم`).
- **(b) Trop courts** : 932 textes de 2 ou 3 cases, 1 152 occurrences.
- **(c) Mots surveillés seuls** : 118 884 paires ; les exemples sont des textes sans parenté visible (`و`, `ٱللَّه`,
  `عَلَيهم`…) : la règle des mots surveillés fait son travail.
- **(d) Coupure des segments** : 13 432 paires de versets sans aucun couple de segments en paire, dont 25 seulement de
  la vue « variation » (ex. 2:147 / 3:60, `تَكُونَنّ` / `تَكُن`, qui relève aussi des bases) : la coupure perd peu de
  variations.
- **Présentation** (demande de l'auteur, même jour) : chaque référence « sourate:verset » des pages s'ouvre sur le
  texte du verset (Tanzil, lu seulement), avec verset précédent / suivant ; `versets.js` et `refs.js` écrits par le
  calcul principal et posés dans les pages déjà écrites. Serveur local de lecture ajouté au `.claude/launch.json` du
  projet (`mutashabihat-sorties`).
- **Complément (même jour)** : pourquoi ces 498 paires ne sont pas en type A. (1) La typologie ne range que les paires
  entrées par la porte, qui ne compte que des formes identiques (تطابق) ; (2) même entrées, le type A demande au moins
  la moitié de **formes identiques** du plus long texte : 35 seulement y arrivent. En comptant aussi les mots alignés
  qui ne diffèrent que d'une lettre ou d'un pronom (E1, E2 : le تشابه du document), les 498 y arrivent toutes. Toutes
  ne sont pas de vraies variations (ex. `و لَهم عَذَاب أَلِيم بِمَا كَانُوا يَكْذِبُون` / `و مَا كَان ٱللَّه مُعَذِّبهم…`) :
  les meilleures le sont. Question M-42 reformulée : compter les mots تشابه (E1, E2) à la porte et dans le degré du
  type A, avec une marque ?

### M-43 — La formule (2026-11-24, proposition, à valider par l'auteur avant tout code)
**Demande de l'auteur** : traiter d'abord le problème de la formule. **Constat** : le mot sert aujourd'hui à trois
choses : (a) un segment entier répété à l'identique dans au moins 2 sourates (422 ; 77 refrains dans une seule
sourate) ; (b) la vue « formule » (paires de la porte qui ont moins de la moitié de mots identiques), remplacée depuis
par les types B, C, D ; (c) le type B « formule partagée » (un bloc identique d'au moins 3 mots, critère tiré de la
validation M-31, jamais confirmé). Il manque aussi une liste des formules et une fiche de chaque formule.
**Proposition** :
1. **Un seul sens** : une formule est une suite fixe de mots (un جزء fermé) qui revient dans au moins 2 textes. Elle
   est **entière** quand elle fait tout le segment (la répétition), **partagée** quand elle est dans des textes
   différents (type B).
2. **Longueur** : au moins 3 mots (critère de B) ; une suite de 2 mots avec au moins un mot non surveillé est une
   **formule courte**, gardée et marquée (l'auteur : toute suite de deux mots fait partie des متشابهات). Comptes
   actuels (أجزاء fermés, segments souples) : 5 157 de 3 mots ou plus (4 539 dans au moins 2 sourates) ; 10 165 de
   2 mots ou plus.
3. **Le nom de vue « formule » disparaît** : la vue devient « partage » (types B, C, D) sur les pages.
4. **Une page « Formules »** : une fiche par formule : textes, sourates, place dans le segment (début, fin, milieu,
   tout le segment), fin de verset, le dégradé (les formules plus longues qui la contiennent, les plus courtes qu'elle
   contient, avec leurs comptes), ce qui vient avant et après (la lecture M-41), les références cliquables.
5. **Validation** : le second échantillon à l'aveugle de M-32 (40 paires B et D), pour confirmer le seuil de 3 mots.

### M-44 — Des pourcentages à la place des lectures ; la racine pour les paires manquées (2026-11-24, protocole fixé avant calcul)
**Demandes de l'auteur** : remplacer « toujours », « le plus souvent », « parfois » par des pourcentages (le nombre de
تكرار par rapport au nombre dans tout le Coran) ; pour les paires manquées, ajouter le critère de la racine
(`غَفُور` et `غَفُورا` appartiennent au même ensemble des صيغ de la racine).
**1. Les règles en pourcentages** (affichage ; les comptes de M-40 ne changent pas) :
- les pages ne montrent plus les mots de lecture ; chaque lien montre trois parts :
  (i) **dans le cadre, quand x porte a** : suivent / quand x (ex. 6 / 6 = 100 %) ;
  (ii) **b dans tout le cadre** : lignes du cadre où y porte b / lignes du lien ;
  (iii) **b dans tout le Coran** (nouveau) : occurrences de b dans le Coran (une suite de 1 à 4 formes, comptée dans
  les segments du découpage ; pour la clôture, les segments de cette clôture ; pour la rime, les versets de cette
  rime), et la part de ces occurrences qui sont dans ce cadre après a (occurrences des lignes qui suivent) ; aucune
  part pour un remplissage vide ou un bord (Ø, ^, $) ;
- les graphiques rangent les liens par tranches de pourcentage (100 %, 75–99 %, 50–74 %, moins de 50 %, moins de 4
  lignes) ;
- le catalogue garde son critère, dit en pourcentage : au moins 50 % (i), suivi par au moins 4 lignes dans au moins
  2 sourates ; l'étiquette reste seulement dans les tables CSV (colonne `lecture`).
**2. Sonde (e), par racines** : chaque mot est remplacé par sa racine quand il en a une (sinon sa forme) ; mots
surveillés recalculés sur cette écriture (sans racine, ou dans au moins 2 % des textes) ; porte 1 refaite. On compte
les paires nouvelles (ni dans la porte par formes, ni dans la porte par bases), et parmi toutes les paires hors de la
porte par formes, celles qui atteignent la moitié du plus long texte quand on compte les mots alignés identiques (E0),
de même base (E1, E2) et de même racine (E3), séparément pour E0 + E1 + E2 et E0 + E1 + E2 + E3. Exemples : les paires
qui n'entrent que par la racine.

**Résultats M-44** (calcul complet 879 s ; sondes 124 s ; 2 tests nouveaux) :
- **Pourcentages** : les pages des règles, des cadres courts, du catalogue et de la lecture d'arbres ne montrent plus
  de mots de lecture ; les tranches sont « 100 % », « 50 à 99 % », « moins de 50 % », « moins de 4 lignes » (exactement
  les anciennes lectures). Nouvelle colonne **b dans tout le Coran** (9 414 liens sur 9 834 en ont une) ; exemple :
  `ٱلْحَمْد لِلَّه`, après `رَبّ` → `ٱلْعَٰلَمِين` : 6 lignes sur 6 (100 %), 32 % dans tout le cadre, et 6 des 61
  occurrences de `ٱلْعَٰلَمِين` dans le Coran (10 %). Pour la clôture et la rime, la part dans le Coran est presque
  toujours très petite (6 sur 6 236 segments) : elle dit peu.
- **(e) Par racines** : la porte 1 refaite sur les racines compte 32 695 paires ; 10 156 n'entraient ni par les formes,
  ni par les bases. Sur les 17 819 paires (textes d'au moins 4 cases) qui entrent par les bases ou les racines mais pas
  par les formes, la moitié des mots du plus long texte est alignée pour **74** en formes seules, **587** avec les mots
  de même base, **1 443** avec aussi les mots de même racine, dont **856 grâce à la racine seule**. Ce que la racine
  ajoute, ce sont surtout les verbes dont la personne change (`يُجْزَوْن` / `تُجْزَوْن`, `يَعْلَم` / `نَعْلَم`,
  `يُسِرُّون` / `تُسِرُّون`, `يَرْزُق` / `تَرْزُق`), et des صيغ voisines (`رُسُله` / `رَسُوله`, `يُبَيِّن` / `بَيَّنَّا`) ;
  quelques-unes restent faibles (7:188 / 21:66).
- **Complément M-42 (2026-11-27, après lecture de l'auteur : « (a) et (e) sont des متشابهات claires, le reste moins »)** :
  la page montre maintenant des exemples pour (b) et pour les 25 paires « variation » de (d). (b) : parmi les textes de
  2 ou 3 cases, **164 paires** ne diffèrent que par une seule zone avec au moins 2 mots identiques (22 de plus par les
  bases) : `و بِئْس ٱلْمَصِير` / `و بِئْس ٱلْمِهَاد`, `قَلِيلا مَا تَذَكَّرُون` / `قَلِيلا مَا تَشْكُرُون`, `ذَٰلِك ٱلْفَوْز
  ٱلْعَظِيم` / `ٱلْكَبِير`… ; elles servent à construire les cadres courts (M-26) mais ne sont montrées nulle part comme
  paires. (d) : sur les 25, deux sont claires (2:147 / 3:60, déjà retrouvée par les bases ; 26:59 / 44:28), les autres
  partagent surtout `مَا فِى ٱلسَّمَٰوَٰت و ٱلْأَرْض` ou une clôture. (c) reste une vérification : rien à reprendre.

### M-45 — Portes par bases et par racines : leur relation ; M-03 revue (2026-11-27, protocole fixé avant calcul)
**Questions de l'auteur** : deux portes de plus (bases, racines) posent-elles un problème de lecture ? Comment voir la
relation entre les paires de chaque porte ? Un problème avec les arbres ? Faut-il revoir M-03 (textes de 3 cases et
moins hors des paires) pour gagner d'autres متشابهات ? Segments souples, Coran entier ; description, le hasard en
marque (M-40).
**1. Relation entre les portes.** Les paires qui atteignent la moitié des mots alignés seulement grâce aux bases (E1,
E2), puis seulement grâce aux racines (E3) (sonde M-44) : pour chacune, (i) ses deux textes ont-ils déjà une paire par
formes ; (ii) sont-ils déjà dans le même ensemble relié par les paires « variation » par formes (de proche en proche) ;
(iii) combien de textes n'avaient aucune paire. Une paire qui relie deux textes déjà reliés ne fait que doubler un
chemin ; une paire qui relie deux ensembles les réunit ; une paire qui touche un texte sans paire en ajoute un.
**2. M-03 revue.** Paires de textes de 2 ou 3 cases à une seule zone avec au moins 2 mots identiques, selon trois
critères : (a) tous ; (b) au moins un mot identique non surveillé ; (c) une suite identique de 2 mots qui contient un mot
non surveillé. Chacun comparé au texte mélangé de M-03 (les mots échangés entre segments, longueurs gardées ; 3
tirages, graine fixe ; mêmes mots surveillés) : le rapport réel / hasard dit si le critère sépare les variations des
rencontres de mots fréquents. Aussi : textes de 3 cases (avec un mot non surveillé) contenus tels quels dans un texte
plus long (l'inclusion ; ils relèvent de la formule, M-43).

**Résultats M-45** (page `sorties/portes_elargies.html` ; table `portes_elargies.json` ; calcul à part :
`python -m etude.calcul_portes_elargies`, environ 70 s ; 2 tests nouveaux) :
- **Relation entre les portes** : 513 paires n'atteignent la moitié des mots alignés que par les bases : 126 relient
  deux textes déjà reliés de proche en proche par les variations par formes, **295 réunissent deux ensembles** jusque-là
  séparés, 92 ajoutent un texte sans paire (75 textes nouveaux). Par les racines (ajoutées après les bases) : 856
  paires, 315 déjà reliés, **425 réunissent deux ensembles**, 116 ajoutent un texte (88 nouveaux). Les portes élargies
  servent surtout de **ponts** entre des familles que les formes séparent.
- **M-03 revue** (textes de 2 ou 3 cases, une seule zone, au moins 2 mots identiques ; réel / texte mélangé, moyenne de
  3 tirages) : (a) tous : 190 / 380 (le hasard en fait deux fois plus : M-03 confirmée pour ce critère) ; (b) au moins
  un mot identique non surveillé : **113 / 9,7** (9 %) ; (c) une suite identique de 2 mots avec un mot non surveillé :
  **93 / 3,0** (3 %). Avec un mot rare en commun, les paires courtes ne sont plus des rencontres de hasard :
  `و بِئْس ٱلْمَصِير` / `و بِئْس ٱلْمِهَاد`, `قَلِيلا مَا تَذَكَّرُون` / `تَشْكُرُون`, `فَوَيْل يَوْمَئِذ لِلْمُكَذِّبِين` /
  `وَيْل يَوْمَئِذ…`. Inclusion : 81 textes de 3 cases contenus tels quels dans un texte plus long (233 couples),
  qui relèvent de la formule.
- **Complément M-45 (question de l'auteur : un mot change par la base et un autre par la racine dans le même
  segment ?)** : oui, chaque mot aligné compte à son propre échelon (E0, E1-E2, E3) ; la marque de la paire est le
  premier échelon où elle atteint la moitié. Paires mixtes : 103 des 513 paires « par bases » ont aussi des mots de
  même racine (la marque les cache) ; 401 des 856 paires « par racines » ont aussi des mots de même base (ex. 2:134 /
  16:93 : `تُسْـَٔلُون` / `لَتُسْـَٔلُنّ` par la base, `كَانُوا` / `كُنتُم` et `يَعْمَلُون` / `تَعْمَلُون` par la racine).
  À prévoir : la marque dit aussi la composition (n mots par base, m par racine). Attention : la racine aligne aussi
  des mots comme `ءَالِهَة` / `ٱللَّه` (même racine dans l'annotation), d'où la marque à part.

### M-46 — L'échelle des portes, M-03 assouplie, la composition de chaque paire (2026-11-27, protocole fixé avant calcul)
**Décision de l'auteur** : « on applique l'échelle de portes et l'assouplissement de M-03 » ; « chaque paire porte sa
composition, par exemple 1 mot par base, 2 par racine : c'est important, peut-être que ça va nous aider dans l'étude
des logiques des صيغ ».
**Protocole** (paramètres `porte.echelle`, `porte.courtes`) :
1. **L'échelle** (après les portes 1, 2, 3 par formes, inchangées) : candidats = la porte 1 refaite sur les bases et sur
   les racines (mots surveillés recalculés sur chaque écriture, comme M-44) ; une paire qui n'est entrée par aucune
   porte par formes, dont les deux textes ont au moins 4 cases, entre si les mots alignés atteignent la moitié du plus
   long texte : en comptant les identiques et les mots de même base (E1, E2) → porte **« bases »** ; sinon en comptant
   aussi les mots de même racine (E3) → porte **« racines »**. Ces paires vont dans la vue « variation » (marquées) et
   dans le type A de la typologie (marque « par bases » / « par racines »).
2. **M-03 assouplie** : deux textes de 2 ou 3 cases, une seule zone de changement, au moins 2 mots identiques dont au
   moins un mot non surveillé (critère b de M-45) → porte **« courte »**, niveau C, vue « variation ». Les autres textes
   courts restent hors des paires (cadres courts, أجزاء, formules).
3. **La composition** de chaque paire (toutes les portes) : nombre de mots alignés identiques, de même base, de même
   racine ; et la liste des mots alignés non identiques avec leur nature (« base » ou « racine »). Une table
   `tachabuh_{d}.csv` les réunit sur toutes les paires (forme du premier texte, forme du second, nature, racine,
   nombre de paires, portes) : la matière pour l'étude des صيغ.
4. **Tout le reste est recalculé** (familles, réseau, règles, catalogue, classes, typologie) ; le hasard de la porte est
   refait avec les nouvelles portes (mêmes mots surveillés que le texte réel). Attendu (sondes M-44, M-45, segments) :
   environ 513 paires « bases », 856 « racines », 113 « courtes ».

**Résultats M-46** (calcul complet 1 256 s ; 4 tests nouveaux) :
- **Paires** (segments souples) : 29 443 (avant 27 887) : porte « bases » **587**, « racines » **856**, « courte »
  **113** (comme les sondes : les 587 comprennent les 74 paires qui avaient déjà la moitié de formes identiques mais
  plusieurs zones, et n'entraient par aucune porte). Versets : 128, 246, 26. Hasard de leur case (texte mélangé) :
  1 à 4 % pour « bases » et « racines » selon la longueur, 10 % pour « courte ».
- **Typologie** : toutes rangées en A avec leur marque ; A4 4 308, A3 2 159, A5 2 017, A2 556, A1 480 ; B, C, D
  inchangés.
- **Qualité, à surveiller** : ces paires ont plus de zones que les variations par formes (zones ≥ 3 : 318 des 587
  « bases », 422 des 856 « racines ») et des textes plus longs (médiane 9 et 11 mots). En tête de la vue triée par
  degré, des paires « racines » à la limite : 8 mots identiques et 1 de même racine sur 17 (14:32 / 29:63), où le mot
  de racine (`ٱلسَّمَاء` / `ٱلسَّمَٰوَٰت`) fait passer la moitié. À vérifier à l'aveugle.
- **Composition et table des صيغ** : `tachabuh_souple.csv`, 4 231 couples de formes alignées (1 384 par la base,
  2 847 par la racine), sur toutes les paires. En tête par la racine : `ٱلسَّمَاء` / `ٱلسَّمَٰوَٰت` 326 paires,
  `لَـَٔايَة` / `لَـَٔايَٰت` 107, `صَٰلِحا` / `ٱلصَّٰلِحَٰت` 73, `جَنَّٰت` / `ٱلْجَنَّة` 70, `قَال` / `قُل` 64,
  `كَانُوا` / `كُنتُم` 55, `تَعْمَلُون` / `يَعْمَلُون` 43, `ءَامَنُوا` / `يُؤْمِنُون` 38 : le singulier et le pluriel,
  la personne et le temps du verbe, le verbe et le participe. Limite : `لِلَّه` / `ٱللَّه` (530) est rangé « par
  racine » parce que l'annotation donne une autre base au mot avec la lettre collée (l'alif tombe) ; c'est en fait une
  lettre collée.
- **Correction après le premier calcul (même jour)** : avec les paires « bases » et « racines » dans les familles, la
  plus grande famille passe de 807 à 1 671 textes (formes seules : 807 ; + courtes : 807, 63 familles de plus ;
  + bases : 1 079 ; + racines : 1 671, les familles se fondent). C'est contraire à ce qui avait été annoncé à l'auteur
  avant sa décision (les résultats par formes restent tels quels ; les liens « bases » et « racines » sont des ponts,
  d'une autre couleur). Donc : les familles, le réseau, les cadres des règles et les classes se construisent sur la vue
  « variation » **sans** les paires « bases » et « racines » (paramètre `porte.familles_echelle: false`, fonction
  `vue_familles`) ; ces paires restent dans la vue « variation », la typologie, la composition et la table des صيغ.
  Les paires courtes entrent dans les familles (807 familles, 984 noyaux, la plus grande 807). Deux tests mis à jour
  (le type A compte l'échelle ; les chiffres des familles). Le premier commit de M-46 avait été fait avec ces deux
  tests en échec ; corrigé par le commit suivant.

### M-47 — Validation à l'aveugle des nouvelles portes (2026-11-27, protocole fixé avant le tirage)
**Décision de l'auteur** : « Oui, l'échantillon ».
**Tirage** (graine fixe 20261127, dans `fiches_souple.csv` après M-46) : 20 paires de la porte « bases », 20 de la porte
« racines », 20 de la porte « courte » ; et deux groupes **témoins**, pour que l'auteur ne puisse pas deviner d'où vient
une paire et pour comparer : 10 paires de la vue « variation » par formes (portes 1, 2, 1+2, au moins la moitié de mots
identiques ; validée en M-31) et 10 paires de « partage faible » (portes 1, 2, 1+2, moins de la moitié de mots
identiques, plus long bloc commun de moins de 3 mots). 80 paires mêlées, numérotées au hasard ; la page ne dit ni la
porte, ni la composition ; les références s'ouvrent sur le verset. Une seule question, comme en M-31 : « ces deux
textes forment-ils une vraie متشابهة ? » (oui / non / incertain, commentaire facultatif).
**Mesures** : pour chaque groupe, la part de « oui » parmi les oui et non, avec sa marge à 95 % (Wilson) ; le nombre
d'incertains. **Règle fixée avant le tirage** : une porte reste dans la vue « variation » si au moins 2 paires sur 3 de
ses réponses tranchées sont « oui » ; sinon ses paires passent dans la vue « à vérifier » (gardées, marquées, hors des
familles et des règles). Les témoins servent de repère : si la vue « variation » par formes tombe elle-même sous 2 sur
3, la règle n'est pas appliquée et on en parle d'abord.
**Incident (2026-11-28)** : le bouton « Télécharger » ne produit pas de fichier dans le navigateur de l'application, et la
mémoire de ce navigateur était vide quand on a voulu relire les réponses : réponses perdues. Correction : un petit serveur
(etude/serveur.py, 127.0.0.1 seulement) sert les pages et reçoit chaque réponse dès qu'elle est donnée ; il l'écrit dans
sorties/tables/validation_m47_reponses.csv (et .json), et la page la relit à l'ouverture. Ouverte comme simple
fichier, la page garde l'ancien fonctionnement, plus un bouton « Copier mes réponses » (texte à coller dans la
conversation). La page a été réécrite avec le même tirage (clé identique, vérifiée par empreinte).

**Résultats (2026-11-28)**. Les réponses avaient été téléchargées dans le dossier Téléchargements de l'auteur (le bouton
marchait dans son navigateur ; deux copies identiques, 80 réponses sur 80) ; copiées dans
sorties/tables/validation_m47_reponses.csv. Part de « oui » parmi les réponses tranchées (marge à 95 %, Wilson) :

| groupe | oui | non | incertain | part de oui | marge |
|---|---|---|---|---|---|
| porte « bases » | 15 | 1 | 4 | 94 % | 72–99 % |
| porte « racines » | 13 | 3 | 4 | 81 % | 57–93 % |
| porte « courte » | 19 | 0 | 1 | 100 % | 83–100 % |
| témoin variation par formes | 9 | 0 | 1 | 100 % | 70–100 % |
| témoin partage faible | 3 | 5 | 2 | 38 % | 14–69 % |

**Application de la règle fixée d'avance** : le témoin « variation » est au-dessus de 2 sur 3, la règle s'applique ; les
trois portes sont au-dessus de 2 sur 3 et **restent dans la vue « variation »**. Rien ne change dans le code ni dans les
tables (c'était déjà l'état depuis M-46). Les deux témoins s'écartent nettement (100 % contre 38 %) : les réponses ne sont
pas des « oui » donnés à tout. La porte « racines » est la moins nette (3 non, 4 incertains sur 20, marge basse 57 %) ;
avec 20 paires par porte, la règle garde une porte, elle ne la mesure pas au pourcent près.
Page : sorties/validation_m47_resultats.html (deux graphiques ; liste des paires jugées « non » ou « incertain »,
avec leur origine et leur composition).

### M-48 — La formule : mise en œuvre de M-43 (2026-11-28, protocole écrit avant le calcul)
**Décision de l'auteur** : « oui tu procèdes pour la formule M-43 ».
**Définition (un seul sens)** : une **formule** est un جزء fermé (M-34 : suite de mots identiques présente dans au moins
2 textes, gardée si elle n'est pas toujours prolongée de la même façon) d'**au moins 3 mots**. Un جزء fermé de **2 mots**
dont au moins un mot n'est pas surveillé (M-16) est une **formule courte**, gardée et marquée. Les أجزاء de 2 mots faits
seulement de mots surveillés et les mots seuls ne sont pas des formules. Découpage : segments souples.
**Pour chaque occurrence** (un texte qui porte la formule) : la **place** dans le segment : *tout le segment*, *début*,
*fin* ou *milieu* ; *fin de verset* quand la formule finit le segment et que le segment ferme son verset. Une formule est
**entière** dans un texte qu'elle remplit tout entier (la répétition), **partagée** dans les autres.
**Fiche de chaque formule** : nombre de textes, d'occurrences, de sourates ; places ; part en fin de verset ; le
**dégradé** (formules plus longues qui la contiennent, plus courtes qu'elle contient, avec leurs comptes) ; ce qui vient
**avant** et **après** (les mots voisins et leur nombre de sortes, la variété de Harris de M-41) ; les références.
**Sorties** : 	ables/formules_souple.csv (toutes) ; page ormules_souple.html (graphiques : longueur, nombre de
sourates, place ; les fiches des formules les plus répandues ; une recherche). Sur les pages, la vue « formule »
(paires de moins de la moitié de mots identiques) est **renommée « partage »**, pour que le mot « formule » n'ait plus
que ce sens. Le type B de la typologie (« formule partagée ») garde son nom : il désigne une paire qui partage une formule.
**Pas de test au hasard** : c'est un inventaire (M-22) ; description seulement (règle 5).
**Ensuite** (point 5 de M-43) : le second échantillon à l'aveugle de M-32, pour confirmer le seuil de 3 mots.

**Résultats M-48 (2026-11-28)** (segments souples) : **5 556 formules** de 3 mots ou plus (5 157 أجزاء fermés + 399
répétitions jamais prises dans un texte plus long), dont 4 901 dans au moins deux sourates ; 4 825 ne font jamais tout
un segment ; **4 170 formules courtes**. Par longueur : 3 mots 2 731, 4 mots 1 304, 5–6 : 1 015, 7–10 : 432, 11 et plus
74. Place, par occurrence : milieu 9 981, début 5 115, fin 3 933, tout le segment 1 593 ; sur les 5 526 occurrences
qui finissent leur segment, 3 370 finissent aussi le verset. Versets pris comme textes : 6 068 formules, 4 109 courtes.
Page `formules_souple.html` (trois graphiques, 520 fiches, recherche) ; table `formules_{d}.csv` (toutes) ; la vue
« formule » s'appelle « partage » sur les pages ; lien « Formules » dans la navigation. 115 tests verts.
**Constat (question pour l'auteur)** : 591 formules finissent par la واو seule (ex. `ٱلَّذِين ءَامَنُوا و`, 70
occurrences) et 1 458 commencent par elle ; 404 et 490 chez les courtes. C'est l'effet de D-02 (la واو est un mot à
part) : la واو finale se rattache à ce qui suit. Rien n'est changé en attendant.

### M-49 — Deux logiques : أجزاء (identique / différent) et ensembles des صيغ (substitution) (2026-11-28, proposition)
**Remarque de l'auteur** : une partie du problème vient de deux points de vue différents. Les متشابهات fonctionnent par
أجزاء, identiques ou différents. Le point de vue des صيغ fonctionne par ensembles : un mot ou un جزء n'y est pas
identique ou différent, il est **substitué** par un autre membre du même ensemble.
**Constat sur l'outil** :
- Tout part de la première logique : la porte compte des formes identiques ; les formules, les أجزاء et les cadres sont
  des suites identiques.
- La seconde logique est présente, mais dispersée et rangée sous la première : les portes « bases » et « racines »
  (M-46) traitent un mot de même racine comme un « presque identique » ; on trouve aussi la table تشابه (M-46), les
  classes de substitution (M-30), et les remplissages des trous des cadres « x … y » (M-34).
- La typologie du document contient déjà les deux logiques : تطابق (identité), تشابه (même ensemble : même racine,
  autre صيغة), اختلاف (autre ensemble). C'est l'outil qui a mis la تشابه au second plan.
**Proposition** (à valider avant tout code) : lire chaque متشابهة en deux couches qui se rejoignent.
- (1) La partie fixe : formule, جزء, cadre. C'est la logique 1, inchangée.
- (2) Chaque case qui varie : l'ensemble dans lequel elle puise, pris sur tout le Coran. On compte les mots qui la
  remplissent, regroupés par racine (l'ensemble des صيغ de chaque racine), puis on dit si la substitution reste dans
  un même ensemble (تشابه) ou passe à un autre (اختلاف).
- Une page « cases » : pour chaque cadre ou formule, ses cases, leurs ensembles, et les paires qui les illustrent.
- Les portes « bases » et « racines » restent des moyens de trouver les paires (validées en M-47). La lecture, elle,
  passe par les ensembles.
- Notions utilisées : forme et racine seulement (règle 4) ; les classes de M-30 (tirées du texte seul) restent une
  autre définition d'ensemble, montrée à part.

### M-48 bis — Second échantillon à l'aveugle : le seuil de 3 mots (2026-11-28, protocole fixé avant le tirage)
Point 5 de M-43 (et M-32). **Tirage** (graine fixe 20261128, `fiches_souple.csv` du calcul M-48), parmi les paires de
la vue « partage » (portes 1, 2, 1+2, moins de la moitié de mots identiques), **sans les paires déjà jugées** en M-31 et
en M-47 : 20 paires dont le plus long bloc commun fait **au moins 3 mots** (elles partagent une formule), 20 dont il fait
**moins de 3 mots**. 40 paires mêlées, même question : « ces deux textes forment-ils une vraie متشابهة ? ».
**Règle fixée avant le tirage** : le seuil de 3 mots est confirmé si au moins 2 réponses tranchées sur 3 sont « oui »
pour les paires à bloc de 3 mots ou plus, **et** moins de la moitié pour les autres. Alors la vue « partage » est
scindée en « formule partagée » (type B) et « partage faible ». Sinon, on n'applique rien et on en parle.
Repère déjà connu, avant ce tirage : le témoin « partage faible » de M-47 (bloc de moins de 3 mots) a eu 3 « oui » sur
8 réponses tranchées.

**Accès aux pages (2026-11-28)** : neuf pages faites hors du calcul principal gardaient l'ancienne navigation, où
« Formules » menait encore à l'ancienne vue (aujourd'hui « partage ») : l'auteur croyait voir la page des formules
inchangée. La navigation est maintenant une seule constante (`pages.NAV`), remise dans toutes les pages à la fin du
calcul (`refaire_nav`). Nouvelle page `validations.html` (lien « Validations ») : les pages à l'aveugle, leur objet, le
nombre de réponses déjà enregistrées. Nouveau fichier `ouvrir_pages.bat` : il ouvre les pages dans le navigateur de
l'auteur sans recalcul, avec le serveur qui enregistre les réponses (un seul serveur par port, vérifié).

**Résultats M-48 bis (2026-11-28)**. 35 réponses sur 40 (enregistrées par le serveur dans
`validation_m48_reponses.csv`). Bloc de 3 mots ou plus : 15 oui, 1 non, 0 incertain, 4 sans réponse (94 %, marge
72–99 %). Bloc de moins de 3 mots : 7 oui, 9 non, 3 incertains, 1 sans réponse (44 %, marge 23–67 %). **Le seuil de 3
mots est confirmé** par la règle fixée d'avance. Les 5 paires sans réponse ne changent rien : comptées toutes dans le
sens contraire, les parts seraient 75 % et 47 %. Avec le témoin de M-47, les paires à bloc court font 10 oui sur 24
réponses tranchées.
**Appliqué** : la vue « partage » est scindée en « formule partagée » (bloc d'au moins 3 mots) et « partage faible »
(`vue_formule_partagee_*.html`, `vue_partage_faible_*.html` ; `vue_formule_*.html` devient la page d'entrée des
deux). Dans la typologie, le type B perd la marque « critère à confirmer ». Page `validation_m48_resultats.html`.
Remarque : près de la moitié des paires à bloc court sont jugées متشابهة (44 %) ; le « partage faible » n'est donc pas
du « non », c'est la zone où l'identité des mots ne suffit plus à décider (voir M-49).

**Décision de l'auteur sur M-49 (2026-11-28)** : « oui pour séparés ». Les deux logiques auront **deux moteurs séparés
sur une même base** (formes, racines, références), avec **une fiche commune** où elles se rejoignent (la partie fixe,
puis chaque case et son ensemble). Reste à coder ; le point de départ proposé pour la logique 2 est l'ensemble des
صيغ de chaque racine sur tout le Coran (niveau 0 du projet initial), avant les paires.

### M-50 — Que faire de la vue « à vérifier » ? (2026-11-28, proposition, à valider)
**Ce qu'elle contient** : les paires qui n'entrent que par la porte 3 (M-20) : au plus deux zones de changement, le
reste identique, au moins la moitié des mots identiques, des textes courts (le hasard en produit presque autant).
2 787 paires sur 29 443 (segments souples). Par type : A4 plusieurs changements 1 982, A5 un mot déplacé 684, A3
ajout ou retrait 120. Natures : ajout ou retrait 2 534, autre racine 1 127, déplacement 684, même racine 175, lettre ou
pronom 161. **Ce qu'on sait** : en M-31, 13 oui, 3 non, **14 incertains** sur 30 : l'auteur n'a pas pu trancher une
fois sur deux.
**Proposition** : un échantillon à l'aveugle **par sous-type** (A4 deux zones, A5 déplacement, A3 ajout ou retrait),
20 paires chacun, avec le verset entier à portée de clic. Règle à fixer avant le tirage : un sous-type à au moins 2 oui
sur 3 passe dans la vue « variation » ; sous 1 sur 2, il sort des vues de paires (gardé dans les tables) ; entre les
deux, il reste « à vérifier ». Si les incertains restent nombreux, ces paires relèvent de la lecture par cases et
ensembles (M-49) plus que d'un oui ou non.
Comptes après la scission (segments souples) : formule partagée 14 389 paires, partage faible 5 534. 116 tests verts.

### M-51 — Des pages lisibles : navigation par étages, accueil en carte, archives (2026-11-28)
**Choix de l'auteur** : « Pages lisibles » (remaniement 7, en premier). Présentation seulement : aucun calcul ne change,
aucune donnée n'est retirée.
- **Navigation par étages** : une ligne d'étages (les paires ; les suites fixes ; familles et réseau ; les règles ; les
  arbres ; validations ; archives), puis les pages de l'étage où l'on est, la page courante marquée, et un fil
  « étage › page — à quoi elle sert ». Les pages qui existent aussi en versets ont un lien pour passer de l'un à l'autre.
- **Accueil en carte** : chaque étage dit en une phrase ce qu'il montre, avec ses chiffres principaux et ses pages, dans
  l'ordre de lecture. L'ancien accueil (chiffres du premier recensement, lots 1 et 2) devient la page
  « Tous les chiffres » (`chiffres.html`), aux archives.
- **Archives** : l'ancien recensement, les pages datées des premiers essais, les chiffres détaillés : gardés, hors du
  chemin de lecture.
Couverture refaite sur les paires d'après M-46 et M-48 (code 7695dc2) : 65 964 cases sur 86 968 sont dans au moins une
paire (76 %, contre 74 % avant M-46) ; la vue « variation » en touche 35 735 (41 %, contre 34 %) ; 17 931 cases (21 %)
ne sont dans rien.

**Décision de l'auteur sur M-50 (2026-11-28)** : « oui pour m-50, lance l'échantillon ».
**Protocole M-50, fixé avant le tirage** (graine 20261129, `fiches_souple.csv` et `typologie_souple.csv` du calcul
7695dc2, joints par les deux textes). Parmi les paires de la vue « à vérifier » (porte 3), **sans les paires déjà jugées**
en M-31, M-47 et M-48 bis : 20 paires de type **A4** (plusieurs changements : deux zones), 20 de type **A5** (un mot
déplacé), 20 de type **A3** (ajout ou retrait). Plus 10 **témoins** de la vue « variation » (portes 1, 2, 1+2, au moins la
moitié de mots identiques), pour le repère et pour que l'origine d'une paire ne se devine pas. 70 paires mêlées, même
question : « ces deux textes forment-ils une vraie متشابهة ? ». Le verset entier s'ouvre d'un clic.
**Mesures** : par groupe, la part de « oui » parmi les réponses tranchées (marge de Wilson) **et la part d'incertains**.
**Règle** : un sous-type avec au moins 2 « oui » sur 3 passe dans la vue « variation » ; sous la moitié, il sort des
vues de paires (gardé dans les tables, marqué) ; entre les deux, il reste « à vérifier ». Si le témoin « variation »
tombe sous 2 sur 3, rien n'est appliqué. Si un sous-type a au moins un tiers d'incertains, c'est noté : ses paires
relèvent alors de la lecture par cases et ensembles (M-49) plus que d'un oui ou d'un non.

**Résultats M-50 (2026-11-28)** : 70 réponses sur 70 (page `validation_m50_resultats.html`). Part de « oui » parmi les
réponses tranchées, marge de Wilson à 95 % :

| groupe | oui | non | incertain | part de oui | marge | part d'incertains | décision (règle fixée d'avance) |
|---|---|---|---|---|---|---|---|
| A4 plusieurs changements | 17 | 2 | 1 | 89 % | 69–97 % | 5 % | passe dans « variation » |
| A5 un mot déplacé | 15 | 1 | 4 | 94 % | 72–99 % | 20 % | passe dans « variation » |
| A3 ajout ou retrait | 5 | 2 | 13 | 71 % | 36–92 % | **65 %** | passe dans « variation » |
| témoin variation | 10 | 0 | 0 | 100 % | 72–100 % | 0 % | repère (au-dessus de 2 sur 3 : la règle s'applique) |

**Ce qui est appliqué** : paramètre `vues.porte3_variation: [A3, A4, A5]`. Une paire de la seule porte 3 dont le
sous-type est dans la liste est rangée dans la vue « variation » ; sa fiche garde la marque « porte 3 ». Elle entre donc
aussi dans les familles, le réseau, les cadres des règles et les classes (comme toute paire de la vue « variation »). Les
autres paires de la porte 3 restent « à vérifier ». Le sous-type est lu dans le contenu de la paire, comme en M-33
(`portes.sous_type_court`, repris par `typologie.sous_type_a`). Aucune paire n'est retirée des tables.
**Ce qui reste incertain** : A3 passe sur 7 réponses tranchées seulement (marge basse 36 %), avec 13 incertains sur 20 :
au-dessus du seuil d'un tiers d'incertains, c'est noté. Ces paires (un mot ou un bloc ajouté dans un texte court)
relèvent de la lecture par cases et ensembles (M-49) plus que d'un oui ou d'un non. Question posée à l'auteur
(A_TRANCHER) : garder A3 dans « variation », comme la règle le dit, ou la remettre « à vérifier ». A4 et A5 sont nets
(marge basse au-dessus de 2 sur 3). Repère M-31 : 13 oui, 3 non, 14 incertains sur 30 pour la vue entière ; le découpage
par sous-type montre que les incertains viennent surtout de A3 (et un peu de A5).

**Constat au premier calcul après M-50 (2026-11-28)** : appliquées telles quelles, les 2 786 paires de la porte 3 passées
dans « variation » construisaient aussi les familles. Le plus grand groupe passait de **807 à 1 727 textes** (733
groupes au lieu de 807) : ces paires de textes courts collent les familles entre elles. Dans la vue « variation », le
hasard (textes mélangés dans le Coran, M-16) produit en moyenne **1 935 paires sur 9 519 (20 %)**, contre 124 sur 6 733
(2 %) avant : c'est le hasard déjà connu de la porte 3 (1 811 sur 2 787). Ce n'est pas un filtre (M-22) : vous avez
jugé « oui » des paires que le hasard produit aussi ; mais la vue n'a plus la même netteté.
**Défaut prudent appliqué en attendant** (même traitement que les ponts « bases » et « racines » en M-46) : paramètre
`porte.familles_porte3: false`. Les paires de la porte 3 sont **dans la vue « variation »** (pages, comptes, couverture),
avec la marque « porte 3 », mais **ne construisent pas les familles**. Leurs cadres restent dans les règles avec la
source « à vérifier », comme avant (`portes.vue_a_part`). Familles, réseau, règles et catalogue sont donc ceux d'avant
M-50. Question à l'auteur (A_TRANCHER) : les laisser construire les familles (`true`) ?
**Vérifié au second calcul** : familles, réseau, règles, cadres courts, catalogue et surgénération sont identiques au calcul
d'avant M-50. Seules les vues de paires changent. Segments souples : « variation » 6 733 → 9 519 paires (hasard 124 →
1 935), « à vérifier » 2 787 → 1. Versets (même paramètre, les sous-types sont les mêmes) : « variation » 1 772 → 2 013
(hasard 22 → 246), « à vérifier » 241 → 0 ; l'échantillon M-50 était tiré des segments souples seulement. 123 tests verts.

**Décision de l'auteur sur M-40 bis (2026-11-29)** : « pour m 40 bis (la surgénération) on la garde comme elle est ».
La surgénération (étape 7) reste telle quelle, la seule à garder les moitiés de sourates (apprendre sur A, deviner B).
Question retirée d'A_TRANCHER.

### M-52 — Second moteur (M-49), premier pas : l'ensemble des صيغ de chaque racine (2026-11-29, protocole fixé avant calcul)
**Décision de l'auteur** : « Oui, commence M-49 ». Second moteur, séparé du premier, sur la même base (formes, racines,
références) ; ce premier pas ne dépend ni des familles ni des questions ouvertes (M-48 واو, M-50 familles, M-33).
Notions : forme et racine (règle 4), et la base, déjà validée aux portes (M-46, M-47) : la forme sans ses lettres et
pronoms collés. Une **صيغة** est ici une base ; on l'affiche par sa forme la plus fréquente. Pas de lemme, pas de schème.
**Protocole** (Coran entier, cases de `corpus.load()`, celles qui ont une racine dans l'annotation) :
1. **L'ensemble d'une racine** : ses صيغ (bases distinctes), et pour chacune ses occurrences, ses sourates et les formes
   écrites qui la portent (avec lettres ou pronoms collés). Par racine : occurrences, sourates, nombre de formes, nombre
   de صيغ, part de la صيغة dominante, liberté (bits) des صيغ, nombre de صيغ qui font 80 % des occurrences.
2. **Les substitutions des متشابهات dans l'ensemble** : la table des couples de formes alignées non identiques
   (`tachabuh_souple.csv`, M-46, toutes portes) réduite aux couples de même racine. Chaque couple est soit « même
   صيغة » (une lettre ou un pronom change, nature « base »), soit « autre صيغة » (nature « racine »). Par racine : paires,
   couples de صيغ distincts, part des صيغ de l'ensemble mobilisées par au moins une substitution.
3. **Contrôle, interne au Coran** (règle 7) : si l'on tirait au hasard deux occurrences de formes différentes de la même
   racine, selon les fréquences de ses formes dans le Coran, la part attendue de « même صيغة » est
   Σ_b [(Σ_{f∈b} n_f)² − Σ_{f∈b} n_f²] / (N² − Σ_f n_f²) (n_f : occurrences de la forme f, b : ses صيغ, N : total).
   On compare, pour l'ensemble des racines et racine par racine (au moins 10 paires), la part observée à cette part
   attendue. C'est une marque, pas un filtre (M-22) ; aucune racine n'est retirée.
4. **Sortie** : page `ensembles.html` (graphiques ; une fiche par racine : l'ensemble, puis les substitutions avec des
   exemples cliquables), table `tables/ensembles_racines.csv` et `tables/ensembles_sigha.csv`. Calcul à part :
   `python -m etude.calcul_ensembles`. Les versets donnent seulement les totaux, en contrôle.
Description seulement : le programme ne dit pas ce qu'une صيغة signifie (règle 5).

**Résultats M-52** (page `ensembles.html`, nouvel étage « Les ensembles des صيغ » ; tables `ensembles_racines.csv`,
`ensembles_sigha.csv`, `ensembles.json` ; calcul à part `python -m etude.calcul_ensembles`, environ 7 s, appelé aussi par
le calcul principal ; module `etude/ensembles.py`, 4 tests nouveaux ; statut ملاحظ) :
- **Les ensembles** : 1 651 racines, 50 268 occurrences, **7 685 صيغ**, 13 797 formes écrites. Racines selon leur nombre
  de صيغ : 1 → 589 ; 2 → 263 ; 3-4 → 286 ; 5-9 → 285 ; 10-19 → 173 ; 20 et plus → 55.
- **Les substitutions des متشابهات dans les ensembles** (segments souples, toutes portes) : 430 racines ont au moins une
  substitution (elles portent 43 200 des 50 268 occurrences) ; elles y mobilisent 1 869 de leurs 4 560 صيغ. 10 522
  paires : **même صيغة 34 %** (une lettre ou un pronom change), contre **21 % attendus** si l'on tirait au hasard deux
  occurrences de formes différentes de la racine selon leurs fréquences. Versets (contrôle) : 30 673 paires, 30 % contre
  23 %. Racine par racine (au moins 10 paires, 136 racines) : 68 marquées « plus de même صيغة qu'attendu » (ex. `كثر`
  91 % contre 24 %, `رسل` 60 % contre 22 %, `عمل` 34 % contre 6 %), 4 « moins » (`ربب`, `جيأ`, `صدد`, `أجر`), les autres sans
  écart marqué (Benjamini-Hochberg 5 %). Les natures de la table تشابه et celles relues ici concordent (0 écart en
  segments) ; 2 paires ont une forme introuvable sous sa racine.
- **Ce que la mesure apprend** (description) : quand une متشابهة change un mot sans changer de racine, elle garde la
  même صيغة plus souvent que les fréquences ne le donneraient. Une partie des racines (la moitié des racines testées)
  porte cet écart ; d'autres n'en ont pas.
- **Limites connues de la base** (signalées sur la page, rien n'est corrigé) : la ة devient ت devant un pronom et coupe
  une صيغة en deux (`ءَالِهَة` / `ءَالِهَتنَا` ; au moins 89 صيغ) ; `لِلَّه` a une base à part de `ٱللَّه` (558 paires de `أله`
  comptées « autre صيغة »). Les deux poussent la part de « même صيغة » vers le bas : la corriger l'augmenterait. Question
  posée (A_TRANCHER) ; la corriger change aussi la porte « bases » (M-46).
- **Suite de M-49** : la page « cases » : pour chaque formule ou cadre « x … y », chaque case avec l'ensemble où elle
  puise (racines, صيغ), et si ses remplissages restent dans un ensemble (تشابه) ou passent à un autre (اختلاف).

### M-53 — Second moteur (M-49), deuxième pas : les cases et leurs ensembles (2026-11-30, protocole fixé avant calcul)
**Décision de l'auteur** : « Oui, page cases ». Lire la couche 2 de M-49 : pour chaque partie fixe, la case qui varie et
les ensembles où elle puise. Segments souples, Coran entier, en تكرارات ; notions : forme, racine, base (صيغة, M-52).
**Protocole** :
1. **Les cases** :
   (a) le trou de chaque cadre « x … y » (M-34, trou de 1 à 3 mots) **ancré** (x ou y porte un mot non surveillé) et
       présent dans au moins 3 textes ; un remplissage par texte ;
   (b) le mot **avant** et le mot **après** chaque formule d'au moins 3 mots (M-48), présente dans au moins 3 textes ;
       un mot par occurrence, le bord du segment compté à part.
2. **Chaque remplissage** est rangé : un mot à racine (sa racine, sa صيغة) ; un mot sans racine ; plusieurs mots ; le
   bord. La racine et la base d'une forme sont celles de ses cases dans le corpus (la plus fréquente si une forme en a
   plusieurs ; le nombre de ces formes est donné).
3. **Mesures par case** : remplissages, remplissages différents, racines, صيغ ; la racine dominante et sa part
   (l'ensemble principal) ; parmi les couples de remplissages différents d'un mot à racine : **même racine (تشابه)**,
   dont même صيغة, ou **autre racine (اختلاف)**. Une case est « un seul ensemble » si tous ses mots à racine ont la
   même racine (au moins deux remplissages différents), « un ensemble dominant » si la racine dominante fait au moins
   la moitié, « dispersée » sinon.
4. **Contrôle, interne au Coran** (règle 7) : les remplissages d'un mot à racine sont rebattus entre les cases de même
   sorte (cadres ; formules), chaque case gardant sa taille ; 200 tirages, graine 20261130 ; part de couples « même
   racine » et nombre de cases « un seul ensemble » observés contre le hasard. Marque, pas un filtre.
5. **Sortie** : page `cases.html` (graphiques ; fiches des 300 cases de cadres et des 300 cases de formules qui ont le
   plus de textes, chacune avec ses ensembles et des versets cliquables), table `tables/cases_ensembles.csv` (toutes les
   cases). Calcul à part `python -m etude.calcul_cases`. Description seulement (règle 5).

**Résultats M-53** (page `cases.html`, étage « Les ensembles des صيغ » ; table `cases_ensembles.csv`, `cases.json` ; calcul
à part `python -m etude.calcul_cases`, environ 55 s, appelé aussi par le calcul principal ; module `etude/cases.py`, 4
tests nouveaux ; statut ملاحظ) :
- **Les cases** : 4 035 cases de cadres « x ▢ y » ancrés (au moins 3 textes) et 4 404 cases autour des formules (avant et
  après, formules d'au moins 3 mots dans au moins 3 textes). 9 formes ont plusieurs racines dans le corpus (la plus
  fréquente est prise).
- **Ce qui les remplit** : cadres : 6 394 remplissages d'un mot à racine, 3 779 d'un mot sans racine, **13 334 de plusieurs
  mots** (les deux tiers : ils ne sont pas lus par racine ici) ; formules : 12 655 à racine, 7 607 sans racine, 6 062 fois
  le bord du segment.
- **Les sortes de cases** (au moins deux mots à racine différents) : cadres : un seul ensemble 185, un ensemble dominant
  685, dispersée 195 (2 970 « pas assez ») ; formules : 258, 1 259, 668 (2 219).
- **Contrôle** (remplissages à racine rebattus entre cases de même sorte, 200 tirages, graine 20261130) : parmi les
  couples de remplissages différents d'une case, **même racine 26,7 %** pour les cadres contre **0,7 %** au hasard (au plus
  0,9 %), et **11,8 %** pour les formules contre 0,7 % ; cases « un seul ensemble » : 185 contre 4 en moyenne (au plus 9)
  et 258 contre 4 (au plus 9). p < 0,005 pour les quatre mesures (la plus petite valeur possible avec 200 tirages).
  Même صيغة : 6,9 % des couples (cadres), 3,9 % (formules).
- **Exemples** (un seul ensemble) : `و ▢ ٱلصَّلَوٰة` puise dans `قوم` (`أَقِيمُوا` 8, `أَقَامُوا` 8, `أَقِم` 3, `يُقِيمُون`…) ; `و ▢
  ٱلزَّكَوٰة` dans `أتي` (`ءَاتُوا`, `ءَاتَوُا`, `يُؤْتُون`…) ; `تَجْرِى مِن ▢ ٱلْأَنْهَٰر` dans `تحت` (`تَحْتهَا` 32, `تَحْتهم` 3) ;
  `إِن ▢ صَٰدِقِين` dans `كون` (`كُنتُم` 22, `كَانُوا` 2) ; avant `و ٱلْأَرْض و مَا` : `سمو` (`ٱلسَّمَٰوَٰت` 20, `ٱلسَّمَاء` 3).
- **Ce que la mesure apprend** (description) : une case n'est pas remplie au hasard dans le lexique : deux remplissages
  différents d'une même case sont de même racine bien plus souvent que si les mots étaient rebattus entre les cases. La
  logique de substitution (M-49) se voit donc dans les cases elles-mêmes : une partie des cases puise dans un seul
  ensemble, la plupart dans un ensemble dominant.
- **Limites** : les remplissages de plusieurs mots (les deux tiers dans les cadres) ne sont pas lus ; le contrôle rebat
  entre toutes les cases d'une sorte, sans tenir compte de la place ; la limite de la base (M-52 : ة / ت, `لِلَّه`) touche
  aussi la part de même صيغة.
- **Suite possible de M-49** : lire les remplissages de plusieurs mots (le mot qui change à l'intérieur) ; la fiche
  commune (partie fixe, puis chaque case et son ensemble) reliée aux pages des formules et des cadres.

### Décisions de l'auteur du 2026-11-30 (réponses aux questions en attente)
- **M-50 (familles)** : « je penche plus vers le fait que ces paires construisent aussi les familles […] s'il n'y a pas
  de problème réel, on les construit aussi avec les familles ». Appliqué : `porte.familles_porte3: true`, puis examen
  des familles avant / après (taille du plus grand groupe, noyaux, cadres) pour dire s'il y a un problème réel.
- **M-50 (A3)** : « pour A3, les réponses incertaines, je préfère les garder dans "à vérifier" ». Appliqué :
  `vues.porte3_variation: [A4, A5]` ; les paires A3 de la seule porte 3 restent dans la vue « à vérifier ».
- **M-48 (واو)** : « on coupe la واو seulement à la fin d'une formule ». La واو initiale reste.
- **M-30 (2)** : « pas d'étiquettes ». Les classes de substitution ne sont pas comparées aux étiquettes du corpus.
- **M-33** : « propose-moi une page "la typologie en exemples" et on la discute » ; remarque : « A2 la clôture change,
  mais il y a aussi les débuts qui changent ? ». La page montrera aussi les paires dont le début change.
- **M-39 / M-41** : fondus dans M-49 (l'arbre est la lecture du second moteur : partie fixe, puis ses cases).
- **M-52** : « chaque صيغة qui s'écrit différemment est différente d'une autre (s'il y a des cas problèmes, tu les
  mentionnes) ». La base reste telle quelle ; les cas problèmes sont listés sur la page des ensembles.
- **M-53, suite** : « tu lis les remplissages de plusieurs mots » (M-54).

### M-54 — Les remplissages de plusieurs mots, lus par racine (2026-11-30, protocole fixé avant calcul)
**Décision de l'auteur** : « tu lis les remplissages de plusieurs mots ». Suite de M-53 : dans les cases de cadres, les
deux tiers des remplissages font plusieurs mots et n'étaient pas lus.
**Protocole** (cases de cadres de M-53 ; les cases autour des formules n'ont qu'un mot) :
1. Chaque remplissage, d'un mot ou de plusieurs, est lu par **l'ensemble de ses racines** (les racines de ses mots ; les
   mots sans racine ne comptent pas). Un remplissage sans aucun mot à racine est mis à part.
2. **Par case, lecture étendue** : parmi les couples de remplissages différents qui ont chacun au moins une racine
   (pondérés par leurs nombres), la part qui **partage au moins une racine** ; la racine présente dans le plus de
   remplissages (l'ensemble principal étendu) et sa part ; la sorte étendue : « un seul ensemble » si tous les
   remplissages à racine contiennent la racine principale (au moins deux remplissages différents), « un ensemble
   dominant » si au moins la moitié la contient, « dispersée » sinon. Pour les remplissages de plusieurs mots : la part
   qui contient la racine principale de la case.
3. **Contrôle** : les remplissages (avec leurs racines) rebattus entre les cases de cadres, chaque case gardant sa
   taille ; 100 tirages, graine 20261130 ; part de couples qui partagent une racine et cases « un seul ensemble »,
   observées contre le hasard. Marque, pas un filtre.
4. **Sortie** : une section de la page `cases.html` (graphiques), les remplissages de plusieurs mots dans chaque fiche avec
   les mots de la racine principale en gras ; colonnes ajoutées à `cases_ensembles.csv`. Description seulement.

### M-55 — La typologie en exemples (M-33), page à discuter (2026-11-30, protocole fixé avant le tirage)
**Demande de l'auteur** : « propose-moi une page "la typologie en exemples" et on la discute » ; remarque : « A2 la
clôture change, mais il y a aussi les débuts qui changent ? ».
**Protocole** : à partir de `typologie_souple.csv` (classement M-35, M-36, segments souples). Pour chaque type (A1 à A5,
B, C, D) : sa définition, son nombre de paires, ses natures de changement, et **3 paires tirées au hasard** (graine
20261201), les mots qui changent mis en évidence, les versets cliquables. **Proposition pour la remarque** : parmi les
paires A1 (un mot ou un bloc remplacé ailleurs qu'à la fin), celles dont le **premier mot diffère** dans les deux
textes forment « l'ouverture change », le pendant de A2 ; elles sont comptées et montrées (3 exemples, même graine),
sans changer le classement tant que l'auteur n'a pas décidé. Présentation seulement : aucun calcul ne change.

**Résultats des décisions du 2026-11-30** (calcul complet du même jour) :
- **M-50 appliqué** : vue « variation » 9 399 paires (A4 et A5 de la seule porte 3 compris), « à vérifier » 121 (les A3,
  et une autre). Avec `familles_porte3: true` : 735 groupes (807 avant), 3 782 textes dans les familles (3 240 avant) ; le
  plus grand groupe passe de 807 à **1 724 textes**. **Examen « problème réel ? »** : ce grand groupe n'est qu'une partie
  reliée ; le découpage en noyaux (M-08) le coupe en **261 noyaux** (médiane 4 textes, au plus 61, aucun d'un seul
  texte), dont 213 ont un cadre. Sur tout le Coran : 1 026 noyaux (984 avant), 965 avec un cadre ; cadres des familles
  668 (706 avant), noyaux sans cadre 61 (36 avant) ; catalogue 266 fiches (225 avant), liens « toujours » 472 (393
  avant). **Conclusion** : pas de problème réel pour la lecture, qui se fait par noyaux ; le coût est de 38 cadres de
  familles en moins et de 25 noyaux sans cadre en plus. La décision de l'auteur est gardée. Le réseau compte ses
  carrés par groupe : 64 groupes avec carrés (95 avant), la plupart dans le grand groupe (1 760 carrés).
- **M-48 appliqué** (`formules.couper_waw_finale`) : 5 127 formules de 3 mots ou plus (5 556 avant), 3 837 formules
  courtes (4 170 avant), 18 725 occurrences. La واو coupée reste visible dans la colonne « après » de la fiche.
- **M-52** : la page des ensembles dit la règle de l'auteur (une صيغة écrite autrement est une autre صيغة) et liste les
  cas à signaler (ة / ت devant un pronom, au moins 89 صيغ ; `لِلَّه`).

**Résultats M-54** (section de `cases.html` ; 2 tests nouveaux) : 12 311 remplissages de plusieurs mots dans les cases de
cadres, dont 11 527 avec au moins un mot à racine. **Correction de M-53** : 1 023 trous vides (x et y se touchent)
étaient comptés comme « plusieurs mots » ; ils sont maintenant à part (« vide »). Lecture étendue (chaque remplissage
lu par toutes ses racines) : couples de remplissages différents qui partagent une racine **20,5 %**, contre **1,7 %** au
hasard (au plus 1,9 %, 100 tirages) ; cases « un seul ensemble » **393** contre 15 (au plus 25) ; sortes : un seul
ensemble 393, un ensemble dominant 1 705, dispersée 1 108, pas assez 829 (lues sur un mot seulement : 185, 685, 195,
2 970). 6 131 remplissages de plusieurs mots contiennent la racine principale de leur case (en gras dans les fiches).
Ce que la mesure apprend : les remplissages de plusieurs mots puisent eux aussi dans l'ensemble de leur case ; la
lecture étendue fait passer de 1 065 à 3 206 cases lisibles.

**Résultats M-55** (page `typologie_exemples.html`, étage « Les paires ») : 29 443 paires ; A1 480, A2 556, A3 2 159,
A4 4 308, A5 2 017, B 14 389, C 1 784, D 3 750. **L'ouverture change** : 207 des 480 paires A1 (43 %) ont un premier mot
différent dans les deux textes : le pendant de A2 est presque aussi fréquent que le reste de A1. Rien n'est changé dans
le classement ; la page est à discuter avec l'auteur.

### M-56 — Un type à part : « A6 l'ouverture change » (2026-11-30, décision de l'auteur)
**Décision de l'auteur** sur M-55 : « oui, un type à part ». **Définition** (le pendant exact de A2) : une paire de
variation (au moins la moitié des mots identiques), sans déplacement, avec une seule zone qui n'est pas un simple ajout
ou retrait, et dont la zone touche le **début des deux textes** (premier mot changé dans les deux). L'ordre de
classement devient A5, A4, A3, A2 (la fin), A6 (le début), A1 (ailleurs). Une zone qui toucherait à la fois le début et
la fin des deux textes reste en A2, comme avant. A1 devient « un mot ou un bloc remplacé au milieu ». Le code A6 est
nouveau : les codes déjà validés (A3, A4, A5) ne changent pas.
**Résultats M-56** (calcul complet du 2026-11-30, 135 tests verts, 1 test nouveau) : segments souples : **A6 206 paires**,
A1 274 (480 avant), les autres types inchangés (A2 556, A3 2 159, A4 4 308, A5 2 017, B 14 389, C 1 784, D 3 750).
Versets : A6 22, A1 55. Une seule paire A1 garde un premier mot différent (sa zone ne commence pas au premier mot dans
les deux textes ; voir la page). Pages `typologie_*.html`, `typologie_exemples.html` et `mots_*.html` à jour.

### M-57 — Revoir la typologie : la forme de ce que les deux textes partagent (2026-11-30, exploratoire, protocole fixé avant calcul)
**Remarques de l'auteur** : le seuil « la moitié des mots » et le « partage faible » empêchent de voir des choses
intéressantes ; un cadre « x … y » (x et y : un mot ou un جزء) parcourt les types ; dans A comme dans B et C, on peut
distinguer des mots ou des أجزاء seuls et continus (le continu et le discontinu sont peut-être importants) ; B peut se
distinguer par le début, la fin, le milieu, comme A ; la distinction entre mot et جزء peut être importante ; la nature
est à revoir. Demande : « aide-moi à revoir cette typologie ».
**Protocole** (segments souples ; les 29 443 paires de `typologie_souple.csv` ; rien ne change dans le classement) :
1. **Alignement** : chaque paire est réalignée par le comparateur de la porte (`pairs.compare`, sans pivot). Les mots
   identiques alignés (E0) sont les **parties fixes**.
2. **Blocs communs** : suites de mots identiques consécutifs dans les deux textes. Un bloc d'un mot est un **mot**, de 2
   mots un **جزء de 2**, de 3 ou plus un **جزء de 3 ou plus** (seuil de la formule, M-48 bis). Un bloc est **ancré** s'il
   porte au moins un mot non surveillé (mots surveillés de la porte, Coran entier).
3. **Dimensions de chaque paire** :
   (a) **continuité** : nombre de blocs communs (1 = continu ; 2 ; 3 ou plus = discontinu), aussi compté sur les seuls
       blocs ancrés ;
   (b) **plus long bloc** : mot, جزء de 2, جزء de 3 ou plus ;
   (c) **bords** : le premier bloc ouvre-t-il les deux textes, le dernier les ferme-t-il : les deux bords, le début
       seulement, la fin seulement, aucun bord ;
   (d) **ordre** : les blocs dans le même ordre (parallèle) ou non (croisé) ;
   (e) **forme**, qui résume (a) à (d) : croisée ; incluse (tout le texte court est dans les blocs communs) ; cadre
       « x ▢ y » (les deux bords, un trou) ; chaîne « x ▢ y ▢ z » (les deux bords, plusieurs trous) ; début commun
       « x ▢ » ; fin commune « ▢ y » ; milieu « ▢ x ▢ » (aucun bord) ;
   (f) **quantité** : part des mots identiques (du plus long texte), comme mesure et non comme frontière.
4. **Croisements** avec les types actuels (A1 à A6, B, C, D), dont B par place.
5. **Un cadre traverse-t-il les types ?** Pour chaque cadre « x … y » ancré (M-34, au moins 3 textes) partagé par au moins
   5 paires (les deux textes le portent, remplis autrement) : les types de ces paires ; x et y, mot ou جزء.
6. **Natures plus fines**, pour voir ce qui est peuplé : remplacement d'un mot par un mot de même base (une lettre ou un
   pronom en plus, E1 ; un autre pronom, E2), de même racine (E3), d'autre racine (E4) entre deux mots à racine, un mot
   à racine et un mot sans racine, deux mots sans racine ; ajout ou retrait d'un mot sans racine, d'un mot à racine, de
   plusieurs mots ; déplacement d'un mot ou de plusieurs.
7. **Relecture de vos jugements** : les 290 paires jugées à l'aveugle (M-31, M-47, M-48 bis, M-50), réalignées de même ;
   part de « oui » parmi les réponses tranchées selon chaque dimension (marge de Wilson). Les échantillons ont été tirés
   par groupes, pas au hasard dans tout le Coran : la relecture décrit vos jugements, elle ne mesure pas le Coran.
8. **Sortie** : page `typologie_revue.html` (graphiques, exemples, proposition), table `formes_paires_souple.csv`,
   `formes.json` ; calcul à part `python -m etude.calcul_formes`. Description seulement.

**Résultats M-57** (page `typologie_revue.html`, étage « Les paires » ; table `formes_paires_souple.csv`, `formes.json` ;
calcul à part `python -m etude.calcul_formes`, environ 30 s ; modules `etude/formes.py`, `etude/pages_formes.py`, 6 tests
nouveaux ; statut ملاحظ, exploratoire) :
- **Les formes** (29 443 paires) : début commun « x ▢ » 11 796, milieu « ▢ x ▢ » 9 115, fin commune « ▢ y » 4 025, croisée
  2 431, cadre « x ▢ y » 1 718, chaîne 227, sans mot identique 131.
- **Types × formes** : A1 = le cadre (273 sur 274), A2 = le début commun (556), A6 = la fin commune (206) ; A3 se range par
  place (début commun 1 211, fin commune 620, cadre 326) ; **B par place** : début commun 6 044, milieu 5 200, fin
  commune 2 139, croisée 690, cadre 268 ; **D** : croisée 1 095, milieu 1 042, début commun 895, **cadre 634**.
- **Un cadre traverse les types** : 524 cadres « x … y » ancrés partagés par au moins 5 paires ; 1 type : 61 ; 2 : 155 ;
  3 : 169 ; 4 : 95 ; 5 ou plus : 44 (463 dans au moins deux types). Types traversés en moyenne : x et y des mots 3,0
  (344 cadres) ; mot et جزء 2,6 ; جزء et mot 2,4 ; deux أجزاء 2,2. 201 cadres ont des paires A, B et C.
- **Ce que contiennent les trous** : sur 2 159 paires **A3**, 326 seulement ont des trous vides d'un côté (un vrai ajout ou
  retrait), **1 657 un trou rempli des deux côtés, de longueurs inégales** (ex. `ٱلْمُفْلِحُون` / `وَقُود ٱلنَّار` à la fin), 176
  les deux : le comparateur ne nomme « remplacement » qu'un mot contre un mot (Q29) et compte le reste en ajouts et
  retraits. Ce sont surtout des clôtures qui changent, comme en A2.
- **Vos 290 jugements relus** (193 oui, 34 non, 58 incertains, 5 sans réponse ; part de oui parmi les réponses
  tranchées) : selon la part des mots identiques, de moins de 30 % à 70 % et plus : 62, 77, 85, 89, 100, 100 % (une pente,
  pas de marche à 50 %) ; **un seul bloc commun : 93 % au-dessus de la moitié, 94 % en dessous ; deux blocs : 96 % et
  47 %** ; une formule (3 mots ou plus) : 99 % et 91 % ; un جزء de 2 : 89 % et 56 %. Par forme : fin commune 98 % (48 sur
  49), milieu 88 %, début commun 84 % (32 incertains sur 116), cadre 83 %, croisée 33 %. Ces échantillons ont été tirés
  par groupes, pour d'autres questions : ils décrivent les jugements de l'auteur, pas le Coran.
- **Natures plus fines** (paires qui ont au moins un tel changement) : même base, une lettre en plus 2 993 ; un pronom en
  plus 2 495 ; un autre pronom 1 058 ; même racine, autre صيغة 5 759 ; autre racine, deux mots à racine 3 751 ; un mot à
  racine contre un mot sans racine 1 111 ; deux mots sans racine 1 090 ; ajout ou retrait d'un mot sans racine 6 659,
  d'un mot à racine 13 007, de plusieurs mots 27 512 ; déplacement d'un mot 4 504, de plusieurs mots 4 445.
- **Écarts au protocole, ajoutés après le premier calcul** (marqués) : (1) la variante « sans mots surveillés isolés »
  effaçait aussi les bords communs (une واو qui ouvre les deux textes) ; règle retenue : un mot surveillé isolé compte
  comme partie commune seulement s'il tient un bord ; (2) la nature « une lettre ou un pronom » coupée en deux ; (3) la
  lecture des trous des deux côtés (vide d'un côté, un mot pour un mot, inégal), ajoutée en voyant les exemples A3 ;
  (4) les tableaux croisés de vos jugements (continuité, plus long bloc, forme, chacun au-dessus et en dessous de la
  moitié).
- **Proposition à discuter** (sur la page) : décrire chaque paire sans seuil, par (1) la **forme** (où est la partie
  commune), (2) **ce dont elle est faite** (continue ou discontinue ; mot, جزء court, formule ; pour un cadre, x et y),
  (3) **chaque trou** (son remplissage des deux côtés, puis la nature fine). La quantité devient une mesure. Rien n'est
  changé dans le classement.

### M-58 — La nouvelle typologie, par la forme (2026-11-30, décision de l'auteur ; protocole fixé avant calcul)
**Décision de l'auteur** sur M-57 : « je suis d'accord sur les cinq propositions des questions 1-2-3-4-5. oui, la forme ».
1. La **forme** devient le premier axe, à la place du seuil de la moitié.
2. Le deuxième axe : **continue ou discontinue**, et le plus long bloc commun : **mot, جزء court (2 mots), formule (3 mots
   ou plus)** ; pour un cadre ou une chaîne, x et y (le premier et le dernier bloc), chacun mot ou جزء.
3. La **quantité** n'est plus qu'une mesure (par bandes). Les vues de paires (variation, partage, à vérifier) ne changent
   pas : la moitié y reste un réglage d'affichage, validé (M-31, M-47, M-48 bis, M-50) ; les ranger par forme reste une
   question ouverte (A_TRANCHER).
4. Les **natures plus fines**, et le **remplissage de chaque trou** à la place du type « ajout ou retrait ».
5. Un petit mot surveillé isolé ne compte comme partie commune que s'il tient un bord.
**Protocole** (toutes les paires de la porte, segments souples et versets ; alignement par le comparateur, sans pivot) :
- Parties communes, forme, continuité, plus long bloc : comme M-57 (variante retenue, point 5). Une paire dont il ne reste
  aucune partie commune est « sans partie commune ».
- **Chaque trou** (entre deux parties communes, ou avant la première, ou après la dernière) est lu des deux côtés. Dans le
  trou, un mot identique au mot d'en face (un petit mot isolé) ne compte pas ; un mot de même base ou de même racine que
  le mot d'en face, dans le même trou, est un couple (sa nature : تشابه) ; un mot dont le partenaire est hors du trou est
  **déplacé** ; les autres sont des **mots différents**. Avec les couples et les mots différents : trou **vide d'un côté**
  (rien de différent d'un côté : ajout ou retrait), **un mot pour un mot**, ou **inégal** ; un trou où il n'y a que des
  mots déplacés est « déplacement seulement ».
- **Natures** (14, en cinq groupes) : تشابه (même base : une lettre en plus ; un pronom en plus ; un autre pronom ; même
  racine : une autre صيغة) ; اختلاف, un mot pour un mot (deux mots à racine ; un mot à racine et un mot sans racine ; deux
  mots sans racine) ; ajout ou retrait (d'un mot sans racine ; d'un mot à racine ; de plusieurs mots) ; **remplacement
  inégal** (un mot contre plusieurs ; plusieurs mots contre plusieurs) ; déplacement (d'un mot ; de plusieurs mots). Le
  remplacement inégal est la conséquence de la décision 4 : un trou rempli des deux côtés n'est plus compté comme ajout
  et retrait. Pour une paire croisée (les trous ne se lisent pas), les natures viennent des opérations du comparateur.
- **Le type d'une paire** s'écrit : forme · continue ou discontinue · plus long bloc (par exemple « fin commune ▢ y ·
  continue · formule ») ; avec, à côté, la sorte de ses trous, ses natures, sa quantité (bande) et son écriture courte.
- L'ancien type (A1 à A6, B, C, D) est gardé dans les tables (colonne `type_ancien`) pour la traçabilité ; la vue
  « variation » de la porte 3 (M-50) garde son critère par sous-types (A4, A5). La typologie des mots (M-37) reste, pour
  l'instant, sur l'ancien classement.

**Résultats M-58** (calcul complet du 2026-11-30 ; pages `typologie_souple.html`, `typologie_aya.html`,
`typologie_exemples.html` ; table `typologie_*.csv` avec les colonnes `type`, `forme`, `composition`, `xy`, `trous`,
`natures`, `quantite`, `signature`, `type_ancien` ; 4 tests nouveaux) :
- **Segments souples, 29 443 paires, par forme** : début commun 11 796, milieu 9 115, fin commune 4 025, croisée 2 431,
  cadre 1 718, chaîne 227, sans partie commune 131. **Composition** : continue · formule 14 039 ; continue · جزء court
  1 712 ; continue · mot 108 ; discontinue · formule 6 068 ; discontinue · جزء court 7 306 ; discontinue · mot 79.
  Cadres et chaînes, x et y : mot … جزء 1 158, جزء … mot 385, جزء … جزء 314, mot … mot 88.
- **Les types les plus fréquents** : début commun · continue · formule 6 334 ; milieu · continue · formule 4 909 ; fin
  commune · continue · formule 2 796 ; début commun · discontinue · جزء court 2 242 ; début commun · discontinue · formule
  2 151.
- **Natures** (paires qui ont au moins un tel changement) : تشابه — une lettre en plus 2 605, un pronom en plus 2 028, un
  autre pronom 936, une autre صيغة 4 896 ; اختلاف — deux mots à racine 2 673, racine contre sans racine 750, deux mots sans
  racine 892 ; ajout ou retrait — d'un mot sans racine 2 370, d'un mot à racine 3 588, de plusieurs mots 9 163 ;
  remplacement de plusieurs mots — un mot contre plusieurs 7 027, plusieurs contre plusieurs 19 029 ; déplacement — d'un
  mot 5 348, de plusieurs mots 2 661. Lus trou par trou, les ajouts et retraits sont bien moins nombreux qu'avec les
  opérations du comparateur (M-57 : 27 512 paires avec un « ajout de plusieurs mots ») : la plupart étaient des
  remplacements de plusieurs mots.
- **Versets, 40 063 paires** : milieu 18 909, croisée 8 774, début commun 7 028, fin commune 4 244, cadre 764, chaîne 319,
  sans partie commune 25 ; continue · formule 11 659, discontinue · جزء court 15 188, discontinue · formule 12 744.
- La revue M-57 (`typologie_revue.html`) est refaite sur la nouvelle table (elle lit l'ancien type dans `type_ancien`).

### M-59 — Le tableau général de la typologie ; les vues, la vue « variation », M-37 (2026-11-30, exploratoire, protocole fixé avant calcul)
**Demande de l'auteur** : « je penche plus pour refaire les vues des paires en partant de la forme. Donne-moi ton avis ;
ton avis aussi sur la vue "variation" et la typologie des mots M-37. Aide-moi à prendre des décisions correctes. Je veux
aboutir à une typologie élégante et englobante. Donne-la-moi dans un tableau général et propose-moi la façon de la lire. »
**Protocole** (segments souples, table `typologie_souple.csv` du calcul M-58 ; rien ne change dans le calcul) :
1. **Le tableau général** : forme (lignes) × composition (colonnes) ; par case : paires, part des paires dont la partie
   commune fait au moins la moitié du plus long texte, part de mots identiques médiane, sorte de trous et natures les plus
   fréquentes, une paire tirée au hasard (graine 20261201).
2. **Vos jugements par case** : les 290 paires jugées à l'aveugle, retrouvées dans la table par leurs deux textes ; part
   de « oui » parmi les réponses tranchées, par case, et par case × (au moins la moitié / moins). Description de vos
   jugements, pas du Coran.
3. **Ce que deviendraient les familles** : parties reliées (textes reliés de proche en proche) selon les paires qui les
   construisent : (a) au moins la moitié identique (proche de la vue « variation ») ; (b) toutes les paires continues ;
   (c) toutes les paires qui ont une formule ; (d) (a) plus les paires continues avec une formule. Pour chacune : paires,
   textes reliés, taille de la plus grande partie.
4. **La vue « à vérifier »** : où tombent dans le tableau les paires A3 de la seule porte 3, et vos réponses M-50 à leur
   sujet.
5. **M-37 sur la nouvelle typologie** : nombre de couples « un mot pour un mot » (natures تشابه et اختلاف) dans tous les
   trous, contre les remplacements que M-37 lit aujourd'hui (anciens types A et C).
6. **Sortie** : page `typologie_tableau.html` (le tableau, sa lecture, les vues proposées, les graphiques) ; `tableau.json`.

**Résultats M-59** (page `typologie_tableau.html`, étage « Les paires » ; `tableau.json` ; module `etude/tableau.py`,
`etude/pages_tableau.py`, 2 tests nouveaux ; exploratoire) :
- **Le tableau général** (segments souples, 29 443 paires) : 28 cases peuplées. Les plus grandes : clôture change (début
  commun) · continue · formule 6 334 ; milieu · continue · formule 4 909 ; ouverture change (fin commune) · continue ·
  formule 2 796 ; début commun · discontinue · جزء court 2 242 et · formule 2 151 ; milieu · discontinue · جزء court
  1 877 et · formule 1 744 ; croisée · discontinue · جزء court 1 644 ; cadre · discontinue · جزء court 1 022.
- **Vos jugements par composition et portée** (part de oui parmi les réponses tranchées) : continue · formule 100 % (au
  moins la moitié) et 96 % (moins) ; continue · جزء court 84 % et 87 % ; discontinue · formule 95 % et 67 % ; discontinue ·
  جزء court 96 % et **43 %** ; croisée · جزء court 17 %.
- **La zone incertaine** : une seule partie commune courte (جزء court), au moins la moitié des mots, un trou de plusieurs
  mots (une ouverture ou une clôture courte, le reste autre) : 1 130 paires, presque toutes de la porte 3 (A4 680, A5 314,
  A3 117) ; vos réponses : 15 oui, 6 non, **19 incertains**. Dans la même case, avec un trou d'un mot pour un mot ou vide
  d'un côté (porte « courte » surtout) : 16 oui sur 16. Un petit mot commun gardé dans l'ordre (مَا … إِلَّا) ne sépare pas
  les oui des incertains (12 / 4 / 15 contre 3 / 2 / 4).
- **Les vues proposées, zones du tableau** : 1 · variation d'un même texte (au moins la moitié, hors zone incertaine, et
  l'échelle) 8 390 paires, vos oui 139 sur 145 (96 %) ; 2 · une partie partagée (moins de la moitié, continue ou avec
  formule) 14 391, 28 sur 30 (93 %) ; 3 · des morceaux partagés (moins de la moitié, discontinue en جزء courts ou mots)
  5 532, 11 sur 31 (35 %) ; 4 · à vérifier (la zone incertaine) 1 130, 15 sur 21, 19 incertains. Elles retrouvent les
  anciens grands types : 1 = A, 2 = B, 3 = C et D ; seule la vue 4 change (1 013 paires de « variation » y passeraient,
  surtout A4 et A5 de la porte 3, que M-50 avait mises dans « variation »).
- **Les familles selon les paires qui les construisent** (plus grande partie) : au moins la moitié 1 724 textes (sur 3 782
  reliés) ; toutes les paires continues 3 286 (sur 4 941) ; toutes celles qui ont une formule 3 588 (sur 5 143) ; la
  moitié plus les continues avec formule 3 649 (sur 5 415) ; la vue 1 proposée 1 440 (sur 3 673).
- **M-37 dans la nouvelle typologie** : 16 383 couples « un mot pour un mot » dans les trous (toutes formes), contre 8 293
  remplacements lus aujourd'hui (anciens types A et C).
**Avis donné à l'auteur** (sur la page) : la typologie dit la forme, une vue dit la relation entre les deux textes ; les
vues se définissent dans les termes du tableau (portée et composition), les paires rangées par forme dans chaque vue ; les
anciennes lettres étaient des vues, pas des types ; les familles restent construites sur « un même texte qui varie » ; la
zone incertaine devient la vue « à vérifier » après un échantillon de confirmation ; M-37 refaite sur tous les couples des
trous, catégories ramenées aux natures.

### M-60 — Classer par la forme **et** par le contenu : un groupe par partie commune identique (2026-11-30, exploratoire, protocole fixé avant calcul)
**Remarque de l'auteur** : « je n'ai pas compris votre remarque sur le fait que les familles ne peuvent pas se construire
sur la forme. Il y a un autre critère de classification : le contenu des mots et des أجزاء, qui est déterminant. Les
mots et les parties qui sont les mêmes seront classés ensemble, mais pas avec d'autres qui partagent la même forme mais
pas les mêmes mots ou parties. »
**Précision** : la remarque de M-59 visait la construction actuelle des familles : des textes reliés **de proche en
proche** (si A est relié à B et B à C, alors A, B et C sont dans la même famille, même si A et C ne partagent rien). Le
critère de l'auteur est autre : **un groupe par partie commune identique**, sans proche en proche. On le mesure.
**Protocole** (segments souples, les 29 443 paires de `typologie_souple.csv`, calcul M-58 ; rien ne change dans le calcul) :
1. **Le contenu d'une paire** : ses blocs communs selon la forme de M-58 (mots identiques alignés ; un mot surveillé
   isolé ne compte qu'au bord), écrits mot pour mot tels qu'ils sont dans le texte (formes du découpage souple, aucune
   autre normalisation), dans l'ordre du texte, séparés par « … ». Forme croisée : l'ordre des blocs dans A ou dans B,
   le même pour les deux sens de la paire. **Clé = forme + contenu.**
2. **Les groupes** : les paires de même clé ; les textes du groupe sont ceux de ses paires. Mesures : nombre de groupes ;
   paires et textes par groupe ; part des paires qui sont dans un groupe d'au moins 2 paires ; les plus grands groupes ;
   par forme, par case du tableau (M-59) et par vue proposée (M-59).
3. **Comparaison avec le proche en proche**, sur les mêmes paires : plus grande partie reliée (toutes les paires, puis
   forme par forme) ; pour chaque texte, le nombre de groupes où il entre (c'est ce qui fait la chaîne).
4. **Le même contenu dans plusieurs formes** : contenus présents sous 2 formes ou plus (une même formule au début d'un
   texte et au milieu d'un autre).
5. **L'emboîtement** (l'arbre de M-49, remaniement 2 « unifier cadres et أجزاء ») : un groupe à partie continue a un
   parent si un autre groupe de même forme a un contenu plus court du côté fixe : fin commune, même fin ; début commun,
   même début ; milieu, contenu inclus. Groupes avec parent, profondeur, exemples d'une branche.
6. **Description seulement** (règle 5) ; aucune mesure n'est donnée comme significative. Sortie : page
   `typologie_contenus.html` (graphiques, plus grands groupes, branches), `tables/contenus.json`,
   `tables/contenus_groupes.csv` (tous les groupes).

**Résultats M-60** (page `typologie_contenus.html`, étage « Les paires » ; `contenus.json`, `contenus_groupes.csv` ; module
`etude/contenus.py` (calcul à part, environ 30 s), `etude/pages_contenus.py`, 3 tests nouveaux ; exploratoire). La forme
recalculée est celle de la table pour les 29 443 paires (0 écart) ; 29 312 ont une partie commune.
- **Les groupes** : 9 290 groupes (forme + contenu) ; 2 868 ont au moins 2 paires et rassemblent 22 890 paires (78 %).
  Textes par groupe : médiane 2 ; plus grand groupe **131 textes** (`و مَا`, début commun). Groupes de 21 textes ou plus : 45.
- **Le proche en proche, sur les mêmes paires** : une partie de **5 196 textes** sur 6 218 reliés. Forme par forme (plus
  grande partie reliée / plus grand groupe par contenu) : cadre 43 / 17 ; chaîne 15 / 8 ; début commun 1 683 / 131 ; fin
  commune 63 / 38 ; milieu 2 406 / 116 ; croisée 997 / 36.
- **Pour chaque texte** : il entre dans 3 groupes en médiane (au plus 62) ; 1 859 textes sur 6 218 n'en ont qu'un. C'est
  ce qui fait la chaîne de proche en proche.
- **Par vue proposée (M-59)** : paires dont le contenu exact est partagé par une autre paire : vue 1 68 % (5 647 sur
  8 259), vue 2 81 %, vue 3 74 %, vue 4 93 % (1 130 paires en 133 groupes seulement).
- **Le même contenu sous plusieurs formes** : 545 contenus sur 8 688 (ex. `و مَا` au début de 131 textes, au milieu de 116 ;
  `ٱلسَّمَٰوَٰت و ٱلْأَرْض` à la fin de 38 et au milieu de 50).
- **L'emboîtement** : 1 793 des 3 216 groupes à partie continue ont un parent (même fin, même début ou contenu inclus) ;
  profondeur au plus 7 (profondeur 0 : 1 423 ; 1 : 918 ; 2 : 554 ; 3 : 218 ; 4 : 74 ; 5 : 25 ; 6 : 3 ; 7 : 1). Exemple de
  branche : `و` (74 textes), `و مَا` (131), `و مَا كَان` (34), `و مَا كَان ٱللَّه` (7) ; `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` (89),
  `… لَا` (27), `… لَا تَتَّخِذُوا` (6).
- **Ajouté après lecture des premiers résultats : la partie faite seulement de mots surveillés** (sans racine, ou dans au
  moins 2 % des textes, M-16) : 935 groupes, 6 172 paires ; ce sont les plus grands groupes (`و مَا`, `و`, `و لَا`, `و ٱللَّه`,
  `و مَن`, `إِنّ ٱللَّه`, `و كَان`) ; le plus grand groupe dont la partie a un mot non surveillé compte 89 textes
  (`يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا`). Part des paires par vue : vue 1 20 %, vue 2 11 %, vue 3 35 %, **vue 4 85 %** (963 sur
  1 130).
- **Exemple tiré au hasard** (vue 2, graine 20261130, A et C sans aucun mot commun) : B = 2:278 partage son ouverture avec
  A = 8:27 et sa clôture `إِن كُنتُم مُؤْمِنِين` avec C = 2:248 ; de proche en proche, A, B, C forment une famille ; par
  contenu, deux groupes.
**Avis donné à l'auteur** (sur la page) : la remarque de M-59 visait le proche en proche, pas le critère de l'auteur, qui
tient ; ce critère classe des parties et les paires qui les partagent (un texte est dans plusieurs groupes) ; deux
ensembles pour deux relations : la famille de proche en proche pour « un même texte qui varie » (vue 1), le groupe
(forme + contenu) pour toutes les paires ; les groupes s'emboîtent en arbres, qui sont la fiche commune de M-49 et le
remaniement « unifier cadres et أجزاء » ; marquer (sans filtrer) les groupes dont la partie n'a que des mots surveillés,
qui expliquent les incertains de la vue 4 ; la lecture passe à six questions (forme, composition, contenu, trous,
natures, portée).

### Décision de l'auteur du 2026-12-01
- **M-59 (4)** : « tu refais M-37 ». M-37 est refaite sur tous les couples « un mot pour un mot » des trous, ses
  catégories ramenées aux natures (M-61 ci-dessous).
- Demandes d'explication sur M-59 (le critère de la moitié) et sur M-60 (1) et (2) : réponses dans la conversation ;
  M-60 (1) et (2) réécrites plus simplement dans A_TRANCHER.

### M-61 — M-37 refaite : les mots qui changent dans les trous, par nature et par lettres (2026-12-01, protocole fixé avant calcul)
**Décision de l'auteur** : M-59 (4), « tu refais M-37 ».
**Ce qui change par rapport à M-37** : M-37 lisait les remplacements des seuls anciens types A (opérations O2) et C (le
trou d'un mot contre un mot), soit 8 293 dans les segments souples. M-61 lit **toutes les paires**, par la typologie M-58 :
chaque couple « un mot pour un mot » qu'un trou contient, dans toutes les formes.
**Protocole** (segments souples et versets ; tables `typologie_*.csv` du calcul M-58 ; aucun changement des paires) :
1. **Les couples** : dans chaque trou (lecture de M-58, `lire_trous`) : (a) un mot de même base ou de même racine que le
   mot d'en face dans le même trou (codes E1 à E3) ; (b) le seul mot restant de chaque côté quand il en reste exactement
   un de chaque côté (un mot pour un mot d'une autre racine, E4). Forme croisée (pas de trous) : les remplacements du
   comparateur (O2). Une paire compte une fois pour chaque couple. Vérification : le total doit retrouver le compte de
   M-59 (16 383 dans les segments souples).
2. **La nature de chaque couple**, les sept natures de M-58 (pas de catégorie nouvelle) : تشابه — même base : une lettre
   en plus ; même base : un pronom en plus ; même base : un autre pronom ; même racine : une autre صيغة ; اختلاف — autre
   racine : deux mots à racine ; un mot à racine, un mot sans racine ; deux mots sans racine. (La catégorie « deux noms »
   de M-37 entre dans « deux mots sans racine ».)
3. **Les lettres**, le niveau le plus fin (inchangé depuis M-37) : les lettres seules (signes retirés), ce qui change une
   fois ôtés le début et la fin communs, et la place : début, fin, milieu, mot entier.
4. **Mesures** : couples par nature ; par forme (ligne du tableau général) ; par vue proposée (M-59) ; par place ; les
   changements de lettres les plus fréquents dans chaque nature, avec exemples et références ; les couples des paires que
   M-37 ne lisait pas (anciens types B et D) à part.
5. **Description seulement** (règle 5) : comptes, aucun test. Sortie : pages `mots_souple.html` et `mots_aya.html`
   (remplacent celles de M-37), tables `mots_*.csv` ; calcul à part `python -m etude.calcul_mots`, appelé aussi par le
   calcul principal.

**Résultats M-61** (pages `mots_souple.html` et `mots_aya.html`, qui remplacent celles de M-37 ; tables `mots_*.csv`,
`mots.json` ; module `etude/mots.py` réécrit, `etude/pages_mots.py`, calcul à part `etude/calcul_mots.py` (environ 70 s),
appelé aussi par le calcul principal ; `formes.lire_trous` garde maintenant la place des couples ; 4 tests nouveaux ;
description seulement) :
- **Vérification** : 16 383 couples dans les segments souples, le compte de M-59 retrouvé exactement. Versets : 39 596.
- **Segments souples, par nature** : تشابه 11 950 (73 %) : une lettre en plus 2 860 ; un pronom en plus 2 189 ; un autre
  pronom 1 057 ; même racine, autre صيغة 5 844. اختلاف 4 433 (27 %) : deux mots à racine 2 775 ; un à racine, un sans
  757 ; deux sans racine 901.
- **Ce que M-37 ne lisait pas** : 8 428 couples (51 %) sont dans des paires des anciens types B et D ; 7 955 dans les
  anciens A et C.
- **Par forme** (part dans la forme) : quand le début est commun (la clôture change), « autre racine, deux mots à
  racine » fait 28 % des couples ; quand la fin est commune (l'ouverture change), 5 %, et « une lettre en plus » 23 %.
  « Même racine, autre صيغة » fait 34 à 46 % dans toutes les formes.
- **Par vue proposée** (part de تشابه) : vue 1 63 % ; vue 2 82 % ; vue 3 74 % ; vue 4 79 % (140 couples seulement).
- **Par place** : une lettre en plus, au début 86 % ; un pronom en plus, à la fin 91 % ; autre racine, mot entier 42 % ;
  un à racine et un sans, mot entier 84 %.
- **Les lettres les plus fréquentes** : une lettre en plus au début : `ف` 902, `ب` 660, `ل` 404, `ٱل` 153 ; à la fin `ا`
  203. Un pronom en plus : `هم` 321, `وا` 278, `ه` 251, `كم` 159, `نا` 138. Un autre pronom : `ك ↔ ه` au milieu 176.
  Autre صيغة : `ٱ` au début 455, `ت ↔ ي` au début 240, `اء ↔ وت` 215, `ة ↔ ت` 168. Deux sans racine : `إِنّ ↔ و` 176.
- **Correction en chemin** : deux mots aux mêmes lettres (seuls les signes changent) étaient notés « fin » ; ils ont
  maintenant leur place, « mêmes lettres » (106 couples dans les segments souples, 213 dans les versets).
- **Limite signalée, non corrigée** : « même base : un autre pronom » (code E2) suppose que la différence est le
  pronom dès que les deux mots ont un pronom et la même base ; 101 couples diffèrent en fait par un `ف` au début (le
  pronom est le même). La définition vient du comparateur (porte, M-58) ; la changer toucherait aussi la typologie.

### Décisions et remarques de l'auteur du 2026-12-01 (suite)
- **M-60 (1) et (2)** : « je suis d'accord pour M-60 (1) et M-60 (2) ». Adoptées : chaque paire est rangée dans le groupe
  de sa partie commune (même forme, mêmes mots), sans proche en proche ; les groupes sont mis les uns dans les autres
  (l'arbre, du plus court au plus long) ; chaque partie commune aura sa fiche (fiche commune de M-49). Reste à coder.
- **M-61 (1)** : « on considère `فأقيموا` différente de `أقيموا`, par souci d'être fidèle au maximum au Coran comme il est ;
  peut-être après, dans l'analyse, on essaiera de rapprocher les mots qui ne changent que peu ». Appliqué : rien ne change ;
  les deux mots restent deux formes différentes (c'est déjà le cas). Le nom du changement (« un autre pronom », alors que
  seule la `ف` change) reste tel quel et sera revu avec le rapprochement des mots qui changent peu (plus tard).
- **Question sur les vues** : « est-ce qu'on peut voir la continuité des vues, s'ils partagent des mots ou des blocs (en
  dégradé) ? ». Oui : proposition **M-62** (exploratoire) : une carte continue des paires, la part des mots identiques
  sur un axe et la façon dont ils sont groupés (mots épars, blocs courts, formules) sur l'autre ; les frontières des vues
  tracées dessus ; vos jugements placés dessus, chaque validation à part.
- **Remarque sur les jugements** : « mes jugements à l'aveugle évoluent : entre les 100 premières paires (M-31), les 80
  (M-47), puis les 70 (M-50), mes jugements ont évolué ». Conséquence : les 290 jugements cumulés en M-57 et M-59
  peuvent mêler des critères différents. Proposition **M-63** : un échantillon à l'aveugle qui mêle des paires déjà
  jugées (rejugées sans le savoir, prises dans les trois validations) et les paires de la zone incertaine (M-59 (3)) ;
  l'accord entre l'ancien et le nouveau jugement, par validation ; règle fixée avant le tirage.
- **Demande** : « relis la discussion et dis-moi ce qui reste à faire, en le classant dans un bon ordre ». Liste
  ordonnée écrite dans A_TRANCHER (« Reste à faire, dans l'ordre »).

### M-62 — Le dégradé des vues (2026-12-01, exploratoire, protocole fixé avant calcul)
**Demande de l'auteur** (2026-12-01) : « est-ce qu'on peut voir la continuité des vues, s'ils partagent des mots ou des
blocs (en dégradé) ? » ; « tu peux entamer le dégradé ».
**Protocole** (segments souples ; les 29 443 paires de `typologie_souple.csv`, calcul M-58 ; la forme de chaque paire est
recalculée comme en M-58 et M-60, et doit retrouver la table sans écart ; rien ne change dans le calcul) :
1. **Trois mesures par paire**, prises telles quelles : (a) la **part des mots identiques** (la quantité de la table : mots
   identiques alignés sur le plus long texte) ; (b) la **longueur du plus long bloc commun**, en mots (1 = un mot, 2 = un
   جزء court, 3 et plus = une formule) ; (c) le **nombre de blocs communs** (1 = continue ; 2 ; 3 ou plus).
2. **La carte** : trois panneaux (1 bloc, 2 blocs, 3 blocs ou plus) ; dans chacun, la part des mots identiques en
   tranches de 10 % (axe horizontal) et le plus long bloc (1, 2, 3, 4, 5, 6–7, 8 et plus ; axe vertical). Dans chaque
   case : le nombre de paires (la teinte suit le nombre) et la vue proposée en M-59 qui y domine ; les frontières des
   vues tracées sur la carte. Les paires de l'échelle (portes « bases », « racines », « courte ») sont dans la vue 1 quelle
   que soit leur case : comptées à part.
3. **Continu ou coupure ?** La répartition des paires de part et d'autre de chaque frontière : la part des mots
   identiques par pas de 5 % ; les paires posées exactement sur la moitié ; la longueur du plus long bloc.
4. **Deux traversées en exemples** (une paire tirée au hasard par case, graine 20261202) : (a) de gauche à droite, à
   plusieurs blocs dont le plus long fait 2 mots, une paire par tranche de 10 % ; (b) de bas en haut, à plusieurs blocs
   et 40–49 % de mots identiques, une paire par longueur du plus long bloc (1, 2, 3, 4, 5 et plus).
5. **Vos jugements sur la carte** : les 290 paires jugées à l'aveugle (M-31, M-47, M-48 bis, M-50), chacune un point
   (couleur : la validation ; signe : oui, non, incertain). La part de « oui » parmi les réponses tranchées (marge de
   Wilson) par tranche de mots identiques (moins de 30 %, 30–39, 40–49, 50–59, 60–69, 70 % et plus), pour trois
   courbes : un seul bloc ; plusieurs blocs dont une formule ; plusieurs blocs courts (mots ou جزء courts).
6. **Un premier regard sur l'évolution de vos jugements** : la part de « oui » de chaque validation dans chaque vue
   proposée. Les échantillons ont été tirés différemment (par groupes, pour d'autres questions) : ce regard ne mesure
   pas l'évolution ; c'est le rôle de M-63.
7. **Description seulement** : vos jugements décrits, pas le Coran ; aucun test. Sortie : page `typologie_degrade.html`
   (étage « Les paires »), `tables/degrade.json` ; calcul à part `python -m etude.degrade`.

### M-64 — Étape 5 : la partie commune de chaque paire dans le calcul (M-60 (1)) (2026-12-01, protocole fixé avant calcul)
**Décision de l'auteur** : M-60 (1), adoptée le 2026-12-01 ; « tu peux entamer […] les étapes 5 et 6 ».
**Protocole** (calcul principal, segments souples et versets) :
1. **La partie commune** de chaque paire, règle de M-60 : ses blocs communs (forme de M-58, un mot surveillé isolé ne
   compte qu'au bord), mot pour mot tels qu'écrits, dans l'ordre du texte, séparés par « … » ; forme croisée : le plus
   petit des deux ordres (le même dans les deux sens de la paire).
2. **Le groupe** : les paires de même forme et de même partie commune. Numéro du groupe : S00001… (segments souples),
   V00001… (versets), dans l'ordre des textes (du plus grand groupe au plus petit), puis des paires, de la forme, de la
   partie.
3. **Les tables** `typologie_*.csv` reçoivent, après `forme` et `composition` (la ligne et la colonne du tableau
   général) : `partie_commune`, `groupe`, `groupe_paires`, `groupe_textes`. Les pages de la typologie disent la partie
   commune (page de la typologie : les groupes et un lien vers les fiches ; typologie en exemples : la partie commune
   de chaque paire montrée).
4. **Vérification** : sur les segments souples, les groupes de M-60 retrouvés (9 290 groupes, 29 312 paires avec une
   partie commune).
5. Rien d'autre ne change (vues, familles, règles : après les décisions de l'étape 3). La marque « partie sans mot
   ancré » (M-60 (3)) n'est pas posée : elle attend la décision.

### M-65 — Étape 6 : la fiche de chaque partie commune (M-60 (2) ; fiche commune de M-49) (2026-12-01, protocole fixé avant calcul)
**Décision de l'auteur** : M-60 (2), adoptée le 2026-12-01 ; reprend M-49 (la fiche commune : la partie fixe, puis chaque
case avec les ensembles où elle puise) et les remaniements 2 (cadres et أجزاء en une seule liste) et 3 (l'analyse du
جزء : avant, après, place, clôture).
**Protocole** (segments souples et versets ; les groupes de M-64 ; une fiche par groupe) :
1. **La partie** : ses mots, sa forme (schéma), sa composition, ses textes et ses paires, des références.
2. **Ses prolongements** : pour une partie d'un seul tenant (début commun, fin commune, milieu), le groupe plus court du
   côté fixe (règle de l'arbre de M-60) et les groupes plus longs qui en partent. Pour une partie en plusieurs morceaux
   (cadre, chaîne, et les parties discontinues), ses morceaux quand ils sont eux-mêmes la partie commune d'un groupe
   d'un seul tenant (un cadre « x … y » mène aux fiches de x et de y) : c'est ce qui met cadres et أجزاء dans une seule
   liste.
3. **Ce qui change autour : les cases**. La place de la partie dans chaque texte vient de l'alignement de ses paires.
   Les cases : le trou entre deux morceaux (tout son remplissage, comme les cadres de M-53) ; et, du côté ouvert, le mot
   **avant** (fin commune, milieu) ou **après** (début commun, milieu) la partie (comme les formules de M-53), « bord »
   quand la partie touche le bord du texte. Forme croisée : pas de case. Chaque texte du groupe compte une fois. Chaque
   case est lue par les ensembles, comme M-53 et M-54 : mot à racine (racine, صيغة), mot sans racine, plusieurs mots ;
   part « même racine » parmi les couples de remplissages différents à racine ; sorte de la case (un seul ensemble, un
   ensemble dominant, dispersée, pas assez).
4. **L'analyse du جزء** : la place de la partie dans chaque texte (tout le texte, début, fin, milieu) ; la **clôture** :
   les textes où la partie finit le texte, et parmi leurs occurrences, celles qui finissent un verset ; avant et après
   (les cases du côté ouvert). Si la partie est une formule de l'inventaire M-48 (mêmes mots), son nombre de segments
   dans tout le Coran.
5. **Contrôle, comme M-53** (une marque, pas un filtre) : la part « même racine » dans les cases des fiches, contre les
   mêmes remplissages à racine rebattus entre cases de même sorte (200 tirages, graine 20261130).
6. **Sortie** : pages `parties_souple.html` et `parties_aya.html` (graphiques ; les fiches rangées en arbres ; recherche
   par mot et filtre par forme), tables `parties_*.csv` (une ligne par groupe), `parties.json` ; dans le calcul
   principal, et à part : `python -m etude.calcul_parties`. Description seulement.

**Résultats M-62** (page `typologie_degrade.html`, étage « Les paires » ; `tables/degrade.json` ; modules `etude/degrade.py`
(calcul à part, environ 35 s), `etude/pages_degrade.py` ; tests dans `tests/test_parties.py` ; exploratoire). Forme
recalculée : 0 écart avec la table ; 131 paires sans partie commune laissées de côté ; 1 425 paires de l'échelle.
- **La carte** (trois panneaux) : 1 bloc 15 859 paires ; 2 blocs 11 452 ; 3 blocs ou plus 2 001. Plus long bloc, panneau
  « 1 bloc » : 1 mot 108, 2 mots 1 712, 3 mots 6 576, 4 mots 4 294, 5 mots 1 874, 6–7 mots 1 045, 8 et plus 250 ; panneau
  « 2 blocs » : 60, 6 161, 3 275, 1 188, 423, 274, 71. Les vues y sont des zones voisines ; les cases faites seulement de
  paires de l'échelle sont grises.
- **Continu ou coupure** : pas de vide aux frontières. Le seul creux, juste sous la moitié (772 paires entre 45 et 49 %,
  contre 3 170 entre 40 et 44 % et 3 961 entre 50 et 54 %), vient du calcul : aucune fraction de dénominateur 10 ou moins
  ne tombe entre 45 et 50 % ; les 10 240 paires dont le plus long texte a 10 mots ou moins ne peuvent pas y tomber.
  **3 644 paires (12 %) ont exactement la moitié de leurs mots identiques** (vue 1 : 2 694 ; vue 4 : 950) ; c'est la valeur
  la plus fréquente (puis 1/3 : 1 704 ; 1/4 : 1 097 ; 3/5 : 1 027).
- **Vos jugements** (290 placés ; part de oui parmi les réponses tranchées, par tranche : moins de 30 %, 30–39, 40–49,
  50–59, 60–69, 70 et plus) : **un seul bloc** 94 % (16), 93 % (14), 93 % (14), 84 % (38, les incertains de la zone « à
  vérifier »), 100 % (31), 100 % (16) ; **plusieurs blocs courts** 33 % (21), 50 % (12), 80 % (5), 94 % (18), 100 % (9),
  100 % (1) : une pente, pas une marche ; **plusieurs blocs dont une formule** : 4 oui sur 6 sous la moitié, 21 sur 22
  au-dessus.
- **Premier regard sur l'évolution** (échantillons tirés différemment, ne mesure pas l'évolution) : vue 1, incertains
  M-31 15 sur 64, M-47 10 sur 70, M-50 0 sur 36 ; vue 3, oui M-31 1 sur 7, M-47 3 sur 8, M-48 bis 7 sur 16 ; part
  d'incertains : M-31 25 %, M-47 15 %, M-48 bis 9 %, M-50 26 % (M-50 tirait exprès dans la zone incertaine).
- **Ajouts de présentation, après le premier rendu** : la note sur le creux de 45–49 % (vérifiée sur les fractions) ; le
  nuage des jugements suit les classes de longueur de la carte ; sur les courbes, un point de moins de 5 réponses
  tranchées est creux et n'est pas relié.
**Lecture proposée** (sur la page) : les vues sont des coupes dans un continu, aucune n'a de bord naturel ; la moitié
compte surtout pour les paires en morceaux courts (vos oui y montent en pente et deviennent presque sûrs vers la
moitié) ; pour une partie d'un seul tenant, vos oui sont hauts des deux côtés. Possibilité : garder les quatre vues pour
ranger, et donner à chaque paire sa place sur la carte (part des mots identiques, plus long bloc, nombre de blocs).

**Résultats M-64** (calcul complet du 2026-12-01 ; module `etude/typologie.py` : `decrire` lit la partie commune,
`numeroter` donne le groupe ; tables `typologie_*.csv`, colonnes `partie_commune`, `groupe`, `groupe_paires`,
`groupe_textes` après `forme` et `composition` ; page de la typologie : section « La partie commune de chaque paire » ;
typologie en exemples : la partie commune de chaque paire montrée ; test dans `tests/test_parties.py`) :
- **Vérification** : segments souples, 9 290 groupes pour 29 312 paires avec une partie commune : les groupes de M-60
  retrouvés (9 290 ; 29 312). Versets : 16 982 groupes pour 40 038 paires.
- Rien d'autre n'a changé dans le calcul (vues, familles, règles) ; la marque « partie sans mot ancré » n'est pas posée.

**Résultats M-65** (pages `parties_souple.html` et `parties_aya.html`, étage « Les suites fixes » ; tables
`parties_*.csv`, `parties.json` ; modules `etude/parties.py`, `etude/pages_parties.py`, `etude/calcul_parties.py` (à part,
environ 2 min pour les deux découpages ; appelé aussi par le calcul principal) ; 3 tests nouveaux ; description
seulement) :
- **Segments souples, 9 290 fiches** : groupes de 2 textes 6 422, 3 textes 1 448, 4–5 846, 6–10 412, 11–20 117, 21 et plus
  45. Par forme : début commun 3 040, milieu 2 774, fin commune 1 351, croisée 1 162, cadre 798, chaîne 165.
- **Prolongements** : 3 216 parties d'un seul tenant ; 1 793 ont un groupe plus court du côté fixe, 829 ont des groupes
  plus longs. 6 074 parties en plusieurs morceaux (13 809 morceaux) : 6 682 morceaux sont eux-mêmes la partie d'un groupe
  d'un seul tenant ; 1 259 parties ont tous leurs morceaux dans un groupe. 2 852 parties sont des formules de M-48.
- **Les cases** : avant 4 125, entre deux morceaux 5 827, après 5 814. Sortes : avant — un seul ensemble 430, un ensemble
  dominant 1 063, dispersée 210, pas assez 2 422 ; entre deux morceaux — 269, 441, 40, 5 077 (des trous de plusieurs mots,
  et des groupes d'une seule paire) ; après — 225, 2 036, 512, 3 041.
- **Contrôle** (une marque) : entre deux morceaux, deux remplissages différents à racine sont de même racine dans 38,4 %
  des couples, contre 0,7 % en moyenne au hasard (1,2 % au plus, 200 tirages) ; avant et après, 8,6 % contre 0,7 % (0,8 %
  au plus).
- **Place et clôture** : la partie est au début de 10 398 textes (comptés dans chacun de leurs groupes), au milieu de
  8 133, à la fin de 4 877, le texte entier de 3 817. Elle finit 8 694 textes ; leurs 10 426 occurrences finissent un verset
  5 385 fois (52 %).
- **Versets, 16 982 fiches** (12 749 groupes de 2 textes, dans la table seulement : avec eux la page dépassait 14 Mo) ;
  contrôle : entre deux morceaux 36,4 % contre 0,7 % ; avant et après 7,0 % contre 0,6 %.
- **Choix de présentation** (après le premier rendu) : à partir de 3 textes, une fiche à déplier ; à 2 textes (une seule
  paire), une ligne de tableau ; un remplissage de plus de 8 mots est coupé à l'affichage (entier dans la table) ;
  recherche sur les lettres (sans les signes), filtre par forme et par nombre de textes ; un lien `#S00001` ouvre la fiche.
- **Limites** : un même texte peut avoir sa partie à deux places selon la paire (96 textes-groupes en segments souples, 625
  en versets) : la première place est gardée ; une forme croisée n'a pas de case ; du côté ouvert, la case ne lit que le
  mot voisin.
- **Calcul complet** du 2026-12-01 : 1 352 s ; tests : 157 passés.

### Ce qui reste, après M-62, M-64 et M-65 (2026-12-01)
À trancher (A_TRANCHER) : M-59 (1), mise à jour par le dégradé ; M-59 (2), (3), (5) ; M-60 (3) ; **M-65 (1)**, nouvelle :
la fiche convient-elle (case du côté ouvert lue sur le seul mot voisin ; groupes d'une seule paire en lignes de tableau ;
ce qui manque) ? Reste à faire, dans l'ordre : M-63 (l'échantillon de rejugement, à préparer puis à juger) ; trancher ;
appliquer ; refaire le calcul entier ; les cadres passés par les règles (à partir des cases des fiches) ; plus tard, le
rapprochement des mots qui changent peu.

### M-63 — Vos jugements évoluent-ils ? Rejugement à l'aveugle et zone incertaine (2026-12-01, protocole fixé avant le tirage)
**Remarque de l'auteur** (2026-12-01) : « mes jugements à l'aveugle évoluent : entre les 100 premières paires (M-31), les
80 (M-47), puis les 70 (M-50) ». **Décision** : « oui, prépare M-63 ». Les relectures M-57, M-59 et M-62 cumulent les 290
jugements des quatre validations (M-31, M-47, M-48 bis, M-50) ; M-63 dit si ce cumul tient. M-48 bis (40 paires, entre
M-47 et M-50) est pris aussi, puisqu'il est dans le cumul.
**Échantillon** (segments souples ; graine 20261203 ; 80 paires) :
1. **58 paires déjà jugées** : dans chacune des quatre validations, 5 paires tirées au hasard parmi celles jugées « oui »,
   5 parmi « non », 5 parmi « incertain » (toutes s'il y en a moins : M-48 bis n'a que 3 incertains). Les paires sans
   réponse sont laissées. Chaque paire est présentée comme la première fois (les deux mêmes textes, dans le même ordre).
2. **22 paires nouvelles de la zone incertaine** (M-59 (3) : une seule partie commune de 2 mots, au moins la moitié des
   mots identiques, un trou de plusieurs mots sans couple mot pour mot ; 1 130 paires), jamais jugées.
3. Les 80 paires mêlées au hasard ; la page ne dit pas d'où vient une paire ; même question (« ces deux textes forment-ils
   une vraie متشابهة ? »), mêmes réponses (oui, non, incertain, commentaire) ; le verset entier à portée de clic (comme
   M-47 à M-50 ; M-31 ne l'avait pas : écart noté). La clé (`validation_m63_cle.csv`, avec les anciennes réponses) n'est
   pas à ouvrir avant la fin.
**Mesures** :
1. Pour chaque validation : le tableau ancienne réponse × nouvelle (3 × 3) ; la part de réponses identiques et le kappa de
   Cohen (trois réponses) ; parmi les paires **tranchées les deux fois** (oui ou non), la part qui garde le même sens ; les
   sortes de changements : incertain → tranché, non → oui, oui → non, tranché → incertain.
2. Une estimation pour toute la validation : la part de réponses identiques, pondérée par la part de chaque ancienne
   réponse dans la validation (l'échantillon est tiré par ancienne réponse, pas au hasard dans la validation).
3. La zone incertaine : part de oui parmi les réponses tranchées et part d'incertains, sur toutes les paires de la zone
   jugées dans M-63 (nouvelles et rejugées), avec la marge de Wilson.
**Règles, fixées avant le tirage** :
- **R1 (cumuler ou lire par période)** : les 290 jugements se cumulent si, parmi les paires tranchées les deux fois, au
  moins 90 % gardent le même sens sur l'ensemble, et au moins 75 % dans chaque validation. Sinon, on les lit par
  période : les relectures (M-57, M-59, M-62) sont refaites validation par validation. Dans les deux cas, pour une paire
  rejugée, la réponse de M-63 est ajoutée à côté de l'ancienne ; aucune n'est effacée. Un ancien « incertain » devenu oui
  ou non n'est pas un désaccord : il est compté à part (un doute levé).
- **R2 (zone incertaine, M-59 (3))** : si au moins un tiers des réponses de la zone sont « incertain », ou si la part de
  oui parmi les tranchées est sous 2 sur 3, la proposition « la zone devient la vue à vérifier » est soutenue ; sinon (au
  moins 2 oui sur 3 tranchées et moins d'un tiers d'incertains), la zone reste dans la vue 1. La décision reste à
  l'auteur.
**Sortie** : page à remplir `validation_m63.html` (réponses enregistrées dans le projet par le serveur, comme M-50) ;
après vos réponses, `python -m etude.validation lire63` écrit `validation_m63_resultats.html` et
`tables/validation_m63_resultats.json`. Description de vos jugements, pas du Coran.

**Tirage M-63 fait** (2026-12-01, `python -m etude.validation tirer63` ; fonctions `anciennes_reponses`, `tirer63`,
`mesurer63`, `verdict63`, `page_resultats63` dans `etude/validation.py` ; 2 tests nouveaux) : 80 paires, sans doublon ;
58 rejugées (M-31 15, M-47 15, M-48 bis 13, M-50 15 : 5 oui, 5 non, 5 incertains chacune, 3 incertains pour M-48 bis) et
22 nouvelles de la zone incertaine ; 13 des paires rejugées sont aussi dans la zone : 35 paires de la zone en tout. Par
vue proposée (M-59) : vue 1 23, vue 2 6, vue 3 16, vue 4 35. La page `validation_m63.html` ne dit pas d'où vient une
paire ; la clé `tables/validation_m63_cle.csv` garde les anciennes réponses. En attente de vos réponses.

**Résultats M-63** (2026-12-02 ; vos 80 réponses, aucune manquante ; `python -m etude.validation lire63` ; page
`validation_m63_resultats.html`, avec un graphique ajouté : ce que chaque ancienne réponse est devenue ; table
`tables/validation_m63_resultats.json`). Description de vos jugements, pas du Coran.
- **Ancienne réponse → nouvelle, les 58 paires rejugées** : anciens « oui » (20) → 18 oui, 1 non, 1 incertain ; anciens
  « non » (20) → **9 oui, 1 non, 10 incertains** ; anciens « incertain » (18) → 15 oui, 3 incertains. Réponses
  identiques 38 % (22 sur 58) ; kappa 0,06.
- **Par validation** (même sens parmi les paires tranchées les deux fois) : M-31 5 sur 8, M-47 5 sur 8, M-48 bis 4 sur 7,
  M-50 5 sur 6 ; ensemble 19 sur 29 (66 %). Estimation de la part de réponses identiques pour toute la validation : M-31
  70 %, M-47 77 %, M-48 bis 50 %, M-50 60 %. (M-31 et M-47 ont le même tableau 3 × 3 : vérifié, ce sont des paires
  différentes, la coïncidence est réelle.)
- **Le sens du changement** : il va presque toujours dans le même sens : 1 seul « oui » devenu « non », 19 « non » sur 20
  devenus « oui » ou « incertain », 15 incertains sur 18 devenus « oui ». Vos jugements récents sont **plus larges** :
  vous acceptez aujourd'hui des paires que vous refusiez.
- **R1** : 66 % de même sens (sous 90 %), et chaque validation sous ou près de 75 % → **les jugements se lisent par
  période**. Les relectures M-57, M-59, M-62 sont à refaire validation par validation ; pour chaque paire rejugée, la
  réponse de M-63 est à côté de l'ancienne.
- **R2** (zone incertaine, 35 réponses dont 22 nouvelles) : 24 oui, 3 non, 8 incertains ; oui parmi les tranchées 89 %
  (marge de Wilson 72 à 96 %), incertains 23 % → **non soutenue : la zone reste dans la vue 1**. Avant M-63, la zone
  avait 19 incertains sur 40 de vos réponses : l'écart suit le même élargissement.
- **Vos commentaires** (3) : paire n° 1 (`و مَا يُضِلّ بِه إِلَّا ٱلْفَٰسِقِين` 2:26 / `و مَا تَوْفِيقى إِلَّا بِٱللَّه` 11:88) :
  « peut-être cette forme est une forme de تشابه : وما … إلا » ; n° 5 (2:283 / 22:68) et n° 9 (2:218 / 9:88) : « peut-être
  un autre type de forme ». Voir M-66.

### M-66 — Une autre forme : le squelette de petits mots (« formes logiques ») (2026-12-02, question, rien calculé)
**Votre remarque** (2026-12-02, avec M-63) : « peut-être qu'il y a d'autres formes à découvrir (plutôt des formes
logiques) ? »
**Constat dans le calcul actuel** : M-58 (point 5, votre décision) ne garde un petit mot surveillé isolé (و, مَا, إِلَّا,
ٱللَّه, مِن…) comme partie commune que s'il tient un bord. Pour la paire n° 1, la partie commune retenue est donc
`و مَا` (début commun) ; le `إِلَّا` du milieu, présent dans les deux textes à la même place, est laissé de côté. C'est
exactement ce que vous voyez : `و مَا … إِلَّا …`. La forme que vous appelez « logique » est faite de petits mots isolés
dans le même ordre, avec des trous entre eux ; le calcul actuel la coupe à son premier mot.
**Ce que montrent vos 80 réponses** (observation après coup sur 17 paires, pas un test) : dans les deux groupes
`و مَا` (S00001, S00002), les 7 paires où les deux textes ont `و مَا … إِلَّا …` dans cet ordre ont reçu 6 oui et 1
incertain ; les 10 autres paires des mêmes groupes, 2 oui, 2 non, 6 incertains. Ailleurs (`و ٱللَّه …`, `و كَان …`),
les paires sont trop peu nombreuses pour dire quelque chose.
**Proposition (à valider : c'est une notion nouvelle)** : une seconde lecture de chaque paire, à côté de la typologie
M-58 (qui ne change pas) : le **squelette**, c'est-à-dire tous les mots identiques des deux textes, dans le même ordre, y
compris les petits mots isolés au milieu ; les trous entre eux sont des cases (comme les cadres de M-65). Seulement des
formes, pas de catégorie grammaticale. Puis : (1) le recensement des squelettes qui reviennent (combien de textes,
de paires) ; (2) pour chacun, le contrôle au hasard interne au Coran (les mêmes textes appariés au hasard : un squelette
de petits mots fréquents apparaît souvent par hasard ; c'est une marque, pas un filtre) ; (3) une fiche par squelette,
avec ses cases lues par les ensembles (racines, صيغ) ; (4) graphiques ; (5) un échantillon à l'aveugle.
**Défaut en attendant** : rien ne change dans le calcul ; le protocole de M-66 sera écrit ici avant tout calcul, après
votre accord.

**Décisions de l'auteur (2026-12-04)** : « oui on lance m-66 et on revoie les decisions prises sur mes anciens
jugements ». M-66 (la notion de squelette) est validée ; M-63 (1) : les décisions prises sur les anciens jugements sont
revues (M-67).

**Protocole M-66, fixé avant le calcul** (segments souples ; paires de `typologie_souple.csv` ; graine 20261204).
Exploratoire : la typologie M-58 et le calcul principal ne changent pas.
1. **Le squelette d'une paire** : tous les blocs de mots identiques alignés par le comparateur (le même alignement que
   M-58), **sans** la règle M-58 (5) : les petits mots surveillés isolés au milieu sont gardés. Seulement si les blocs
   sont dans le même ordre dans les deux textes (une paire croisée n'a pas de squelette : comptée à part). Écrit mot pour
   mot dans l'ordre du texte, les blocs séparés par « … » ; un bord ouvert est marqué « ▢ » : pas de « ▢ » au début si le
   premier bloc ouvre les deux textes, pas de « ▢ » à la fin si le dernier bloc les ferme tous les deux. Exemple : pour
   2:26 / 11:88 (`و مَا يُضِلّ بِه إِلَّا ٱلْفَٰسِقِين` / `و مَا تَوْفِيقى إِلَّا بِٱللَّه`), le squelette est `و مَا … إِلَّا ▢`.
2. **Ce que le squelette ajoute** : le nombre de mots du squelette qui ne sont pas dans la partie commune M-64. Une paire
   est « enrichie » si ce nombre est au moins 1.
3. **Les squelettes qui reviennent** : groupés par squelette identique (sans proche en proche, comme M-64), avec leur
   nombre de paires et de textes.
4. **Dans tout le Coran** : pour chaque squelette d'au moins 2 blocs porté par au moins 2 paires, les textes (segments
   souples) qui le portent : les blocs dans l'ordre, chaque bloc d'un seul tenant, un trou d'au moins 1 mot et d'au plus
   le plus grand trou vu dans les paires du groupe, les bords respectés (sans « ▢ » au début, le premier bloc ouvre le
   texte ; sans « ▢ » à la fin, le dernier le ferme). On compte les textes et les occurrences.
5. **Contrôle au hasard, interne au Coran** : le même compte sur le Coran dont les mots sont mélangés à l'intérieur de
   chaque texte (mêmes mots, mêmes longueurs ; 20 tirages). Pour chaque squelette : le compte observé, la moyenne au
   hasard, le rapport, et la marque « dans le hasard » si l'observé ne dépasse pas le plus haut des 20 tirages. Une marque,
   pas un filtre.
6. **Vos jugements** : toutes vos réponses retrouvées dans la table (M-31, M-47, M-48 bis, M-50, M-63), **par période** (règle
   R1 de M-63) : part de « oui » des paires enrichies et non enrichies, et parmi les paires dont la partie commune n'a que
   des mots surveillés (M-60 (3)).
7. **Sorties** : page `squelettes_souple.html` (graphiques : ce que le squelette ajoute ; les squelettes les plus portés,
   observé contre hasard ; vos jugements par période ; une table des squelettes avec deux textes exemples et leurs
   références), table `tables/squelettes_souple.csv`, mesures `tables/squelettes.json`. Description, pas
   d'interprétation.

### M-67 — Revoir les décisions prises sur vos anciens jugements (2026-12-04, protocole fixé avant le tirage)
**Pourquoi** : M-63 montre que vos jugements se sont élargis (19 anciens « non » sur 20 devenus « oui » ou « incertain » ;
1 seul « oui » devenu « non »).
**1. Relecture** (sans nouveau jugement) : la liste des décisions qui reposent sur vos jugements, le sens dans lequel
chacune a tranché (accepter ou refuser des paires), et ce que les 58 paires rejugées en M-63 en disent :
- M-31 : vue « variation » validée (accepter) ; M-47 : portes « bases », « racines », « courte » gardées dans « variation »
  (accepter) ; M-50 : A3, A4, A5 passent dans « variation » (accepter) ; M-63 R2 : la zone incertaine reste dans la vue 1
  (accepter, déjà avec vos réponses récentes) ;
- M-48 bis : seuil de 3 mots, la vue « partage » scindée en « formule partagée » et « partage faible » (refuser les paires
  à bloc court) : **la seule qui repose sur des « non »**.
Un jugement plus large ne peut que renforcer une décision qui accepte ; il peut défaire une décision qui refuse. Les
décisions qui acceptent ne sont donc pas rejugées ; M-48 bis l'est.
**2. Échantillon à l'aveugle** (graine 20261205 ; 80 paires jamais jugées dans M-31, M-47, M-48 bis, M-50, M-63 ; tiré
après le calcul M-66, dans cet ordre, sans doublon) :
- G3 : 15 paires **enrichies** par le squelette (M-66), parmi celles dont la partie commune n'a que des mots surveillés,
  et dont le squelette a au moins 2 blocs ;
- G5 : 15 paires **non enrichies**, parmi celles dont la partie commune n'a que des mots surveillés ;
- G1 : 20 paires « partage faible » (comme M-48 bis : portes 1, 2, 1+2, moins de la moitié de mots identiques, plus long
  bloc commun de moins de 3 mots, dans `fiches_souple.csv`) ;
- G2 : 20 paires « formule partagée » (mêmes conditions, plus long bloc d'au moins 3 mots) ;
- G4 : 10 témoins « variation » (portes 1, 2, 1+2, au moins la moitié de mots identiques).
Même page et même question que d'habitude ; la page ne dit pas d'où vient une paire.
**Règles, fixées avant le tirage** (part de « oui » parmi les réponses tranchées) :
- **Témoin** : si G4 est sous 2 sur 3, rien n'est appliqué et on en parle.
- **R1 (M-48 bis revue)** : si G2 ≥ 2/3 et G1 < 1/2, la décision tient. Si G1 ≥ 2/3, la scission ne suit plus votre
  jugement : proposition de fondre « partage faible » dans « formule partagée » (à vous de trancher). Entre les deux, la
  scission tient, avec la note « zone où l'identité des mots ne décide pas ».
- **R2 (M-66)** : si G3 ≥ 2/3 et que G3 dépasse G5 d'au moins 20 points, le squelette sépare vos réponses : proposition de
  le donner à chaque paire de la typologie (comme une lecture à côté de la partie commune). Sinon, il reste une page
  d'exploration.
**Sortie** : `validation_m67.html` ; après vos réponses, `python -m etude.validation lire67`.

**Résultats M-66** (2026-12-04 ; `python -m etude.squelettes`, 36 s ; page `squelettes_souple.html` ; tables
`squelettes_souple.csv`, `squelettes_paires_souple.csv`, `squelettes.json` ; 4 tests). Segments souples.
- **Écart au protocole, noté** : le point 4 demandait un trou d'au moins 1 mot entre deux blocs. Au premier calcul, des
  textes des paires elles-mêmes n'étaient pas retrouvés : deux blocs séparés dans un texte peuvent se toucher dans l'autre
  (`و كَان ٱللَّه عَلِيما حَكِيما` / `و كَان ذَٰلِك عَلَى ٱللَّه يَسِيرا` : `و كَان … ٱللَّه`). Corrigé : trou de 0 mot
  jusqu'au plus grand trou vu. Vérification : tous les textes des paires sont retrouvés (0 groupe en défaut).
- **Paires** : 29 443 ; 7 339 croisées (sans squelette) ; 22 103 avec squelette, dont **5 353 enrichies** (le squelette
  ajoute 1 mot à 4 560, 2 mots à 681, 3 à 99, 4 ou plus à 13). Parmi les 4 545 paires dont la partie commune n'a que des
  mots surveillés, 1 454 sont enrichies.
- **Squelettes** : 7 850 différents ; 1 543 ont au moins 2 blocs et 2 paires, cherchés dans tout le Coran : **6 seulement
  sont « dans le hasard »** (par exemple `▢ و … و ▢` : 1 826 textes, 1 886 au hasard ; `▢ مِن … و ▢` : 430 contre 525).
- **Exemples** (textes du Coran qui le portent, contre la moyenne de 20 tirages au hasard) : `و مَا … إِلَّا ▢` 103 textes
  (110 occurrences) contre 2,2 (au plus 4) ; il est porté par 223 paires, mais celles-ci ne relient que 35 de ces textes :
  la porte n'en apparie qu'un tiers. `و مَا … مِن ▢` 85 contre 3,3 ; `و مَا … ٱللَّه ▢` 64 contre 3,0 ;
  `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا … لَا ▢` 37 contre 0,05 ; `و كَان … ٱللَّه ▢` 28 contre 1,6.
- **Vos jugements par période** (365 réponses retrouvées ; oui sur tranchées, squelette enrichi / non enrichi) : M-31 11/12
  et 47/50 ; M-47 13/14 et 39/39 ; M-48 bis 4/4 et 15/20 ; M-50 14/17 (14 incertains) et 19/20 ; M-63 28/31 et 17/17.
  Parmi les paires dont la partie commune n'a que des mots surveillés : M-50 8/11 (14 incertains) et 6/6 ; M-63 20/22 et
  7/7. Dans ces échantillons, qui n'ont pas été tirés pour cette question, une paire enrichie n'a pas plus de « oui » ;
  elle a plus d'incertains (M-50). M-67 le mesure sur un échantillon tiré pour cela.

**M-67, relecture** (sans nouveau jugement ; les 58 paires rejugées en M-63, rangées par la décision qu'elles portaient) :
- **Bloc commun de moins de 3 mots** (M-48 bis « moins de 3 mots » et témoin « partage faible » de M-47 ; 12 paires) :
  avant, 1 oui, 7 non, 4 incertains ; **aujourd'hui, 8 oui, 4 incertains, 0 non**. C'est la décision qui reposait sur des
  « non » : vos jugements d'aujourd'hui ne la soutiennent plus sur ces 12 paires.
- **Bloc de 3 mots ou plus** (M-48 bis ; 4 paires) : avant 4 oui ; aujourd'hui 3 oui, 1 non.
- **Décisions qui acceptent** : portes « bases », « racines », « courte » (M-47 ; 12 paires) : 9 oui, 3 incertains, 0 non ;
  A3, A4, A5 (M-50 ; 14 paires) : 8 oui, 1 non, 5 incertains (dont 3 en A4) ; vue « variation » (M-31 ; 3 paires) : 3 oui.
  Elles tiennent.
- Ces nombres sont petits (l'échantillon M-63 n'était pas tiré par décision) : l'échantillon M-67 tranche.

**Tirage M-67 fait** (2026-12-04, `python -m etude.validation tirer67` ; `tirer67`, `verdict67`, `page_resultats67` dans
`etude/validation.py` ; 2 tests) : 80 paires, sans doublon, aucune déjà jugée : G3 15, G5 15, G1 20, G2 20, G4 10. Page
`validation_m67.html` ; clé `tables/validation_m67_cle.csv`. En attente de vos réponses.

**Résultats M-67** (2026-12-04 ; `python -m etude.validation lire67` ; page `validation_m67_resultats.html`, deux
graphiques ; `tables/validation_m67_resultats.json`). 80 réponses sur 80. Part de « oui » parmi les réponses tranchées :
- G4 témoins « variation » : 10 oui sur 10 (marge 72–100 %) : le témoin tient, les règles s'appliquent.
- G2 « formule partagée » : 20 sur 20 (84–100 %) ; **G1 « partage faible » : 16 oui, 1 non, 3 incertains, soit 94 %
  (73–99 %)**. En M-48 bis, le même groupe avait 7 oui sur 16.
- G3 squelette enrichi : 13 oui, 2 incertains, 0 non (100 %, 77–100 %) ; G5 non enrichi : 14 oui, 1 non (93 %, 70–99 %).
- **R1** : G1 ≥ 2/3 → la scission ne suit plus votre jugement : **proposition de fondre « partage faible » dans « formule
  partagée »** (à vous de trancher : M-68 (1)).
- **R2** : G3 ne dépasse G5 que de 7 points (moins de 20) → le squelette ne sépare pas vos réponses : **il reste une page
  d'exploration**.
- Description de G1 par ses suites communes (la porte 1 demande au moins une suite de 2 mots ; chaque paire de G1 en a donc
  une) : deux suites de 2 mots, 17 paires : 15 oui, 1 non, 1 incertain ; une seule suite de 2 mots, 3 paires : 1 oui,
  2 incertains. Trop peu de paires dans le second cas pour en tirer une règle.
- G3 et G5, la واو seule : parmi les 15 paires de G3, 3 ont un squelette qui n'ajoute qu'une واو (n° 16, 35 : oui ; n° 61 :
  incertain, avec votre commentaire) ; les 12 autres ajoutent `إِلَّا`, `مِن`, `مَا`, `كَان`, `لِأُولِى`, `بِمَا`… : 11 oui,
  1 incertain (n° 68, `و مَا … مِن`). Sur tout le Coran, **1 628 des 5 353 paires enrichies n'ont qu'une واو seule en
  plus** de leur partie commune.

**Vos commentaires** (2026-12-04, recopiés) :
- message : « je pense que j'ai accepté le seuil de deux mots avec quelques incertitudes (quand les deux se suivent je les
  prends ; quand ils ne se suivent pas ? j'hésite aussi sur la واو si elle est seule). Dans l'exemple 71 il y a deux mots
  qui sont identiques et un autre qui est de la même racine : faut-il distinguer cela comme une forme à part ? Faut-il
  aussi distinguer des formes plutôt de contenu, des formes plutôt de type logique, et des formes mélangées, par exemple
  un mot de racine et avec lui des mots connecteurs ? »
- n° 11 (6:12 / 64:1) : « ما se répète 2 fois : est-ce que ces cas sont identifiés en prenant en considération leurs
  répétitions ? » ; n° 30 (16:35 / 17:56) : « من دونه se répète 2 fois dans un segment : comment le traiter ? » ;
- n° 23 (17:95 / 34:2) : « forme complexe de تشابه » ;
- n° 29 (11:104 / 19:64, `و مَا … إِلَّا`) : « ce sont des formes qui ressemblent à la logique moderne avec des "si",
  "sauf", "quel que soit"… c'est plus en relation avec la forme qu'avec le contenu » ;
- n° 61 (20:73 / 73:20) : « j'hésite sur la deuxième واو : est-ce qu'on la traite comme ما ou non ? » ;
- n° 74 (3:97 / 4:6) : « كان ici se déplace ».

**Ce que le calcul fait aujourd'hui de ces cas** (lu dans les tables, rien de recalculé) :
- **n° 71** (2:270 / 3:92) : partie commune `و مَا … فَإِنّ ٱللَّه` ; squelette `و مَا … مِن … فَإِنّ ٱللَّه ▢` ; le couple
  `أَنفَقْتُم` / `تُنفِقُوا` (même racine) est lu dans le premier trou, comme une nature (تشابه : « une autre صيغة »). Il
  n'entre ni dans la forme ni dans le squelette.
- **Répétition** (n° 11, 30) : chaque mot est aligné une seule fois. n° 11 : `مَا فِى ٱلسَّمَٰوَٰت و … ٱلْأَرْض`, la seconde
  `مَا فِى` de 64:1 est lue comme un « ajout de plusieurs mots ». n° 30 : partie commune `مِن دُونه … و لَا`, le second
  `مِن دُونه` de 16:35 reste dans un trou. Rien ne marque qu'un mot du trou répète un mot commun.
- **n° 74** : `و مَن دَخَلَه كَان` / `و مَن كَان` : l'ordre est le même, un mot (`دَخَلَه`) est inséré avant `كَان`. La
  typologie ne voit pas `كَان` (mot surveillé isolé, hors bord, M-58 point 5) ; le squelette le voit (`و مَن … كَان`).
  Ce n'est pas un déplacement au sens de M-58 (un mot dont le partenaire est hors du trou).

### M-68 — Vos remarques sur M-67 : questions (2026-12-04, rien calculé)
1. **R1 : fondre « partage faible » dans « formule partagée »** (une seule vue « partage ») ? Variante : ne fondre que les
   paires qui ont au moins deux suites de 2 mots (15 oui sur 17), les autres restant « partage faible » (1 oui sur 3 :
   trop peu pour décider). Défaut : la scission reste jusqu'à votre décision.
2. **Deux mots qui ne se suivent pas, et la واو seule.** Aujourd'hui, la typologie ne garde un petit mot isolé que s'il
   tient un bord (M-58, point 5) ; le squelette les garde tous. Proposition : dans le squelette, une **واو isolée** (qui
   ne touche aucun autre mot commun) ne compte pas, comme M-48 a coupé la واو seule en fin de formule ; les autres petits
   mots isolés (`إِلَّا`, `مِن`, `مَا`, `كَان`…) restent. Défaut : le squelette reste tel qu'il est (page d'exploration).
3. **Un mot de même racine dans la forme** (n° 71). Proposition : une écriture de la forme où un couple aligné de même
   racine compte comme une place de la forme, écrite par sa racine (par exemple `و مَا [نفق] مِن … فَإِنّ ٱللَّه`), à côté
   de la forme actuelle (mots identiques seulement). Les outils existent (composition M-46 : mots alignés de même racine ;
   écriture par racines des portes). Défaut : non, le couple reste une nature du trou.
4. **Formes de contenu, formes « logiques », formes mêlées.** Les notions du document permettent de le dire sans
   interpréter : un mot **à racine** ou **sans racine** (annotation du corpus). Proposition : ranger chaque partie
   commune (et chaque squelette) en « mots sans racine seulement », « mots à racine seulement », « mêlée », et lire vos
   jugements et les groupes par ces trois sortes. Attention : `ٱللَّه`, `كَان`, `قَال` ont une racine dans l'annotation ;
   `و كَان ٱللَّه` serait donc « mêlée ». Autre liste possible : les mots surveillés (sans racine, ou dans au moins 2 % des
   textes), qui comptent `ٱللَّه` et `كَان` parmi les petits mots. Le nom « logique » n'est pas repris dans les pages
   (règle 5). Défaut : rien n'est calculé (nouvelle notion à valider, règle 4) ; si oui, laquelle des deux listes.
5. **La répétition dans un texte** (n° 11, 30). Proposition : une marque « répétition » quand un mot (ou une suite) d'un
   trou est identique à un mot commun du même texte. Une marque, pas un filtre. Défaut : pas de marque.

**Décisions de l'auteur sur M-68** (2026-12-04) : « je suis d'accord, on ne compte pas la واو isolée dans le squelette » ;
« oui tu peux fondre tout ».
- **M-68 (1) tranchée** : « partage faible » est fondu dans « formule partagée » (une seule vue « partage »). Appliqué à
  l'étape « appliquer les décisions » (A_TRANCHER), avec les vues comme zones du tableau (M-59 (1)), pour ne pas refaire
  les vues deux fois ; d'ici là, les pages gardent la scission.
- **M-68 (2) tranchée** : la واو isolée ne compte pas dans le squelette.
- M-68 (3), (4), (5) : questions et réponses en cours (ci-dessous, M-69).

**Protocole M-68 (2)** (fixé avant le calcul) : dans `etude/squelettes.py`, un bloc du squelette fait d'une seule `و`
est retiré, où qu'il soit (au milieu, ou au bord quand la partie commune le garde, M-58 point 5) ; la typologie et la
partie commune ne changent pas. Les bords ouverts (« ▢ ») se lisent sur les blocs qui restent ; le trou entre deux blocs
compte la `و` retirée comme un mot du trou. Les mots ajoutés = les mots du squelette qui ne sont pas dans la partie
commune. Une paire dont il ne reste aucun bloc est « sans squelette » (comptée à part). Tout M-66 est refait (recherche
dans le Coran, 20 tirages, graine 20261204) ; on compare avec le premier calcul : paires enrichies, squelettes cherchés,
squelettes « dans le hasard ». Les résultats M-67 ne sont pas relus (échantillon tiré sur l'ancien squelette ; R2 reste
ce qu'elle est).

**Résultats M-68 (2)** (2026-12-04 ; `python -m etude.squelettes`, 33 s ; page `squelettes_souple.html` refaite ; 1 test
nouveau). Avant → après :
- une واو isolée est retirée dans **4 087 paires** ; 37 n'ont plus de squelette (seule la واو était en commun) ;
- paires enrichies **5 353 → 3 627** (ajout de 1 mot 4 560 → 3 362 ; 2 mots 681 → 249 ; 3 mots 99 → 16 ; 4 ou plus
  13 → 0) ; parmi les paires sans mot ancré, 1 454 → 1 231 enrichies ;
- squelettes différents 7 850 → 7 147 ; cherchés dans le Coran 1 543 → 1 137 ; « dans le hasard » 6 → 5 (par exemple
  `▢ مَن … مَن ▢` : 31 textes, 30,5 au hasard) ; tous les textes des paires retrouvés (0 groupe en défaut) ;
- inchangés : `و مَا … إِلَّا ▢` 103 textes contre 2,2 ; `و مَا … مِن ▢` 85 contre 3,3 ;
- vos jugements par période (oui sur tranchées, enrichi / non enrichi) : M-31 8/9 et 50/53 ; M-47 9/10 et 43/43 ;
  M-48 bis 2/2 et 17/22 ; M-50 13/16 (14 incertains) et 20/21 ; M-63 25/27 et 20/21. Même lecture qu'avant.

**Questions de l'auteur** (2026-12-04) : « pour la paire 71, je n'ai pas compris : est-ce juste un problème d'écriture ?
Pour les formes (de contenu, logiques…), est-ce qu'elles seront intégrées dans la typologie ? Et que faire dans ce cas de
la règle des mots surveillés ? Pour la répétition (n° 11 et 30), je ne suis pas satisfait de la façon de traiter ce cas
(tu le traites avec une logique de comptage) ; je préfère le traiter dans une logique de type de structure ; qu'en
penses-tu ? Je le vois peut-être comme un x qui se répète dans une équation. » Et deux questions générales : les formes
de type logique ont-elles été traitées dans la rhétorique et la grammaire arabes, et quelle relation avec ce travail ?
Le projet devient très grand : comment faire ?

### M-69 — Réponses et propositions (2026-12-04, rien calculé)
1. **M-68 (3), paire 71 : pas un problème d'écriture**, une question de définition. La forme ne retient aujourd'hui que
   le تطابق (mots identiques) ; le تشابه (même racine, autre صيغة) est rangé dans le trou. La proposition fait entrer le
   تشابه dans la forme comme une place marquée par sa racine. Effet : 2:270 / 3:92 rejoindrait les paires qui ont la
   même structure avec la même racine à cette place ; les groupes par partie commune changeraient. Avis : le faire comme
   une **seconde lecture** de la forme, à côté de la première, puis la juger à l'aveugle.
2. **M-68 (4), formes et typologie ; mots surveillés.** Avis : une **colonne de la typologie** (« sorte de la partie
   commune » : sans racine seulement, à racine seulement, mêlée), pas un nouvel axe premier, jusqu'à un échantillon à
   l'aveugle. La règle des mots surveillés a deux rôles qu'on séparerait : (a) **à la porte**, elle reste (règle
   technique contre le bruit : une paire n'entre pas par des mots très fréquents seuls) ; (b) **dans la description de la
   forme**, elle serait remplacée par la seule notion du document, mot à racine ou sans racine (annotation). Le point 5
   de M-58 (un petit mot isolé ne compte qu'au bord) resterait pour la partie commune ; le squelette garde déjà tous les
   petits mots sauf la واو isolée.
3. **M-68 (5), la répétition comme structure.** Avis : d'accord. Écrire chaque texte avec des **variables** pour ce qui
   s'y répète : 64:1 `يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض` avec X = `مَا فِى` ; 6:12 `قُل لِمَن X ٱلسَّمَٰوَٰت و ٱلْأَرْض`.
   La relation entre les deux est alors une relation de structure (X une fois, devant les deux termes ; X répété devant
   chacun), comme a(b + c) et ab + ac, et non un « ajout de deux mots ». Pour 16:35 : `X Y … X Y` (X = `مِن دُونه`,
   Y = `مِن شَىْء`). À fixer avant le calcul : ce qui compte comme répétition (au moins un mot à racine dans la suite
   répétée, ou une suite de 2 mots ou plus ; jamais une واو seule ni un petit mot seul), la répétition dans un même
   texte (segment) seulement. Description de la forme, pas du sens.

**Décisions de l'auteur sur M-69** (2026-12-04) : « je suis d'accord pour ce qui concerne les cas comme la paire 71 » ;
« d'accord aussi pour intégrer les formes dans la typologie (mais ça va se compliquer encore !) » ; « pour le واو je suis
d'accord » ; « oui, prépare la page et ton tri des pages exploratoires ». Sur la répétition : « j'hésite un peu sur ce
qui compte pour le calcul : peut-être oui pour 2 mots, ou un mot à racine, mais aussi sur un mot isolé ? ».
- **M-68 (3) tranchée** : une seconde lecture de la forme, où un couple aligné de même racine (تشابه) compte comme une
  place marquée par sa racine ; la première lecture (mots identiques) reste. Protocole à écrire avant le calcul ; puis un
  jugement à l'aveugle.
- **M-68 (4) tranchée** : la sorte de la partie commune (mots sans racine seulement, mots à racine seulement, mêlée ;
  racine lue dans l'annotation) devient une colonne de la typologie, cachée par défaut dans les pages (règle des tableaux
  allégés). La règle des mots surveillés garde son rôle à la porte et ne sert plus à décrire la forme. Protocole à écrire
  avant le calcul.
- **M-68 (5) reste ouverte** : ce qui compte comme répétition. Proposition : un essai à trois variantes, décrit et
  comparé au hasard avant de choisir : (a) une suite d'au moins 2 mots ; (b) (a) plus un mot à racine seul ; (c) (b) plus
  un petit mot seul (sans la واو).
- Question de l'auteur : deux études au départ distinctes (les متشابهات ; la logique des racines et des صيغ) se
  chevauchent ici ; une discussion séparée pour les ponts, deux pages et deux moteurs ? Réponse : c'est la décision M-49
  (deux logiques, deux moteurs séparés sur une même base, une fiche commune) ; les ponts sont listés sur la page
  `etat.html`.

### M-70 — La page « état de l'étude » et le tri des pages exploratoires (2026-12-04, présentation, rien de recalculé)
Une page `etat.html`, refaite à chaque calcul et sans recalcul (`plan.ecrire`) : la méthode en une ligne ; la typologie
en un tableau (forme × composition, lu dans `typologie_souple.csv`) ; les chiffres clés ; les validations et ce qu'elles
ont décidé ; le registre court des décisions en vigueur (une ligne par décision) ; les questions ouvertes (lues dans
`A_TRANCHER.md`) ; les ponts avec l'étude des racines et des صيغ ; le tri des pages. Lien en tête de la navigation.
**Tri** (une page exploratoire entre dans le chemin de lecture ou va aux archives) : aux archives, les pages dont le
travail est repris ailleurs : `typologie_revue.html` (M-57, repris par M-58), `typologie_contenus.html` (M-60, repris par
les fiches M-64/M-65), `portes_elargies.html` (M-45, repris par l'échelle des portes M-46), `arbres_souple.html` et
`lecture_arbres_souple.html` (M-39, M-41, fondus dans M-49 et les prolongements des fiches M-65). En attente d'une
décision : `typologie_degrade.html` (M-59 (1)), `typologie_tableau.html` (étape 4), les pages « formule partagée » et
« partage faible » (fusion M-68 (1)), `squelettes_souple.html` (exploration, R2 de M-67). Les pages restent consultables ;
les résultats M-63 et M-67 entrent dans l'étage « Validations ».

### M-71 — L'essai de la répétition à trois variantes (M-68 (5)) : protocole (2026-12-05, fixé avant le calcul)
Accord de l'auteur (2026-12-05) : « Oui, lance l'essai ». Exploratoire : la typologie, la partie commune et le squelette
ne changent pas ; rien n'est choisi avant votre lecture. Segments souples ; formes telles qu'écrites (la واو collée à
part, D-02) ; textes distincts (`recensement`).
1. **Les répétitions d'un texte.** Dans chaque texte, une **unité** est un mot ou une suite de mots qui y apparaît au
   moins deux fois, sans chevauchement. Lecture des plus longues d'abord : on prend la plus longue suite répétée, on
   marque ses places, puis on cherche les suivantes dans les places restantes (une suite plus courte prise dans une plus
   longue n'est pas une unité de plus). Trois variantes, emboîtées :
   - **(a)** une suite d'au moins 2 mots ;
   - **(b)** (a), plus un mot seul **à racine** (racine lue dans l'annotation : `ٱللَّه`, `كَان`, `قَال` en ont une) ;
   - **(c)** (b), plus un mot seul **sans racine** (`مَا`, `مِن`, `لَا`…), **jamais la واو seule**.
   Les suites sont toujours cherchées avant les mots seuls.
2. **L'écriture à variables d'une paire** (les 29 443 paires de la typologie). Les unités répétées dans l'un ou l'autre
   texte reçoivent une lettre (X, Y, Z…), la même dans les deux textes ; chaque texte est réécrit avec ces lettres (dans
   l'autre texte, l'unité est cherchée de gauche à droite, sans chevauchement). Pour chaque unité, la **relation** entre
   les deux textes, d'après ses nombres d'apparitions (n dans A, m dans B) :
   - **même structure** : répétée des deux côtés, autant de fois ;
   - **une fois / répétée** : une fois d'un côté, deux fois ou plus de l'autre (votre a(b + c) / ab + ac : 6:12 / 64:1) ;
   - **répétée des deux côtés, pas autant** ;
   - **répétée d'un côté, absente de l'autre**.
   Une paire est « même structure » quand toutes ses unités le sont.
3. **Contrôle au hasard, interne au Coran** (20 tirages, graine 20261205), pour le nombre de textes qui ont au moins une
   unité, par variante, et pour les unités les plus fréquentes :
   - **H1** : les mots mélangés à l'intérieur de chaque texte (mêmes mots, même longueur) ; il ne touche que l'ordre,
     donc surtout les suites (a) ;
   - **H2** : les mots de tout le Coran mélangés entre les textes (chaque texte garde sa longueur) ; il dit si un mot
     revient dans un même texte plus souvent que par le seul jeu des fréquences.
   Marque « dans le hasard » quand l'observé ne dépasse pas le plus haut des 20 tirages. Une marque, pas un filtre. Les
   comptes de paires (point 2) sont une description : aucun n'est présenté comme significatif.
4. **Vos jugements** : les paires déjà jugées (M-31, M-47, M-48 bis, M-50, M-63, M-67) qui ont une unité, par variante et
   par relation, avec vos réponses ; n° 11 (6:12 / 64:1) et n° 30 (16:35 / 17:56) de M-67 montrés en premier. Description.
5. **Sorties** : `etude/variables.py` (`python -m etude.variables`), page `variables_souple.html` (graphiques :
   textes avec une unité, observé et hasard, par variante ; les paires par relation et par variante ; les unités les plus
   fréquentes contre le hasard ; vos jugements), tables `variables_unites_souple.csv`, `variables_paires_souple.csv`,
   `variables.json` (le nom « répétitions » est déjà pris par la page des textes répétés tels quels). Rien n'entre dans les autres pages.
6. **Ce qui servira à choisir** (à vous) : pour chaque variante, combien de textes et de paires sont touchés, ce qui
   dépasse le hasard, et si les cas que vous avez cités (n° 11, 30) sont vus. Aucune règle de choix fixée d'avance : la
   question M-68 (5) reste ouverte jusqu'à votre décision.

**Résultats M-71** (2026-12-05 ; `python -m etude.variables`, 76 s ; page `variables_souple.html`, étage « Les suites
fixes », quatre graphiques ; tables `variables_unites_souple.csv`, `variables_paires_souple.csv`, `variables.json` ;
6 tests nouveaux). 9 567 textes distincts, 29 443 paires.
- **Textes qui ont au moins une unité** (observé ; H1 moyenne, max ; H2 moyenne, max) :
  (a) **340** ; 107,5, 119 ; 63,0, 75 : au-dessus des deux contrôles, trois fois le hasard ;
  (b) **751** ; 657,7, 666 ; 403,9, 438 : au-dessus des deux ;
  (c) **1 570** ; 1 581,2, 1 584 ; 1 182,2, 1 229 : au-dessus de H2, dans le hasard pour H1.
- **Unités différentes** : (a) 210, (b) 477, (c) 573 ; au-dessus du hasard : 153, 344, 385. Les suites qui reviennent le
  plus : `و لَا` (62 textes ; 4,4 en H1, 1,4 en H2), `و مَا` (27 ; 3,2 ; 1,1), `مَا فِى` (20 ; 0,3 ; 0,05), `مَن يَشَاء` (6),
  `أَنّ ٱللَّه` (5). Les mots seuls les plus répétés sont des mots sans racine (`مِن` 296 textes, `مَا` 136, `لَا` 131), tous
  dans le hasard H2. **`ٱللَّه` revient dans 129 textes, contre 228 au hasard H2** : moins qu'au hasard, comme `ٱلَّذِين`
  (44 contre 54), `قَال`, `ٱلْأَرْض`, `إِنّ`.
- **Paires** (rangées par leur relation la plus marquée ; sans unité : (a) 24 142, (b) 21 011, (c) 15 377) :
  « une fois / répétée » (a) 1 840, (b) 3 562, (c) 8 076 ; « absente de l'autre » 3 150, 4 482, 5 074 ; « même
  structure » 264, 344, 775 ; « pas autant » 47, 44, 141. Motifs les plus fréquents en (a) : `— / X X` (1 205),
  `X X / —` (1 136), `X X / X` (663), `X / X X` (631), `X X / X X` (258).
- **n° 11 de M-67** (6:12 / 64:1) : vue dès (a), « une fois / répétée », `قُل لِمَن X ٱلسَّمَٰوَٰت و ٱلْأَرْض` /
  `يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض`, X = `مَا فِى`. **n° 30** (16:35 / 17:56) : vue dès (a), mais pas comme
  vous l'aviez lue : la plus longue suite répétée de 16:35 est `مِن دُونه مِن شَىْء` (4 mots, X), absente telle quelle de
  17:56 ; le `مِن دُونه` que les deux textes partagent n'est donc pas une variable ; la relation « une fois / répétée »
  vient de Y = `و لَا`. C'est l'effet de la règle « les plus longues d'abord » fixée au protocole.
- **Vos jugements** (445 réponses retrouvées ; oui / non / incertain) : en (c), paires sans unité 235 / 14 / 49 ; « une
  fois / répétée » 48 / 15 / 16 ; « absente de l'autre » 26 / 10 / 8 ; « même structure » 13 / 1 / 6. En (a) : sans
  unité 290 / 30 / 70 ; « une fois / répétée » 16 / 5 / 3 ; « absente » 15 / 5 / 5 ; « même structure » 4 / 0 / 1.
  Description : les échantillons n'ont pas été tirés pour cette question.
- **Écarts au protocole**, dits ici : (1) une marque de plus, « moins qu'au hasard » (l'observé sous le plus bas des
  tirages) ; (2) pour un mot seul, H1 n'est pas un contrôle (il garde les mots de chaque texte : il ne change pas le
  nombre de répétitions d'un mot ; il l'augmente même, les suites cassées rendant leurs mots aux mots seuls) ; « au-dessus
  du hasard » se lit donc sur H1 et H2 pour une suite, sur H2 seul pour un mot seul.
- **Incertain** : la règle « les plus longues d'abord » se lit texte par texte ; elle cache une partie répétée partagée
  avec l'autre texte quand une suite plus longue l'englobe (n° 30). Une lecture par paire (prendre d'abord la plus longue
  suite répétée qui est aussi dans l'autre texte) la verrait : question M-71 (2). Les petits mots seuls (c) touchent
  beaucoup de paires (8 076 « une fois / répétée ») mais restent dans le hasard H1 pour le compte des textes.

### M-72 — Questions sur l'essai de la répétition (2026-12-05, rien calculé)
1. **Quelle variante ?** Proposition : **(b)**, suites de 2 mots ou plus et mot seul à racine. Elle dépasse les deux
   contrôles (751 textes contre 666 au plus haut de H1 et 438 de H2) ; (a) aussi, mais laisse de côté un mot à racine
   répété (`رَبّ`, `ٱلنَّاس`, `ٱلَّيْل`, `ٱلنَّهَار`) ; (c) ajoute les petits mots seuls, dans le hasard H1 au compte des
   textes, et `مِن`, `مَا`, `لَا` seuls dans le hasard H2. Défaut : rien n'est choisi ; la page reste un essai.
2. **Une lecture par paire** pour les variables (n° 30) : chercher d'abord, dans chaque texte, les suites répétées qui
   sont aussi dans l'autre texte, puis les autres. Défaut : texte par texte, comme au protocole.

**Décision de l'auteur sur M-72** (2026-12-05) : « on laisse cette question pour après ». M-72 (1) et (2) sont
reportées ; la page `variables_souple.html` reste un essai.

### M-73 — Ranger l'étude par niveaux : description, analyse (2026-12-05, question, rien changé)
Question de l'auteur : « concernant le problème de la quantité des données et des entrées, est-ce qu'il serait
intéressant de réorganiser la page générale et le travail à travers le critère de distinction description / analyse ?
Par exemple, les paires et les familles font partie de la description ; les règles, les réseaux, les groupes… font
partie de l'analyse. Est-ce qu'il serait intéressant de mettre deux niveaux ou plus ? »
Proposition de Claude Code (à trancher) :
- **Critère** : la **description** se lit sur une paire ou un texte, avec les seules notions du document (forme,
  racine) : ce qui est commun, ce qui change, où. L'**analyse** met beaucoup de paires ensemble pour en tirer une
  régularité (règle, réseau, classe, ensemble des صيغ) et doit passer le hasard. Le **contrôle** (hasard, validations à
  l'aveugle) traverse les deux.
- **Niveau 1, description** : les paires (porte, couverture, vues), la typologie (forme, composition, natures), les
  suites fixes (parties communes, formules, أجزاء, répétitions, squelettes, variables), les familles (qui est relié à
  qui), les mots qui changent dans les trous, les ensembles des صيغ de chaque racine.
- **Niveau 2, analyse** : matrices et cadres des familles, réseau, règles, catalogue, classes, cases, surgénération.
- **Contrôle** : validations, et la marque du hasard sur chaque page.
- Les deux moteurs (M-49) croisent les deux niveaux : l'ensemble des صيغ d'une racine est une description, les cases
  (une case d'un cadre lue par ces ensembles) sont une analyse.
- Effet sur le travail : la description d'abord, l'analyse ensuite ; les questions ouvertes portent presque toutes sur la
  description (M-59, M-60 (3), M-65 (1), M-68 (3)(4), M-72) ; l'analyse se refait une fois la description arrêtée
  (étapes 5 et 6 de A_TRANCHER).
- À préciser : « les groupes » de la question (la page « Familles » s'appelle `groupes_souple.html` ; les groupes par
  partie commune de M-64 sont dans la typologie).

### M-74 — Une seule page pour la typologie (2026-12-12, présentation, rien de recalculé)
Demande de l'auteur : « dans l'entrée paires il y a "typologie", "tableau général" et "typologie en exemples" ; je me
perds dans tout ça ; peux-tu fusionner les 3 entrées en une seule, bien détaillée et très claire ? »
Protocole (fixé avant d'écrire) :
- Une page `typologie_souple.html` (et `typologie_aya.html`), lue dans `tables/typologie_*.csv` : aucun chiffre nouveau,
  seulement ceux des trois pages.
- Ordre : (1) lire une paire en trois questions (forme, composition, trous et natures), avec un exemple ; (2) le tableau
  général forme × composition, chaque case menant à sa fiche ; (3) les sept formes, chacune avec ses compositions
  (nombre, trous et natures les plus fréquents, vos « oui », deux paires tirées au hasard, graine 20261201) ; (4) la
  composition ; (5) les trous ; (6) les natures, chacune avec un exemple ; (7) la partie commune et les groupes (M-64) ;
  (8) ce qui attend votre décision (les vues comme zones du tableau, M-59) ; (9) les mesures annexes (quantité, ancien
  classement), repliées ; (10) les limites connues.
- Vos « oui » par case : les mêmes réponses que l'ancien tableau (M-31, M-47, M-48 bis, M-50), pour ne rien changer aux
  chiffres ; les avis déjà réglés (M-37, fait en M-61) sont retirés.
- `typologie_tableau.html` et `typologie_exemples.html` vont aux archives (« repris par `typologie_souple.html` ») ; la
  navigation n'a plus qu'une entrée « Typologie ».

**Fait M-74** (2026-12-12 ; `python -m etude.pages_typologie` ; aussi refaite par le calcul entier et par
`python -m etude.tableau` ; 2 tests nouveaux). Une seule entrée « Typologie » dans l'étage « Les paires ». La page a un
sommaire et dix sections ; chaque case du tableau général ouvre sa fiche (nombre de paires, part au-dessus de la moitié,
trous et natures les plus fréquents, vos « oui », deux paires tirées au hasard) ; les exemples des trous et des natures
sont repliés (un clic pour les ouvrir). Aucun chiffre ne change : 29 443 paires, les mêmes cases et les mêmes « oui » que
l'ancien tableau. `typologie_tableau.html` et `typologie_exemples.html` sont aux archives ; l'avis sur M-37 (fait en
M-61) n'est pas repris.

### M-75 — La répétition dans la typologie ? Groupes et familles (2026-12-12, questions, rien changé)
Questions de l'auteur : « 1. J'ai l'impression que "la répétition comme structure" fait partie de "la typologie" ; si
c'est le cas, est-ce qu'on peut les fusionner ? 2. J'ai un problème entre les "groupes" et les "familles" : un groupe peut
faire partie d'une famille, et peut-être une famille peut être un groupe ! J'ai du mal. Est-ce qu'il ne serait pas plus
intéressant de les séparer, la famille conduisant à un type d'analyse, et les groupes aussi ? »
Constats (lus dans `typologie_souple.csv` et `noyaux_souple.csv`, rien de recalculé) :
- Le mot « groupe » a deux sens dans l'étude : (a) au lot 2, la partie de proche en proche des paires « variation »,
  découpée en noyaux (colonne `groupe` de `noyaux_*.csv`, page `groupes_souple.html` intitulée « Familles ») ; (b) en
  M-64, les paires de même forme et de même partie commune (colonne `groupe` de `typologie_*.csv`, fiches
  `parties_*.csv`).
- Une famille réunit des **textes** (un même texte qui varie, de proche en proche) ; un groupe M-64 réunit des **paires**
  (la même partie fixe, à la même place, dans des textes qui peuvent être différents). Aucun ne contient l'autre : sur
  les 2 868 groupes M-64 d'au moins 2 paires, 939 sont dans une seule famille, 1 027 touchent une famille et des textes
  hors famille, 693 traversent plusieurs familles, 209 ne touchent aucune famille ; sur les 735 familles, 522 n'ont leurs
  paires que dans un groupe, 213 en ont plusieurs (54 en ont 5 ou plus).
Propositions (à trancher) :
1. **La répétition** décrit une paire, comme la typologie, mais pose une autre question (ce qui se répète dans chaque
   texte, puis comment les deux textes se répondent). Elle deviendrait la **quatrième question** de la page de la
   typologie et une colonne de sa table, **après** M-72 (le choix de la variante et la lecture par paire) ; la page
   d'essai irait alors aux archives. Défaut : la page d'essai reste à part.
2. **Séparer familles et groupes**, deux chemins : la **famille** (textes d'un même texte qui varie) mène à la matrice,
   au gabarit, au cadre, puis aux règles (ce qui varie dans un même texte) ; la **partie commune** (le groupe M-64) mène
   à sa fiche, à ses cases et aux ensembles des صيغ (ce qui remplit les places autour d'une partie fixe). Le mot
   « groupe » disparaît des pages : on dit « famille » (lot 2) et « partie commune » (M-64) ; la page
   `groupes_souple.html` devient `familles_souple.html`. Défaut : les noms actuels.

**Décision de l'auteur sur M-75 (2)** (2026-12-12) : « oui, sépare-les ». Et trois questions : « quand tu les sépares,
comment les parties communes seront-elles classées ? Je pense que la typologie peut devenir un type d'analyse des
familles (par exemple le passage d'une forme x … y à un autre type de forme). Autre chose : dans les entrées il y a
"formules" et "formule partagée" : est-ce la même chose ? »

### M-76 — Familles et parties communes séparées (2026-12-12, présentation et noms, rien de recalculé)
Protocole (fixé avant d'écrire) :
1. **Les mots.** « Famille » : les textes reliés de proche en proche par les paires « variation » (lot 2 ; ce que le
   code et les tables appellent `groupe` dans `noyaux_*.csv`). « Partie commune » : les paires de même forme et de même
   partie commune (M-64 ; colonne `groupe` de `typologie_*.csv`, fiches `parties_*`). Le mot « groupe » disparaît des
   pages pour ces deux objets ; les noms de colonnes des tables restent (traçabilité, aucun programme cassé) ; les
   numéros (`G12`, `S06630`) restent. Les « groupes » des validations (G1 à G5 d'un échantillon) ne sont pas touchés ;
   les cinq « groupes » de natures deviennent cinq « catégories ».
2. **Les pages.** `groupes_*.html` devient `familles_*.html` (« Familles et noyaux ») ; l'ancien nom renvoie vers le
   nouveau. Pages refaites sans le calcul entier : familles, cadres des familles et réseau (`python -m
   etude.calcul_familles` : recensement, porte, familles, réseau, mêmes fonctions et mêmes paramètres que le calcul
   principal), parties communes (`python -m etude.calcul_parties`), typologie (`python -m etude.pages_typologie`). On
   vérifie que les chiffres sont les mêmes qu'avant (nombre de familles, de noyaux, de cadres ; nombre de parties
   communes).
3. **Deux chemins dans la navigation** : la famille (un même texte qui varie) → matrice, gabarit, cadre → règles ; la
   partie commune (une partie fixe partagée) → sa fiche → ses cases → les ensembles des صيغ. Chaque étage le dit en une
   phrase.

**Fait M-76** (2026-12-12). Pages `familles_souple.html` et `familles_aya.html` (« Familles et noyaux » ; l'ancien nom
renvoie vers le nouveau), cadres des familles et réseau refaits par `python -m etude.calcul_familles` (547 s) : **aucun
écart** avec le dernier calcul entier (familles, noyaux, cadres, flèches, carrés). Parties communes refaites par
`python -m etude.calcul_parties` (158 s) : tables `parties_*.csv` et `parties.json` identiques octet pour octet. Le mot
« groupe » ne désigne plus, dans les pages, ni une famille ni une partie commune ; la page des parties communes dit
comment elles sont rangées et leur chemin ; l'étage « Familles et réseau » commence par les familles. Restent : la page
« Tous les chiffres » (`chiffres.html`, archives) garde l'ancien mot jusqu'au prochain calcul entier ; les noms de
colonnes des tables (`groupe`) ne changent pas. 2 tests nouveaux.

**Réponses aux trois questions** (rien calculé) :
1. **Comment les parties communes sont rangées** : par leur forme (où elles sont dans les textes : début commun, fin
   commune, milieu, cadre, chaîne, croisée), puis par leurs prolongements (de la plus courte à la plus longue, l'arbre de
   M-60), et par leur nombre de textes ; plus tard par leur sorte de mots (M-68 (4), protocole à écrire).
2. **La typologie comme analyse des familles** : une famille relie des textes par des paires ; chaque paire a sa forme.
   Lire, dans chaque famille, les formes de ses paires et leurs enchaînements (A et B ont un début commun, B et C un
   cadre…) serait une analyse au sens de M-73 : la typologie décrit une paire, son usage dans les familles analyse.
   Question M-76 (1).
3. **« Formules » et « Formule partagée » ne sont pas la même chose.** « Formules » (`formules_souple.html`, étage « Les
   suites fixes », M-48) : l'inventaire des **suites de mots** qui reviennent (3 mots ou plus, ou 2 dont un non surveillé),
   une fiche par formule. « Formule partagée » (`vue_formule_partagee_souple.html`, étage « Les paires », M-48 bis) : une
   **vue de paires** dont les deux textes partagent un bloc d'au moins 3 mots. Cette vue et « Partage faible » sont déjà
   fondues dans « Partage » par votre décision M-68 (1), appliquée à l'étape 4 ; d'ici là, les deux sous-entrées peuvent
   quitter la navigation (question M-76 (2)).

### M-77 — Vos décisions sur les douze questions (2026-12-12)
Réponse de l'auteur : « oui pour 1 - 3 - 4 - 5 - 6 - 11 - 10 ; pour la question 2 : qu'est-ce qui se passe quand un
segment ou une paire de la vue 1 croise une partie commune ? Pour la 8 : j'opte pour la (c). Je n'ai pas compris la
question 9. Pour la question 7, déjà je n'aime pas la façon d'écrire les fiches ; je suis d'accord pour (c), mais dans
l'ensemble je ne suis pas très satisfait de ces fiches : fais un effort pour les améliorer. Je suis d'accord pour 12 (on
laisse après). »
- **M-59 (1) tranchée** : les quatre vues restent pour ranger (1 variation, 2 partie partagée, 3 morceaux, 4 à
  vérifier), la moitié comme frontière de la vue 1 ; chaque paire reçoit sa place sur la carte du dégradé. Appliqué à
  l'étape 4.
- **M-59 (3) tranchée** : la zone incertaine reste dans la vue 1 (c'était déjà le cas).
- **M-60 (3) fermée** : pas de marque « partie sans mot ancré » ; la colonne « sorte de la partie commune » (M-68 (4))
  la remplace.
- **M-76 (2) tranchée** : « Formule partagée » et « Partage faible » quittent la navigation (les pages restent, reliées
  depuis « Partage »).
- **M-59 (5) tranchée** : les noms des formes restent, sauf « un جزء commun au milieu », qui devient **« le milieu
  commun »**.
- **M-73 tranchée** : l'étude se range en deux niveaux, la description puis l'analyse ; le contrôle (hasard,
  validations) traverse les deux.
- **M-75 (1) tranchée** : la répétition deviendra la quatrième question de la typologie, une fois M-72 réglée.
- **M-72 (1) tranchée** : la variante **(c)** (suites de 2 mots ou plus, mot seul à racine, petit mot seul sauf la واو).
  Noté : en (c), le compte des textes ne dépasse pas le contrôle H1 (1 570 contre 1 584 au plus haut) ; les petits mots
  seuls restent marqués « dans le hasard » sur la page (une marque, pas un filtre).
- **M-76 (1) acceptée, reportée** : la typologie comme analyse des familles, après la stabilisation des familles.
- En attente : M-59 (2) (question de l'auteur, réponse ci-dessous) ; M-72 (2) (à réexpliquer) ; M-65 (1) (les fiches à
  refaire : prototype d'abord).

**Réponse à la question de l'auteur sur M-59 (2)** (lue dans `typologie_souple.csv` et `noyaux_souple.csv`, rien de
recalculé) : une paire de la vue 1 appartient aux deux chemins à la fois, sans conflit. Ses deux textes sont dans une
famille (la paire sert à les relier) ; la paire elle-même est rangée sous sa partie commune (avec les autres paires qui
ont la même partie à la même place). Sur 13 082 paires dont les deux textes sont dans la même famille, 7 586 ont une
partie commune qui ne sort pas de cette famille ; 5 496 partagent leur partie commune avec des paires hors de la
famille (autre famille, ou textes hors famille). Exemple : la partie `و مَا … مِن دُون ٱللَّه` (début commun) réunit
5 paires, dont 3 dans une même famille (2:107 / 10:66, 2:107 / 42:46, 10:66 / 42:46) et 2 hors de toute famille
(avec 10:37).

### M-78 — Des fiches de parties communes plus claires : protocole de l'essai (2026-12-12, présentation)
Demande de l'auteur (M-65 (1)) : « je n'aime pas la façon d'écrire les fiches ; d'accord pour (c) ; dans l'ensemble je ne
suis pas très satisfait de ces fiches : fais un effort pour les améliorer ». Constat de Claude Code sur la fiche
actuelle : elle ne montre pas les textes ; elle parle par numéros (`S00936`) ; la lecture des cases est en jargon
(« genre », « dispersée », « pas assez ») ; tout est sur une ligne serrée.
Protocole (fixé avant d'écrire ; présentation seulement, aucun chiffre nouveau) :
1. **En tête** : la partie commune en grand, sa forme en mots (« le cadre », « la clôture change »…), et une phrase :
   dans combien de textes, réunis par combien de paires ; combien de textes elle finit.
2. **Les textes** : chaque texte sur une ligne, aligné sur la partie commune (avant · partie · trou · partie · après),
   la partie fixe en couleur, ce qui change en clair, la référence au bout ; les 15 premiers visibles, les autres
   repliés.
3. **Ce qui change** : pour chaque case (avant, après, entre deux morceaux), ses remplissages avec leur nombre, et une
   phrase sans jargon (combien de remplissages différents ; combien de racines ; part des couples de même racine).
4. **Elle se prolonge** : la partie plus courte et les parties plus longues, écrites en arabe (pas en numéros), cliquables.
5. **Ses familles** (M-65 (1) (c)) : dans combien de familles sont ses textes, combien n'en ont aucune ; lien vers la
   famille.
6. En petit, à la fin : le numéro, la composition, la formule de l'inventaire.
Essai : une page `fiches_essai.html` avec la fiche de 6 parties communes (segments souples) : `و مَا … مِن دُون ٱللَّه`
(l'exemple ci-dessus) et, pour chaque forme (cadre, chaîne, début commun, fin commune, milieu), la partie la plus portée
parmi celles qui ont de 5 à 25 textes ; à côté, le lien vers l'ancienne fiche. Toutes les fiches ne seront refaites
qu'après votre avis.

**Fait (M-77, M-78)** (2026-12-12 ; présentation seulement, rien de recalculé) :
- **M-73** : l'accueil et la navigation se rangent en deux niveaux. *Décrire* : les paires (typologie d'abord, vues,
  mots qui changent, dégradé, porte, couverture), les parties communes (fiches, formules, أجزاء, squelettes,
  répétition, répétitions), les familles, les ensembles des صيغ. *Analyser* : le chemin des familles (cadres des
  familles, réseau, règles, catalogue, classes, cadres courts, surgénération), le chemin des parties communes (cases).
  *Contrôle* : les validations. Puis les archives. Les pages ne changent pas d'adresse.
- **M-76 (2)** : « Formule partagée » et « Partage faible » ne sont plus dans la navigation ; la page « Partage » y
  mène toujours.
- **M-59 (5)** : « le milieu commun » dans la typologie et les fiches des parties communes (pages refaites ; tables
  identiques).
- **M-78, essai** : `python -m etude.fiches_parties` (60 s) écrit `fiches_essai.html`, six fiches (segments
  souples) : `و مَا … مِن دُون ٱللَّه` (S00936), et la partie la plus portée de 5 à 25 textes pour chaque forme :
  `و مَا … ٱللَّه` (cadre, 17 textes), `و … فِى ٱلسَّمَٰوَٰت و … ٱلْأَرْض` (chaîne), `إِنّ فِى ذَٰلِك` (début commun, 25
  textes), `إِن كُنتُم صَٰدِقِين` (fin commune, 22 textes), `جَنَّٰت تَجْرِى مِن تَحْتهَا ٱلْأَنْهَٰر` (milieu). Écart
  au protocole : dans « avant la partie », un long remplissage garde les 8 mots les plus proches de la partie (et non
  les 8 premiers). Question M-78 dans `A_TRANCHER.md`.
- `A_TRANCHER.md` ne garde que trois questions : M-59 (2) (avec la réponse à votre question), M-72 (2) (réexpliquée
  avec votre n° 30), M-78.

**Décisions de l'auteur** (2026-12-12) : « oui pour 2 et 9 ».
- **M-59 (2) tranchée** : les familles de proche en proche se construisent sur la vue 1 seulement ; les autres paires
  ont leur chemin, les parties communes. Appliqué à l'étape 4, avec les vues.
- **M-72 (2) tranchée** : les variables se cherchent par paire.

### M-79 — La répétition lue par paire (M-72 (2)) : protocole (2026-12-12, fixé avant le calcul)
1. Pour chaque paire, variante (c) (M-72 (1)) : **premier temps**, les unités qui se répètent dans un texte (au moins
   deux fois) **et** se trouvent dans l'autre (au moins une fois), les plus longues d'abord, à longueur égale la plus
   fréquente dans les deux textes puis la première dans le texte A ; chaque unité prend ses places dans les deux textes.
   **Second temps** : dans les places restantes, les unités qui ne se répètent que dans un texte, comme en M-71.
2. Le reste ne change pas : lettres X, Y… dans l'ordre d'apparition, relations (même structure ; une fois / répétée ;
   pas autant ; absente de l'autre), contrôles au hasard des textes (ils portent sur les textes seuls, pas sur les
   paires : inchangés).
3. On compare avec la lecture texte par texte : paires par relation, motifs, n° 11 et n° 30 de M-67, vos jugements par
   relation. La page `variables_souple.html` montre la lecture par paire ; la table garde les deux lectures.

**Résultats M-79** (2026-12-13 ; `python -m etude.variables` ; page `variables_souple.html`, nouvelle section « La
lecture par paire » avec un graphique ; la table `variables_paires_souple.csv` garde les deux lectures, colonnes `_c`
(par paire) et `_c_texte` ; 2 tests nouveaux). Variante (c), 29 443 paires :
- **par paire / texte par texte** : « une fois / répétée » **9 000** / 8 094 ; « absente de l'autre » 4 083 / 5 056 ;
  « pas autant » 207 / 141 ; « même structure » 776 / 775 ; sans unité 15 377 dans les deux. La lecture par paire change
  l'écriture de 2 131 paires et la relation de 1 011 : surtout des unités « absentes de l'autre » qui deviennent « une
  fois / répétée », comme votre n° 30.
- **n° 30** (16:35 / 17:56) : `… X Y نَحْن Z ءَابَاؤنَا Z حَرَّمْنَا X Y` / `قُل ٱدْعُوا ٱلَّذِين زَعَمْتُم X فَلَا يَمْلِكُون …
  Z تَحْوِيلا`, X = `مِن دُونه`, Y = `مِن شَىْء`, Z = `و لَا` : X une fois d'un côté, répétée de l'autre. **n° 11** ne
  change pas.
- **Vos jugements** (par paire ; oui / non / incertain) : « une fois / répétée » 53 / 19 / 19 ; « absente de l'autre »
  21 / 6 / 4 ; « même structure » 13 / 1 / 7 ; sans unité 235 / 14 / 49. Description.
- **Écart et correction** : à longueur égale, l'ordre de placement des unités dépendait de l'ordre d'un ensemble Python,
  qui change d'un lancement à l'autre ; corrigé (ordre d'apparition dans les textes), vérifié par deux lancements aux
  graines de hachage différentes : résultats identiques. Effet sur les chiffres de M-71 (texte par texte, (c)) : « une
  fois / répétée » 8 076 → 8 094, « absente de l'autre » 5 074 → 5 056 ; les comptes de textes et le hasard ne changent
  pas.
- Suite : la répétition devient la quatrième question de la typologie (M-75 (1)), avec la variante (c) lue par paire ;
  protocole à écrire.

### M-80 — La fiche en tableau coloré (2026-12-13, présentation)
Remarques de l'auteur sur M-78 : « je n'ai pas vu la différence ! peut-être que je travaille sur l'ancienne page !
Est-ce que ça peut prendre la forme de tableaux avec des couleurs (comme ce que tu as fait dans les matrices : c'est
facile à lire) ? Aussi, je n'ai pas compris la différence entre "prolongements et morceaux" d'un côté et les fiches. »
Constat : la page d'essai `fiches_essai.html` n'était dans aucune entrée de la navigation.
Protocole (fixé avant d'écrire ; présentation, aucun chiffre nouveau) :
1. Chaque fiche devient un **tableau** comme les matrices des familles : une ligne par texte, de droite à gauche les
   colonnes « avant », chaque morceau de la partie, chaque trou, « après », puis la référence. Les colonnes de la partie
   sont sur fond fixe ; dans les colonnes qui changent, **un même remplissage a la même couleur** (les six remplissages
   les plus fréquents de la colonne qui reviennent au moins deux fois ; les autres sans couleur ; une case vide « Ø » en
   gris). Avant et après, la couleur suit le seul mot voisin de la partie (celui que lit la case, M-65 (1) (a)) ; le
   texte autour reste lisible. Les lignes sont triées pour que les mêmes couleurs se suivent.
2. « Ce qui change » reprend les mêmes couleurs dans la liste des remplissages.
3. La page d'essai entre dans l'étage « Les parties communes » (« Fiches (essai) »).

**Fait M-80** (2026-12-13 ; `python -m etude.fiches_parties`, 60 s ; 1 test nouveau). Les six fiches de
`fiches_essai.html` sont des tableaux colorés : une ligne par texte, de droite à gauche avant · partie · trou · partie ·
après · référence ; un même remplissage a la même couleur (six couleurs au plus par colonne, pour ce qui revient au
moins deux fois) ; avant et après, la couleur suit le mot voisin, en gras ; les lignes de même couleur se suivent ; une
colonne vide dans tous les textes est retirée (par exemple « avant » pour un début commun). Les mêmes couleurs dans
« ce qui change ». La page explique en tête la différence entre une fiche, ses prolongements et ses morceaux. Entrée
« Fiches (essai) » dans l'étage « Les parties communes ». Exemples (formes lues dans la page) : pour `إِنّ فِى ذَٰلِك`,
quatre couleurs après la partie (`لَـَٔايَة` 10, `لَـَٔايَٰت` 10, `لَعِبْرَة` 2, `لَذِكْرَى` 2) et un mot qui ne revient
pas ; pour `إِن كُنتُم صَٰدِقِين`, trois couleurs avant la partie (`ٱللَّه` 3, `ٱلْمَوْت` 3, `بِـَٔابَائنَا` 2), les autres
mots ne reviennent pas.

### M-81 — Toutes les fiches en tableaux colorés (2026-12-13, présentation)
Décision de l'auteur sur M-78 (après lecture de l'essai) : « oui, refais toutes les fiches ainsi ».
Protocole (présentation, aucun chiffre nouveau) : dans `parties_souple.html` et `parties_aya.html`, chaque fiche de 3
textes ou plus prend la forme de M-80 (tableau coloré, ce qui change, prolongements, familles), repliée sous une ligne
de titre (la partie, sa forme, ses textes et paires) ; la recherche par mot, le filtre par forme et par nombre de textes
restent. Les parties de deux textes restent des lignes de tableau (souples), ou seulement dans la table (versets), pour
la taille des pages. Un prolongement est un lien quand sa fiche est sur la page, sinon il est écrit en arabe. Les
familles se lisent dans `noyaux_*.csv` du même découpage. Tables inchangées : on le vérifie octet pour octet.

**Fait M-81** (2026-12-13 ; `python -m etude.calcul_parties`, 158 s ; 1 test nouveau). Toutes les fiches de 3 textes ou
plus sont des tableaux colorés : 2 868 fiches en segments souples, 4 233 en versets ; tables `parties_*.csv`
identiques octet pour octet. Pour la taille des pages : avant et après la partie, le mot voisin et 3 mots autour ;
sous le tableau, seuls les remplissages colorés sont repris (les autres se lisent dans le tableau) ; couleurs par
classes courtes. Pages : `parties_souple.html` 12,1 Mo (8,2 avant), `parties_aya.html` 14,6 Mo (7,9 avant) ; chargées
en 3,8 s et 2,2 s dans le navigateur de l'étude. La page d'essai `fiches_essai.html` va aux archives.

### M-82 — Fiches rangées de proche en proche ; prolongements et morceaux réécrits (2026-12-13, présentation)
Demande de l'auteur sur M-81 : « est-ce qu'il est possible de les classer de proche en proche (par exemple, dans la
fiche de إن في ذلك il y a يسمعون deux fois dans la suite du segment, et d'autres dans la case « après », qui peuvent
être regroupés) ? Cela peut faciliter la lecture et créer un peu plus d'ordre. Est-ce que tu peux réécrire les
"prolongements et morceaux" d'une façon plus claire et plus présentable ? »
Constat : dans M-81, les lignes de même couleur se suivent (le mot voisin), mais à l'intérieur d'une couleur elles sont
rangées par référence ; les mots suivants ne comptent pas.
Protocole (fixé avant d'écrire ; présentation, aucun chiffre nouveau, tables inchangées octet pour octet) :
1. **Rangement de proche en proche.** Les lignes d'une fiche sont rangées mot par mot en partant de la partie : d'abord
   le mot voisin, puis le mot suivant, puis le suivant… (après la partie, on lit vers la fin du texte ; avant, vers le
   début ; un trou se lit depuis son début). Deux textes qui ont les mêmes premiers mots se suivent donc ; un texte qui
   s'arrête vient avant ceux qui continuent. À chaque place, les mots sont pris dans un seul ordre pour toute la
   colonne (le plus fréquent à cette place d'abord, puis l'ordre des lettres) : sous `لَـَٔايَة` et sous `لَـَٔايَٰت`,
   les mêmes suites (par exemple `لِقَوْم يَسْمَعُون`) viennent dans le même ordre, et se lisent en parallèle. Ordre des
   colonnes : les trous, puis après, puis avant ; à égalité, la première référence.
2. **Un mot par case.** Avant et après, le texte est coupé en mots alignés sur la partie (le mot voisin contre la
   partie, puis le 2ᵉ, le 3ᵉ, le 4ᵉ ; au-delà, « … ») : un même mot à la même place a la même couleur dans sa colonne.
   Le mot voisin garde les couleurs fortes (c'est lui que lit la case, M-65 (1) (a)) ; les mots plus loin ont une
   couleur pâle. Les trous restent une seule case (la case lit tout le trou).
3. **Prolongements et morceaux, dans chaque fiche** : un petit arbre — la partie plus courte au-dessus, la partie de la
   fiche, puis les parties plus longues ; dans chaque partie, les mots ajoutés sont en couleur et le reste en gris, avec
   le nombre de textes. Pour une partie en morceaux : un tableau, un morceau par ligne, avec sa fiche (ou « n'est pas une
   partie commune à lui seul »).
4. **Prolongements et morceaux, sur la page** : une explication courte avec un exemple lu dans la table, les chiffres en
   petit tableau, les plus grands arbres dessinés de la même façon (dépliables), et les parties en morceaux qui ont le
   plus de textes, en tableau.

**Fait M-82** (2026-12-13 ; `python -m etude.calcul_parties`, 160 s ; 2 tests nouveaux). Tables `parties_*.csv`
identiques octet pour octet. Dans chaque fiche, les lignes sont rangées mot par mot depuis la partie, avec un seul ordre
par place : dans la fiche de `إِنّ فِى ذَٰلِك`, sous `لَـَٔايَة` comme sous `لَـَٔايَٰت`, on lit d'abord le texte qui
s'arrête, puis `لِقَوْم يَتَفَكَّرُون`, `لِقَوْم يَسْمَعُون`, `لِقَوْم يَعْقِلُون`… dans le même ordre (formes lues dans la
page). Avant et après, un mot par case, alignés sur la partie ; titre de colonne « avant » ou « après » sur toutes ses
cases. **Écart au protocole (point 2)** : à l'essai, une couleur pâle par place donnait la même couleur à deux mots
voisins différents (`لِقَوْم` à la 2ᵉ place, `يَتَفَكَّرُون` à la 3ᵉ) ; la couleur pâle suit donc le mot dans tout le
côté (après, ou avant), quelle que soit sa place, et il y en a dix (six ne suffisaient pas : `يَسْمَعُون` restait sans
couleur). Prolongements et morceaux : dans chaque fiche, une rubrique « Plus courte, plus longues » (petit tableau : la
partie plus courte, la fiche, les plus longues ; mots ajoutés en couleur, le reste en gris ; une barre pour les textes)
ou « Ses morceaux » (un morceau par ligne). Sur la page, la section est réécrite : deux sortes de liens expliquées avec
un exemple lu dans les données, les chiffres en tableau, les dix plus grands arbres dessinés (trois ouverts), et les
quinze parties en morceaux qui ont le plus de textes. Constat en passant : une partie plus longue peut réunir plus de
textes que la plus courte (dans le plus grand arbre, `و` 74 textes, `و مَا` 131) ; la page ne dit donc pas « moins de
textes ». Pages : `parties_souple.html` 13,2 Mo (12,1 avant), `parties_aya.html` 16,1 Mo (14,6) ; la page des segments
se charge en 3,7 s.

### M-83 — Protocole de M-68 (3) : une seconde lecture de la forme, avec les couples de même racine (2026-12-13, fixé avant le calcul)
Décision de l'auteur (M-68 (3), 2026-12-04) : « d'accord pour ce qui concerne les cas comme la paire 71 ». Aujourd'hui,
la forme ne retient que le تطابق (mots identiques alignés) ; un couple de même racine (تشابه) reste dans le trou.
Protocole (rien n'est calculé avant votre accord sur ce texte ; segments souples et versets ; toutes les paires de la
porte) :
1. **Même alignement.** Le comparateur aligne la paire comme aujourd'hui ; rien ne change dans l'alignement.
2. **Seconde lecture.** Un couple aligné dont les deux mots ont **la même racine** dans l'annotation (mêmes mots à une
   lettre, un pronom ou une صيغة près : codes 1, 2 et 3 du comparateur) devient une **place de la forme**, au même titre
   qu'un mot identique ; il se colle aux mots identiques voisins s'il les touche dans les deux textes. Il s'écrit par sa
   racine entre crochets : `و مَا [نفق] مِن … فَإِنّ ٱللَّه` (n° 71, 2:270 / 3:92). **Valeur par défaut** : un couple de même
   base **sans racine** (par exemple deux pronoms) n'entre pas ; il reste dans le trou, et on compte ces couples.
3. **Le reste comme la première lecture** : forme, continue ou discontinue, plus long bloc, trous et leurs natures (M-58).
   Une place de racine seule, sans mot identique à côté, compte comme un mot à racine (elle n'est pas un petit mot isolé).
4. **Ce qu'on décrit** (deux lectures côte à côte, la première reste la référence) : pour chaque paire, la forme, la
   composition et la partie commune dans les deux lectures ; combien de paires changent de forme, de composition, de
   partie commune ; le passage d'une forme à l'autre (tableau et graphique) ; combien de couples de même racine entrent
   dans la forme, et lesquels reviennent le plus (racines, avec exemples et références) ; les parties communes de la
   seconde lecture : combien, et combien de paires rejoignent une partie commune plus grande grâce à une place de racine.
5. **Contrôle interne** (une marque, pas un filtre) : le nombre de parties communes d'au moins 3 textes qui ont une place
   de racine, comparé au même nombre quand les racines sont rebattues entre les places de racine de même forme (200
   tirages, graine fixe).
6. **Jugement à l'aveugle** : 40 paires tirées (graine fixe) parmi celles dont la forme ou la partie commune change, en
   proportion des changements de forme ; pour chacune, les deux écritures de la partie commune, dans un ordre tiré au
   hasard, sans dire laquelle est laquelle. Question : « laquelle dit le mieux ce que les deux textes ont en commun ? »
   (A, B, les deux pareil). Fichiers `validation_m83_cle.csv` et `validation_m83_reponses.csv`, comme M-50.
7. **Sorties** : table `seconde_lecture_{d}.csv`, page `seconde_lecture_souple.html` (niveau description, étage
   « paires »), graphiques ; tests. La seconde lecture n'entre dans la typologie et dans les fiches qu'après votre
   jugement.

### M-84 — Protocole de M-68 (4) : la sorte de la partie commune ; les mots surveillés hors de la forme (2026-12-13, fixé avant le calcul)
Décision de l'auteur (M-68 (4), 2026-12-04) : « d'accord aussi pour intégrer les formes dans la typologie ». Tranché :
la sorte de la partie commune devient une colonne de la typologie, cachée par défaut ; la règle des mots surveillés
garde son rôle à la porte et ne sert plus à décrire la forme.
Protocole (rien n'est calculé avant votre accord sur ce texte ; segments souples et versets) :
1. **Mot à racine, mot sans racine** : lu dans l'annotation de chaque occurrence (la racine du mot dans le corpus). Sans
   racine : les particules, pronoms, démonstratifs, relatifs, et les noms propres que l'annotation donne sans racine.
   On ne se fie pas à une liste : le calcul donne, pour les 20 mots les plus fréquents des parties communes, s'ils ont une
   racine (pour vérifier ce que M-68 avançait de `ٱللَّه`, `كَان`, `قَال`). Une forme qui a une racine dans un texte et
   pas dans l'autre est comptée et montrée (écart).
2. **La sorte de la partie commune** d'une paire (première lecture) : « sans racine seulement », « à racine seulement »
   ou « mêlée », d'après les mots identiques de ses blocs. Colonne `sorte` dans `typologie_*.csv` et `parties_*.csv`.
   Dans les pages, cachée par défaut : une ligne « détail » dans le pied de chaque fiche, et un filtre dans la page des
   parties communes.
3. **Ce qu'on décrit** : les paires et les parties communes par sorte, croisées avec la forme et la composition
   (tableaux et graphiques) ; vos jugements déjà faits (M-31, M-47, M-48 bis, M-50, M-63, M-67) lus par sorte : la part de
   « oui » dans chaque sorte, comparée au hasard (les sortes rebattues entre les paires jugées de la même validation,
   1 000 tirages, graine fixe ; une marque, pas un filtre).
4. **Les mots surveillés hors de la forme.** Aujourd'hui, dans la description de la forme (M-58, point 5), un bloc d'un
   seul mot **surveillé** (sans racine, ou dans au moins 2 % des textes) ne compte que s'il tient un bord. Nouvelle règle :
   un bloc d'un seul mot **sans racine** ne compte que s'il tient un bord ; un mot à racine seul compte partout, même très
   fréquent. Le compte des blocs « ancrés » de la forme suit la même règle. La porte ne change pas.
5. **Mesure avant d'appliquer** : on calcule les deux règles côte à côte et on compte les paires dont la forme, la
   composition ou la partie commune change, avec les mots qui en sont la cause (les plus fréquents, avec exemples). Le
   constat de M-39 (un mot très fréquent isolé est souvent un appariement de hasard) est vérifié : pour ces mots seuls
   au milieu, la part des paires où ils tombent à la même place, comparée au hasard (les mêmes paires, un des deux
   textes remplacé par un texte tiré de même longueur, 200 tirages, graine fixe). **Valeur par défaut** : si plus de 5 %
   des paires changent de forme, je vous montre les exemples avant d'appliquer ; sinon la règle est appliquée au
   recalcul entier (étape « recalcul » de A_TRANCHER).
6. **Sorties** : table `sortes_{d}.csv`, page `sortes_souple.html` (niveau description, étage « paires »), graphiques ;
   tests. Les squelettes (page d'exploration) ne sont pas touchés ici.

**Fait M-83** (2026-12-13 ; `python -m etude.seconde_lecture`, 102 s ; 4 tests nouveaux). **Précision au protocole
(point 2)**, à l'essai : en prenant tous les couples alignés de même racine, 2 412 paires de segments changeaient de forme,
dont au moins 1 542 devenaient « croisées », parce qu'un mot de même racine aligné **hors de son trou** entrait dans la forme. Or,
dans M-58, un couple تشابه est dans le même trou ; un partenaire hors du trou fait un **déplacement**. Seuls les couples
d'un même trou entrent donc dans la seconde lecture ; les autres restent des déplacements (comptés). Le tirage à
l'aveugle a été refait après cette précision (il n'avait pas été montré). Résultats (segments souples ; versets entre
parenthèses), 29 443 paires (40 063) :
- 5 963 paires ont au moins une place de racine, 20,3 % (10 588, 26,4 %) ; 7 792 places (14 332) ; 2 569 couples de même
  base sans racine restent dans le trou (6 660) ; 2 730 couples de même racine hors de leur trou restent des déplacements
  (16 341).
- La forme change pour 1 036 paires, 3,5 % (1 572, 3,9 %) ; la composition pour 3 393 (4 389) ; la partie commune pour
  toutes les paires qui ont une place. Passages les plus fréquents : milieu → fin commune 186, début commun → cadre 163,
  cadre → chaîne 163, milieu → début commun 85.
- Racines les plus fréquentes dans les places : أله 723, قول 487, أمن 469, كون 263, أيي 222.
- Parties communes : 9 290 → 11 235 (16 982 → 21 290), dont 3 892 avec une place de racine (8 262). Contrôle : 776 parties
  d'au moins 3 textes ont une place de racine (1 016) ; racines rebattues entre les places de même forme, 200 tirages,
  graine 83 : 220,6 en moyenne, 262 au plus (315,2 ; 349) ; p = 0,005 (le plus petit possible avec 200 tirages), au-dessus
  du hasard. Les plus grandes : `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا … [أله]` 39 textes ; `[جنن] … تَجْرِى مِن تَحْتهَا ٱلْأَنْهَٰر`
  29 ; `إِنّ فِى ذَٰلِك [أيي]` 20 ; `و لَٰكِنّ [كثر] … لَا يَعْلَمُون` 19.
- 129 paires rejoignent une partie commune plus grande (24).
- N° 71 (2:270 / 3:92) : `و مَا … فَإِنّ ٱللَّه` (début commun) devient `و مَا [نفق] مِن … فَإِنّ ٱللَّه … [علم]` (chaîne) :
  `أَنفَقْتُم` / `تُنفِقُوا` font `[نفق]`, et `يَعْلَمه` / `عَلِيم`, à la fin, `[علم]`.
- Page `seconde_lecture_souple.html` (étage « Les paires ») ; tables `seconde_lecture_*.csv`, `seconde_lecture.json` ;
  **jugement à l'aveugle** : `validation_m83.html`, 40 paires (graine 83), clé `validation_m83_cle.csv`. La première
  lecture reste la référence jusqu'à ce jugement.

**Fait M-84** (2026-12-13 ; `python -m etude.sortes`, 239 s ; 2 tests nouveaux). Tables `typologie_*.csv` et
`parties_*.csv` : une colonne `sorte` en plus, toutes les autres colonnes identiques (vérifié ligne à ligne).
- **L'annotation** : parmi les 20 mots les plus fréquents des parties communes, `ٱللَّه` (أله), `ٱلْأَرْض`, `ءَامَنُوا`,
  `ٱلسَّمَٰوَٰت`, `يَٰأَيُّهَا`, `عَمِلُوا`, `ٱلصَّٰلِحَٰت`, `كَان` ont une racine dans toutes leurs occurrences ; `و`, `ٱلَّذِين`,
  `مَا`, `مِن`, `لَا`, `فِى`, `إِنّ`, `مَن`, `إِلَّا`, `إِن`, `عَلَى`, `هُو` n'en ont jamais. Ce que M-68 avançait de `ٱللَّه` et `كَان`
  est vérifié. Aucun mot identique aligné n'a une racine dans un texte et pas dans l'autre.
- **La sorte**, segments (versets) : mêlée 26 504, 90,0 % (37 994, 94,8 %) ; sans racine seulement 2 295, 7,8 % (1 616) ;
  à racine seulement 513, 1,7 % (428). « Sans racine seulement » est surtout un début commun (1 733) ; « à racine
  seulement » surtout une fin commune (282). Parties communes : mêlée 8 601, sans racine 390, à racine 299.
- **Vos jugements par sorte** (439 jugements, M-31 à M-67 ; sortes rebattues dans chaque validation, 1 000 tirages,
  graine 84) : sans racine seulement, 52,9 % de « oui » sur 85, contre 73,9 % au hasard : **moins qu'au hasard**
  (p = 0,001) ; à racine seulement, 17 sur 17, contre 73,0 % : plus qu'au hasard (p = 0,001) ; mêlée, 76,9 % sur 337,
  contre 72,9 % : un peu plus (p = 0,002). Une marque, pas un filtre.
- **La règle « un mot sans racine seul ne compte qu'au bord »**, mesurée à côté de la règle actuelle : la forme change
  pour 822 paires de segments, 2,8 %, mais **4 286 paires de versets, 10,7 %** ; au-delà de 5 %, **la règle n'est pas
  appliquée** (protocole, point 5) et les exemples sont dans la page. Causes : un mot à racine fréquent qui entre seul,
  `ٱللَّه` 1 969 paires, `ٱلْأَرْض` 460, `قَالُوا` 59 ; un nom propre sans racine qui sort, `مُوسَى` 24, `فِرْعَوْن` 14,
  `إِبْرَٰهِيم` 11. Passages : milieu → croisée 524, début commun → croisée 124, cadre → chaîne 67.
- **Le hasard (constat de M-39)** : 3 748 paires ont un mot fréquent à racine dans les deux textes, hors des blocs de
  plusieurs mots ; avec la règle proposée, il devient un bloc seul au milieu dans 65,9 % d'entre elles ; avec le second
  texte remplacé par un texte de même longueur qui contient ce mot (200 tirages, graine 84) : 80,3 % en moyenne,
  81,8 % au plus. **Moins qu'au hasard** : tous les tirages donnent au moins autant. Ce mot seul au milieu tombe à la
  même place au moins aussi souvent entre deux textes pris au hasard ; c'est le constat de M-39.
- Page `sortes_souple.html` (étage « Les paires ») ; tables `sortes_*.csv`, `sortes.json` ; filtre « Mots » et pied des
  fiches dans `parties_*.html`.

### M-85 — Vos remarques sur M-83 et M-84 (2026-12-14, rien calculé)
Remarques de l'auteur : « je suis plus pour mettre cet aspect de la logique de la racine comme faisant partie de
l'analyse, mais j'hésite » ; « pour la question M-84, qu'est-ce qui se passe si on adopte M-68 (4), et aussi les mots
sans racine (quels risques) ? » ; « pour tes seuils de hasard, je ne veux pas les intégrer dans mon travail ».
- **Décision : le hasard n'entre pas dans la méthode.** Les contrôles restent une marque à côté d'un résultat (règle 7) ;
  aucune règle, aucun seuil, aucun choix de méthode n'est justifié par un résultat de hasard. L'avis donné en M-84 (5)
  (« garder la règle actuelle, justifiée par le contrôle ») est retiré.
- **M-83, la lecture par racine : description ou analyse ?** Lu pour cela : la discussion « Commence » (la logique des
  صيغ dans la racine, la séparation description / analyse, la grammaire et les حروف admises dans l'analyse seulement).
  Avis : **dans l'analyse**. (1) La description ne perd rien : le couple de même racine y est déjà, comme nature du trou
  (« même racine : une autre صيغة », M-58). (2) La racine vient de l'annotation du corpus, comme la grammaire : une
  source citée, à sa place dans l'analyse. (3) Une place `[نفق]` est le point exact où les deux études se rencontrent
  (M-49) : à la même place de deux textes presque identiques, deux صيغ d'une même racine (`أَنفَقْتُم` / `تُنفِقُوا`). C'est
  un pont vers la comparaison de صيغة à صيغة de votre étude des racines. Le jugement à l'aveugle (40 paires) garde son
  intérêt : il dit si vous voyez ces places comme « communes ». Question ouverte (A_TRANCHER).
- **M-84 (5), réécrite sans hasard** : trois règles possibles pour un mot seul au milieu, (a) la règle actuelle (mot
  surveillé : sans racine, ou dans au moins 2 % des textes, un seuil de fréquence) ; (b) la règle « sans racine » (M-68
  (4)) ; (c) **proposée** : aucun mot seul au milieu ne compte, quel qu'il soit ; seul au bord, il compte. (c) n'a besoin
  d'aucune notion ni d'aucun seuil : c'est une règle de structure. Non mesurée : protocole à écrire si vous la retenez.
- **Suite (2026-12-14)**, question de l'auteur : « pourquoi au bord seulement ? un mot seul partagé dans une paire est
  متشابه ; la forme change, mais est-ce un problème ? J'ai peur que la dimension des données devienne difficile à
  étudier. » Compté dans `sortes_*.csv` (sans recalcul) : avec la règle « sans racine », les parties communes passent de
  9 290 à 9 739 en segments (+5 %) et de 16 982 à 20 080 en versets (+18 %) ; les paires « croisées », qui n'ont pas de
  trous lisibles, de 2 431 à 3 093 en segments et de 8 774 à 12 819 en versets (+46 %). Proposition (d) : la forme reste
  lue sans les mots seuls au milieu, mais chaque mot seul partagé est gardé dans la description de la paire (« mot seul
  partagé », colonne et fiche) : il reste visible comme متشابه sans déformer la forme.

### M-86 — Vos décisions : les 40 paires, la proposition (d), description et analyse (2026-12-14)
- **Les 40 paires de M-83, jugées** (`tables/validation_m83_reponses.csv`, croisées avec la clé) : la lecture par racine
  est choisie **38 fois sur 40** (32 sur 33 quand la forme ne change pas, 6 sur 7 quand elle change) ; la première
  lecture, 2 fois : n° 2 (4:40 / 33:29 ; `[كون]` تَك / كُنتُنّ et `[حسن]` حَسَنَة / لِلْمُحْسِنَٰت ; la forme passe de
  cadre à chaîne) et n° 35 (30:6 / 52:47 ; `[كثر]` أَكْثَر / أَكْثَرهم). « Pareil » n'est jamais choisi. Limite : les
  crochets désignent la lecture par racine, le jugement n'est donc pas aveugle sur ce point ; il dit que vous voyez ces
  places comme communes. Vos commentaires : n° 17 (كُتِب / ٱلْكِتَٰب : « deux mots éloignés dans l'ensemble de كتب,
  peut-être une différence de nom ou verbe ») ; n° 36 (« l'ordre des mots ici est très différent », forme croisée en
  seconde lecture) ; n° 39 (ٱنظُرُوا / فَٱنظُرُوا : « grande ressemblance, différences dans la racine minimes »).
  Constat : « nom ou verbe » est une catégorie de grammaire, admise dans l'analyse seulement (« Commence », règle 4).
- **M-85, votre orientation** : la lecture par racine et le travail sur les صيغ vont dans l'analyse, « peut-être comme
  volet indépendant ».
- **M-84 (5) : la proposition (d) est retenue** : la forme se lit sans mot seul au milieu (règle de structure (c)), et
  chaque mot seul partagé est gardé dans la description de la paire. Protocole de mesure : M-87.
- **Description et analyse (votre angle)** : « tout apparaît dans la description, et la forme sera investie dans
  l'analyse ». Lecture proposée, à confirmer :
  - **description d'une paire** = tout ce qui est commun, sans rien choisir : les mots identiques à leur place (même
    seuls, même au milieu), les places de racine d'un même trou (M-83), les mots de même base (pronom) ;
  - **analyse** = les lectures qui choisissent : la forme (règle (c)), les parties communes et les familles qui en
    découlent, le volet des صيغ (qui lit les places de racine : quelle صيغة en face de quelle صيغة) ;
  - conséquences : M-73 rangeait la typologie (la forme) dans la description, elle passe dans l'analyse ; la seconde
    lecture de M-83 ne fait pas une seconde forme : ses places de racine sont décrites, et le volet des صيغ les lit ; la
    forme reste faite des mots identiques. À trancher (A_TRANCHER).

### M-87 — Protocole de (d) : la forme sans mot seul au milieu ; le mot seul partagé gardé dans la description (2026-12-14, fixé avant le calcul)
1. Paires : celles de `tables/typologie_{souple,aya}.csv`. Chaque paire est recalculée ; si la première lecture diffère
   de la table, on s'arrête.
2. **Description** : chaque bloc d'un seul mot identique (code 0) de l'alignement est noté « mot seul partagé », avec sa
   place : bord (il ouvre les deux textes, ou les ferme) ou milieu. Rien n'est retiré de la description.
3. **Forme, règle (c)** : un bloc d'un seul mot identique ne compte que s'il tient un bord ; au milieu, il ne compte
   pas, quel que soit le mot (ni seuil de fréquence, ni annotation). Les blocs de deux mots ou plus sont inchangés.
4. Mesures, à côté des règles (a) (actuelle, mots surveillés) et (b) (sans racine, M-84) : formes qui changent et
   transitions ; parties communes (toutes, et de 3 textes ou plus) ; paires croisées ; paires sans partie commune
   (celles dont il ne reste rien) ; les mots seuls du milieu que (c) retire et que (a) gardait.
5. Exemples : 30 paires dont la forme change, tirées à pas régulier dans l'ordre des références.
6. Graphiques : parties communes et paires croisées selon les trois règles, par découpage ; mots seuls partagés les plus
   fréquents, au bord et au milieu.
7. Pas de hasard : ce sont des comptes de description ; aucun résultat n'est présenté comme significatif, aucun choix
   n'en dépend (M-85).
8. Rien n'est appliqué : les tables restent inchangées ; la règle (c) entre dans le recalcul entier, après votre
   lecture des mesures.

**Fait M-87 (2026-12-14)**, comme le protocole (`python -m etude.structure`, 84 s ; première lecture identique à la
table pour toutes les paires). Page `structure_souple.html` (étage des paires, hors du chemin de lecture) ; tables
`structure_{souple,aya}.csv` (colonne `mots_seuls_partages`, avec la place), `structure.json`. Rien n'est appliqué.

| | (a) actuelle | (b) sans racine | (c) aucun mot seul au milieu |
|---|---|---|---|
| parties communes, segments | 9 290 | 9 739 | **8 314** (−10,5 %) |
| dont 3 textes ou plus | 2 868 | 2 961 | 2 735 |
| paires croisées, segments | 2 431 | 3 093 | **1 740** |
| sans partie commune, segments | 131 | 100 | 175 |
| forme différente de (a), segments | — | 822 (2,8 %) | 779 (2,6 %) |
| parties communes, versets | 16 982 | 20 080 | **14 375** (−15,4 %) |
| dont 3 textes ou plus | 4 233 | 4 510 | 4 237 |
| paires croisées, versets | 8 774 | 12 819 | **6 767** |
| sans partie commune, versets | 25 | 22 | 41 |
| forme différente de (a), versets | — | 4 286 (10,7 %) | 2 070 (5,2 %) |

- Transitions (a) → (c), segments : croisée → milieu 481, croisée → début commun 167, chaîne → cadre 55, milieu → sans
  partie commune 33 ; en tout 691 paires croisées ne le sont plus (2 007 en versets).
- Ce que (c) retire et que (a) gardait (des mots à racine peu fréquents, seuls au milieu), segments : 3 123 paires ;
  `لِلَّه` 190, `جَنَّٰت` 148, `خَلَق` 140, `ٱلسَّمَٰوَٰت` 135, `ٱلْكِتَٰب` 105.
- Description : 22 017 mots seuls partagés au milieu et 3 984 au bord (segments ; 13 098 paires ont au moins un mot seul
  au milieu) ; au milieu surtout `و` 8 422, `ٱللَّه` 1 969, `مِن` 1 764 ; en versets 100 168 au milieu, dont `و` 42 298.
- Constat : une paire croisée qui ne l'est plus a souvent deux mots seuls en ordre inverse (10:107 / 34:2 :
  `و هُو ٱلْغَفُور ٱلرَّحِيم` / `و هُو ٱلرَّحِيم ٱلْغَفُور`) ; avec (c), la forme est « début commun » (`و هُو`) et l'inversion ne
  se voit plus que dans la description. Votre remarque sur le n° 36 de M-83 (« l'ordre des mots très différent ») porte
  sur ce même fait.
- Tests : `tests/test_m87.py` (3).

### M-88 — M-86 et M-87 acceptées ; crochets cliquables, couleur des mots communs (2026-12-14, présentation)
- **M-86 acceptée** : la description d'une paire montre tout ce qui est commun, sans rien choisir ; l'analyse choisit (la
  forme sans mot seul au milieu, les parties communes et familles qui en découlent ; à part, le volet des صيغ). La forme
  passe dans l'analyse (M-73 corrigé) ; elle reste faite des mots identiques seuls. Appliqué au rangement des pages et
  au recalcul entier (étape 4).
- **M-87 acceptée** : la description nommera « deux mots seuls en ordre inverse » (au recalcul entier).
- Demande 1 : « sur les crochets, il faut qu'on puisse cliquer pour voir les صيغ qui s'y trouvent ». Fait sur la page de
  la seconde lecture : un clic sur `[نفق]` ouvre les formes de cette place, avec leur nombre de paires.
- Demande 2 (M-84, M-85) : « dans la description d'une paire, les mots communs prennent une couleur spécifique ». Trois
  couleurs, lues sur l'alignement du comparateur (pas de nouvelle notion) : mots identiques en suite (deux mots ou
  plus) ; mot seul partagé (bord ou milieu) ; couple d'un même trou de même racine ou de même base (تشابه, M-58), la
  racine au survol. Les mots qui diffèrent restent sans couleur. Calculé une fois dans une colonne `couleurs` de
  `tables/typologie_*.csv` (les autres colonnes inchangées), lue par toutes les pages qui montrent une paire.

**Fait M-88 (2026-12-14)** :
- Couleurs : `python -m etude.couleurs` (74 s) ajoute la colonne `couleurs` aux deux tables de typologie (vérifié : les
  autres colonnes sont identiques, ligne par ligne). Segments : 225 220 mots en suite identique, 52 002 mots seuls
  partagés, 20 730 mots de couples تشابه, 415 037 mots sans couleur. Lue par `typologie_exemples.colorer` dans la page
  de la typologie (légende aux sections 1, 2 et 3) et dans les pages d'archives qui montrent une paire. Les couples
  تشابه d'un même trou sont lus avec la règle actuelle (a) ; ils suivront la règle (c) au recalcul entier. Les pages
  des vues (`vue_*`) et les validations à l'aveugle ne changent pas (les vues au recalcul entier ; les validations
  restent sans couleur, pour ne pas orienter le jugement).
- Crochets : `seconde_lecture` garde la racine et les deux formes de chaque place (`formes_places`) ; pour chaque partie
  commune de la seconde lecture, à chaque place, les formes et leur nombre de textes. Page `seconde_lecture_souple.html` :
  un clic sur `[نفق]` ouvre `أَنفَقْتُم · تُنفِقُوا` (exemple d'introduction), sur `[أله]` de `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا … [أله]`
  `ٱللَّه 32 · لِلَّه 4 · بِٱللَّه 3` ; idem dans le tableau des racines. Chiffres de M-83 inchangés (recalcul, 107 s).
- Tests : `tests/test_m87.py` (+2).

### M-89 — La répétition, quatrième question de la typologie : protocole (2026-12-14, fixé avant le calcul)
Accord de l'auteur : « Oui, continue » (étape 1 de A_TRANCHER). Décisions appliquées : M-75 (1) (la répétition est la
quatrième question de la typologie), M-72 (1) (variante (c) : suites de 2 mots ou plus, mot seul à racine, petit mot
seul sauf la واو), M-72 (2) et M-79 (lecture par paire).
1. Paires : celles de `tables/typologie_{souple,aya}.csv` (les deux découpages ; l'essai M-71 / M-79 ne lisait que les
   segments). Pour chaque paire, `variables.ecrire_paire(…, "c")` (par paire), sans rien changer à la méthode de M-79 ;
   en segments, on vérifie que le résultat est celui de `variables_paires_souple.csv` (colonne `classe_c`) ; sinon, arrêt.
2. Colonnes ajoutées à la table de typologie (les autres inchangées, vérifié) : `repetition` (sans répétition ; une fois
   / répétée ; pas autant ; absente de l'autre ; même structure), `repetition_a`, `repetition_b` (les deux textes écrits
   avec X, Y…), `repetition_legende` (X = …). « Sans unité » s'écrit « sans répétition ».
3. Page de la typologie : « lire une paire » passe de trois à **quatre questions** ; une section « La répétition » :
   ce qu'elle décrit, les paires par relation (graphique, par découpage), le croisement forme × répétition (carte de
   chaleur), deux exemples par relation (la paire en couleur, M-88, puis son écriture à variables). La page d'essai
   `variables_souple.html` (contrôles au hasard des textes, deux lectures, vos jugements par relation) passe aux
   archives, avec un lien depuis la section (M-75 (1)).
4. Pas de hasard nouveau : ce sont des comptes de description ; les contrôles des textes de M-71 restent sur la page
   d'essai, comme marque.
5. Rien d'autre ne change : forme, composition, trous, natures, parties communes.

**Fait M-89 (2026-12-14)**, comme le protocole. `python -m etude.repetition` (97 s) : colonnes `repetition`,
`repetition_a`, `repetition_b`, `repetition_legende` dans les deux tables de typologie (autres colonnes identiques,
vérifié ligne par ligne) ; en segments, 0 écart avec l'essai M-79.
- Paires par répétition, segments / versets : sans répétition 15 377 / 4 728 ; une fois / répétée 9 000 / 27 058 ;
  absente de l'autre 4 083 / 6 333 ; même structure 776 / 662 ; pas autant 207 / 1 282.
- Croisement avec la forme (constat) : les paires croisées ont presque toutes une répétition (sans répétition : 16,3 %
  en segments, 3,2 % en versets), les cadres rarement en segments (sans répétition : 78,8 % ; 40,4 % en versets).
- Page de la typologie : « Lire une paire en quatre questions » (la 4e sur l'exemple tiré) ; section 7 « La
  répétition » (définitions, graphique, répétition × forme, deux exemples par relation : la paire en couleur puis son
  écriture à variables) ; sections suivantes renumérotées. La page d'essai `variables_souple.html` passe aux archives
  (« Pages rangées »), avec un lien depuis la section.
- Tests : `tests/test_m89.py` (3).

### M-90 — Vos questions : la typologie, vos jugements, « à vérifier », la suite (2026-12-14)
Questions de l'auteur : « pour l'instant la typologie reste dans "les paires" : description ou analyse ? pourquoi
relire mes jugements ? que devient "à vérifier" avec les nouveaux changements ? n'oublie pas les couleurs dans
"variation" et les autres entrées. qu'est-ce qui reste à faire ? comment vois-tu la suite ? »
- **Fait : les couleurs (M-88) dans les vues.** `python -m etude.pages_vues` (149 s) refait les seules pages
  `vue_*_{souple,aya}.html` (variation, à vérifier, formule partagée, partage faible), sans le calcul entier : mêmes
  paires, ligne par ligne (9 399 en variation de segments, 121 à vérifier), les mots communs en couleur avec la légende.
  La page des squelettes aussi (l'exemple de paire de chaque squelette, refaite depuis ses tables). Restent sans couleur
  : les validations à l'aveugle (par choix) ; l'ancien recensement et la couverture (paires hors de la typologie).
- **(1) La typologie : description ou analyse ?** Selon M-86 : la page mêle les deux. Ce qui se lit mot à mot sur une
  paire est **description** : les mots en couleur (تطابق, mot seul partagé, تشابه), le contenu des trous et leurs natures,
  l'écriture de la répétition. Ce qui range les paires dans des classes par une règle est **analyse** : la forme (règle
  (c)), la composition (seuil de 3 mots de la formule), le tableau général, les parties communes. Proposition : couper
  la page en deux au recalcul entier ; « Les paires » (description) garde la paire décrite ; « La typologie des formes »
  passe dans l'analyse, avec les familles. À trancher.
- **(2) Pourquoi relire vos jugements ?** R1 (M-63) : vos jugements ont changé avec le temps (66 % de même sens entre
  deux passages ; vous acceptez aujourd'hui des paires que vous refusiez). Une décision prise sur d'anciens jugements
  peut donc ne plus tenir. M-67 a refait la principale (le seuil de 3 mots : défait). Il en reste une seule qui repose
  sur d'anciens « incertains » : M-50, A3 gardé « à vérifier » (5 oui sur 7 tranchés, 13 incertains, en 2026-11-28).
  Les relectures M-57, M-59 et M-62 sont des constats ; aucune décision n'en dépend plus. Proposition : retirer l'étape
  « relire par période » et la remplacer par un petit jugement à l'aveugle de 20 paires A3. À trancher.
- **(3) « À vérifier »** : deux choses portent ce nom. (i) La page de la vue : 121 paires de segments (2 en versets),
  celles de la seule porte 3 de sous-type A3 (M-50). (ii) La 4e vue du tableau (M-59 (1)) ; la zone incertaine qui s'y
  trouvait dans la proposition reste dans la vue 1 (M-59 (3)) : la vue 4 ne garde donc que ces paires A3. Les nouveaux
  changements (règle (c), couleurs, répétition) ne les touchent pas : elles sont définies par la porte, pas par la
  forme. Avec M-86, « à vérifier » n'est pas une description mais un état du contrôle (vous n'avez pas tranché).
  Proposition : chaque paire A3 est décrite comme les autres et rangée par la règle générale, avec la marque « à
  vérifier (A3) » ; elle ne construit pas les familles tant qu'elle n'est pas jugée ; le jugement de (2) tranche.
- **(4) Reste à faire** (A_TRANCHER, réordonné) : appliquer les décisions des vues ; le recalcul entier (règle (c),
  ordre inverse, couleurs partout, rangement description / analyse) ; les cadres passés par les règles ; la typologie
  comme analyse des familles ; le volet des صيغ (M-86 : à une place de racine, quelle صيغة en face de quelle صيغة),
  **absent de la liste jusqu'ici, ajouté** ; le rapprochement des mots qui changent peu.
- **(5) La suite, avis** : trois temps. (a) **Arrêter la description** : le recalcul entier avec toutes les décisions,
  puis une version figée (étiquette git), dont tout le reste part. (b) **L'analyse** : la typologie des formes dans les
  familles (M-76 (1)), le volet des صيغ (le pont avec votre étude des racines), les cadres et les règles. (c) **Une
  synthèse** : un document qui présente la méthode et ses résultats, exemples à l'appui, chaque chiffre traçable ; et
  moins de pages (les entrées d'essai aux archives). Le risque actuel est l'accumulation : beaucoup de pages, beaucoup
  de colonnes ; la coupe description / analyse doit servir aussi à alléger.

### M-91 — Vos décisions : la typologie dans l'analyse, « à vérifier » en marque, la description d'abord (2026-12-14)
Réponse de l'auteur : « pour la typologie je préfère la garder dans l'analyse pour ne pas alourdir la description
(est-ce une bonne idée ?). Je suis partant pour les 20 paires. Je suis pour que "à vérifier" devienne une marque plutôt
qu'une vue, mais où est-ce que ces segments seront lus ? […] Je ne suis pas pressé pour l'analyse. Je veux arrêter la
description (l'analyse et la synthèse viennent après). Je veux que tu revoies la description d'une façon systématique
(sa logique, ses entrées…) et que tu l'évalues. S'il y a des problèmes, on les règle d'abord. On crée une description
parfaite et on aborde le reste après. »
- **M-90 (1) tranchée autrement : toute la typologie va dans l'analyse** (forme, composition, trous et natures comme
  classes, répétition). Avis : c'est une bonne idée, plus nette que la coupe proposée. Toute classe, même simple, est un
  choix de catégories ; la description n'en garde aucune. Elle ne perd rien : les couleurs (M-88) portent déjà, mot par
  mot, ce que la typologie classe (تطابق en bleu et vert, تشابه en orange, اختلاف sans couleur). Conséquence à tenir :
  ce qui est construit sur la typologie (parties communes, familles) la suit dans l'analyse (déjà dit en M-86).
- **M-90 (2) acceptée** : 20 paires A3 à juger à l'aveugle (protocole M-92) ; l'étape « relire par période » est retirée.
- **M-90 (3) acceptée** : « à vérifier » devient une marque. Où ces paires seront lues : comme toutes les paires, dans
  la description (chaque paire en couleur), avec l'étiquette « à vérifier (A3) » et un filtre pour les retrouver. Les
  120 paires A3 de segments (et 2 de versets) sont courtes (5 ou 6 mots par texte), à moitié identiques, presque toutes
  « début commun » ; la règle générale les range dans la vue 1 (117 sont dans la zone incertaine, qui y reste : M-59
  (3)). Elles ne construisent pas les familles tant que le jugement M-92 ne l'a pas décidé. Une paire A2 de la seule
  porte 3 est aussi dans la vue « à vérifier » (`و كَان ٱللَّه عَلَى ذَٰلِك قَدِيرا` / `و كَان أَمْر ٱللَّه قَدَرا مَقْدُورا`) : elle
  prend la même marque.
- **La suite** : l'analyse et la synthèse attendent. D'abord une revue systématique de la description (M-93) : sa
  logique, ses entrées, ses données ; les problèmes trouvés sont réglés avant tout le reste.

### M-92 — 20 paires A3 à l'aveugle : protocole (2026-12-14, fixé avant le tirage)
Accord de l'auteur (M-91). Reprend le dispositif de M-50, dans la période actuelle de vos jugements (R1 de M-63).
1. **Paires** : les paires de la seule porte 3, de sous-type A3 (`fiches_souple.csv` joint à `typologie_souple.csv`),
   **sans les paires déjà jugées** dans une validation (M-31 à M-83) : 98 sur 120. Tirage de 20 (graine 20261214).
2. **Témoins** : 5 paires de la vue « variation » (portes 1, 2 ou 1+2, au moins la moitié des mots identiques) **de la
   même longueur** que les paires A3 (10 à 12 mots pour les deux textes), jamais jugées, pour le repère et pour que la
   longueur ne trahisse pas l'origine d'une paire. 25 paires mêlées.
3. **Question** (celle de M-50) : « ces deux textes forment-ils une vraie متشابهة ? » ; oui, non, incertain ; le verset
   s'ouvre d'un clic. Pas de couleurs (une validation reste sans couleur, M-88).
4. **Mesures** : part de « oui » parmi les réponses tranchées (marge de Wilson), part d'incertains ; à côté, pour
   mémoire, M-50 (A3 : 5 oui, 2 non, 13 incertains), sans test.
5. **Règle** (celle de M-50, appliquée à la marque) : si les témoins sont sous 2 « oui » sur 3, rien n'est appliqué.
   A3 à au moins 2 sur 3 : la marque « à vérifier (A3) » est retirée, ces paires sont lues comme les autres et
   construisent les familles ; sous la moitié : la marque reste et elles ne construisent pas les familles ; entre les
   deux : la marque reste. Au moins un tiers d'incertains : c'est noté.
6. Sorties : `validation_m92.html` (entrée « Validations »), clé `tables/validation_m92_cle.csv`, réponses enregistrées
   par le serveur ; résultats `validation_m92_resultats.html` quand vous avez fini.

### M-93 — Revue systématique de la description (2026-12-14, évaluation, rien de recalculé)
Demande de l'auteur (M-91) : revoir la description de façon systématique (sa logique, ses entrées, ses données),
l'évaluer, régler d'abord ses problèmes. Page « Revue de la description » (`evaluation_description.html`, étage
« Validations ») ; chaque chiffre vient de `tables/audit.json` (`python -m etude.audit`, 84 s ; code 344dc72 avec les
changements de M-92 et M-93 non encore enregistrés).
- **Le critère** (M-73, M-86, M-91) : la description lit un objet à la fois (un texte, une paire, une racine) et montre
  tout ce qu'en disent le comparateur et l'annotation, sans classe ni seuil choisi ; l'analyse range, regroupe, classe ;
  le contrôle est à part. Avant la description, le matériau (source, forme, découpages, porte) dit ce qu'on décrit.
- **La logique, neuf maillons** : texte (Tanzil uthmani 1.0.2, حفص), annotation (Quranic Arabic Corpus 0.4), forme
  (D-02, D-04), découpages (M-01), textes (M-04), paires (porte : M-16, M-20, M-46, M-50), alignement (M-17), description
  d'une paire (couleurs : M-86, M-88), ce qui est montré. Les maillons 1 à 7 sont justes ; les problèmes sont aux
  maillons 8 et 9, et dans ce que les pages disent (sources, forme, version du code).
- **Les données : 21 contrôles, tous justes** (segments 11, versets 10) : aucun texte en double, toutes les références
  existent, les mêmes paires dans la porte et dans la typologie (29 443 ; 40 063), aucune paire d'un texte avec lui-même,
  le texte A toujours avant le texte B, couleurs et répétition complètes, « sans partie commune » cohérent (131 ; 25),
  toutes les paires jugées depuis M-31 encore présentes.
- **Les problèmes**, du plus grave au plus léger :
  1. Une grande part des paires n'est dans aucune page : les listes « formule partagée » et « partage faible »
     s'arrêtent à 3 000 paires chacune ; segments 15 520 montrées sur 29 443 (13 923 cachées, 47 %) ; versets 8 013 sur
     40 063 (32 050, 80 %).
  2. Les couleurs dépendent d'une règle de l'analyse : un couple de même base ou racine n'est orange que dans un même
     trou de la forme (règle (a)) ; 3 866 couples alignés sur 14 231 sans couleur en segments (27 %), 25 489 sur
     46 486 en versets (55 %) ; exemple 2:3 / 13:22, `يُنفِقُون` / `أَنفَقُوا`.
  3. L'entrée « Les paires » mêle matériau, description, analyse et essais (11 pages, la typologie en tête) ; « Les
     parties communes » et « Les familles » sont construites par des règles.
  4. Deux définitions des vues coexistent : la porte (variation 9 399, partage 19 923, à vérifier 121) et le tableau de
     M-59 (1) (8 390, 14 391, 5 532, 1 130) ; « variation » désigne deux ensembles.
  5. Traçabilité : aucune page sauf l'accueil ne dit la source, l'annotation, la forme, le code, la date ; le dernier
     calcul entier (2026-12-01) avait un code modifié non enregistré ; une vingtaine de calculs partiels depuis.
  6. Mot seul partagé : 12 824 sur 26 001 (49 %) reviennent dans un des textes, leur place est un choix du comparateur
     (3 504 sans la واو) ; versets 74 565 sur 104 412.
  7. La واو seule : 10 981 des 26 001 mots seuls partagés (42 %) ; versets 45 381.
  8. Textes dépassés (8 endroits : navigation, état de l'étude, vue « à vérifier », README, accueil) ; M-83 sans page de
     résultats.
  9. Présentation : nombres à virgule dans 9 pages ; pages lourdes (parties communes 13,4 Mo, variation 9,2 Mo) ;
     colonnes techniques de la porte dans les listes.
- **Propositions** : la description en trois entrées (le matériau ; les paires, un registre complet par sourate ; les
  racines) ; les couleurs prises au seul comparateur ; deux marques discrètes (la واو seule, la place non unique) ; un
  pied commun de traçabilité ; le calcul entier depuis un code enregistré, puis une étiquette « description arrêtée ».
  Décisions : M-93 (1) à (3) (A_TRANCHER). Le reste se corrige sans décision.
- **Fait tout de suite** (sans décision) : la page des résultats de M-83 (`python -m etude.validation lire83` ; 38
  seconde lecture, 2 première ; 32 sur 33 quand la forme ne change pas, 6 sur 7 quand elle change) ; l'entrée
  « Typologie » de la navigation dit « quatre questions » ; l'accueil compte sept validations ; la page « État de
  l'étude » dit la méthode selon M-85, M-86, M-91 et ne dit plus « à venir (M-68) ».

### M-94 — Les 25 paires de M-92 : résultats, et votre question « une forme nouvelle ? » (2026-12-14)
Réponse de l'auteur : « j'ai fini les 25 questions avec de la perplexité ; on discute après tes propositions ».
`python -m etude.validation lire92` ; page `validation_m92_resultats.html` (les 25 paires en couleur, vos réponses).
- **Résultats** : A3 : 2 oui, 0 non, **18 incertains** sur 20 (90 %) ; témoins : 5 oui sur 5. Pour mémoire, M-50 (autres
  paires A3, 2026-11-28) : 5 oui, 2 non, 13 incertains (65 %). Vos jugements sur ces paires ne se sont pas élargis
  (contrairement au constat général de M-63) : l'incertitude a grandi.
- **La règle fixée avant le tirage** donne, à la lettre, « la marque est retirée » (2 oui sur 2 réponses tranchées ≥ 2
  sur 3). Mais elle repose sur 2 réponses (marge de Wilson 34 à 100 %), et la même règle (M-50, M-92) dit qu'au-delà d'un
  tiers d'incertains ces paires ne relèvent pas d'un oui ou d'un non. Le jugement ne tranche donc pas. Rien n'est
  appliqué ; défaut prudent : la marque « à vérifier (A3) » reste (M-94 (1)).
- **Vos commentaires** : n° 1 « بما est commune aux deux segments mais l'ordre change » ; n° 2 « problème d'ordre » ;
  n° 4, 5, 10 « même problème », « pareil » ; n° 12 (oui) « partie commune + déplacement (problème d'ordre) » ; n° 25 « tous
  les incertains ont le même problème ; est-ce qu'on peut les considérer comme une forme nouvelle ? ».
- **Constat, lu dans les couleurs des 120 paires A3 (sans nouveau calcul)** : toutes ont la même forme. Une
  **ouverture identique de deux mots** dans 114 paires (`و كَان` 53, `و مَا` 25, `و ٱللَّه` 23, `إِنّ ٱللَّه` 6 ; les 6
  autres finissent pareil au lieu de commencer pareil) ; puis **un mot partagé, décalé** (pas à la même place d'un texte
  à l'autre) dans 120 paires sur 120 : `ٱللَّه` 65, `بِمَا` 19, `مِن` 13, `لَا` 6, `رَبّكَ` 4… ; tout le reste diffère
  (aucun couple de même racine après l'ouverture). Exemple : `و كَان ٱللَّه عَلِيما حَكِيما` / `و كَان عِند ٱللَّه وَجِيها`.
  C'est exactement ce que vous appelez « le même problème » : ce que les deux textes partagent (l'ouverture et un mot)
  n'est pas à la même place, parce qu'un des textes insère quelque chose avant le mot partagé.
- **Propositions** :
  1. (M-94 (1)) La marque « à vérifier (A3) » reste ; ces paires ne construisent pas les familles. Une famille réunit
     un même texte qui varie ; ces paires partagent un cadre court (une ouverture et un mot), pas un texte : les y mettre
     relierait de proche en proche des textes différents (`و كَان ٱللَّه …` avec `و كَان عِند ٱللَّه …`, `و كَان عَهْد
     ٱللَّه …`…).
  2. (M-94 (2)) Votre « forme nouvelle » : oui, mais dans l'analyse (M-91 : les formes y sont). Elle n'est pas tout à fait
     nouvelle : c'est le cas le plus simple du squelette (M-66, votre « forme logique ») : `x … w ▢`, une ouverture x et un
     mot partagé w poussé par un ajout. La forme actuelle ne la voit pas, parce qu'un mot seul au milieu n'y compte pas
     (règle (c), M-87) ; le squelette la voit. À mesurer sur toutes les paires (pas seulement A3) quand l'analyse
     commencera ; protocole à écrire à ce moment.
  3. Dans la description, rien ne se perd : le mot décalé est déjà visible (en vert). Pour rendre l'ordre visible sans
     le nommer, une aide de lecture : au survol d'un mot coloré, son vis-à-vis dans l'autre texte s'éclaire (l'alignement
     du comparateur). À faire avec le registre des paires (M-93 (1)).

### M-95 — Vos décisions M-93 et M-94 ; arrêter la description : protocole (2026-12-14, fixé avant le calcul)
Réponse de l'auteur : « ok pour M-93 et M-94, tu continues ».
- **Tranché** : M-93 (1) (la description en trois entrées : le matériau, les paires en registre complet, les racines) ;
  M-93 (2) (les couleurs prises au seul comparateur) ; M-93 (3) (la واو seule soulignée ; la marque « place non
  unique ») ; M-94 (1) (la marque « à vérifier (A3) » reste ; ces paires ne construisent pas les familles) ; M-94 (2)
  (« l'ouverture et le mot décalé » est une forme de l'analyse, à mesurer avec le squelette quand l'analyse
  commencera ; dans la description, le vis-à-vis d'un mot s'éclaire au survol).
- **Ce qui est fait maintenant : la description seulement** (M-91 : la description d'abord). Les décisions déjà prises
  pour l'analyse (la règle (c) de la forme, M-87 ; les vues de M-59 (1) et « partage » d'un seul tenant, M-68 (1) ; les
  familles sur la vue 1, M-59 (2)) attendent l'étape de l'analyse. Les pages de l'analyse sont refaites telles qu'elles
  sont, depuis le même code, pour que toute l'étude ait une seule version.

**Protocole** :
1. **Les paires décrites** : toutes les paires de la porte (29 443 en segments, 40 063 en versets), sans seuil.
2. **Les couleurs d'une paire**, lues sur le seul alignement du comparateur (`pairs.compare`), sans forme ni trou :
   - un mot identique aligné dans une suite d'au moins deux mots identiques alignés, qui se suivent des deux côtés :
     « mots identiques en suite » (bleu) ;
   - un mot identique aligné seul : « mot seul partagé » (vert) ; si c'est la واو : soulignée, sans fond ;
   - un couple aligné de même base ou de même racine (codes 1, 2, 3 du comparateur), où qu'il soit : orange, la racine
     au survol (« même base » sans racine) ;
   - le reste : sans couleur.
3. **Les marques**, discrètes :
   - « place non unique » : un mot seul partagé dont la forme revient dans l'un des deux textes (sa place est celle que
     choisit le comparateur) ; un trait pointillé autour ;
   - « ordre inverse » (M-87) : un mot aligné dont le couple en croise un autre (avant lui dans un texte, après lui dans
     l'autre ; ex. 10:107 / 34:2, `ٱلْغَفُور ٱلرَّحِيم` / `ٱلرَّحِيم ٱلْغَفُور`) ; un petit ⇄ ;
   - pour la paire : « à vérifier (A3) », les paires de la vue « à vérifier » de la porte (121 en segments, 2 en
     versets ; M-50, M-91, M-94 (1)).
4. **Le vis-à-vis** : au survol d'un mot coloré, le mot aligné de l'autre texte s'éclaire.
5. **Le registre** (entrée « Les paires ») : une page par sourate et par découpage, et une page d'entrée (les sourates
   avec leurs nombres de textes et de paires ; les paires « à vérifier (A3) », lues là). Dans la page d'une sourate,
   chaque texte à sa place, dans l'ordre du texte, avec toutes ses références. Un texte déjà donné plus tôt (dans la
   même page ou dans une sourate précédente) renvoie à sa première place. Sous chaque texte, toutes ses paires : une
   paire se lit donc sous ses deux textes. Chaque paire est en couleur, avec ses marques. Les références s'ouvrent sur
   le verset.
6. **Le matériau** (entrée « Le matériau ») : une page pour la source et l'annotation (avec leurs empreintes), la forme
   (D-02, D-04), les découpages, les textes et leurs répétitions, la porte (les paires décrites, par porte) et la
   couverture. Elle renvoie aux pages de détail (porte, répétitions, couverture).
7. **Les racines** (entrée « Les racines ») : la page des ensembles des صيغ (M-52), inchangée.
8. **Le rangement** :
   - « Décrire » : le matériau, les paires, les racines ;
   - « Analyser » : tout le reste (typologie, vues, mots, seconde lecture, mot seul au milieu, sorte des mots, dégradé ;
     parties communes, formules, أجزاء, squelettes, répétitions ; familles et leur chemin ; cases) ;
   - « Contrôle » ; « Archives » (dont la page de la vue « à vérifier », remplacée par la marque).
9. **Un pied commun** sur chaque page écrite par le calcul : le texte (Tanzil, empreinte), l'annotation (empreinte), la
   forme, la version du code (« modifié » s'il n'est pas enregistré), la date.
10. **Corrections sans décision** : les nombres écrits avec une espace fine (plus de virgule) ; les textes dépassés
    (README, accueil, vue « à vérifier »).
11. **Le calcul entier** : une seule commande (`python -m etude.tout`, ou `lancer.bat`).
    - Elle refait tout, dans l'ordre : le calcul principal, puis les calculs faits à part depuis le 2026-12-01 (sorte,
      répétition, seconde lecture, mot seul au milieu, squelettes, tableau, typologie, dégradé, couverture), puis la
      revue.
    - Elle refuse de partir sur un code non enregistré, et écrit `tables/calcul_entier.json` (étapes, durées, code,
      date).
    - Ne sont pas refaits : les pages d'archives et les résultats des anciennes validations (des comptes rendus datés).
      M-83 et M-92 sont refaits, parce que leurs paires sont montrées en couleur.
12. **Contrôles** : la revue M-93, refaite et complétée.
    - Les mêmes paires dans la porte, la description et la typologie.
    - Chaque mot de chaque paire a sa couleur, d'accord avec le comparateur (refait sur toutes les paires).
    - Chaque paire est dans le registre sous ses deux textes ; chaque texte du Coran y a une première place, et une
      seule.
    - La marque A3 est sur 121 et 2 paires.
    - Chaque page du calcul a son pied ; plus de nombre à virgule.
    - Tous justes : alors une étiquette git `description-arretee`.
13. Attendu, pour mémoire (aucun seuil) :
    - couples orange : de 10 365 à 14 231 en segments, de 20 997 à 46 486 en versets ;
    - côté A, des 26 001 mots seuls partagés en segments, 10 981 واو soulignées et 12 824 mots marqués « place non
      unique » (104 412, 45 381 et 74 565 en versets).

**Fait M-95 (2026-12-14) : la description est arrêtée.**
- **Le calcul entier**, en une commande (`python -m etude.tout`), depuis le code enregistré `6a9ba55` : 14 étapes, 2 271 s (38 minutes) ;
  journal des étapes dans `tables/calcul_entier.json`. Étiquette git `description-arretee` sur ce commit.
- **La revue refaite** (page « Contrôles de la description », étage « Validations ») : 41 contrôles justes sur 41.
  - Les mêmes paires dans la porte, la description et la typologie (29 443 ; 40 063), avec les mêmes numéros.
  - Les couleurs refaites depuis le comparateur sur toutes les paires : identiques à la table ; 14 231 couples de même
    base ou de même racine en orange sur 14 231 alignés en segments (46 486 sur 46 486 en versets ; avant : 10 365 et
    20 997).
  - Chaque paire se lit sous ses deux textes dans le registre (29 443 et 40 063). Chaque texte a une première place, et
    une seule (9 567 ; 6 056). Chaque segment est à sa place (10 515 lignes, dont 948 renvois ; 6 236 versets, dont 180
    renvois).
  - La marque « à vérifier (A3) » sur 121 et 2 paires, exactement la vue « à vérifier » de la porte.
  - Un pied de traçabilité sur chaque page du calcul ; aucun nombre à virgule ; aucun texte dépassé.
- **Ce que montrent les couleurs**, côté A (segments ; versets) :
  - mots seuls partagés : 26 001 (104 412), dont 10 981 واو soulignées (45 381) et 12 824 « place non unique »
    (74 565) ;
  - « ordre inverse » : 876 paires (3 458), 1 947 mots (8 151).
- **Écart au protocole : l'ordre inverse.** Le point 3 du protocole disait « tout mot aligné dont le couple en croise un
  autre ». Mesurée sur la table, cette définition marquait 8 949 paires de segments sur 29 443 (30 %, et 72 % des paires
  de versets), pour deux raisons :
  - un bloc entier était marqué dès qu'un mot seul le croisait ;
  - la place d'un mot seul qui revient (la واو surtout) est un choix du comparateur.
  Elle est ramenée aux mots de M-87 (« deux mots seuls en ordre inverse »), et aux seuls mots dont la place est unique
  dans chaque texte. L'inversion est alors un fait du texte : 876 paires. Sans la condition de place unique : 5 230. Les
  autres déplacements se voient au survol (le vis-à-vis).
- **Corrections trouvées en route** :
  - le texte Tanzil lu est la **version 1.1**, et non 1.0.2 : la revue M-93 avait repris un commentaire du code ; le pied
    lit désormais la version dans le fichier lui-même ;
  - la revue M-93 comptait 14 pages à nombres à virgule (ses données), et non 9 comme l'écrit son entrée ci-dessus ;
  - dans les lignes du registre, la référence et le nombre de paires sont isolés du texte arabe (le navigateur les
    inversait) ; de même pour les chiffres des cartes de l'accueil ;
  - la revue M-93 est gardée telle quelle (`tables/audit_m93.json`, page « Revue de la description ») ; la nouvelle page
    dit, problème par problème, ce qui est fait.
- **Rangement** : « Décrire » (le matériau, les paires, les racines) ; « Analyser » (la typologie et ses pages, les
  parties communes, les familles, les deux chemins) ; « Contrôle » ; « Archives » (dont la vue « à vérifier »).
- Tests : `tests/test_m95.py` (14) ; suite complète sur le code `6a9ba55` : 216 tests justes.
- **Reste, pour l'analyse** (M-91 : après votre relecture de la description) : la règle (c), les vues de M-59 (1),
  « partage » d'un seul tenant, les familles sur la vue 1 sans les paires A3 ; puis la forme « ouverture et mot décalé »
  (M-94 (2)).

### M-96 — Vos remarques sur la description arrêtée : base et racine, ordre inverse, le hasard, l'inutile, la présentation (2026-12-14, protocole fixé avant le calcul)
Remarques de l'auteur : « est-ce qu'il serait intéressant de distinguer les couleurs de la base et de la racine ? pour
l'ordre inverse on risque de perdre des متشابهات réelles, comment faire ? autre chose : je veux supprimer les colonnes
qui parlent du hasard (moi j'étudie le Coran comme il est et ce qui m'importe c'est la logique interne et rien
d'autre). Je veux aussi que tu revoies toute la description et, s'il y a des éléments inutiles, dis-le-moi et on voit
ce qui peut être supprimé. Revois aussi la présentation (les tableaux, les caractères, l'organisation…). Je veux que
la description soit claire et élégante. »

- **Tranché par l'auteur : le hasard sort de l'étude.** Toute colonne, barre, note ou phrase qui compare au hasard
  (« textes mélangés », « attendu », « au-delà du hasard », p, Benjamini-Hochberg) est retirée des pages vivantes
  (description et analyse), et son calcul avec. Ce qui en dépendait :
  - la porte : la variante « deux zones d'un seul mot » de la porte 2 reste écartée (paramètre `porte2_deux_zones:
    false`, déjà fixé) ; son critère n'est plus calculé. Les seuils de la porte restent des nombres fixés ; aucune paire
    ne change ;
  - les marques « au-delà du hasard » ou « dans le hasard » (règles, classes, catalogue, squelettes, cadres) disparaissent
    avec les comptes qui en dépendaient ; aucun objet n'était choisi par elles (M-85) ;
  - la règle 7 de `CLAUDE.md` (le contrôle aléatoire) n'a plus d'objet : aucune page ne présente un résultat comme
    significatif ; elles décrivent et comptent. Elle est réécrite dans ce sens ;
  - les pages d'archives et les résultats datés des validations restent tels qu'ils étaient (des comptes rendus).
- **Mesures pour les questions 1 et 2**, sur les tables de la description (`tables/description_<d>.csv`) et les mots
  de la porte, sans seuil ; elles servent à voir, rien n'est décidé sur un compte :
  1. **Base et racine** : les couples orange par code du comparateur : E1 (même base, une lettre ou un pronom en plus ou
     en moins), E2 (même base, pronom changé), E3 (même racine, autre base, donc autre صيغة, M-52) ; en couples et en
     paires ; des exemples.
  2. **Ordre inverse** : pour chaque paire, trois règles côte à côte :
     - (a) la règle actuelle (deux mots seuls partagés, chacun à une place unique) : 876 paires de segments ;
     - (b) la définition du protocole M-95 (tout couple aligné qui en croise un autre) : 8 949 ;
     - (c) « un fait du texte, quel que soit le choix des places » : les mots identiques partagés ne peuvent pas tous
       être mis dans le même ordre dans les deux textes, quelle que soit l'occurrence choisie pour un mot qui revient
       (la plus longue suite de mots identiques communs, dans l'ordre, est plus courte que le nombre de mots identiques
       partagés) ; la différence est le nombre de mots déplacés.
     - Les paires de (c) hors de (a), rangées par cause : un mot seul passé de l'autre côté d'une suite (le mot décalé
       de M-94) ; deux suites échangées ; un mot qui revient ; la واو. À part : les couples de même base ou de même
       racine qui se croisent.
     - Les paires de (b) hors de (c) : le croisement vient du choix du comparateur (une autre occurrence le défait).
     - Pour chaque cause, des exemples tirés au sort (graine fixe 96), en couleur, sur une page d'essai, avec un
       graphique.
- **La revue de la description** : chaque page de « Décrire » (le matériau, la porte, les répétitions, la couverture, le
  registre, les racines), l'accueil et l'état de l'étude. Ce qui paraît inutile est proposé (rien n'est retiré sans
  votre accord) ; ce qui gêne la lecture est corrigé (présentation seulement : aucun chiffre ne change).
- **Contrôles** : le calcul entier depuis un code enregistré ; la revue de la description (mêmes paires, mêmes
  couleurs, registre complet) ; aucune mention du hasard dans les pages vivantes ; les tests.

**Fait M-96 (2026-12-14).** Calcul entier depuis le code enregistré `e8dd780` (29 minutes, dont 667 s pour le
calcul principal, contre 1 242 s avant) ; revue : 42 contrôles justes sur 42 ; tests : 222 justes.
- **Le hasard retiré** (votre décision). Plus aucune colonne, barre, note ni phrase qui compare au hasard dans les pages
  vivantes : le matériau, la porte, la couverture, les racines, l'accueil, l'état ; dans l'analyse, la typologie, la sorte
  des mots, la seconde lecture, le mot seul au milieu, le dégradé, les parties communes, les squelettes, les cadres, le
  réseau, les règles, le catalogue, les classes, les cadres courts, les cases. Les exemples « tirés au hasard » sont
  « tirés au sort ».
  - Le calcul ne fait plus les tirages du recensement et de la porte. La surgénération (étape 7, M-29), qui ne mesurait
    que la réussite des règles contre celle du hasard, n'est plus calculée ; sa page est rangée aux archives. « Tous les
    chiffres » (l'ancien accueil) n'est plus refait : une archive datée.
  - Reste dans le code, sans être montré ni rien choisir : les marques internes des règles, des classes, des squelettes,
    des cases, et la part « attendue » des صيغ. À retirer quand ces pages seront refaites dans l'analyse.
  - La règle 7 de `CLAUDE.md` est réécrite : aucun résultat n'est présenté comme significatif ; on décrit et on compte.
    Un contrôle nouveau dans la revue : « le hasard retiré » (seuls le registre des décisions et les archives le nomment).
- **Même base et même racine distinguées** (défaut, M-96 (1)) : orange pour la même base (codes 1 et 2 du comparateur :
  une lettre ou un pronom change), violet pour la même racine (code 3 : une autre صيغة). Segments : 7 236 et 6 995
  couples ; 5 853 et 5 759 paires (1 635 ont les deux). Versets : 25 049 et 21 437 couples.
- **L'ordre inverse** (défaut, M-96 (2)). Paires marquées (segments ; versets) :
  - (a) la règle de M-95 : 876 ; 3 458 ;
  - (b) tout couple qui en croise un autre : 8 949 ; 28 989 ;
  - (c) le texte ne peut pas garder ses mots identiques dans l'ordre : 6 863 ; 23 160 ;
  - (d) toutes les inversions, pour toutes les places : 6 533 ; 21 896 ;
  - (f) deux voisins qui échangent leur place : 774 ; 1 423 (1 230 et 2 292 mots marqués, côté A).
  - (a) et (f) n'ont que 144 paires en commun en segments : 732 paires de (a) sont des mots éloignés, pris dans deux
    propositions ; (f) en gagne 630, dont des inversions célèbres que (a) ne voyait pas : 15:1 / 27:1
    (`ٱلْكِتَٰب و قُرْءَان` / `ٱلْقُرْءَان و كِتَاب`), 3:129 / 5:40 (`يَغْفِر لِمَن يَشَاء و يُعَذِّب مَن يَشَاء` et
    l'inverse), 18:54 / 39:27 (`لِلنَّاس`), 2:3 / 14:31 (`يُنفِقُون`), 23:97 / 23:98 (`رَبّ أَعُوذ بِكَ` / `أَعُوذ بِكَ رَبّ`).
  - Ce que sont les voisins de (f), en segments (versets) : deux mots 106 (169), un mot et une suite 130 (297), deux
    suites 161 (165), avec un couple de même base ou de même racine 377 (792).
  - **Écart au protocole** : la règle (f) n'était pas dans le protocole. Elle est née de la lecture des exemples des règles
    (b) à (d), surtout faites de petits mots qui reviennent (و، مَا، مِن، فِى، لَا) à des places sans lien ; elle est
    mesurée sur les mêmes paires, à côté des autres, et appliquée par défaut seulement.
  - **Limite vue** : deux couples de même base ou de même racine voisins peuvent s'échanger par simple rencontre
    (13:14 / 16:20 : `لَهم بِشَىْء` / `شَيْـٔا و هُم`). Page « Essai M-96 » : des exemples gagnés, perdus, et par sorte.
  - Paramètre `description.ordre_inverse` : `voisins` (M-96) ou `places_uniques` (M-95).
- **La présentation** (aucun chiffre ne change) :
  - la police arabe : Sakkal Majalla (installée sous Windows), plus nette que Traditional Arabic pour le texte uthmani, et
    plus grande ; Amiri, prévue jusqu'ici, n'est pas installée ;
  - la navigation allégée (des liens simples, l'étage courant souligné) ; les tableaux à filets horizontaux, les nombres
    alignés à droite ;
  - les mots arabes pris dans une phrase en français sont isolés : les nombres voisins ne s'inversent plus (« même صيغة
    34 % » s'affichait « même 34 صيغة % ») ;
  - la légende des couleurs en un bandeau ; « place non unique » en pointillé léger au lieu d'un cadre ;
  - le registre : chaque ligne en deux colonnes (la place et le nombre de paires ; le texte), les lignes sans paire en
    gris, les renvois discrets ; les deux textes d'une paire séparés par un filet ; la page d'entrée en vignettes de
    sourates (le tableau complet replié) ;
  - la page de la porte refaite (un tableau des portes, deux graphiques des seules paires) ; la page des racines sans les
    comparaisons à l'attendu.
- **Ce qui paraît inutile**, proposé sans rien supprimer (M-96 (3)) : la page « Porte » (elle répète le tableau du
  matériau) ; dans la couverture, les sondes « par bases » et « par racines » (elles ne trouvent plus rien depuis M-46) et
  les lignes « par vue » ; la page « Revue de la description » (M-93), aux archives. Deux autres questions : la marque
  « place non unique » visible ou au survol (M-96 (4)) ; le nom des sourates, lu dans le fichier KFGQPC dont la licence
  n'est pas déclarée (M-96 (5)).
- Corrections en route : la revue lisait le registre d'après l'ancien balisage (corrigé) ; la page d'essai rangeait mal
  « deux mots » et « un mot et une suite » quand les deux mots touchaient une suite (corrigé avant le calcul entier).

### M-97 — Votre remarque : `شَىْء / يَشَاء` et `ٱلسَّمَاء / ٱلسَّمَٰوَٰت` (2026-12-15)
Remarque de l'auteur : « شيء / يشاء rejoint السماء / السموات, ils ont la même logique ; normalement ils sont ensemble ».
- **D'accord.** Avec les seules notions du document, les deux couples sont « même racine, autre صيغة » : ils sont tous deux
  en violet. Ma phrase de M-96 qui présentait `يَشَاء / شَىْء` comme un lien plus faible était un jugement, pas une
  description ; elle est retirée de la page d'essai (code `ccfb1f9`, page refaite seule, 55 s).
- Ce qui les distingue (le nombre pour l'un, le passage d'un nom à un verbe pour l'autre) demanderait des catégories du
  الصرف que la description n'emploie pas (règle 4) ; l'écart d'une صيغة à l'autre se lira dans le volet des صيغ (M-86).

### M-98 — Votre remarque : le mot de même racine pris loin de la partie commune (2026-12-15, protocole fixé avant le calcul)
Remarque de l'auteur, sur 2:62 / 3:114 (segments) : « ءَامَنُوا est en couleur avec يُؤْمِنُون, alors que ءَامَن, de la même
racine, est collé à la partie commune et n'a pas de couleur ; le problème revient souvent ».
- **Constat (reproduit).** Le comparateur (`pairs.compare`) place les mots seuls niveau par niveau (identique, même base,
  même racine), mais il lit les mots de A **de gauche à droite** : chaque mot prend son meilleur partenaire au passage, et
  ce partenaire n'est plus libre pour un mot de A placé plus loin. `ءَامَنُوا` (3e mot de A) prend donc `يُؤْمِنُون` avant
  que `ءَامَن` (11e, juste avant `بِٱللَّه و ٱلْيَوْم ٱلْـَٔاخِر و`) soit lu. Les واو seules ont le même défaut : dans cet
  exemple, les trois واو du début de A vont chercher des واو de B placées après la partie commune, et les deux واو de la
  fin de A restent seules.
- **Règle proposée (« proche »).** Toujours niveau par niveau (identique, puis même base, puis même racine), mais à chaque
  pas on prend, parmi **tous** les couples encore libres de ce niveau, celui qui est le mieux placé, puis on recommence :
  1. d'abord un couple qui garde l'ordre entre ses voisins déjà alignés (comme avant) ;
  2. puis le plus proche d'un couple déjà aligné du même côté (le moins de mots entre eux, dans A et dans B) ;
  3. puis la place relative la plus semblable dans les deux textes (comme avant).
  Les « voisins déjà alignés » sont lus sur les couples alignés qui gardent l'ordre (la plus longue suite en ordre) : un mot
  seul aligné à rebours ne décide pas de la place des autres. Rien d'autre ne change : les suites de mots identiques
  d'abord, aucun seuil, aucune notion nouvelle.
- **Portée.** La règle sert à la description (les couleurs du registre, l'ordre inverse) : paramètre
  `description.alignement` (`proche`, ou `ordre_a`, l'ancienne lecture). La porte garde son alignement : le matériau
  (les paires) ne change pas. Qu'elle le prenne aussi est une question pour l'auteur (M-98 (1)).
- **Mesures, avant tout défaut :** sur toutes les paires (segments, versets), le nombre de paires dont les couleurs
  changent, et en quoi (un couple de même base ou de même racine déplacé, gagné ou perdu ; un mot seul déplacé ; une واو
  déplacée ; la marque ⇄ gagnée ou perdue) ; pour la porte, le nombre de paires du matériau dont le nombre de zones
  changerait (seulement une indication : les paires qui entreraient ne sont pas cherchées). Graphiques, et des exemples
  tirés au sort (graine 98), en couleur avant et après. L'exemple de l'auteur est un test.

#### Fait M-98 (2026-12-15)
- **Règle appliquée** (paramètre `description.alignement: proche` ; `pairs.compare(..., choix="proche")`) : niveau par niveau
  (identique, même base, même racine), entre deux couples déjà alignés qui gardent l'ordre (la plus longue suite en ordre),
  le **plus grand nombre de couples dans l'ordre** ; à nombre égal, ceux qui sont **le plus près d'un couple aligné** (le
  moins de mots entre eux, dans A et dans B ; le début et la fin des textes ne comptent pas comme voisins ; sans voisin du
  tout, la place relative la plus semblable). Les couples qui restent (ils croisent) sont placés ensuite un à un, le mieux
  placé d'abord. La porte garde l'ancienne lecture (`ordre_a`).
- **Écart au protocole** : la règle du protocole (un couple à la fois, le plus proche d'abord) a été mesurée puis changée deux
  fois avant le calcul entier, après lecture des exemples :
  1. prendre un seul couple à la fois bloque parfois un meilleur ensemble (2:10 / 10:4 : la و du début de A allait à la و de
     `و عَذَاب أَلِيم`, et `لَهم` devait alors croiser) → d'abord le plus grand nombre de couples dans l'ordre ;
  2. la distance comptée comme « le même nombre de mots depuis le voisin dans A et dans B » faisait de la fin du texte un
     voisin et y attirait des و → le moins de mots entre le couple et la partie commune, comme dans votre remarque.
  Les deux essais intermédiaires ne sont pas gardés ; les tests ont l'exemple de l'auteur et 2:10 / 10:4.
- **Mesures** (segments ; versets) :
  - paires qui changent : 3 443 sur 29 443 (11,7 %) ; 19 651 sur 40 063 (49,1 %) ;
  - ce qui change : une و seule 2 595 ; 14 966 — un mot seul partagé 705 ; 7 630 — un couple de même base ou de même racine
    572 ; 5 039 (toujours déplacé : jamais gagné ni perdu) — une suite de mots identiques 0 ; 0 — la marque ⇄ 58 ; 349 ;
  - le nombre de mots alignés et de couples de même base ou racine ne change dans aucune paire (152 842 et 14 231 en
    segments ; 332 710 et 46 486 en versets) : seules les places changent ;
  - l'ordre inverse (règle « voisins ») : 774 paires (1 221 mots) en segments ; 1 438 paires (2 305 mots) en versets ;
  - la porte, si elle prenait le nouvel alignement (paires d'aujourd'hui) : moins de zones 251 ; 1 895 — autant 27 902 ;
    30 759 — plus 1 290 ; 7 409. Les zones en plus viennent surtout d'un mot désormais placé contre la partie commune
    (2:13 / 2:91 : `كَمَا` avec `بِمَا` juste à côté, et non plus avec un `بِمَا` éloigné), qui coupe autrement les écarts.
  - Une و seule peut encore être alignée à rebours quand il n'en reste pas d'autre (dans 2:62 / 3:114, la و avant
    `ٱلصَّٰبِـِٔين`) : c'est le reste des couples qui croisent, comme avant.
- **Calcul entier** depuis `42e3af8` (32 minutes) ; 42 contrôles justes sur 42. Page « Essai M-98 » (étage des paires) :
  votre exemple avant et après, les comptes, trois graphiques, des exemples tirés au sort (graine 98) avant et après.
- **À trancher** : M-98 (1) la règle ; M-98 (2) la porte.

### M-99 — Votre question : la typologie des mots couvre-t-elle tous les cas ? Recenser d'abord la composition des mots d'un segment (2026-12-18, constat ; rien de changé)
Question de l'auteur : « la typologie des mots est-elle englobante (par exemple même base + un pronom en plus + une lettre
en plus) ? Je veux recenser tous les cas propres à un segment avant de le penser dans la comparaison avec un autre ».
- **Constat : non.** Le comparateur donne trois codes pour deux mots de même base, et la nature en prend un seul trait :
  `pairs.code` (1 : une lettre ou un pronom en plus ; 2 : les deux mots ont un pronom) ; `formes.nature_o2` (un pronom d'un
  seul côté → « un pronom en plus », sinon « une lettre en plus » ; code 2 → « un autre pronom »). Couples de même base
  en segments (tels que montrés dans le registre) :
  - une lettre seule 3 321 ; un pronom seul 2 490 ; un autre pronom seul 972 ;
  - **cas mêlés, cachés** : un pronom en plus **et** une lettre 224 (`ٱلرَّسُول / رَسُوله`, `فَقَال / قَالُوا`) ; un autre
    pronom **et** une lettre 71 (`يُخْرِجهم / لِيُخْرِجكُم`) ;
  - **mal nommés** : 158 couples rangés « un autre pronom » alors que le pronom est le même et qu'une lettre s'ajoute
    (`أَقِيمُوا / فَأَقِيمُوا`, `رَسُوله / بِرَسُوله`).
  (Compte rapide, sur les drapeaux « a une lettre collée » et « a un pronom » de l'annotation ; à refaire proprement.)
- **Ce que l'annotation permet** : chaque mot y est découpé en lettres collées avant (ف، ب، ل، ك، س، أ… et l'article),
  base, pronom collé après (avec sa personne). La composition de chaque mot peut donc être recensée seule, segment par
  segment, sans comparaison ; la comparaison de deux mots devient alors la différence case par case (avant, base, après),
  qui couvre tous les cas par construction.
- **Questions avant le protocole** (A_TRANCHER, M-99) : l'article ٱل est-il une lettre collée ? les terminaisons du verbe
  que l'annotation marque comme pronoms (`قَالُوا`, `يَعْلَمُون`) sont-elles des pronoms ? quelles sorties pour le recensement.

### M-99 (suite) — Vos réponses ; le recensement de la composition des mots : protocole (2026-12-18, fixé avant le calcul)
Réponses de l'auteur : **l'article ٱل est une lettre collée** (comme ف ou ب) ; **les terminaisons du verbe que l'annotation
marque comme pronoms sont des pronoms collés** (`قَالُوا` = `قَال` + pronom). Les deux sont déjà ce que fait la base :
rien ne change dans l'existant.

**Protocole.** Exploratoire et descriptif : un mot à la fois, puis un segment à la fois ; **aucune comparaison** entre deux
segments (elle viendra ensuite, case par case). Seules notions : lettre, base, pronom, racine (règle 4). Formes telles
qu'écrites ; la واو de conjonction est un mot à part (D-02) ; `../data/raw` lu seulement.
1. **La composition d'un mot**, lue dans le découpage de l'annotation (déjà lu pour la base) : trois cases,
   **avant** (les lettres collées devant la base, dans l'ordre : ف، ب، ل، ك، س، أ، ٱل…), **base**, **après** (le ou les
   pronoms collés, avec leurs lettres ; et toute autre lettre collée après la base que l'annotation sépare, notée à part).
   Le **schéma** d'un mot : base seule ; avant + base ; base + après ; avant + base + après ; avec le nombre de lettres
   avant et de pronoms après (un verbe peut porter deux pronoms : `أَنذَرْتَهم`).
2. **Le recensement sur tout le Coran** : tous les schémas rencontrés, avec leur nombre de mots et des exemples ; toutes
   les suites de lettres avant (`فَ`، `بِ`، `فَبِ`، `ٱل`، `لِل`…) ; tous les pronoms après ; les mots à racine et sans racine
   à part. Rien n'est regroupé à l'avance : la liste est celle que donne le texte.
3. **Un segment** (segments souples ; versets à côté) : chaque segment écrit avec ses mots coupés en trois cases ; son
   profil (combien de mots de chaque schéma) ; les segments rangés par profil.
4. **Sorties** : `tables/composition_mots.csv` (un mot par ligne, sa référence, ses trois cases, son schéma),
   `tables/composition.json`, et une page « La composition des mots » (étage du matériau) : le catalogue, des graphiques,
   des segments tirés au sort (graine 99) écrits case par case. Chaque compte renvoie aux références.
5. **Contrôle** : pour chaque mot, avant + base + après redonne la forme écrite (sinon il est listé, avec sa raison).

#### Fait M-99 (2026-12-18) : la composition des mots
- `etude/composition.py` (étape du calcul entier ; page « Composition des mots », étage du matériau) ; tables
  `composition_mots.csv` (un mot par ligne) et `composition.json`. Contrôle : les 86 968 mots (sans la basmala écrite avant
  les sourates, qui n'a pas d'annotation) se recomposent tous ; les lettres des cases, dans l'ordre écrit, redonnent la forme.
- **Vingt schémas**, tous ceux que donne le texte : base seule 50 390 (57,9 %) ; base + 1 pronom 16 758 ; 1 lettre avant
  + base 12 583 ; 1 lettre avant + base + 1 pronom 3 649 ; 2 lettres avant + base 1 099 ; base + 2 pronoms 988 ; base +
  autre après 598 ; 1 lettre avant + base + autre après 432 ; 1 lettre avant + base + 2 pronoms 233 ; 2 lettres avant +
  base + 1 pronom 103 ; puis dix schémas rares (de 67 mots à 1), jusqu'à 4 lettres avant et 3 pronoms.
- **Avant la base** : ٱلْ / ٱل 7 475, فَ 2 655, لَ 2 275, بِ 2 024, لِ 1 101, بِ ٱلْ 365, يَٰ 360, هَٰ 305, أَ 286, كَ 258…
  **Après** : وا 3 366, هم 2 729, ه 2 391, ون 2 248, كُم 1 738, نَا 1 622…
- **Ce que l'annotation coupe et qui surprend** (rien n'est changé ; question M-99 (1)) : le يَٰ de `يَٰأَيُّهَا` et le هَٰ
  de `هَٰذَا` sont des lettres collées avant ; le لِ ك de `ذَٰلِك` et le نّ de `لَتَجِدَنَّهم` sont « autre après » ;
  `لِلَّه` est لِ + ل + base.
- Un segment souple porte de 1 à 8 schémas différents (le plus souvent 2 à 4) ; la part de ses mots qui ne sont pas
  « base seule » va de 0 à 100 % (le plus souvent 20 à 70 %).
- **Suite proposée** (M-99 (2)) : la comparaison de deux mots, case par case (avant, base, après : même, autre, en plus),
  qui donne tous les cas par construction et remplace les quatre natures « تشابه » d'aujourd'hui.

### M-100 — Votre demande : revoir toute la typologie des mots ; le mot tel qu'écrit ; le mot seul et le mot comparé (2026-12-18, proposition, rien calculé)
Demande de l'auteur : revoir toute la typologie des mots, pas seulement la base. Deux questions : (a) travailler sur le
mot tel qu'il figure dans le texte contredit-il les trois cases de M-99 ? (b) la typologie change-t-elle entre un segment
seul et un segment comparé ?
- **(a) Pas de contradiction, à une condition.** L'unité reste le mot écrit (règle 3) : il n'est jamais coupé pour être
  aligné ni privé de ses lettres ; deux mots sont d'abord comparés entiers (même forme ou non). Les trois cases sont une
  **lecture** du mot écrit, lue dans l'annotation (une source citée, pas le texte), qui sert seulement à dire **en quoi**
  deux mots écrits se ressemblent. La condition : ne jamais comparer une case seule à la place du mot, ni compter une
  ressemblance de cases comme une partie commune.
- **(b) Oui : deux typologies, la seconde bâtie sur la première.** Seul, un mot a des propriétés (sa racine ou non, sa
  composition, sa place, sa répétition dans le segment). Comparé, il entre dans une relation avec un autre mot (ou n'a pas
  de vis-à-vis). La relation se lit case par case à partir des deux compositions : rien de nouveau n'est inventé.
- **Revue de la typologie d'aujourd'hui (14 natures, M-58)** :
  - les quatre natures تشابه ne gardent qu'un trait (cachés ou mal nommés : M-99) ;
  - les trois natures اختلاف (« deux mots à racine », « à racine / sans racine », « deux sans racine ») ne regardent pas
    les cases : `فَٱتَّقُوا / فَٱعْبُدُوا` partagent فَ et وا, `لَهم / بِهم` partagent le pronom ; cela ne se voit pas ;
  - ajout ou retrait, remplacement inégal, déplacement décrivent des **places**, pas des mots : ils restent, à part ;
  - le mot nom propre (« nom » dans l'annotation) est rangé « sans racine » sans être nommé.
- **Proposition** (à valider avant tout calcul ; A_TRANCHER M-100) :
  1. **Le mot seul** : forme écrite ; racine (à racine, sans racine, nom propre) ; composition (avant, base, après :
     M-99) ; dans son segment, répété ou non (M-71).
  2. **Deux mots face à face** (un couple aligné) : d'abord la forme (même forme ou non) ; sinon trois cases :
     **base** (même base ; même racine, autre base ; autre racine ; sans racine des deux côtés…) ; **avant** et **après**
     (même ; autre ; en plus d'un côté ; rien des deux côtés). Tous les cas viennent par construction ; les natures
     تشابه et اختلاف d'aujourd'hui en sont des regroupements.
  3. **Un mot sans vis-à-vis** (relations de place, inchangées) : ajout ou retrait (d'un mot, de plusieurs), remplacement
     inégal, déplacement.

### M-101 — Votre question : pourquoi « base », et pas seulement la racine et les صيغ ? (2026-12-18, question, rien changé)
- **Ce qu'est la base ici** : la forme écrite sans ses lettres collées avant et sans ses pronoms collés après (lue dans le
  découpage de l'annotation). Le mot est entré dans le projet pour un besoin technique (le comparateur, D-16 : « même
  base », `ربي / ربك`), puis validé aux portes (M-46, M-47) ; en M-52, il est posé que **une صيغة est ici une base**.
  Ce sont donc deux noms pour une même chose : « base » est mon nom technique, صيغة est le vôtre.
- **Proposition (M-101)** : ne plus dire « base » ; trois notions seulement, celles de votre travail : **le mot tel qu'il
  est écrit** (la forme), **la صيغة** (le mot écrit sans ses lettres collées ni ses pronoms collés), **la racine**. La
  typologie de M-100 se lit alors : même forme ; même صيغة (seules les lettres collées ou les pronoms changent) ; même
  racine, autre صيغة ; autre racine. Le calcul ne change pas ; seuls les mots des pages, des tables et des légendes
  (« même base » → « même صيغة »).
- **Deux limites à dire** : (1) c'est la صيغة **écrite**, pas le وزن du صرف (règle 4) : `ءَالِهَة / ءَالِهَتنَا` font deux
  صيغ parce que la ة s'écrit ت devant le pronom, et `لِلَّه` n'a pas la صيغة de `ٱللَّه` (votre règle de M-52 : une صيغة
  écrite autrement est une autre صيغة) ; (2) un mot sans racine (`لَهم / بِهم`) n'a pas de صيغة au sens du الصرف : ce
  qui reste une fois ôtés lettres et pronoms (ل, ب) serait appelé de même, faute d'autre notion.

### M-102 — Votre correction : la forme est la صيغة ; la racine est une abstraction ; « base » gardé comme catégorie d'analyse (2026-12-18, décision de l'auteur)
Réponse de l'auteur à M-101 : « la forme = الصيغة ; le Coran (pour les mots à racine) n'est fait que de صيغ, le mot tel qu'il
est écrit ; la racine est une abstraction (l'ensemble des صيغ) ; garder le terme base comme catégorie d'analyse, pour les
mots à racine et sans racine ».
- **M-101 était faux** et l'égalité posée en M-52 (« une صيغة est ici une base ») aussi : la صيغة est le mot écrit, pas
  ce qui reste une fois ôtés lettres et pronoms. M-101 est retirée.
- **Les notions, désormais** : la **forme = la صيغة** (le mot tel qu'il est écrit, la seule chose qui est dans le texte) ;
  la **racine** = l'ensemble des صيغ qui la portent (une abstraction) ; la **base** = une catégorie d'analyse, pour tous
  les mots (à racine ou non) : la صيغة sans ses lettres collées ni ses pronoms collés, qui regroupe des صيغ.
- **Conséquences** (rien changé avant votre accord, A_TRANCHER M-102) :
  1. les mots : deux mots différents sont toujours deux صيغ ; le violet « même racine, une autre صيغة » doit dire
     « même racine, autre base » ; l'orange « même base » reste ; la typologie de M-100 se lit : même صيغة ; même base ;
     même racine, autre base ; autre racine ;
  2. les comptes : la page « Les racines » et le volet des صيغ (M-52, M-86) comptent comme صيغ les **bases** distinctes
     d'une racine ; avec votre définition, l'ensemble des صيغ d'une racine est l'ensemble de ses **formes écrites**, et la
     base devient un niveau entre les deux (une racine → ses bases → ses صيغ). Ces comptes sont à refaire.

#### M-102 : mise en œuvre (accord de l'auteur, « oui les deux », 2026-12-18 ; protocole fixé avant le calcul)
1. **Les mots** : partout où « صيغة » voulait dire la base, écrire « base » : « même racine, une autre صيغة » → « même
   racine, autre base » (légende, survol, natures de la typologie, pages, tables : le libellé de nature
   `même racine : une autre صيغة` devient `même racine : une autre base`) ; « même صيغة » → « même base ». La décision M-52
   (« une صيغة écrite autrement est une autre صيغة ») se lit désormais « une base écrite autrement est une autre base ».
   Les pages et entrées d'archives ne sont pas réécrites (elles gardent leur date).
2. **Les comptes de « Les racines »** : la structure ne change pas (une racine → ses bases → ses formes écrites) ; ce qui
   s'appelait « صيغ » d'une racine s'appelle « bases », et les **صيغ** d'une racine sont ses formes écrites distinctes
   (déjà relevées). Par racine : occurrences, صيغ, bases ; la part de la صيغة la plus fréquente et la part de la base la
   plus fréquente. Les substitutions des paires : « même base » ou « autre base ». Graphiques : la distribution des
   racines par nombre de صيغ et par nombre de bases.
3. Aucun chiffre de la description (paires, couleurs) ne change ; contrôle : la revue reste à 42 sur 42.

#### M-102 (suite) : le nom arabe de la base (2026-12-18, décision de l'auteur)
« On garde الجذع pour base. » La catégorie d'analyse « base » s'écrit **base (الجذع)** à sa première mention dans les
pages (légende des couleurs, page « Les racines », composition des mots) ; « base » reste dans le texte courant.

### M-103 — La typologie des mots en trois niveaux : protocole (2026-12-18, accord de l'auteur « fais la typologie », fixé avant le calcul)
M-100 acceptée, lue avec les notions de M-102 : la **صيغة** est le mot écrit ; la **racine** l'ensemble de ses صيغ ; la
**base (الجذع)** une catégorie d'analyse. Les trois cases d'un mot sont celles de M-99 (avant, base, après). Description
seulement ; aucune comparaison au hasard ; formes telles qu'écrites (D-02).
1. **Le mot seul** (Coran entier ; par segment) : sa racine (à racine, nom propre, sans racine : l'annotation les
   distingue), son schéma (M-99), et s'il revient tel quel dans son segment (répété ou non).
2. **Deux mots face à face** : chaque couple aligné des paires de la description (alignement de M-98), et chaque mot
   remplacé par un mot dans un trou (opération « un mot pour un mot » du comparateur). Le type d'un couple :
   - **même صيغة** (même forme) ; sinon trois cases :
   - **la base** : même base ; même racine, autre base ; autre racine (deux mots à racine) ; un mot à racine et un sans
     racine ; deux mots sans racine, autre base ; (les noms propres comptent avec les mots sans racine, nommés à part) ;
   - **avant** et **après** : même ; autre ; d'un seul côté ; rien des deux côtés. Les cases sont comparées par leurs
     lettres (sans les signes : `ٱلْ` et `ٱل` sont la même case).
   Tous les types rencontrés sont comptés, sans regroupement fixé à l'avance ; la table d'avant (les natures تشابه et
   اختلاف de M-58) est mise en face, pour voir ce qu'elle cachait.
3. **Un mot sans vis-à-vis** : les relations de place de M-58 (ajout ou retrait, remplacement inégal, déplacement),
   reprises telles quelles de la table de la typologie.
- **Sorties** : `tables/typologie_mots_<découpage>.csv` (un couple par ligne : paire, places, les deux صيغ, les trois
  cases), `tables/typologie_mots.json`, une page « Typologie des mots » (étage de l'analyse) : les trois niveaux, des
  graphiques, des exemples tirés au sort (graine 103), en couleur. La page de la typologie (M-58) n'est pas changée avant
  votre lecture.
- **Contrôles** : chaque couple aligné a un type ; un couple « même صيغة » a ses trois cases égales ; un couple de même
  base selon le comparateur a sa case « base » égale.

#### Fait M-103 (2026-12-18) : la typologie des mots en trois niveaux
- `etude/typologie_mots.py` (étape du calcul entier ; page « Typologie des mots », étage de l'analyse, après la
  typologie des paires) ; tables `typologie_mots_souple.csv`, `typologie_mots_aya.csv`, `typologie_mots.json`.
- **Le mot seul** : 86 968 mots ; à racine 50 268 (57,8 %), sans racine 35 878 (41,3 %), nom propre 822 ; 10 163
  reviennent tels quels dans leur segment. Le tableau des schémas (M-99) par sorte de mot.
- **Deux mots face à face** : 159 240 couples en segments (342 097 en versets), dont 138 611 (286 224) deux fois la même
  صيغة. Les autres, case base (segments ; versets) : même base 6 118 ; 20 429 — même base, écrite autrement 1 118 ; 4 620
  — même racine, autre base 6 995 ; 21 437 — autre racine 4 122 ; 6 307 — à racine / sans racine 1 151 ; 2 007 — deux
  sans racine 1 125 ; 1 073. Avec les cases avant et après : **77 types** en segments, 78 en versets, tous comptés.
- **Écart au protocole** : une case de base est ajoutée, « même base, écrite autrement » (la base est la même mais ses
  lettres changent, sans lettre collée ni pronom de plus) : l'alif du تنوين (`عَذَاب / عَذَابا`) et le ى écrit ي devant
  un pronom (`فِى / فِيهَا`, `عَلَى / عَلَيكُم`). Sans elle, ces couples se lisaient « même base, rien avant, rien après »,
  ce qui cachait la différence.
- **Ce que cachaient les natures d'avant** (segments) : « une lettre en plus » regroupe 12 types (dont 417 où la lettre
  est autre, pas en plus, et 234 alifs du تنوين) ; « un pronom en plus » 11 types (dont 768 ى / ي, 215 avec aussi une
  lettre) ; « un autre pronom » 10 ; « même racine, autre base » 16.
- **Un mot sans vis-à-vis** : repris de la typologie (paires de segments) : ajout ou retrait d'un mot sans racine 2 370,
  d'un mot à racine 3 588, de plusieurs mots 9 163 ; un mot contre plusieurs 7 027 ; plusieurs contre plusieurs 19 029 ;
  déplacement d'un mot 5 348, de plusieurs 2 661.
- Contrôles : chaque couple a un type ; tout couple de même base selon le comparateur a la case base « même base » (0
  écart). Tests : `tests/test_m103.py`.
- **À trancher** : M-103 (1) les natures de la typologie des paires (M-58) remplacées par ces types ?

### M-104 — Votre proposition : les حروف comptés seulement quand ils sont ancrés (2026-12-18, discussion, rien calculé)
Proposition de l'auteur : un حرف (un ou plusieurs) ne compte que s'il est dans un جزء qui se répète, ou collé à un mot qui
se répète (du même côté) ; sinon il ne compte pas ; les حروف deviennent alors un objet d'étude à part.
- Mon avis : favorable ; la règle réunit M-14 (mots fréquents dans une structure commune), M-24 (mots surveillés), M-87
  (mot seul au milieu), M-96 (la واو seule, un lien) en un principe : un حرف compte s'il est ancré. Le risque (perdre une
  vraie متشابهة qui tient à un حرف : `تَجْرِى مِن تَحْتهَا` / `تَجْرِى تَحْتهَا`) est évité par « collé à un mot qui se répète ».
- **Questions avant le protocole** (A_TRANCHER M-104) : (1) un حرف = tout mot sans racine, ou seulement les حروف au sens
  strict (sans les pronoms, démonstratifs, relatifs) ? (2) un جزء fait seulement de حروف est-il une ancre ? (3) « du même
  côté » : le حرف touche le mot répété (juste avant ou juste après) dans son texte, et une chaîne de حروف collés compte
  entière ? (4) la واو seule suit la même règle.
- Proposition : mesurer d'abord (حروف qui sortent, paires de la porte, formes), sans rien changer par défaut.

### M-105 — Vos choix sur M-103 (1) et M-104 (2026-12-18)
- **M-103 (1) : oui**, les natures de la typologie des paires sont remplacées par les types de la typologie des mots.
  **Protocole** : les sept natures « un mot pour un mot » (تشابه 4, اختلاف 3) deviennent les six relations de la case base
  de M-103 : تشابه = même base ; même base, écrite autrement ; même racine, autre base — اختلاف = autre racine ; un mot à
  racine et un sans racine ; deux mots sans racine. Les natures de place (ajout ou retrait, remplacement inégal,
  déplacement) restent. Le détail avant / après de chaque couple est dans la page « Typologie des mots » ; la page de la
  typologie y renvoie. L'alignement de la typologie (celui de la porte) ne change pas : seules les natures sont relues.
  La page « Mots » (M-61, les lettres qui changent) suit les mêmes six natures. Calcul entier ; revue à 42 sur 42.
- **M-104, vos choix (vous tâtonnez ; rien de calculé)** : (1) plutôt (b), les حروف au sens strict, avec la distinction
  (avis demandé) ; (2) un جزء fait seulement de حروف ne compte pas ; étudier les حروف à part et faire des ponts avec
  l'analyse « comme des projections dans le dessin industriel » (avis demandé) ; (3) un حرف compte s'il touche le mot
  répété ; dans un جزء répété, il compte ; une chaîne de حروف collés compte ; des حروف partagés des deux côtés comptent
  (s'ils touchent ou sont pris dans ce qui se répète).

#### Fait M-105 (2026-12-18)
- Les natures « un mot pour un mot » de la typologie des paires sont les six relations de la case base (M-103) ; les
  natures de place restent. `formes.nature_mots` ; la page de la typologie renvoie à la typologie des mots pour avant et
  après. La page « Mots » (M-61) suit les six natures. Treize natures au lieu de quatorze.
- Calcul entier depuis `831aad9` (35 minutes) ; 42 contrôles justes sur 42 ; 233 tests justes (sur `29e6fbc` ; la
  correction `831aad9` rétablit une constante effacée par erreur dans `typologie_mots`, testée seule).
- Les branches `mutashabihat` et `v2-reconstruction` sont sur GitHub (jusqu'ici, seule `main` l'était).

### M-104 (suite) — Vos choix ; la mesure : protocole (2026-12-18, fixé avant le calcul)
Choix de l'auteur : (1) (b), les حروف au sens strict ; un mot qui porte un pronom collé est un اسم (`لَكُم`, `بِه`,
`إِنّهم`) ; `مَن`, `مَا` conditionnels ou interrogatifs sont des أسماء, comme dans le الصرف ; (2) un جزء fait seulement de
حروف n'ancre rien ; les حروف seront étudiés à part, dans une discussion séparée, avec des ponts ensuite ; (3) un حرف compte
s'il se répète **avec** le mot dans les deux segments ; la même base ancre ; la même racine est mesurée à part.
1. **Un حرف** : un mot sans racine, sans pronom collé, que l'annotation range parmi les particules (ni pronom, ni
   démonstratif, ni relatif, ni adverbe de temps ou de lieu, ni nom, ni اسم فعل), et qui n'est pas un اسم شرط ou استفهام
   (مَن، مَا، مَاذَا، أَيْن، أَيْنَمَا، كَيْف، مَتَى، أَنَّى، أَيّ، أَيَّان، كَم، مَهْمَا، حَيْثُمَا, lus sans signes, avec leurs
   lettres collées). La واو seule est un حرف.
2. **Un حرف compte** (vue des mots) s'il est aligné à un حرف identique, et que, dans les deux textes, une chaîne de حروف
   alignés identiques, consécutifs des deux côtés, le relie à une **ancre** du même côté : un mot qui n'est pas un حرف,
   aligné, identique (variante A) ou de même base (A, défaut) ; variante B : aussi de même racine.
3. **Mesures** (segments, versets ; alignement de la description, M-98) : mots des paires, حروف, حروف alignés, حروف
   comptés (A, B) et laissés à la vue des حروف ; par paire : les mots communs avant et après ; les paires dont plus rien ne
   reste en commun hors des حروف ; les حروف laissés, par sorte (aligné sans ancre ; non aligné : en plus, remplacé) ; les
   حروف les plus laissés. La porte n'est pas refaite : son effet est une question pour après.
4. **Page** « Essai M-104 » : graphiques ; exemples tirés au sort (graine 104), le registre en couleur où les حروف laissés
   sont barrés ; votre cas `تَجْرِى مِن تَحْتهَا / تَجْرِى تَحْتهَا`. Rien n'est changé par défaut.

#### Fait M-104 : la mesure (2026-12-18)
`etude/essai_m104.py` (étape du calcul entier ; page « Essai M-104 », étage des paires) ; tests `tests/test_m104.py`.
- **Les حروف des paires** (les deux textes) : segments 213 378 sur 712 989 mots (29,9 %) ; versets 608 397 sur 2 085 510.
  Règle A (ancre : identique ou même base), segments (versets) :
  - comptés 68 824, 32 % (111 316, 18 %) ;
  - alignés identiques mais sans ancre 47 512, 22 % (172 986) ;
  - alignés à un mot d'une autre forme 4 430 (18 145) ;
  - sans vis-à-vis, en plus ou remplacés 92 612, 43 % (305 950).
  Règle B (la même racine ancre aussi) : 70 468 au lieu de 68 824 en segments (+1 644) ; 113 182 en versets (+1 866).
- **Dans les paires** : 13 264 paires de segments sur 29 443 (45 %) perdent au moins un حرف partagé ; 562 n'ont plus aucun
  mot commun hors des حروف (114 en versets) : leur place dans le matériau serait à revoir (la porte n'est pas refaite).
  Mots alignés (côté A) : 152 842 avant, 125 293 après en segments ; 332 710 et 230 462 en versets.
- **Les plus laissés** à la vue des حروف (segments) : و 59 359, مِن 14 310, لَا 13 130, فِى 9 089, مَا 6 682, إِلَّا 4 767,
  أَن 3 992, عَلَى 3 462, إِنّ 3 281…
- Votre cas `تَجْرِى مِن تَحْتهَا / تَجْرِى تَحْتهَا` : le مِن d'un seul côté va à la vue des حروف, comme prévu.
- **À trancher** : M-104 (1) la règle A ou B ; (2) l'appliquer à la description (couleurs) et à la porte (le matériau
  change ; 562 paires de segments à revoir).

### M-106 — Deux listes pour juger la règle des حروف (2026-12-20, demande de l'auteur ; protocole fixé avant le calcul)
Sur les paires de la description (alignement M-98), avec la définition du حرف de M-104 :
1. **Les paires qui ne diffèrent que par des حروف** : tous les mots qui ne sont pas des حروف, des deux côtés, sont alignés
   à un mot identique ; ce qui diffère n'est fait que de حروف (en plus, en moins, remplacés). Compte et liste.
2. **Les paires qui n'ont en commun que des حروف** (562 en segments, 114 en versets, M-104) : la liste entière, en
   couleur, avec le moule commun (la suite des حروف partagés).
Page « Listes M-106 » (étage des paires) ; peut devenir une entrée à part. Rien n'est appliqué.

#### Fait M-106 (2026-12-20)
`etude/listes_m106.py` (étape du calcul entier ; page « Listes M-106 », étage des paires).
- **Paires qui ne diffèrent que par des حروف séparés** : 95 en segments, 13 en versets. Surtout و (77) et إِنّ (45) :
  `إِنّ ٱللَّه عَلَى كُلّ شَىْء قَدِير / و ٱللَّه عَلَى كُلّ شَىْء قَدِير`, `ٱلْحَمْد لِلَّه رَبّ ٱلْعَٰلَمِين / و ٱلْحَمْد لِلَّه…`.
  En comptant aussi les حروف collés devant la base (même base, seule la case avant change : `فَأَقِيمُوا / أَقِيمُوا`) :
  41 paires de plus en segments, 9 en versets.
- **Paires qui n'ont en commun que des حروف** : 562 en segments, 114 en versets, toutes listées. Les moules les plus
  fréquents (segments) : `و … مَا … إِلَّا` 188, `و … مَا … مِن` 92, `و` seul 36, `و … لَا … و … لَا` 31, `لَا … و … لَا` 29.
- À noter : les lettres isolées d'ouverture (`الٓر`) sont des particules pour l'annotation, donc des حروف ici.

### M-107 — Vos décisions sur les حروف (2026-12-20)
- **(1) La trace : oui.** Dans la vue des mots, la place où un حرف diffère reste marquée par un repère (sans le حرف), qui
  renvoie à la vue des حروف : la « ligne de rappel » des projections.
- **(3) Les paires qui n'ont en commun que des حروف : une entrée à part** (les structures de حروف ; 562 en segments, 114 en
  versets, M-106).
- **(2) Règle A ou B : réexpliquée, pas encore tranchée.** Exemples réels où seule B compte le حرف (segments) :
  `فِى ٱلسَّمَاء / فِى ٱلسَّمَٰوَٰت` (94 fois), `و يُقِيمُون / و أَقَامُوا`, `إِلَّا ٱلْفَٰسِقِين / إِلَّا ٱلْفَٰسِقُون`,
  `إِنّ لِلَّه / إِنّ ٱللَّه`. Lien avec l'étude des racines : B prend la racine (l'ensemble des صيغ) comme ce qui se répète ;
  c'est la lecture que vos jugements de M-83 ont choisie 38 fois sur 40 (une place de même racine est une place commune).

### M-108 — Règle B ; la porte, la description et la vue des حروف : protocole (2026-12-20, accord de l'auteur « on opte pour B, tu continues sur 4-5-6 », fixé avant le calcul)
**Règle B** (M-104, décision) : un حرف est commun s'il est aligné à un حرف identique et relié, dans les deux textes, du même
côté, par une chaîne de حروف communs, à un mot commun qui n'est pas un حرف : identique, de même base ou de même racine.
Les autres حروف (partagés sans ancre, en plus, remplacés) appartiennent à la vue des حروف ; dans la vue des mots, ils ne
sont ni communs ni une différence, mais la place d'un حرف qui diffère garde un repère (M-107).
**4. La porte avec la règle (essai d'abord)**. Chaque porte est relue dans la vue des mots :
- porte 1 : les mots comptés comme avant, sauf qu'une forme حرف ne compte que si l'une de ses occurrences est ancrée ;
- portes 2 et 3, courte : les zones sont comptées sans les opérations faites seulement de حروف ; les mots identiques
  comptés sont les mots pleins identiques et les حروف ancrés ; « le plus long texte » est compté sans les حروف non
  ancrés ; une paire qui n'a plus de zone (identique hors des حروف) passe la porte 2 ;
- échelle (bases, racines) : même compte, sans les حروف non ancrés.
Une paire du matériau reste si elle passe au moins une porte relue ; les paires qui n'ont aucun mot plein commun vont à
l'entrée « structures de حروف ». Des paires peuvent **entrer** : candidats des portes 2 et 3 cherchés sur les textes sans
leurs حروف, puis relus. Mesures : paires qui sortent, qui entrent, par porte ; exemples (graine 108).
**5. L'application** (si l'essai ne montre rien d'inattendu ; paramètre `huruf: B`, l'ancienne lecture restant possible) :
la porte relue ; la description : un حرف non ancré n'est plus coloré, un repère « ◦ » marque la place d'un حرف qui diffère
(au survol : le حرف) ; l'entrée « Structures de حروف » (étage des paires) avec ses paires.
**6. La vue des حروف** (matériau pour votre discussion séparée) : pour chaque paire, les حروف de chaque texte, chacun avec
sa sorte (commun ancré, partagé sans ancre, en plus, remplacé) et son **pont** : la place et le mot plein qu'il touche ;
les حروف collés devant la base (case avant de M-99) à part. Catalogue : les remplacements (حرف → حرف), les ajouts, par
fréquence, avec exemples. Page « La vue des حروف ».
Contrôles : la revue à 42 sur 42 ; chaque حرف d'une paire a une sorte ; les paires du matériau sont celles de la porte
relue.

#### Fait M-108 (2026-12-20)
Code `01010fe` ; calcul entier 42 sur 42 ; tests 241 verts. Module commun `etude/huruf.py` (qui est un حرف, l'ancre,
la vue des mots).
- **(5) La description** (paramètre `description.huruf: B`) : un حرف non ancré n'est plus en couleur ; il est en gris
  pointillé (le repère de M-107 ; au survol : « vue des حروف »). Segments : 142 910 حروف en gris sur 213 378 ; versets
  495 215. La porte et le matériau ne changent pas.
- **(3) L'entrée « Structures de حروف »** (étage des paires) : les 562 paires de segments (114 en versets) qui n'ont en
  commun que des حروف, rangées par moule, toutes.
- **(6) « La vue des حروف »** (étage des paires) ; table `vue_huruf_<d>.csv`, un حرف par ligne avec sa sorte et son pont.
  Segments : en plus 90 673 ; commun (ancré) 70 468 ; partagé sans ancre 45 868 ; aligné à une autre forme 4 430 ;
  remplacé 1 939. Ponts : 83 002 touchent un mot commun, 130 376 un mot qui diffère. Remplacements les plus fréquents :
  `لَا / فَلَا` (221 dans les deux sens), `و / إِنّ` (205), `إِنّ / يَٰأَيُّهَا` (60).
- **(4) Essai de la porte relue** (rien d'appliqué ; page « Essai M-108 ») :
  segments, sur 29 443 paires : 24 155 restent, **4 726 sortent**, 562 vont aux structures de حروف, **4 561 entrent** ;
  versets, sur 40 063 : 30 659 restent, 9 290 sortent, 114 structures, 1 589 entrent.
  Les sorties viennent surtout de la porte 1 (2 891) : des paires qui atteignaient 4 mots comptés grâce à des suites de
  حروف (`و لَا`, `و مَا`) ; parmi elles, des formules comme `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا … و لَا …`. Les entrées sont
  surtout par l'échelle (bases 2 422, racines 1 014) : des paires dont les mots pleins se ressemblent, que les حروف
  séparaient (`قُل أَطِيعُوا ٱللَّه و ٱلرَّسُول / و أَطِيعُوا ٱللَّه و رَسُوله …`).
  Limite : une paire à 2 mots comptés qui gagnerait deux حروف ancrés à des mots de même racine n'est pas cherchée.
- **À trancher** : M-108 (1) appliquer la porte relue (le matériau perd 4 726 paires de segments et en gagne 4 561) ?

#### M-108 : correction de l'essai de la porte ; pourquoi des paires يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا sortent (2026-12-20, question de l'auteur)
- **Défaut corrigé** : en retirant les opérations faites de حروف avant de compter les zones, un حرف pris dans une zone
  de mots la coupait en deux (`لَا` dans `… لَا تَقُولُوا رَٰعِنَا …`) ; la porte 2 relue rejetait alors à tort. Les zones se
  comptent maintenant sur le comparateur, sans les seules zones faites de حروف (`huruf.zones_des_mots`, test ajouté).
  Chiffres refaits : segments 24 259 restent, **4 622 sortent**, 562 structures, **5 082 entrent** ; versets 30 776,
  9 173, 114, 2 334.
- **Les paires de la formule** : 2 147 paires du matériau commencent des deux côtés par `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` ;
  60 sortiraient (105 avant la correction). La formule fait 3 mots ; la porte 1 demande 4 mots comptés ; le 4ᵉ était un
  حرف partagé sans mot commun (`و لَا تَتَّبِعُوا / و لَا تَمُوتُنّ`). Avec la règle, ce `و لَا` va à la vue des حروف.
- **La cause générale** : les seuils de la porte (M-13 à M-20 : 4 mots comptés, 3 identiques, la moitié du plus long)
  ont été fixés en comptant les حروف ; relus sans eux, ils sont plus sévères d'un mot environ. Exemple en porte 2 :
  `و إِنّ رَبّكَ لَهُو ٱلْعَزِيز ٱلرَّحِيم / و هُو ٱلْعَزِيز ٱلرَّحِيم` (la و initiale comptait comme 3ᵉ mot identique).
- **À trancher, M-108 (1) reformulée** : (a) la porte garde l'ancienne lecture (elle trouve ; la règle ne touche que la
  description) ; (b) la porte prend les deux lectures ensemble : rien ne sort, 5 082 paires de segments entrent
  (proposition de Claude : M-16, la porte dit quelles paires on examine, elle ne conclut rien) ; (c) la porte relue
  seule.

#### M-108 : seconde correction de l'essai de la porte (2026-12-20, question de l'auteur « une paire qui ne passe pas la porte 1 peut-elle passer la porte 2 ? »)
Oui : la porte est l'union de ses portes (1, 2, 3, bases, racines, courte) ; une paire sort seulement si elle n'en passe
aucune. Mais l'essai lisait encore mal la porte 2 : un `و لَا` partagé sans ancre restait un couple du comparateur ; il
séparait la partie qui diffère en deux zones, ou faisait croiser deux couples (opération O3, refusée par la porte 2). Un
حرف non ancré n'étant ni commun ni une différence, le comparateur est maintenant relu sans ces couples
(`huruf.sans_huruf_libres`, test ajouté). Chiffres refaits : segments 24 280 restent, **4 601 sortent**, 562 structures,
**6 954 entrent** (dont 3 108 par la porte 2) ; versets 30 823, 9 126, 114, 3 994. Paires de la formule
`يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` qui sortent : **17** en segments (60 avant) ; elles partagent la formule et un mot isolé
(`ٱللَّه`), donc deux zones, et 3 mots comptés.

### M-109 — La porte : les deux lectures ensemble (2026-12-20, décision de l'auteur « les deux ensemble » ; protocole fixé avant le calcul)
- **Troisième correction de l'essai, avant d'appliquer** : la relue était plus large que la porte. La porte 2 demande
  aussi le même début et la même fin (au moins 3 mots à eux deux : « tout le reste identique et à la même place ») ; la
  porte 3, deux mots consécutifs communs ; l'échelle, 4 mots comptés écrits par bases ou par racines. La relue suit
  maintenant ces définitions. **Contrôle** : relue sans la règle (aucun حرف), elle redonne les 29 443 paires du
  matériau, chacune par sa porte, et aucune des 51 190 autres candidates ne passe. Chiffres de l'essai, segments :
  23 769 restent, 5 112 sortiraient (relue seule), 562 structures, **5 178 entrent** ; versets : 30 723, 9 226, 114,
  **3 582** entrent. Paires de la formule `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` : 18 sortiraient (relue seule), 1 154 entrent.
- **La règle de la porte** (paramètre `porte.huruf: B`) : une paire entre si elle passe l'ancienne porte, **ou** la porte
  relue sans les حروف non ancrés. Rien ne sort. Une paire nouvelle prend la porte relue qu'elle passe, dans l'ordre de
  l'ancienne porte (1 et 2, puis 3, puis l'échelle, puis courte) ; sa fiche est faite sur la vue des mots ; elle est
  marquée `lecture : sans حروف` (colonne de `fiches_<d>.csv`).
- **« À vérifier »** : inchangé dans sa définition (M-20, M-50 : les paires de la seule porte 3 au sous-type A3, un ajout
  ou un retrait seul). Les 121 paires de segments (2 en versets) restent ; s'y ajoutent les paires nouvelles de la seule
  porte 3 au sous-type A3 (mesure : 4 en segments, 0 en versets). Les nouvelles A4, A5 de la porte 3 vont dans
  « variation » (M-50 ; 828 en segments, 56 en versets). Mesure à part : dans la relue seule, sur les 121, 77 passent
  encore la porte 3, 33 aucune porte, 11 sont des structures de حروف.
- L'essai M-108 compare désormais la relue à l'ancienne porte (paires sans la marque `sans حروف`).
- **Écarts au protocole M-109, dits ici** (constatés au premier calcul entier, arrêté à l'étape « répétition ») :
  (1) la fiche d'une paire nouvelle lit le **texte entier**, comme toutes les autres (zones, contenu, type, forme) ;
  seule son entrée se décide dans la vue des mots. Sans cela, le type (A2 : la clôture change) et la forme de la
  typologie se contredisaient. (2) **Défaut prudent** : les paires « sans حروف » ne construisent pas les familles
  (paramètre `porte.familles_huruf: false`, comme les paires de l'échelle, M-46) ; les familles restent celles
  d'avant (735 groupes ; avec elles, 708 groupes et un plus grand groupe de 2 046 textes au lieu de 1 724). Question
  M-109 (1). (3) Le contrôle de la répétition contre l'essai M-79 ne lit que les paires de l'ancienne porte.

#### Fait M-109 (2026-12-20)
Code `fb8f8e2` ; calcul entier 42 sur 42. La porte prend les deux lectures ensemble (`porte.huruf: B`) :
- **segments : 34 987 paires** (29 443 de l'ancienne porte, toutes gardées, + **5 544** « sans حروف » : porte 2 3 021,
  porte 3 1 191, racines 546, courte 278, porte 1 273, bases 235) ;
- **versets : 43 666 paires** (40 063 + **3 603** : porte 2 2 611, porte 1 648, racines 182, porte 3 73, bases 49,
  courte 40).
- **« À vérifier »** : 134 paires en segments (les 121 d'avant + 13 nouvelles de la seule porte 3, au sous-type A3) ;
  3 en versets (2 + 1).
- Les familles ne changent pas (défaut prudent, question M-109 (1)). L'essai M-108 compare la relue seule à l'ancienne
  porte : 5 544 paires entrent, ce qui est le compte de la porte (contrôle).

### M-110 — Le segment seul ; les familles et les paires nouvelles (2026-12-20, discussion, rien appliqué)
**Le segment seul** (M-109 bis, réflexion de l'auteur sur la structure du segment, l'« x dans une équation » de M-68 (5)).
Décisions de l'auteur : (1) **les constantes sont les حروف** (définition de M-104) ; (3) **une page « Le segment seul »**,
description sans comparaison. (2) **La variable X : l'auteur hésite** ; idées proposées pour l'aider (voir la
conversation) : X parmi les termes seulement (la répétition des حروف est celle du moule) ; X d'un mot ou d'une suite ;
X par la forme, puis une seconde lecture par la racine ; deux sortes de répétition (le moule qui revient, le terme qui
revient) ; répétition au contact ou à distance. Proposition : la page montre les lectures côte à côte, sur les mêmes
segments, avant tout choix.

**Les familles et les 5 544 paires nouvelles (M-109 (1))** : mesure, segments (pas de hasard ; des comptes) :
| réponse | paires qui construisent | groupes | noyaux | plus grand groupe | textes dans un groupe |
|---|---|---|---|---|---|
| A : non (défaut actuel) | 7 956 | 735 | 1 026 | 1 724 | 3 782 |
| B : oui | 9 428 | 707 | 1 050 | 2 057 | 4 057 |
| C : la lecture sans حروف seule (les nouvelles construisent ; les anciennes qui ne passent que grâce aux حروف, 1 619 dans la vue des familles, n'en construisent plus) | 7 809 | 794 | 1 056 | 1 397 | 3 771 |
Textes dont le groupe change par rapport à A : B 2 555, C 2 727 (sur un peu plus de 4 000).

### M-111 — Familles C ; la page « Le segment seul » : protocole (2026-12-20, décisions de l'auteur, fixé avant le calcul)
Décisions : « pour la variable x : d'accord pour ta proposition ; d'accord aussi pour la réponse C ; tu prépares la page
segment seul ».
**1. Les familles : réponse C** (paramètre `porte.familles_huruf: relue`). Construisent les familles (vue « variation »,
M-46, M-50 inchangés) les paires qui passent la porte relue sans les حروف non ancrés : les nouvelles (« sans حروف ») et
les anciennes qui la passent aussi ; les anciennes qui n'entrent que grâce aux حروف restent dans le matériau, comme
ponts. Chaque fiche porte la marque `relue` (oui / non, colonne de `fiches_<d>.csv`). Page « Familles : avant et
après les حروف » (étage des familles) : comptes A et C (groupes, noyaux, plus grand groupe, textes rangés), les familles
d'avant qui se séparent et celles qui se rejoignent (les plus grandes, avec leurs textes), graphiques.
**2. La page « Le segment seul »** (description, sans comparaison ; segments souples, puis versets en comptes).
Chaque texte distinct est écrit comme une formule :
- **constantes** : les حروف (définition M-104, sans paire : un mot sans racine, sans pronom collé, rangé parmi les
  particules, ni اسم شرط ou استفهام) ; **termes** : les autres mots ;
- **le moule** : la suite des constantes, chaque suite de termes consécutifs écrite `[·]` ;
- **X, lecture (a)** : les unités répétées dans le texte (méthode M-71, les plus longues d'abord, sans chevauchement :
  suite de 2 mots ou plus, ou mot seul, jamais la واو seule) qui contiennent au moins un terme ; lettres X, Y, Z… ;
- **le moule répété** : les unités répétées faites seulement de constantes (`و لَا … و لَا`), marquées à part, pas des X ;
- **lecture (a + c)** : en plus, une racine qui revient sous une autre forme dans le texte (termes hors des X, racine de
  l'annotation), écrite `⟨racine⟩` ;
- pour chaque X : **au contact** (deux places voisines) ou **à distance**.
Comptes : textes avec un X (a), avec une racine qui revient (a + c), avec un moule répété ; moules les plus partagés
(nombre de textes qui ont le même moule) ; exemples de l'auteur (6:12, 64:1, 16:35) et exemples tirés au sort (graine
111). Table `segment_seul_<d>.csv` (texte, références, formule (a), formule (a + c), moule, X, moule répété).
Rien d'autre ne change.

#### Fait M-111 (2026-12-20)
Calcul entier 42 sur 42 (code `13487e2`).
- **Familles, réponse C** (`porte.familles_huruf: relue`) : chaque fiche porte la marque `relue`. Segments : 23 769
  anciennes paires passent la relue, 5 674 non (elles restent dans le matériau, comme ponts), 5 544 nouvelles.
  Familles : **794 groupes** (735 avant), **1 056 noyaux** (1 026), **plus grand groupe 1 397 textes** (1 724), 3 771
  textes rangés (3 782) ; 101 familles d'avant se séparent, 35 familles d'aujourd'hui en rejoignent plusieurs. Versets :
  497 groupes (480), plus grand 124 (116). Page « Familles avant / après les حروف » (étage des familles).
- **« Le segment seul »** (étage du matériau) ; table `segment_seul_<d>.csv`. Segments (9 567 textes, 82 459 mots dont
  22 052 constantes) : un X (lecture a) dans 1 013 textes, dont 11 au contact ; une racine qui revient sous une autre
  forme dans 1 666 textes, dont 1 332 sans X ; un moule répété dans 747 ; 1 271 textes sans aucune constante ; 3 190
  moules différents, dont 639 partagés par deux textes ou plus. Versets (6 056) : X 1 608, racine 2 043, moule répété
  1 040. X les plus fréquents : `ٱللَّه` 129 textes, `مَا` 113, `ٱلَّذِين` 44 ; moules répétés : `مِن` 296, `لَا` 131,
  `فِى` 69, `و لَا` 62. Vos exemples : 64:1 `يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض` (X = `مَا فِى`) ; 16:35 X =
  `مِن دُونه مِن شَىْء`, moule répété `و لَا` ; 6:12 sans X.

### M-112 — Les paires qui n'ont en commun qu'une formule (2026-12-21, question de l'auteur sur 2:282, rien changé)
L'auteur : le segment de 2:282 « n'a rien à voir avec les autres segments qui font paires avec lui ». Constat : 129
paires touchent 2:282 ; 88 viennent du segment `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا إِذَا تَدَايَنتُم بِدَيْن …`, qui partage avec
les autres segments de l'appel la seule formule `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` (porte 2 : même début de 3 mots, le reste
en une zone).
**Mesure** (segments ; paires du matériau dont tout ce qui est aligné est un seul bloc de mots identiques, qui est une
formule de M-48, et qui fait moins de la moitié du plus long texte) : **5 572 paires** (16 % du matériau), sur **964
formules** et 2 661 textes ; 10 formules en font 42 %, 100 en font 73 % ; `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` seule : 1 038
paires entre 89 textes ; 2:282 : 69 de ses 129 paires. Elles sont dans la vue « formule » : elles ne construisent pas les
familles ; elles chargent le registre.
**Vos jugements passés** sur ces paires : 33 « oui », 1 « non », 1 « incertain » (M-31, M-48 bis, M-63, M-67 ; par
exemple M-67 n° 12, 14, 77 : deux appels `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا` suivis de tout autre chose). Une règle qui les
retirerait contredirait ces « oui ».
**Propositions** (à trancher, M-112 (1)) : (a) une liste à cocher, par formule plutôt que par paire ; (b) la formule comme
objet : ces paires ne sont plus montrées une à une ; chaque texte renvoie à sa formule, qui liste tous ses textes ; rien
n'est retiré du matériau ; (c) (b), avec une liste des formules pour garder en paires celles que vous choisissez.
- **Correction (2026-12-21)** : l'auteur parlait du segment `و لَا يُضَارّ كَاتِب و لَا شَهِيد` (2:282). Ses 8 paires
  (porte 3 : 4:89, 10:26, 20:119, 35:20, 35:21, 41:34, 49:11, 49:12) n'ont en commun que `و لَا … و لَا …` : aucun mot
  plein. Ce sont des **structures de حروف** (M-107) : 562 paires en segments (461 dans la vue « variation », 90
  « formule », 11 « à vérifier »), 114 en versets ; aucune ne passe la porte relue (marque `relue` : non), donc aucune ne
  construit les familles (réponse C), mais elles restent des paires du registre. Proposition, M-112 (2) : appliquer
  pleinement M-107 (3) : ces paires quittent les paires du registre et de la description et ne vivent plus que dans
  l'entrée « Structures de حروف » (rangées par moule, avec la possibilité de garder une exception) ; chaque texte garde
  un renvoi vers son moule.

### M-113 — Les structures de حروف quittent les paires (2026-12-21, décision de l'auteur « oui, qu'elles en sortent » ; protocole fixé avant le calcul)
- **La règle** : une paire de la porte qui n'a **aucun mot plein commun** (tout ce qui est aligné est fait de حروف) n'est
  pas une paire de mots ; elle quitte les paires (registre, description, typologie, familles, couverture) et devient une
  **structure de حروف** (M-107). Marque calculée à la porte, avec la relue (M-111) ; paramètre `porte.structures_a_part:
  true`.
- **Table** `structures_<d>.csv` (texte A et B, références, porte d'entrée, couleurs (règle B), moule : la suite des
  حروف partagés) ; l'entrée « Structures de حروف » la lit (rangée par moule, ancre par moule) ; la vue des حروف, les
  listes M-106 et l'essai M-108 lisent les paires et les structures ensemble.
- **Le registre** : un texte qui a des structures porte un renvoi : « moule de حروف partagé avec N textes », lien vers son
  moule dans l'entrée.
- **Contrôles** : les paires jugées par l'auteur restent toutes retrouvables (dans les paires ou dans les structures) ;
  paires + structures = la porte d'avant.
- Attendu : 562 structures en segments, 114 en versets.

#### Fait M-113 (2026-12-21)
Code `11b8bb8` ; calcul entier 42 sur 42 (dont « paires jugées toujours présentes », structures comprises). Segments :
**34 425 paires** + **562 structures de حروف** (= 34 987, la porte d'avant) ; versets : 43 552 + 114. Tables
`structures_<d>.csv` ; l'entrée « Structures de حروف » les lit, rangées par moule ; le registre renvoie de chaque texte à
ses moules. Restent à faire : la suite de tests entière sur ce code, la vérification des pages dans le navigateur.

### M-114 — Le segment seul : la lecture (a + c), une entrée à part (2026-12-21, décisions de l'auteur ; protocole fixé avant le calcul)
L'auteur : « pour le segment seul je préfère la lecture a+c. je veux qu'il y ait une entrée indépendante pour l'étude du
segment seul ».
- **M-111 (1) tranchée** : la formule d'un segment est la lecture **(a + c)** : ce qui revient tel quel (X, Y, Z…) et la
  racine qui revient sous une autre forme (`⟨racine⟩`). La page ne montre plus qu'une formule ; la lecture (a) reste une
  colonne de la table (traçabilité). Rien d'autre ne change : mêmes X, mêmes racines, mêmes chiffres. La seconde moitié
  de la question (le moule répété `و لَا … و لَا`, propriété du moule et non un X) garde son défaut et reste posée.
- **Entrée à part** : « Le segment seul » quitte l'étage « Le matériau » et devient un étage du niveau 1, entre « Le
  matériau » et « Les paires ». Sa ligne de chiffres : textes avec quelque chose qui revient (X ou racine).
- La description de l'entrée « Structures de حروف » est mise à jour (M-113 : ce ne sont plus des paires).
- Contrôle : les chiffres de `segment_seul.json` sont les mêmes qu'avant (souple : X 1 013, racine 1 666, dont 1 332 sans
  X, moule répété 747).
- Question de l'auteur sur le registre (pourquoi le segment `و لَا يُضَارّ كَاتِب و لَا شَهِيد` y reste) : le registre
  montre la sourate entière, segment par segment ; un segment sans paire y est une ligne grise (178 dans la sourate 2).
  Proposition, M-114 (1) : le garder (lecture continue de la sourate), ou retirer les lignes sans paire.

### M-115 — Les paires « formule seule » montrées par leur formule (2026-12-21, décisions de l'auteur ; protocole fixé avant le calcul)
L'auteur : « pour M-114 (1) on garde ces lignes comme elles sont. […] le moule répété est une propriété du moule plutôt
qu'un X. pour la question M-112 (1) on va essayer la solution que tu proposes (solution b) et on va voir ce qui se passe
après ».
- **M-114 (1) tranchée** : le registre garde les segments sans paire, en gris, tels quels. Rien ne change.
- **M-111 (2) tranchée** : le moule répété (`و لَا … و لَا`) est une propriété du moule, jamais un X. C'est déjà le cas
  (défaut appliqué depuis M-111). Rien ne change.
- **M-112 (1) : solution (b), à l'essai.** Une paire est « formule seule » quand, dans la vue des couleurs (alignement
  de la description) : tout ce qui est aligné est identique ; ces mots forment un seul bloc, d'un seul tenant dans les deux
  textes ; ce bloc est une formule de la table `formules_<d>.csv` (M-48) ; et il fait moins de la moitié du plus long des
  deux textes. (Définition de la mesure M-112, sur l'alignement que voit l'auteur.)
  - Rien ne sort du matériau : ces paires restent des paires (porte, description, typologie, familles, couverture
    inchangées). La description gagne une colonne `formule` (la formule, ou vide).
  - Le registre ne les montre plus une à une : chaque texte qui en a renvoie à sa formule (« formule `…` : n textes ») ;
    un texte dont toutes les paires sont « formule seule » devient une ligne grise avec ce renvoi.
  - Une page par découpage, « Les formules du registre » (`formules_registre_<d>.html`) : chaque formule, ses textes
    (avec leurs références et un lien vers leur place dans le registre), rangées par nombre de textes.
  - Paramètre `description: formules_a_part: true` (faux : le registre d'avant).
- Contrôles : le nombre de paires « formule seule » (attendu de l'ordre de 5 572 en segments, mesure M-112 sur l'ancien
  matériau ; le matériau a changé depuis, M-109, M-113) ; paires montrées + paires « formule seule » = toutes les paires
  de la description ; les paires jugées restent des paires ; 2:282 : le segment `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا إِذَا
  تَدَايَنتُم بِدَيْن …` garde seulement ses paires qui partagent autre chose que l'appel.

#### Fait M-114 et M-115 (2026-12-21)
- **M-114** (code `7e39204`) : « Le segment seul » est une entrée à part (n° 2 de l'accueil) ; la page ne montre que la
  formule (a + c) ; chiffres inchangés (souple : X 1 013, racine 1 666 dont 1 332 sans X ; 2 345 segments avec quelque
  chose qui revient). Le renvoi du registre vers le moule est isolé (`<bdi>`) : il se lisait mêlé au français.
- **M-115** (code `878039c`) ; calcul entier ; revue 44 contrôles sur 44 (le contrôle « chaque paire sous ses deux
  textes » compte à part les paires « formule seule » ; nouveau contrôle : leurs deux textes renvoient à la formule) ;
  tests verts (`tests_m115`).
  - Paires « formule seule » : **5 561** en segments (959 formules, 2 647 textes ; M-112 en comptait 5 572 sur l'ancien
    matériau), **1 848** en versets (545 formules).
  - Registre, segments : 256 textes n'ont plus que des paires « formule seule » et deviennent gris (avec le renvoi) ; en
    moyenne 10,6 → 9,2 paires par texte en paire. Les textes les plus chargés changent peu (176 → 167) : leurs paires
    partagent plus qu'une formule. Versets : 122 textes gris ; 19,3 → 19,0.
  - 2:282, l'appel `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا إِذَا تَدَايَنتُم …` : 88 paires → 19 montrées ; 62 renvoyées à
    `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا`, 7 à `يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا إِذَا`. Les 19 partagent aussi un mot de même
    racine (`فَٱكْتُبُوه` / `كُتِب`, `ٱلْكِتَٰب`) ou un mot de plus (`إِذَا`).
  - Page « Les formules du registre » (souple, versets), dans l'entrée « Les paires ».
- Reste : M-115 (1), l'avis de l'auteur sur l'essai.

### M-116 — Revue des portes et de la couverture (2026-12-22, questions de l'auteur ; protocole fixé avant le calcul ; rien ne change)
L'auteur : « est-ce qu'on peut séparer la logique du tri des حروف des autres mots ? est-ce qu'on peut fusionner les
portes 2 et "courte", j'ai l'impression qu'elles ont la même logique ? est-ce que le seuil dans la porte 3 est
indispensable ? est-ce qu'on peut séparer la logique de tri des racines, bases, formes de la logique de تطابق ? […]
l'entrée "couverture" : avec tous les changements, ses remarques restent-elles valides ? peut-on sauver des paires qui
restent en dehors du tri ? »
Essai sur les **segments souples**, matériau d'aujourd'hui (code de M-115). Rien n'est changé dans la porte. Page
« Essai M-116 », table `tables/essai_m116.json`.
1. **Les حروف.** Ce que sont les mots surveillés de la porte 1 (حروف au sens de M-104 ; autres mots sans racine ; mots
   pleins fréquents, 2 % des textes). Trois portes comparées : la porte d'aujourd'hui (les deux lectures, M-109) ; la
   relue seule (règle B : un حرف compte seulement ancré) ; une porte des **mots pleins seuls** (aucun حرف ne compte,
   même ancré ; même relue, sans ancrage). Paires gardées, perdues, gagnées.
2. **Porte 2 et porte courte.** Leurs règles côte à côte. Les paires qu'aucune porte ne peut prendre aujourd'hui : un
   texte de 2 ou 3 cases et un texte de 4 cases ou plus, une seule zone, au moins 2 mots identiques dont un mot non
   surveillé (le court inclus en entier dans le long, ou une zone remplacée) ; et les paires de deux textes courts à une
   zone que la porte courte laisse (pas de mot non surveillé identique).
3. **Le seuil de la porte 3** (au moins la moitié des mots du plus long texte identiques). La porte 3 refaite sans ce
   seuil (au plus 2 zones, au moins 3 mots identiques, deux mots consécutifs communs, textes de 4 cases ou plus) :
   paires nouvelles par tranche de part identique (0,4 ; 0,3 ; 0,2 ; 0,1 ; 0), rangées en « formule seule » (M-115),
   « structure de حروف » (M-113, aucun mot plein identique) et « autre ».
4. **Formes et تطابق, bases et racines.** Les portes 2, 3 et courte refaites avec un alignement des seules formes
   identiques (les mots de même base ou de même racine ne sont plus alignés) : paires perdues, gagnées. Le nombre de
   paires de l'échelle (bases, racines).
5. **La couverture.** Ce qui a changé depuis l'écriture de ses remarques (portes de l'échelle, porte courte, relue,
   structures, formules) ; les paires « hors du tri » qu'on pourrait sauver (2, 3 ci-dessus ; les paires de versets sans
   paire de segments).
Description et comptes seulement ; aucune comparaison au hasard.

#### Fait M-116 (2026-12-22)
Code `a5eacad`, segments souples ; rien n'est changé. Page « Essai M-116 » (entrée « Le matériau »).
1. **Les حروف.** Les mots surveillés de la porte 1 mêlent trois sortes : 123 حروف (21 396 occurrences), 338 autres mots
   sans racine (12 648 : `مَا`, `ٱلَّذِين`, `مَن`, `لَهم`, `هُو`…), 11 mots pleins fréquents (5 141 : `ٱللَّه`, 20 % des
   textes, `قَال`, `ٱلْأَرْض`, `كَان`, `قُل`…). Quatre portes : aujourd'hui **34 425** paires ; la relue seule (règle B)
   **29 313** (5 112 ne tiennent que par un حرف libre, ex. `و هُو ٱلسَّمِيع ٱلْعَلِيم` / `و ٱللَّه هُو ٱلسَّمِيع ٱلْعَلِيم`) ;
   la porte **séparée** (les حروف par l'ancrage, tout autre mot compte toujours) **38 515** (la relue + 9 202, dont
   9 021 par la porte 1 et 153 par la porte courte) ; les **mots pleins seuls**
   **12 400** (16 934 ne tiennent que par un حرف ancré, ex. `و لَا تَقْتُلُوا أَوْلَٰدكُم مِن إِمْلَٰق` / `… خَشْيَة إِمْلَٰق`).
   Effet des longueurs : 704 des 5 112 et 2 276 des 16 934 passent sous 4 cases sans leurs حروف.
2. **Porte 2 et porte courte** : la même règle (une zone, le reste identique à sa place), sur deux tranches de longueur.
   Le trou : **1 254** paires d'un texte de 2–3 cases et d'un texte de 4 cases ou plus, à une zone, n'entrent par aucune
   porte (la relue en prend 135 autres, quand le long, sans ses حروف libres, n'a plus que 2 ou 3 mots ; 297 textes courts ; 259 où le court est inclus ; 551 « formule seule » ; 180 font la moitié du plus long),
   ex. `و ٱتَّقُوا ٱللَّه` / `و ٱتَّقُوا ٱللَّه لَعَلّكُم تُفْلِحُون`. La porte 2 n'a pas de seuil : 8 298 des 9 878 paires de
   la seule porte 2 ont moins de la moitié de mots identiques (3 407 « formule seule » ; l'échelle pourrait en
   reprendre au plus 214). 77 paires de deux textes courts
   restent dehors faute de mot non surveillé identique (`و ٱتَّقُوا ٱللَّه` / `و ٱسْتَغْفِرُوا ٱللَّه`).
3. **Le seuil de la porte 3** : sans lui, **180 238** paires de plus (3 964 entre 40 et 50 % : 43 « formule seule », 1 229
   structures, 2 692 autres ; 24 851 entre 30 et 40 % ; 74 970 entre 20 et 30 %…). Des 2 692 autres, 2 232 ont
   pour plus longue suite identique 2 mots, 420 en ont 3, 40 en ont 4, aucune plus. « Deux zones au plus » ne suffit pas à
   rapprocher deux textes : une zone peut être longue, et un bloc déplacé compte pour une zone.
4. **Formes et تطابق** : les portes 1, 2, 3 et courte comptent les seules formes identiques ; l'échelle prend à part
   822 paires par bases et 1 402 par racines. Alignement des seules formes : porte des formes 28 000 → 28 203 (47
   perdues, 250 gagnées ; porte 2 −37 +363, porte 3 −57 +95, courte 0). Un mot de même base ou de même racine
   est déplacé dans 15 des 47 perdues (`و ٱللَّه خَبِير بِمَا تَعْمَلُون` / `إِنّ ٱللَّه كَان بِمَا تَعْمَلُون خَبِيرا`) et dans 66 des
   250 gagnées.
5. **La couverture** : chiffres refaits à chaque calcul entier (à jour) ; phrases dépassées : sondes (a) et (e) (2 et
   0 paires depuis l'échelle, M-46) ; (b) « n'entrent jamais dans une paire » (la porte courte en prend 391) ; rien sur la
   relue (5 544 paires), les structures (562 ; 25 textes, 166 cases, ne sont plus en paire), les « formule seule » (5 561,
   toujours des paires), ni sur le trou. (c) et (d) restent justes. Paires à sauver : 703 un court et un long (hors
   formule seule) ; 77 deux courts ; 2 692 porte 3 entre 40 et 50 % (« autre ») ; 201 paires de versets en
   « variation » sans paire de segments.
Questions M-116 (1) à (5) dans A_TRANCHER. Proposition pour (2) : une seule porte « une zone » ; quand le plus court texte a
2 ou 3 cases, la moitié du plus long est identique (toujours vrai pour deux textes courts : 2 mots sur 3) : +180, rien ne sort.

### M-117 — Une seule porte « une zone », les 201 versets, la couverture corrigée, revue critique des portes (2026-12-22, décisions de l'auteur ; protocole fixé avant le calcul)
L'auteur : « on garde la porte actuelle (avec les deux lectures ensemble) » ; fusionner les portes 2 et courte comme
proposé si les 1 254 paires ne sont pas perdues ; sauver les 201 paires ; corriger la couverture ; revoir la logique
d'ensemble des portes, dans une optique critique, avec des idées.
- **M-116 (1) tranchée** : la porte garde les deux lectures ensemble.
- **M-116 (2) : fusion.** La porte « courte » disparaît : la porte 2 est la porte **« une zone »**. Quand le plus court
  texte a 2 ou 3 cases : au moins 2 mots identiques dont un mot non surveillé, et au moins la moitié du plus long texte
  identique (toujours vrai pour deux textes courts) ; à partir de 4 cases, la règle de la porte 2 ne change pas. La fiche
  garde une marque `court`. **Correction de M-116** : « +180 » ne comptait que l'ancienne lecture ; lue dans les deux
  lectures (décision ci-dessus), la règle fait entrer 627 paires de segments (180 + 447 par la relue) et 93 de versets.
- **Rien n'est perdu** : les paires à une zone d'un texte court et d'un long qui restent dehors sont écrites dans
  `court_long_<d>.csv` et montrées dans la page Couverture. Elles n'étaient dans aucune porte avant.
- **Les 201** : une paire de versets de la vue « variation » sans aucune paire de segments est signalée dans le registre
  des segments, en tête de chacun de ses versets, avec un lien vers le registre des versets (`versets_sans_segments.csv`).
- **La couverture** : sondes (a) et (e) retirées (M-96 (3) (b), en partie), (b) récrite, relue, structures et formules dites.
- L'essai M-116 mesurait la porte d'avant : il sort du calcul entier et reste daté (code `a5eacad`).
- Contrôles : aucune paire d'avant ne sort ; les paires jugées sont toujours là ; les 201 signalées sous leurs versets.
- **Revue critique** (mesures) : chevauchement des portes ; vos jugements par porte et par part identique ; seuils de la
  porte 1 (3 à 6 mots ; fréquence 1, 2, 4 %) ; poids de la longueur.

#### Fait M-117 (2026-12-22)
Code `3cd08a4` ; calcul entier 44 contrôles sur 44, 2 620 s (3 028 avant : 11 étapes vont trois à la fois).
- **Porte « une zone »** : segments 34 425 → **35 052** (627 entrent, 180 par l'ancienne lecture et 447 par la relue ; aucune ne
  sort) ; versets 43 552 → 43 645. `و ٱتَّقُوا ٱللَّه` / `و ٱتَّقُوا ٱللَّه لَعَلّكُم تُفْلِحُون` est entrée. **964** paires à une zone d'un
  texte court et d'un long restent dehors, faute de la moitié identique (462 « formule seule ») : `court_long_souple.csv`.
- **Familles** : ces paires sont des ponts (la plus grande famille passerait de 1 397 à 1 686 textes) ; par défaut elles ne
  construisent pas les familles (`familles_court_long: false`), qui ne changent pas (794, 1 056, 1 397). Question M-117 (5).
- **Versets sans segments** : les 201 sont maintenant 195 (6 ont gagné une paire de segments) ; signalées en tête de leurs versets.
- **Couverture** : 79 % des cases en paire (segments), 88 % (versets) ; sondes (a) et (e) retirées, (b) récrite.
- **Revue critique** (page « Revue critique de la porte ») :
  - 5 737 paires sur 28 251 passent par plusieurs des portes 1, 2, 3 ; la fiche n'en nomme qu'une (sauf 1+2) ;
  - « paire » réunit un même texte qui varie (10 870), une partie commune (17 890), des mots communs sans suite de 3 mots
    (6 292 ; versets : 15 498). Vos 13 « non » : 2, 2 et 9 ;
  - porte 1 seule : 10 174 paires sur 15 830 sont juste à 4 mots comptés ; à 3 mots, la porte 1 en prendrait 65 562, à 5, 6 474.
    Ses 10 « non » ont tous moins de 40 % de mots identiques. La limite de 2 % des mots fréquents compte peu (17 690 à 18 697) ;
  - vos jugements ne portent que sur des paires prises par une porte ; 24 paires jugées sont devenues des structures (14 « oui »).
- Correction d'un chiffre donné dans A_TRANCHER avant le calcul : 6 358 et 15 505 paires de mots communs étaient ceux de la
  porte d'avant.

### M-118 — Les pages sans graphiques (2026-12-22, décision de l'auteur, faite)
L'auteur : « je veux enlever les charts de toutes les pages ». Un seul réglage, `pages.GRAPHIQUES = False` : le filtre
`sans_graphiques` ôte les dessins, leurs légendes, les barres dans les tableaux, les titres et les plis restés vides, à
l'écriture de chaque page et dans les pages déjà écrites, archives comprises. Restent : les tableaux (même teintés), les
couleurs des mots, les huit arbres de suites (du texte rangé). Les valeurs que seul un graphique montrait restent dans
`tables/`. Copie des pages d'avant : `sorties/pages_avec_graphiques_2026-12-22.zip`. La règle « graphiques à chaque essai »
est retirée de `CLAUDE.md`. « Le dégradé des vues » (M-62) n'était guère qu'une carte : la page le dit.
Tests de M-117 : 42 fichiers verts.

### M-119 — Seuls les graphiques en colonnes sortent ; la vue des paires redevient simple ; mots épars et pause (2026-12-22)
L'auteur : il ne parlait que des graphiques « qui ressemblent à des bâtiments » ; les autres reviennent. Sur M-115 (1), deux
objections : la vue des paires est de la description et doit rester simple ; « Les formules du registre » ressemble à ce qui
se fait dans l'analyse. Sur M-117 (1) : les trois sortes de paires se distingueront peut-être dans l'analyse ; ne pas
alourdir la vue. Les mots communs épars sont ceux qui posent problème ; la pause mérite d'être creusée ; le seuil est fragile,
faute de mieux.
- **M-118 corrigée** : sortent seulement les graphiques en colonnes. Reviennent : les cartes, les courbes, les points avec leur
  marge, le réseau, les barres couchées, les petites barres dans les tableaux.
- **M-115 (1) tranchée** : retour en arrière (`formules_a_part: false`). Le registre montre de nouveau toutes les paires ;
  la page « Les formules du registre » est retirée (l'analyse a déjà « Formules », M-48). La colonne `formule` reste dans la table.
- **M-117 (1) tranchée** : rien n'est écrit sur les paires du registre.
- **Mesure (protocole, écrit avant le calcul ; rien ne change dans la porte)**, segments souples :
  1. *Mots épars* : les paires de la sorte « des mots communs » (moins de la moitié identique, aucune suite de 3 mots). Pour
     chacune, l'**étendue** : le plus petit passage de chaque texte qui contient tous ses mots communs comptés (porte 1), et
     sa **densité** (mots comptés / longueur du passage), la plus faible des deux textes. Et : ces mots sont-ils dans le même
     ordre ? Vos jugements selon la densité et l'ordre. On décrit la répartition, on ne choisit pas de seuil.
  2. *Pause* : les paires de versets sans aucune paire de segments. Pour chacune : (a) une suite identique de 3 mots ou plus
     passe par-dessus une pause dans l'un des deux textes ; (b) sinon, deux segments voisins réunis (d'un côté ou des deux)
     passent la porte ; (c) sinon, la ressemblance est répandue dans le verset.
  3. *Portée* : combien de racines ont au moins une substitution dans les paires, combien n'en ont aucune ; combien
     d'occurrences de mots à racine et de حروف sont hors de toute paire.

#### Mesures M-119 (2026-12-22)
- **Mots épars** (6 292 paires de segments) : densité du passage : moins de 1/4, 543 ; 1/4 à 1/2, 1 868 ; 1/2 à 3/4, 1 740 ; 3/4 et
  plus, 2 141. Même ordre : 4 168. Troisième mesure, **ajoutée après** les deux premières en lisant les exemples : les mots
  communs non surveillés ; aucun, 2 121 ; un seul, 2 726 (à eux deux 77 %) ; deux, 1 106 ; trois et plus, 339.
- **Vos 56 jugements** sur ces paires (38 oui, 9 non, 9 incertain) ne suivent aucune des trois mesures : densité 3/4 et plus,
  9 oui et 2 non ; 1/4 à 1/2, 16 et 5 ; aucun mot non surveillé, 10 et 2 ; deux, 9 et 3. Une coupure sortirait surtout des « oui ».
- **Pause** (12 921 paires de versets sans paire de segments) : une suite de 3 mots ou plus passe par-dessus la pause, 1 106 ;
  deux segments voisins réunis passent la porte, 6 716, dont 5 047 de mots épars ; répandue dans le verset, 5 099.
- **Portée** : 50 268 occurrences de mots à racine, dont 38 916 (77 %) dans un segment en paire ; حروف : 23 231, dont 19 152
  (82 %). 1 651 racines ; 1 151 ont plusieurs صيغ ; 454 ont au moins une substitution, 697 n'en ont aucune. Dix racines font
  5 319 des 13 076 comptes « racine et paire ».
- En passant : le dessin de la couverture par sourate donnait 0 % partout (une clé mal lue) ; il est en colonnes, il ne
  paraît plus ; les chiffres de la table étaient bons.

### M-120 — Deux moteurs pour les racines et pour les حروف ; place des trois sortes ; correction sur la pause (2026-12-22, proposition)
- L'auteur propose deux moteurs : l'un pour la relation entre les paires et les racines, l'autre indépendant des paires, propre
  aux racines, sur tout le Coran ; de même pour les حروف. C'est la suite de M-49 (moteurs séparés). Rien de fait : M-120 (1).
- **Les trois sortes et les familles** (mesuré) : les familles sont faites de 5 364 paires, toutes « un même texte qui varie » ;
  aucune « partie commune » (17 890) ni « mots communs » (6 292).
- **Correction de M-119** : les 1 106 paires dont une suite passe par-dessus la pause comptaient la واو qui ouvre le segment
  suivant (`مَن يَشَاء و`, 90 fois). Avec la règle de M-48 (une واو finale ne compte pas), il en reste **386**, sur 92 suites
  différentes, surtout de courts raccords (`ٱللَّه إِنّ ٱللَّه`, 65 fois). « Les cas nets » était donc trop dire : la pause cache
  peu de suites. Ces paires sont déjà dans la description, au registre des versets. À corriger dans la page « Mots épars et pause ».

#### Fait M-119 et M-120 (2026-12-22)
Calcul entier au code `788da8f` : 42 contrôles sur 42 (44 avant : les deux contrôles des renvois vers les formules n'ont plus
d'objet), 2 732 s ; 44 fichiers de tests verts. Page « Mots épars et pause » refaite au code `a10b964`, seule touchée : 386
paires où une suite passe par-dessus la pause, 7 265 par deux segments voisins réunis, 5 270 répandues dans le verset. Aucun
graphique en colonnes dans les pages ; la page « Les formules du registre » n'existe plus.

### M-121 — Décisions sur l'analyse ; les racines en deux moteurs (2026-12-22, protocole écrit avant le calcul)
**Décisions de l'auteur** :
- M-120, les trois sortes de paires : **trois analyses séparées** (les familles ; les parties communes ; les mots épars).
- M-119 (1) : les mots épars restent des paires et ont leur propre analyse ; l'auteur demande des pistes (M-121 (1)).
- M-119 (2), la pause : rien dans la description ; peut-être dans l'analyse. **À lui rappeler quand on abordera l'analyse.**
- M-120 (1) : oui pour les racines, avec les deux précautions (un seul inventaire ; ne pas mélanger les résultats). Les حروف après.

**Protocole, racines** :
- **L'inventaire** (`etude/inventaire.py`, table `inventaire_mots.csv`) : une ligne par mot du Coran (la و mise à part, D-02),
  avec sa référence, sa صيغة, sa base, sa racine, sa sorte (racine, حرف, autre), son segment souple, sa place, le mot avant et
  le mot après **dans le segment**. Les deux moteurs, et plus tard ceux des حروف, ne lisent que lui pour compter le Coran.
- **Moteur 1, « Les racines dans le Coran »** (`ensembles.html`) : aucune paire. Par racine : bases, صيغ, sourates, toutes les
  places ; les mots avant et après ; la racine la plus proche avant et après, en sautant les mots sans racine ; la place dans
  le segment.
- **Moteur 2, « Les racines dans les paires »** (`racines_paires.html`) : quelle صيغة en face de quelle autre, lu sur les
  couleurs de la description (orange, violet), donc sur ce que le registre montre, et non plus sur l'alignement de la porte
  (`tachabuh`). Chaque compte est donné deux fois : en **paires**, et en **endroits** (mots différents du Coran), pour qu'un
  passage très répété ne pèse pas seul. Une racine qui n'a pas de face-à-face est dite « pas vue varier dans les paires ».
- Entre les deux pages, un lien seulement, aucun chiffre de l'une dans l'autre.
- Contrôles, bloquants : l'inventaire a tous les mots du corpus ; les racines du moteur 1 en font la somme exacte ; les
  face-à-face du moteur 2 sont ceux de la table de la description ; chaque endroit est une place de la même racine dans l'inventaire.
- Au passage (M-96) : la part attendue au hasard et ses marques, encore calculées dans `ensembles_racines.csv`, sont retirées.

#### Fait M-121, racines (2026-12-22)
- Moteur 1 : 1 651 racines, 50 268 occurrences, 13 797 صيغ, 7 685 bases. Moteur 2 : 454 racines avec un face-à-face, 4 651
  face-à-face différents, 11 337 endroits ; 917 racines présentes dans des paires sans face-à-face ; 280 hors de toute paire.
- Les dix racines aux paires les plus nombreuses font 41 % des paires, mais 32 % des endroits.
- Contrôles : 14 752 couples orange ou violets dans la description = 13 076 avec racine + 1 670 sans racine + 6 écartés. Les 6 :
  le comparateur dit « même base » parce que la base **s'écrit** pareil, alors qu'un seul mot porte la racine (`عَنِتُّم` /
  `عَنكُم`, `كُنَّا` / `لَكَ`, `هَادُوا` / `لَهَاد`). Défaut du comparateur (M-46), visible aussi dans le registre. Question M-121 (2).
- **Mots épars, repères pour les pistes** (exploratoire, sans protocole ; pour proposer, pas pour conclure) : rangées par leurs
  mots communs à racine, les 6 292 paires donnent 1 290 groupes de mots, dont 166 reviennent 5 fois ou plus et couvrent 4 688
  paires (75 %) ; 2 115 paires ont aussi un couple de même base ou de même racine ; 4 168 ont leurs mots dans le même ordre ; 148
  seulement ont aussi des segments voisins en paire (le contexte n'explique donc presque rien).

### M-122 — Six fausses « mêmes bases » corrigées ; les حروف en deux moteurs (2026-12-22, décisions de l'auteur, protocole avant le calcul)
- **M-121 (2) tranchée** : le comparateur ne dit « même base » que si les deux mots ont aussi la même racine, ou n'en ont ni l'un
  ni l'autre. La porte compte avec ce comparateur : quelques paires peuvent entrer, sortir ou changer de porte ; à compter.
- **M-121 (1)** : l'auteur réfléchit aux pistes pour les mots épars. Rien n'est fait.
- **M-121 (3) tranchée : les حروف, comme les racines**, sur le même inventaire (`inventaire_mots.csv`) :
  - Un حرف : la définition de M-104 (sans racine, sans pronom collé, rangé parmi les particules, ni اسم شرط ni استفهام). Une
    fiche par base (`لَا`), avec ses formes écrites (`لَا`, `فَلَا`, `أَفَلَا`…).
  - **Moteur 1, « Les حروف dans le Coran »** (`huruf_coran.html`) : aucune paire. Places, sourates, place dans le segment ; le
    mot avant et après ; la racine la plus proche avant et après ; ce qu'il touche (mot à racine, autre mot, حرف) ; les autres
    حروف qui viennent après lui dans le segment (`مَا … إِلَّا`). La même forme écrite, quand elle n'est pas un حرف ailleurs
    (`مَا`), est comptée à part.
  - **Moteur 2, « Les حروف dans les paires »** (`vue_huruf.html`, refaite) : les paires du registre seulement (les structures de
    حروف ont leur page). Par حرف : commun, partagé sans ancre, en face d'une autre forme, remplacé, en plus ; quel mot est en
    face de lui ; compté en paires et en endroits.
  - Contrôles bloquants : les حروف du moteur 1 font la somme de l'inventaire ; chaque endroit du moteur 2 est un حرف de
    l'inventaire ; les حروف non communs du moteur 2 sont, un pour un, ceux que le registre met en gris pointillé.

#### Fait M-122 (2026-12-22)
- Moteur 1 : 23 227 places, 81 حروف (bases), 130 formes écrites ; la و fait 41 % des places, les cinq premiers 68 %.
- Moteur 2 : 60 de ces حروف sont dans les paires, à 19 147 endroits ; 520 face-à-face différents. Contrôle : 168 523 حروف non
  communs = 168 523 mots en gris pointillé dans le registre (avant la correction du comparateur).
- **Nouvelle ligne** : `مَا` حرف en face de `مَا` اسم : même écriture, pas le même mot ; compté à part, et non « autre forme ».
- **Limite de l'annotation** : dans `قَلِيلا مَا تَشْكُرُون` et `قَلِيلا مَا تَذَكَّرُون`, `مَا` est حرف à un verset (7:10, 7:3) et اسم aux
  autres (23:78, 32:9, 67:23 ; 27:62, 69:42). Le registre lit le texte une fois, par sa première place ; les cinq autres endroits
  ne sont pas comptés, et la page les nomme.
- Un étage « Les حروف » dans le menu : dans le Coran, dans les paires, structures.
- **Effet de la correction du comparateur** (calcul entier à 095a529) : aucune paire n'entre ni ne sort (35 052 segments, 43 645
  versets) ; les couleurs changent dans 6 paires de segments et 14 de versets ; une paire de segments change de porte. Les
  racines dans les paires n'ont plus aucun couple écarté (13 077 avec racine + 1 670 sans = 14 747).
- 44 fichiers de tests verts ; calcul entier fini (2 643 s) ; 42 contrôles justes sur 42.

### M-123 — Les mots communs épars : les groupes, leurs équations, les racines comme variantes (2026-12-23, décision de l'auteur, protocole avant le calcul)
- **Décision** : explorer les trois pistes de M-121 (1). **Remarque de l'auteur** : la piste (c), les racines, n'est pas une piste à
  part ; c'est la variante d'un même groupe ou d'une même équation. Retenu : il n'y a donc qu'une analyse, en deux temps.
- **Matière** : les 6 292 paires de segments de la sorte « des mots communs » (`revue_portes.sorte`), lues dans la description
  (l'alignement du registre). Rien ne change dans la porte ni dans le registre.
- **L'unité** : un mot plein (pas un حرف) aligné dans les deux textes : identique, de même base ou de même racine. Elle porte le nom
  de sa **racine** ; un mot sans racine (`ٱلَّذِين`, `مُوسَى`) porte celui de sa base. Les صيغ écrites sont ses variantes (c).
- **(a) Le groupe** : l'ensemble exact des unités d'une paire. Chaque paire est dans un seul groupe. Un groupe **revient** s'il
  réunit 3 textes ou plus. À part : les paires qui n'ont qu'une seule unité (un seul mot plein en commun), ou aucune.
- **(b) L'équation d'un texte dans son groupe** : le plus petit passage qui contient toutes les unités ; les unités y sont fixes ;
  entre deux unités : rien (contact), des حروف seuls (écrits), ou `[·]` (d'autres mots). Deux niveaux : **l'ordre** des unités
  seul ; **l'équation** entière (ordre et intervalles).
- **À compter** : groupes et paires par nombre d'unités ; groupes qui reviennent ; ce que l'unité-racine réunit de plus que les mots
  identiques ; textes par ordre et par équation ; paires de même ordre, de même équation ; variantes par unité ; le même groupe
  dans les paires des deux autres sortes ; vos 56 jugements, par sorte d'équation (petit nombre : pour voir, pas pour conclure).
- **Contrôles bloquants** : la somme des paires des groupes = 6 292 ; chaque texte d'un groupe contient toutes ses unités ; chaque
  unité vient de l'inventaire des mots.
- Aucune comparaison au hasard, aucune interprétation : un groupe est un ensemble de mots, pas un thème.
- **Ajouté après un premier calcul** (dit ici, car hors du protocole) : (1) **serré** : aucun `[·]` entre les unités ; une paire est
  serrée si ses deux textes le sont. Beaucoup de paires « éparses » partagent un petit bloc de deux mots (`عَذَاب أَلِيم`) : trop
  court pour une partie commune (3 mots). (2) Les groupes qui ne reviennent pas mais **contiennent** un groupe qui revient. (3) Les
  paires que les racines font entrer dans un groupe de 2 unités ou plus (une seule unité identique, ou aucune).

#### Fait M-123 (2026-12-23)
- **(a)** 6 292 paires, 2 152 groupes. 1 154 paires n'ont qu'une unité (84 groupes). Les 5 138 autres : 2 068 groupes de 2 unités ou
  plus ; 564 reviennent (3 textes ou plus) et tiennent 3 634 paires ; les 1 504 autres groupes n'ont qu'une paire, et 928 d'entre eux
  contiennent un groupe qui revient. 551 des 564 sont aussi communs dans des paires des deux autres sortes.
- **(b)** sur ces 5 138 paires : même équation 1 943 ; même ordre, autres intervalles 1 310 ; autre ordre 1 885. **Serrées** : 1 104
  (698 de même équation).
- **(c)** 2 009 paires ont une unité dont la صيغة change ; 432 d'entre elles gardent la même équation ; 557 paires n'auraient sans les
  racines qu'une unité, ou aucune.
- **Vos 56 jugements** : serrées 12 oui, 0 non, 2 incertain ; non serrées 18, 8, 4 ; une seule unité 8, 1, 3. Même équation 13, 3, 4 ;
  autre ordre 9, 4, 1. Trop peu pour une règle, et « serré » a été ajouté après le premier calcul : un indice à vérifier.
- **Limite** : l'unité-racine réunit parfois des mots éloignés (`يَشَاء`, `شَىْء`). Dans `ٱللَّه + مَن + يَشَاء`, l'ordre les sépare.
- **Affichage du registre** (question de l'auteur) : une paire est montrée sous ses deux textes, chacun à sa première place ; aux autres
  places d'un texte répété, une ligne renvoie à la première.
- La pause est rappelée à l'auteur, comme demandé (M-119 (2)) : question M-123 (1).

#### Fin M-123 : 45 fichiers de tests verts, calcul entier à 5e384ea (2 809 s), 42 contrôles justes sur 42.

### M-124 — Les mots épars : d'abord régler ce qui pose problème (2026-12-23, décisions de l'auteur)
- **Décisions** : la pause est laissée pour après. On ne fait pas encore l'analyse des mots épars : on les décrit et on les range.
  Les paires **serrées** (1 104) ne posent pas de problème : elles iront vers les formules ou les parties communes (M-123 (2) tranchée).
  Les paires qui entrent dans un groupe ou une équation non plus. Il faut régler les autres : « un seul mot plein », et le texte
  qui sort de la logique de son groupe (43:84 dans `ٱللَّه + ٱلسَّمَٰوَٰت + ٱلْأَرْض`) ; en chercher d'autres.
- **Honnêteté de la méthode** : règle trouvée en regardant les paires (exploration), pas fixée d'avance. Rien n'est exclu : c'est un
  rangement, à juger par l'auteur.
- **Mot plein** (plus étroit que l'unité de M-123) : mot à racine ou nom propre. `ٱلَّذِين`, `مَن`, `هُم` rejoignent les حروف : des
  **constantes**. Sinon `ٱلَّذِين + ٱللَّه` passerait pour deux mots pleins.
- **L'équation commune** : la plus longue suite d'éléments dans le même ordre dans les deux textes (module `epars_problemes`).
- **Le rangement des 6 292 paires** : petit bloc 1 104 ; deux mots pleins ou plus 1 957 ; soit 3 061 (49 %) sans problème. À régler,
  3 231 : un mot plein presque seul 572 ; un mot plein dans un moule 1 234 ; un mot plein et un de même racine 296 ; deux mots pleins
  en ordre inverse 397 ; un moule sans mot plein 275 ; deux mots pleins éloignés 457.
- **La cause du deuxième problème** : le groupe de M-123 réunit des racines sans regarder l'ordre. Sur 1 639 paires d'ordre
  différent (hors petits blocs), 890 gardent deux mots pleins dans le même ordre, 383 sont en ordre inverse, 366 tombent dans les
  autres cas. Première version corrigée : elle perdait l'inversion `ٱلْأَرْض` / `ٱلسَّمَاء` de 3:5 / 43:84.
- **Limites** : (1) 335 petits blocs n'ont aussi qu'un mot plein (`ٱلَّذِين كَفَرُوا`) : ils sont gardés, alors que `فِى ٱلْأَرْض` est « à
  régler » ; (2) vos jugements (mot presque seul : 4 oui, 1 non, 2 incertain) ne soutiennent pas une exclusion sans relecture ;
  (3) 20 textes touchent 610 des 3 231 paires, presque tous par `فِى ٱلْأَرْض`.
- Vérifié : 46 fichiers de tests verts ; calcul entier à b7958f3 (2 873 s) ; 42 contrôles justes sur 42.

### M-125 — Le rangement des mots épars corrigé ; la typologie des moules ; les équations à juger (2026-12-23, décisions de l'auteur)
- **Décisions** : `فِى ٱلْأَرْض` collé va dans une liste à part ; un mot plein et une constante séparée (`ٱلَّذِين … أَعْمَٰلهم`) rejoignent les moules ;
  l'auteur juge les équations (moule à un mot plein, mot de même racine) ; les moules sans mot plein ont leur page ; les paires éloignées
  restent ; la typologie des moules a **trois** questions (de quoi, comment, où est le vide). La quatrième (« ce qui varie ») est
  retirée sur sa remarque : le moule est fixe ; ce qui varie est dans le vide.
- **Honnêteté de la méthode** : règles corrigées en regardant les paires, pas fixées d'avance.
- **Erreurs trouvées dans le rangement M-124**, à partir de 2:265 / 2:279 (S04365 : `فَإِن لَم` et `ٱللَّه` communs, mais en ordre inverse) :
  1. un seul mot commun compté comme « presque seul » : sorte à part, « un seul élément commun » ;
  2. `مَا` حرف mis en face de `مَا` اسم (503 fois) : pas le même mot, comme en M-122 ;
  3. un mot répété compté deux fois (`ٱللَّه … ٱللَّه`) : compte une fois, et ne cache plus deux mots différents ;
  4. le même mot écrit autrement (`ءَايَٰت` / `ـَٔايَٰت`, `أَوْلِيَاء` / `أَوْلِيَاؤ`, `وَلِىّ` / `وَلِيّ` : 73 cas dans le Coran ; `لِلَّه` / `ٱللَّه`)
     compté comme « même racine » : même mot ici ;
  5. `بِه` mis en face de `لَه` : la lettre de sens collée avant compte pour une constante ;
  6. un حرف جر resté seul, loin de son mot (`فِى … سَبِيل ٱللَّه`), élargissait l'équation : retiré ; ce qui est collé passe d'abord.
- **Le petit bloc** : la même équation n'est plus rangée à deux endroits. Un mot plein qui touche un mot sans racine (`ٱلَّذِين كَفَرُوا`) est un bloc,
  partout : 280 paires y entrent ; 26 en sortent, qui n'avaient pas deux mots pleins communs (`و ٱلْأَرْض و مَا طَحَىٰهَا`).
- **Le nouveau rangement** : petit bloc 1 358 ; deux mots pleins ou plus 2 393 (dont 463 « éloignées ») ; soit 3 751 (60 %) sans question. À juger
  1 255 (moule 1 028 en 339 équations ; même racine 227 en 164). Liste à part 639 (collés 518, un seul élément 121). Ordre inverse 426. Sans mot plein 221.
- **Contrôle bloquant ajouté**, écrit sans l'équation : deux mots pleins différents dans le même ordre des deux côtés ⇔ la paire est
  « deux mots pleins » (ou un petit bloc). Il a trouvé 8 erreurs que je n'avais pas vues, corrigées.
- **Rien ne sort encore du registre** : la sortie se fera une fois, après les jugements.
- **Limites** : (1) sept paires de la liste à part avaient été jugées par l'auteur : 5 oui, 1 non, 1 incertain ; (2) la nature de `مَا` vient de
  l'annotation, dont on connaît cinq places incohérentes (M-122) ; (3) l'erreur 4 existe aussi dans les couleurs du registre : question M-125 (2).

### M-126 — Le même mot écrit autrement : une seule base, partout (2026-12-23, décision de l'auteur, règle avant le calcul)
- **M-125 (2) tranchée : oui, corriger aussi le registre.** Une seule fonction, `pairs.base_commune`, lue par tous les moteurs : la hamza qui
  change de chaise (`أَوْلِيَاء` / `أَوْلِيَاؤهم`, `ءَايَٰت` / `بِـَٔايَٰت`, `إِذَا` / `أَءِذَا`), ى / ي devant une terminaison (`وَلِىّ` / `وَلِيّا`), `إِبْرَٰهِـۧم` / `إِبْرَٰهِيم`,
  `لِلَّه` = لِ + `ٱللَّه`. Le texte affiché ne change pas ; la page « Composition des mots » garde l'annotation telle quelle.
- **Erreur de M-125 reconnue** : `لِلَّه` / `ٱللَّه` y était annoncé corrigé, et ne l'était pas. Le corpus écrit la شدّة avant la فتحة, mon code l'inverse ;
  le test, écrit à la main, avait le même défaut. Les tests lisent maintenant les vrais mots du corpus.
- **Effet sur les bases** : 7 929 bases distinctes deviennent 7 826 ; 90 bases en réunissent plusieurs. La liste a été relue en entier.
- « Même base » demande aussi la même racine dans les natures et dans la typologie des mots (comme dans le comparateur, M-122).
- **Effet sur les mots épars** : deux mots pleins ou plus 2 431 (2 393) ; petit bloc 1 358 ; moule 1 032 (1 028) ; même racine 192 (227) ; ordre inverse 423
  (426) ; collés 518 ; un seul élément 121 ; sans mot plein 217 (221).
- **Question de l'auteur : `قَبْلهم` / `قَبْلكَ`, où le mettre sans la quatrième question ?** Mesure : dans 1 021 paires éparses sur 6 292, un mot du moule
  change par son bord : une lettre collée avant (560 fois), un pronom ou une terminaison après (462), les deux (59), l'écriture
  seule (47). Proposition M-126 (1) : le mot reste fixe par sa base, et son bord est un petit vide : `مِن قَبْلـ▢`. C'est une réponse de plus à la
  troisième question (où est le vide), pas une quatrième. Rien n'est appliqué.
- **Question de l'auteur : quel lien avec « La typologie » ?** Les mêmes questions, sur les mêmes paires : le moule est une lecture plus fine
  pour les mots épars, pas une autre typologie. Proposition M-126 (2) : une seule typologie à l'analyse. Section ajoutée à la page « Les moules ».
- **Défaut trouvé au premier calcul entier, corrigé** : 12 paires de segments sortaient (`ٱلْحَمْد لِلَّه رَبّ ٱلْعَٰلَمِين` / `فَلِلَّه ٱلْحَمْد`…). Réunies, des
  bases passent le seuil des mots surveillés et ne comptent plus ; ou un couple se déplace (3:77/3:199). La porte lit maintenant les deux
  écritures, la base commune et la base annotée (`porte.echelle` : `bases_ecrites`) : **rien ne sort**. Entrent 12 paires de segments (35 052 →
  35 064) et 18 paires de versets (43 645 → 43 663), par exemple 17:49/27:67 (`أَءِذَا كُنَّا`), 5:17/49:16.
- Le contrôle de la répétition (essai M-79) s'était arrêté sur 7 paires : 2 entrées par la base commune et 5 que l'essai n'avait jamais vues
  (entrées depuis par la relue, M-109). Aucune n'était une erreur. Une paire que seule la base commune fait entrer est marquée (`commune`).
- **Calcul entier** (8c5a2f3, 3 217 s) : dans le registre des segments, 902 paires changent de couleur, 58 changent de porte ; mots de même base 6 119 →
  7 028, de même racine 8 628 → 7 775. Équations à juger : 339 moules à un mot plein et 156 avec un mot de même racine (495). La typologie met
  5 913 des 6 292 paires éparses dans « discontinue · جزء court » ; elle dit la même place du vide que le moule dans 3 833.
- Un contrôle sur 42 n'était pas juste : « textes à jour » cherche « trois questions » (dit autrefois de La typologie) et l'a trouvé dans la description des
  moules. La phrase est reformulée, le contrôle ne change pas. Après cette phrase, seules la navigation et la revue sont refaites, pas le calcul.

### M-127 — Le petit vide au bord du mot ; une seule typologie (2026-12-25, décisions de l'auteur)
- **M-126 (1) tranchée : oui**, avec une correction de l'auteur : le vide est du côté où le mot change, collé à lui. `قَبْلهم` / `قَبْلكَ` : `قَبْلـ▢`‏, le vide à gauche,
  après la dernière lettre ; `بِٱللَّه` / `ٱللَّه` : `▢ٱللَّه`‏, le vide à droite. (Dans mes textes en français, le signe passait du mauvais côté.)
- Règle : le mot reste écrit par sa base commune ; ce que les deux bords ont en commun reste écrit (`بِٱلْيَوْم` / `ٱلْيَوْم` : `▢ٱلْيَوْم`‏). L'écriture
  seule (`شَىْء` / `شَيْـٔا`) n'est pas un vide. Un mot commun par la racine seule n'en a pas : il n'est pas fixe.
- Résultat sur les 6 292 paires éparses : 991 ont un petit vide (avant un mot 497, après 406, les deux 88) ; 229 mots environ. Les plus répandus : `▢ٱللَّه`‏,
  `أَكْثَر▢`‏, `تَحْتـ▢`‏, `رَبّـ▢`‏. Les 1 021 de M-126 comptaient aussi l'écriture seule. Page « Les moules », section 3 ; table
  `epars_equations.csv`, colonnes `vide_mot` et `moule`. Les équations à juger et leurs clés ne changent pas.
- **M-126 (2) tranchée : une seule typologie.** À l'analyse, le moule entre dans « La typologie » comme lecture des mots épars. À corriger alors :
  la و seule en tête, que La typologie compte comme un début commun (532 paires dites « cadre » là, « fin commune » ici).

### M-128 — Ce qui reste hors des portes : combien, et y a-t-il un تشابه ? (2026-12-25, question de l'auteur, règle avant le calcul)
- **Dehors** : un texte (segment, puis verset entier) qui n'est dans aucune paire des portes. Un texte qui n'a qu'une structure de حروف (M-113) est dehors.
  Un verset est **entièrement dehors** si ni lui ni aucun de ses segments n'est dans une paire.
- **Méthode** : chaque texte du dehors est comparé à **tous** les autres textes du Coran (dedans et dehors, même découpage), et rangé à son
  lien le plus fort. La واو seule ne compte pas. Mot plein, constante, même mot : comme en M-124 à M-126. L'échelle, du plus fort au plus faible :
  1. répété tel quel ; 2. tout entier (deux mots au moins, dont un plein) dans un autre texte ; 3. une suite commune avec deux mots pleins différents ou plus, mêmes mots ;
  4. la même suite par les racines ; 5. deux mots pleins ou plus séparés, même ordre, mêmes mots ; 6. pareil par les racines ; 7. deux mots pleins,
  jamais dans le même ordre ; 8. un seul mot plein avec ses constantes collées ; 9. un seul mot plein ; 10. rien.
- **La part tenue** : les mots pleins du texte pris dans le lien, sur tous ses mots pleins. Et une marque quand tous les mots pleins du lien sont très fréquents
  (dans 2 % des textes ou plus, seuil de la porte).
- **À regarder comme un تشابه possible** : niveaux 2 à 6, la moitié du texte tenue ou plus, et un mot plein au moins qui n'est pas très fréquent. Ce n'est
  pas un jugement : l'auteur juge.
- À part : les textes du dehors qui ont le même moule de constantes qu'un autre texte (même nombre de mots, mêmes constantes aux mêmes places).
- Hors de cette mesure : la rime et le وزن (les notions du document sont la forme et la racine, règle 4).
- **Règle resserrée après lecture d'une centaine d'exemples** (dite comme telle) : les mots pleins **séparés** (niveaux 5 et 6) sont souvent une simple rencontre
  (3:167 / 26:111 : `قَالُوا` … `ٱتَّبَع`) : ils ne comptent plus comme un تشابه possible. Et un cas net n'était vu que par le moule :
  `إِنّ ٱلْفُجَّار لَفِى جَحِيم` / `إِنّ ٱلْأَبْرَار لَفِى نَعِيم` (82:14 / 82:13). Neuf classes, chaque texte dans la première qui lui va : répété tel quel ; **tout entier ailleurs** ;
  **la même suite de mots pleins** (la moitié du texte tenue) ; **le même moule de constantes** (la moitié des mots au moins sont des constantes, aux mêmes places) ;
  **la même suite par les racines** (la moitié tenue) ; une petite partie commune ; des mots communs séparés ; un seul mot commun ; rien.
  Les quatre en gras sont à regarder comme un تشابه possible ; la dernière des quatre est la plus fragile.
- **Combien** : 2 883 segments différents sur 9 567 (30 %, 21 % des mots du Coran) ; 1 484 versets pris entiers sur 6 056 (25 %) ; **1 340 versets
  entièrement dehors** sur 6 236 (21 %). 654 segments du dehors ont moins de 4 mots.
- **Un تشابه possible** : 808 segments (28 % du dehors) et 341 versets entièrement dehors (25 %). Segments : tout entier ailleurs 84, la même suite 419, le même moule 61, la même
  suite par les racines 244. Le lien tient la moitié des **deux** textes dans 41 + 212 + 61 + 113 = 427. Répétés tels quels : 94 segments.
- **Le reste** : petite partie commune 713, mots séparés 715, un seul mot 531, rien 22 (surtout des lettres isolées et des mots uniques).
- **Constat** : l'imperfection la plus nette des portes est **le moule court** : 93:9 / 93:10, 92:5 / 92:8, 82:14 / 82:13 ne sont dans aucune paire. 5 des 61
  étaient des structures de حروف, sorties par M-113 (35:20 / 35:21, 56:33 / 56:44).
- Page « Ce qui reste dehors » (`dehors.html`, `python -m etude.dehors`), tables `dehors_*.csv`. Rien n'entre dans le registre. Question M-128 (1).

### M-129 — Juger le dehors : le même moule, et les segments tout entiers ailleurs (2026-12-25, accord de l'auteur)
- Page « Le dehors : à juger » (`dehors_juger.html`) : une question par **moule** (41, pour 61 segments) avec tous ses textes, dedans et dehors ; une question par **segment**
  tout entier ailleurs (81, pour 84 segments) avec tous les textes qui le contiennent. 122 questions ; oui, non, incertain, commentaire.
- Un « oui » vaut pour les textes montrés sous la question. Rien n'entre dans le registre avant l'accord de l'auteur, une fois les réponses données.
- Réponses : `tables/validation_m129_reponses.json`, par la clé du moule ou du segment (elle ne dépend pas du calcul). Les classes « même suite » (419) et « par les racines »
  (244) attendent ces réponses.

### M-130 — Les équations à un mot plein : deux genres acceptés, un à juger, et deux chemins (2026-12-25)
- **Remarque de l'auteur** : dans une équation, une ou deux paires se ressemblent plus que ce qui est montré. Constat : la paire la plus proche manquait à la page,
  car une porte plus forte l'avait prise (`لَو … مَا فَعَلُوه` : 6:112 / 6:137 ; `مَا … ٱلْكِتَٰب` : 6:59 / 10:61). 335 équations sur 495 n'ont que deux textes ; parmi
  les 160 autres, 140 contiennent des textes déjà liés plus fortement.
- **Le noyau** : dans une équation, les textes liés **chacun à tous les autres** par une paire plus forte (petit bloc, deux mots pleins, ou une paire qui n'est pas éparse).
  Pas de chaîne. Les autres sont les textes éloignés.
- **Le genre** : la place du seul mot plein sûr. Collé à des constantes (307 équations, 793 paires) ; un moule de constantes tient seul, le mot plein à part
  (80, 182) ; tout est séparé (108, 249). Genres trouvés en regardant les équations, puis comparés aux jugements déjà donnés : 10 « oui » sur 12 dans le premier, 0 sur 2 dans le troisième.
- **Décision de l'auteur** : les deux premiers genres sont acceptés comme متشابهات (387 équations, 975 paires). Le troisième se juge, équation par équation.
- **Sa question : ranger par le mot plein ou par le moule ?** Les deux, sans rien doubler : chaque équation a un seul mot plein et un seul moule. Page « Paires acceptées »
  (`epars_rangees.html`) : 86 mots pleins, où sont les paires ; 242 moules, qui y renvoient. 34 moules sont remplis par plusieurs mots ; les 208 autres par un seul :
  le mot plein rassemble donc mieux. Un texte se signale par « ne va pas » (`validation_m130`).
- Page « Équations à juger » refaite : 108 équations, chacune en noyaux et textes éloignés. Les 5 réponses déjà données (tous « oui », genres acceptés) sont gardées.
- **À noter** : 155 des 975 paires acceptées ont, en plus du mot plein, un mot parent par la racine seule. Dans 43 d'entre elles (31 équations), le reste n'est que le mot plein
  et le حرف qui le touche (`[كون] … فِى ٱلْأَرْض`), comme dans la liste à part. Bonnes et mauvaises y sont mêlées (52:22 / 77:42 ; 10:78 / 35:44). Question M-130 (2).
- **M-130 (2), réponse de l'auteur (2026-12-27) : oui, elles reviennent dans la page à juger.** Acceptées : 356 équations, 932 paires ; à juger : 139 équations, 292 paires.
  La règle : sans la racine, il ne reste que le mot plein et une seule constante qui le touche. C'est la mesure qui range les paires « collées » dans la liste à part.
- Rien ne change dans le registre.

### M-131 — La page à juger : des groupes justes, une seule réponse (2026-12-27)
- **Remarques de l'auteur** : il ne sait pas à quoi répondent les deux sortes de cases ; et dans `مَن … ٱللَّه`, les 4 premiers textes du noyau et les 4 derniers se ressemblent
  entre eux, mais pas les uns aux autres. **Il a raison** : 4:87 / 13:33 est une paire du registre (porte 3 : مَن, مِن, ٱللَّه et و en commun), mais مِن change de côté ;
  dans le même ordre, il ne reste que `مَن … ٱللَّه`, l'équation elle-même.
- **Correction** : deux textes sont du même groupe si leur paire est plus forte **et** dit plus que l'équation (une équation plus longue, ou deux mots pleins). Les groupes changent dans 31
  équations sur 495. `مَن … ٱللَّه` : 8 groupes, dont 2:138, 4:87, 4:122, 9:111 et 13:33, 22:18, 39:37, 42:46.
- **Une seule réponse par équation** : « les groupes vont-ils ensemble ? » oui, non, je ne sais pas ; et « une partie seulement » quand il y en a plus de deux. Plus de case par texte.
  123 équations sur 139 n'ont que deux groupes ; elles viennent d'abord. « non » fera sortir les paires **entre** les groupes, celles de la porte 3 comprises.
- Réponses gardées : les 5 « oui », `[سمو] … فِى ٱلْأَرْض` « incertain », et 5:95 coché « ne va pas » dans `مَن … ٱللَّه` (champ `x`, lu comme une remarque ; les groupes cochés sont dans `g`).
- **Constat** : le défaut de 4:87 / 13:33 n'est pas seul. 2 942 paires viennent de la porte 3 seule sans être « éparses ». Lues avec la même mesure (dans le même ordre) : 266 ont
  tout séparé, 219 un mot plein et ses constantes collées, 178 un seul élément : **663** (23 %) aussi minces que celles qu'on juge ou met à part. Rien n'est changé. Question M-131 (1).

### M-132 — Les réponses de l'auteur aux équations, et ce qu'elles suivent (2026-12-27)
- **L'auteur** : il a fini ; « la chose est compliquée et j'ai donné plus des impressions et des intuitions parfois orientées par le sens ».
- **Reçu** : 70 réponses sur 139 (21 oui, 32 non, 17 « je ne sais pas »), toutes les équations de la page jusqu'à la 69e, puis `[سمو] … فِى ٱلْأَرْض`, plus ancienne. La dernière
  a été enregistrée à 18 h 33 ; le serveur a tourné jusqu'à 18 h 43. Rien n'est appliqué : aucune paire n'est entrée ni sortie.
- **Honnêteté** : ce qui suit a été cherché **après** avoir lu les réponses, et la limite de 110 a été lue dans ces réponses. Ce n'est pas un protocole écrit d'avance.
- **Mesure** : dans combien de textes différents du Coran (sur 9 567) se trouve la racine de chaque mot plein de l'équation, racines entre crochets comprises (sans racine : le mot
  lui-même, `جَهَنَّم`) ; on garde le mot le **moins répandu**.

| Le mot le moins répandu | équations | paires | oui | non | je ne sais pas | sans réponse |
|---|---|---|---|---|---|---|
| dans 110 textes au plus | 32 | 38 | 13 | 1 | 5 | 13 |
| dans plus de 110 textes | 107 | 254 | 8 | 31 | 12 | 56 |

- Oui et non seuls : la règle dit comme l'auteur 44 fois sur 53. La longueur des textes ne sépare rien ; le nombre d'éléments et la part tenue séparent peu.
- **Les neuf écarts.** Un non : `لَا … [حلل] … [أتي] … ٱللَّه` (2:229 / 13:31). Huit oui : `كَفَرُوا … لَا` (défaut du calcul, voir plus bas), `لَا … ٱلْأَرْض` (6:59 / 34:22),
  `مَا … أَن … بِـَٔايَٰتنَا` (7:126 / 17:59), `إِنّا … رَبّ رَبّ` (11:56 / 44:20), `مَا … أَن [أمن] … رَبّ` (7:126 / 18:55),
  `[قول] إِنَّمَا … [علم] … ٱللَّه … لَا [علم]` (7:187 / 12:86), `مَا … [أله] … إِلَٰه` (5:73 / 23:91), `مَن … [أمن] ٱللَّه … ٱللَّه` (9:99 / 29:10).
- **Réponses voisines qui diffèrent** : `مَن … جَهَنَّم` oui, `مَن … [أله] … جَهَنَّم` je ne sais pas ; `لَوْلَا … قَلِيلا` oui, `لَا … قَلِيلا` je ne sais pas ;
  `مَا … أَن [أمن] … رَبّ` oui, `مَا … أَن … رَبّ` non, avec le même verset 18:55.
- **Défaut trouvé par son commentaire** (« deux mots qui se suivent avec une variante ل », 16:84 / 48:22) : après le لِ, la base de `لِلَّذِين` est écrite `لَذِين`, et non `ٱلَّذِين` ;
  `ٱلَّذِين كَفَرُوا` n'est donc pas vu. 86 mots (`لِلَّذِين`, `لِلَّذِى`, `لِلَّتِى`) ; l'équation change dans 36 paires éparses, dont une seule parmi celles à juger. L'effet sur la porte et
  sur le registre n'est pas mesuré. Rien n'est corrigé : le registre bougerait. Question M-132 (2).
- **Proposition** (M-132 (1)) : une règle de forme à la place du jugement paire par paire. Les 32 équations au mot peu répandu restent ; les 107 autres vont dans la liste à part, lisible, avec les 639
  déjà prévues. Les huit « oui » y gardent la marque « retenue par l'auteur » ; `كَفَرُوا … لَا` reste une fois le défaut corrigé.
- **Pages à répondre** (2026-12-27) : quand le serveur s'arrête, les réponses restent dans le navigateur ; la page les envoie maintenant d'elle-même au projet dès qu'on la rouvre avec le
  serveur en marche. Essayé sur la page des paires acceptées, puis remis en place. Rouverte ici, la page montre 70 réponses sur 139.

### M-133 — Toutes les réponses retrouvées : la règle proposée n'est juste qu'à moitié (2026-12-27)
- **Reçu à 20 h 18**, au rechargement de la page par l'auteur : 138 réponses sur 139 (les 70 d'avant, inchangées, et 68 nouvelles). 49 oui, 51 non, 35 « je ne sais pas », 3 « une partie
  seulement ». Seule `مَن … ٱللَّه` (8 groupes, 52 paires) est sans réponse.
- **L'épreuve** : la règle et la limite de 110 textes étaient écrites et envoyées (7eea644) avant ces 68 réponses. C'est donc une vraie épreuve.

| Le mot le moins répandu | déjà lues : oui / non / ? | nouvelles : oui / non / ? / partie |
|---|---|---|
| dans 110 textes au plus | 13 / 1 / 5 | 9 / 0 / 4 / 0 |
| dans plus de 110 textes | 8 / 31 / 12 | 19 / 19 / 14 / 3 |

- **Résultat** : « mot peu répandu : la paire reste » tient (22 oui, 1 non en tout). « Mot très répandu : la paire sort » **ne tient pas** : 19 oui pour 19 non. La proposition de M-132 (1) est retirée.
- **Ce que disent ses commentaires** :
  1. `فِى ٱلْأَرْض`, `فِى ٱلدُّنْيَا`, `مِن شَىْء` : une **petite formule**, plus qu'un moule (« oui par la formule plus que par le moule »). C'est ce que porte toute la seconde partie de la page.
  2. « Deux logiques de ressemblance se chevauchent » : celle des racines et de leurs variantes, et celle du تشابه. L'équation les mélange en effet : un élément `[racine]` y compte comme un élément.
  3. Le ف qui ouvre la réponse (`مَن … فَإِنَّمَا`, `إِن … فَإِنّ`) n'est pas montré. Il est écrit collé, et le calcul ne le compte pas. Dans `إِن … ٱللَّه`, 4 des 5 groupes cochés l'ont, aucun
     des 4 autres (2:143 est coché sans ف).
  4. Il choisit parfois par le sens (`ٱللَّه … أَنتُم`) ; un segment semble parfois en détailler un autre (`هُم … خَٰلِدُون`, `هُم … مُعْرِضُون`) : à garder pour l'analyse.
  5. `مَا … تَعْمَلُون` : 11:123 va avec 2:74 (`بِغَٰفِل عَمَّا تَعْمَلُون`). La page les met dans deux groupes, et met 2:74 avec 41:22 : défaut du groupement, à corriger.
- **Trois sortes au lieu d'une** :

| Sorte | équations | paires | oui | non | ? | partie | sans réponse |
|---|---|---|---|---|---|---|---|
| (a) une petite formule et une racine | 31 | 43 | 16 | 4 | 11 | 0 | 0 |
| (b) tout séparé, un mot peu répandu | 25 | 27 | 17 | 1 | 7 | 0 | 0 |
| (c) tout séparé, des mots répandus seulement | 83 | 222 | 16 | 46 | 17 | 3 | 1 |

- **Proposition** (M-133 (1)) : (a) rejoint les petites formules, dans leur entrée à part avec les 518 paires qui n'ont qu'une petite formule, la racine étant notée seulement ; (b) reste dans le registre ;
  (c) la forme ne décide pas : on suit l'auteur (oui et groupes cochés restent, avec la marque « jugé par l'auteur » ; non sort ; « je ne sais pas » va dans la liste à part). Rien n'est appliqué.

### M-134 — `لِلَّذِين` corrigé, avec toutes les erreurs du même genre ; le ف mesuré ; les trois sortes préparées (2026-12-27)
- **L'auteur** : corriger `لِلَّذِين` et dire où vont ces paires ; mesurer le ف, dire s'il est pris en charge ; d'accord pour les trois sortes (M-133 (1)) ; « il y a beaucoup d'erreurs et je commence à
  m'inquiéter, je veux que le travail soit parfait ».
- **La recherche** : au lieu de corriger un mot, tous les mots du Coran sont comparés dans les deux sens au lemme de l'annotation, qui ne sert **qu'à ce contrôle**, jamais au calcul : (1) deux bases que
  tout réunit et qui diffèrent ; (2) deux bases réunies à tort. La base vient de l'annotation, qui découpe parfois le mot d'une façon qui en change l'écriture.
- **Erreurs trouvées, toutes de cette origine** : ٱ non écrit (`لِلَّذِين`, `بِسْم`, `فَأْتُوا`) ; `ٱلَّيْل` lu `يْل` (73 mots) ; dernière lettre de la racine fondue dans le pronom (`ءَامَنَّا`, `كُنَّا`, `مِتُّم`) ; petit alif
  et alif (`كِتَٰب` / `كِتَاب`, `صَلَوٰة` / `صَلَات`) ; ة et ت (`رَحْمَة` / `رَحْمَته`) ; ا muet et chaise de la hamza ; ى doublé (`إِلَىّ`) ; `إِذًا` confondu avec `إِذ`.
- **Correction** (`pairs.base_commune`) : 7 923 mots changent d'étiquette, 905 sont réellement rapprochés d'un mot qu'ils ne rejoignaient pas ; 251 bases réunies. Le contrôle dans l'autre sens ne trouve que trois
  réunions de lemmes différents, qui sont un même mot étiqueté de deux façons (`فِئَت`, `تُقَات`, `حَسْرَت`). Trois tests refont ces contrôles à chaque fois.
- **Une seconde erreur, trouvée en vérifiant la première** : après le calcul entier, la paire signalée (16:84 / 48:22) n'était **toujours pas** lue dans les équations. Une autre règle y tenait la لِ collée pour une
  différence (`لَه` n'est pas `بِه`). Pour ٱلَّذِى, ٱلَّذِين, ٱلَّتِى, la lettre collée est maintenant un petit vide, comme pour un mot plein. La paire elle-même est devenue un test.
- **Portes** : segments 35 064 → 35 089 (26 entrent, 1 sort) ; versets 43 663 → 43 682 (19 entrent, 0 sort). Exemples entrés : 16:22 / 16:60, 3:12 / 39:71, 69:28 / 111:2, 25:38 / 50:12.
  La paire qui sort, 10:60 / 39:47, n'était entrée qu'à cause de l'erreur : faute de reconnaître `لِلَّذِين`, le calcul ne voyait qu'une zone de différence ; il y en a deux.
- **Où vont les paires éparses** : 108 changent d'équation, dont 47 avec `لِلَّذِين` / `لِلَّذِى` / `لِلَّتِى`. 96 gardent leur sorte. 12 en changent : 16:84 / 48:22, 21:39 / 74:31 et 5:73 / 8:38 deviennent un petit bloc ; 2:101 / 52:47 et
  7:182 / 52:47 un moule accepté ; 2:212 / 39:47, 4:137 / 49:11, 30:33 / 39:49 et 36:23 / 43:86 ont deux mots pleins ou plus ; 13:32 / 30:47, 10:61 / 41:22 et 10:61 / 29:48 vont dans l'ordre inverse.
  Les douze restent dans le registre. Deux autres quittent les mots épars : 10:60 / 39:47 (sortie) et une que le registre lit maintenant autrement. Il y a donc 6 290 paires éparses.
- **Les groupes** : 2:74 va avec 11:123 (`بِغَٰفِل عَمَّا تَعْمَلُون`) ; les liens les plus forts (le plus long passage d'un seul tenant) réunissent maintenant les textes les premiers.
- **Les réponses de l'auteur** sont dans `jugements_equations.json`, suivi par git, attachées aux deux textes de chaque paire : corriger une base ne les perd plus. 20 équations se sont réécrites, toutes ont gardé leur réponse.
- **Le ف, mesuré** (règle écrite avant : dans le même vide de l'équation, un mot de chaque texte porte un ف collé que l'équation ne compte pas ; après مَن, إِن, مَا, إِذَا, لَمَّا, أَمَّا). 3 001 mots portent un ف collé. Dans les paires éparses :
  81 sur 6 290 ont ce ف en réponse sans que l'équation le montre ; dans les autres paires, 278. Dans les paires jugées de la sorte « tout est séparé » : avec ce ف, 5 oui, 8 non, 1 « je ne sais pas » ; sans lui, 38, 114 et 28.
  Le ف aide un peu mais ne décide pas.
- **Où il est pris en charge** : « Composition des mots » (lettres avant la base), « Les حروف dans les paires » (section 5 : فَ / ∅, face à face). **Où il ne l'est pas** : dans les équations et les moules. Question M-134 (2).
- **Les trois sortes** (`tri_epars`, page « Ce qui reste, ce qui sort », colonne `tri`) : restent sans question 5 148, par un mot peu répandu 26, jugées par l'auteur 25 ; petites formules 516, et 42 avec une racine ; liste à part 121 + 22 ;
  non 121 ; moules mixtes 217 ; sans réponse 52 (`مَن … ٱللَّه`). **Le registre n'a pas changé** : la page montre d'abord ce qui bougera. Question M-134 (1).
- **Limites qui restent** : `ذَا` (accusatif de ذُو, 16 mots) a la même base que celui de `هَٰذَا` ; `مَا`, `لَا`, `مَن` ont une base par écriture, la nature les distingue dans les équations seulement ; `بَصْطَة` / `بَسْطَة` restent deux bases.
  Laissées différentes exprès : les terminaisons (`كَٰفِرُون` / `كَٰفِرِين`, `أَبُو` / `أَبَا`, les duels), `يَكُن` / `يَك`, `يَتَذَكَّر` / `يَذَّكَّر`. Ce sont des formes différentes dans le texte. Question M-134 (3).
- **Vérification** : 49 fichiers de tests sur 49, 42 contrôles justes sur 42. Calcul entier sur a938abd (3 479 s) ; après la seconde correction (cd72764), les pages des mots épars et le dehors sont refaits, seuls touchés.

### M-135 — Les trois sortes appliquées au registre ; la formule de deux mots corrigée ; le ف dans le moule ; `لِلَّذِين` reste une autre forme (2026-12-28)
- **L'auteur** : d'accord pour `مَن … ٱللَّه` ; perplexe sur `ٱلَّذِين` / `لِلَّذِين`, puisque le mot est pris comme il est écrit ; le ف peut-il entrer comme un moule ? deux mots qui se répètent dans le même ordre ne sont-ils
  pas une formule, et pourquoi donner alors une entrée à part à `فِى ٱلْأَرْض` ? Oui pour appliquer les trois sortes au registre.
- **`مَن … ٱللَّه`** : « non », chacun des huit groupes à part (52 paires). Il ne reste aucune équation sans réponse.
- **`ٱلَّذِين` / `لِلَّذِين` : pas de contradiction avec la règle (D-02).** Ce sont deux **formes** : le mot n'est ni coupé ni changé, et une formule, faite de mots identiques, ne les confond pas. Elles ont la même **base**, catégorie d'analyse
  (M-102), comme `رَبّ` / `رَبّكَ`. Vérifié dans les paires de segments : 90 fois face à face, 90 fois « même base », jamais « identique ». C'est maintenant un test. M-134 disait « le même mot » : mal dit.
  **Défaut trouvé en vérifiant** : le moule écrivait `▢لَذِين` au lieu de `▢ٱلَّذِين`. Corrigé.
- **La formule** : l'auteur a raison. M-43 (2) disait « toute suite de deux mots » ; M-48 a ajouté que l'un des deux ne soit pas « surveillé » (présent dans 2 % des textes ou plus). Un mot plein très répandu tombait donc dehors :
  `فِى ٱلْأَرْض`, et même `ٱلَّذِين ءَامَنُوا`. Corrigé (`formules.courte_mot_plein`) : deux mots dont **un mot plein**, même très fréquent, sont une formule courte ; la واو seule ne fait pas le second mot. 3 837 formules courtes → 4 104 en segments
  (267 de plus) ; les formules de trois mots ou plus ne changent pas (5 127). Deux constantes (`مِن مَا`) n'en font toujours pas une : elles relèvent des structures de حروف.
- **Donc pas d'entrée à part** : les petites formules vont dans « Formules », section « Les paires qui ne tiennent qu'à une formule » : 558 paires, 74 formules, chaque paire sous sa formule (`فِى ٱلْأَرْض` : 252).
- **Le ف du moule** : `مَن … فَـ▢`‏. Règle de M-134, écrite avant le calcul : dans le même vide de l'équation, après `مَن`, `إِن`, `مَا`, `إِذَا`, `لَمَّا`, `أَمَّا`, un mot de chaque texte qui commence par un ف collé. Le ف est une constante de plus, le mot qu'il ouvre
  est le vide. 81 paires ; page « Les moules », section 6. Il est écrit dans le moule et **ne décide de rien** : ni la sorte ni le tri n'en dépendent. 17 des 81 paires sont sorties après un « non » ou un « je ne sais pas » donné quand l'équation
  ne montrait pas ce ف (8 sont de `مَن … ٱللَّه`) : elles sont réunies en tête de « Ce qui reste, ce qui sort ». Question M-135 (1).
- **Le registre des segments** (`etude.registre`, après le tri) : 35 089 paires → **34 000**. Sortent 1 089 : 558 vers « Formules », 217 vers « Moules mixtes », 314 dans « Ce qui reste, ce qui sort » (173 « non », 119 à un seul mot commun, 22 « je ne sais pas »).
  Une paire sortie garde son numéro et se lit dans sa page : un contrôle nouveau le vérifie pour chacune. 29 textes n'ont plus aucune paire. Les 27 paires gardées par un « oui » portent la marque « jugée par vous ».
- **M-125 (3), réglée** : parmi les sept paires jugées autrefois à l'aveugle, 6:148 / 22:52 et 30:21 / 46:12 (un seul mot commun, « oui ») **restent**, marquées ; les cinq autres sont des formules et vont dans « Formules ».
- **Ce qui n'a pas changé** : le registre des versets (le tri porte sur les segments) ; les tables de la porte ; la typologie et les familles. 148 des paires sorties y construisent encore des familles : à refaire quand l'analyse commencera, avec les parties communes.
- **Vérification** : calcul entier sur a8f23a0 (3 442 s) ; 43 contrôles justes sur 43 (le nouveau : « aucune paire perdue », 1 089 sur 1 089) ; 50 fichiers de tests sur 50.

### M-136 — Le ف du moule fait tenir la paire : 17 paires reviennent ; ce qui reste à faire sur les portes (2026-12-29)
- **L'auteur** a relu les 17 paires de M-135 (1) : elles peuvent revenir ; il hésite sur la place, et propose « moule mixte, avec le mot plein commun », parce que le ف est presque toujours collé à un حرف ou à un ضمير. Il demande ce qui reste à faire
  sur les portes (tris, critères).
- **Ce qui porte le ف** dans les 17 : un حرف ou un ضمير des deux côtés 13 fois (`فَقَد`, `فَإِنّ`, `فَمَا`, `فَهُو`…) ; un mot plein d'un côté 4 fois (`فَيَنتَقِم` 5:95, `فَحُكْمه` 42:10). Dans les 81 paires à ف, 41 fois seulement des deux côtés : la règle ne
  dépend donc pas du mot qui porte le ف.
- **La place** : pas « Moules mixtes », qui n'ont par définition aucun mot plein commun et sont hors du registre. L'auteur a déjà accepté (M-130) le genre qui dit ce qu'il décrit : « un moule de constantes, le mot plein à part ».
  `مَن … فَـ▢`‏ est un moule de deux constantes, le mot plein commun (`نَفْسه`, `ٱللَّه`) est à part.
- **Règle** : une équation « tout est séparé » qui a un ف de moule (règle de M-134, inchangée) passe dans ce genre. Ceci remplace « ne décide de rien » (M-135). Dit franchement : la règle vient de la relecture de ces paires, elle n'était pas
  écrite avant. 22 paires changent de genre : les 17, et 5 qui restaient déjà.
- **Résultat** : le registre des segments passe de 34 000 à **34 017** ; sortent 1 072 : 558 formules, 217 moules mixtes, 157 « non », 119 à un seul mot commun, 21 « je ne sais pas ». Aucune autre paire ne change de place.
  Les 17 se lisent dans « Paires acceptées », par le mot plein et par le moule ; le moule y est écrit avec son ف.
- **Les réponses de l'auteur** sur ces 17 paires sont passées à « oui » dans `jugements_equations.json`, avec la date et l'ancienne réponse gardée à côté (`revu`).

**Le point sur les portes : mesures (rien n'est changé)**
- **Le tri dépend aujourd'hui de la porte.** Il ne s'applique qu'aux 6 290 paires éparses. Des paires au lien aussi mince entrent par les autres portes et ne sont pas triées. M-131 (1) n'en comptait que dans la porte 3 (663) ; la porte 2 en a aussi, par
  exemple 1 149 qui n'ont qu'une petite formule. **Mais les jugements déjà donnés ne vont pas dans le sens d'un tri** : pour les 663, 20 « oui », 1 « non », 15 « je ne sais pas ». Ces paires ont en plus, par la règle de la porte 3, la moitié de leurs mots
  identiques. Proposition : elles restent.
- **Un mot plein très répandu ne compte pas seul dans les portes** (11 mots : `ٱللَّه`, `قَال`, `ٱلْأَرْض`, `كَان`, `قُل`, `قَالُوا`, `ءَامَنُوا`, `يَوْم`, `كَانُوا`, `كُلّ`, `رَبّكَ`) : la faiblesse corrigée pour les formules en M-135. Mesuré sur la première
  lecture de la porte seulement. Textes courts de la porte 2 : 242 paires entreraient, dont 134 n'ont que `و` et un mot (`و ٱللَّه` 125), 13 deux mots séparés, et **95 deux mots qui se suivent** (`لَو كَانُوا يَعْلَمُون` / `لَو كَانُوا يَفْقَهُون`, 2:102 / 9:81).
  Porte 1 : 4 714 entreraient, et un échantillon de six ne montre que des mots communs dans des textes différents : non proposé. Question M-136 (1).
- **Le registre des versets n'est pas trié** : sur 15 498 paires éparses de versets, 1 449 ont un lien mince (623 une petite formule, 317 un moule sans mot plein, 99 un seul mot, 410 tout séparé). Question M-136 (2).
- **L'ordre inverse** (M-125 (4)) : 424 paires, 164 couples de mots ; `ٱلْأَرْض` / `ٱللَّه` 87, `ٱلْأَرْض` / `ٱلسَّمَٰوَٰت` 51.
- **Les seuils** (4 mots, 2 %, la moitié) restent « faute de mieux » (M-117, M-119) : rien de neuf ne permet d'en choisir d'autres.
- **Vérification** : les étapes touchées refaites sur 5073310 (mots épars, registre) ; 50 fichiers de tests sur 50 ; 43 contrôles justes sur 43 (« aucune paire perdue » : 1 072 sur 1 072).

### M-137 — Les trois propositions sur les portes, appliquées (2026-12-29, « oui, les trois »)
- **M-131 (1), tranchée** : les 663 paires de la porte 3 au lien mince **restent** au registre. Rien à changer.
- **M-136 (1), tranchée : la porte « une zone » lit une formule.** Quand le plus court texte a 2 ou 3 mots, il fallait 2 mots identiques dont un mot peu répandu. Suffisent maintenant aussi **deux mots identiques qui se suivent dans les
  deux textes, dont un mot plein, même très répandu** : la formule de M-135 (la واو seule ne fait pas le second mot). Le reste de la porte ne change pas (une seule zone, la moitié du plus long texte). La règle vaut pour les deux lectures
  de la porte (M-116 (1)) et pour les deux découpages. Paramètre `porte.courte_mot_plein`.
  Mesuré avant le calcul entier : segments, 181 paires entrent, aucune ne sort. M-136 en annonçait 95 : cette mesure ne portait que sur la première lecture, la seconde (sans les حروف non ancrés) en ajoute 86. Versets : 13 entrent.
- **M-136 (2), tranchée : le registre des versets est trié** comme celui des segments : mêmes sortes, mêmes seuils (`tri_epars`, sans changement).
  1. Une petite formule, un moule sans mot plein, un seul mot commun : la paire sort du registre des versets et se lit dans une page à elle (« Versets : ce qui sort »).
  2. Tout est séparé, mots répandus seulement : la paire **reste**, et l'auteur la voit d'abord (page « Versets à juger »), sauf si ses deux textes sont ceux d'une paire de segments qu'il a déjà jugée.
  3. **Une protection de plus** : si un segment de l'un des deux versets et un segment de l'autre font une paire du registre des segments, la paire de versets reste. Règle ajoutée après avoir compté ces cas (48 qui sortiraient, 34 à juger).
- **Une erreur trouvée par le contrôle** : dans un long verset, l'équation préférait beaucoup de constantes à un second mot plein. Corrigé (`epars_problemes.equation`) ; les segments n'étaient pas touchés, le contrôle y passait déjà.
- **Fait M-137** (calcul entier du code e0e6a7e, 61 min ; contrôles : 44 sur 44 ; tests : 51 fichiers sur 51, après mise à jour de deux tests, voir 4) :
  1. Segments : 35 270 paires (35 089 avant : 181 entrent, aucune ne sort) ; 34 198 au registre, 1 072 sorties, comme avant. Exemples entrés : 50:20 / 50:42, 2:102 / 9:81, 6:85 / 21:85.
  2. Versets : 43 695 paires (43 682 avant : 13 entrent, aucune ne sort), dont 75:12 / 79:44 ; 42 698 au registre, 997 sorties : 476 formules, 125 formules avec une racine en plus, 298 moules mixtes, 85 à un seul mot commun, 8 « non » et
     5 « je ne sais pas » déjà donnés sur les mêmes textes. 82 paires sont gardées par la protection, 28 par un mot peu répandu.
  3. 362 paires attendent l'auteur (M-137 (1)). La part commune (éléments de l'équation / mots du plus long verset) y est faible : 0,27 au plus, médiane 0,08. La page montrait d'abord les paires qui ont le plus d'éléments communs, donc les
     versets les plus longs ; elle montre maintenant d'abord la plus grande part commune. L'affichage seul change.
  4. Deux tests lisaient des chiffres que la règle change, mis à jour : les familles (793, 1 055, 1 399 → 799, 1 067, 1 404, l'effet mesuré avant le calcul) et l'exemple du dehors (79:44, qui a maintenant des paires).
  5. **Le dehors (M-129 (1))** : la page passe de 124 à 120 questions, parce que quatre textes sont entrés par la porte : 77:38, 79:44, 11:4, 7:89 (l'auteur leur avait répondu « oui »). Ses 124 réponses sont enregistrées
     (116 « oui », 6 « incertain », 2 « non ») ; aucune n'est perdue. Rien n'est appliqué avant son signe. Au moment d'appliquer, relire aussi ces quatre réponses : la porte leur a donné des paires, pas forcément avec les textes montrés.
- **Reposées plus clairement dans A_TRANCHER** : M-125 (4), M-117 (5), M-98 (2), avec un exemple chacune ; les questions et les défauts ne changent pas.
- **Reste incertain** : les seuils de la porte sont gardés « faute de mieux » (accord de l'auteur) ; les 181 paires courtes entrées n'ont pas été relues une à une.

### M-138 — Le dehors entre, l'ordre inverse par couple de mots, l'alignement de la porte (2026-12-29)
Écrit avant le calcul entier ; les comptes annoncés viennent d'une mesure sur les tables de M-137.
- **M-98 (2), tranchée** : la porte garde son alignement. Rien à changer.
- **M-129 (1), tranchée : « tu peux les appliquer ».** 124 réponses : 116 « oui », 6 « incertain », 2 « non », gardées avec leurs commentaires dans `jugements_dehors.json`, attachées aux textes.
  1. Un « oui » fait une paire de chaque texte du dehors avec chaque texte montré sous sa question (la règle écrite sur la page) : 475 paires, 175 textes du dehors sur 2 835. Deux textes déjà au registre ne sont pas mis en paire
     entre eux : la page ne le disait pas (question M-138 (2)).
  2. Commentaire « la 1-2-, j'hésite pour la 3 » (`إِنّكَ عَلَى ▢ ▢`‏) : les 4 paires de 86:8 restent dehors, « incertain ». Les autres commentaires ne retirent aucun texte.
  3. Ces paires ont leur propre entrée, « jugée » (`portes.JUGEE`), ajoutées à la fin : aucun numéro ne change. Le tri des mots épars ne les sort pas. Une structure de حروف que l'auteur a acceptée devient une paire.
  4. Elles ne construisent pas les familles : un moule ou un petit segment relie des textes qui n'ont que lui en commun, comme les textes courts (M-117 (5)). Les parties communes en réunissent 391 sur 475 ; les 84 autres n'ont que des mots de même base (`فَٱفْعَلُوا` / `ٱفْعَل`), voir M-139.
- **M-125 (4), tranchée en partie, par couple de mots** (`jugements_inverses.json`) : `ٱلسَّمَٰوَٰت` ⇄ `ٱلْأَرْض`, oui, 51 paires restent ; `ٱللَّه` ⇄ `ٱلْأَرْض`, non, 87 paires sortent et se lisent dans « Ce qui reste, ce qui sort ». Le couple est
  l'ensemble exact des mots pleins communs. Les autres (162 couples, 286 paires) : page « Ordre inverse : à juger » (`inverses_juger.html`), elles restent en attendant. Un « oui » déjà donné à une paire précise passe avant.
  Les versets suivent, comme en M-137 : mêmes couples, même protection.
- **M-117 (5)** : l'auteur hésite (« est-ce que ta proposition ne fait pas manquer des familles ? est-ce qu'il y a possibilité de faire des familles différentes ? »). Mesuré, rien n'est changé :
  1. 516 paires « court face à long » pourraient construire. Si oui : 799 → 773 familles, la plus grande 1 404 → 1 685 textes. Si non : **162 textes** ne sont dans aucune famille (85 courts, 84 longs, dont certains les deux à la fois). Son doute est fondé.
  2. Mais les **parties communes** réunissent déjà les deux textes de ces paires, 764 fois sur 764 : `إِلَيه تُرْجَعُون` y a 9 textes, `صِرَٰط مُسْتَقِيم` 11. Ce sont des familles d'une autre sorte : autour d'une partie commune, où un texte peut être dans plusieurs.
  3. Proposition : deux sortes de familles, sans les mêler. Question M-117 (5) récrite.

### M-139 — Deux sortes de familles, le même moule partout, d'autres متشابهات à juger (2026-12-29)
- **M-117 (5), tranchée : « oui pourquoi pas deux familles ».** Deux sortes, jamais mêlées, à construire dans l'analyse :
  1. **la famille par ressemblance** : celle d'aujourd'hui, en chaîne ; un texte est dans une seule. Un texte court face à un long ne la construit pas (`familles_court_long: false`) ;
  2. **la famille autour d'un morceau commun** : tous les textes qui partagent le morceau ; un texte peut être dans plusieurs. Son point de départ est « Les parties communes ».
- **Sa question : quel rapport avec les arbres ?** La seconde sorte de famille **est** un arbre (M-39, fondu dans M-60 et M-65) : le morceau commun est le tronc, les textes et les morceaux plus longs qui en partent sont les branches :
  `صِرَٰط مُسْتَقِيم` → `إِلَى صِرَٰط مُسْتَقِيم` → `يَهْدِى مَن يَشَاء إِلَى صِرَٰط مُسْتَقِيم` ; et `عَلَى صِرَٰط مُسْتَقِيم`. Un texte court est un tronc quand il est tout entier le morceau commun : 90 des 405 textes courts face à un long.
  Pour les 315 autres, le tronc est seulement une partie du texte court. À l'analyse, le tronc devra aussi accepter la même base : sinon 84 des paires entrées (M-138) n'ont pas de tronc.
- **M-138 (2) : les paires de même moule entre deux textes du registre.** J'en avais annoncé 147, « du genre que vous venez d'accepter » : c'était inexact. 75 sont d'un moule accepté, 53 d'un moule jamais montré, **19 d'un moule qui a reçu « non »**
  (`إِنّه لَا ▢ ▢`‏ 15, `إِنّه مِن ▢ ▢`‏ 4 ; le « non » venait peut-être du seul texte du dehors). Les 128 premières entrent (`jugements_moules.json`), comme en M-138 ; les 19 sont redemandées.
- **Page « D'autres متشابهات : à juger »** (`dehors_autres.html`, réponses `validation_m139`) : le même moule (les 19, et les moules jamais montrés qui ont un texte dehors) ; la même suite de mots ; la même suite par les racines ; un segment tout entier dans
  un autre, tous deux au registre. Pour cette dernière sorte, un seul mot plein et ses constantes est une formule (M-135) et n'est pas demandé : c'est ce qui fait passer de 597 paires à 78 questions. Les plus ressemblantes d'abord ; une question
  est « forte » si la partie commune tient la moitié des mots pleins des deux côtés, les autres sont repliées. Rien n'entre avant l'accord de l'auteur.
- **Un contrôle arrêté à tort** : le premier calcul de M-138 s'est arrêté à la répétition (92 paires « différentes » de l'essai M-79) ; toutes sont des paires entrées que l'essai ne connaissait pas, aucune des 35 270 autres ne diffère. Le contrôle les passe
  maintenant. `etude.tout --reprendre` repart de l'étape arrêtée.
- **Fait (M-138 et M-139)** : calcul entier du code `03ec93d`, 45 contrôles justes sur 45. Segments : 35 873 paires, dont 603 que l'auteur a fait entrer (475 + 128) ; 34 714 au registre, 1 159 ailleurs. Versets : 43 695 paires ; 42 601 au registre,
  1 094 ailleurs (93 sortent par `ٱللَّه` ⇄ `ٱلْأَرْض`). Dehors : 2 660 segments au lieu de 2 835, 1 254 versets entièrement dehors. À juger : 161 questions pour 285 paires (ordre inverse) ; 643 questions, dont 281 fortes (d'autres متشابهات).
- **Second arrêt du calcul** : l'étape « couverture » ouvrait la porte sans dire quel découpage elle lisait ; elle le dit maintenant. Les 10 étapes gardées à la reprise ne dépendent pas de cette ligne.

### M-140 — D'autres متشابهات entrent, 349 paires de versets sortent, un texte dans l'autre (2026-12-30)
Écrit avant le calcul entier ; les comptes annoncés viennent d'une mesure sur les tables de M-139.
- **M-139 (1), tranchée : « c'est bon ».** 317 réponses, toutes « oui » (`jugements_autres.json`) : les 281 questions fortes et les 36 faibles de « Un segment tout entier dans un autre ». Les 326 autres faibles sont sans réponse : rien n'entre.
  1. Un « oui » met chaque texte de la question en face de tous les autres textes montrés : 1 900 paires nouvelles (1 160 par la même suite, 373 par les racines, 337 tout entier dans un autre, 30 du même moule, dont les 19 qu'un « non » retenait).
     48 autres étaient déjà au registre. 369 textes du dehors entrent. Aucune paire « incertaine » de M-138 n'est touchée.
  2. Quand un segment s'écrit de deux façons (31 paires), la page parlait du « premier texte » seulement ; la seconde écriture suit la première, car c'est le même segment.
  3. Même entrée « jugée », mêmes règles qu'en M-138 : à la fin, sans changer de numéro, et sans construire les familles par ressemblance.
  4. À surveiller à l'analyse : trois questions font 397 paires, `يَوْم ٱلْقِيَٰمَة` (198), `رَبّ ٱلْعَٰلَمِين` (126), `عِند رَبّهم` (73). Deux mots qui se répètent dans le même ordre sont une formule (M-135) : elles iront naturellement aux formules.
  5. Une paire (`قَالُوا لَا تَخَف` / 28:25) n'apparaît qu'après l'entrée de son premier texte ; elle ne lui a pas été montrée et n'entre pas.
- **M-137 (1), tranchée : « pour les 349 oui qu'elles sortent ».** Sans « oui », une paire de versets où tout est séparé sort et se lit dans « Versets : ce qui sort ». Ses 13 réponses sont gardées dans `jugements_versets.json`. Un « oui » sur la page fait revenir
  la paire. La protection (deux segments de ces versets font une paire) passe avant, comme en M-137.
- **Sa question : « un segment dans un autre fait-il partie de la typologie ? sinon il faut l'ajouter ».** À moitié : la colonne `inclusion` des fiches ne voyait que les mots écrits pareil, et la typologie n'en disait rien. Ajouté, cinquième question de la typologie :
  **l'un est-il tout entier dans l'autre ?** (`entiers.py`, colonne `entier`) : non ; tout entier, les mêmes mots ; tout entier, à la base près ; le même texte, à la base près. Les mots se suivent, dans le même ordre ; la واو seule ne compte pas.
  C'est une propriété de la paire : elle ne change ni sa forme ni son type, et la vue des paires reste simple. À l'analyse, un tel texte est le tronc d'une famille en arbre (M-139).
- **Son commentaire : « la racine ضرب aussi elle est commune »** (16:74 / 13:17). Juste : la page ne colorait que la suite qui avait fait trouver la question. Le registre, lui, colore tous les mots communs. Vérifié : S36772, ضرب y est en « même racine ».
- **Fait** : calcul entier, code `901b06d` (32 étapes du code `da425a8`, gardées à la reprise), 47 contrôles justes sur 47. Segments : 37 773 paires, dont 2 503 que l'auteur a fait entrer ; 36 614 au registre, 1 159 ailleurs. Versets : 43 695 paires ; 42 252 au
  registre, 1 443 ailleurs. Dehors : 2 291 segments (24 %) au lieu de 2 660. Un texte dans l'autre : 1 703 paires de segments (1 001 par les mêmes mots, 574 à la base près, 128 le même texte), 151 de versets.
- **Constat pour l'analyse** : les paires sans partie commune passent de 318 à 820. La partie commune ne lit que les mots écrits pareil, et beaucoup de paires acceptées n'ont que la même base ou la même racine. Le tronc des familles en arbre devra les lire (M-139).
- **Un arrêt au dernier contrôle** : la sorte « sort, sans oui » n'avait pas de page dans ce contrôle. Un test vérifie maintenant que chaque sorte qui sort a sa page.

### M-141 — Revue avant l'analyse : ce que les portes manquent, pages en double, noms des sourates (2026-12-30)
Demande de l'auteur : « assure-moi qu'il n'y a plus d'autres متشابهات possibles », un aperçu de ce qui reste dehors, revoir la logique des pages avant l'analyse, tout vérifier.
- **Un trou trouvé dans les portes.** Jusqu'ici (M-128 à M-140), on cherchait seulement du côté des textes sans aucune paire, ou d'un texte tout entier dans un autre. Entre deux textes déjà au registre, une longue suite
  dont un pronom change n'entre pas quand les textes sont longs, car les portes comptent surtout les mots écrits pareil : `مَا بَيْن أَيْدِينَا و مَا خَلْفنَا` / `مَا بَيْن أَيْدِيهم و مَا خَلْفهم` (19:64 / 21:28).
- **La règle de recherche** (`manquantes.py`), chaque texte contre tous les autres, sans les portes. Dit honnêtement : elle a été fixée après avoir regardé une première mesure et des exemples. La واو seule ne compte pas.
  1. `base` : au moins 4 mots qui se suivent, les mêmes à la base près, dont 2 mots pleins différents ;
  2. `racines` : la même chose, un mot au moins n'ayant en commun que sa racine ;
  3. `ordre` : au moins 4 mots pleins de même racine, dans le même ordre, la moitié des mots pleins des deux textes, sans se suivre.
  Une suite de trois mots seulement est une formule (M-43, M-135) : comptée, non proposée.
- **Mesuré** : 1 713 paires de segments manquent (488, 1 058, 167), pour 537 questions, dont 320 fortes (au moins 3 mots pleins différents dans la suite, 4 s'ils sont séparés ; 1 176 paires). En versets, 1 506 paires manquent sans lien par leurs segments ;
  164 resteraient si tout entrait. Page « Ce que les portes manquent ». **Rien n'entre avant l'accord de l'auteur** (question M-141 (1)).
- **Vérifié à part, sans le code du calcul** : le texte recomposé depuis l'inventaire est celui de Tanzil, lettre pour lettre, sur 6 236 versets (86 968 mots, les signes de récitation et les voyelles mis de côté) ; 10 515 segments, aucun à cheval sur deux versets ;
  aucune paire en double, aucun texte en paire avec lui-même, aucune référence inconnue ; 353 pages, aucun lien cassé.
- **M-96 (3), tranchée : « tu peux supprimer les pages en double ».** (a) la page « Porte » est supprimée ; ses deux graphiques étaient des colonnes, déjà retirées (M-118) : leurs nombres sont deux petits tableaux dans « Le matériau » ;
  (b) la couverture n'a plus de lignes « par vue » ; (c) la revue M-93 est aux archives.
- **M-96 (5), tranchée : « si ça n'encombre pas, oui ».** Le nom de la sourate est dans le titre de sa page, sur sa vignette, dans le tableau des sourates, et au survol des liens « sourate suivante » ; jamais dans les références ni dans les paires.
  Lu à chaque calcul dans le fichier KFGQPC du projet (licence non déclarée, dite à l'auteur), jamais recopié dans le dépôt.
- **M-125 (4) : en instance**, à sa demande. Ses premières réponses sont gardées, rien n'est appliqué.
- **Phrases périmées corrigées** : la porte « courte » (fondue depuis M-117) dans quatre pages ; « ne passent par aucune porte » (cadres courts) ; un nombre écrit à la main (dégradé) ; « ni dans les parties communes » (mots épars : c'est faux pour 7 777 paires) ;
  l'essai M-108 comptait les paires jugées comme « sortantes » ; M-138 à M-140 cités là où ils manquaient.
- **Deux pages d'archives datées** (`chiffres.html`, `2026-11-22_etat_des_lieux.html`) renvoyaient à la page « Porte » supprimée : leur lien mène maintenant à « Le matériau ». Rien d'autre n'y est changé.
- **Fait** : calcul entier au code d00e7e8 (3 627 s, 35 étapes), 47 contrôles justes sur 47 ; 352 pages, aucun lien cassé ; 53 fichiers de tests verts sur 53. Après le calcul, une phrase corrigée dans la page « Couverture » : elle disait que les mots
  de même base ou racine ne manquaient plus, ce que cette entrée contredit ; la page est refaite avec les mêmes nombres.
- **Non vérifié** : chaque nombre de chaque page contre les tables, un par un ; les contrôles et les tests en couvrent une partie. La recherche dépend de ses seuils (quatre mots qui se suivent, ou quatre mots pleins séparés) : au-dessous, elle ne propose rien.

### M-142 — Les plus ressemblantes de ce que les portes manquent entrent (2026-12-30)
Écrit avant le calcul entier.
- **M-141 (1), tranchée : « Oui, les fortes ».** Les 320 questions fortes (90 par la même suite, 143 par les racines, 87 séparées) font entrer 1 176 paires de segments, gardées une par une dans `jugements_manquantes.json`. Les 217 plus faibles (537 paires) restent dehors, sur
  la page « Ce que les portes manquent » ; il ne les a pas jugées.
  1. Seules les paires comptées sur la page entrent. Aucune n'avait reçu un « non » ou un « incertain » dans ses réponses d'avant.
  2. Même entrée « jugée », mêmes règles qu'en M-138 : à la fin, sans changer de numéro ; le tri des mots épars ne les sort pas ; elles ne construisent pas les familles par ressemblance.
  3. En versets, rien n'est ajouté à la main. Une paire de versets déjà trouvée mais sortie peut revenir au registre, si deux de ses segments font maintenant une paire (la protection de M-137).
  4. Attendu : les paires sans partie commune augmentent encore, car beaucoup n'ont que la même base ou la même racine (point 2 de la revue, pour l'analyse).
- **Le calcul entier, plus court** : « couverture » et « essai M-108 » ne lisent que les tables du calcul principal ; elles partent dès qu'il est fini, à côté des étapes qui se suivent (`tout.EN_FOND`). Mêmes étapes, mêmes contrôles.
- **Fait** : calcul entier, code `e17bfe5` (3 092 s, 35 étapes ; 3 627 s avant), 47 contrôles justes sur 47 ; aucun lien cassé ; 53 fichiers de tests verts (343 tests). Segments : 38 949 paires, dont 3 679 que l'auteur a fait entrer ; 37 790 au registre,
  1 159 ailleurs. Versets : 43 695 paires, 42 252 au registre : aucune n'est revenue. Dehors : 2 250 segments au lieu de 2 291. En versets, 610 paires manquent encore sans lien par leurs segments, au lieu de 1 506.
- **M-141 (1), suite : « je préfère les juger dans une page comme d'habitude »** (les 217). La page les montre toutes ouvertes ; réponses dans `validation_m141`. Rien n'entre avant.
- **Les 7 258 paires de trois mots : une correction.** M-141 les disait toutes « formules ». Mesuré : 6 330 ont leur suite dans l'inventaire des formules ; pour les 928 autres, elle n'y est pas (souvent un pronom ou une lettre change). Trois cas : 177 où la suite fait au moins
  la moitié du plus long texte (`تَوَكَّل عَلَى ٱللَّه`, 4:81 / 11:56) ; 295 qui ont au moins deux autres mots pleins communs, la moitié au moins de ceux du plus court ; 6 786 presque rien d'autre. Ces seuils ont été choisis en regardant les paires. Question M-142 (1).
- **Les paires sans partie commune : 919** (820 avant, dont 609 jugées, 156 par les racines, 55 par les bases). La seconde lecture (M-83, par la racine) donne une partie commune à 868 ; elle change aussi celle de 8 291 autres paires (compté sur les 37 773 d'avant).
  L'auteur l'avait préférée 38 fois sur 40 (M-86), jugement non aveugle sur ce point. Les autres n'ont en commun que des حروف, des pronoms ou de petits mots. Trois solutions lui sont proposées ; question M-142 (2).

### M-143 — Le tronc à deux étages ; les paires de trois mots à juger (2026-12-31)
Écrit avant le calcul.
- **M-142 (2), tranchée : « ok pour la C, deux étages ».** Pour chaque paire, la partie commune se lit comme dans la seconde lecture (M-83 : les mots identiques, et les mots alignés de même racine d'un même trou). Puis :
  1. **étage du haut, le tronc** : chaque mot à racine s'écrit par sa racine, `[عذب] [ألم]`, qu'il soit identique ou non dans la paire ; un mot sans racine s'écrit tel quel. Sans cela, `عَذَاب أَلِيم` / `عَذَاب أَلِيم` et `عَذَاب أَلِيم` / `عَذَابا أَلِيما` auraient deux troncs ;
  2. **étage du bas, les branches** : la suite telle qu'elle est écrite dans chaque texte. Deux formes différentes sont deux branches : la règle de l'auteur (le mot tel qu'écrit) est gardée ;
  3. autour d'un tronc d'un seul tenant se réunissent **tous** les textes qui le portent (M-139 : un texte peut être dans plusieurs arbres) ; autour d'un tronc en plusieurs morceaux, les textes de ses paires ;
  4. les parties communes d'aujourd'hui, mots écrits pareil seulement, gardent leur page et leurs tables ; le registre ne change pas. Les troncs emboîtés l'un dans l'autre ne sont pas encore reliés : c'est un travail de l'analyse.
- **M-142 (1), tranchée : « d'accord aussi pour les 7258 paires de trois mots ».** Page « Trois mots en commun : à juger » : les 177 paires où la suite fait au moins la moitié du plus long texte, puis les 295 qui ont au moins deux autres mots pleins communs
  et la moitié des mots pleins du plus court. Les 6 786 autres restent hors du registre. Rien n'entre avant ses réponses (`validation_m143`).
- **Fait, les troncs** (`troncs.py`, page « Troncs et branches », tables `troncs_souple.csv`, `troncs_aya.csv`). Segments : 38 898 paires sur 38 949 ont un tronc (38 030 avec les mots écrits pareil) ; 51 n'en ont pas. Versets : 43 694 sur 43 695.
  11 912 troncs en segments, dont 3 599 d'un seul tenant. La page montre les 4 085 qui ont au moins deux mots (la واو seule ne compte pas, M-135), dont un à racine, et trois textes ; 2 273 ont plusieurs branches. `[عذب] [ألم]` : 62 textes, 4 branches.
  Vérifié : chaque texte d'une paire porte bien le tronc d'un seul tenant de sa paire ; le tronc et ses deux écritures ont toujours le même nombre de mots.
- **Limite, dite sur la page** : la racine réunit parfois des mots éloignés (`[أله]` : `ٱللَّه` et `ءَالِهَة` ; `[سمو]` : `ٱلسَّمَاء` et `مُسَمّى`). Les branches les gardent séparés ; à voir à l'analyse.
- **Fait, les trois mots** (`manquantes_trois.html`) : 277 questions. 79 pour les 177 paires où la suite fait la moitié du texte. Pour les 295 autres, une question par suite réunissait jusqu'à 47 textes dont les autres mots communs différaient : il y a maintenant une question
  par ensemble de mots communs (198), ces mots écrits après le signe +.
- **Contrôles** : le calcul entier n'est pas refait, car les tables d'avant ne changent pas (la seconde lecture a trois colonnes de plus) ; les étapes touchées sont refaites, puis les 47 contrôles et tous les tests.

### M-144 — Les 217 questions jugées une par une (2026-12-31)
Écrit avant le calcul entier.
- **M-141 (1), tranchée : « c'est bon pour les 217 questions ».** 204 « oui », 12 « incertain », 1 « non », gardées avec leurs commentaires dans `jugements_manquantes.json`. Les « oui » font entrer 509 paires de segments ; les 28 paires des 13 autres questions restent dehors, sur la page.
  Mêmes règles qu'en M-142. Total des paires que l'auteur a fait entrer : 4 188.
- **Par sorte** : même suite, 79 « oui » sur 79 ; par les racines, 107 sur 107 ; mots séparés, 18 sur 31. Ses doutes sont tous dans les mots séparés.
- **Ses commentaires** :
  1. `قَالُوا يَٰمُوسَى …` (7:115, 10:80, 20:65, 26:43), « la 1 et la 3 sont claires, la 2 et la 4 aussi, mais les 4 ensemble ? » : 7:115 / 20:65 et 10:80 / 26:43 sont déjà des paires du registre ; les quatre paires qui restent dehors sont celles d'un groupe à l'autre. De même
     « 1 et 2 se ressemblent plus » : 2:231 / 2:244 est déjà une paire. Rien à changer.
  2. 12:67 / 12:68, « il y a aussi أغني / يغني » : la page ne colorait que la suite ; le registre colore tous les mots communs.
  3. `مِن قَبْل أَن يَأْتِى`, « des mots se répètent dans quelques-uns, يوم, عذاب ; qu'est-ce qu'on peut faire ? » : le tronc à deux étages les a déjà : `مِن [قبل] أَن [أتي]` (9 textes), puis `… [يوم] لَا` (2:254, 14:31, 30:43, 42:47) et `… [عذب]` (39:54, 39:55, 71:1). Ce sont des troncs plus longs, contenus dans le premier ;
     il manque le lien de l'un à l'autre. Question M-144 (1).
- **Fait** : calcul entier au code `12e57bb` (3 294 s, 35 étapes), 47 contrôles justes sur 47 ; 354 pages, aucun lien cassé ; 54 fichiers de tests verts (350 tests). Segments : 39 458 paires, 38 299 au registre, 1 159 ailleurs. Versets : 43 695 et 42 252, inchangés.
  Dehors : 2 222 segments au lieu de 2 250. Troncs : 4 152 montrés.

### M-145 — Les troncs contenus l'un dans l'autre ; l'ordre inverse jugé (2026-12-31)
Écrit après des essais à part, avant le calcul entier.
- **M-144 (1), tranchée : « oui, relie les troncs contenus les uns dans les autres ».**
  1. Un tronc est contenu dans un autre si chacun de ses morceaux d'un seul tenant se trouve d'un seul tenant dans un morceau de l'autre, dans le même ordre. Le plus long est placé sous le plus long de ceux qu'il contient ; les autres sont nommés (« contient aussi »).
  2. Un texte autour d'un tronc est aussi autour de celui qui est contenu dedans.
  3. La واو seule ne fait pas un étage (M-135) : un tronc qui n'ajoute qu'elle est fondu avec l'autre. Un tronc croisé (ses textes n'ont pas tous le même ordre) ne va que sous un tronc d'un seul tenant.
  4. Mesuré en segments : 4 152 troncs montrés, dont 1 329 ouvrent la liste, 2 142 sont placés sous un autre et 681 sont fondus. `مِن [قبل] أَن [أتي]` (9 textes) a sous lui `… [يوم] لَا` (4) et `… [عذب]` (3).
- **M-125 (4), tranchée : « je suis d'accord pour tes propositions 1, 2, 3 ».** Ses 161 réponses (41 « oui », 86 « incertain », 34 « non », 285 paires de segments) sont gardées avec leurs commentaires dans `jugements_inverses.json`.
  1. « oui » : les 64 paires restent. « non » : les 119 paires sortent.
  2. « incertain » : la distance décide. La paire reste (18) si, dans les deux textes, deux des mots communs se touchent ou n'ont qu'un mot entre eux (la واو seule ne compte pas) ; sinon elle sort.
  3. Les 5 paires de `لَا إِلَٰه إِلَّا هُو` / `مَا مِن إِلَٰه إِلَّا ٱللَّه` restent.
  4. Les paires sorties se lisent sur la page « Ordre inverse ».
- **Deux corrections, trouvées en l'écrivant.**
  (a) La distance annoncée à l'auteur était dite « entre les deux mots inversés ». Elle était mesurée entre deux mots communs quelconques ; avec trois mots communs ou plus, ce ne sont pas toujours ceux qui s'inversent. Entre les mots qui s'inversent vraiment, sont proches :
  20 « oui » sur 64, 5 « incertain » sur 102, 14 « non » sur 119. La tendance reste, plus faible. Des 18 paires gardées, 5 seulement ont une vraie inversion proche ; les 13 autres sont gardées quand même, comme il l'a accepté.
  (b) Quatre des 79 paires qui devaient sortir (7:188 / 36:54, 10:49 / 36:54, 13:22 / 13:25, 17:59 / 17:94) ont leurs mots dans le même ordre : l'équation choisie laissait de côté un mot de même racine. Elles étaient sur la page par erreur ; elles restent. Il en sort donc 75.
- **La règle a été trouvée en regardant ses réponses** : elle les résume, elle ne les prouve pas.
- **En versets**, le même tri que pour les segments (M-137), avec la même protection. Mesuré avant le calcul, sur 1 042 paires sans réponse : 227 sortent (171 « non », 56 « incertain » éloignés), 218 restent par une règle, et 597, d'autres ensembles de mots, restent sans réponse.
- **L'inversion, propriété ou famille ? (question M-145 (1)).** Il hésite et demande un avis. Mesuré : 740 paires de segments ont deux voisins qui échangent leur place (M-96 (2)) ; dans 605 d'entre elles, les deux textes partagent aussi une suite d'au moins deux mots
  (par la racine, la واو seule ne compte pas). Les mots marqués font 375 cas différents ; 241 n'ont qu'une paire. Avis donné : une propriété de la paire, et une page qui réunit les 740 paires par échange.
- **M-145 (1), tranchée : « Oui, une propriété ».** Page « Les inversions » (`inversions.py`, table `inversions.csv`). Un échange est fait des deux parties qui changent de place, sans tenir compte de leur ordre ; un mot à racine est écrit par sa racine. Les 740 paires donnent 347 échanges,
  dont 138 dans plusieurs paires (les « 375 cas » ci-dessus ne comptaient que les mots marqués, tels qu'écrits). Le plus fréquent : `[فسد]` ⇄ `فِى [أرض]`, 27 paires. Deux parties : un mot à racine de chaque côté ; d'un côté, seulement des حروف, des pronoms ou des mots sans racine.
  Rien n'est ajouté au registre ni retiré. À l'analyse, l'inversion entre comme propriété de la paire.
- **Fait** : calcul entier au code `eaa2068` (3 278 s, 36 étapes), 47 contrôles justes sur 47 ; 355 pages, aucun lien cassé ; 55 fichiers de tests verts (359 tests). Segments : 39 458 paires, 38 105 au registre, 1 353 ailleurs. Versets : 43 695, 41 952 et 1 743.

### M-146 — Les paires de trois mots rangées ; « Formules » dans la description (2026-12-31)
Écrit avant le calcul entier.
- **M-143 (1), ses réponses** : 126 questions sur 277, toutes « oui », dont les 79 où les trois mots font la moitié du texte (177 paires). Mais ses remarques nuancent les autres : « il y a la partie fixe et le reste de proche en proche », « deux parties fixes », « plutôt dans la logique
  de la formule », « presque deux parties communes », « par une partie commune seulement ». Il a demandé de finir les 151 questions restantes après en avoir parlé.
- **La règle, acceptée (« oui dans formules »)** :
  1. les trois mots font au moins la moitié du plus long texte : au registre (177 paires, toutes jugées par lui) ;
  2. sinon, les deux textes ont une seconde partie commune, au moins deux mots voisins des deux côtés, l'un d'eux à racine (la واو seule ne compte pas) : au registre (42 paires, comme `ٱنصُرْنَا عَلَى ٱلْقَوْم` + `قَالُوا رَبّنَا`, 2:250 / 29:30) ;
  3. sinon, une seule partie fixe et des mots dispersés : la paire se lit dans « Formules », sous sa partie fixe (253 paires). Elle garde un numéro et reste dans les tables de l'analyse, comme celles de M-135.
- **Ce que la règle change à ses réponses, dit clairement** : 102 paires auxquelles il avait répondu « oui » vont dans « Formules » et non au registre ; c'est sa décision d'aujourd'hui. 182 paires n'ont pas eu de réponse de lui : elles sont notées « par la règle ». Tout est dans `jugements_trois.json`, avec ses 21 remarques.
- **La règle a été trouvée en regardant ces paires** : elle les résume, elle ne les prouve pas. « Voisins » est lu dans l'alignement du registre (choix « proche », M-98).
- **Le rangement** : « Formules » quitte « Les parties communes » (analyse) pour une entrée à elle dans la description, à côté des paires. Le registre part des deux textes ; « Formules » part de la suite de mots qui revient.
- **Au calcul** : 472 paires de plus en segments (39 930), 219 au registre et 253 ailleurs ; aucun numéro d'avant ne change. Au tri des versets, seules les 219 protègent leurs versets (M-137).
- **Gardé pour l'analyse** : ranger les textes d'un tronc de proche en proche (premier essai prévu sur `مِن دُون ٱللَّه`) ; « deux parties fixes » comme type possible de la typologie.
- **Fait** : calcul entier au code `62c9d32` (3 138 s, 36 étapes), 47 contrôles justes sur 47 ; 355 pages, aucun lien cassé ; 56 fichiers de tests verts (364 tests). Segments : 39 930 paires, 38 324 au registre, 1 606 ailleurs (dont 811 dans « Formules »). Versets : 43 695, 41 952 et 1 743, inchangés.
  Dehors : 2 203 segments au lieu de 2 222. Troncs montrés : 4 220. Il ne reste aucune paire de trois mots à juger ; les 6 786 autres ne tiennent qu'à trois mots.

### M-147 — Les six petits réglages (2027-01-01)
- **M-96 (1) et (2), tranchées : « ok pour 1-2 ».** Deux couleurs, même base et même racine ; l'ordre inverse entre voisins. Rien ne change.
- **M-96 (4), tranchée : « ok » pour le survol.** Le trait « place non unique » ne se voit plus qu'au survol ; la légende le dit. Il touche 2 658 mots seuls partagés sur 16 291 (un sur six, et non la moitié : ce chiffre datait d'avant M-108). Fait dans les pages existantes par le même remplacement que dans le code ; le prochain calcul entier les réécrira.
- **M-98 (1), acceptée, avec une demande : « vérifie s'il y a des problèmes de méthode ».** Mesuré sur les 39 930 paires de segments :
  1. *ce qui va* : les suites de mots identiques sont les mêmes avec les deux lectures, dans toutes les paires ; les parties communes ne dépendent donc pas de la règle. La règle dépend peu de l'ordre de lecture : en échangeant les deux textes, 414 paires changent (1 %, la واو non comptée), contre 2 451 avec l'ancienne lecture ;
     en lisant depuis la fin, 371 contre 2 816 ;
  2. *problème 1* : deux lectures coexistent. La description (registre, inversions, typologie des mots, vue des حروف) lit « proche » ; la porte, la typologie des paires, la seconde lecture et les troncs lisent encore l'ancienne. Elles diffèrent dans 1 698 paires (4,3 %, la واو non comptée). Question M-147 (1) ;
  3. *problème 2* : dans ces 414 paires, deux choix se valent (5:73 / 8:10 : deux fois `إِلَٰه`, un seul `ٱللَّه`) ; le programme en prend un. La marque « place non unique » ne le dit que pour un mot identique, pas pour un mot de même base ou de même racine ;
  4. *limite* : un mot identique éloigné passe avant un mot de même racine collé à la partie commune. 145 cas (2:190 / 4:76 : `قَٰتِلُوا فِى سَبِيل ٱللَّه` / `يُقَٰتِلُون فِى سَبِيل ٱللَّه`, mais `يُقَٰتِلُون` est pris par `يُقَٰتِلُونَكُم`, même base). C'est l'ordre « identique, base, racine », voulu ; à savoir en lisant.
- **M-99 (1), sa question : la coupe sert-elle seulement à trouver la base, ou les morceaux sont-ils considérés séparés ?** Vérifié : les 77 433 mots écrits (sans la basmala d'ouverture) sont tous entiers dans l'étude ; seule la و de conjonction est à part (9 535, D-02). La coupe sert à trois choses : la base ; la page « Composition des mots » ;
  la lecture du bord du mot dans les moules et dans la vue des حروف (`قَبْلـ▢`‏, فَ / ∅). Jamais un morceau n'est compté comme un mot commun. Pour يَٰ et هَٰ : 3 couples de mots face à face seulement en dépendent (`أَيُّهَا` / `يَٰأَيُّهَا`, 4:133 / 27:16…). `هَٰذَا` et `ذَٰلِك` ont deux bases différentes.
- **M-134 (3), son avis : « la même base », à vérifier dans les livres.** Vérifié, pour cette seule question de langue :
  سيبويه, الكتاب, premier volume : au pluriel, le mot reçoit deux ajouts (« زائدتان »), و ou ي puis ن ; il donne المسلمون et المسلمين comme le même mot, et fait le même constat pour le verbe (يفعلون). عباس حسن, النحو الوافي, t. 1, p. 137 : « سالم » veut dire que la صيغة du singulier reste intacte.
  الدرر السنية : on peut enlever ون / ين et retrouver مسلم. Donc ون / ين ne sont pas dans la base, comme la terminaison du verbe (sa décision de M-99 : `قَالُوا` = `قَال` + pronom).
  - Conséquence : si ون / ين s'enlèvent, `كَافِر` a lui aussi la même base. Question M-134 (3), reformulée.
  - Mesuré, couples aujourd'hui « même racine » qui passeraient à « même base » : ون / ين, 26 (16 avait été dit à l'auteur : les mots avec une lettre collée avaient été oubliés) ; avec le singulier et le duel, environ 103 en tout ; avec le féminin en ات, environ 290 de plus.
  - À ne pas toucher : `شَيَٰطِين`, `مَسَٰكِين`, `قُرُون`, où ين / ون sont dans le mot (pluriel brisé).

### M-148 — La structure avant l'élément ; une seule base au singulier, au pluriel et au duel ; le X du segment seul ; la dernière recherche (2027-01-01)
Les règles 1 et 2 ont été choisies après des essais sur les paires ; elles sont écrites avant le calcul entier.
- **M-147 (1), tranchée : une seule règle pour l'analyse aussi, avec sa réserve : « prioriser le mot de même racine collé à la partie commune (la structure passe avant l'élément) ».** Mon avis demandé : il a raison. Essayé sur les 39 930 paires de segments :
  1. *la règle* : les suites de mots identiques d'abord ; puis, à chaque bord d'une partie commune, le couple qui la touche dans les deux textes s'il est identique, de même base ou de même racine (le plus proche d'abord), et de proche en proche ; puis seulement les mots seuls, le plus près (M-98) ;
     le bord du texte en fait partie : un même mot plein qui ouvre les deux textes, ou qui les ferme, reste en face de lui-même. Précision trouvée par un test, après l'essai : sans elle, 18:67 / 18:72 mettait `قَال` en face de `أَقُل` ;
  2. la partie commune doit avoir au moins un mot plein : `و مَا` n'attire rien. Même idée que M-104 et M-113. Ces deux précisions sont les miennes, non les siennes ;
  3. 257 paires changent, dont 125 sur un mot plein ; le nombre de mots face à face reste le même (140 identiques de moins, 77 de même base et 63 de même racine de plus). En échangeant les deux textes, 388 paires changent, contre 414 avant ;
  4. nettement mieux : 22:70 / 28:78 `أَلَم تَعْلَم أَنّ ٱللَّه` / `أَوَلَم يَعْلَم أَنّ ٱللَّه` ; 2:190 / 9:111 `قَٰتِلُوا فِى سَبِيل ٱللَّه` / `يُقَٰتِلُون فِى سَبِيل ٱللَّه`. Discutable : 16:27 / 47:16, où `قَال` prend `قَالُوا`, collé, et laisse un `قَال` plus loin ;
  5. dans le premier recensement (deux changements au plus), 3 paires sortent et 1 entre : leurs mots sont les mêmes, le compte des changements non (9:55 / 9:85 : `فَلَا` est maintenant en face de `لَا`). Elles restent au registre ;
  6. cette règle sert partout (`pairs.LECTURE`) : registre, typologie, parties communes, troncs, familles, règles. Les portes gardent leur lecture (M-138), pour que rien ne sorte.
- **M-99 (1), tranchée : « ok ».** La coupe reste comme elle est.
- **M-134 (3), tranchée : « oui, une seule base ».** Singulier, pluriel en ون / ين, duel.
  1. Une fin n'est enlevée que si l'annotation dit le mot pluriel masculin ou duel et que ce qui reste est son singulier. `شَيَٰطِين`, `مَسَٰكِين`, `قُرُون`, `سِنِين` ne bougent pas. Table relue mot à mot, suivie par git : `terminaisons.json` (620 bases, 2 464 mots).
  2. Le ي du singulier est rendu : `مُهْتَدُون`, `مُهْتَدٍ` et `مُهْتَدِى` ont la même base. Les mots irréguliers sont traités un par un (`أَبَوَيْه` / `أَب`, `ٱلْأَعْلَوْن` / `ٱلْأَعْلَى`, `مُلَٰقُوا` / `مُلَٰقِيه`…).
  3. Un contrôle qui existait (M-134 : deux mots réunis doivent avoir le même lemme) a montré cinq fausses réunions d'un nom et d'un verbe : `كَفَّيْه` / `كَفَّ`, `صَدَفَيْن` / `صَدَفَ`, `مَرَّتَيْن` / `فَمَرَّت`, `بَنُون` / `بَنَوْا`, `عَمُون` / `عَمِى`. Corrigées avant le calcul.
  4. Aux portes : 8 paires entrent en segments, 2 en versets ; aucune ne sort.
  5. Laissés : le féminin en ات (environ 290 couples) ; `هَاد` / `هَادِى`, le même phénomène au singulier seul.
- **Le X du segment seul : il a raison.** X y marquait ce qui revient tel quel, donc ce qui est fixe. Maintenant une lettre est ce qui varie ; ce qui est fixe (les حروف, les mots qui reviennent) est écrit en toutes lettres. 64:1 : `X مَا فِى Y و مَا فِى Z`. Une racine qui revient sous une autre forme garde sa lettre : X, X′.
  La typologie a le même défaut : `x ▢ y`, où x et y sont les parties communes ; et la répétition (M-89), où X est ce qui se répète. Question M-148 (1), rien de changé.
- **La revue des portes, de la typologie et de la suite.** Voir « Fait ».
- **La dernière recherche.** Les portes et M-141 cherchent des mots presque pareils, ou la même suite. Restaient des textes courts qui ont les mêmes racines sous d'autres formes ou dans un autre ordre. Règle dans `dernieres.py` : trois racines communes qui font les trois quarts du plus long, quatre qui en font 60 %, ou deux racines rares.
  Il en reste : 65 questions fortes en segments (118 paires), 3 en versets ; et 270 plus faibles (أله, علم, قول…). Page « La dernière recherche : à juger ». Rien n'entre avant sa réponse.
- **Fait** (calcul entier, code `62de525`, 3 319 s, 37 étapes ; 47 contrôles justes sur 47 ; aucun lien cassé) :
  1. *les portes* : 39 938 paires de segments (+8, aucune ne sort), 43 697 de versets (+2, aucune ne sort). Après le tri : 38 332 et 41 956 au registre ; 1 606 et 1 741 ailleurs ;
  2. *la revue* : quatre phrases dépassées corrigées (la revue des portes, la page du matériau, la typologie, l'état de l'étude, dont le tableau des décisions s'arrêtait à M-98) ;
  3. *à décider* : la typologie, les parties communes et les familles comptent encore les paires sorties du registre (question M-148 (3)) ;
  4. *la dernière recherche* : 65 questions nettes en segments (118 paires), 3 en versets ; 270 plus faibles (707 paires) ;
  5. *un défaut trouvé en relisant la page du segment seul* : la formule se rangeait à l'écran de gauche à droite (X à gauche), à l'inverse du verset. Corrigée : X est à droite, comme le premier mot. Page refaite seule, après le calcul ;
  6. *les tests* : 57 fichiers ; un seul échec, et il montre une paire nouvelle : 39:14 `قُل ٱللَّه أَعْبُد مُخْلِصا لَه دِينى` / 98:5 `لِيَعْبُدُوا ٱللَّه مُخْلِصِين لَه ٱلدِّين`. La base commune de `مُخْلِصا` et `مُخْلِصِين` lui donne trois mots de suite et deux autres mots pleins communs. Elle n'entre pas avant la réponse de l'auteur (M-148 (1)) ; le test la nomme.

### M-149 — La pause : une remarque dans l'analyse des versets (2027-01-01, décision de l'auteur « Oui, une remarque » ; ferme M-119 (2))
- Une suite commune de 3 mots ou plus passe par-dessus une pause dans 378 paires de versets (code `62c9d32` ; 386 avant les derniers tris) : 87 suites différentes, 6 mots au plus, surtout des raccords (`ٱللَّه إِنّ ٱللَّه`, 64 fois). Toutes sont déjà au registre des versets : aucune n'est perdue.
- Décision : ni les portes ni les segments ne changent ; pas de famille à part. À l'analyse des versets, la paire porte la remarque « la partie commune traverse une pause », une propriété, comme l'ordre inverse (M-145). La vue des paires reste simple.
- À faire à l'étape de l'analyse ; rien n'est encore écrit dans le programme.

### M-150 — Tout sur GitHub, les archives par sujet, les 68 questions discutées (2027-01-01)
- **M-141 (2), tranchée : « les sept pages d'essais vont aux archives (mais après il faut que l'archive soit organisée) ».** Essais M-96, M-98, M-104, M-108, M-116, M-119 et listes M-106. Les archives sont refaites (`archives.py`) : 31 pages en cinq sujets (les portes ; les mots ; la typologie ; réunir les textes ; l'étude d'ensemble), dans l'ordre du temps ; pour chacune, son nom, sa date, ce qu'elle montrait, ce qu'elle a donné, et la page d'aujourd'hui. Rien n'est supprimé. Une page d'archive dit en haut qu'elle est ancienne. Ces essais sortent du calcul entier : rien ne lit leurs tables (`pause_versets.csv`, M-149, sera refaite avec la remarque).
- **GitHub, sa demande : « d'une façon systématique ».** Vérifié : les trois branches sont envoyées, rien ne manque. Une faille trouvée : ses réponses brutes sont dans `sorties/`, que git ne suit pas ; seules les réponses déjà appliquées étaient à l'abri. Elles sont maintenant recopiées dans `reponses/`. `python -m etude.envoi`, à la fin de chaque lot, les recopie et compare avec GitHub.
  Dans le dossier principal (`D:/Coran-Claude`), 32 fichiers modifiés ou nouveaux ne sont pas enregistrés ; ce n'est pas à cette étude d'y toucher : dit à l'auteur.
- **M-148 (1), la paire 39:14 / 98:5 : « oui ».** Elle entre au prochain calcul entier, avec les 68.
- **M-148 (1), les 68 questions : ses réponses, et « je vois des متشابهات partout ! donne-moi ton avis (essaie de les évaluer seul et on discute) ».**
  1. Lui : 45 oui, 21 incertain, aucun non, 2 sans réponse. Moi, avant d'ouvrir ses réponses (sauf les 6 premières, entrevues en ouvrant le fichier) : 41 oui, 19 non, 6 incertain, 2 mélangées (`reponses/avis_claude_m148.json`). Oui tous les deux : 34. Là où j'ai dit non, il a dit incertain 13 fois, oui 5 fois.
  2. Mon critère, pour la forme seule : passe-t-on d'un texte à l'autre par quelques changements visibles, ou ont-ils seulement les mêmes racines dans deux phrases différentes ?
  3. Ses remarques reviennent à « les deux mots qui se suivent » (trois fois). Mesuré après coup : quand deux mots pleins communs se suivent dans le même ordre des deux côtés, il dit oui 29 fois sur 35 ; sinon 16 fois sur 31. Trouvé en regardant ses réponses : cela les résume, cela ne prouve rien.
  4. Proposé, rien d'appliqué : trois sortes de liens. (a) la même phrase dite autrement : متشابه, au registre ; (b) seulement deux mots qui se suivent : « Formules », règle de M-135 ; (c) les mêmes racines, deux phrases : ni l'un ni l'autre, gardées à part pour l'étude des racines, ce qu'il appelle « la combinatoire ». (c) serait une notion nouvelle : à lui de la valider.
  5. Avec cela, les 68 donnent : 47 au registre (dont 2 questions où seule une partie des textes va ensemble), 3 dans « Formules », 18 en (c). À discuter avec lui : 14:22 / 7:194, 11:17 / 22:72, 16:87 / 33:44, 17:95 / 25:7, et six « incertain » que je vois oui.
- **Fait** : 58 fichiers de tests ; un seul échec, dans `test_m96` (il attendait l'essai M-96 dans la navigation), mis à jour. 47 contrôles justes sur 47.

### M-151 — Trois sortes de liens ; les cas limites ; revue du mot et du segment (2027-01-01 ; règles écrites avant le calcul)
- **M-150 (1), tranchée : « je suis d'accord avec ton analyse : oui, trois sortes ».** (a) la même phrase dite autrement : registre ; (b) une seule partie fixe de deux mots voisins : « Formules » ; (c) les mêmes racines dans deux phrases différentes.
- **(c) est une limite, selon ses mots** : « la limite des تشابهات des structures et pas des racines ». Une page « Les cas limites » la montre au lecteur ; elle pourra servir à l'étude des racines.
- **Ce qui est appliqué** (`jugements_derniers.json`, une ligne par question, paire par paire ; sa réponse brute reste écrite à côté) :
  1. au registre : 47 questions, dont deux en partie (4:58 et 4:134 ensemble, sans 11:20 ; 7:70 avec les autres, sans 46:16), et la paire 39:14 / 98:5 ;
  2. dans « Formules » : `ٱلْحَيَوٰة ٱلدُّنْيَا` … `ٱلْـَٔاخِرَة` ; `ءَال لُوط` ; `دَعَا` … `ٱسْتَجَاب` (7:194 / 14:22) ;
     et deux cas que j'avais mis à tort dans les limites : 3:185 / 31:33 (`ٱلْحَيَوٰة ٱلدُّنْيَا`) et 26:22 / 43:59 (`بَنِى إِسْرَٰءِيل`). Ils ont deux mots voisins de même base des deux côtés ; la règle (b) qu'il a acceptée les met ici. Vu en relisant la page ; un test l'empêche désormais ;
  3. cas limites : 16 questions, et ce qui reste des deux questions partagées. Aucun n'a deux mots pleins voisins de même base des deux côtés.
  4. Deux paires sont des versets (15:31 / 20:116, 20:7 / 67:13) : elles entrent au registre des versets, le premier cas de ce genre.
- **Les 270 questions plus faibles** ne sont pas lues une à une : on s'arrête là. Elles sont au bas de la page des cas limites, où l'auteur peut encore en sauver une. La page « La dernière recherche : à juger » n'a plus d'objet et disparaît.
- **La revue du mot et du segment** (sa demande : « revoir profondément », « je ne sais pas trop ce que je veux voir ») : page « Revue : le mot et le segment ». Elle mesure et propose ; elle ne change aucun calcul.

#### M-151 : ce que la revue du mot et du segment a trouvé (mesuré sur les paires de segments du registre, avant l'entrée des 89 paires ; chiffres à jour dans la page)
- **Le mot.** 31 257 fois un mot est en face d'un mot différent : même base 44 % (le bord seul change), même racine et autre base 31 %, deux racines 15 %, les autres 10 %.
  1. *Une coupe faite de deux façons* : `عَلَيهم` = `عَلَي` + pronom, mais `لَهم` = lettre `لَ` + base `هم` (2 042 mots). Donc `لَهم` / `لَكُم` n'ont pas la même base, et `لَهم` / `هُم` l'ont. L'inverse de ce que M-101 disait (« ce qui reste, ل, ب »).
  2. *La lettre de personne* : la fin du verbe est coupée (M-99), pas son début. `يَعْلَمُون` / `تَعْلَمُون` : 1 084 couples, 975 paires, cachés dans « même racine, autre base ».
  3. *La racine أيي* : l'annotation la donne à `أَيُّهَا` et à `ءَايَة` ; 25 couples faux dans le registre, 210 mots.
  4. *Le catalogue* compte l'écriture : 54 débuts pour 34 par les lettres, 114 fins pour 89.
  5. *L'intérieur de la base* n'est pas décrit : 625 couples de deux racines dans le même moule (`أَلِيم` / `عَظِيم`), dont 508 à la fin des deux textes. Lisible dans l'écriture pour 65 % des mots à racine. Proche du وزن : règle 4, à l'auteur de décider.
- **Le segment.** Les mêmes changements tombent à 73 % dans ce qui varie, à 17 % au bord d'un mot fixe, à 5 % dans un mot fixe remplacé, à 4 % entre les deux. Les mots fixes (sans racine, sauf les noms propres) font 41 % des mots : la lecture « fixe et variable » tient.
  1. Un segment seul est une formule ; l'équation demande plusieurs segments de même formule (`إِنّ فِى ذَٰلِك لَـX لِـY`, 11 textes).
  2. Ses limites : 42 % des X ont trois mots ou plus ; 11 % seulement des paires ont la même formule des deux côtés ; « Le segment seul » et « Les moules » n'ont pas la même définition de ce qui est fixe ; les lettres collées ne s'y voient pas.
- **Rien n'est changé.** Questions M-151 (1) à (3).

## M-152 : les réponses de l'auteur sur la revue du mot et du segment (2027-01-01)
**Demande de l'auteur** : « d'accord pour réviser les points 1 et 2. pour 3: je ne sais pas c'est la meme racine ou est le tort? fais toi aider par les classiques de la langue arabe [...] pour ce qui est à ajouter: je prevois une lecture de ce travail à travers les catégories de الصرف و النحو mais si tu trouves quelquonque utilité pour cela ici tu m'expliques. d'accord pour une seul définition pour ce qui est fixe dans le segment seul et les moules. pour les cas limites je te laisse faire, mais je propose d'ajouter les 270 qui reste ».

**Protocole, écrit avant le calcul.**
1. **`لَهم` est coupé comme `عَلَيهم`.** Quand l'annotation sépare une lettre de la préposition (P : `لـ`, `بـ`) et un pronom qui la suit, la base du mot est cette lettre, et le pronom est la case après. Le pronom indépendant reste une base (`هُم`, `فَهُم`, `لَهُو` : le `لَ` d'insistance n'est pas une préposition). Conséquences attendues, à compter paire par paire : `لَهم` / `لَكُم` ont la même base ; `لَهم` / `هُم` ne l'ont plus. Des paires peuvent entrer par la porte « bases » ou en sortir : les entrées et les sorties sont données, aucune n'est cachée. Les réponses déjà données par l'auteur restent appliquées.
2. **« même verbe, autre personne »** : deux mots que l'annotation donne pour des inaccomplis (IMPF), de même racine, dont les bases ne diffèrent que par la lettre du début (ي ت ن أ). Un nom de plus dans la typologie, pris dans « même racine, autre base ». La base, les couleurs et les portes ne changent pas.
3. **`أَيُّهَا` et `ءَايَة`** : vérifié dans المفردات (الراغب), لسان العرب, الصحاح et تاج العروس. Les dictionnaires rangent أيّ et آية sous la même entrée, et les anciens discutent l'origine de آية. L'annotation ne se trompe donc pas. **Rien n'est changé** ; « à tort », dans la revue, était trop fort : retiré.
4. **L'intérieur de la base** : gardé pour la lecture par الصرف et النحو que l'auteur prévoit. Expliqué, non appliqué.
5. **Une seule définition de ce qui est fixe** (« Le segment seul », « Les moules ») : les mots sans racine qui ne sont pas des noms propres, et les lettres collées avant un mot à racine ou un nom propre (`بِـ`, `لِـ`, `كَـ`, `فَـ`, `سَـ`, `أَ`, et le `لَ` d'insistance). L'article n'en est pas. Une seule fonction, lue par les deux pages. Sous chaque formule, les autres textes qui l'ont.
6. **Les 270 questions restantes** (707 paires) entrent aux cas limites. La règle de M-151 reste : si deux mots pleins se suivent dans les deux textes, avec les mêmes bases et dans le même ordre, c'est une formule commune, et la paire va à « Formules ». Lues une à une avant de décider. L'auteur garde la possibilité de sauver une question.

**Écart avec le protocole, trouvé pendant le calcul.** Le point 1 devait seulement faire bouger quelques paires à la porte. Il a aussi fait voir des suites que les portes ne prennent pas et que la recherche M-141 ne voyait pas : `لَكُم` et `لَهم` avaient deux bases, et ils coupaient la suite en deux. Décision 1 c ci-dessous, prise après avoir vu ces paires.

**Ce qui est fait.**
1. **La coupe.** 1 910 mots ont maintenant la préposition pour base (`لَ`, `لِ`, `بِ`) et le pronom après.
   - a. À la porte des segments : 125 paires entrent, 59 sortent. À celle des versets : 86 entrent, 53 sortent (32 de ces 53 restent liées par leurs segments).
   - b. Les 59 ont été lues une à une. **38 sortent vraiment** : seul `لَهم` mis en face de `هُم` les tenait (2:10 / 8:33, 16:53 / 2:107…). **9 restent au registre**, parce qu'autre chose les tient : 3:107 / 11:106, 21:102 / 25:16, 21:28 / 36:45, 13:11 / 20:110, 3:91 / 5:36, 23:57 / 67:12, 40:56 / 42:35, 12:40 / 21:98, 20:75 / 98:7. **12 vont à « Formules »**, une seule partie fixe les tient (`مِن ٱلسَّمَاء مَاء`, `مَن يَشَاء مِن عِبَاده`, `سَبِيل ٱللَّه`…). En versets, 9:114 / 9:115 reste aussi. C'est un jugement de lecture, pas un calcul.
   - c. **78 paires nouvelles** ont une suite commune que l'ancienne coupe cachait : 74 suites de quatre mots ou plus, 4 de trois mots qui font la moitié du texte. Exemples : 9:37 / 35:8, 18:84 / 28:6, 3:66 / 11:46, 11:14 / 28:50, 32:9 / 46:26. L'auteur a accepté toutes les questions de ces sortes (M-142, M-144, M-146) ; elles entrent par la même règle, et il ne les a pas lues. Liste : « Ce que les portes manquent », dernière partie.
2. **« même verbe, autre personne »** : les lettres du début et les signes sont comparés. La première mesure (1 084 couples, par les lettres seules) en comptait de faux : `يَعْلَم` / `تُعَلِّم`, actif / passif.
3. **أيّ / آية** : rien n'est changé.
4. **L'intérieur de la base.** À quoi il servirait ici : sur les couples de deux racines différentes, 625 ont le même moule (`أَلِيم` / `عَظِيم`), dont 508 au dernier mot des deux textes. Il ne sert ni à trouver les paires ni à les ranger ; il dit pourquoi deux fins sonnent pareil, et il sera le pont vers la lecture par الصرف. Une lettre de la racine est cachée dans 35 % des mots à racine (`قَال`). La fonction qui le lit (`moule_du_mot`) est dans le code 45e4d7b, `etude/revue_mot_segment.py`.
5. **Ce qui est fixe** : module `fixe`, lu par « Le segment seul » et « Les moules ». Dans « Les moules », une lettre collée n'est fixe que si tous les textes de l'équation l'ont. « Le segment seul » montre les équations : les moules que plusieurs segments ont, avec leurs solutions.
6. **Les questions restantes** : `jugements_restes.json`, une ligne par paire. 150 paires ont deux mots pleins voisins : « Formules ». Les autres sont aux cas limites, rangées sous leur racine commune la moins répandue. En les lisant, j'en ai mis 19 questions (47 paires) à part, parce qu'elles ressemblent le plus à de vraies paires (`إِنّ ٱللَّه كَان` / `و كَان ٱللَّه`, 7:34 / 71:4, 2:88 / 4:155…) : l'avis de l'auteur est demandé. Les paires de versets qui ont deux mots voisins restent aux cas limites, avec cette remarque.

La page « Revue : le mot et le segment » est aux archives.

**Un contrôle arrêté à tort.** Le calcul s'est arrêté à la répétition : 39 paires « différentes » de l'essai M-79. Je les ai lues : toutes sont entrées par la nouvelle coupe, l'essai ne les a donc jamais vues ; aucune paire qu'il connaissait ne change. Le contrôle passe maintenant une paire seulement si l'essai ne la connaît pas **et** si ses deux textes ont une préposition coupée. Le calcul a repris à cette étape.

**Calcul entier** (c829370) : 48 contrôles justes sur 48. Registre des segments : 38 577 paires ; 1 772 se lisent ailleurs, dont 976 dans « Formules ».
- **Les versets** : 41 paires restaient sans lien par leurs segments (30 questions). 38 vont aux cas limites ; 3 sont mises à part pour l'avis de l'auteur : 7:149 / 11:47, 16:3 / 20:4, 16:70 / 30:54. « À la frontière » compte donc 22 questions, 50 paires ; les autres cas limites, 506 paires.
- La recherche des versets ne comptait plus les segments déjà rangés comme un lien ; corrigé avant ce compte.
- La coupe laisse une seule paire sans réponse dans « Équations à juger » : 42:16 / 60:4. Le lien est très mince ; elle reste au registre en attendant.
- **Les tests** : cinq fichiers avaient des chiffres fixés avant la coupe. L'ancienne coupe a été rejouée et comparée paire par paire : toutes les différences viennent d'elle. Variations des segments 2 112 → 2 118 : sept entrent (2:114 / 22:9, 10:27 / 40:33, 14:22 / 37:30, 7:106 / 26:31, et 98:7 avec 19:96, 31:8 et 41:8), une sort (2:107 / 9:74). En versets, 354 → 358.

### M-153 — Discussion : simplifier l'ensemble (2027-01-01)
Questions de l'auteur : une typologie des segments seuls ? les familles et l'« analyse » ne sont-elles pas de la description ? les mots épars à réorganiser ; l'ensemble est trop complexe, même pour lui.
Proposé, **rien n'est appliqué** :
1. Le segment seul en trois questions : combien de places varient et où ; ce qui revient ; le moule est-il partagé. Mesuré sur 9 567 segments (la واو du début non comptée) : rien de fixe 400 ; une place 1 236 (fin 1 120, milieu 82, début 34) ; deux 2 701 ; trois 1 818 ; quatre ou plus 3 394 ; tout fixe 18. Quelque chose revient dans 2 725. Avec quatre places ou plus, 100 seulement partagent leur moule.
2. Trois niveaux au lieu de deux : décrire (on le vérifie dans les textes), ranger (une règle choisie regroupe), chercher des régularités (une affirmation sur tout le Coran, qu'un contre-exemple dément). La matrice décrit ; l'appartenance à la famille range.
3. Supprimer l'entrée « Les mots épars » : dix pages deviennent deux, « Les moules » et « Ce qui est sorti ».
4. Un site de lecture d'environ huit entrées et un atelier ; neuf mots voisins (moule, cadre, gabarit, matrice, squelette, équation, formule, tronc, partie commune) ramenés à quatre ; un exemple suivi du début à la fin ; une lecture par quelqu'un d'autre.
Prochaine étape, s'il est d'accord : le plan et le lexique sur une seule page, à corriger par lui, avant de toucher au site.

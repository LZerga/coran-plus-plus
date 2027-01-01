# Conception du projet Coran++ (reformulation, 2026-11-14)

Rédigée par Claude Code à la demande de l'auteur, après lecture du document de recherche, de
la spécification, des décisions D-01 à D-25, des questions Q1 à Q66, du rapport v2, du journal
de l'étude des المتشابهات (M-01 à M-09, lots 0 à 2 faits) et des discussions reproduites par
l'auteur (« avis sur une idée de projet », « commence », « approche IA », « variations minimales »).

Ce document ne remplace ni `SPEC.md` ni `DECISIONS.md`, qui restent les textes de la conception.
Il propose ; vous tranchez. Ce que vous validez pourra ensuite être reporté dans ces fichiers,
à votre demande.

**Lisez la partie 0. Le reste est le détail, à consulter section par section.**

---

## 0. Une page

**Le projet en six phrases.** Le Coran est un texte clos, très répétitif, qui porte sa propre
division en segments (مقاطع). La grammaire arabe dit ce qui est permis ; à chaque endroit où elle
laisse plusieurs options, le texte en prend une. Le projet décrit ces choix, sans les interpréter :
quel mot, quelle forme, quelle place, quelle clôture, et dans quel domaine chaque régularité
vaut. Les passages presque identiques (المتشابهات) sont l'instrument principal, parce qu'une
variation minimale est un choix observé toutes choses égales par ailleurs. La racine est l'objet
second : ses formes réalisées, ses préférences, son champ d'association, ce qu'une transformation
de forme déplace. La tradition du متشابه اللفظي est l'interlocuteur : on mesure ce qu'elle a vu.

**Les cinq décisions de conception que je propose.**

| N° | Décision | Remplace |
|---|---|---|
| C-1 | Une question centrale : *les choix du texte là où la langue laisse le choix*. Tout résultat s'y rattache ou est marqué « exploration ». | 23 sections sans question commune |
| C-2 | Une unité de résultat : la **fiche de règle** (cadre, case, remplissages, co-variations, invariants, domaine, support, contrôle, réfutation, tradition, références). | « مثبت إحصائيا » comme résultat |
| C-3 | Un cadre théorique en quatre pièces : analyse distributionnelle (langue de la méthode), analyse formelle de concepts (forme des règles), mesure en bits (liberté d'une case), statistique de cadre à remplissage (contrôle). Théorie des catégories et grammaire générative : écartées, avec les raisons en §3. | une pile de théories sans rôle assigné |
| C-4 | Une ligne de code vivante (`mutashabihat/`), la v2 gelée comme rapport de référence, `src/` en consultation. | trois codes |
| C-5 | Une règle de validation unique : seuils fixés sur une moitié des sourates, règles confirmées sur l'autre ; un échantillon de paires classé à la main par vous, à l'aveugle. | contrôles section par section |

**Ce qui est déjà acquis.** Le socle (texte, cases, racines, trois découpages), la typologie
(E, O, R), les familles au seuil du hasard, le recensement des variations (lots 1 et 2), une
quinzaine de résultats de la v2 à reprendre comme explorations, la confrontation avec la tradition.

**Ce qui manque.** Les règles elles-mêmes (lot 3), leur validation croisée, le retour aux racines,
et un texte qui tienne en vingt pages.

**Les décisions qui vous attendent** sont en §9 ; la première est M-08 (noyaux).

---

## 1. Le projet reformulé

### 1.1 L'objet
Un corpus clos : 77 881 mots dans 6 236 versets (Hafs, Tanzil 1.1), 87 416 cases après mise
à part de la واو, 10 515 segments souples, 9 567 textes de segment distincts. Un corpus où
499 textes reviennent à l'identique et où 2 113 paires de textes ne diffèrent que par une ou
deux opérations. Un corpus qui porte sa propre division (pauses, versets) et qu'une tradition
savante a déjà comparé à lui-même pendant dix siècles.

### 1.2 La question
Votre document pose la question par une image : une machine programmée avec les règles qui ont
produit le texte, qui « choisit ce جذر et pas celui-là, cette صيغة et pas une autre, ce mot au
singulier par nécessité, celui-là au pluriel ». La formulation opératoire est :

> **Là où la grammaire arabe laisse le choix, le texte choisit-il toujours pareil, et qu'est-ce
> qui décide du choix ?**

Un *point de choix* est un cadre où le texte a réalisé au moins deux options. On ne parle jamais
d'une option que le texte n'a pas écrite, sauf au niveau 0 (formes possibles non employées), où
les dictionnaires classiques sont les témoins et où le statut reste « possible », jamais « choix ».

### 1.3 La posture
- **Description, jamais interprétation** (règle 5). Le programme dit ce qui est ; vous dites ce
  que cela veut dire, dans un texte à vous, séparé, où chaque phrase renvoie à une fiche.
- **Catégories issues du texte, pas plaquées** (règle 4). La grammaire n'entre pas dans la
  construction (segments, paires, familles, matrices). Elle entre dans l'analyse comme source
  citée, pour deux usages : écarter les cas où la langue impose l'option, et nommer après coup
  ce que les données ont regroupé.
- **Dans le Coran** (votre décision, Q44). Aucun résultat n'est dit « propre au Coran ». Le
  projet décrit le texte comparé à lui-même.
- **Traçable et réfutable**. Chaque chiffre a ses références ; chaque règle dit ce qui la
  réfuterait (un verset du domaine avec l'autre option), et cela se vérifie d'un coup dans un
  corpus clos.

### 1.4 Les unités, du plus petit au plus grand

| Unité | Définition | Statut |
|---|---|---|
| **Case** | Un mot tel qu'écrit, pronoms et lettres collés compris ; la واو collée en tête est une case à part (D-02). الشكل intérieur dans la forme, voyelle finale à part (D-03, D-04). | acquis |
| **Segment (مقطع)** | Suite de cases entre deux pauses (souple : م، قلى، ج، صلى, fin de verset ; D-01). Unité de la tradition de lecture, assumée comme telle. | acquis |
| **Verset** | Second découpage, plus ancien, moins éditorial. | acquis |
| **Paire minimale** | Deux textes distincts qui diffèrent par 1 ou 2 opérations (O1 à O5), avec au moins 60 % de cases communes ou inclusion (M-01, M-07). Niveaux A ≥ 5 cases, B = 4, C ≤ 3 (M-03). | acquis (lot 1) |
| **Groupe, noyau** | Textes reliés de proche en proche ; noyau = sous-ensemble alignable autour d'un centre (M-08, ouverte). | acquis (lot 2), M-08 à trancher |
| **Cadre (قالب)** | Les cases fixes d'un noyau, dans l'ordre, cherchées dans tout le Coran. | acquis (lot 2) |
| **Point de choix** | Une case d'un cadre où le texte a réalisé au moins deux remplissages. | **notion nouvelle, à valider** |
| **Règle** | Dans un domaine (le cadre), une relation entre remplissages qui n'a pas d'exception, ou dont les exceptions sont nommées. | **notion nouvelle, à valider** |
| **Racine** | Ensemble de ses formes réalisées ; ses points de choix sont les cadres où ses formes alternent. | acquis (niveau 0 et 5) |

### 1.5 Les trois couches (inchangées, DIMENSIONS.md)
وصف (observé) → تصنيف وتمثيل (décrit) → تحليل (comparé au hasard). La statistique est un
garde-fou de la troisième couche, pas le juge de l'ensemble.

---

## 2. Objectifs

| N° | Objectif | Critère de réussite | Où il en est |
|---|---|---|---|
| **O1** | Le catalogue des règles de variation : pour chaque cadre, ses points de choix et ce qui décide de chaque remplissage. | Fiches de règle pour tous les cadres de niveau A, confirmées sur l'autre moitié des sourates. | lots 1 et 2 faits ; lot 3 à faire |
| **O2** | Les ensembles fermés que le texte définit (paradigmes) et leur comparaison avec les classes de la grammaire. | Liste des classes de substitution avec leur domaine ; accord / désaccord avec les étiquettes du corpus mesuré. | ébauché (v2 §6, §10) |
| **O3** | L'identité de chaque racine : formes réalisées et possibles, préférences de forme, champ d'association, sens de l'attirance, points de choix qu'elle traverse. | Fiche de racine pour 20 racines de tailles variées ; comparaison des profils. | niveau 0 fait ; v2 §7, §20 ; à reprendre |
| **O4** | Transformation de la forme ↔ transformation du contexte (idée finale du document). | Mesure sur les 20 racines ; ce qui est général, ce qui est propre à la racine. | v2 §8, §16 ; à reprendre |
| **O5** | La confrontation avec الإسكافي ، الكرماني ، ابن الزبير : ce que la tradition a vu, ce qu'elle a laissé. | Texte de dix pages en arabe, chaque affirmation liée à une table. | v2 §12, §13 ; à refaire sur le catalogue |
| **O6** | La méthode comme livrable : reproductible depuis les fichiers bruts, documentée, applicable par un autre chercheur. | Une commande refait tout ; un article de méthode ; une archive datée. | socle fait ; article à écrire |

O1 est le cœur. O2 et O3 en découlent. O4 et O5 sont les suites. O6 traverse tout.

---

## 3. Le cadre théorique : qui sert à quoi

Vous êtes perdu dans la pile de théories, et c'est normal : elles ont été nommées sans qu'on
dise ce que chacune fait. Voici le tri. Une théorie peut être une **langue** (notation), un
**outil** (elle calcule quelque chose), une **lecture** (elle situe le travail), ou rien.

| Théorie | En une phrase | Ce qu'elle donne au projet | Verdict |
|---|---|---|---|
| **Ensembles et relations** | Objets, appartenance, relations. | La notation de base : racine = ensemble de formes, segment = suite de cases, compagnons = relation. | **langue**, déjà utilisée |
| **Analyse distributionnelle** (Saussure : axes paradigmatique et syntagmatique ; Harris : *Methods in Structural Linguistics*, 1951, et « Co-occurrence and Transformation », 1957) | Une classe se définit par ce qui peut se substituer dans le même environnement, sans recours au sens ni aux catégories héritées. | C'est la théorie que vous appliquez déjà sans la nommer : cadre = environnement, remplissages = classe de substitution, تطابق / تشابه = axes syntagmatique et paradigmatique. Harris cherchait exactement vos « transformations » comme relations entre phrases qui partagent leurs restrictions de co-occurrence. | **lecture principale** ; donne au projet sa place dans l'histoire des méthodes |
| **Analyse formelle de concepts** (Ganter et Wille, 1999 ; base d'implications de Duquenne et Guigues, 1986) | Une table objets × attributs donne un treillis de concepts (ensembles fermés) et la liste minimale des implications « si A alors B ». | Pour chaque cadre : lignes = occurrences, attributs = remplissage de chaque case. Les concepts sont vos ensembles fermés ; la base d'implications est votre نظرية القيود sous sa forme exacte ; les exclusions en sortent aussi. Le projet l'a déjà ébauchée (analyse de concepts, 2026-10-20). | **outil principal du lot 3** |
| **Théorie de l'information** (Shannon) | L'incertitude d'un choix se mesure en bits ; ce qu'une variable explique d'une autre aussi. | La *liberté* d'une case = son entropie rapportée au maximum ; une colonne fixe a 0 bit, une alternance peu, une case libre beaucoup. « Ce qui décide » = la part de cette liberté expliquée par une autre case, la clôture, la sourate. Déjà utilisée pour la clôture (v2 §17). Remplace le seuil arbitraire de 75 %. | **outil de mesure**, à généraliser |
| **Statistique de cadre à remplissage** (analyse collostructionnelle, Stefanowitsch et Gries, 2003 ; collexèmes distinctifs, 2004) | Mesure l'attirance entre un cadre et ses remplissages, et entre deux options d'une alternance et leurs contextes, par test exact et correction. | C'est, à la lettre, ce que le lot 3 doit faire pour آية / آيات. Formules prêtes, bien étudiées, applicables sans aucune catégorie sémantique. | **outil de contrôle** |
| **Théorie orale-formulaire** (Parry, Lord ; Bannister, *An Oral-Formulaic Study of the Qur'an*, 2014) | Une formule est un groupe de mots employé régulièrement dans les mêmes conditions ; un système formulaire est un cadre à cases. | Vos cadres sont des systèmes formulaires ; vos résultats sur la clôture et la rime en sont la version mesurée. Donne la littérature comparée et le vocabulaire pour O5. | **lecture**, pour situer O1 et la clôture |
| **Graphes** | Nœuds et liens ; composantes, hiérarchies, cycles. | Groupes et noyaux (lot 2), hiérarchie d'ordre des racines (v2 §15), réseaux d'association. | **outil**, déjà utilisé |
| **Logique du premier ordre** (Frege, Russell) | Quantificateurs et prédicats. | Une notation pour écrire une règle : pour toute occurrence x du cadre D, remplissage(x, case 3) = آيات ⇒ remplissage(x, clôture) = لِقَوْم يُؤْمِنُون. Rien de plus. | **langue**, sans investissement |
| **Grammaire générative** (Chomsky) | Décrit la compétence d'une langue : un système fini qui engendre une infinité de phrases, par catégories hiérarchiques. | Objet inverse du vôtre : vous décrivez les choix d'un texte fini, pas la capacité d'une langue. Les catégories sont celles que votre document refuse comme point de départ. À garder d'elle : le **test de surgénération** (une description est adéquate si elle n'engendre que ce qui est attesté), formulé dans une discussion de 2026 et perdu depuis. | **écarter la théorie, garder le test** |
| **Théorie des catégories** (citée dans le document) | Objets et morphismes, composition, foncteurs. | Ce que vous en attendez (les transformations entre segments comme flèches, leur composition) a sa version calculable : les opérations O1 à O5 comme flèches, la transformation comme opérateur (v2 §16), où la composition a été testée et n'a pas tenu. La formalisation complète (Lambek, Coecke) demande un appareil sans rapport avec la taille du problème. | **écarter pour l'instant** ; métaphore utile, rien à coder |
| **Théorie des contraintes** (نظرية القيود, votre terme) | Les liens « qui ne peuvent être qu'ainsi ». | Recouverte par les implications et exclusions de l'analyse de concepts. Si deux règles entrent en conflit (formule contre rime à la clôture), la **théorie de l'optimalité** (Prince et Smolensky, 1993 : contraintes classées, violables) donne un cadre pour dire laquelle l'emporte. | **outil** via l'analyse de concepts ; optimalité en piste (§8) |

**Décision proposée (C-3).** Le projet se dit en analyse distributionnelle, écrit ses règles en
analyse formelle de concepts, mesure la liberté en bits, contrôle par statistique de cadre à
remplissage, et se situe par rapport à la théorie orale-formulaire et à la tradition du متشابه.
Le reste est notation ou écarté. Cette phrase suffit à un lecteur pour comprendre où vous êtes.

**Pourquoi ce tri est fidèle au document.** Le document refuse les catégories abstraites posées
avant l'observation et demande des « قواعد الاحتمال المتحقق », des règles de ce qui se réalise.
L'analyse distributionnelle est la seule tradition linguistique qui ait fait exactement cela.
L'analyse de concepts est la seule mathématique qui produise des règles « si… alors » sans
modèle préalable. La mesure en bits est la seule qui dise « combien de choix reste » sans dire
pourquoi. Les trois respectent la règle 5.

---

## 4. La démarche méthodologique complète

Chaque étape dit ce qu'elle prend, ce qu'elle produit, et comment elle se contrôle.

### Étape 1 — Le socle (fait)
Texte Tanzil, annotation du corpus de Leeds pour les racines (29 cas divergents en attente, Q46),
cases, trois découpages. Contrôle : texte reconstruit égal au texte brut ; يقدر dans 12 versets.

### Étape 2 — Les points de choix (lots 1 et 2, faits)
Paires minimales → groupes → noyaux → cadres cherchés dans tout le Coran. Contrôle : texte aux
mots mélangés (1 % des paires A, 9 % des B, plus que le réel en C : le seuil A / B / C tient).
Sortie : 533 cadres de 3 cases et plus (souple), 184 (verset).

### Étape 3 — La table de contexte de chaque cadre (lot 3, à faire)
Pour un cadre : une ligne par occurrence (un texte compte une fois par sourate, M-04), une
colonne par case, plus trois colonnes de contexte : clôture du segment, rime de la sourate,
sourate. C'est la **table objets × attributs** de l'analyse de concepts.

### Étape 4 — Sortes de cases, mesurées en bits (lot 3)
Pour chaque case : liberté = H / log₂(n). Fixe : 0. Alternance : 2 ou 3 remplissages et liberté
sous un seuil fixé sur la moitié A des sourates. Facultatif : présent / absent. Libre : au-dessus.
Remplace le 75 % de D-09 par une mesure continue, et D-09 peut être close.

### Étape 5 — Les règles (lot 3)
Base d'implications et exclusions de la table (analyse de concepts). Pour chaque implication :
support, test exact (hypergéométrique), correction sur **tout le catalogue** (pas par cadre),
confirmation sur la moitié B des sourates, domaine (le cadre), exceptions nommées, et la part de
liberté de la case expliquée par chaque source (autre case, clôture, rime, sourate). Filtre
« la grammaire décide » : si l'annotation montre que la langue impose l'option (قديرا après كان),
la règle est marquée مفسر نحويا et sort du compte des choix. Sortie : **fiches de règle**.

### Étape 6 — Les classes de substitution (O2)
Deux remplissages forment une classe s'ils se remplacent dans des cadres par ailleurs identiques
plus souvent que leurs fréquences ne le prévoient (v2 §6, à refaire sur le catalogue). Les classes
sont comparées aux étiquettes du corpus (indice de Rand) : là où elles coïncident, la grammaire
suffit ; là où elles divergent, le texte range autrement.

### Étape 7 — Le test de surgénération (nouveau)
Les règles d'un cadre définissent les combinaisons de remplissages permises. On compte : (a) la
part des textes attestés qu'elles acceptent (couverture) ; (b) le nombre de combinaisons qu'elles
permettent et que le texte n'écrit pas (surgénération). Puis en aveugle : on cache un dixième des
sourates, on apprend les règles sur le reste, on prédit les remplissages des textes cachés. Le
taux d'erreur est la liberté irréductible du texte. C'est la machine de votre document, rendue
mesurable : ce qu'elle devine, et ce qu'elle ne devine pas.

### Étape 8 — Les cadres courts et les répétitions (lot 4)
Niveau C : la répétition du cadre comparée au hasard, et les formules de deux ou trois cases.

### Étape 9 — Les racines (O3, O4)
Pour 20 racines : formes réalisées et possibles (niveau 0), préférences de forme (v2 §20),
champ d'association et sens de l'attirance ΔP (v2 §7), points de choix traversés (quels cadres,
quelles formes y alternent), transformation de forme ↔ déplacement du contexte (v2 §8, §16).
Deux racines sont analysées à la main par vous **avant** de regarder l'outil.

### Étape 10 — La tradition (O5)
Sur le catalogue : chaque règle est traitée ou non par chacun des trois auteurs ; par type
d'opération, de cadre, de place ; ce qu'ils ont vu que l'outil manque, et l'inverse.

### Étape 11 — Validation humaine (nouveau)
Un échantillon de 100 paires classé par vous en تطابق / تشابه / اختلاف, à l'aveugle, puis
l'accord avec l'outil (kappa de Cohen). Personne n'a encore vérifié que la typologie automatique
coïncide avec le jugement humain hors de يقدر.

### Étape 12 — Écriture
Vingt pages : la question, la méthode, cinq résultats, la tradition, les limites. Chaque chiffre
renvoie à une table ; une figure par résultat.

### Les contrôles, du plus faible au plus fort
1. Mots mélangés dans tout le texte : règle les seuils, n'établit rien.
2. Mélange à l'intérieur de la sourate, longueurs gardées.
3. Clôtures ou remplissages échangés entre occurrences du même cadre : le contrôle d'une règle.
4. Texte coupé en tronçons arbitraires : pour tout ce qui touche aux bords.
5. Moitié A / moitié B des sourates : la confirmation.
6. Sourates cachées : la prédiction.
Une fiche dit toujours lequel elle a passé.

---

## 5. Erreurs commises et corrections

| Erreur | Où | Correction |
|---|---|---|
| Valider la méthode sur l'exemple qui a servi à l'écrire (يقدر). | SPEC §2.11, v2 §3 | Deux racines analysées à la main avant l'outil ; échantillon de 100 paires classé à l'aveugle. |
| Seuil des familles choisi à la main : une famille géante. | v1, Q36, Q43 | Faite (seuil tiré du hasard, regroupement en moyenne). |
| Le contrôle aléatoire traité comme juge : « مثبت » partout. | rapport v2 | Description d'abord (domaine, exceptions) ; contrôle comme garde-fou ; deux lignes lisibles au lieu d'un statut. |
| Une vingtaine d'explorations sans question commune. | v2 §5 à §20 | Règle d'admission (C-1) ; les résultats de la v2 deviennent des explorations rattachées à O1 à O4 ou laissées. |
| Trois codes vivants. | src, v2, mutashabihat | C-4. |
| Lecture globale de l'annotation (préposition lue comme pluriel) : un résultat faux publié puis retiré. | Q59 | Faite ; règle écrite : ne jamais balayer `ann_feats` entier. |
| Compter chaque occurrence : un refrain fabrique une règle (آية / آيات suivrait la sourate). | M-04 | Faite : un texte par sourate. |
| Segments courts pris comme variations : autant au hasard que dans le réel. | M-03 | Faite : niveaux A / B / C. |
| Sortes de colonnes à seuil arbitraire (75 %). | D-09, M-09 | Mesure en bits (étape 4). |
| Trois idées de la première discussion perdues en route : changement lié / indépendant, test de surgénération, sens de l'attirance. | discussions de 2026 | Reprises : étape 5 (co-variation = changement lié), étape 7, étape 9 (ΔP). |
| Grammaire d'abord exclue, puis nécessaire (négation, تعدية), sans place fixée. | Q44, v2 | Place fixée : jamais dans la construction ; dans l'analyse pour écarter « la langue décide » et nommer après coup. |
| Marques de pause prises pour données, non pour choix éditoriaux. | D-01 | Testées (v2 §19) ; chaque règle calculée sous trois découpages ; limite écrite. |
| Documentation plus longue que ce que l'auteur peut lire. | 2 100 lignes | A_TRANCHER d'une page (fait) ; fiche de règle d'une page (à faire) ; bulletin d'une page par lot. |
| Le découpage des grands groupes suit les paires, pas le cadre : un noyau de « لَا يُحِبّ » avale « لَا يُخْلِف ». | M-08 | Voir §9 : noyaux définis comme concepts (ensembles fermés texte × cases fixes), qui se recouvrent, avec la règle « un texte compte une fois par test ». |

---

## 6. Ce à quoi il n'a pas été pensé

- **Le point de choix, le cadre, le noyau, la règle sont des notions nouvelles** au sens de la
  règle 4. Deux sont déjà dans le code (M-08, M-09). Elles doivent être validées par vous et
  écrites dans `DECISIONS.md` ; sinon le projet contredit sa propre règle.
- **La validation humaine** de la typologie n'a jamais été faite hors de يقدر (étape 11).
- **Le test de surgénération** (étape 7) est le seul critère de falsification que le projet ait
  formulé, et il n'est codé nulle part.
- **La liberté comme mesure** : le projet dit « fixe / variable » ; il n'a pas de nombre pour
  « combien de choix reste ». La carte des cases libres du Coran n'existe pas (§8, piste 1).
- **Les registres internes** : sourates longues et courtes, versets courts et longs (v2 §17
  montre deux régimes de clôture). Une règle qui tient dans tous les registres ressemble à la
  langue ; une règle qui change ressemble au texte. Indice, pas preuve, mais le seul disponible
  à l'intérieur du Coran.
- **Trois témoins pour les racines** : le corpus de Leeds, MASAQ, et QUL (Tarteel, via
  al-Bāḥith) pour les 29 cas divergents. Source et licence à noter avant usage.
- **La position dans la sourate** (ouverture, clôture de sourate) comme contexte d'une règle.
- **Le rasm** : le squelette sans الشكل existe comme niveau de normalisation ; il n'a pas été
  utilisé pour demander si les variations suivent la lettre de la rime.
- **La publication** : archive datée (dépôt, DOI), licences respectées (CC BY-NC pour MASAQ et
  OpenITI : usage non commercial), revues possibles (Journal of Qur'anic Studies ; Digital
  Scholarship in the Humanities pour la méthode). À vérifier le moment venu.
- **Le texte d'interprétation à vous** : prévu par le SPEC (étape 9, « note humaine »), jamais
  commencé. C'est là que « تكون هذه القواعد أساسا لفهم الدلالة » a sa place.

---

## 7. Plan de travail

| Lot | Contenu | Livrable | Dépend de |
|---|---|---|---|
| **0 bis** | Fixer le cadre : but (§1) en tête de `mutashabihat/README.md` ; v2 étiquetée « référence » ; `src/` en consultation ; notions nouvelles validées ; moitiés A / B tirées (graine dans `parametres.yaml`) ; M-08 tranchée. | une page | vos décisions §9 |
| **3** | Tables de contexte, liberté en bits, règles (analyse de concepts), filtre « la grammaire décide », confirmation sur B. | fiches de règle ; bulletin d'une page | 0 bis |
| **3 bis** | Validation humaine : 100 paires à l'aveugle ; deux racines à la main. | kappa ; deux analyses manuelles | vous |
| **4** | Cadres courts et répétitions. | catalogue des formules courtes | 3 |
| **5** | Classes de substitution (O2) ; test de surgénération (étape 7). | classes avec domaine ; couverture / surgénération / erreur en aveugle | 3 |
| **6** | Tradition sur le catalogue (O5). | dix pages en arabe | 3, 4 |
| **7** | Racines (O3, O4) : 20 racines. | fiches de racine ; comparaison des profils | 3, 3 bis |
| **8** | Écriture. | vingt pages, une figure par résultat | tout |

Hors plan tant que vous le décidez : riwāyāt (Q47, D-12), racines divergentes (Q46), toute
comparaison hors du Coran (Q44).

Rythme observé : un lot par jour ou deux quand les décisions sont prises. Le goulot n'est pas le
code, ce sont vos décisions et vos lectures. D'où les bulletins d'une page.

---

## 8. Pistes de recherche qui enrichiraient le projet

Toutes à l'intérieur du Coran ; toutes descriptives.

1. **La carte de la liberté.** Pour chaque case de chaque cadre, sa liberté en bits ; pour chaque
   sourate, la liberté moyenne de ses clôtures. Où le texte est rigide, où il est libre. Une
   figure, pas un tableau.
2. **La clôture : formule ou rime, laquelle l'emporte ?** Quand les deux prédisent des mots
   différents, lequel le texte écrit-il, et dans quelles sourates ? Cadre : contraintes classées
   (optimalité). Données déjà là (v2 §17, §18).
3. **Les classes du texte contre les classes de la grammaire.** Les paradigmes tirés des
   substitutions (قدير ، شهيد ، وكيل / عليم ، بصير ، خبير) comparés aux classes reçues ; les cas où
   le texte range autrement sont les plus intéressants.
4. **L'ordre comme hiérarchie.** Les 486 couples ordonnés forment presque un ordre total des
   racines. Le dessiner, voir quelles racines passent tôt, lesquelles tard, et si la hiérarchie
   tient d'un registre à l'autre.
5. **Ce qui n'arrive jamais.** Les exclusions (48 couples) et les interdits de forme (119)
   comme catalogue à part : le négatif du texte.
6. **La machine en aveugle** (étape 7). Un petit programme qui, pour un cadre et son contexte,
   propose le remplissage ; son taux d'erreur par sourate et par type de case. C'est la mesure
   la plus directe de la question du document.
7. **Les récits racontés plusieurs fois.** Les 281 passages parallèles : où la variation se
   loge dans un récit, et si elle suit la clôture de verset comme dans les formules.
8. **La tradition comme donnée historique.** Les trois auteurs se recoupent peu (98 paires sur
   1 208 chez les trois). Ce que chacun voit dit quelque chose de sa méthode ; une description de
   leurs catalogues, sans jugement.
9. **Le registre et la règle.** Chaque règle recalculée par registre (longueur des versets,
   groupes de sourates). Une table : règles stables partout, règles qui changent.
10. **Le rasm et la rime.** Les variations de clôture suivent-elles la dernière lettre écrite, la
    dernière lettre prononcée, ou les deux ? Le squelette sans الشكل est déjà disponible.
11. **Le voisin immédiat.** La v2 trouve que l'unité juste avant décide le plus de la clôture
    (2,2 bits sur 7). Étendre à toute case : la dépendance au voisin de gauche et de droite,
    case par case, comme signature du texte.
12. **Plus tard, les riwāyāt** : quelles règles survivent aux 311 types d'écarts de lettres.

---

## 9. Décisions qui vous attendent

1. **Le but** (§1.2) : accepté, corrigé, ou refusé.
2. **Les notions nouvelles** : point de choix, cadre, noyau, règle, liberté. À admettre ou non
   au titre de la règle 4.
3. **M-08**, avec ma recommandation : des noyaux définis comme **concepts** de la table texte ×
   cases fixes (ensembles fermés), qui peuvent se recouvrir ; un texte compte une fois par test.
   Raison : le noyau orange de l'exemple (`ٱللَّه لَا يُحِبّ` avec `لَا يُخْلِف`) vient du fait que
   le découpage suit les paires ; un concept suit le cadre le plus long commun, et c'est le cadre
   qu'on veut. L'analyse de concepts le calcule directement et sert ensuite au lot 3.
4. **La validation croisée** : moitiés A / B des sourates, et un dixième caché pour la prédiction.
5. **La mesure en bits** à la place du 75 % (D-09 close).
6. **La validation humaine** : 100 paires à l'aveugle ; les deux racines que vous analyserez à la
   main.
7. **C-4** : v2 gelée, `src/` en consultation, `mutashabihat/` seule ligne vivante.
8. Les six questions restantes de `A_TRANCHER.md` (D-06, D-10, D-13, D-15, Q33 ; D-09 close par
   le point 5) : trancher ou accepter le défaut.

## 10. Ce que ce document n'a pas fait
Aucun calcul relancé ; les chiffres sont ceux des journaux (M-06 à M-09, rapport v2). Les
références bibliographiques sont des pistes de lecture, à vérifier avant d'être citées. Rien
n'a été modifié dans le code ni dans les fichiers de pilotage.

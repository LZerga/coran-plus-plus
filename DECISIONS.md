# DECISIONS.md — Questions de méthode et décisions de l'auteur

Fichier de la **conception** (identifiants D-01, D-02…). Claude Code ne le modifie pas ;
ses propres questions vont dans `QUESTIONS.md` (identifiants Q1, Q2…). En cas de
contradiction entre les deux, ce fichier l'emporte.

Chaque question a une **valeur par défaut** : le programme l'applique (paramètre dans
`config.yaml`) tant que l'auteur n'a pas tranché.

Statuts : **ouverte** · **tranchée** (noter la décision et la date).

## Résumé (une ligne par décision ; le détail suit)

Ajouté par Claude Code le 2026-11-13, à la demande de l'auteur. Le texte des décisions
ci-dessous n'est pas modifié.

| N° | Sujet | Décision | État |
|---|---|---|---|
| D-01 | Segment (المقطع) | découpage souple (م، قلى، ج، صلى, fin de verset) ; extraits sans marque pris par références | tranchée (11-02, 11-08) |
| D-02 | Forme | telle qu'écrite ; seules les six sortes de واو collée sont à part ; قوم ≠ ٱلقوم | tranchée (10-12) |
| D-03 | الشكل dans la forme | الشكل intérieur dans la forme ; signes de récitation et de pause exclus | tranchée (11-08) |
| D-04 | Voyelle finale | à part ; la voyelle du pronom en ه aussi (قُلُوبُهُم = قُلُوبِهِم) | tranchée (10-12, 11-08) |
| D-05 | Niveau « même fonction » | non (لن / لا = E4) | tranchée (11-08) |
| D-06 | Ordre E0 > E1 > E2 > E3 | défaut : cet ordre | **ouverte** |
| D-07 | تشابه كلي | détecté et signalé | tranchée (11-08) |
| D-08 | Seuil des familles | v1 : 1 élément commun en plus du pivot, sans حروف ; v2 : seuil tiré du hasard | tranchée (10-16) |
| D-09 | Colonne relativement fixe | défaut : 75 % des lignes | **ouverte** |
| D-10 | Support d'une contrainte | défaut : 3 lignes ; association : 3 segments (décidé) | **ouverte** |
| D-11 | Ancrage sur le pivot | oui pour une forme ; sans pivot pour tout le Coran | tranchée (11-08) |
| D-12 | Sources des lectures | 8 riwāyāt ; question reportée par l'auteur | **reportée** |
| D-13 | Forme seule et comparaison des formes | défaut : à part, côte à côte | **ouverte** |
| D-14 | Théorie des catégories | hors périmètre | tranchée (11-08) |
| D-15 | Cohésion d'une famille | défaut : 50 % des paires internes | **ouverte** |
| D-16 | Regrouper les formes proches | même base toujours ; même racine si ensemble dans un segment | tranchée (10-12) |
| D-17 | « Toutes les formes » | formes de la racine de référence ; pas de comparaison entre racines | tranchée (10-12) |
| D-18 | Forme unique | gardée ; statistique vide | tranchée (10-12) |
| D-19 | Deux formes qui se ressemblent | typologie, matrice, compagnons communs | tranchée provisoirement (10-12) |
| D-20 | « Possible en arabe » | dictionnaire (attestée) + générateur (théorique) | tranchée (10-12) |
| D-21 | Tableaux du niveau 0 | liste du SPEC §2.0 ; genre retiré des noms | tranchée (10-12, 10-20) |
| D-22 | Catégories du الصرف | niveau 0 seulement | tranchée (10-12) |
| D-23 | Classement ambigu | case « ambiguë », sans choix automatique | tranchée (10-12) |
| D-24 | Arabe classique | dictionnaires classiques seulement | tranchée (10-12) |
| D-25 | Quels dictionnaires | les dix, لسان العرب d'abord | tranchée (10-12) |
| — | Langue de l'interface | arabe ; glossaire accepté | décidée (10-16, 11-08) |

Dates en mois-jour, année 2026.

---

## A. Le texte et la forme

**D-01 — Définition du segment (المقطع)** · **tranchée (2026-11-02, complétée le 2026-11-08)**
Décidé (2026-10-12) : les segments sont ceux du **mushaf Hafs** (marques de pause du
texte Tanzil) et servent pour **toutes** les riwāyāt.
Décision de l'auteur (2026-11-02) : découpage **souple**. Les marques م, قلى, ج, صلى et la
fin de verset terminent un segment (`pause_level = souple`). Le réglage `strict` (م, قلى et
fin de verset) reste disponible pour comparer. Reporté ici par Claude Code le 2026-11-03,
à la demande de l'auteur.
Décision de l'auteur (2026-11-08) sur le point qui restait ouvert : les extraits du document
qui ne correspondent à aucune marque (34:36 mots 1-8 ; 16:75 mots 4-9) sont pris **par leurs
références, comme extraits** ; les segments du texte restent ceux du découpage souple.
Défaut accepté. Reporté ici par Claude Code le 2026-11-08, à la demande de l'auteur.

**D-02 — Forme du texte ou forme du mufahras** · **tranchée (2026-10-12)**
Décision de l'auteur : la forme est prise **telle qu'écrite**, pronoms et lettres collés
compris (لقادرون، له، عليه restent un seul mot). On ne retire jamais les pronoms.
**Exception** : la واو de conjonction (وَ العاطفة) est un **mot à part** (ويقدر = و + يقدر).
C'est aussi l'usage du المعجم المفهرس, ce qui accorde les deux phrases du document.
Contrôle attendu : avec cette règle, يقدر (vocalisé يَقْدِرُ) se trouve dans 12 versets
(13:26, 16:75, 16:76, 17:30, 28:82, 29:62, 30:37, 34:36, 34:39, 39:52, 42:12, 90:5) —
à vérifier par Claude Code.
La فاء (فَ) et toutes les autres lettres collées (ل، ب، ك، س…) **ne sont pas séparées** :
fidélité au texte tel qu'il est (confirmé par l'auteur le 2026-10-12).
Au niveau 0 seulement, ces lettres et pronoms collés sont affichés en couleur et ignorés
pour ranger la forme dans les catégories du الصرف (SPEC §2.0).
Complément de l'auteur (2026-10-12 et 2026-10-16, Q20) : les **six** sortes de واو collée
sont mises à part, et pas seulement la واو de conjonction (عاطفة، استئنافية، حالية، زائدة،
قسم، معية), en tête de mot seulement. La واو à l'intérieur d'un mot (أَوَلَمْ) reste dans son
mot. Reporté ici par Claude Code le 2026-11-08, à la demande de l'auteur.
Précision de l'auteur (2026-11-08, Q15) : l'article fait partie de la forme ; قوم et ٱلقوم
sont **deux formes séparées**. Le compte « قوم environ 150 fois » du document n'est donc pas
un chiffre à retrouver.

**D-03 — Niveau de الشكل dans la forme** · **tranchée (2026-11-08)**
Défaut : la forme comprend les lettres et le الشكل intérieur (voyelles, شدة) ; les signes de
récitation et de pause en sont exclus. Le squelette sans الشكل est disponible en comparaison
(il montre quelles formes fusionnent quand on retire le الشكل).
Décision de l'auteur (2026-11-08) : défaut accepté. Reporté ici par Claude Code, à la
demande de l'auteur.

**D-04 — La voyelle finale (الإعراب) fait-elle partie de la forme ?** · **tranchée (2026-10-12)**
Décision de l'auteur : la voyelle finale est **séparée** de la forme. Elle est stockée et
affichée (texte des segments ; trait مرفوع/منصوب/مجرور/مجزوم au niveau 0), mais elle n'est
**pas utilisée** pour les codes E ni pour les comparaisons. Réglage pour la réactiver :
`final_vowel_in_form = false`.
Nuance : quand le mode change des **lettres** (ex. يَقْدِرُونَ → يَقْدِرُوا, chute du ن), ce
n'est pas une voyelle finale : la différence fait partie de la forme (code E1).
Complément de l'auteur (2026-11-08, Q42) : la voyelle du pronom collé en ه, qui suit la
voyelle de cas (قُلُوبُهُم / قُلُوبِهِم), est mise à part comme elle : les deux graphies sont
**une seule forme** (`form.pronoun_vowel_in_form = false`). Reporté ici par Claude Code, à la
demande de l'auteur.

---

## B. Le système de codes

**D-05 — Un niveau « même fonction » ?** · **tranchée (2026-11-08)**
Exemple : لن / لا (deux racines différentes, même rôle de négation). Selon la règle, c'est E4.
Ajouter un niveau reviendrait à une catégorie de النحو.
Défaut : pas de niveau supplémentaire (E4).
Décision de l'auteur (2026-11-08) : défaut accepté. Reporté ici par Claude Code, à la
demande de l'auteur.

**D-06 — L'ordre de proximité E0 → E3** · ouverte
L'alignement (des paires comme des matrices) préfère E0, puis E1, puis E2, puis E3 (SPEC §2.3 et §2.5). Cet ordre suppose que
« même base + pronom changé » (ربي/ربك) est plus proche que « même racine, autre forme »
(يشاء/شيء). Est-ce l'intention de l'auteur ?
Défaut : ordre E0 > E1 > E2 > E3.

**D-07 — Le « تشابه كلي »** · **tranchée (2026-11-08)**
Mêmes éléments, ordre totalement différent, aucun bloc commun. Le document n'en a pas trouvé
d'exemple. Défaut : le programme le détecte et le signale s'il existe (inversion pure, sans bloc E0).
Décision de l'auteur (2026-11-08) : défaut accepté. Reporté ici par Claude Code, à la
demande de l'auteur.

---

## C. Les seuils de la matrice

**D-08 — Quand deux segments appartiennent-ils à la même famille ?** · **tranchée (2026-10-16)** pour le code v1
La typologie trace les familles : une paire R1 ou R2 relie ses segments, une paire R3 les
sépare (SPEC §2.4). La question porte donc sur le seuil de R2.
Défaut d'origine : au moins 2 éléments communs (E0 à E3) hors pivot, comme la définition de
تشابه du document. Un seuil plus haut donne des familles plus petites et plus homogènes.
Décision de l'auteur (2026-10-16, Q23) : pour **décrire une paire**, la forme de référence
compte parmi les éléments communs ; pour **relier deux segments dans une famille**, il
suffit d'**au moins 1 élément commun en plus** de la forme de référence.
Complément (2026-10-19, Q36) : les حروف وضمائر (dont la واو mise à part) ne comptent pas
parmi les éléments qui relient deux segments dans une famille. Les types R des paires,
eux, comptent tous les éléments.
Note : la reconstruction v2 (2026-10-27, sur délégation de l'auteur, révisable) remplace
ce seuil par une comparaison au hasard (ressemblance au-dessus du 99ᵉ centile ; voir
`QUESTIONS.md`, « Reconstruction v2 »).
Reporté ici par Claude Code le 2026-11-08, à la demande de l'auteur.

**D-09 — Seuil de la colonne « relativement fixe » (تطابق نسبي)** · ouverte
Le document note que l'identité peut devenir relative quand on étudie beaucoup de segments.
Défaut : `seuil_relatif = 75 %` des lignes.

**D-10 — Nombre minimal de lignes pour une contrainte (قيد)** · ouverte
Défaut : `support_min = 3`, plus le contrôle aléatoire obligatoire.
Les formes rares (moins de 3 segments) n'ont donc pas de contraintes : on l'affiche
clairement au lieu de forcer un résultat.
Décision voisine de l'auteur (2026-10-19, Q39) : une **association** entre une forme et un
compagnon n'est établie qu'à partir de **3 segments communs**
(`statistics.min_cooccurrence = 3`). Reporté ici par Claude Code le 2026-11-08, à la
demande de l'auteur.

**D-15 — Cohésion minimale d'une famille (problème de l'enchaînement)** · ouverte
A peut ressembler à B et B à C sans que A et C se ressemblent. Une famille formée par
enchaînement peut donc être hétérogène.
Défaut : `cohesion_min = 50 %` des paires internes en R1 ou R2 ; sinon on coupe les liens
les plus faibles (SPEC §2.4). Faut-il un critère plus strict (ex. chaque segment lié à la
majorité des autres) ?

**D-11 — Toujours ancrer l'alignement sur la forme de référence ?** · **tranchée (2026-11-08)**
Défaut : oui (colonne pivot). C'est cohérent avec le document, où tout est étudié par
rapport à la forme de référence. Un alignement libre (sans pivot) pourrait montrer d'autres
regroupements.
Décision de l'auteur (2026-11-08) : défaut accepté, tel qu'appliqué : pivot pour l'étude
d'une forme ; sans pivot pour les variations minimales de tout le Coran (v2). Reporté ici
par Claude Code, à la demande de l'auteur.

---

**D-16 — Jusqu'où regrouper les formes proches dans les tableaux ?** · **tranchée (2026-10-12)**
Décision de l'auteur : les formes de même base (ربي / ربك ، الرزق / رزقا) sont toujours
regroupées. Les formes de même racine mais de base différente (يشاء / شيء) sont rapprochées
**seulement si elles sont présentes ensemble dans au moins un même segment parmi les
segments de la forme étudiée**. Sinon, groupes séparés. La recherche dans tout le Coran
est écartée (décision de l'auteur, 2026-10-12).

## D. Méthode générale

**D-12 — Sources des variantes des 7 lectures** · ouverte
Claude Code a trouvé et intégré les textes de 8 riwāyāt de 4 lecteurs (Hafs, Shuʿba,
Warsh, Qālūn, al-Dūrī, al-Sūsī, al-Bazzī, Qunbul ; fichiers KFGQPC via GitHub, licence non
déclarée). Il manque Ibn ʿĀmir, Ḥamza et al-Kisāʾī. Détail dans `QUESTIONS.md` (Q6).
Défaut : l'analyse reste sur Hafs ; les autres riwāyāt servent au bloc D (robustesse).
Reste à décider : ces 8 riwāyāt suffisent-elles ?

**D-13 — Relation entre l'étude d'une forme seule et la comparaison entre formes** · ouverte
Le document dit qu'il n'y a pas encore de vision claire. Défaut : les deux analyses sont
calculées séparément ; la comparaison des formes de la racine (SPEC §2.12) les met
côte à côte sans imposer de modèle.

**D-14 — Théorie des catégories et lien avec les transformations morphologiques** · **tranchée (2026-11-08)**
Le document les cite comme pistes futures (transformations entre segments ; lien entre
تحويل صرفي d'une forme à l'autre et logique d'association). Défaut : hors du périmètre
actuel ; à reprendre quand les matrices de plusieurs racines seront disponibles.
Décision de l'auteur (2026-11-08) : défaut accepté. L'exploration des transformations faite
dans la v2 (`QUESTIONS.md`, Q51) reste une exploration. Reporté ici par Claude Code, à la
demande de l'auteur.

---

**D-17 — « Toutes les formes » : de quel ensemble parle-t-on ?** · **tranchée (2026-10-12)**
Décision de l'auteur : toutes les formes de la **racine de référence**, telles qu'attestées
dans le Coran. Pas de comparaison entre racines différentes.
Ordre : les formes sont d'abord comparées **par paires**, puis la **matrice globale** de la
racine est construite à partir de ces résultats (SPEC §2.12-c et §2.12-e).

**D-18 — Forme qui n'apparaît qu'une fois** · **tranchée (2026-10-12)**
Décision de l'auteur : la forme n'est pas exclue. Sa fiche décrit son unique segment ; elle
est comparée directement aux segments des autres formes de la racine ; seuls la typologie
interne (pas de paire possible) et le volet statistique sont vides, avec la mention
« occurrence unique » ou « données insuffisantes ». Seuil du volet statistique :
`occ_min_stats = 3` segments.

**D-19 — Comment dire que deux formes « se ressemblent » ?** · **tranchée provisoirement (2026-10-12)**
Décision de l'auteur : on adopte ces critères pour commencer, et on les revoit au vu des
premiers résultats.
- ton analyse : la part des paires de segments en تطابق, تشابه, اختلاف entre les deux formes ;
- la matrice : les blocs et gabarits qu'elles partagent ;
- la statistique : la part de compagnons qu'elles ont en commun.

**D-20 — Que veut dire « possible en arabe » (niveau 0) ?** · **tranchée (2026-10-12)**
Décision de l'auteur : le dictionnaire numérisé suffit (état « attestée ») ; la méthode
théorique (générateur de تصريف) est gardée en complément (état « théorique »).
Si aucun dictionnaire exploitable n'est trouvé : « théorique » seulement, avec mention claire.

**D-21 — Découpage des deux tableaux du niveau 0** · **tranchée (2026-10-12)** — liste complète validée par l'auteur
Liste complète des catégories dans SPEC §2.0 : en-tête de la racine (ثلاثي/رباعي, nature des
lettres) ; verbes = أوزان (مجرد avec باب، مزيد بحرف/بحرفين/بثلاثة، رباعي، ملحقات) × ماضٍ /
مضارع / أمر × معلوم / مجهول, avec au clic الإسناد، حالة المضارع، التوكيد ; noms = مصادر
(صريح، ميمي، مرّة، هيئة، صناعي)، مشتقات (فاعل، مبالغة، صفة مشبهة، مفعول، تفضيل، زمان، مكان،
آلة)، جوامد، تصغير، نسبة, avec au clic العدد (dont جمع التكسير)، الجنس، التعريف، الإعراب.
Décision de l'auteur (2026-10-20, Q38) : **le genre (الجنس) est retiré du tableau des noms**,
pour l'alléger ; le nombre, la définition et le cas restent. Les verbes gardent leur
إسناد (personne, nombre, genre). Reporté ici par Claude Code le 2026-11-08, à la demande
de l'auteur.

**D-22 — Catégories du الصرف** · **tranchée (2026-10-12)**
Décision de l'auteur : elles sont permises **seulement** au niveau 0 pour ranger les formes
dans les deux tableaux d'identité. Elles n'entrent jamais dans l'analyse des corrélations.
Affichage décidé : seules les cases employées dans le Coran sont montrées ; un clic donne les
formes du même genre non employées ; une ligne nomme les catégories entièrement absentes.

**D-23 — Formes de classement ambigu (niveau 0)** · **tranchée (2026-10-12)** — case « ambiguë », sans choix automatique ni validation manuelle
Un même وزن peut servir plusieurs types (فَعِيل : مبالغة ou صفة مشبهة ; مَفْعَل : مصدر ميمي،
اسم زمان ou اسم مكان). Défaut : case « ambiguë » qui nomme les types possibles, sans choix
automatique. L'auteur préfère-t-il trancher lui-même ces cas un par un (validation manuelle
enregistrée) ?

**D-24 — Arabe classique ou arabe en général ?** · **tranchée (2026-10-12)**
Décision de l'auteur : **seuls les dictionnaires classiques** comptent pour l'état
« attestée ». Les sources modernes (Qabas, Arramooz…) sont écartées.

**D-25 — Quels dictionnaires classiques ?** · **tranchée (2026-10-12)**
Décision de l'auteur : la liste proposée est retenue (ordre chronologique) :
كتاب العين (الخليل) ، جمهرة اللغة (ابن دريد) ، تهذيب اللغة (الأزهري) ، الصحاح (الجوهري) ،
مقاييس اللغة (ابن فارس) ، المحكم (ابن سيده) ، أساس البلاغة (الزمخشري) ، لسان العرب
(ابن منظور) ، القاموس المحيط (الفيروزآبادي) ، تاج العروس (الزبيدي).
لسان العرب en priorité ; les autres sont utilisés s'ils sont présents dans OpenITI.
Claude Code note dans `QUESTIONS.md` lesquels sont introuvables.

**Langue de l'interface** · **décidée (2026-10-16)**
Décision de l'auteur : l'interface web et la ligne de commande sont **en arabe** ; les codes
courts (E0–E4, O1–O5, R1–R3) sont gardés à côté des libellés ; chiffres occidentaux. Le code,
les tests et `QUESTIONS.md` restent en français. Cela remplace, pour les messages de
l'interface, la convention « messages utilisateur en français » de `CLAUDE.md`. Reporté ici
par Claude Code le 2026-11-08, à la demande de l'auteur.
Complément (2026-11-08) : les termes de `docs/GLOSSAIRE_INTERFACE.md` sont **tous acceptés**
par l'auteur.

## E. Correspondance avec le journal de développement (QUESTIONS.md)
| Décision | Question du journal | Note |
|---|---|---|
| D-01 Segment | Q1, Q16, Q56 | **Souple** retenu par l'auteur (2026-11-02). Constat de Claude Code : le réglage **souple** fait coïncider 5 des 7 phrases du document avec un segment ; le réglage strict, une seule. |
| D-02 Forme du texte / mufahras | Q2, Q14, Q20 | Réglage « sans clitiques » de Q2 **écarté** (il retire aussi les pronoms). Nouvelle règle : seules les واو collées en tête de mot sont séparées (les six sortes, Q20). |
| D-08 Familles | Q23, Q36, Q43 | v1 : 1 élément commun en plus du pivot, sans حروف وضمائر. v2 : seuil comparé au hasard (délégation). |
| D-10 Contraintes | Q39 | Association établie à partir de 3 segments communs. |
| D-21 Niveau 0 | Q38 | Genre retiré du tableau des noms. |
| D-03 الشكل, D-04 voyelle finale | Q7, Q12 | Le الشكل intérieur distingue يَقْدِرُ (قَدَرَ) de يُقَدِّرُ (قَدَّرَ) **sans recours au lemme**. |
| D-06 codes E | Q3, Q4 | Le code actuel utilise le lemme (niveaux 0 à 2) : à remplacer par les codes E de SPEC §2.2. |
| D-12 Lectures | Q6 | Données trouvées par Claude Code : 8 riwāyāt de 4 lecteurs (KFGQPC). |

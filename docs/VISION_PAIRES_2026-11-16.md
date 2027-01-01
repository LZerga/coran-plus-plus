# Des paires aux règles : vision d'ensemble

*Étude des المتشابهات. Synthèse des discussions M-08 à M-13 et des propositions du 16 novembre 2026. Ce document ne change ni le code ni le journal de l'étude. Il est fait pour être relu par l'auteur, puis donné à la session qui code.*

## 0. L'essentiel en une page

**Le nœud du problème.** Depuis le lot 1, une seule règle faisait trois métiers à la fois : choisir quelles paires examiner, dire si deux textes se ressemblent, et protéger du hasard. C'est pour cela qu'elle a grossi (60 %, inclusion, filtre caché de 6 cases), et que chaque correction en a appelé une autre.

**La solution : trois étages séparés.**

| Étage | Question | Nature |
|---|---|---|
| 1. Porte d'entrée | Quelles paires de textes examine-t-on ? | technique et large ; ce n'est pas un résultat |
| 2. Fiche de la paire | Que note-t-on sur chaque paire ? | description ; aucune paire n'est rejetée |
| 3. Vues | Que regarde-t-on ? | réglages d'affichage, avec le hasard à côté |

Vos objections trouvent chacune leur place. « Pourquoi des critères ? » : il n'y en a plus à l'étage 2. « La partie commune d'abord » : c'est la porte. « Le nombre de zones comme variable » : c'est une ligne de la fiche. « Qu'ont-ils en commun ? » : c'est le cadre, lu sur la fiche.

**Mon avis sur votre dernière proposition.** « Les mots fréquents ne comptent que dans une structure commune » est une bonne règle : une seule phrase, pas de formule de rareté, et elle nettoie la mesure de l'ordre. Il faut lancer la mesure qu'Opus propose. J'ajoute trois réserves (§2).

**Un constat nouveau, vérifié aujourd'hui.** Le seuil de 4 mots communs écarte la moitié du catalogue actuel, et ce sont les clôtures courtes : `و أُولَٰئِك هُم ٱلْمُفْلِحُون` / `و أُولَٰئِك هُم ٱلْمُهْتَدُون`, `و لَهم عَذَاب عَظِيم` / `و لَهم عَذَاب أَلِيم`. Ce sont pourtant les meilleurs points de choix du projet : un cadre, une seule case qui change. Personne ne l'a décidé ; c'est un effet de bord. Il faut une seconde porte pour les textes courts (§2).

**Quatre décisions vous attendent** (§7) : l'architecture en trois étages ; la porte des textes courts ; la règle des mots fréquents, après mesure ; M-08, le réseau plutôt que les noyaux.

## 1. Ce qui est acquis

| Sujet | Décision | Source |
|---|---|---|
| Unité | segment souple, verset en second ; textes distincts ; basmala exclue | M-01 |
| Comptage | un texte compte une fois par sourate | M-04 |
| Changement | compté par zones « milieu » | M-11 |
| Même racine, autre forme | compte comme un changement | M-02 |
| Grammaire | les liens imposés par la langue sont marqués, pas retirés | M-12 |
| Commun | mots identiques seulement | vérifié le 16 novembre |
| Niveaux | A : 5 cases et plus ; B : 4 cases, marqué ; C : cadres | M-03 |
| Contrôle | interne au Coran ; mots mélangés entre textes ; graine fixe | règle 7 |

Ce qui tombe : le seuil de 60 %, la règle des inclusions et le filtre de 6 cases ne sont plus des règles d'admission. Ils deviennent des chiffres notés sur la paire.

## 2. Étage 1 : la porte d'entrée

**Son rôle.** Dire quelles paires on prend la peine de décrire, parmi 45 millions possibles. Rien n'est conclu à cet étage. Une porte est bonne si elle ne perd pas de bonnes paires et si le calcul reste faisable.

**Porte 1, par le vocabulaire (votre idée).** Deux textes entrent s'ils ont au moins 4 mots communs, où qu'ils soient. Un mot fréquent ne compte que s'il fait partie d'une structure commune : une suite d'au moins 2 mots identiques, dans le même ordre, dans les deux textes. La واو suit la même règle.

**Porte 2, par le cadre (textes courts).** Deux textes de 4 ou 5 cases entrent s'ils ne diffèrent que par une zone, tout le reste étant identique et à la même place. C'est l'ancienne règle, gardée pour les seuls textes courts, avec la marque du niveau B. Elle est nécessaire :

| Catalogue actuel (lot 1, segments) | Paires | Au moins 4 mots communs, sans واو | Au moins 3 |
|---|---|---|---|
| Niveau A, plus court de 5 cases | 654 | 221 | 461 |
| Niveau A, 6 cases | 362 | 291 | 356 |
| Niveau A, 7 cases et plus | 488 | 477 | 488 |
| Niveau B, 4 cases | 609 | 87 | 377 |
| **Ensemble** | **2 113** | **1 076** | **1 682** |

Compte fait sur la table du lot 1, en formes distinctes identiques. Avec la واو comptée, le total monte à 1 319 ; la règle des blocs donnera un chiffre entre les deux.

**Trois réserves sur la règle des mots fréquents.**

- **Le nom.** L'annotation ne donne pas des حروف mais des mots sans racine : `ذَٰلِك`, `ٱلَّذِين`, `هُم` en font partie. Il faut dire « mot sans racine », qui s'exprime avec les notions du document, et non « حرف », qui est une catégorie de grammaire (règle 4).
- **Le seuil de fréquence.** 5 %, 2 % ou 1 % : c'est de nouveau un chiffre à choisir. La variante « mots sans racine » n'en demande aucun. À résultat égal, elle est préférable. Si un seuil est tout de même retenu, il doit être confirmé sur l'autre moitié des sourates.
- **Les blocs faits seulement de mots fréquents.** `و مَا` et `و لَا` sont des suites de 2 mots identiques ; deux blocs de ce genre feraient 4 mots communs. Or une suite commune de 2 mots se trouve dans 78 % des paires du texte mélangé (M-11). Il faut compter à part les paires admises seulement grâce à de tels blocs.

**Comment juger les portes.** Les critères sont fixés avant le calcul :

1. les paires suivies se comportent comme attendu (16:11 / 13:3 entre, 13:16 / 17:55 n'entre pas) ;
2. le recouvrement avec le catalogue actuel, par longueur du plus court texte ;
3. la stabilité : si la vue « variation d'un même texte » (§4) est presque la même d'une porte à l'autre, la porte ne compte pas, et on prend la plus simple à dire ;
4. le hasard par couple de longueurs.

Ordre de préférence à résultat égal : mots sans racine, puis seuil de fréquence, puis poids de rareté.

## 3. Étage 2 : la fiche de la paire

Chaque paire entrée reçoit la même fiche. Rien n'est rejeté.

| Ligne de la fiche | Ce qu'elle dit | Exemple : 16:11 / 13:3 |
|---|---|---|
| Mots communs | mots identiques dans les deux textes | 5 |
| Blocs communs | suites identiques ; c'est le جزء identique | 2 blocs, de 3 et 2 mots |
| Ordre | part des mots communs restés dans le même ordre | 100 % |
| Disposition | groupés ou dispersés, dans chaque texte | dispersés dans les deux |
| Zones | nombre de zones « milieu » ; c'est le جزء différent | 1 |
| Contenu des zones | ajout, retrait, remplacement ; même racine ou non | `لَـَٔايَة` / `لَـَٔايَٰت`, même racine |
| Degré | part des mots identiques dans le plus long texte | 83 % |
| Inclusion | tout le texte court est dans le long : oui ou non | non |
| Niveau | longueur du plus court texte (A, B) | A |
| Hasard | part du hasard dans la tranche de cette paire | proche de 0 |

Cela répond à trois de vos questions. Le cas آية / آيات n'est pas un mot commun : c'est le contenu de la zone, et c'est là que commence la logique de variation. L'inclusion n'est plus une règle : c'est une ligne de la fiche. « Dispersés » est noté pour chaque texte, donc les trois cas restent visibles.

## 4. Étage 3 : les vues

Une vue est un tri de la table des fiches. Ses seuils sont des paramètres. Chiffres de la mesure M-13 (porte par la rareté, 10 974 paires) :

| Vue | Définition | Paires | Hasard |
|---|---|---|---|
| Variation d'un même texte | degré de 50 % et plus | 3 191 | 17, soit 0,5 % |
| Formule partagée | degré sous 50 % | 7 783 | 402, soit 5 % |
| Marque : inclusion | texte court entier dans le long | 525 | à mesurer |
| Marque : ordre différent | un mot commun au moins a changé de place | à recompter | à mesurer |

La première vue est le catalogue des variations minimales. Elle se lit par nombre de zones : 1 zone 1 252 paires, 2 zones 1 237, 3 zones 553, 4 et plus 149. L'affichage par défaut peut s'arrêter à 2 zones ; le reste est à un clic.

La seconde vue est votre réseau des أجزاء communs. Elle rejoint les cadres du lot 2 et les répétitions.

Le seuil de 50 % n'est pas choisi par goût : c'est là que la mesure sépare les deux populations. Il reste un paramètre, à confirmer sur l'autre moitié des sourates.

## 5. Après les paires : réseau, cadres, règles

- **Le réseau (M-08).** Les paires de la première vue sont les flèches. Une flèche porte sa zone. Un axe réunit les flèches qui touchent la même case. Un carré dit si deux changements sont libres ou liés. Les noyaux ne restent qu'un affichage.
- **Le cadre.** C'est ce qui ne change pas le long des axes : la réponse à « qu'ont-ils en commun ». Il se lit en trois degrés : identique, même racine, même place.
- **Les tests.** Ils se font à l'échelle du cadre dans tout le Coran, pas du groupe (M-10). Test de raréfaction pour une case fermée ; un texte par sourate ; liens de grammaire marqués (M-12) ; confirmation sur l'autre moitié des sourates.
- **La fiche de règle** (lot 3) : un cadre, une case, les options, le lien observé, son domaine, son statut.

## 6. Rectifications et ordre de codage

| N° | Travail | Où |
|---|---|---|
| 1 | Mesure des portes : les variantes d'Opus, plus la porte 2 et les critères du §2 | hors du code, protocole au journal |
| 2 | Vos décisions (§7) | journal, A_TRANCHER |
| 3 | Lot 1 bis : le commun en mots identiques ; le filtre de 6 cases retiré ; zones au lieu d'opérations ; portes ; table des fiches ; pages par vue | `etude/`, `parametres.yaml` |
| 4 | Tests : les paires suivies deviennent des tests ; les comptes sont refaits | `tests/` |
| 5 | Lot 2 bis : groupes, cadres et réseau à partir de la première vue | `etude/` |
| 6 | Lot 3 : carrés, raréfaction, marques de grammaire, fiches de règle | `etude/` |

Les chiffres de M-06, M-07 et M-09 deviennent caducs à l'étape 3. Le journal doit le dire.

## 7. Décisions qui vous attendent

| N° | Question | Ma recommandation |
|---|---|---|
| 1 | Adopter les trois étages : porte, fiche, vues ? | oui ; cela remplace M-07 |
| 2 | Garder les textes courts par une seconde porte (une zone, le reste identique) ? | oui, avec la marque B |
| 3 | Quelle règle pour les mots fréquents ? | attendre la mesure ; à résultat égal, « mots sans racine » |
| 4 | M-08 : réseau ou noyaux ? | réseau ; noyaux pour l'affichage seulement |

Notions nouvelles à valider (règle 4) : porte d'entrée, mot commun, bloc commun, zone, degré, mot sans racine, vue. Toutes se disent avec forme, racine et position.

## 8. Limites de ce document

- La porte 2 n'est pas mesurée. Son hasard est connu par M-03 : environ 8 % à 4 cases, 2 % à 5 ou 6.
- Les chiffres des vues viennent de la porte par la rareté. Ils changeront un peu avec une autre porte ; c'est le critère 3 du §2.
- Le compte du §2 est fait sur la table du lot 1, sans appliquer la règle des blocs.
- La marque « ordre différent » n'a pas encore de chiffre propre.
- Rien n'est changé dans le code ni dans le journal de l'étude.

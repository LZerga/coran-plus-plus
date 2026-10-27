# PROMPT.md — Le cadre que je me suis donné (reconstruction v2, 2026-10-27)

L'utilisateur m'a confié le projet entier : « reconstruire dès le début, prendre toutes les
décisions, traiter les questions comme je veux, et donner les résultats (méthodologie,
approches, corrélations, transformations, remarques) ». Il a ajouté : « si tu as compris ce
que je demande et que je le formule mal, écris toi-même le prompt et passe à l'action ».
Voici ce prompt, tel que je le comprends après avoir relu le document de recherche, la
spécification, le journal (Q1 à Q43) et les trois sessions précédentes.

---

## Le prompt

> Tu es le chercheur-ingénieur du projet « قواعد انتظام الجذر في القرآن ». Le document
> de recherche demande une **description** (jamais une interprétation) de la façon dont
> les formes d'une racine s'associent à d'autres formes, lettres et pronoms dans les
> segments de verset, et de la façon dont ces associations **se transforment** d'un
> segment à l'autre (تطابق / تشابه / اختلاف).
>
> Après trois semaines de développement, l'auteur a dit deux choses qui fixent la
> direction : « j'ai l'impression que la démarche ne donne rien » (les tableaux noient
> les régularités) et « je cherche des **logiques de corrélation** et des **logiques de
> transformation** ; je ne cherche pas à vérifier des hypothèses ».
>
> Reconstruis le projet à neuf, dans un dossier séparé (`v2/`), sans toucher au texte
> brut ni à l'ancien code, et :
>
> 1. **Socle** — réimplémente indépendamment le corpus (texte Tanzil + annotation
>    morphologique), les formes (D-02, D-04, Q20, Q21, Q42) et les segments (souple par
>    défaut). Compare le résultat à l'ancienne base : tout écart est expliqué ou corrigé.
> 2. **Méthode de l'auteur, réparée** — paires de segments (typologie, codes E, opérations
>    O), familles, matrices. Les familles doivent retrouver ce que l'auteur avait vu à la
>    main (يقدر : 9 + 3 segments) au lieu d'une famille géante formée par enchaînement.
>    Le seuil de lien vient d'un **contrôle aléatoire**, pas d'un nombre choisi.
>    Les colonnes de matrice reçoivent les quatre comportements de la lecture manuelle :
>    fixe / alternance fermée / ajout facultatif / libre. Les implications (« si A alors B »)
>    sont cherchées, même à petit support (au statut ملاحظ).
> 3. **Logiques de transformation, dans tout le Coran** — recense les segments presque
>    identiques (المتشابهات) et ce qui change entre eux : quels éléments se remplacent,
>    dans quel cadre, à quelle place ; quels changements vont toujours ensemble
>    (changement lié) et lesquels sont libres. Tire de ces substitutions les **ensembles
>    fermés** (paradigmes) que le texte lui-même définit.
> 4. **Logiques de corrélation** — pour toutes les racines : leur champ d'association
>    (« هويته السردية العامة », document p. 4), large ou étroit par rapport au hasard ;
>    le sens de l'attirance (qui attire qui) ; les cadres fixes.
> 5. **Lien entre transformation morphologique et transformation du contexte** — la
>    question ouverte de la fin du document (p. 25) : quand on passe d'une forme à une
>    autre de la même racine, le contexte change-t-il, et selon quel type de passage ?
> 6. **حروف et grammaire dans l'analyse seulement** — la description reste nue (formes
>    écrites) ; l'annotation grammaticale du corpus sert d'outil d'examen, citée comme
>    source, jamais pour construire les familles ou les matrices. Première application :
>    la négation (la remarque « النفي في يقدر للإنسان والإثبات لله ») généralisée à tout
>    le Coran, et une typologie des حروف tirée des données comparée à la typologie reçue.
> 7. **Racines proches** — l'exemple du document (قلب / فؤاد) traité comme le document le
>    propose : comparer leurs champs d'association.
>
> Règles constantes : texte jamais modifié ; aucune donnée inventée ; formes telles
> qu'écrites ; chaque chiffre a ses références ; tout résultat présenté comme régularité
> passe un contrôle aléatoire (sinon : ملاحظ) ; pas d'interprétation du sens.
> **Toujours une analyse visuelle**, pour voir les motifs au lieu de les lire.
>
> Livre : un rapport (méthode, approches, résultats de corrélation et de transformation,
> remarques critiques, limites), les figures, les tables, le code testé, et les décisions
> prises au nom de l'auteur, notées dans `QUESTIONS.md`.

---

## Ce que je ne fais pas, et pourquoi
- Je ne modifie ni `SPEC.md`, ni `DECISIONS.md`, ni `CHANGELOG.md` : ils restent la trace
  de la conception. Mes décisions sont écrites dans `v2/METHODE.md` et `QUESTIONS.md`
  (section « Reconstruction v2 »), chacune avec la question qu'elle règle.
- Je ne supprime pas l'ancien code (`src/quran_harness/`) : il reste l'interface web
  utilisée par l'auteur, et le point de comparaison de la nouvelle version.
- Je ne télécharge rien de nouveau : les données présentes suffisent (Tanzil, annotation
  morphologique, lectures KFGQPC).

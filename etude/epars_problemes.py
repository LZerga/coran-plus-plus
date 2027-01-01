"""M-124, M-125 : ranger les paires de mots épars, et montrer celles qui posent problème. Description. Le tri (`tri_epars`) dit ce qui
reste dans le registre ; `registre` l'applique (M-135).

- **Mot plein** : un mot à racine, ou un nom propre. Tout le reste (les حروف, ٱلَّذِين, مَن, هُم…) est une **constante** ; les lettres collées
  avant un mot plein aussi (M-152, `fixe` : la même définition que « Le segment seul »).
- **Le même mot** (M-125) : même base et même racine, à l'écriture près (`pairs.base_commune`, M-126). Une constante :
  même base, même nature (مَا حرف n'est pas مَا اسم), et la même lettre de sens collée avant (بِه n'est pas لَه).
- **L'équation commune** : la plus longue suite d'éléments dans le même ordre dans les deux textes, **d'abord ce qui est collé** ; puis un
  حرف جر resté seul, loin de son mot, est retiré (M-125 : فِى … سَبِيل ٱللَّه). La واو seule ne compte pas.
- **Les sortes** : voir `sorte_de`. Un mot répété dans l'équation compte une fois.
- **Le moule** (M-125) : trois questions, `typer` : de quoi il est fait, comment il se tient, où est le vide.
- **Le genre** (M-130) des équations à un seul mot plein : le mot plein est collé à des constantes ; ou un moule de constantes tient seul, et le
  mot plein remplit son vide ; ou tout est séparé. L'auteur accepte les deux premiers ; il juge le troisième, et les équations du premier où
  il ne reste, sans la racine, que le mot plein et une constante.
- **Le noyau**, ou groupe (M-130, M-131) : dans une équation, les textes liés deux à deux par une paire plus forte qui dit plus que l'équation.
- **Le petit vide** (M-127) : un mot du moule reste fixe par sa base ; ce qui change à son bord (une lettre collée avant, un pronom ou
  une terminaison après) est un petit vide, écrit du côté où il est : ▢ٱللَّه, قَبْلـ▢. Il répond aussi à « où est le vide ».
- **Le ف du moule** (M-135) : après مَن, إِن, مَا…, un mot qui commence par un ف collé dans les deux textes, dans le même vide : le moule s'écrit
  مَن … فَـ▢. Le ف est une constante de plus, et une partie de l'équation. M-136 (l'auteur) : avec son ouvrant, il fait un moule qui tient seul ;
  une équation où tout était séparé, le mot plein à part, est donc du deuxième genre, accepté.

`python -m etude.epars_problemes` : `tables/epars_equations.csv` (une paire par ligne), `tables/epars_problemes.json`, pages
`epars_problemes.html`, `epars_tri.html`, `epars_juger.html`, `epars_rangees.html`, `moules.html`, `moules_mixtes.html` (`pages_moules`)."""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
from dataclasses import dataclass, field

from . import composition as CO
from . import fixe as FX
from . import huruf as HU
from . import mots_epars as ME
from . import pairs as P
from . import revue_portes as RV
from .chemins import ETUDE_DIR, SORTIES

BLOC, DEUX, MOULE, RACINE = ("un petit bloc", "deux mots pleins ou plus", "un mot plein dans un moule",
                             "un mot plein et un mot de même racine")
INVERSE, SANS = "deux mots pleins, en ordre inverse", "un moule sans mot plein"
COLLE, SEUL = "un mot plein et ses constantes, collés", "un seul élément commun"
SORTES = (BLOC, DEUX, MOULE, RACINE, INVERSE, SANS, COLLE, SEUL)
PLACE = {BLOC: "paires", DEUX: "paires", MOULE: "à juger", RACINE: "à juger", INVERSE: "à voir", SANS: "moules mixtes",
         COLLE: "liste à part", SEUL: "liste à part"}
P_BASE, P_RACINE, P_CONST, P_CONST_BASE, P_JARR, P_CONTACT = 100000, 500, 300, 290, 100, 350   # un mot plein passe avant tout ; la racine seule, après une constante collée
REPONSES = "validation_m125"
SIGNALES = "validation_m130"                            # les textes « ne va pas » de la page des paires acceptées (un fichier par page)
G_COLLE, G_MOULE, G_SEPARE = "le mot plein est collé à des constantes", "un moule de constantes, le mot plein à part", "tout est séparé"
G_RACINE = "le mot plein et le mot qui le touche, plus une racine"   # [كون] … فِى ٱلْأَرْض : repris au premier genre, à juger (M-130 (2))


@dataclass
class Contexte:
    """Ce que l'annotation dit de chaque place : sa nature (`pos`), ses lettres collées avant (`avant`)."""
    pos: dict
    avant: dict
    coupe: dict = field(default_factory=dict)           # M-127 : (lettres avant, base, ce qui suit la base)

    @classmethod
    def lire(cls) -> "Contexte":
        u = CO.unites_coupees()
        return cls(HU.contexte()[0], {r: tuple(c["avant"]) for r, c in u.items()},
                   {r: (tuple(c["avant"]), c["base"], tuple(q[2:] for q in c["queue"].split())) for r, c in u.items()})


VIDE = Contexte({}, {})


T_ALLADHI = re.compile("ٱل[\u064b-\u0651]*[ذت]")           # ٱلَّذِى, ٱلَّذِين, ٱلَّتِى, ٱلَّذَان


def lettres_de_sens(m: ME.Mot, cx: Contexte) -> tuple:
    """بِ, لِ, كَ collées avant une constante ; فَ, أَ, وَ et la لَ d'insistance n'en changent pas le sens.
    M-134 : ٱلَّذِين reste le même mot après ces lettres (لِلَّذِين كَفَرُوا / ٱلَّذِين كَفَرُوا), comme un mot plein : la lettre est son petit vide."""
    if T_ALLADHI.match(m.base):
        return ()
    return tuple(x for x in cx.avant.get(m.ref, ()) if x[:1] in "بك" or x == "لِ")


def mot_plein(m: ME.Mot, cx: Contexte) -> bool:
    return not FX.mot_fixe(m.sorte == "racine", cx.pos.get(m.ref) == "PN")


def identite(m: ME.Mot) -> tuple:
    return m.base, m.racine


def poids(x: ME.Mot, y: ME.Mot, cx: Contexte) -> int:
    if "و" in (x.forme, y.forme):
        return 0
    px, py = mot_plein(x, cx), mot_plein(y, cx)
    if px and py:
        if identite(x) == identite(y):
            return P_BASE + (x.forme == y.forme)
        return P_RACINE if x.racine and x.racine == y.racine else 0
    if px or py or x.sorte != y.sorte or x.base != y.base or lettres_de_sens(x, cx) != lettres_de_sens(y, cx):
        return 0
    if x.sorte == "harf" and cx.pos.get(x.ref) == "P":
        return P_JARR
    return P_CONST if x.forme == y.forme else P_CONST_BASE


def touche(W: list[ME.Mot], i: int, j: int) -> bool:
    """Rien entre les deux places, ou la واو seule."""
    return all(m.forme == "و" for m in W[i + 1:j])


def equation(A: list[ME.Mot], B: list[ME.Mot], cx: Contexte) -> list[tuple[int, int, int]]:
    """[(place dans A, place dans B, poids)] : la suite de même ordre la plus lourde, sans les حروف جر restés seuls. Un mot répété
    (ٱللَّه … ٱللَّه) ne passe pas avant deux mots différents (ٱعْلَمُوا … ٱللَّه)."""
    eq = _suite(A, B, cx)
    f = pleins(A, eq)
    if len(f) != 1 or not deux_mots_dans_l_ordre(A, B, cx):
        return eq
    out = _suite(A, B, cx, next(iter(f)))
    if len(pleins(A, out)) < 2:                         # M-137 : dans un long verset, beaucoup de constantes pèsent plus qu'un mot plein affaibli
        n = min(len(A), len(B)) + 1
        petit = n * (P_CONST + P_CONTACT)               # plus que toutes les constantes ensemble
        for x in sorted({identite(m) for m in A if mot_plein(m, cx)} & {identite(m) for m in B if mot_plein(m, cx)}, key=str):
            essai = _suite(A, B, cx, x, petit, petit * (n + 1))
            if len(pleins(A, essai)) >= 2:
                return essai
    return out


def _suite(A, B, cx: Contexte, faible: tuple | None = None, p_faible: int = P_BASE // 100, p_mot: int = P_BASE) -> list[tuple[int, int, int]]:
    P = [[(0, None)] * (len(B) + 1) for _ in range(len(A) + 1)]
    M: dict = {}
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            best, w = max(P[i][j + 1], P[i + 1][j], key=lambda z: z[0]), poids(x, y, cx)
            if w:
                lourd = w if w < P_BASE else p_faible if identite(x) == faible else p_mot + w - P_BASE
                av, colle = P[i][j], M.get((i - 1, j - 1))
                if colle and colle[0] + P_CONTACT >= av[0]:
                    av = (colle[0] + P_CONTACT, colle[1])
                M[i, j] = (av[0] + lourd, (av[1], i, j, w))
                if M[i, j][0] >= best[0]:
                    best = M[i, j]
            P[i + 1][j + 1] = best
    out, q = [], P[-1][-1][1]
    while q:
        out.append(q[1:])
        q = q[0]
    out = out[::-1]

    def colles(u, v):
        return touche(A, u[0], v[0]) and touche(B, u[1], v[1])
    return [e for k, e in enumerate(out) if e[2] != P_JARR or (k and colles(out[k - 1], e)) or (k + 1 < len(out) and colles(e, out[k + 1]))]


def blocs(A, B, eq) -> list[list]:
    """L'équation, coupée où deux éléments ne se touchent pas dans les deux textes."""
    out: list[list] = []
    for e in eq:
        if out and touche(A, out[-1][-1][0], e[0]) and touche(B, out[-1][-1][1], e[1]):
            out[-1].append(e)
        else:
            out.append([e])
    return out


@dataclass
class Paire:
    id: str
    a: str
    b: str
    eq: list
    sorte: str
    meme_ordre: bool
    cle: tuple = ()
    type: tuple = ()                                    # (de quoi il est fait, comment il se tient, où est le vide)
    eloignee: bool = False
    petits: tuple = ()                                  # M-127 : pour chaque élément de `eq`, (écrit avec son petit vide, son côté)
    genre: str = ""                                     # M-130 : MOULE et RACINE seulement
    croises: tuple = ()                                 # INVERSE : les mots communs que l'ordre écarte
    fa: tuple = ()                                      # M-135 : les ف du moule, voir `fa_du_moule`
    colle: tuple = ()                                   # M-152 : les lettres collées avant le mot plein, dans A et dans B


def nom_plein(m: ME.Mot) -> str:
    return m.racine or m.base


def communs(A: list[ME.Mot], B: list[ME.Mot], cx: Contexte) -> set:
    """Les racines (ou les noms propres) des mots pleins présents dans les deux textes, sans regarder l'ordre."""
    return set.intersection(*({nom_plein(m) for m in W if mot_plein(m, cx)} for W in (A, B)))


def pleins(A, eq) -> set:
    return {identite(A[i]) for i, _, w in eq if w >= P_BASE}


def tient_un_mot_sans_racine(A, B, eq) -> bool:
    """Un mot plein touche, dans les deux textes, un mot sans racine qui n'est pas un حرف : ٱلَّذِين كَفَرُوا, لَعَلّهم يَرْجِعُون."""
    return any((u[2] >= P_BASE and v[2] < P_RACINE and A[v[0]].sorte == "autre") or (v[2] >= P_BASE and u[2] < P_RACINE and A[u[0]].sorte == "autre")
               for b in blocs(A, B, eq) for u, v in zip(b, b[1:]))


def sorte_de(A, B, eq: list, serree: bool, cx: Contexte) -> str:
    com = communs(A, B, cx)
    memes = set.intersection(*({identite(m) for m in W if mot_plein(m, cx)} for W in (A, B)))
    f = pleins(A, eq)                                                   # un mot répété compte une fois
    r = {A[i].racine for i, _, w in eq if w == P_RACINE} - {x[1] for x in f}
    if serree and f and len(com) >= 2:
        return BLOC
    if len(f) >= 2:
        return DEUX
    if f and tient_un_mot_sans_racine(A, B, eq):
        return BLOC
    if len(memes) >= 2:
        return INVERSE
    if f and r:
        return RACINE
    if f and len(com) >= 2:
        return INVERSE
    if len({(A[i].base, w >= P_RACINE) for i, _, w in eq}) < 2:          # un seul élément, même répété (مَا … مَا)
        return SEUL
    if not f:
        return SANS
    return COLLE if len(blocs(A, B, eq)) == 1 else MOULE


def genre_de(A, B, eq) -> str:
    """M-130 : la place du seul mot plein sûr de l'équation (MOULE, RACINE)."""
    bl = blocs(A, B, eq)
    if any(any(w >= P_BASE for *_, w in b) and any(w < P_RACINE for *_, w in b) for b in bl):
        return G_COLLE
    return G_MOULE if any(sum(w < P_RACINE for *_, w in b) >= 2 for b in bl) else G_SEPARE


def place(p: Paire) -> str:
    """Où va la paire : les deux premiers genres sont acceptés par l'auteur (M-130)."""
    return "acceptée" if p.genre in (G_COLLE, G_MOULE) else PLACE[p.sorte]


def liens_forts(ps: list[Paire], paires) -> set:
    """Les paires du registre qui ne tiennent pas à une seule équation à un mot plein, à un moule ou à un ordre inverse."""
    return {frozenset(q) for q in paires} - {frozenset((p.a, p.b)) for p in ps if p.sorte not in (BLOC, DEUX)}


def force_du_lien(A, B, eq) -> tuple:
    """M-134 : ce que les deux textes ont d'un seul tenant (le plus long bloc de leur équation), puis ses mots pleins, puis sa longueur."""
    bl = blocs(A, B, eq)
    return max(sum(1 for *_, w in b) for b in bl), len(pleins(A, eq)), len(eq)


def liens_proches(textes: list[str], cle: tuple, T: dict, forts: set, cx: Contexte) -> dict:
    """M-131 : les liens forts entre ces textes qui disent **plus que l'équation** `cle` : la leur est plus longue, ou tient deux mots pleins.
    وَمَن أَصْدَق مِن ٱللَّه / وَمَن يُضْلِل ٱللَّه فَمَا لَه مِن : rien de plus que مَن … ٱللَّه."""
    n, out = sum(bool(c[1]) for c in cle), {}
    for k, a in enumerate(textes):
        for b in textes[k + 1:]:
            if frozenset((a, b)) in forts:
                eq = equation(T[a][0], T[b][0], cx)
                if len(eq) > n or len(pleins(T[a][0], eq)) > 1:
                    out[frozenset((a, b))] = force_du_lien(T[a][0], T[b][0], eq)
    return out


def noyaux(textes: list[str], forts) -> list[list[str]]:
    """Les textes rangés en noyaux : dans un noyau, **chaque** texte est lié à tous les autres (pas de chaîne). Un texte seul est son propre
    noyau. `forts` : les liens (M-134 : avec leur force ; les plus forts réunissent les textes d'abord, à force égale dans l'ordre donné)."""
    rang = {t: k for k, t in enumerate(textes)}
    force = forts if isinstance(forts, dict) else dict.fromkeys(forts, ())
    de = {t: [t] for t in textes}
    liens = [tuple(sorted(l, key=rang.get)) for l in force if len(l) == 2 and l <= rang.keys()]
    for a, b in sorted(liens, key=lambda l: (tuple(-x for x in force[frozenset(l)]), rang[l[0]], rang[l[1]])):
        g, h = de[a], de[b]
        if g is not h and all(frozenset((x, y)) in force for x in g for y in h):
            g.extend(h)
            for x in h:
                de[x] = g
    return sorted((sorted(g, key=rang.get) for g in {id(g): g for g in de.values()}.values()), key=lambda g: (-len(g), rang[g[0]]))


def mot_du_moule(cle: tuple) -> tuple:
    """Le mot plein sûr de l'équation (il est seul de son espèce dans MOULE et RACINE)."""
    return next(c for c in cle if c[1] == "mot")


def moule_seul(cle: tuple, colle: str = "") -> tuple:
    """L'équation sans ses racines, le mot plein remplacé par ▢ : ce que des mots pleins différents partagent. `colle` : les lettres fixes
    que toutes ses paires ont devant ce mot (M-152) : مِن … بِـ▢."""
    out: list[tuple] = []
    for c in cle:
        c = ((FX.ecrire(colle) if colle else "") + "▢", "") if c[1] == "mot" else ("…", "") if c[1] == "racine" else c
        if c != ("…", "") or (out and out[-1] != c):
            out.append(c)
    return tuple(out[:-1] if out and out[-1] == ("…", "") else out)


FAIT = ("des حروف seuls", "des mots sans racine seuls", "mixte : حروف et mots sans racine", "un mot plein et des constantes",
        "un mot plein seul", "plusieurs mots pleins et des constantes", "plusieurs mots pleins seuls", "rien de fixe : la racine seule")
TENUE = ("un seul mot", "collé", "séparé", "un bloc et des mots séparés", "des blocs séparés")
MILIEU, BORDS = ("pas de vide au milieu", "un vide au milieu", "plusieurs vides au milieu"), ("ni avant ni après", "avant", "après", "avant et après")


def typer(A, B, eq, cx: Contexte) -> tuple[str, str, tuple[str, str]]:
    """Les trois questions du moule."""
    if not eq:
        return FAIT[7], TENUE[0], (MILIEU[0], BORDS[3])
    f = len(pleins(A, eq))
    c = {A[i].sorte for i, _, w in eq if w < P_RACINE}
    if f:
        fait = FAIT[(3 if c else 4) if f == 1 else (5 if c else 6)]
    else:
        fait = FAIT[7] if not c else FAIT[2] if len(c) > 1 else FAIT[0] if c == {"harf"} else FAIT[1]
    bl = blocs(A, B, eq)
    longs = sum(len(b) >= 2 for b in bl)
    tenue = TENUE[0] if len(eq) == 1 else TENUE[1] if len(bl) == 1 else TENUE[2] if not longs else TENUE[3] if longs == 1 else TENUE[4]
    av = not (touche(A, -1, eq[0][0]) and touche(B, -1, eq[0][1]))
    ap = not (touche(A, eq[-1][0], len(A)) and touche(B, eq[-1][1], len(B)))
    return fait, tenue, (MILIEU[min(len(bl) - 1, 2)], BORDS[av + 2 * ap])


PETIT = ("aucun mot ne change de bord", "avant un mot", "après un mot", "avant et après")
NE_LIE_PAS = set("\u0627\u0671\u0623\u0625\u0622\u062f\u0630\u0631\u0632\u0648\u0624\u0621\u0649\u0629")     # lettres qui ne s'attachent pas à la suivante


def petit_vide(x: ME.Mot, y: ME.Mot, cx: Contexte) -> tuple[str, int]:
    """M-127 : le mot fixe par sa base, et ▢ au bord qui change : (écriture, 0 rien, 1 avant, 2 après, 3 les deux). Ce que les deux bords
    ont en commun reste écrit (بِٱلْيَوْم / ٱلْيَوْم : ▢ٱلْيَوْم)."""
    a, b = cx.coupe.get(x.ref), cx.coupe.get(y.ref)
    if x.forme == y.forme or not a or not b or x.base != y.base:
        return x.forme, 0
    fa, fb = (P.terminaison(m.forme, c[1], m.racine or None) for m, c in ((x, a), (y, b)))      # M-148
    base = x.base if fa != fb else P.base_ecrite(x.forme, a[1], x.racine or None)
    av, ap = a[0] != b[0], a[2] != b[2] or fa != fb
    if not (av or ap):
        return x.forme, 0                               # l'écriture seule (شَىْء / شَيْـٔا)
    k = 0
    while k < min(len(a[0]), len(b[0])) and a[0][-1 - k] == b[0][-1 - k]:
        k += 1
    if T_ALLADHI.match(x.base) or (x.racine == "أله" and x.base[:1] == "\u0671"):     # لِلَّه / ٱللَّه, لِلَّذِين / ٱلَّذِين : le ٱ n'est pas écrit après لِ
        noyau, k = base, 0
    elif not ap or k:                                   # la fin (أُولَٰئِك) ou le début (بِـَٔايَٰت) est écrit : la hamza y garde sa chaise
        noyau = base if fa != fb else a[1] if k else next((c for c in (a[1], b[1]) if c[:1] not in "\u0640ئؤ"), base)
    else:
        noyau = base
    mot = "".join(a[0][len(a[0]) - k:]) + noyau
    lettres = re.sub("[^\u0621-\u063a\u0641-\u064a\u0671]", "", mot)
    fin = ("" if not lettres or lettres[-1] in NE_LIE_PAS else "\u0640") + "▢" if ap else "".join(a[2])
    return ("▢" if av else "") + mot + fin, av + 2 * ap


OUVRANTS = {"مَن", "إِن", "مَا", "إِذَا", "لَمَّا", "أَمَّا"}      # les bases après lesquelles un ف est regardé (règle écrite avant le calcul, M-134)
FA = "فَ\u0640▢"


def fa_du_moule(A, B, eq: list, cx: Contexte) -> tuple:
    """M-135 : ((éléments de l'équation avant le ف, place dans A, place dans B, l'ouvrant), …) : dans un même vide de l'équation, le premier
    mot de chaque texte qui porte un ف collé, quand un ouvrant est déjà passé."""
    def premier(W, a, b):
        return next((k for k in range(a, b) if any(x[:1] == "ف" for x in cx.avant.get(W[k].ref, ()))), None)
    out, ouvrant = [], ""
    for n, (i, j) in enumerate(zip([-1] + [e[0] for e in eq], [-1] + [e[1] for e in eq])):
        if n and A[i].base in OUVRANTS and A[i].sorte != "racine":
            ouvrant = A[i].base
        fin = eq[n][:2] if n < len(eq) else (len(A), len(B))
        k, l = premier(A, i + 1, fin[0]), premier(B, j + 1, fin[1])
        if ouvrant and k is not None and l is not None:
            out.append((n, k, l, ouvrant))
    return tuple(out)


def avec_fa(cle: tuple, fa: tuple) -> tuple:
    """L'équation avec les ف du moule, à leur place : مَن … ٱللَّه devient مَن … فَـ▢ … ٱللَّه."""
    places, out, n = {x[0] for x in fa}, [], 0
    for c in cle:
        out += [("…", ""), (FA, ""), ("…", "")] if not c[1] and n in places else [c]
        n += bool(c[1])
    return tuple(out) + ((("…", ""), (FA, "")) if n in places else ())


def cote(p: Paire) -> str:
    """Le côté des petits vides de la paire, tous ses mots ensemble."""
    c = {k for _, k in p.petits}
    return PETIT[(1 if c & {1, 3} else 0) + (2 if c & {2, 3} else 0)]


def ecrire_moule(p: Paire, noms: dict) -> str:
    """L'équation de la paire avec ses petits vides."""
    q = iter(p.petits)
    out = []
    for c in p.cle:
        if not c[1]:
            out.append(c[0])
        else:
            t, k = next(q)
            out.append(t if k else nom((c,), noms))
    return " ".join(out) or "rien"


def formule_de(p: Paire, T: dict, formules: set) -> str:
    """M-135 : la formule que tient la paire : la plus longue suite de mots identiques et voisins de l'équation qui est une formule de M-48."""
    A, B = T[p.a][0], T[p.b][0]
    memes, best = {(i, j) for i, j, _ in p.eq if A[i].forme == B[j].forme}, ()
    for i, j in memes:
        k = 1
        while (i + k, j + k) in memes:
            k += 1
        for m in range(k, 1, -1):
            g = tuple(x.forme for x in A[i:i + m])
            if g in formules:
                best = max(best, g, key=len)
                break
    return " ".join(best)


def densite(A, eq: list) -> float:
    """Entre le premier et le dernier mot plein : la part du passage que l'équation tient (le texte le moins dense)."""
    k = [n for n, x in enumerate(eq) if x[2] >= P_BASE]
    if len(k) < 2:
        return 1.0
    e = eq[k[0]:k[-1] + 1]
    return min(len(e) / (e[-1][z] - e[0][z] + 1) for z in (0, 1))


def moule_de(cle: tuple, ps: list[Paire]) -> tuple:
    """Le moule d'une équation et de ses paires : une lettre n'y est fixe que si tous ses textes l'ont."""
    cotes = [c for p in ps for c in p.colle]
    commun = tuple(cotes[0]) if cotes else ()
    for c in cotes[1:]:
        k = 0
        while k < min(len(commun), len(c)) and commun[-1 - k] == c[-1 - k]:
            k += 1
        commun = commun[len(commun) - k:]
    return moule_seul(cle, FX.lettres(commun))


def ecrire_cle(A, B, eq, cx: Contexte) -> tuple:
    """L'équation, en clés : (nom, sorte) et « … » entre deux blocs."""
    out = []
    for k, b in enumerate(blocs(A, B, eq)):
        if k:
            out.append(("…", ""))
        for i, _, w in b:
            m = A[i]
            out.append((m.racine, "racine") if w == P_RACINE else (m.base, "mot", m.racine) if w >= P_BASE
                       else ("".join(lettres_de_sens(m, cx)) + m.base, m.sorte))
    return tuple(out)


def ranger(gr: dict, T: dict, cx: Contexte, par: dict) -> tuple[list[Paire], dict]:
    """Toutes les paires éparses, rangées ; et le nom écrit de chaque élément (sa forme la plus fréquente)."""
    out, noms = [], collections.defaultdict(collections.Counter)
    for k, G in gr.items():
        for id_, a, b, *_ in G.paires:
            A, B, x, y = T[a][0], T[b][0], G.textes[a], G.textes[b]
            eq = equation(A, B, cx)
            p = Paire(id_, a, b, eq, sorte_de(A, B, eq, len(k) >= 2 and x.serre and y.serre, cx), x.ordre == y.ordre,
                      ecrire_cle(A, B, eq, cx), typer(A, B, eq, cx))
            p.petits = tuple(petit_vide(A[i], B[j], cx) if w != P_RACINE else ("", 0) for i, j, w in eq)
            p.fa = fa_du_moule(A, B, eq, cx)
            p.colle = next(((cx.avant.get(A[i].ref, ()), cx.avant.get(B[j].ref, ())) for i, j, w in eq if w >= P_BASE), ())
            p.eloignee = p.sorte == DEUX and densite(A, eq) < par["densite_min"]
            p.genre = genre_de(A, B, eq) if p.sorte in (MOULE, RACINE) else ""
            if p.genre == G_COLLE and len(moule_seul(p.cle)) <= 2:
                p.genre = G_RACINE
            if p.genre == G_SEPARE and p.fa:
                p.genre = G_MOULE
            p.cle = avec_fa(p.cle, p.fa)
            if p.sorte == INVERSE:
                com = communs(A, B, cx)
                p.croises = tuple(sorted(com))
                for W in (A, B):
                    for m in W:
                        if mot_plein(m, cx) and nom_plein(m) in com:
                            noms[nom_plein(m), "commun"][m.forme] += 1
            out.append(p)
            for (i, j, _), c in zip(eq, (c for c in p.cle if c[1])):
                noms[c].update((A[i].forme, B[j].forme))
    return out, noms


def nom(cle: tuple, noms: dict) -> str:
    return " ".join(c[0] if not c[1] else f"[{c[0]}]" if c[1] == "racine" else noms[c].most_common(1)[0][0] for c in cle) or "rien"


def nom_inverse(p: Paire, noms: dict) -> str:
    return " ⇄ ".join(noms[r, "commun"].most_common(1)[0][0] for r in p.croises)


def signature(cle: tuple) -> str:
    """L'équation comme clé stable, pour garder le jugement de l'auteur d'un calcul à l'autre."""
    return " ".join(":".join(c) if c[1] else c[0] for c in cle)


def reponses() -> dict:
    f = SORTIES / "tables" / f"{REPONSES}_reponses.json"
    return {k: v.get("v", "") for k, v in json.loads(f.read_text(encoding="utf-8")).items() if v} if f.exists() else {}


def deux_mots_dans_l_ordre(A, B, cx: Contexte) -> bool:
    """Relu sans l'équation : deux mots pleins différents, chacun dans les deux textes, le premier avant le second des deux côtés."""
    a, b = ([(k, identite(m)) for k, m in enumerate(W) if mot_plein(m, cx)] for W in (A, B))
    dans_b = {(x, y) for k, x in b for q, y in b if k < q and x != y}
    return any(k < q and x != y and (x, y) in dans_b for k, x in a for q, y in a)


def controler(ps: list[Paire], gr: dict, T: dict, cx: Contexte) -> None:
    ids = [q[0] for G in gr.values() for q in G.paires]
    if sorted(p.id for p in ps) != sorted(ids):
        raise ValueError("epars_problemes : une paire manque ou est rangée deux fois")
    for p in ps:
        deux = deux_mots_dans_l_ordre(T[p.a][0], T[p.b][0], cx)
        if deux != (p.sorte == DEUX) and not (deux and p.sorte == BLOC):
            raise ValueError(f"epars_problemes : {p.id}, « {p.sorte} », mais deux mots pleins dans le même ordre : {deux}")
        for (i, j, _), (k, l, _) in zip(p.eq, p.eq[1:]):
            if not (i < k and j < l):
                raise ValueError(f"epars_problemes : {p.id}, l'équation n'est pas dans le même ordre des deux côtés")


def resume(ps: list[Paire], juges: dict) -> dict:
    c, J = collections.Counter(p.sorte for p in ps), collections.defaultdict(collections.Counter)
    t, e = collections.defaultdict(set), collections.defaultdict(set)
    for p in ps:
        t[p.sorte] |= {p.a, p.b}
        e[p.sorte].add(p.croises if p.sorte == INVERSE else p.cle)
        j = juges.get(frozenset((p.a, p.b)))
        if j:
            J[p.sorte][j] += 1
    return {"paires": len(ps), "sortes": dict(c), "eloignees": sum(p.eloignee for p in ps), "textes": {k: len(v) for k, v in t.items()},
            "equations": {k: len(v) for k, v in e.items()}, "petit_vide": dict(collections.Counter(cote(p) for p in ps)), "jugements": {k: dict(v) for k, v in J.items()}}


def forme_du_moule(p: Paire) -> str:
    """Le vide du moule, dit avec les formes de la typologie des paires (M-58)."""
    milieu, bords = p.type[2]
    if p.sorte == INVERSE:
        return "croisée"
    if bords == BORDS[0]:
        return "chaîne x ▢ y ▢ z" if milieu == MILIEU[2] else "cadre x ▢ y"
    return {BORDS[1]: "fin commune ▢ y", BORDS[2]: "début commun x ▢", BORDS[3]: "milieu ▢ x ▢"}[bords]


def lien_typologie(ps: list[Paire], lignes: list[dict]) -> dict:
    """M-126 : ce que la typologie des paires dit des mêmes paires."""
    ty = {frozenset((x["texte_a"], x["texte_b"])): x for x in lignes}
    c, comp, desaccord = 0, collections.Counter(), collections.Counter()
    for p in ps:
        x = ty[frozenset((p.a, p.b))]
        comp[x["composition"]] += 1
        f = forme_du_moule(p)
        c += f == x["forme"]
        if f != x["forme"]:
            desaccord[x["forme"], f] += 1
    return {"accord": c, "composition": dict(comp.most_common()), "desaccord": [[*k, v] for k, v in desaccord.most_common()]}


def main() -> None:
    import yaml

    from . import pages_moules as PM
    from . import description as DE
    from . import tri_epars as TR
    from . import trois_mots as TM
    sys.stdout.reconfigure(encoding="utf-8")
    par = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))["epars"]
    gr, _, T, _ = ME.calculer()
    cx = Contexte.lire()
    ps, noms = ranger(gr, T, cx, par)
    controler(ps, gr, T, cx)
    s, rep = resume(ps, RV.jugements()), reponses()
    with open(SORTIES / "tables" / "typologie_souple.csv", encoding="utf-8-sig", newline="") as g:
        lignes = list(csv.DictReader(g))
    with open(SORTIES / "tables" / "formules_souple.csv", encoding="utf-8-sig", newline="") as g:
        formules = {tuple(x["formule"].split()) for x in csv.DictReader(g)}
    s["typologie"] = lien_typologie(ps, lignes)
    s["genres"] = dict(collections.Counter(p.genre for p in ps if p.genre))
    tri = TR.trier(ps, T, par, RV.jugements())
    s["tri"] = dict(collections.Counter(tri.values()))
    fo = {p.id: formule_de(p, T, formules) for p in ps if tri[p.id] in TR.FORMULES}
    if not all(fo.values()):
        raise ValueError(f"epars_problemes : petites formules absentes de « Formules » : {[k for k, v in fo.items() if not v]}")
    s["fa"] = {"paires": sum(bool(p.fa) for p in ps), **collections.Counter(tri[p.id] for p in ps if p.fa)}
    forts = liens_forts(ps, ((x["texte_a"], x["texte_b"]) for x in lignes))
    with open(SORTIES / "tables" / "epars_equations.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["id", "sorte", "place", "equation", "ordre_inverse", "fait_de", "tenue", "vide_milieu", "vide_bords", "vide_mot", "moule", "genre", "mot_plein", "moule_sans_mot", "eloignee", "jugement", "tri", "formule",
                    "refs_a", "refs_b", "texte_a", "texte_b"])
        for p in sorted(ps, key=lambda p: p.id):
            r = [" ".join(o[0].ref.rsplit(":", 1)[0] for o in T[t]) for t in (p.a, p.b)]
            w.writerow([p.id, p.sorte, place(p), nom(p.cle, noms), nom_inverse(p, noms), *p.type[:2], *p.type[2], cote(p), ecrire_moule(p, noms), p.genre,
                        *((nom((mot_du_moule(p.cle),), noms), nom(moule_de(p.cle, [p]), noms)) if p.genre else ("", "")), p.eloignee,
                        rep.get(signature(p.cle), "") if p.genre else "", tri[p.id], fo.get(p.id, ""), *r, p.a, p.b])
    (SORTIES / "tables" / "epars_problemes.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    s["forts"], s["tri"] = forts, tri
    for nom_page, fonction in PM.PAGES.items():
        (SORTIES / nom_page).write_text(fonction(ps, noms, T, cx, s), encoding="utf-8")
    PM.ecrire_section_formules(ps, T, cx, fo, SORTIES / "formules_souple.html", TM.section(DE.lire_paires("souple", avec_structures=False)))
    del s["forts"], s["tri"]
    print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()

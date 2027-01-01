"""Revoir la typologie (JOURNAL M-57) : la forme de ce que deux textes partagent.

Une paire est réalignée par le comparateur de la porte ; ses mots identiques alignés forment des blocs communs (les
parties fixes). On décrit : combien de blocs (continu / discontinu), leur taille (mot / جزء), les bords qu'ils tiennent
(début, fin), l'ordre (parallèle / croisé), d'où une forme : cadre « x ▢ y », chaîne, début commun « x ▢ », fin commune
« ▢ y », milieu « ▢ x ▢ », croisée. Et la nature de chaque changement, plus fine. Description seulement.

M-58 (décision de l'auteur) : c'est la typologie. Chaque trou est lu des deux côtés (`lire_trous`) : vide d'un côté, un
mot pour un mot, plusieurs mots ; ses natures en cinq groupes (`NATURES`, `GROUPES_NATURES`).

M-105 (décision de l'auteur) : les natures « un mot pour un mot » sont les six relations de la case base de la typologie
des mots (M-103) : même base ; même base, écrite autrement ; même racine, autre base (تشابه) ; autre racine ; un mot à
racine et un sans racine ; deux mots sans racine (اختلاف). Le détail avant / après : `typologie_mots`.
M-152 : une septième, prise dans « même racine, autre base » : même verbe, autre personne (يَعْلَمُون / تَعْلَمُون). La base n'y change pas de règle.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import pairs as P

TAILLES = ("mot", "جزء de 2", "جزء de 3 +")
CONTINUITE = ("1 bloc", "2 blocs", "3 blocs ou plus")
BORDS = ("les deux bords", "début seulement", "fin seulement", "aucun bord")
TROUS = ("vide d'un côté (ajout ou retrait)", "un mot pour un mot", "inégal ou plusieurs mots de chaque côté")
FORMES = ("cadre x ▢ y", "chaîne x ▢ y ▢ z", "début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢", "croisée",
          "sans partie commune")
NATURES_MOTS = (                                     # M-105 : la case base de la typologie des mots (M-103)
    "même base", "même base, écrite autrement", "même verbe, autre personne", "même racine, autre base",
    "autre racine : deux mots à racine", "autre racine : un mot à racine, un mot sans racine", "deux mots sans racine")
AJOUT = ("ajout ou retrait d'un mot sans racine", "ajout ou retrait d'un mot à racine", "ajout ou retrait de plusieurs mots")
REMPLACEMENT = ("un mot contre plusieurs", "plusieurs mots contre plusieurs")
DEPLACEMENT = ("déplacement d'un mot", "déplacement de plusieurs mots")
NATURES_FINES = NATURES_MOTS + AJOUT + DEPLACEMENT

# M-58 : la typologie
NOMS_TAILLES = {"mot": "mot", "جزء de 2": "جزء court", "جزء de 3 +": "formule"}
COMPOSITIONS = tuple(f"{c} · {t}" for c in ("continue", "discontinue") for t in ("formule", "جزء court", "mot"))
TROU_SORTES = ("vide d'un côté", "un mot pour un mot", "plusieurs mots", "déplacement seulement")
NATURES = NATURES_MOTS + AJOUT + REMPLACEMENT + DEPLACEMENT
TACHABUH, IKHTILAF = NATURES_MOTS[:4], NATURES_MOTS[4:]
GROUPES_NATURES = (("تشابه", TACHABUH), ("اختلاف", IKHTILAF), ("ajout ou retrait", AJOUT),
                   ("remplacement de plusieurs mots", REMPLACEMENT), ("déplacement", DEPLACEMENT))

_COUPE: dict | None = None
_INACCOMPLIS: frozenset | None = None
PERSONNES = frozenset("يتنأ")                         # les lettres du début de l'inaccompli
HAMZA_MADD = re.compile("^ء\u064eا")


def _coupe() -> dict:
    """Les trois cases de chaque mot (M-99), lues une fois."""
    global _COUPE
    if _COUPE is None:
        from . import composition as CO
        _COUPE = CO.unites_coupees()
    return _COUPE


def _inaccomplis() -> frozenset:
    """Les places des verbes à l'inaccompli (IMPF dans l'annotation), lues une fois."""
    global _INACCOMPLIS
    if _INACCOMPLIS is None:
        from . import corpus as C
        u = C.load()
        _INACCOMPLIS = frozenset(r for r, f in zip(u["ref"], u["ann_feats"].fillna("")) if "IMPF" in f.split("|"))
    return _INACCOMPLIS


def meme_verbe(a: P.El, b: P.El) -> bool:
    """M-152 : deux inaccomplis de même racine, dont les bases ne diffèrent que par la lettre du début (يَعْلَم / تَعْلَم / نَعْلَم / أَعْلَم).
    Les signes comptent : يَعْلَم / تُعَلِّم ne sont pas le même verbe."""
    if not a.root or a.root != b.root or not (a.ref and b.ref):
        return False
    x, y = (HAMZA_MADD.sub("أَأْ", e.base) for e in (a, b))               # ءَاتِى = أَ + أْتِى : la personne y est fondue dans la hamza
    return x[:1] != y[:1] and x[1:] == y[1:] and {x[:1], y[:1]} <= PERSONNES and {a.ref, b.ref} <= _inaccomplis()


def nature_mots(a: P.El, b: P.El) -> str:
    """M-105 : la relation de deux mots face à face, case base (M-103)."""
    if P.meme_base(a, b):
        from . import text as T
        ca, cb = (_coupe().get(a.ref), _coupe().get(b.ref)) if a.ref and b.ref else (None, None)
        if ca and cb and T.skeleton(ca["base"]) != T.skeleton(cb["base"]) and not (P.fin(a) or P.fin(b)):
            return NATURES_MOTS[1]
        return NATURES_MOTS[0]
    if a.root and a.root == b.root:
        return NATURES_MOTS[2] if meme_verbe(a, b) else NATURES_MOTS[3]
    ra, rb = a.kind == "root", b.kind == "root"
    return NATURES_MOTS[4] if ra and rb else NATURES_MOTS[5] if ra or rb else NATURES_MOTS[6]


@dataclass
class Trou:
    a: tuple[int, int]          # [début, fin) dans A
    b: tuple[int, int]
    sorte: str
    natures: list[str]
    couples: list[tuple[int, int, str]] = field(default_factory=list)   # M-61 : (place dans A, place dans B, nature)


BANDES = ("moins de 30 %", "30-39 %", "40-49 %", "50-59 %", "60-69 %", "70 % et plus")


def bande(q: float) -> str:
    return BANDES[0] if q < .3 else BANDES[1] if q < .4 else BANDES[2] if q < .5 else BANDES[3] if q < .6 else \
        BANDES[4] if q < .7 else BANDES[5]


def taille(n: int) -> str:
    return "mot" if n == 1 else "جزء de 2" if n == 2 else "جزء de 3 +"


@dataclass
class Forme:
    la: int
    lb: int
    blocs: list[tuple[int, int, int]]          # (i dans A, j dans B, longueur), dans l'ordre de A
    ancres: int                                # blocs qui portent au moins un mot non surveillé
    parallele: bool
    debut: bool
    fin: bool
    trous: int                                 # trous intérieurs (entre deux blocs)
    inclusion: bool                            # tout le texte court est dans les blocs communs
    identiques: int
    natures: list[str] = field(default_factory=list)
    identiques_tous: int = 0                   # tous les mots identiques alignés, petits mots isolés compris
    trous_lus: list[Trou] = field(default_factory=list)

    @property
    def sorte_trous(self) -> str:
        """M-58 : les sortes de trous de la paire (« — » si croisée)."""
        s = {t.sorte for t in self.trous_lus}
        return " + ".join(x for x in TROU_SORTES if x in s) or "—"

    @property
    def natures_lues(self) -> list[str]:
        """M-58 : les natures, trou par trou (pour une paire croisée : celles des opérations du comparateur)."""
        if self.forme == "croisée":
            return list(self.natures)
        return [n for t in self.trous_lus for n in t.natures]

    @property
    def composition(self) -> str:
        if not self.blocs:
            return "—"
        return f"{'continue' if len(self.blocs) == 1 else 'discontinue'} · {NOMS_TAILLES[self.plus_long]}"

    @property
    def xy(self) -> str:
        """Pour un cadre ou une chaîne : x (le premier bloc) et y (le dernier), mot ou جزء."""
        if self.forme not in ("cadre x ▢ y", "chaîne x ▢ y ▢ z"):
            return ""
        t = lambda n: "mot" if n == 1 else "جزء"  # noqa: E731
        return f"{t(self.blocs[0][2])} … {t(self.blocs[-1][2])}"

    @property
    def type(self) -> str:
        """M-58 : le type de la paire, forme · continue ou discontinue · plus long bloc."""
        return self.forme if not self.blocs else f"{self.forme} · {self.composition}"

    @property
    def remplissages(self) -> list[tuple[int, int]]:
        """Pour chaque trou, dans l'ordre : (mots de A, mots de B). Vide si l'ordre est croisé."""
        if not self.parallele or not self.blocs:
            return [] if self.blocs else [(self.la, self.lb)]
        out, pa, pb = [], 0, 0
        for i, j, n in self.blocs:
            if i > pa or j > pb:
                out.append((i - pa, j - pb))
            pa, pb = i + n, j + n
        if pa < self.la or pb < self.lb:
            out.append((self.la - pa, self.lb - pb))
        return out

    @property
    def sortes_trous(self) -> str:
        s = {TROUS[0] if 0 in t else TROUS[1] if t == (1, 1) else TROUS[2] for t in self.remplissages}
        return " + ".join(x for x in TROUS if x in s) or "—"

    @property
    def continuite(self) -> str:
        n = len(self.blocs)
        return "1 bloc" if n <= 1 else "2 blocs" if n == 2 else "3 blocs ou plus"

    @property
    def plus_long(self) -> str:
        return taille(max((n for _, _, n in self.blocs), default=0) or 1)

    @property
    def bords(self) -> str:
        return ("les deux bords" if self.debut and self.fin else "début seulement" if self.debut else
                "fin seulement" if self.fin else "aucun bord")

    @property
    def forme(self) -> str:
        if not self.blocs:
            return "sans partie commune"
        if not self.parallele:
            return "croisée"
        if self.debut and self.fin:
            return "cadre x ▢ y" if self.trous <= 1 else "chaîne x ▢ y ▢ z"
        return "début commun x ▢" if self.debut else "fin commune ▢ y" if self.fin else "milieu ▢ x ▢"

    @property
    def quantite(self) -> float:
        return (self.identiques_tous or self.identiques) / max(self.la, self.lb)

    @property
    def signature(self) -> str:
        """Une écriture courte de la forme, dans l'ordre de lecture : m = mot, J = جزء, ▢ = trou."""
        if not self.blocs:
            return "▢"
        if not self.parallele:
            return "croisée"
        s, prev = [], None
        if not self.debut:
            s.append("▢")
        for i, j, n in self.blocs:
            if prev is not None:
                s.append("▢")
            s.append("m" if n == 1 else "J")
            prev = (i, j, n)
        if not self.fin:
            s.append("▢")
        return " ".join(s)


def meme_racine(A: list[P.El], B: list[P.El], i: int, j: int, c: int) -> bool:
    """M-83 : un couple aligné de même racine (codes 1, 2, 3 du comparateur), les deux mots ayant une racine."""
    return c in (1, 2, 3) and A[i].root is not None and A[i].root == B[j].root


def _blocs(res: P.PairResult, garder=None) -> list[tuple[int, int, int]]:
    """Les blocs de mots alignés identiques ; avec `garder(i, j, c)` (M-83), d'autres couples alignés comptent aussi."""
    out: list[list[int]] = []
    for i in sorted(res.matches):
        j, c = res.matches[i]
        if c != 0 and not (garder and garder(i, j, c)):
            continue
        if out and out[-1][0] + out[-1][2] == i and out[-1][1] + out[-1][2] == j:
            out[-1][2] += 1
        else:
            out.append([i, j, 1])
    return [tuple(b) for b in out]


def nature_o2(A: list[P.El], B: list[P.El], o: P.Op) -> str:
    """La nature d'un remplacement du comparateur (un mot pour un mot) : M-105."""
    return nature_mots(A[o.a[0]], B[o.b[0]])


def natures(A: list[P.El], B: list[P.El], res: P.PairResult) -> list[str]:
    out = []
    for o in res.ops:
        if o.kind == "O2":
            out.append(nature_o2(A, B, o))
        elif o.kind == "O1":
            pos, X = (o.a, A) if o.a else (o.b, B)
            if len(pos) > 1:
                out.append(AJOUT[2])
            else:
                out.append(AJOUT[1] if X[pos[0]].kind == "root" else AJOUT[0])
        elif o.kind == "O3":
            out.append(DEPLACEMENT[0] if len(o.a) == 1 else DEPLACEMENT[1])
    return out


def _nature_couple(a: P.El, b: P.El, c: int) -> str:
    return nature_mots(a, b)


def _suites(xs: list[int]) -> list[list[int]]:
    out: list[list[int]] = []
    for x in sorted(xs):
        if out and out[-1][-1] + 1 == x:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def lire_trous(A: list[P.El], B: list[P.El], res: P.PairResult, f: Forme) -> list[Trou]:
    """M-58 : chaque trou lu des deux côtés. Un mot identique au mot d'en face dans le même trou ne compte pas ; un mot de
    même base ou de même racine que celui d'en face est un couple (تشابه) ; un mot dont le partenaire est hors du trou est
    déplacé ; les autres sont des mots différents."""
    if f.blocs and not f.parallele:
        return []
    bornes, pa, pb = [], 0, 0
    for i, j, n in f.blocs:
        if i > pa or j > pb:
            bornes.append(((pa, i), (pb, j)))
        pa, pb = i + n, j + n
    if pa < f.la or pb < f.lb:
        bornes.append(((pa, f.la), (pb, f.lb)))
    inv = {j: i for i, (j, _) in res.matches.items()}
    out = []
    for (a0, a1), (b0, b1) in bornes:
        nat, couples, deplaces, cp = [], 0, [], []
        for i in range(a0, a1):
            if i not in res.matches:
                continue
            j, c = res.matches[i]
            if b0 <= j < b1:
                if c:
                    nat.append(_nature_couple(A[i], B[j], c))
                    cp.append((i, j, nat[-1]))
                    couples += 1
            else:
                deplaces.append(i)
        libres_a = [i for i in range(a0, a1) if i not in res.matches]
        libres_b = [j for j in range(b0, b1) if j not in inv]
        deplaces_b = [j for j in range(b0, b1) if j in inv and not a0 <= inv[j] < a1]
        ra, rb = len(libres_a), len(libres_b)
        if ra and rb:
            if ra == 1 and rb == 1:
                nat.append(nature_mots(A[libres_a[0]], B[libres_b[0]]))
                cp.append((libres_a[0], libres_b[0], nat[-1]))
            else:
                nat.append(REMPLACEMENT[0] if min(ra, rb) == 1 else REMPLACEMENT[1])
        elif ra or rb:
            libres, X = (libres_a, A) if ra else (libres_b, B)
            nat.append(AJOUT[2] if len(libres) > 1 else AJOUT[1] if X[libres[0]].kind == "root" else AJOUT[0])
        for suite in _suites(deplaces):
            nat.append(DEPLACEMENT[0] if len(suite) == 1 else DEPLACEMENT[1])
        da, db = ra + couples, rb + couples
        if da == 0 and db == 0:
            if not (deplaces or deplaces_b):
                continue
            sorte = TROU_SORTES[3]
        elif da == 0 or db == 0:
            sorte = TROU_SORTES[0]
        elif da == 1 and db == 1:
            sorte = TROU_SORTES[1]
        else:
            sorte = TROU_SORTES[2]
        out.append(Trou((a0, a1), (b0, b1), sorte, nat, sorted(cp)))
    return out


def forme(A: list[P.El], B: list[P.El], Q: set[str], res: P.PairResult | None = None,
          sans_isoles: bool = False, racines: bool | set = False, regle: str = "surveilles") -> Forme:
    """`sans_isoles` (variante, M-57) : un bloc d'un seul mot surveillé (و, ٱللَّه…) ne compte comme partie fixe que s'il
    tient un bord (il ouvre les deux textes, ou les ferme) ; ailleurs, il est le plus souvent un appariement de hasard
    qui fait des discontinuités et des croisements factices (constat de M-39).
    `racines` (M-83, seconde lecture) : un couple aligné de même racine compte comme une place de la forme ; seul, il
    compte comme un mot à racine. Avec un ensemble de couples (i, j), seuls ceux-là (les couples d'un même trou). `regle` (M-84) : « surveilles » (un petit mot est un mot surveillé, Q) ou
    « sans_racine » (un petit mot est un mot sans racine dans l'annotation) ; « structure » (M-87, règle (c)) : aucun mot
    seul ne compte au milieu, quel qu'il soit."""
    res = res or P.aligner(A, B)
    if isinstance(racines, (set, frozenset)):            # M-83 : seulement ces couples (ceux d'un même trou)
        garder = lambda i, j, c: (i, j) in racines and meme_racine(A, B, i, j, c)  # noqa: E731
    else:
        garder = (lambda i, j, c: meme_racine(A, B, i, j, c)) if racines else None
    bl = _blocs(res, garder)
    la, lb = len(A), len(B)
    petit = (lambda k: A[k].root is None) if regle == "sans_racine" else (lambda k: A[k].form in Q)
    seul_retire = (lambda k: True) if regle == "structure" else petit   # M-87 : (c), aucun mot seul au milieu
    if sans_isoles:
        bl = [b for b in bl if not (b[2] == 1 and res.matches[b[0]][1] == 0 and seul_retire(b[0]))
              or (b[0] == 0 and b[1] == 0) or (b[0] + 1 == la and b[1] + 1 == lb)]
    par = all(b1[1] > b0[1] for b0, b1 in zip(bl, bl[1:]))
    debut = any(i == 0 and j == 0 for i, j, _ in bl)
    fin = any(i + n == la and j + n == lb for i, j, n in bl)
    trous = sum(1 for b0, b1 in zip(bl, bl[1:]) if par)
    ident = sum(n for _, _, n in bl)
    anc = sum(1 for i, _, n in bl if any(not petit(k) for k in range(i, i + n)))
    tous = sum(1 for _, c in res.matches.values() if c == 0)
    f = Forme(la, lb, bl, anc, par, debut, fin, trous, par and ident == min(la, lb), ident, natures(A, B, res), tous)
    f.trous_lus = lire_trous(A, B, res, f)
    return f

"""Revoir la typologie (JOURNAL M-57) : la forme de ce que deux textes partagent.

Une paire est réalignée par le comparateur de la porte ; ses mots identiques alignés forment des blocs communs (les
parties fixes). On décrit : combien de blocs (continu / discontinu), leur taille (mot / جزء), les bords qu'ils tiennent
(début, fin), l'ordre (parallèle / croisé), d'où une forme : cadre « x ▢ y », chaîne, début commun « x ▢ », fin commune
« ▢ y », milieu « ▢ x ▢ », croisée. Et la nature de chaque changement, plus fine. Description seulement.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import pairs as P

TAILLES = ("mot", "جزء de 2", "جزء de 3 +")
CONTINUITE = ("1 bloc", "2 blocs", "3 blocs ou plus")
BORDS = ("les deux bords", "début seulement", "fin seulement", "aucun bord")
TROUS = ("vide d'un côté (ajout ou retrait)", "un mot pour un mot", "inégal ou plusieurs mots de chaque côté")
FORMES = ("cadre x ▢ y", "chaîne x ▢ y ▢ z", "début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢", "croisée",
          "sans mot identique")
NATURES_FINES = (
    "même base : une lettre en plus", "même base : un pronom en plus", "même base : un autre pronom",
    "même racine : une autre صيغة",
    "autre racine : deux mots à racine", "autre racine : un mot à racine, un mot sans racine",
    "deux mots sans racine", "ajout ou retrait d'un mot sans racine", "ajout ou retrait d'un mot à racine",
    "ajout ou retrait de plusieurs mots", "déplacement d'un mot", "déplacement de plusieurs mots")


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
            return "sans mot identique"
        if not self.parallele:
            return "croisée"
        if self.debut and self.fin:
            return "cadre x ▢ y" if self.trous <= 1 else "chaîne x ▢ y ▢ z"
        return "début commun x ▢" if self.debut else "fin commune ▢ y" if self.fin else "milieu ▢ x ▢"

    @property
    def quantite(self) -> float:
        return self.identiques / max(self.la, self.lb)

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


def _blocs(res: P.PairResult) -> list[tuple[int, int, int]]:
    out: list[list[int]] = []
    for i in sorted(res.matches):
        j, c = res.matches[i]
        if c != 0:
            continue
        if out and out[-1][0] + out[-1][2] == i and out[-1][1] + out[-1][2] == j:
            out[-1][2] += 1
        else:
            out.append([i, j, 1])
    return [tuple(b) for b in out]


def natures(A: list[P.El], B: list[P.El], res: P.PairResult) -> list[str]:
    out = []
    for o in res.ops:
        if o.kind == "O2":
            if o.code == 1:          # même base ; un pronom d'un seul côté, sinon une lettre (E1)
                pa, pb = A[o.a[0]].has_pron, B[o.b[0]].has_pron
                out.append(NATURES_FINES[1] if pa != pb else NATURES_FINES[0])
            elif o.code == 2:
                out.append(NATURES_FINES[2])
            elif o.code == 3:
                out.append(NATURES_FINES[3])
            else:
                ra, rb = A[o.a[0]].kind == "root", B[o.b[0]].kind == "root"
                out.append(NATURES_FINES[4] if ra and rb else NATURES_FINES[5] if ra or rb else NATURES_FINES[6])
        elif o.kind == "O1":
            pos, X = (o.a, A) if o.a else (o.b, B)
            if len(pos) > 1:
                out.append(NATURES_FINES[9])
            else:
                out.append(NATURES_FINES[8] if X[pos[0]].kind == "root" else NATURES_FINES[7])
        elif o.kind == "O3":
            out.append(NATURES_FINES[10] if len(o.a) == 1 else NATURES_FINES[11])
    return out


def forme(A: list[P.El], B: list[P.El], Q: set[str], res: P.PairResult | None = None,
          sans_isoles: bool = False) -> Forme:
    """`sans_isoles` (variante, M-57) : un bloc d'un seul mot surveillé (و, ٱللَّه…) ne compte comme partie fixe que s'il
    tient un bord (il ouvre les deux textes, ou les ferme) ; ailleurs, il est le plus souvent un appariement de hasard
    qui fait des discontinuités et des croisements factices (constat de M-39)."""
    res = res or P.compare(A, B)
    bl = _blocs(res)
    la, lb = len(A), len(B)
    if sans_isoles:
        bl = [b for b in bl if not (b[2] == 1 and A[b[0]].form in Q)
              or (b[0] == 0 and b[1] == 0) or (b[0] + 1 == la and b[1] + 1 == lb)]
    par = all(b1[1] > b0[1] for b0, b1 in zip(bl, bl[1:]))
    debut = any(i == 0 and j == 0 for i, j, _ in bl)
    fin = any(i + n == la and j + n == lb for i, j, n in bl)
    trous = sum(1 for b0, b1 in zip(bl, bl[1:]) if par)
    ident = sum(n for _, _, n in bl)
    anc = sum(1 for i, _, n in bl if any(A[k].form not in Q for k in range(i, i + n)))
    return Forme(la, lb, bl, anc, par, debut, fin, trous, par and ident == min(la, lb), ident, natures(A, B, res))

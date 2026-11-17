"""Lot 2 bis : le réseau de variations (JOURNAL M-08, M-10, M-18).

- **Flèche** : une paire de la vue « variation » qui n'a qu'une zone de changement, lue dans les deux sens
  (du texte t vers le texte u). Le changement peut toucher un mot ou un bloc (ajout, retrait, remplacement).
- **Axe** : la place du changement dans le texte de départ, repérée par ses deux voisins (début ^, fin $) ; un
  voisin qui bouge lui-même (touché par une autre flèche qui part du même texte) ne sert pas de repère : *.
- **Carré** : deux flèches qui partent du même texte sur deux axes différents. Le quatrième coin (les deux
  changements ensemble) est cherché dans tout le Coran : comme texte de segment, ou comme suite dans un verset
  (hors des occurrences des trois textes de départ). Trouvé : carré **fermé** ; sinon **ouvert**. Un coin
  manquant n'est jamais écrit comme une phrase : il est décrit par ses deux changements et leurs références.
Les groupes sont les parties du réseau reliées de proche en proche ; les noyaux ne servent qu'à l'affichage.
Aucun test statistique ici : les carrés seront comparés au hasard à l'échelle d'un cadre (lot 3).
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

from . import pairs as P
from . import portes as PO
from .recensement import Recensement


# ---------------------------------------------------------------- changements

def _b2a(res: P.PairResult) -> dict[int, int]:
    return PO._b2a(res)


def _edit(op: P.Op, B: list[str], b2a: dict[int, int]):
    """Une opération exprimée sur les positions du texte de départ : (remplacements, retraits, ajouts)."""
    rep, dele, ins = {}, set(), collections.defaultdict(list)
    if op.kind == "O2":
        rep[op.a[0]] = B[op.b[0]]
    elif op.kind == "O1" and op.a:
        dele |= set(op.a)
    elif op.kind == "O1":
        prev = [j for j in b2a if j < op.b[0]]
        ins[b2a[max(prev)] if prev else -1] += [B[j] for j in op.b]
    else:
        return None
    return rep, dele, ins


def appliquer(A: list[str], edits) -> list[str] | None:
    rep, dele, ins = {}, set(), collections.defaultdict(list)
    for e in edits:
        if e is None:
            return None
        r_, d_, i_ = e
        if set(r_) & (set(rep) | dele) or d_ & (set(rep) | dele):
            return None                       # deux changements sur la même case
        rep.update(r_)
        dele |= d_
        for k, v in i_.items():
            if ins[k]:
                return None                   # deux ajouts au même endroit : ordre indécidable
            ins[k] = list(v)
    out = list(ins.get(-1, []))
    for i, f in enumerate(A):
        if i not in dele:
            out.append(rep.get(i, f))
        out += ins.get(i, [])
    return out


class Existence:
    """Un texte existe-t-il dans le Coran ? Comme texte de segment exact, ou comme suite contiguë dans un verset,
    ailleurs que dans une occurrence des textes dont on part."""

    def __init__(self, seg_textes: list[list[str]], versets: list[list[str]]):
        self.seg = {tuple(t) for t in seg_textes}
        self.versets = versets
        self.idx = collections.defaultdict(set)
        for v, fs in enumerate(versets):
            for f in set(fs):
                self.idx[f].add(v)

    @staticmethod
    def _occ(fs, s):
        n = len(s)
        return [i for i in range(len(fs) - n + 1) if fs[i:i + n] == s]

    def __call__(self, coin: list[str], exclure: list[list[str]]) -> str:
        if tuple(coin) in self.seg:
            return "segment"
        cand = set.intersection(*(self.idx.get(f, set()) for f in set(coin))) if coin else set()
        for v in sorted(cand):
            fs = self.versets[v]
            spans = [(i, i + len(x)) for x in exclure for i in self._occ(fs, x)]
            for i in self._occ(fs, coin):
                if not any(a <= i and i + len(coin) <= b for a, b in spans):
                    return "verset"
        return ""


@dataclass
class Fleche:
    t: int                       # texte de départ
    u: int                       # texte d'arrivée
    edits: list
    iv: tuple[int, int]          # place du changement dans t (coordonnées doublées)
    de: str                      # mots de t touchés (Ø si ajout)
    vers: str                    # mots de u qui les remplacent (Ø si retrait)
    axe: tuple[str, str] = ("", "")


def fleche(E, F, t: int, u: int) -> Fleche | None:
    res = P.compare(E[t], E[u], None)
    z = PO.zones(res)
    if len(z) != 1 or any(o.kind not in ("O1", "O2") for o in res.ops):
        return None
    m = _b2a(res)
    eds = [_edit(o, F[u], m) for o in res.ops]
    if any(e is None for e in eds):
        return None
    ivs = [PO._intervalle(o, m) for o in res.ops]
    de = " ".join(F[t][i] for i in sorted({i for o in res.ops for i in o.a})) or "Ø"
    vers = " ".join(F[u][j] for j in sorted({j for o in res.ops for j in o.b})) or "Ø"
    return Fleche(t, u, eds, (min(a for a, _ in ivs), max(b for _, b in ivs)), de, vers)


def _cases(iv: tuple[int, int]) -> set[int]:
    return set(range((iv[0] + 1) // 2, iv[1] // 2 + 1))


def _axe(f: Fleche, F, bouge: set[int]) -> tuple[str, str]:
    lo, hi = f.iv
    g = (lo - 1) // 2 if lo % 2 == 0 else lo // 2
    d = hi // 2 + 1
    n = len(F[f.t])
    fg = "^" if g < 0 else ("*" if g in bouge else F[f.t][g])
    fd = "$" if d >= n else ("*" if d in bouge else F[f.t][d])
    return fg, fd


@dataclass
class Carre:
    t: int
    x: Fleche
    y: Fleche
    coin: list[str]
    trouve: str                  # "segment", "verset" ou "" (ouvert)
    groupe: int

    @property
    def ferme(self) -> bool:
        return bool(self.trouve)


@dataclass
class Reseau:
    groupes: list[list[int]]
    fleches: list[Fleche]
    carres: list[Carre] = field(default_factory=list)


def construire(r: Recensement, vue_variation: list[PO.Fiche], groupes: list[list[int]],
               versets: list[list[str]]) -> Reseau:
    E = [t.seg.els for t in r.textes]
    F = [t.forms for t in r.textes]
    groupe_de = {k: gi for gi, g in enumerate(groupes, 1) for k in g}
    sortantes: dict[int, list[Fleche]] = collections.defaultdict(list)
    for fi in vue_variation:
        if fi.zones != 1:
            continue
        for t, u in ((fi.a, fi.b), (fi.b, fi.a)):
            f = fleche(E, F, t, u)
            if f:
                sortantes[t].append(f)
    for t, fl in sortantes.items():
        touchees = set().union(*(_cases(f.iv) for f in fl))
        for f in fl:
            f.axe = _axe(f, F, touchees - _cases(f.iv))
    ex = Existence(F, versets)
    carres, vus = [], set()
    for t in sorted(sortantes):
        fl = sortantes[t]
        for i in range(len(fl)):
            for j in range(i + 1, len(fl)):
                x, y = fl[i], fl[j]
                if x.axe == y.axe or _cases(x.iv) & _cases(y.iv):
                    continue
                w = appliquer(F[t], x.edits + y.edits)
                if w is None:
                    continue
                cle = frozenset((t, x.u, y.u, " ".join(w)))
                if cle in vus:
                    continue
                vus.add(cle)
                carres.append(Carre(t, x, y, w, ex(w, [F[t], F[x.u], F[y.u]]), groupe_de.get(t, 0)))
    return Reseau(groupes, [f for fl in sortantes.values() for f in fl], carres)


def resume(rs: Reseau) -> dict:
    c = collections.Counter(x.trouve or "ouvert" for x in rs.carres)
    par_groupe = collections.Counter(x.groupe for x in rs.carres)
    return {"fleches": len(rs.fleches), "axes": len({(f.t, f.axe) for f in rs.fleches}),
            "carres": len(rs.carres), "fermes_segment": c["segment"], "fermes_verset": c["verset"],
            "ouverts": c["ouvert"], "groupes_avec_carres": len(par_groupe),
            "carres_plus_grand_groupe": par_groupe.get(1, 0)}


def table_carres(r: Recensement, rs: Reseau) -> "pd.DataFrame":
    import pandas as pd
    rows = []
    for c in rs.carres:
        rows.append({"groupe": c.groupe, "texte": " ".join(r.textes[c.t].forms), "refs": " ".join(r.textes[c.t].refs),
                     "axe_1": " _ ".join(c.x.axe), "changement_1": f"{c.x.de} → {c.x.vers}",
                     "refs_1": " ".join(r.textes[c.x.u].refs),
                     "axe_2": " _ ".join(c.y.axe), "changement_2": f"{c.y.de} → {c.y.vers}",
                     "refs_2": " ".join(r.textes[c.y.u].refs),
                     "quatrieme_coin": c.trouve or "absent"})
    return pd.DataFrame(rows)

"""Les أجزاء et les cadres « جزء … جزء » (JOURNAL M-34).

- Un **جزء** est une suite de mots consécutifs présente dans au moins 2 textes. Il est **fermé** (gardé) s'il n'existe
  pas de suite plus longue d'un mot, à gauche ou à droite, présente dans exactement les mêmes textes : c'est le
  dégradé de l'auteur (`و مَا` n'est gardé que s'il apparaît aussi sans `كَان`).
- Un **cadre « x … y »** : x puis y dans un même texte, avec un trou libre entre eux ; il est dans au moins 2 textes
  et son trou porte au moins 2 remplissages. Il est ensuite fermé de la même façon (x et y prolongés tant que toutes
  les occurrences ont le même mot au bord) ; un mot seul est le plus petit جزء.
- Marque « mots fréquents » : x et y ne contiennent que des mots surveillés (M-16). Une marque, pas un filtre.
Description seulement : aucune interprétation (règle 5), aucun test (M-22).
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field


# ---------------------------------------------------------------- أجزاء fermés

def ajza(F: list[list[str]], n_min_textes: int = 2) -> dict[tuple[str, ...], frozenset[int]]:
    """Les أجزاء fermés : suite de mots -> textes qui la portent."""
    par = collections.defaultdict(set)
    for k, x in enumerate(F):
        n = len(x)
        for i in range(n):
            for j in range(i + 1, n + 1):
                par[tuple(x[i:j])].add(k)
    rep = {g: frozenset(t) for g, t in par.items() if len(t) >= n_min_textes}
    ouverts = set()
    for g, t in rep.items():
        if len(g) >= 2:
            for h in (g[1:], g[:-1]):
                if len(rep.get(h, ())) == len(t):
                    ouverts.add(h)
    return {g: t for g, t in rep.items() if g not in ouverts}


# ---------------------------------------------------------------- cadres « x … y »

@dataclass
class CadreXY:
    x: tuple[str, ...]
    y: tuple[str, ...]
    occ: dict[int, tuple[int, int, int, int]]       # texte -> (début x, fin x, début y, fin y), bornes incluses
    frequents: bool = False

    def remplissage(self, F, k: int) -> str:
        a0, a1, b0, b1 = self.occ[k]
        return " ".join(F[k][a1 + 1:b0]) or "Ø"

    def remplissages(self, F) -> collections.Counter:
        return collections.Counter(self.remplissage(F, k) for k in self.occ)

    def trous(self, F) -> list[int]:
        return [b0 - a1 - 1 for a0, a1, b0, b1 in self.occ.values()]

    def trou_median(self, F) -> int:
        t = sorted(self.trous(F))
        return t[len(t) // 2]

    def part_vide(self, F) -> float:
        t = self.trous(F)
        return sum(x == 0 for x in t) / len(t)

    def __str__(self) -> str:
        return " ".join(self.x) + " … " + " ".join(self.y)


def _fermer(F, occ: dict[int, list[int]]) -> dict[int, list[int]] | None:
    """Prolonge x et y tant que toutes les occurrences ont le même mot au bord ; None si le trou devient identique
    partout (ce n'est plus un cadre mais un جزء continu)."""
    occ = {k: list(v) for k, v in occ.items()}
    change = True
    while change:
        change = False
        for cote in ("avant_x", "apres_y", "dans_x", "dans_y"):
            mots = set()
            ok = True
            for k, (a0, a1, b0, b1) in occ.items():
                if cote == "avant_x":
                    p = a0 - 1
                elif cote == "apres_y":
                    p = b1 + 1
                elif cote == "dans_x":
                    p = a1 + 1 if a1 + 1 < b0 else -1
                else:
                    p = b0 - 1 if b0 - 1 > a1 else -1
                if p < 0 or p >= len(F[k]) or (cote in ("dans_x", "dans_y") and p == -1):
                    ok = False
                    break
                mots.add(F[k][p])
                if len(mots) > 1:
                    ok = False
                    break
            if ok and len(mots) == 1:
                for v in occ.values():
                    if cote == "avant_x":
                        v[0] -= 1
                    elif cote == "apres_y":
                        v[3] += 1
                    elif cote == "dans_x":
                        v[1] += 1
                    else:
                        v[2] -= 1
                change = True
    trous = {" ".join(F[k][a1 + 1:b0]) for k, (a0, a1, b0, b1) in occ.items()}
    return occ if len(trous) >= 2 else None


def cadres_xy(F: list[list[str]], surveilles: set[str], n_min_textes: int = 2,
              trou_min: int = 0, trou_max: int | None = None) -> list[CadreXY]:
    """`trou_min`, `trou_max` : nombre de mots entre x et y dans une occurrence (décision de l'auteur, M-34 :
    1 à 3, à élargir peut-être plus tard)."""
    brut = collections.defaultdict(dict)                 # (x, y) -> texte -> (i, j) au trou le plus court
    for k, f in enumerate(F):
        vus = {}
        for i in range(len(f)):
            fin = len(f) if trou_max is None else min(len(f), i + trou_max + 2)
            for j in range(i + 1 + trou_min, fin):
                c = (f[i], f[j])
                if c not in vus or j - i < vus[c][1] - vus[c][0]:
                    vus[c] = (i, j)
        for c, ij in vus.items():
            brut[c][k] = ij
    out = {}
    for (x, y), occ in brut.items():
        if len(occ) < n_min_textes:
            continue
        if len({" ".join(F[k][i + 1:j]) for k, (i, j) in occ.items()}) < 2:
            continue
        ferme = _fermer(F, {k: [i, i, j, j] for k, (i, j) in occ.items()})
        if ferme is None:
            continue
        k0 = next(iter(ferme))
        a0, a1, b0, b1 = ferme[k0]
        cle = (tuple(F[k0][a0:a1 + 1]), tuple(F[k0][b0:b1 + 1]))
        if cle in out:
            for k, v in ferme.items():
                out[cle].occ.setdefault(k, tuple(v))
            continue
        out[cle] = CadreXY(cle[0], cle[1], {k: tuple(v) for k, v in ferme.items()},
                           all(w in surveilles for w in cle[0] + cle[1]))
    return sorted(out.values(), key=lambda c: (-len(c.occ), str(c)))


# ---------------------------------------------------------------- résumé, tables

def resume(aj: dict, cadres: list[CadreXY], F) -> dict:
    lg = collections.Counter(min(len(g), 6) for g in aj)
    tx = lambda n: "2" if n == 2 else "3–5" if n <= 5 else "6–10" if n <= 10 else "11+"  # noqa: E731
    trou_max = [max(c.trous(F)) for c in cadres]
    return {"ajza": len(aj), "ajza_par_longueur": dict(sorted(lg.items())),
            "ajza_par_textes": dict(collections.Counter(tx(len(t)) for t in aj.values())),
            "cadres": len(cadres), "cadres_mots_frequents": sum(c.frequents for c in cadres),
            "cadres_par_textes": dict(collections.Counter(tx(len(c.occ)) for c in cadres)),
            "cadres_x_y_d_un_mot": sum(len(c.x) == 1 and len(c.y) == 1 for c in cadres),
            "trou_max": dict(sorted(collections.Counter(min(t, 6) for t in trou_max).items())),
            "trou_median": dict(sorted(collections.Counter(min(c.trou_median(F), 6) for c in cadres).items())),
            "trou_vide_majoritaire": sum(c.part_vide(F) > .5 for c in cadres)}


def table_ajza(aj: dict, r) -> "pd.DataFrame":
    import pandas as pd
    rows = [{"jouz": " ".join(g), "mots": len(g), "textes": len(t),
             "refs": " ".join(r.textes[k].refs[0] for k in sorted(t)[:30])} for g, t in aj.items()]
    return pd.DataFrame(rows).sort_values(["textes", "mots"], ascending=[False, False])


def table_cadres(cadres: list[CadreXY], r, F) -> "pd.DataFrame":
    import pandas as pd
    rows = []
    for c in cadres:
        rem = c.remplissages(F)
        rows.append({"x": " ".join(c.x), "y": " ".join(c.y), "textes": len(c.occ), "remplissages": len(rem),
                     "mots_frequents": c.frequents, "trou_min": min(c.trous(F)), "trou_median": c.trou_median(F),
                     "trou_max": max(c.trous(F)), "part_trou_vide": round(c.part_vide(F), 3),
                     "remplissages_detail": " | ".join(f"{k} ({v})" for k, v in rem.most_common(12)),
                     "refs": " ".join(r.textes[k].refs[0] for k in sorted(c.occ)[:30])})
    return pd.DataFrame(rows)

"""M-41 : la méthode de lecture d'un arbre, fixée avant la lecture.

Une **ligne** est une occurrence du tronc dans un texte distinct (texte, position). Les deux faces : le mot d'avant
et le mot d'après (ou le bord du segment, ∎). Description seulement : des تكرارات et des parts, aucun test (M-39,
M-40), aucune interprétation (règle 5).
"""

from __future__ import annotations

import collections
import math
from typing import NamedTuple

from . import pairs as P
from .arbres import FIN, occurrences


class Ligne(NamedTuple):
    k: int          # texte
    i: int          # position du tronc
    avant: str      # mot d'avant, ou ∎
    apres: str      # mot d'après, ou ∎
    long: int       # longueur du tronc


def lignes(F, tronc: tuple[str, ...]) -> list[Ligne]:
    """Une ligne par occurrence du tronc."""
    L = len(tronc)
    return [Ligne(k, i, F[k][i - 1] if i > 0 else FIN, F[k][i + L] if i + L < len(F[k]) else FIN, L)
            for k, i in occurrences(F, tronc)]


def branches(L, cote: str) -> dict[str, set[int]]:
    """Mot du premier nœud -> lignes (indices dans L ; une ligne par occurrence)."""
    out = collections.defaultdict(set)
    for n, x in enumerate(L):
        out[x.apres if cote == "après" else x.avant].add(n)
    return dict(sorted(out.items(), key=lambda z: (-len(z[1]), z[0])))


def _entropie(tailles) -> float:
    n = sum(tailles)
    return -sum(v / n * math.log2(v / n) for v in tailles if v) if n else 0.0


def liberte_noeud(br: dict[str, set[int]], el: dict | None = None) -> float:
    """Liberté (bits) du nœud par formes ; avec `el`, par bases (les jumelles réunies ; le bord reste à part)."""
    if el is None:
        return _entropie([len(v) for v in br.values()])
    g = collections.defaultdict(set)
    for w, v in br.items():
        g[w if w == FIN or w not in el else el[w].base].update(v)
    return _entropie([len(v) for v in g.values()])


def harris(F, tronc: tuple[str, ...], cote: str, pas: int = 6) -> list[dict]:
    """Variété des successeurs (Harris 1955) le long de la branche dominante : à chaque pas, le nombre de suites
    différentes (le bord compris), la liberté, la suite dominante. Arrêt si moins de 2 textes ou si la dominante est
    le bord du segment."""
    G = F if cote == "après" else [f[::-1] for f in F]
    chemin = tronc if cote == "après" else tuple(reversed(tronc))
    out = []
    for _ in range(pas):
        suites = collections.Counter()
        for k, i in occurrences(G, chemin):
            j = i + len(chemin)
            suites[G[k][j] if j < len(G[k]) else FIN] += 1
        n = sum(suites.values())
        if n < 2:
            break
        dom, nd = suites.most_common(1)[0]
        out.append({"pas": len(out) + 1, "textes": n, "variete": len(suites), "liberte": _entropie(list(suites.values())),
                    "dominant": dom, "part": nd / n})
        if dom == FIN:
            break
        chemin = chemin + (dom,)
    return out


def chemins(L, lignes_min: int = 4, souvent_min: float = 0.5) -> list[dict]:
    """Pour chaque mot d'avant : le mot d'après dominant et sa lecture (comme M-40)."""
    n = len(L)
    tout_ap = collections.Counter(x.apres for x in L)
    par = collections.defaultdict(collections.Counter)
    for x in L:
        par[x.avant][x.apres] += 1
    out = []
    for av, c in sorted(par.items(), key=lambda z: (-sum(z[1].values()), z[0])):
        q = sum(c.values())
        ap, s = c.most_common(1)[0]
        lec = ("pas assez de cas" if q < lignes_min else "toujours" if s == q else
               "le plus souvent" if s / q >= souvent_min else "parfois")
        out.append({"avant": av, "apres": ap, "quand": q, "suivent": s, "part": s / q, "lecture": lec,
                    "part_dans_l_arbre": tout_ap[ap] / n})
    return out


def croise(L) -> dict[tuple[str, str], int]:
    return dict(collections.Counter((x.avant, x.apres) for x in L))


def absences(L, min_marge: int = 3) -> list[dict]:
    """Combinaisons (avant, après) jamais écrites, ligne et colonne d'au moins `min_marge` lignes ; `attendu` = nombre
    de lignes si les deux côtés étaient indépendants (produit des parts), sans test."""
    n = len(L)
    av = collections.Counter(x.avant for x in L)
    ap = collections.Counter(x.apres for x in L)
    vus = set(croise(L))
    out = [{"avant": a, "apres": b, "attendu": av[a] * ap[b] / n}
           for a in av if av[a] >= min_marge for b in ap if ap[b] >= min_marge and (a, b) not in vus]
    return sorted(out, key=lambda x: -x["attendu"])


def jumelles(br: dict[str, set[int]], el: dict) -> list[dict]:
    """Branches sœurs qui ne diffèrent que par une lettre (E1) ou un pronom (E2)."""
    mots = [w for w in br if w != FIN and w in el]
    out = []
    for u, a in enumerate(mots):
        for b in mots[u + 1:]:
            c = P.code(el[a], el[b])
            if c not in (1, 2):
                continue
            a2, b2 = (a, b) if len(a) <= len(b) else (b, a)
            lettres = b2[: len(b2) - len(a2)] if b2.endswith(a2) else ""
            out.append({"a": a2, "b": b2, "code": c, "lettres": lettres, "textes_a": len(br[a2]), "textes_b": len(br[b2])})
    return out


def concordance(F, L, ref: dict[int, str], contexte: int = 6) -> list[dict]:
    """Avant | tronc | après (au plus `contexte` mots de chaque côté), triée par (mot d'avant, mot d'après)."""
    rows = []
    for x in L:
        f, j = F[x.k], x.i + x.long
        rows.append({"k": x.k, "ref": ref[x.k], "avant_branche": x.avant, "apres_branche": x.apres,
                     "avant": ("… " if x.i > contexte else "") + " ".join(f[max(0, x.i - contexte):x.i]),
                     "tronc": " ".join(f[x.i:j]),
                     "apres": " ".join(f[j:j + contexte]) + (" …" if len(f) > j + contexte else "")})
    return sorted(rows, key=lambda r: (r["avant_branche"], r["apres_branche"], r["ref"]))


# ---------------------------------------------------------------- ajoutés après la première lecture (M-41, hors protocole)

def etendre(F, tronc: tuple[str, ...], seuil: float = 0.9) -> tuple[str, ...]:
    """Le tronc prolongé jusqu'à la jointure : de chaque côté, tant que la suite dominante (hors bord) porte au moins
    `seuil` des lignes."""
    t = tuple(tronc)
    for cote in ("avant", "après"):
        while True:
            L = lignes(F, t)
            if len(L) < 2:
                break
            c = collections.Counter(x.avant if cote == "avant" else x.apres for x in L)
            w, n = c.most_common(1)[0]
            if w == FIN or n / len(L) < seuil:
                break
            t = (w,) + t if cote == "avant" else t + (w,)
    return t


def troncs_jumeaux(F, tronc: tuple[str, ...], el: dict) -> list[dict]:
    """Pour un tronc d'un mot : les autres formes de même base (une lettre ou un pronom de différence) et leurs textes."""
    if len(tronc) != 1 or tronc[0] not in el:
        return []
    b = el[tronc[0]].base
    n = collections.Counter(w for f in F for w in set(f) if w in el and el[w].base == b and w != tronc[0])
    return [{"forme": w, "textes": v, "code": P.code(el[tronc[0]], el[w])} for w, v in n.most_common()]

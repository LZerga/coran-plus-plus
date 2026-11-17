"""Lot 2 : groupes, noyaux, matrices, gabarits et cadres (étage 2 ; JOURNAL M-03, M-08).

- **Groupe** : textes reliés de proche en proche par des paires (composante connexe). Lot 2 bis (M-18) : les
  paires de la vue « variation » ; le groupe est une partie du réseau, les noyaux ne servent qu'à l'affichage (M-08).
  Un groupe garde tous ses textes, chacun avec son niveau (M-03).
- **Noyau** (M-08) : dans un groupe, un texte central et les textes qui forment une paire avec
  lui ; on prend pour centre, tant qu'il reste des textes, celui qui a le plus de voisins non
  encore placés (pondérés par les sourates). Un texte dont tous les voisins sont déjà placés
  rejoint le noyau de son premier voisin. Chaque ligne d'un noyau est ainsi à 1 ou 2
  opérations du centre (sauf ces rattachés), et la matrice reste lisible.
- **Matrice** : chaque texte est aligné sur le centre par sa comparaison directe avec lui
  (sans pivot). Colonnes : fixe, quasi-fixe, alternance, facultatif, libre ; chaque ligne pèse
  le nombre de sourates de son texte (M-04). Calculée deux fois : A + B, puis A seul (M-03).
- **Gabarit** : écriture compacte de la matrice.
- **Cadre** : les colonnes fixes, dans l'ordre, avec l'écart maximal observé entre deux
  d'entre elles. On le cherche dans tous les segments du Coran (y compris ceux que les
  paires ont manqués) ; un cadre de moins de `cadre_min` cases relève du lot 4.
"""

from __future__ import annotations

import collections
import random

import pandas as pd
from dataclasses import dataclass, field

from . import pairs as P
from . import variations as V
from .recensement import Recensement

KINDS = ("fixe", "quasi-fixe", "alternance", "facultatif", "libre")


# ---------------------------------------------------------------- groupes et noyaux

def composantes(n_textes: int, aretes: list[tuple[int, int]]) -> list[list[int]]:
    par = list(range(n_textes))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for a, b in aretes:
        par[f(a)] = f(b)
    g = collections.defaultdict(list)
    for x in sorted({x for e in aretes for x in e}):
        g[f(x)].append(x)
    return sorted(g.values(), key=lambda s: (-len(s), s[0]))


def noyaux(membres: list[int], voisins: dict[int, set[int]], poids: dict[int, int]) -> list[tuple[int, list[int]]]:
    """Découpe d'un groupe en noyaux (centre, membres). Choix glouton, déterministe."""
    reste = set(membres)
    out: list[tuple[int, list[int]]] = []
    place: dict[int, int] = {}
    while reste:
        def score(x):
            libres = [y for y in voisins[x] if y in reste]
            return (sum(poids[y] for y in libres), len(libres), poids[x], -x)
        c = max(reste, key=score)
        nv = sorted(y for y in voisins[c] if y in reste)
        if not nv and out:                       # isolé : rejoint le noyau d'un voisin
            v = min(voisins[c])
            out[place[v]][1].append(c)
            place[c] = place[v]
            reste.discard(c)
            continue
        out.append((c, [c] + nv))
        for y in [c] + nv:
            place[y] = len(out) - 1
            reste.discard(y)
    return out


# ---------------------------------------------------------------- matrice

@dataclass
class Colonne:
    cells: dict[int, int] = field(default_factory=dict)   # ligne -> case dans ce texte
    centre: int | None = None
    deplacee: bool = False


@dataclass
class Matrice:
    lignes: list[int]            # indices de textes ; lignes[centre] est le centre
    centre: int
    cols: list[Colonne]
    poids: list[int]             # sourates de chaque ligne
    formes: list[list[str]]
    sortes: list[str] = field(default_factory=list)

    def case(self, r: int, c: int) -> str:
        k = self.cols[c].cells.get(r)
        return "Ø" if k is None else self.formes[r][k]

    def formes_col(self, c: int) -> list[tuple[str, int]]:
        return [(self.formes[r][k], self.poids[r]) for r, k in self.cols[c].cells.items()]


def aligner(els: list[list[P.El]], centre: int) -> list[Colonne]:
    ce = els[centre]
    cols = [Colonne({centre: k}, centre=k) for k in range(len(ce))]
    inserees: dict[int, list[Colonne]] = {}      # écart (après la case g du centre) -> colonnes
    for r, row in enumerate(els):
        if r == centre:
            continue
        res = P.compare(row, ce, None)
        keep = sorted(P._lis_keep([(i, j) for i, (j, _) in res.matches.items()]))
        for i, j in keep:
            cols[j].cells[r] = i
        bornes = [(-1, -1)] + keep + [(len(row), len(ce))]
        for (i0, j0), (i1, j1) in zip(bornes, bornes[1:]):
            libres = list(range(i0 + 1, i1))
            vides = [j for j in range(j0 + 1, j1) if r not in cols[j].cells]
            gap = j0
            if j1 == len(ce):                    # fin du texte : remplacement depuis la droite,
                while libres and vides:          # les clôtures s'alignent ; le reste précède
                    cols[vides.pop()].cells[r] = libres.pop()
            else:                                # ailleurs : de gauche à droite ; le reste suit
                while libres and vides:
                    gap = vides.pop(0)
                    cols[gap].cells[r] = libres.pop(0)
            fente = inserees.setdefault(gap, [])
            for i in libres:                     # ajouts : colonnes insérées dans l'écart
                f = row[i].form
                # même forme d'abord ; sinon, par rang, la prochaine colonne libre de l'écart ; toujours après
                # la dernière colonne déjà prise par cette ligne (M-18 : l'ordre des mots était cassé sinon)
                deja = [n for n, c in enumerate(fente) if r in c.cells]
                debut = deja[-1] + 1 if deja else 0
                cible = next((c for c in fente[debut:] if r not in c.cells and
                              any(els[r2][k].form == f for r2, k in c.cells.items())), None)
                if cible is None:
                    cible = next((c for c in fente[debut:] if r not in c.cells), None)
                if cible is None:
                    cible = Colonne()
                    fente.append(cible)
                cible.cells[r] = i
        places = {k for c in cols for rr, k in c.cells.items() if rr == r}
        places |= {k for fe in inserees.values() for c in fe for rr, k in c.cells.items() if rr == r}
        for i in range(len(row)):
            if i not in places:                  # inversion (O3) : colonne à part
                inserees.setdefault(-2, []).append(Colonne({r: i}, deplacee=True))
    out = list(inserees.get(-1, []))
    for k in range(len(ce)):
        out.append(cols[k])
        out.extend(inserees.get(k, []))
    out.extend(inserees.get(-2, []))
    return out


def sorte(m: Matrice, c: int, rel: float) -> str:
    total = sum(m.poids)
    fs = m.formes_col(c)
    rempli = sum(w for _, w in fs) / total
    cnt = collections.Counter()
    for f, w in fs:
        cnt[f] += w
    top = cnt.most_common(1)[0][1] if cnt else 0
    if rempli == 1 and len(cnt) == 1:
        return "fixe"
    if top / total >= rel:
        return "quasi-fixe"
    if rempli >= rel and 2 <= len(cnt) <= 3:
        return "alternance"
    if rempli < rel and top / max(sum(cnt.values()), 1) >= rel:
        return "facultatif"
    return "libre"


def centre_matrice(r: Recensement, lignes: list[int]) -> int:
    """Le texte qui partage le plus de cases avec les autres (à égalité : le plus long, puis le
    premier). Ce n'est pas forcément le centre du noyau : un texte court contenu dans tous les
    autres a beaucoup de voisins mais aligne mal les clôtures."""
    def score(k):
        a = r.textes[k].seg.els
        return (sum(P.compare(a, r.textes[j].seg.els, None).common for j in lignes if j != k), len(a), -k)
    return max(lignes, key=score)


def matrice(r: Recensement, lignes: list[int], centre_texte: int | None, rel: float) -> Matrice:
    if centre_texte is None:
        centre_texte = centre_matrice(r, lignes)
    lignes = sorted(lignes, key=lambda k: (k != centre_texte, k))
    els = [r.textes[k].seg.els for k in lignes]
    m = Matrice(lignes, 0, aligner(els, 0), [len(r.textes[k].suras) for k in lignes],
                [[e.form for e in x] for x in els])
    m.sortes = [sorte(m, c, rel) for c in range(len(m.cols))]
    return m


def gabarit(m: Matrice) -> str:
    out = []
    for c, s in enumerate(m.sortes):
        cnt = collections.Counter()
        for f, w in m.formes_col(c):
            cnt[f] += w
        if s == "fixe":
            out.append(cnt.most_common(1)[0][0])
        elif s == "quasi-fixe":
            out.append(cnt.most_common(1)[0][0] + "*")
        elif s == "alternance":
            out.append("{" + "|".join(f for f, _ in cnt.most_common()) + "}")
        elif s == "facultatif":
            out.append("[" + cnt.most_common(1)[0][0] + "]")
        elif not out or out[-1] != "[…]":
            out.append("[…]")
    return " ".join(out)


# ---------------------------------------------------------------- cadre

@dataclass(frozen=True)
class Cadre:
    formes: tuple[str, ...]
    ecarts: tuple[int, ...]       # cases au plus entre deux formes fixes consécutives

    def __str__(self) -> str:
        out = [self.formes[0]]
        for e, f in zip(self.ecarts, self.formes[1:]):
            if e:
                out.append(f"…{e}")
            out.append(f)
        return " ".join(out)


def cadre(m: Matrice, ecart_max: int = 2) -> Cadre | None:
    """Les colonnes fixes, en chaînes : deux formes fixes consécutives restent dans la même
    chaîne si l'écart observé entre elles (en cases, toutes lignes) ne dépasse pas `ecart_max`.
    Le cadre est la chaîne qui a le plus de formes (à égalité, la première)."""
    fixes = [c for c, s in enumerate(m.sortes) if s == "fixe"]
    if not fixes:
        return None
    chaines: list[tuple[list[int], list[int]]] = [([fixes[0]], [])]
    for c0, c1 in zip(fixes, fixes[1:]):
        e = max(m.cols[c1].cells[r] - m.cols[c0].cells[r] - 1 for r in range(len(m.lignes)))
        if 0 <= e <= ecart_max:
            chaines[-1][0].append(c1)
            chaines[-1][1].append(e)
        else:
            chaines.append(([c1], []))
    cols, ecarts = max(chaines, key=lambda ch: len(ch[0]))
    return Cadre(tuple(m.case(0, c) for c in cols), tuple(ecarts))


def contient(forms: list[str], cad: Cadre) -> bool:
    """Le texte porte-t-il les formes du cadre dans l'ordre, avec des écarts au plus égaux
    à ceux du cadre ?"""
    n = len(cad.formes)

    def suite(i: int, pos: int) -> bool:
        if i == n:
            return True
        e = cad.ecarts[i - 1]
        for p in range(pos + 1, min(pos + 2 + e, len(forms))):
            if forms[p] == cad.formes[i] and suite(i + 1, p):
                return True
        return False
    return any(f == cad.formes[0] and suite(1, p) for p, f in enumerate(forms))


def chercher_cadre(textes_formes: list[list[str]], index: dict[str, set[int]], cad: Cadre) -> list[int]:
    cand = set.intersection(*(index.get(f, set()) for f in set(cad.formes)))
    return sorted(k for k in cand if contient(textes_formes[k], cad))


def index_formes(textes_formes: list[list[str]]) -> dict[str, set[int]]:
    idx = collections.defaultdict(set)
    for k, fs in enumerate(textes_formes):
        for f in fs:
            idx[f].add(k)
    return idx


# ---------------------------------------------------------------- l'étage 2 en entier

@dataclass
class Noyau:
    nid: str
    groupe: int
    centre: int
    membres: list[int]
    m_ab: Matrice
    m_a: Matrice | None
    gab_ab: str
    gab_a: str | None
    cadre: Cadre | None


@dataclass
class CadreTrouve:
    cadre: Cadre
    noyaux: list[str]
    textes: list[int]             # tous les textes qui portent le cadre
    hors_paires: list[int]        # textes trouvés par le cadre et absents des groupes qui le donnent
    hasard: dict | None = None    # textes porteurs dans le texte aux mots mélangés


@dataclass
class Etage2:
    groupes: list[list[int]]
    noyaux: list[Noyau]
    cadres: list[CadreTrouve]
    cadres_courts: list[tuple[Cadre, list[str]]]


def etage2(r: Recensement, params: dict, aretes: list[tuple[int, int]] | None = None) -> Etage2:
    """`aretes` : les paires qui relient les textes. Lot 2 bis (M-18) : les paires de la vue « variation » ;
    sans `aretes`, l'ancien recensement (M-07)."""
    g = params["groupes"]
    rel = g["regularite"]
    poids = {k: len(t.suras) for k, t in enumerate(r.textes)}
    if aretes is None:
        aretes = [(p.a, p.b) for p in r.paires]
    voisins: dict[int, set[int]] = collections.defaultdict(set)
    for a, b in aretes:
        voisins[a].add(b)
        voisins[b].add(a)
    groupes = composantes(len(r.textes), aretes)
    nx: list[Noyau] = []
    for gi, membres in enumerate(groupes, 1):
        nys = noyaux(membres, voisins, poids)
        for ni, (c, mem) in enumerate(nys, 1):
            m_ab = matrice(r, mem, None, rel)
            a_rows = [k for k in mem if r.textes[k].niveau == "A"]
            m_a = None
            if len(a_rows) >= 2:
                m_a = matrice(r, a_rows, None, rel)
            nid = f"G{gi:03d}" + (f".{ni}" if len(nys) > 1 else "")
            nx.append(Noyau(nid, gi, c, mem, m_ab, m_a, gabarit(m_ab), gabarit(m_a) if m_a else None, cadre(m_ab, g["ecart_max"])))
    # cadres : regroupés quand plusieurs noyaux donnent le même
    par_cadre: dict[Cadre, list[Noyau]] = collections.defaultdict(list)
    for n in nx:
        if n.cadre:
            par_cadre[n.cadre].append(n)
    formes = [t.forms for t in r.textes]
    idx = index_formes(formes)
    trouves, courts = [], []
    for cad, ns in par_cadre.items():
        if len(cad.formes) < g["cadre_min"]:
            courts.append((cad, [n.nid for n in ns]))
            continue
        tx = chercher_cadre(formes, idx, cad)
        dans = {k for n in ns for k in groupes[n.groupe - 1]}   # absent de tout le groupe
        trouves.append(CadreTrouve(cad, [n.nid for n in ns], tx, [k for k in tx if k not in dans]))
    trouves.sort(key=lambda c: (-len(c.textes), str(c.cadre)))
    hasard_cadres(r, trouves, params)
    return Etage2(groupes, nx, trouves, courts)


def hasard_cadres(r: Recensement, cadres: list[CadreTrouve], params: dict) -> None:
    """Pour chaque cadre : textes porteurs dans un texte aux mots mélangés entre segments
    (longueurs gardées), même graine et même nombre de tirages que le lot 1."""
    h = params["hasard"]
    rng = random.Random(h["graine"])
    pool = [f for t in r.textes for f in t.forms]
    longs = [len(t.forms) for t in r.textes]
    res = [[] for _ in cadres]
    for _ in range(h["tirages"]):
        rng.shuffle(pool)
        mel, pos = [], 0
        for n in longs:
            mel.append(pool[pos:pos + n])
            pos += n
        idx = index_formes(mel)
        for i, c in enumerate(cadres):
            res[i].append(len(chercher_cadre(mel, idx, c.cadre)))
    for c, v in zip(cadres, res):
        c.hasard = {"moyenne": sum(v) / len(v), "max": max(v)}


def sourates(r: Recensement, textes: list[int]) -> int:
    return len({s for k in textes for s in r.textes[k].suras})


def poids_sourate(r: Recensement, textes: list[int]) -> int:
    """Un texte compte une fois par sourate (M-04)."""
    return sum(len(r.textes[k].suras) for k in textes)


def resume(e: Etage2, r: Recensement, ecart: int = 2) -> dict:
    tailles = collections.Counter(len(g) for g in e.groupes)
    sortes = collections.Counter(s for n in e.noyaux for s in n.m_ab.sortes)
    sortes_a = collections.Counter(s for n in e.noyaux if n.m_a for s in n.m_a.sortes)
    meme = sum(1 for n in e.noyaux if n.m_a and n.gab_a == n.gab_ab)
    cad_a = sum(1 for n in e.noyaux if n.m_a and n.cadre and cadre(n.m_a, ecart) == n.cadre)
    return {
        "groupes": len(e.groupes), "textes_groupes": sum(map(len, e.groupes)),
        "tailles_groupes": dict(sorted(tailles.items())), "plus_grand_groupe": max(map(len, e.groupes)),
        "noyaux": len(e.noyaux), "groupes_decoupes": sum(1 for gi in {n.groupe for n in e.noyaux}
                                                          if sum(1 for n in e.noyaux if n.groupe == gi) > 1),
        "noyaux_avec_A": sum(1 for n in e.noyaux if n.m_a),
        "gabarit_A_egal_AB": meme, "cadre_A_egal_AB": cad_a,
        "noyaux_sans_cadre": sum(1 for n in e.noyaux if not n.cadre),
        "sortes_colonnes": dict(sortes), "sortes_colonnes_A": dict(sortes_a),
        "cadres": len(e.cadres), "cadres_courts": len(e.cadres_courts),
        "cadres_textes": sum(len(c.textes) for c in e.cadres),
        "cadres_hors_paires": sum(len(c.hors_paires) for c in e.cadres),
        "cadres_au_dessus_hasard": sum(1 for c in e.cadres if len(c.textes) > c.hasard["max"]),
        # textes distincts qu'un cadre retrouve et qu'aucune paire ne relie (absents de tout groupe)
        "textes_sans_paire_trouves": len({k for c in e.cadres for k in c.textes} - {k for g in e.groupes for k in g}),
    }


def table_noyaux(e: Etage2, r: Recensement) -> pd.DataFrame:
    rows = []
    for n in e.noyaux:
        for k in n.membres:
            t = r.textes[k]
            rows.append({"noyau": n.nid, "groupe": n.groupe, "centre": k == n.centre, "niveau": t.niveau,
                         "texte": " ".join(t.forms), "refs": " ".join(t.refs), "occurrences": t.n_occ,
                         "sourates": len(t.suras), "gabarit_AB": n.gab_ab, "gabarit_A": n.gab_a or "",
                         "cadre": str(n.cadre) if n.cadre else ""})
    return pd.DataFrame(rows)


def table_cadres(e: Etage2, r: Recensement) -> pd.DataFrame:
    rows = []
    for c in e.cadres:
        hors = set(c.hors_paires)
        for k in c.textes:
            t = r.textes[k]
            rows.append({"cadre": str(c.cadre), "noyaux": " ".join(c.noyaux), "texte": " ".join(t.forms),
                         "refs": " ".join(t.refs), "occurrences": t.n_occ, "sourates": len(t.suras),
                         "trouve_par": "cadre" if k in hors else "noyau",
                         "hasard_moyenne": c.hasard["moyenne"], "hasard_max": c.hasard["max"]})
    return pd.DataFrame(rows)

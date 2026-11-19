"""Lot 1 bis : la porte, la fiche de chaque paire, les vues (JOURNAL M-13 à M-16).

Trois étages (décision de l'auteur, M-16) :
- la **porte** dit quelles paires de textes on examine ; elle ne conclut rien. Elle est l'union de deux portes :
  porte 1 : au moins 4 mots communs comptés, où qu'ils soient ; un mot *surveillé* (sans racine dans
  l'annotation, ou présent dans au moins 2 % des textes) ne compte que pris dans une suite commune d'au moins
  2 mots identiques ;
  porte 2 : une seule zone de changement, tout le reste identique et à la même place (le plus court texte a au
  moins 4 mots, au moins 3 mots identiques) ; ou deux zones d'un seul mot chacune (marque « deux zones »).
- la **fiche** note tout sur chaque paire, sans rien rejeter ;
  porte 3 (M-20) : au plus deux zones de toute taille, le reste identique, au moins la moitié des mots identiques ;
  ses paires (celles qui n'entrent par aucune autre porte) forment la vue « à vérifier ».
- les **vues** sont des tris de la table des fiches ; leurs seuils sont des paramètres.

Un mot commun est une forme identique (تطابق, E0) ; une forme répétée compte une fois. Les zones sont comptées
« milieu » (M-11) : un ajout ou un retrait collé à un autre changement fait une seule zone ; deux remplacements
sur deux cases voisines restent deux zones.
"""

from __future__ import annotations

import collections
import random
from dataclasses import dataclass, field

import numpy as np

from . import pairs as P
from .recensement import Recensement, niveau, nom_op

DISPOSITIONS = ("groupés dans les deux", "dispersés dans un seul", "dispersés dans les deux")
TRANCHES = [(4, 4), (5, 5), (6, 6), (7, 10), (11, 10_000)]      # longueur du plus court texte
NOMS_TRANCHES = ["4", "5", "6", "7–10", "11 +"]


@dataclass
class Fiche:
    a: int
    b: int
    porte: str                      # "1", "2", "1+2", ou "3" (seulement la porte 3 : à vérifier)
    deux_zones: bool                # entrée par la porte 2 avec deux zones d'un mot
    niveau: str                     # A (plus court ≥ 5 mots) ou B (4 mots)
    mots_communs: int               # formes identiques communes (distinctes)
    mots_comptes: int               # selon la règle de la porte 1
    par_suites_surveillees: bool    # n'atteint 4 que par des suites faites seulement de mots surveillés
    suites: list[int]               # longueurs des suites identiques alignées (≥ 2) : le جزء identique
    ordre: float                    # part des mots comptés restés dans le même ordre
    disposition: str                # groupés / dispersés (DISPOSITIONS)
    ordre_blocs: float              # M-18 : idem, un mot surveillé ne gardant que ses occurrences prises dans une suite
    disposition_blocs: str          #        commune (les deux lignes sont gardées, décision de l'auteur)
    zones: int                      # zones « milieu » : le جزء différent
    contenu: list[str]              # une entrée par zone : opérations, mots du premier → mots du second
    degre: float                    # mots identiques / longueur du plus long texte
    degre_court: float              # mots identiques / longueur du plus court texte
    inclusion: bool                 # tout le texte court est dans le long (degre_court = 1)
    poids: int = 0                  # sourates(a) × sourates(b) (M-04)
    meme_sourate: bool = False
    tranche: int = 0                # index dans TRANCHES
    pos_a: list[int] = field(default_factory=list)   # cases changées dans le premier texte
    pos_b: list[int] = field(default_factory=list)
    hasard: float | None = None     # part du hasard dans la case (porte, tranche) de la paire


@dataclass
class Portes:
    surveilles: set[str]
    fiches: list[Fiche] = field(default_factory=list)


# ---------------------------------------------------------------- mots surveillés et compte

def surveilles(textes, params: dict, sourates: set[int] | None = None) -> set[str]:
    """Mots sans racine dans l'annotation (tous les textes), et mots présents dans au moins `frequent` des textes ;
    avec `sourates`, la fréquence est apprise sur les seuls textes qui ont une occurrence dans ces sourates (M-24)."""
    sorte = collections.defaultdict(set)
    for t in textes:
        for e in t.seg.els:
            sorte[e.form].add(e.kind)
    sans_racine = {f for f, k in sorte.items() if k == {"harf"}}
    base = textes if sourates is None else [t for t in textes if set(t.suras) & sourates]
    df = collections.Counter(f for t in base for f in set(t.forms))
    seuil = params["porte"]["frequent"] * len(base)
    return sans_racine | {f for f, c in df.items() if c >= seuil}


def _suites(A: list[str], B: list[str], n_min: int):
    """Suites communes d'au moins n_min mots identiques (maximales à gauche), comme listes de mots de A."""
    prev = [0] * (len(B) + 1)
    for i, x in enumerate(A):
        cur = [0] * (len(B) + 1)
        for j, y in enumerate(B):
            if x == y:
                L = cur[j + 1] = prev[j] + 1
                if L >= n_min:
                    yield A[i - L + 1:i + 1]
        prev = cur


def compte(A: list[str], B: list[str], Q: set[str], suite_min: int = 2, fort: bool = False) -> set[str]:
    """Mots communs comptés : un mot non surveillé compte toujours ; un mot surveillé seulement s'il est pris
    dans une suite commune d'au moins `suite_min` mots (avec `fort`, une suite qui contient un mot non surveillé)."""
    S = set(A) & set(B)
    if not S & Q:
        return S
    dans = set()
    for run in _suites(A, B, suite_min):
        if not fort or any(f not in Q for f in run):
            dans.update(run)
    return {f for f in S if f not in Q or f in dans}


# ---------------------------------------------------------------- zones

def _b2a(res: P.PairResult) -> dict[int, int]:
    m = {j: i for i, (j, _) in res.matches.items()}
    for o in res.ops:
        if o.kind == "O2" and o.code == 4:
            m[o.b[0]] = o.a[0]
    return m


def _intervalle(op: P.Op, b2a: dict[int, int]) -> tuple[int, int]:
    """Place d'une opération dans le premier texte, en coordonnées doublées (case i : 2i ; écart après k : 2k+1)."""
    if op.a:
        return 2 * min(op.a), 2 * max(op.a)
    prev = [j for j in b2a if j < op.b[0]]
    k = b2a[max(prev)] if prev else -1
    return 2 * k + 1, 2 * k + 1


def zones(res: P.PairResult) -> list[list[P.Op]]:
    """Zones « milieu » (M-11) : les opérations regroupées par zone, dans l'ordre du premier texte."""
    ops = res.ops
    m = _b2a(res)
    iv = [_intervalle(o, m) for o in ops]
    par = list(range(len(ops)))

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    for i in range(len(ops)):
        for j in range(i + 1, len(ops)):
            (a0, a1), (b0, b1) = iv[i], iv[j]
            d = b0 - a1 if b0 > a1 else a0 - b1
            colle = d <= 1 if ops[i].kind == "O2" and ops[j].kind == "O2" else d <= 2
            if colle:
                par[f(i)] = f(j)
    g = collections.defaultdict(list)
    for i in range(len(ops)):
        g[f(i)].append(i)
    return [[ops[i] for i in sorted(ks)] for ks in sorted(g.values(), key=lambda ks: min(iv[i][0] for i in ks))]


# ---------------------------------------------------------------- portes

def _bigr(x):
    return {(x[i], x[i + 1]) for i in range(len(x) - 1)}


def porte1(F: list[list[str]], Q: set[str], params: dict) -> dict[tuple[int, int], int]:
    """Paires (i < j) avec au moins `mots_comptes_min` mots comptés. Candidats par une borne haute (mots non
    surveillés communs + mots surveillés des bigrammes communs), puis compte exact."""
    pp = params["porte"]
    nmin, smin = pp["mots_comptes_min"], pp["suite_min"]
    voc: dict = {}
    items = []
    for x in F:
        it = {}
        for f in set(x):
            if f not in Q:
                it[voc.setdefault(("f", f), len(voc))] = 1
        for bg in _bigr(x):
            nq = (bg[0] in Q) + (bg[1] in Q and bg[1] != bg[0])
            if nq:
                it[voc.setdefault(("b",) + bg, len(voc))] = nq
        items.append(it)
    post = collections.defaultdict(list)
    for k, it in enumerate(items):
        for v in it:
            post[v].append(k)
    post = {v: np.array(ks) for v, ks in post.items()}
    out = {}
    for i, it in enumerate(items):
        if not it:
            continue
        arrs = [post[v] for v in it]
        w = np.concatenate([np.full(len(a), it[v]) for a, v in zip(arrs, it)])
        arr = np.concatenate(arrs)
        m = arr > i
        c = np.bincount(arr[m], weights=w[m], minlength=len(F))
        for j in np.nonzero(c >= nmin)[0]:
            j = int(j)
            n = len(compte(F[i], F[j], Q, smin))
            if n >= nmin:
                out[(i, j)] = n
    return out


def _candidats2(F: list[list[str]], params: dict) -> set[tuple[int, int]]:
    """Candidats de la porte 2 : même début et même fin (au moins `porte2_identiques_min` mots à eux deux), ou
    même texte une fois effacés au plus deux mots de chaque côté (deux zones d'un mot)."""
    pp = params["porte"]
    nmin, idmin = pp["porte2_court_min"], pp["porte2_identiques_min"]
    M, BASE = (1 << 61) - 1, 1_000_003
    ids: dict[str, int] = {}
    puis = [1]
    idx = collections.defaultdict(list)
    for k, x in enumerate(F):
        n = len(x)
        if n < nmin:
            continue
        while len(puis) <= n:
            puis.append(puis[-1] * BASE % M)
        pre = [0]
        for f in x:                                   # empreinte de chaque début : égalité des suites → égalité
            pre.append((pre[-1] * BASE + ids.setdefault(f, len(ids) + 1)) % M)
        h = lambda a, b: (pre[b] - pre[a] * puis[b - a]) % M          # empreinte de x[a:b]  # noqa: E731
        cat = lambda u, v, lv: (u * puis[lv] + v) % M                 # empreinte de U + V  # noqa: E731
        for p in range(n + 1):
            for s in range(max(0, idmin - p), n - p + 1):
                idx[("ps", p, s, pre[p], h(n - s, n))].append(k)
        if pp.get("porte2_deux_zones"):               # effacer 0, 1 ou 2 mots
            idx[("e", n, pre[n])].append(k)
            for i in range(n):
                u = cat(pre[i], h(i + 1, n), n - i - 1)
                idx[("e", n - 1, u)].append(k)
                for j in range(i + 1, n):
                    v = cat(cat(pre[i], h(i + 1, j), j - i - 1), h(j + 1, n), n - j - 1)
                    idx[("e", n - 2, v)].append(k)
    cand = set()
    for ks in idx.values():
        if len(ks) > 1:
            ks = sorted(set(ks))
            for a in range(len(ks)):
                for b in range(a + 1, len(ks)):
                    cand.add((ks[a], ks[b]))
    return cand


def porte2(F, E, params: dict) -> dict[tuple[int, int], tuple[P.PairResult, bool]]:
    """Paires d'une seule zone (le reste identique et à la même place), ou de deux zones d'un mot chacune."""
    pp = params["porte"]
    out = {}
    for i, j in _candidats2(F, params):
        if min(len(F[i]), len(F[j])) < pp["porte2_court_min"]:
            continue
        res = P.compare(E[i], E[j], None)
        if not res.ops or any(o.kind == "O3" for o in res.ops):
            continue
        if sum(1 for _, c in res.matches.values() if c == 0) < pp["porte2_identiques_min"]:
            continue
        z = zones(res)
        if len(z) == 1:
            out[(i, j)] = (res, False)
        elif len(z) == 2 and pp.get("porte2_deux_zones") and all(
                len({k for o in g for k in o.a}) <= 1 and len({k for o in g for k in o.b}) <= 1 for g in z):
            out[(i, j)] = (res, True)
    return out


def porte3(F, E, params: dict) -> dict[tuple[int, int], P.PairResult]:
    """Porte 3 (M-20) : au plus deux zones de toute taille (un mot déplacé compte pour une zone), le reste
    identique, au moins la moitié des mots du plus long texte identiques, au moins 3 mots identiques et une suite
    commune de 2 mots (candidats : les paires qui partagent deux mots consécutifs)."""
    pp = params["porte"]
    nmin, idmin, zmax = pp["porte2_court_min"], pp["porte2_identiques_min"], pp["porte3_zones_max"]
    smin = params["vues"]["variation_degre_min"]
    post = collections.defaultdict(set)
    for k, x in enumerate(F):
        if len(x) >= nmin:
            for i in range(len(x) - 1):
                post[(x[i], x[i + 1])].add(k)
    cand = set()
    for ks in post.values():
        if len(ks) > 1:
            ks = sorted(ks)
            for a in range(len(ks)):
                for b in range(a + 1, len(ks)):
                    cand.add((ks[a], ks[b]))
    cnts = [collections.Counter(x) for x in F]
    out = {}
    for i, j in cand:
        borne = sum((cnts[i] & cnts[j]).values())          # borne haute des mots identiques alignés
        lmax = max(len(F[i]), len(F[j]))
        if borne < idmin or borne < smin * lmax:
            continue
        res = P.compare(E[i], E[j], None)
        if not res.ops:
            continue
        e0 = sum(1 for _, c in res.matches.values() if c == 0)
        if e0 < idmin or e0 < smin * lmax:
            continue
        if len(zones(res)) <= zmax:
            out[(i, j)] = res
    return out


# ---------------------------------------------------------------- fiche

def _lcs(a, b) -> int:
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def _groupes(A, S) -> bool:
    pos = [i for i, f in enumerate(A) if f in S]
    return all(A[i] in S for i in range(pos[0], pos[-1] + 1))


def ordre_disposition(A: list[str], B: list[str], S: set[str]) -> tuple[float, str]:
    if len(S) < 2:
        return 1.0, DISPOSITIONS[0]
    ra, rb = [f for f in A if f in S], [f for f in B if f in S]
    ca, cb = collections.Counter(ra), collections.Counter(rb)
    o = _lcs(ra, rb) / sum(min(ca[f], cb[f]) for f in S)
    g = _groupes(A, S) + _groupes(B, S)
    return o, DISPOSITIONS[2 - g]


def positions_suites(A: list[str], B: list[str], n_min: int) -> tuple[set[int], set[int]]:
    """Places des mots pris dans une suite commune d'au moins n_min mots identiques, dans A et dans B."""
    pa, pb = set(), set()
    prev = [0] * (len(B) + 1)
    for i, x in enumerate(A):
        cur = [0] * (len(B) + 1)
        for j, y in enumerate(B):
            if x == y:
                L = cur[j + 1] = prev[j] + 1
                if L >= n_min:
                    pa.update(range(i - L + 1, i + 1))
                    pb.update(range(j - L + 1, j + 1))
        prev = cur
    return pa, pb


def ordre_disposition_blocs(A: list[str], B: list[str], S: set[str], Q: set[str], n_min: int) -> tuple[float, str]:
    """M-18 : ordre et disposition des mots comptés, un mot surveillé ne gardant que ses occurrences prises dans une
    suite commune."""
    pa, pb = positions_suites(A, B, n_min)
    ka = [i for i, f in enumerate(A) if f in S and (f not in Q or i in pa)]
    kb = [j for j, f in enumerate(B) if f in S and (f not in Q or j in pb)]
    if len({A[i] for i in ka}) < 2:
        return 1.0, DISPOSITIONS[0]
    ra, rb = [A[i] for i in ka], [B[j] for j in kb]
    ca, cb = collections.Counter(ra), collections.Counter(rb)
    o = _lcs(ra, rb) / sum(min(ca[f], cb[f]) for f in set(ra) | set(rb))
    g = (ka == list(range(ka[0], ka[-1] + 1))) + (kb == list(range(kb[0], kb[-1] + 1)))
    return o, DISPOSITIONS[2 - g]


def tranche(n_court: int) -> int:
    return next(k for k, (a, b) in enumerate(TRANCHES) if a <= n_court <= b)


def fiche(E, F, i: int, j: int, porte: str, deux: bool, n1: int, Q: set[str], params: dict,
          res: P.PairResult | None = None) -> Fiche:
    A, B = F[i], F[j]
    res = res or P.compare(E[i], E[j], None)
    e0 = sum(1 for _, c in res.matches.values() if c == 0)
    S = compte(A, B, Q, params["porte"]["suite_min"])
    o, disp = ordre_disposition(A, B, S)
    ob, dispb = ordre_disposition_blocs(A, B, S, Q, params["porte"]["suite_min"])
    z = zones(res)
    contenu = []
    for g in z:
        ka = sorted({k for op in g for k in op.a})
        kb = sorted({k for op in g for k in op.b})
        contenu.append(" + ".join(nom_op(op) for op in g) + " : "
                       + (" ".join(A[k] for k in ka) or "Ø") + " → " + (" ".join(B[k] for k in kb) or "Ø"))
    court = min(len(A), len(B))
    nm = params["porte"]["mots_comptes_min"]
    par_suites = n1 >= nm and len(compte(A, B, Q, params["porte"]["suite_min"], fort=True)) < nm
    return Fiche(i, j, porte, deux, niveau(court, params["niveaux"]), len(set(A) & set(B)), len(S), par_suites,
                 [n for _, _, n in res.blocks], o, disp, ob, dispb, len(z), contenu, e0 / max(len(A), len(B)), e0 / court,
                 e0 == court, tranche=tranche(court),
                 pos_a=sorted({k for o in res.ops for k in o.a}), pos_b=sorted({k for o in res.ops for k in o.b}))


def _ouvrir(E, Q: set[str], params: dict) -> list[Fiche]:
    F = [[e.form for e in x] for x in E]
    p1 = porte1(F, Q, params)
    p2 = porte2(F, E, params)
    p3 = porte3(F, E, params) if params["porte"].get("porte3") else {}
    out = []
    for k in sorted(set(p1) | set(p2) | set(p3)):
        if k in p1 or k in p2:
            porte = "1+2" if k in p1 and k in p2 else ("1" if k in p1 else "2")
            res, deux = p2.get(k, (None, False))
        else:                                        # seulement la porte 3 : vue « à vérifier » (M-20)
            porte, res, deux = "3", p3[k], False
        out.append(fiche(E, F, k[0], k[1], porte, deux, p1.get(k, 0), Q, params, res))
    return out


def ouvrir(r: Recensement, params: dict, sourates: set[int] | None = None) -> Portes:
    Q = surveilles(r.textes, params, sourates)
    fiches = _ouvrir([t.seg.els for t in r.textes], Q, params)
    for f in fiches:
        ta, tb = r.textes[f.a], r.textes[f.b]
        f.poids = len(ta.suras) * len(tb.suras)
        f.meme_sourate = bool(set(ta.suras) & set(tb.suras))
    return Portes(Q, fiches)


# ---------------------------------------------------------------- hasard et vues

def vue(fiches: list[Fiche], nom: str, params: dict) -> list[Fiche]:
    """« variation » : portes 1 et 2, au moins `variation_degre_min` de mots identiques ; « formule » : portes 1 et 2,
    en dessous ; « a_verifier » : les paires de la seule porte 3 (M-20)."""
    return [f for f in fiches if nom_vue(f, params) == nom]


VUES = ("variation", "formule", "a_verifier")


def nom_vue(f: Fiche, params: dict) -> str:
    if f.porte == "3":
        return "a_verifier"
    return "variation" if f.degre >= params["vues"]["variation_degre_min"] else "formule"


def _comptes(fiches: list[Fiche], params: dict) -> dict:
    c = collections.Counter()
    for f in fiches:
        c[("porte", f.porte, f.tranche)] += 1
        c[("vue", nom_vue(f, params))] += 1
        c[("degre", min(int(f.degre * 4), 3))] += 1
        if f.deux_zones and f.porte == "2":
            c[("deux_zones",)] += 1
        if f.par_suites_surveillees:
            c[("par_suites",)] += 1
        c[("total",)] += 1
    return c


def hasard(r: Recensement, portes: Portes, params: dict) -> dict:
    """Le même calcul sur des textes aux mots mélangés entre textes, longueurs gardées ; les mots surveillés
    restent ceux du texte réel. Rend, pour chaque case (porte, tranche), vue, quart de degré et marque :
    le réel, la moyenne du hasard, son minimum et son maximum."""
    h = params["hasard"]
    rng = random.Random(h["graine"])
    types = [t.seg.els for t in r.textes]
    pool = [e for t in types for e in t]
    tirages = []
    for _ in range(h["tirages"]):
        rng.shuffle(pool)
        pos, mel = 0, []
        for t in types:
            mel.append(pool[pos:pos + len(t)])
            pos += len(t)
        tirages.append(_comptes(_ouvrir(mel, portes.surveilles, params), params))
    reel = _comptes(portes.fiches, params)
    cles = sorted(set(reel) | {k for t in tirages for k in t}, key=str)
    out = {}
    for k in cles:
        v = [t[k] for t in tirages]
        out["|".join(map(str, k))] = {"reel": reel[k], "moyenne": sum(v) / len(v), "min": min(v), "max": max(v)}
    return out


def noter_hasard(portes: Portes, has: dict) -> None:
    """Chaque fiche reçoit la part du hasard dans sa case (porte, tranche)."""
    for f in portes.fiches:
        x = has.get(f"porte|{f.porte}|{f.tranche}")
        f.hasard = x["moyenne"] / x["reel"] if x and x["reel"] else None


def critere_deux_zones(has: dict, params: dict) -> tuple[float, bool]:
    """Décision 3 (M-16) : les paires entrées seulement par deux zones restent si leur hasard ≤ le maximum fixé."""
    x = has.get("deux_zones")
    if not x or not x["reel"]:
        return 0.0, True
    t = x["moyenne"] / x["reel"]
    return t, t <= params["porte"]["porte2_deux_zones_hasard_max"]


def resume(portes: Portes, has: dict, params: dict) -> dict:
    fs = portes.fiches
    c = collections.Counter
    return {
        "surveilles": len(portes.surveilles), "fiches": len(fs),
        "porte": dict(c(f.porte for f in fs)), "niveau": dict(c(f.niveau for f in fs)),
        "deux_zones": sum(f.deux_zones for f in fs), "par_suites_surveillees": sum(f.par_suites_surveillees for f in fs),
        "inclusions": sum(f.inclusion for f in fs),
        "disposition": dict(c(f.disposition for f in fs)),
        "disposition_blocs": dict(c(f.disposition_blocs for f in fs)),
        "ordre_different": sum(f.ordre < 1 for f in fs), "ordre_different_blocs": sum(f.ordre_blocs < 1 for f in fs),
        "vue_variation": len(vue(fs, "variation", params)), "vue_formule": len(vue(fs, "formule", params)),
        "vue_a_verifier": len(vue(fs, "a_verifier", params)),
        "zones_variation": dict(sorted(c(min(f.zones, 4) for f in vue(fs, "variation", params)).items())),
        "hasard_total": has.get("total", {}).get("moyenne"),
    }


def table_fiches(r: Recensement, portes: Portes) -> "pd.DataFrame":
    import pandas as pd
    prefix = "S" if r.decoupage == "souple" else "V"
    rows = []
    for n, f in enumerate(portes.fiches, 1):
        ta, tb = r.textes[f.a], r.textes[f.b]
        rows.append({
            "id": f"{prefix}{n:05d}", "porte": f.porte, "niveau": f.niveau, "deux_zones": f.deux_zones,
            "texte_a": " ".join(ta.forms), "refs_a": " ".join(ta.refs), "texte_b": " ".join(tb.forms),
            "refs_b": " ".join(tb.refs), "mots_communs": f.mots_communs, "mots_comptes": f.mots_comptes,
            "par_suites_surveillees": f.par_suites_surveillees, "suites": " ".join(map(str, f.suites)),
            "ordre": round(f.ordre, 3), "disposition": f.disposition,
            "ordre_blocs": round(f.ordre_blocs, 3), "disposition_blocs": f.disposition_blocs, "zones": f.zones, "contenu": " | ".join(f.contenu),
            "degre": round(f.degre, 3), "degre_court": round(f.degre_court, 3), "inclusion": f.inclusion,
            "poids": f.poids, "meme_sourate": f.meme_sourate, "tranche": NOMS_TRANCHES[f.tranche],
            "hasard_tranche": None if f.hasard is None else round(f.hasard, 4),
        })
    return pd.DataFrame(rows)

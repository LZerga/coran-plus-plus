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
- M-46 (décision de l'auteur) : **l'échelle** : après les portes par formes, une paire entre par la porte « bases »
  quand ses mots alignés identiques ou de même base (une lettre, un pronom ou une terminaison) font la moitié du plus long texte, sinon
  par la porte « racines » en comptant aussi les mots de même racine (autre base) ; **M-03 assouplie** : deux textes de
  2 ou 3 cases à une seule zone, avec au moins 2 mots identiques dont un mot non surveillé, entrent par la porte
  « courte » ; M-117 : cette porte est fondue dans la porte 2, « une zone » : quand le plus court texte a 2 ou 3 cases,
  2 mots identiques dont un non surveillé et la moitié du plus long texte identique ; chaque fiche porte sa **composition** (mots identiques, de même base, de même racine).

Un mot commun est une forme identique (تطابق, E0) ; une forme répétée compte une fois. Les zones sont comptées
« milieu » (M-11) : un ajout ou un retrait collé à un autre changement fait une seule zone ; deux remplacements
sur deux cases voisines restent deux zones.
"""

from __future__ import annotations

import collections
import json
import random
from dataclasses import dataclass, field

import numpy as np

from . import pairs as P
from .chemins import ETUDE_DIR
from .recensement import Recensement, niveau, nom_op

DISPOSITIONS = ("groupés dans les deux", "dispersés dans un seul", "dispersés dans les deux")
TRANCHES = [(4, 4), (5, 5), (6, 6), (7, 10), (11, 10_000), (2, 3)]   # longueur du plus court texte (2–3 : M-46)
NOMS_TRANCHES = ["4", "5", "6", "7–10", "11 +", "2–3"]
JUGEMENTS = ETUDE_DIR / "jugements_dehors.json"
MOULES = ETUDE_DIR / "jugements_moules.json"      # M-139 : le même moule, deux textes déjà au registre, jamais mis en paire
AUTRES = ETUDE_DIR / "jugements_autres.json"      # M-140 : ses « oui » de la page « D'autres متشابهات »
MANQUANTES = ETUDE_DIR / "jugements_manquantes.json"      # M-142, M-144 : ses réponses de la page « Ce que les portes manquent »
TROIS = ETUDE_DIR / "jugements_trois.json"                # M-146 : les paires de trois mots, au registre ou dans « Formules »
DERNIERS = ETUDE_DIR / "jugements_derniers.json"          # M-151 : ses réponses de la dernière recherche : registre, « Formules » ou cas limite ; segments et versets
RESTES = ETUDE_DIR / "jugements_restes.json"              # M-152 : les questions que l'auteur n'a pas lues, rangées par la règle de M-151 : « Formules » ou cas limite
JUGEE = "jugée"                        # M-138 : une paire que l'auteur a fait entrer lui-même (`jugements_dehors.json`)
PORTES = ("1", "2", "1+2", "3", "bases", "racines", JUGEE)          # M-117 : la porte « courte » est fondue dans la porte 2
ECHELLE = ("bases", "racines")          # M-46 : leurs paires vont dans la vue « variation »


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
    composition: dict = field(default_factory=dict)   # M-46 : mots alignés identiques, de même base, de même racine
    tachabuh: list[str] = field(default_factory=list)  # M-46 : « a → b (base | racine) », mots alignés non identiques
    structure: bool = False         # M-113 : aucun mot plein commun : une structure de حروف, pas une paire de mots
    relue: bool = True              # M-111 : la paire passe aussi la porte relue sans les حروف non ancrés
    court: bool = False             # M-117 : porte « une zone », le plus court texte a 2 ou 3 cases (ancienne porte courte)
    court_long: bool = False        # M-117 : … face à un texte plus long : un pont, qui ne construit pas les familles
    commune: bool = False           # M-126 : porte « bases » ou « racines », atteinte seulement avec la base commune
    lecture: str = ""               # M-109 : « sans حروف » si seule la porte relue sans les حروف non ancrés la fait entrer


@dataclass
class Portes:
    surveilles: set[str]
    fiches: list[Fiche] = field(default_factory=list)
    surveilles_ecritures: dict = field(default_factory=dict)   # M-46 : mots surveillés sur les bases, les racines
    structures: list = field(default_factory=list)            # M-113 : les structures de حروف, hors des paires


def ecriture(e, nom: str) -> str:
    """M-46 : un mot écrit par sa base, ou par sa racine quand il en a une (sinon sa forme). M-126 : « bases_ecrites » est
    la base telle qu'annotée ; elle ne sert qu'à trouver des candidats (réunies, des bases deviennent des mots surveillés)."""
    if nom == "bases_ecrites":
        return e.ecrite or e.base
    return e.base if nom == "bases" else (e.root or e.form)


def surveilles_ecriture(textes, params: dict, nom: str, sourates: set[int] | None = None) -> set[str]:
    """Comme `surveilles`, sur l'écriture par bases ou par racines."""
    sorte = collections.defaultdict(set)
    for t in textes:
        for e in t.seg.els:
            sorte[ecriture(e, nom)].add(e.kind)
    sans = {f for f, k in sorte.items() if k == {"harf"}}
    base = textes if sourates is None else [t for t in textes if set(t.suras) & sourates]
    df = collections.Counter(f for t in base for f in {ecriture(e, nom) for e in t.seg.els})
    return sans | {f for f, c in df.items() if c >= params["porte"]["frequent"] * len(base)}


def composition(res: P.PairResult, A: list[str], B: list[str]) -> tuple[dict, list[str]]:
    """M-46 : les mots alignés identiques (E0), de même base (E1, E2), de même racine (E3), et la liste des mots
    alignés non identiques."""
    c = {"identiques": 0, "base": 0, "racine": 0}
    t = []
    for i, (j, k) in sorted(res.matches.items()):
        if k == 0:
            c["identiques"] += 1
        elif k in (1, 2, 3):
            nat = "base" if k in (1, 2) else "racine"
            c[nat] += 1
            t.append(f"{A[i]} → {B[j]} ({nat})")
    return c, t


def composition_txt(c: dict) -> str:
    out = [f"{c.get('identiques', 0)} identique(s)"]
    if c.get("base"):
        out.append(f"{c['base']} par base")
    if c.get("racine"):
        out.append(f"{c['racine']} par racine")
    return ", ".join(out)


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


def porte_echelle(E, F, dans: set, Qs: dict, params: dict, communes: set | None = None) -> dict[tuple[int, int], tuple[str, P.PairResult]]:
    """M-46 : candidats de la porte 1 refaite sur les bases et sur les racines ; une paire hors des portes par formes
    entre par « bases » si ses mots identiques et de même base font la moitié du plus long texte, sinon par
    « racines » en comptant aussi les mots de même racine (les deux textes ont au moins 4 cases). `communes` (M-126)
    reçoit les candidats que seule la base commune donne."""
    pp, smin = params["porte"], params["vues"]["variation_degre_min"]
    echelle = pp.get("echelle") or []
    par = {}
    for nom in echelle:
        G = [[ecriture(e, nom) for e in x] for x in E]
        par[nom] = set(porte1(G, Qs[nom], params))
    cand = set().union(*par.values())
    if communes is not None and "bases_ecrites" in par:
        communes |= cand - set().union(*(c for nom, c in par.items() if nom != "bases"))
    out = {}
    for i, j in sorted(cand - dans):
        if min(len(F[i]), len(F[j])) < pp["porte2_court_min"]:
            continue
        res = P.compare(E[i], E[j], None)
        k = collections.Counter(c for _, c in res.matches.values())
        lmax = max(len(F[i]), len(F[j]))
        if "bases" in echelle and k[0] + k[1] + k[2] >= smin * lmax:
            out[(i, j)] = ("bases", res)
        elif "racines" in echelle and k[0] + k[1] + k[2] + k[3] >= smin * lmax:
            out[(i, j)] = ("racines", res)
    return out


def mots_pleins(E) -> set[str]:
    """Les formes à racine, ou nom propre dans l'annotation (la définition des mots épars, M-125 ; des formules, M-135)."""
    from . import huruf as HU
    pos = HU.contexte()[0]
    return {e.form for x in E for e in x if e.root or pos.get(e.ref) == "PN"}


def pleins_de_la_porte(E, params: dict) -> set[str]:
    """M-137 : les mots pleins que la porte « une zone » lit dans une formule ; aucun si le paramètre est faux."""
    return mots_pleins(E) if params["porte"].get("courte_mot_plein") else set()


def tient_une_formule(FA, couples: dict[int, int], pleins: set[str]) -> bool:
    """M-137 : deux mots identiques qui se suivent dans les deux textes, dont un mot plein, même très répandu (la formule de M-135) ;
    la واو seule ne fait pas le second mot. `couples` : {place dans A : place dans B} des mots identiques."""
    return any(couples.get(i + 1) == j + 1 and "و" not in (FA[i], FA[i + 1]) and (FA[i] in pleins or FA[i + 1] in pleins)
               for i, j in couples.items())


def porte_courte(E, F, Q: set[str], params: dict, pleins: set[str] | None = None) -> dict[tuple[int, int], P.PairResult]:
    """La porte « une zone » quand le plus court texte a 2 ou 3 cases (M-46, élargie par M-117) : une seule zone, au moins
    2 mots identiques dont un mot non surveillé, et la moitié du plus long texte identique (`degre_min` ; toujours vrai
    pour deux textes courts : 2 mots sur 3). M-137 : ou deux mots qui se suivent dont un mot plein (`pleins`), même surveillé."""
    pleins = pleins or set()
    nmin, smin = params["porte"]["porte2_court_min"], params["vues"]["variation_degre_min"]
    long_max = int((nmin - 1) / smin) if params["porte"].get("une_zone_long", True) else nmin - 1
    post = collections.defaultdict(set)
    for k, x in enumerate(F):
        if 2 <= len(x) <= long_max:
            for w in set(x):
                if w not in Q or w in pleins:
                    post[w].add(k)
    cand = set()
    for ks in post.values():
        courts = [k for k in ks if len(F[k]) < nmin]
        cand |= {(min(a, b), max(a, b)) for a in courts for b in ks if a != b}
    out = {}
    for a, b in sorted(cand):
        res = P.compare(E[a], E[b], None)
        ident = {i: j for i, (j, c) in res.matches.items() if c == 0}
        if len(ident) >= 2 and len(ident) >= smin * max(len(F[a]), len(F[b])) \
                and (any(F[a][i] not in Q for i in ident) or tient_une_formule(F[a], ident, pleins)) and len(zones(res)) == 1:
            out[(a, b)] = res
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
    comp, tach = composition(res, A, B)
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
                 pos_a=sorted({k for o in res.ops for k in o.a}), pos_b=sorted({k for o in res.ops for k in o.b}),
                 composition=comp, tachabuh=tach)


def _par_base_commune(A, B, params: dict) -> bool:
    """M-126 : sans la base commune, la paire n'aurait pas la moitié de ses mots en commun (l'échelle, M-46)."""
    a, b = P.annotes(A), P.annotes(B)
    if a is None and b is None:
        return False
    res = P.compare(a or A, b or B, None)
    return sum(1 for _, c in res.matches.values() if c <= 3) < params["vues"]["variation_degre_min"] * max(len(A), len(B))


def _ouvrir(E, Q: set[str], params: dict, Qs: dict | None = None) -> list[Fiche]:
    F = [[e.form for e in x] for x in E]
    p1 = porte1(F, Q, params)
    p2 = porte2(F, E, params)
    p3 = porte3(F, E, params) if params["porte"].get("porte3") else {}
    dans = set(p1) | set(p2) | set(p3)
    communes: set[tuple[int, int]] = set()
    pe = porte_echelle(E, F, dans, Qs or {}, params, communes) if params["porte"].get("echelle") else {}
    pc = porte_courte(E, F, Q, params, pleins_de_la_porte(E, params)) if params["porte"].get("courtes") else {}
    out = []
    for k in sorted(set(p1) | set(p2) | set(p3)):
        if k in p1 or k in p2:
            porte = "1+2" if k in p1 and k in p2 else ("1" if k in p1 else "2")
            res, deux = p2.get(k, (None, False))
        else:                                        # seulement la porte 3 : vue « à vérifier » (M-20)
            porte, res, deux = "3", p3[k], False
        out.append(fiche(E, F, k[0], k[1], porte, deux, p1.get(k, 0), Q, params, res))
    for k, (nom, res) in sorted(pe.items()):                       # M-46 : l'échelle
        f = fiche(E, F, k[0], k[1], nom, False, 0, Q, params, res)
        f.commune = k in communes or _par_base_commune(E[k[0]], E[k[1]], params)
        out.append(f)
    for k, res in sorted(pc.items()):                              # M-46 : M-03 assouplie
        if k not in dans and k not in pe:
            f = fiche(E, F, k[0], k[1], "2", False, 0, Q, params, res)     # M-117 : la porte « une zone »
            f.court = True
            f.court_long = max(len(F[k[0]]), len(F[k[1]])) >= params["porte"]["porte2_court_min"]
            out.append(f)
    if params["porte"].get("huruf") in ("A", "B"):                # M-109 : les deux lectures ensemble
        from . import porte_huruf as PH
        deja = {(f.a, f.b) for f in out}
        L = PH.Lecteur(E, Q, Qs or {}, params)
        for f in out:                                              # M-111 : l'ancienne paire passe-t-elle la relue ?
            ps, plein = L.relue(f.a, f.b)
            f.relue = bool(ps - {"court_long"}) and plein
            f.court_long = f.court_long and not f.relue            # prise aussi par une autre porte de la relue : pas un pont
            f.structure = not plein
        for k, (nom, _) in sorted(PH.entrees(E, Q, Qs or {}, params, deja, L).items()):
            f = fiche(E, F, k[0], k[1], "2" if nom in ("courte", "court_long") else nom, False, 0, Q, params)     # lue sur le texte entier
            f.court, f.court_long = nom in ("courte", "court_long"), nom == "court_long"
            f.lecture = PH.LECTURE
            out.append(f)
    return out


def derniers(d: str | None = None, fichier=None) -> list[dict]:
    """M-151 : [une ligne par paire de la dernière recherche, avec sa question], d'un découpage ou des deux."""
    return [p | {"question": x["question"], "titre": x["titre"], "decoupage": x["decoupage"], "reponse": x["reponse"]}
            for x in json.loads((fichier or DERNIERS).read_text(encoding="utf-8")) if d in (None, x["decoupage"]) for p in x["paires"]]


def restes(d: str | None = None) -> list[dict]:
    """M-152 : les mêmes lignes, pour ce que ses règles ont rangé sans lui. Le premier mot de la question dit d'où vient la paire : « deux » (deux mots voisins :
    « Formules »), « coupe » (une suite que la coupe de لَهم a fait voir), « garde » (une vraie paire que l'ancienne coupe seule tenait), « proche » ou le découpage (cas limites)."""
    return derniers(d, RESTES)


def jugees(d: str = "souple") -> set[frozenset]:
    """M-138 à M-151 : les paires que l'auteur a fait entrer ; en versets, seulement par la dernière recherche."""
    fichiers = (JUGEMENTS, MOULES, AUTRES, MANQUANTES, TROIS) if d == "souple" else ()
    return ({frozenset((p["a"], p["b"])) for f in fichiers for x in json.loads(f.read_text(encoding="utf-8")) for p in x["paires"] if p["v"] == "oui"}
            | {frozenset((p["a"], p["b"])) for p in derniers(d) + restes(d) if p["v"] == "oui"})


def par_formule() -> set[frozenset]:
    """M-146, M-151, M-152 : celles de `jugees` qu'une seule partie fixe tient ; elles se lisent dans « Formules », pas au registre."""
    return {frozenset((p["a"], p["b"])) for p in [p for x in json.loads(TROIS.read_text(encoding="utf-8")) for p in x["paires"]] + derniers("souple") + restes("souple") if p["va"] == "formule"}


def ajouter_jugees(r: Recensement, fiches: list[Fiche], paires: set[frozenset], Q: set[str], params: dict) -> list[Fiche]:
    """Les paires que la porte n'a pas, à la fin : aucun numéro ne change. Une structure de حروف acceptée devient une paire. Un texte absent
    (recensement d'une partie du Coran) est passé ; sur tout le Coran, `audit` vérifie qu'aucune ne manque."""
    idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
    ks = {tuple(sorted(idx[t] for t in p)) for p in paires if all(t in idx for t in p)}
    out = [f for f in fiches if not (f.structure and (f.a, f.b) in ks)]
    ks -= {(f.a, f.b) for f in out}
    E = [t.seg.els for t in r.textes]
    F = [[e.form for e in x] for x in E]
    for a, b in sorted(ks):
        f = fiche(E, F, a, b, JUGEE, False, 0, Q, params)
        f.relue = False
        out.append(f)
    return out


def ouvrir(r: Recensement, params: dict, sourates: set[int] | None = None) -> Portes:
    Q = surveilles(r.textes, params, sourates)
    Qs = {nom: surveilles_ecriture(r.textes, params, nom, sourates) for nom in params["porte"].get("echelle") or []}
    fiches = _ouvrir([t.seg.els for t in r.textes], Q, params, Qs)
    if params["porte"].get("jugees") and r.decoupage in ("souple", "aya"):
        fiches = ajouter_jugees(r, fiches, jugees(r.decoupage), Q, params)
    for f in fiches:
        ta, tb = r.textes[f.a], r.textes[f.b]
        f.poids = len(ta.suras) * len(tb.suras)
        f.meme_sourate = bool(set(ta.suras) & set(tb.suras))
    if params["porte"].get("structures_a_part"):                   # M-113 : les structures de حروف quittent les paires
        return Portes(Q, [f for f in fiches if not f.structure], Qs, [f for f in fiches if f.structure])
    return Portes(Q, fiches, Qs)


# ---------------------------------------------------------------- vues

def vue(fiches: list[Fiche], nom: str, params: dict) -> list[Fiche]:
    """« variation » : portes 1 et 2, au moins `variation_degre_min` de mots identiques ; « formule » : portes 1 et 2,
    en dessous ; « a_verifier » : les paires de la seule porte 3 (M-20)."""
    return [f for f in fiches if nom_vue(f, params) == nom]


VUES = ("variation", "formule", "a_verifier")


def vue_familles(fiches: list[Fiche], params: dict) -> list[Fiche]:
    """M-46 : les paires qui construisent les familles, le réseau, les cadres des règles et les classes : la vue
    « variation » sans les paires « bases » et « racines » (des ponts entre familles, montrés à part), sauf si
    `porte.familles_echelle` le demande."""
    v = [f for f in vue(fiches, "variation", params) if f.porte != JUGEE]      # M-138 : des ponts
    if not params["porte"].get("familles_porte3"):                 # M-50 : la porte 3 reste un pont, montré à part
        v = [f for f in v if f.porte != "3"]
    if not params["porte"].get("familles_court_long"):             # M-117 : un texte court et un long : un pont
        v = [f for f in v if not getattr(f, "court_long", False)]
    mode = params["porte"].get("familles_huruf")
    if mode == "relue":                    # M-111 (réponse C) : seules les paires qui passent la porte relue sans حروف
        v = [f for f in v if getattr(f, "relue", True)]
    elif not mode:                         # M-109 (réponse A) : les paires « sans حروف » restent des ponts
        v = [f for f in v if not getattr(f, "lecture", "")]
    return v if params["porte"].get("familles_echelle") else [f for f in v if f.porte not in ("bases", "racines")]


def vue_a_part(fiches: list[Fiche], params: dict) -> list[Fiche]:
    """Les paires de la seule porte 3 qui ne construisent pas les familles : les cadres « à vérifier » des règles (M-24).
    Avec `porte.familles_porte3` faux (M-50), ce sont toutes les paires de la porte 3, même celles de la vue « variation »."""
    if params["porte"].get("familles_porte3"):
        return vue(fiches, "a_verifier", params)
    return [f for f in fiches if f.porte == "3"]


def sous_type_court(f: Fiche) -> str:
    """Sous-type d'une paire par son contenu (M-33) : A5 un mot déplacé, A4 plusieurs changements, A3 ajout ou retrait ;
    « » sinon (A1, A2 : voir `typologie.sous_type_a`)."""
    noms = [z.split(" : ")[0] for z in f.contenu]
    if any("O3" in n for n in noms):
        return "A5"
    if f.zones >= 2:
        return "A4"
    if all(set(op.strip() for op in n.split("+")) <= {"O1"} for n in noms):
        return "A3"
    return ""


def nom_vue(f: Fiche, params: dict) -> str:
    if f.porte == "3":     # M-50 : les sous-types validés à l'aveugle passent dans « variation » (la porte reste « 3 »)
        ok = params["vues"].get("porte3_variation") or ()
        return "variation" if sous_type_court(f) in ok else "a_verifier"
    if f.porte in ECHELLE or getattr(f, "court", False):
        return "variation"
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


def resume(portes: Portes, params: dict) -> dict:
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
    }


def table_tachabuh(r: Recensement, portes: Portes) -> "pd.DataFrame":
    """M-46 : les mots alignés non identiques de toutes les paires, réunis : forme du premier texte, forme du second,
    nature (base ou racine), racine, nombre de paires, portes, exemples. La matière pour l'étude des صيغ."""
    import pandas as pd
    racine = {}
    for t in r.textes:
        for e in t.seg.els:
            racine.setdefault(e.form, e.root or "")
    c = collections.defaultdict(lambda: {"paires": 0, "portes": collections.Counter(), "refs": []})
    for f in portes.fiches:
        ra, rb = r.textes[f.a].refs[0], r.textes[f.b].refs[0]
        for x in f.tachabuh:
            ab, nat = x.rsplit(" (", 1)
            a, b = ab.split(" → ")
            if b < a:
                a, b, ra2, rb2 = b, a, rb, ra
            else:
                ra2, rb2 = ra, rb
            v = c[(a, b, nat.rstrip(")"))]
            v["paires"] += 1
            v["portes"][f.porte] += 1
            if len(v["refs"]) < 6:
                v["refs"].append(f"{ra2}/{rb2}")
    rows = [{"forme_1": a, "forme_2": b, "nature": n, "racine": racine.get(a, ""), "paires": v["paires"],
             "portes": " ".join(f"{p}:{k}" for p, k in v["portes"].most_common()), "exemples": " ".join(v["refs"])}
            for (a, b, n), v in c.items()]
    return pd.DataFrame(rows).sort_values(["paires", "racine"], ascending=[False, True])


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
            "identiques": f.composition.get("identiques", 0), "par_base": f.composition.get("base", 0),
            "par_racine": f.composition.get("racine", 0), "composition": composition_txt(f.composition),
            "mots_tachabuh": " | ".join(f.tachabuh), "lecture": f.lecture, "commune": f.commune,
            "relue": f.relue, "court": f.court, "court_long": f.court_long,
        })
    return pd.DataFrame(rows)

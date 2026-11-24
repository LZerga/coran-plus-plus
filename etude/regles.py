"""Lot 3, première partie : cases, liberté, liens (JOURNAL M-21 à M-23).

Pour chaque cadre du lot 2 bis (formes fixes dans l'ordre, cherchées dans tout le Coran) :
- **lignes** : un texte qui porte le cadre compte une fois par sourate (M-04) ; contexte pris sur sa première
  occurrence dans la sourate : clôture (le segment finit-il le verset ?) et rime (dernière lettre du verset) ;
- **cases** : le mot avant la première forme fixe, chaque écart entre deux formes fixes qui peut contenir des mots,
  le mot après la dernière forme fixe, le dernier mot du texte s'il vient plus loin ; un **point de choix** est une
  case qui a au moins deux remplissages ; sa **liberté** est l'entropie de ses remplissages, en bits ;
- **liens** : entre deux points de choix, ou entre un point de choix et la clôture ou la rime. Statistique G ;
  contrôle principal : remplissages échangés entre les lignes du cadre ; second contrôle : échanges seulement entre
  lignes de la même sourate. Test sur la moitié A des sourates, correction sur tout le catalogue
  (Benjamini-Hochberg), confirmation sur la moitié B.
Rien n'est effacé (M-22) : chaque lien a un statut — « pas assez de cas », « observé » (non distinct du hasard),
« au-dessus du hasard », « confirmé ». La fiche de règle décrit la combinaison la plus sur-représentée ; elle ne
dit jamais ce qu'un choix signifie.
"""

from __future__ import annotations

import collections
import math
import random
from dataclasses import dataclass, field

import numpy as np

from . import corpus as C
from . import pairs as P
from . import variations as V
from .groupes import Cadre, Etage2, chercher_cadre, index_formes
from .recensement import Recensement

CONTEXTES = ("clôture", "rime")


def moities(params: dict) -> tuple[set[int], set[int]]:
    a = set(random.Random(params["regles"]["moitie_graine"]).sample(range(1, 115), 57))
    return a, set(range(1, 115)) - a


# ---------------------------------------------------------------- cases

def place(forms: list[str], cad: Cadre) -> list[int] | None:
    """Positions des formes fixes du cadre dans le texte (la première suite qui respecte les écarts), ou None."""
    n = len(cad.formes)

    def suite(i: int, pos: int) -> list[int] | None:
        if i == n:
            return []
        for p in range(pos + 1, min(pos + 2 + cad.ecarts[i - 1], len(forms))):
            if forms[p] == cad.formes[i]:
                reste = suite(i + 1, p)
                if reste is not None:
                    return [p] + reste
        return None
    for p, f in enumerate(forms):
        if f == cad.formes[0]:
            reste = suite(1, p)
            if reste is not None:
                return [p] + reste
    return None


def noms_cases(cad: Cadre) -> list[str]:
    return ["avant"] + [f"écart {i}" for i, e in enumerate(cad.ecarts, 1) if e > 0] + ["après", "fin"]


def remplissages(forms: list[str], cad: Cadre, pos: list[int]) -> dict[str, str]:
    out = {"avant": forms[pos[0] - 1] if pos[0] > 0 else "^"}
    for i, e in enumerate(cad.ecarts, 1):
        if e > 0:
            out[f"écart {i}"] = " ".join(forms[pos[i - 1] + 1:pos[i]]) or "Ø"
    last = pos[-1]
    out["après"] = forms[last + 1] if last + 1 < len(forms) else "$"
    out["fin"] = forms[-1] if len(forms) - 1 > last + 1 else "Ø"
    return out


def liberte(valeurs: list[str]) -> float:
    c = collections.Counter(valeurs)
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0.0


# ---------------------------------------------------------------- test d'un lien

def _g(x: np.ndarray, y: np.ndarray, nx: int, ny: int) -> float:
    t = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float)
    e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum()
    m = t > 0
    return float(2 * (t[m] * np.log(t[m] / e[m])).sum())


def _combis(x: np.ndarray, y: np.ndarray, ny: int) -> int:
    return len(np.unique(x * ny + y))


def test_lien(x: np.ndarray, y: np.ndarray, strates: np.ndarray | None, n_perm: int, rng) -> dict:
    """G observé et valeur p par permutation des remplissages de y (dans les strates si elles sont données) ; et la
    raréfaction (M-24) : part des tirages qui écrivent aussi peu de combinaisons, ou moins, que le texte.
    Les tirages sont faits par paquets : une permutation garde les marges de la table, donc les effectifs attendus
    sont les mêmes pour tous les tirages (calcul identique, plus rapide)."""
    nx, ny = int(x.max()) + 1, int(y.max()) + 1
    n = len(y)
    obs, oc = _g(x, y, nx, ny), _combis(x, y, ny)
    rx = np.bincount(x, minlength=nx).astype(float)
    cy = np.bincount(y, minlength=ny).astype(float)
    attendu = (rx[:, None] * cy[None, :] / n).ravel()
    lot = max(1, min(2000, 2_000_000 // n))
    base = None if strates is None else np.lexsort((np.arange(n), strates))
    ge = le = 0
    fait = 0
    while fait < n_perm:
        k = min(lot, n_perm - fait)
        r_ = rng.random((k, n))
        if strates is None:
            y2 = y[np.argsort(r_, axis=1)]
        else:
            perm = np.lexsort((r_, np.broadcast_to(strates, (k, n))), axis=-1)
            y2 = np.empty((k, n), dtype=y.dtype)
            y2[:, base] = y[perm]
        # seules les combinaisons écrites comptent : G = 2 Σ c ln(c / attendu) sur les cases non vides
        codes = (x[None, :] * ny + y2) + (np.arange(k)[:, None] * (nx * ny))
        u, c = np.unique(codes.ravel(), return_counts=True)
        ligne, case = u // (nx * ny), u % (nx * ny)
        g = 2 * np.bincount(ligne, weights=c * np.log(c / attendu[case]), minlength=k)
        ge += int((g >= obs - 1e-9).sum())
        le += int((np.bincount(ligne, minlength=k) <= oc).sum())
        fait += k
    return {"g": obs, "p": (ge + 1) / (n_perm + 1), "p_raref": (le + 1) / (n_perm + 1),
            "coins_manquants": len(np.unique(x)) * len(np.unique(y)) - oc}


def _bh(ps: list[float]) -> list[float]:
    n = len(ps)
    ordre = sorted(range(n), key=lambda i: ps[i])
    q = [0.0] * n
    m = 1.0
    for rang in range(n, 0, -1):
        i = ordre[rang - 1]
        m = min(m, ps[i] * n / rang)
        q[i] = m
    return q


# ---------------------------------------------------------------- l'étage 3

@dataclass
class Ligne:
    texte: int
    sourate: int
    ref: str
    cloture: str           # "fin de verset" ou "dans le verset"
    rime: str
    cases: dict[str, str]


@dataclass
class Case:
    cadre: str
    nom: str
    remplissages: dict[str, int]       # remplissage -> lignes
    textes: list[int]
    n_lignes: int
    liberte: float

    @property
    def point_de_choix(self) -> bool:
        return len(self.remplissages) >= 2


@dataclass
class Regle:
    cadre: str
    x: str
    y: str
    n_a: int
    n_b: int
    g_a: float | None = None
    p_a: float | None = None
    p_a_sourate: float | None = None
    q_a: float | None = None
    p_b: float | None = None
    statut: str = "pas assez de cas"
    combinaison: tuple[str, str] | None = None
    suivent: list[str] = field(default_factory=list)       # références des lignes qui suivent la combinaison
    exceptions: list[str] = field(default_factory=list)    # x porte a, y ne porte pas b
    construction: bool = False   # lien avec la rime forcé : la case porte le dernier mot du verset (M-23)
    source: str = "variation"    # cadre venu de la vue « variation » / lot 2 bis, ou de la vue « à vérifier » (M-24)
    statut_avec: str = "pas assez de cas"     # statut quand la correction porte aussi sur les cadres « à vérifier »
    coins_manquants: int | None = None        # combinaisons possibles jamais écrites (moitié A)
    p_raref_a: float | None = None
    q_raref_a: float | None = None
    p_raref_b: float | None = None
    statut_raref: str = "pas assez de cas"
    grammaire: bool = False      # « la grammaire décide » (M-12, M-25) : marque, pas filtre
    # M-40 (mode tikrar) : des comptes sur le Coran entier, le hasard en marque
    quand_x: int = 0             # lignes où x porte a
    part: float | None = None    # suivent / quand_x
    part_cadre: float | None = None   # lignes où y porte b / lignes du lien
    sourates: int = 0            # sourates des lignes qui suivent
    marque_hasard: bool = False  # au-delà du hasard après correction (marque, jamais filtre)
    # M-44 : b dans tout le Coran
    b_coran: int | None = None   # occurrences de b dans le Coran (None : remplissage vide ou bord)
    suivent_occ: int = 0         # occurrences des lignes qui suivent (répétitions dans une sourate comprises)
    part_coran: float | None = None   # suivent_occ / b_coran


@dataclass
class Etage3:
    moitie_a: set[int]
    lignes: dict[str, list[Ligne]]
    cases: list[Case]
    regles: list[Regle]


def _derniere_lettre(forme: str) -> str:
    lettres = [c for c in forme if "ء" <= c <= "ي"]
    return lettres[-1] if lettres else ""


def occurrences(units, r: Recensement) -> dict[int, list[tuple[str, bool]]]:
    """Pour chaque texte : (référence du verset, le segment finit-il le verset ?) de chaque occurrence."""
    cle = {tuple(t.forms): k for k, t in enumerate(r.textes)}
    occ = collections.defaultdict(list)
    for s in V.load_segments(units, r.decoupage):
        k = cle.get(tuple(e.form for e in s.els))
        if k is not None and s.els:
            occ[k].append((s.els[0].ref.rsplit(":", 1)[0], bool(s.aya_end)))
    return occ


def rimes_casuelles(units) -> dict[str, bool]:
    """M-27 : la rime vient-elle de la terminaison de l'accusatif ? Dernier mot du verset à l'accusatif, indéfini,
    sans pronom, dont la forme ne dépasse la base que d'une lettre (l'alif du tanwin)."""
    u = units[~units.basmala]
    out = {}
    for row in u.groupby(["sura", "aya"]).tail(1).itertuples():
        feats = C.stem_feats(row.ann_feats or "")
        ext = row.form[len(row.base):] if row.form.startswith(row.base) else ""
        lettres = [c for c in ext if "ء" <= c <= "ي"]
        out[f"{row.sura}:{row.aya}"] = bool("ACC" in feats and "INDEF" in feats and not row.has_pron and len(lettres) == 1)
    return out


def rimes(units) -> dict[str, str]:
    return {s.els[0].ref.rsplit(":", 1)[0]: _derniere_lettre(s.els[-1].form)
            for s in V.load_segments(units, "aya") if s.els}


def _lignes(r: Recensement, cad: Cadre, textes: list[int], occ, rime) -> list[Ligne]:
    out = []
    for k in textes:
        pos = place(r.textes[k].forms, cad)
        if pos is None:
            continue
        cases = remplissages(r.textes[k].forms, cad, pos)
        vues = set()
        for ref, fin in occ.get(k, []):
            s = int(ref.split(":")[0])
            if s in vues:
                continue
            vues.add(s)
            out.append(Ligne(k, s, ref, "fin de verset" if fin else "dans le verset", rime.get(ref, ""), cases))
    return out


def _valeur(l: Ligne, nom: str) -> str:
    if nom == "clôture":
        return l.cloture
    if nom == "rime":
        return l.rime
    return l.cases[nom]


GRAMMAIRE = ("NOM", "ACC", "GEN", "MOOD:IND", "MOOD:SUBJ", "MOOD:JUS")


def infos_grammaire(units) -> dict[str, set[tuple[str, str]]]:
    """Pour chaque forme : ses couples (base, cas ou mode du radical), lus par `stem_feats` (Q59)."""
    out = collections.defaultdict(set)
    for f, b, a in zip(units["form"], units["base"], units["ann_feats"].fillna("")):
        for x in C.stem_feats(a):
            if x in GRAMMAIRE:
                out[f].add((b, x))
    return out


def variantes_grammaticales(r1: str, r2: str, info) -> bool:
    """Deux remplissages ne diffèrent que par un mot, de même base et de cas ou de mode différents (M-25)."""
    m1, m2 = r1.split(), r2.split()
    if len(m1) != len(m2) or r1 == r2:
        return False
    diff = [(a, b) for a, b in zip(m1, m2) if a != b]
    if len(diff) != 1:
        return False
    a, b = diff[0]
    commun = next((k for k, (u, v) in enumerate(zip(a, b)) if u != v), min(len(a), len(b)))
    if commun < max(len(a), len(b)) - 2:              # seule la fin du mot change (la terminaison, M-25)
        return False
    ia, ib = info.get(a, set()), info.get(b, set())
    return any(ba == bb and ga != gb for ba, ga in ia for bb, gb in ib)


def lignes_du_lien(lignes: list[Ligne], x: str, y: str) -> list[Ligne]:
    """« après » et « fin » ne sont pas indépendantes par construction : quand le cadre finit le texte, « fin » est
    vide. Pour ce couple, seules les lignes qui ont un mot dans les deux cases comptent (M-23)."""
    if {x, y} == {"après", "fin"}:
        return [l for l in lignes if l.cases["fin"] != "Ø" and l.cases["après"] != "$"]
    return lignes


def _code(vals: list[str]) -> tuple[np.ndarray, list[str]]:
    niv = sorted(set(vals))
    idx = {v: i for i, v in enumerate(niv)}
    return np.array([idx[v] for v in vals]), niv


def _combinaison(lignes: list[Ligne], x: str, y: str) -> tuple[str, str]:
    """La combinaison (a, b) la plus sur-représentée (observé − attendu), à égalité la plus fréquente."""
    xs, ys = [_valeur(l, x) for l in lignes], [_valeur(l, y) for l in lignes]
    n = len(lignes)
    cx, cy, cxy = collections.Counter(xs), collections.Counter(ys), collections.Counter(zip(xs, ys))
    return max(cxy, key=lambda ab: (cxy[ab] - cx[ab[0]] * cy[ab[1]] / n, cxy[ab], ab))


def _sur_represente(lignes: list[Ligne], x: str, y: str, ab: tuple[str, str]) -> bool:
    xs, ys = [_valeur(l, x) for l in lignes], [_valeur(l, y) for l in lignes]
    n = len(lignes)
    obs = sum(1 for u, v in zip(xs, ys) if (u, v) == ab)
    return n > 0 and obs > xs.count(ab[0]) * ys.count(ab[1]) / n


def cadre_de_fleche(A, B) -> Cadre | None:
    """Le cadre d'une paire à une seule zone : ses mots identiques (E0) dans l'ordre du premier texte ; l'écart à la
    place de la zone est la plus longue des deux zones (M-23)."""
    res = P.compare(A, B, None)
    paires = sorted((i, j) for i, (j, c) in res.matches.items() if c == 0)
    if not paires:
        return None
    formes = tuple(A[i].form for i, _ in paires)
    ecarts = tuple(max(i1 - i0 - 1, j1 - j0 - 1) for (i0, j0), (i1, j1) in zip(paires, paires[1:]))
    return Cadre(formes, ecarts)


def cadres_des_fleches(r: Recensement, fiches, params: dict) -> list[tuple[Cadre, list[int]]]:
    """Les cadres des paires à une zone (vue « variation »), cherchés dans tout le Coran, sans doublon."""
    vus = {}
    for f in fiches:
        if f.zones != 1:
            continue
        cad = cadre_de_fleche(r.textes[f.a].seg.els, r.textes[f.b].seg.els)
        if cad and len(cad.formes) >= params["groupes"]["cadre_min"] and cad not in vus:
            vus[cad] = None
    formes = [t.forms for t in r.textes]
    idx = index_formes(formes)
    return [(cad, chercher_cadre(formes, idx, cad)) for cad in vus]


def etage3(units, r: Recensement, e: Etage2, params: dict, fiches=None, fiches_av=None, mode: str | None = None) -> Etage3:
    """`fiches` : la vue « variation » ; ses paires à une zone donnent les cadres des flèches (M-23), ajoutés aux
    cadres du lot 2 bis. `fiches_av` : la vue « à vérifier » ; ses cadres sont marqués « à vérifier » (M-24)."""
    tous = [(ct.cadre, ct.textes, "variation") for ct in e.cadres]
    deja = {c for c, _, _ in tous}
    for fs, src in ((fiches, "variation"), (fiches_av, "à vérifier")):
        for c, tx in (cadres_des_fleches(r, fs, params) if fs else []):
            if c not in deja:
                deja.add(c)
                tous.append((c, tx, src))
    return analyser(units, r, tous, params, mode)


_CACHE: dict = {}
_CORAN: dict = {}           # M-44 : comptes dans tout le Coran, par découpage


def _suivre(g: "Regle", tout: list[Ligne], r: Recensement, info, casuelle) -> list[Ligne]:
    """La combinaison la plus sur-représentée, les lignes qui la suivent et les exceptions, les marques (M-23, M-25,
    M-27). Rend les lignes qui suivent."""
    x, y = g.x, g.y
    g.combinaison = _combinaison(tout, x, y)
    a_, b_ = g.combinaison
    suivent = []
    for l in tout:
        if _valeur(l, x) == a_:
            (g.suivent if _valeur(l, y) == b_ else g.exceptions).append(l.ref)
            if _valeur(l, y) == b_:
                suivent.append(l)
    for case, v in ((x, a_), (y, b_)):          # M-25 : la combinaison touche-t-elle une variante grammaticale ?
        if case in CONTEXTES:
            continue
        autres = {_valeur(l, case) for l in tout}
        if any(variantes_grammaticales(v, w, info) for w in autres):
            g.grammaire = True
    if y == "rime" and suivent and all(casuelle.get(l.ref) for l in suivent):
        g.grammaire = True                       # M-27 : la rime vient de la terminaison de l'accusatif
    if y == "rime" and suivent:
        # la rime est la dernière lettre du verset ; si la case porte ce dernier mot (« $ » : le cadre finit le
        # texte ; ou la case est le dernier mot du texte) et que le segment finit le verset, le lien est forcé
        g.construction = all(l.cloture == "fin de verset" and x in ("après", "fin") and
                             (a_ == "$" or a_ == r.textes[l.texte].forms[-1]) for l in suivent)
    return suivent


def comptes_coran(units, decoupage: str) -> collections.Counter:
    """M-44 : occurrences dans tout le Coran des suites de 1 à 4 formes (dans les segments du découpage), des clôtures
    (segments) et des rimes (versets)."""
    c = collections.Counter()
    for s in V.load_segments(units, decoupage):
        f = [e.form for e in s.els]
        for n in range(1, 5):
            for i in range(len(f) - n + 1):
                c[" ".join(f[i:i + n])] += 1
        c["\0clôture:" + ("fin de verset" if s.aya_end else "dans le verset")] += 1
    for lettre in rimes(units).values():
        c["\0rime:" + lettre] += 1
    return c


def b_dans_coran(c: collections.Counter, y: str, b: str) -> int | None:
    if y in CONTEXTES:
        return c.get(f"\0{y}:{b}") or None
    if b in ("Ø", "^", "$", "") or len(b.split()) > 4:
        return None
    return c.get(b) or None


def _lien_tikrar(g: "Regle", tout: list[Ligne], r: Recensement, info, casuelle, pr: dict, rng,
                 coran=None, occ=None) -> None:
    """M-40 : des comptes sur toutes les lignes du lien ; une étiquette de lecture ; le hasard en marque.
    M-44 : b dans tout le Coran."""
    if not tout:
        return
    suivent = _suivre(g, tout, r, info, casuelle)
    b_ = g.combinaison[1]
    if coran is not None:
        g.b_coran = b_dans_coran(coran, g.y, b_)
        g.suivent_occ = sum(sum(int(ref.split(":")[0]) == l.sourate for ref, _ in occ.get(l.texte, [])) for l in suivent)
        g.part_coran = g.suivent_occ / g.b_coran if g.b_coran else None
    g.quand_x = len(g.suivent) + len(g.exceptions)
    g.part = len(g.suivent) / g.quand_x if g.quand_x else None
    g.part_cadre = sum(_valeur(l, g.y) == b_ for l in tout) / len(tout)
    g.sourates = len({l.sourate for l in suivent})
    xs, ys = [_valeur(l, g.x) for l in tout], [_valeur(l, g.y) for l in tout]
    if g.quand_x < pr["lignes_min"] or len(set(xs)) < 2 or len(set(ys)) < 2:
        return
    ix, _ = _code(xs)
    iy, _ = _code(ys)
    t = test_lien(ix, iy, None, pr["permutations"], rng)
    if t["p"] <= 2 / (pr["permutations"] + 1):                       # plancher : refait plus finement (M-23)
        t = test_lien(ix, iy, None, pr["permutations_fines"], rng)
    g.g_a, g.p_a, g.coins_manquants = t["g"], t["p"], t["coins_manquants"]
    g.statut = "toujours" if not g.exceptions else "le plus souvent" if g.part >= pr["souvent_min"] else "parfois"


def analyser(units, r: Recensement, tous: list[tuple[Cadre, list[int], str]], params: dict,
             mode: str | None = None) -> Etage3:
    """Le cœur des lots 3 et 4 : pour chaque (cadre, textes qui le portent, source), lignes, cases, liens, statuts.
    `mode` : « tikrar » (M-40, Coran entier, comptes, hasard en marque) ou « test » (moitiés A / B, avant M-40)."""
    pr = params["regles"]
    mode = mode or pr.get("mode", "test")
    a_set, b_set = moities(params)
    cle = (id(units), r.decoupage)
    if cle not in _CACHE:                       # lus une fois par découpage (lots 3 et 4)
        _CACHE[cle] = (occurrences(units, r), rimes(units), infos_grammaire(units), rimes_casuelles(units))
    occ, rime, info, casuelle = _CACHE[cle]
    if cle not in _CORAN:
        _CORAN[cle] = comptes_coran(units, r.decoupage)
    rng = np.random.default_rng(pr["moitie_graine"])
    lignes_par_cadre, cases, regles = {}, [], []
    for cad, textes, source in tous:
        nom_cadre = str(cad)
        if nom_cadre in lignes_par_cadre:
            continue
        lignes = _lignes(r, cad, textes, occ, rime)
        lignes_par_cadre[nom_cadre] = lignes
        if not lignes:
            continue
        choix = []
        for nom in noms_cases(cad):
            vals = [l.cases[nom] for l in lignes]
            c = Case(nom_cadre, nom, dict(collections.Counter(vals).most_common()), sorted({l.texte for l in lignes}),
                     len(lignes), liberte(vals))
            cases.append(c)
            if c.point_de_choix:
                choix.append(nom)
        paires = [(x, y) for i, x in enumerate(choix) for y in choix[i + 1:]] + [(x, c) for x in choix for c in CONTEXTES]
        for x, y in paires:
            tout = lignes_du_lien(lignes, x, y)
            if mode == "tikrar":
                g = Regle(nom_cadre, x, y, len(tout), 0, source=source)
                _lien_tikrar(g, tout, r, info, casuelle, pr, rng, _CORAN[cle], occ)
                regles.append(g)
                continue
            la = [l for l in tout if l.sourate in a_set]
            lb = [l for l in tout if l.sourate in b_set]
            g = Regle(nom_cadre, x, y, len(la), len(lb), source=source)
            xa, ya = [_valeur(l, x) for l in la], [_valeur(l, y) for l in la]
            if len(la) >= pr["lignes_min"] and len(set(xa)) >= 2 and len(set(ya)) >= 2:
                ix, _ = _code(xa)
                iy, _ = _code(ya)
                t = test_lien(ix, iy, None, pr["permutations"], rng)
                if min(t["p"], t["p_raref"]) <= 2 / (pr["permutations"] + 1):   # plancher : refait plus finement (M-23)
                    t = test_lien(ix, iy, None, pr["permutations_fines"], rng)
                g.g_a, g.p_a = t["g"], t["p"]
                g.p_raref_a, g.coins_manquants = t["p_raref"], t["coins_manquants"]
                st = np.array([l.sourate for l in la])
                if any(c >= 2 for c in collections.Counter(st.tolist()).values()):
                    ps = test_lien(ix, iy, st, pr["permutations"], rng)["p"]
                    if ps <= 2 / (pr["permutations"] + 1):
                        ps = test_lien(ix, iy, st, pr["permutations_fines"], rng)["p"]
                    g.p_a_sourate = ps
                g.statut = "observé"
            if not tout:
                regles.append(g)
                continue
            _suivre(g, tout, r, info, casuelle)
            regles.append(g)
    if mode == "tikrar":
        testees = [g for g in regles if g.p_a is not None]
        for g, q in zip(testees, _bh([g.p_a for g in testees])):
            g.q_a = q
            g.marque_hasard = q <= pr["fdr"]
        for g in regles:
            g.statut_avec = g.statut
        return Etage3(set(), lignes_par_cadre, cases, regles)
    def test_b(g):
        if g.p_b is None and g.p_raref_b is None:
            lb = [l for l in lignes_du_lien(lignes_par_cadre[g.cadre], g.x, g.y) if l.sourate in b_set]
            xb, yb = [_valeur(l, g.x) for l in lb], [_valeur(l, g.y) for l in lb]
            if len(lb) >= pr["lignes_min"] and len(set(xb)) >= 2 and len(set(yb)) >= 2:
                t = test_lien(_code(xb)[0], _code(yb)[0], None, pr["permutations"], rng)
                g.p_b, g.p_raref_b = t["p"], t["p_raref"]

    def statuer(regs, cle_p, champ, cle_q=None, raref=False):
        testees = [g for g in regs if getattr(g, cle_p) is not None]
        for g, q in zip(testees, _bh([getattr(g, cle_p) for g in testees])):
            if cle_q:
                setattr(g, cle_q, q)
            st = "observé"
            if q <= pr["fdr"]:
                st = "au-dessus du hasard"
                test_b(g)
                pb = g.p_raref_b if raref else g.p_b
                if pb is not None and pb <= pr["confirmation_p"]:
                    lb = [l for l in lignes_du_lien(lignes_par_cadre[g.cadre], g.x, g.y) if l.sourate in b_set]
                    if raref or _sur_represente(lb, g.x, g.y, g.combinaison):
                        st = "confirmé"
            setattr(g, champ, st)

    sans = [g for g in regles if g.source == "variation"]
    statuer(sans, "p_a", "statut", "q_a")                                  # liens, sans la vue « à vérifier »
    statuer(sans, "p_raref_a", "statut_raref", "q_raref_a", raref=True)     # coins manquants (M-24)
    statuer(regles, "p_a", "statut_avec")                                   # liens, avec la vue « à vérifier »
    for g in regles:
        if g.source != "variation":
            g.statut = g.statut_raref = "source à vérifier"
    return Etage3(a_set, lignes_par_cadre, cases, regles)


def resume(t: Etage3, params: dict) -> dict:
    pdc = [c for c in t.cases if c.point_de_choix]
    if not t.moitie_a:                                   # M-40 : mode tikrar
        lu = collections.Counter(g.statut for g in t.regles if g.source == "variation")
        nets = [g for g in t.regles if g.source == "variation" and g.statut in ("toujours", "le plus souvent")]
        return {"cadres": sum(1 for v in t.lignes.values() if v), "lignes": sum(len(v) for v in t.lignes.values()),
                "cases": len(t.cases), "points_de_choix": len(pdc),
                "liberte_moyenne": round(sum(c.liberte for c in pdc) / len(pdc), 3) if pdc else 0,
                "remplissages_uniques": sum(1 for c in pdc for v in c.remplissages.values() if v == 1),
                "liens": len(t.regles), "statuts": dict(lu),
                "liens_source_a_verifier": sum(g.source != "variation" for g in t.regles),
                "lecture_a_verifier": dict(collections.Counter(g.statut for g in t.regles if g.source != "variation")),
                "marque_hasard": sum(g.marque_hasard for g in t.regles if g.source == "variation"),
                "marque_hasard_par_lecture": dict(collections.Counter(g.statut for g in t.regles
                                                                      if g.source == "variation" and g.marque_hasard)),
                "par_construction": sum(g.construction for g in nets), "grammaire_decide": sum(g.grammaire for g in nets),
                "nets_hors_marques": sum(1 for g in nets if not g.construction and not g.grammaire),
                "liens_contexte": dict(collections.Counter(f"{g.y} | {g.statut}" for g in t.regles if g.y in CONTEXTES))}
    st = collections.Counter(g.statut for g in t.regles)
    uniques = sum(1 for c in pdc for v in c.remplissages.values() if v == 1)
    forts = [g for g in t.regles if g.statut in ("au-dessus du hasard", "confirmé")]
    hors_construction = collections.Counter(g.statut for g in forts if not g.construction)
    solides = sum(1 for g in t.regles if g.statut in ("au-dessus du hasard", "confirmé")
                  and g.p_a_sourate is not None and g.p_a_sourate <= params["regles"]["confirmation_p"])
    return {"cadres": sum(1 for v in t.lignes.values() if v), "lignes": sum(len(v) for v in t.lignes.values()),
            "cases": len(t.cases), "points_de_choix": len(pdc),
            "liberte_moyenne": round(sum(c.liberte for c in pdc) / len(pdc), 3) if pdc else 0,
            "remplissages_uniques": uniques, "liens": len(t.regles), "statuts": dict(st),
            "par_construction": sum(g.construction for g in forts), "forts_hors_construction": dict(hors_construction),
            "grammaire_decide": dict(collections.Counter(g.statut for g in t.regles if g.grammaire)),
            "forts_sans_grammaire": dict(collections.Counter(g.statut for g in forts if not g.grammaire)),
            "statuts_rarefaction": dict(collections.Counter(g.statut_raref for g in t.regles)),
            "statuts_avec_a_verifier": dict(collections.Counter(g.statut_avec for g in t.regles)),
            "liens_source_a_verifier": sum(g.source != "variation" for g in t.regles),
            "tiennent_dans_la_sourate": solides,
            "liens_contexte": dict(collections.Counter(f"{g.y} | {g.statut}" for g in t.regles if g.y in CONTEXTES))}


def table_cases(t: Etage3) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"cadre": c.cadre, "case": c.nom, "point_de_choix": c.point_de_choix, "lignes": c.n_lignes,
                          "remplissages": len(c.remplissages), "liberte_bits": round(c.liberte, 3),
                          "detail": " | ".join(f"{k} ({v})" for k, v in c.remplissages.items())} for c in t.cases])


def table_regles(t: Etage3) -> "pd.DataFrame":
    import pandas as pd
    r3 = lambda v: None if v is None else round(v, 4)  # noqa: E731
    if not t.moitie_a:                                   # M-40 : mode tikrar (Coran entier)
        return pd.DataFrame([{"cadre": g.cadre, "case_x": g.x, "case_y": g.y, "lecture": g.statut, "lignes": g.n_a,
                              "quand_x": g.combinaison[0] if g.combinaison else "",
                              "y": g.combinaison[1] if g.combinaison else "", "lignes_quand_x": g.quand_x,
                              "suivent": len(g.suivent), "exceptions": len(g.exceptions), "part": r3(g.part),
                              "part_dans_le_cadre": r3(g.part_cadre), "sourates": g.sourates,
                              "b_dans_le_coran": g.b_coran or "", "occurrences_qui_suivent": g.suivent_occ,
                              "part_dans_le_coran": r3(g.part_coran),
                              "coins_manquants": g.coins_manquants, "au_dela_du_hasard": g.marque_hasard,
                              "p_hasard": r3(g.p_a), "q_hasard": r3(g.q_a), "par_construction": g.construction,
                              "la_grammaire_decide": g.grammaire, "source": g.source,
                              "refs_suivent": " ".join(g.suivent), "refs_exceptions": " ".join(g.exceptions)}
                             for g in t.regles])
    return pd.DataFrame([{"cadre": g.cadre, "case_x": g.x, "case_y": g.y, "statut": g.statut, "lignes_A": g.n_a,
                          "lignes_B": g.n_b, "G_A": r3(g.g_a), "p_A": r3(g.p_a), "q_A": r3(g.q_a),
                          "p_A_dans_la_sourate": r3(g.p_a_sourate), "p_B": r3(g.p_b),
                          "quand_x": g.combinaison[0] if g.combinaison else "", "y": g.combinaison[1] if g.combinaison else "",
                          "suivent": len(g.suivent), "exceptions": len(g.exceptions), "par_construction": g.construction,
                          "source": g.source, "la_grammaire_decide": g.grammaire, "statut_avec_a_verifier": g.statut_avec,
                          "coins_manquants_A": g.coins_manquants, "p_rarefaction_A": r3(g.p_raref_a),
                          "q_rarefaction_A": r3(g.q_raref_a), "p_rarefaction_B": r3(g.p_raref_b), "statut_rarefaction": g.statut_raref,
                          "refs_suivent": " ".join(g.suivent), "refs_exceptions": " ".join(g.exceptions)} for g in t.regles])


# ---------------------------------------------------------------- lot 4 : les cadres courts (M-26)

@dataclass
class Etage4:
    cadres: list            # CadreTrouve (groupes.py), avec leur hasard de répétition
    statut_cadre: dict[str, str]
    analyse: Etage3


def cadres_courts(r: Recensement, e: Etage2) -> list[tuple[Cadre, str]]:
    """Cadres de 2 formes : ceux des noyaux du lot 2 bis, et ceux des paires de textes courts (2 ou 3 mots) à une
    seule zone avec au moins 2 mots identiques (M-26)."""
    from . import portes as PO
    out = {c: "noyaux" for c, _ in e.cadres_courts if len(c.formes) == 2}
    courts = [k for k, t in enumerate(r.textes) if 2 <= len(t.forms) <= 3]
    post = collections.defaultdict(list)
    for k in courts:
        for f in set(r.textes[k].forms):
            post[f].append(k)
    cand = set()
    for ks in post.values():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                cand.add((min(ks[i], ks[j]), max(ks[i], ks[j])))
    for i, j in sorted(cand):
        A, B = r.textes[i].seg.els, r.textes[j].seg.els
        if len(set(r.textes[i].forms) & set(r.textes[j].forms)) < 2:
            continue
        res = P.compare(A, B, None)
        if not res.ops or len(PO.zones(res)) != 1:
            continue
        cad = cadre_de_fleche(A, B)
        if cad and len(cad.formes) == 2 and cad not in out:
            out[cad] = "textes courts"
    return sorted(out.items(), key=lambda x: str(x[0]))


def etage4(units, r: Recensement, e: Etage2, params: dict) -> Etage4:
    from .groupes import CadreTrouve, hasard_cadres
    formes = [t.forms for t in r.textes]
    idx = index_formes(formes)
    trouves = [CadreTrouve(c, [src], chercher_cadre(formes, idx, c), []) for c, src in cadres_courts(r, e)]
    hasard_cadres(r, trouves, params)
    statut = {str(c.cadre): "au-dessus du hasard" if len(c.textes) > c.hasard["max"] else "non distinct du hasard"
              for c in trouves}
    analyse = analyser(units, r, [(c.cadre, c.textes, "variation") for c in trouves], params)
    return Etage4(trouves, statut, analyse)


def resume4(t: Etage4, params: dict) -> dict:
    st = collections.Counter(t.statut_cadre.values())
    src = collections.Counter(c.noyaux[0] for c in t.cadres)
    return {"cadres_courts": len(t.cadres), "sources": dict(src), "repetition": dict(st),
            "textes": sum(len(c.textes) for c in t.cadres), **resume(t.analyse, params)}

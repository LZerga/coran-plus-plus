"""Étape 6 : les classes de substitution (JOURNAL M-30, M-30 bis).

Un **remplacement** est une flèche de la vue « variation » dont la seule zone est un mot remplacé par un mot : une
paire de textes et ses deux mots. Deux mots se remplacent si le nombre de paires de textes distinctes où ils se
remplacent dépasse ce que donnent les mêmes mots rebattus (chaque mot gardant son nombre de remplacements). Chercher
sur la moitié A, confirmer sur B sans réutiliser une paire de textes de A. Les classes sont les parties reliées du
graphe des couples. Elles viennent du texte seul : aucune étiquette de grammaire n'y entre (règle 4).

(Premier calcul M-30, par places de cadres : artefact, un même remplacement compté plusieurs fois quand des cadres se
chevauchent ; remplacé par ce calcul.)
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

import numpy as np

from . import pairs as P
from . import regles as RG
from .recensement import Recensement


@dataclass
class Couple:
    a: str
    b: str
    s_a: int
    p_a: float | None = None
    q_a: float | None = None
    s_b: int = 0
    p_b: float | None = None
    statut: str = "pas assez de cas"
    exemples: list[str] = field(default_factory=list)      # références des paires de textes (A)
    # M-40 (mode tikrar) : comptes sur le Coran entier
    sourates: int = 0
    part_a: float | None = None      # part du couple parmi les remplacements du mot a
    part_b: float | None = None
    marque_hasard: bool = False


@dataclass
class Etage6:
    couples: list[Couple]
    classes: list[list[str]]               # couples confirmés
    classes_a: list[list[str]]             # couples au-dessus du hasard (A)
    remplacements_a: int
    remplacements_b: int
    mode: str = "test"                     # « tikrar » : M-40


def remplacements(r: Recensement, fiches) -> list[tuple[int, int, str, str]]:
    """(texte, texte, mot, mot) pour chaque flèche dont la seule zone est un mot remplacé par un mot."""
    out = []
    for f in fiches:
        if f.zones != 1:
            continue
        res = P.compare(r.textes[f.a].seg.els, r.textes[f.b].seg.els, None)
        if len(res.ops) != 1 or res.ops[0].kind != "O2" or len(res.ops[0].a) != 1 or len(res.ops[0].b) != 1:
            continue
        wa, wb = r.textes[f.a].forms[res.ops[0].a[0]], r.textes[f.b].forms[res.ops[0].b[0]]
        if wa != wb:
            out.append((f.a, f.b, wa, wb))
    return out


def _cle(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a < b else (b, a)


def _compte(evs) -> collections.Counter:
    return collections.Counter(_cle(a, b) for _, _, a, b in evs)


def permutation(evs, testes: list[tuple[str, str]], n_perm: int, rng) -> dict[tuple[str, str], float]:
    """Valeur p de chaque couple testé : les mots des remplacements rebattus et réappariés (chaque mot garde son
    nombre de remplacements)."""
    if not evs or not testes:
        return {}
    bouts = np.array([w for _, _, a, b in evs for w in (a, b)])
    obs = _compte(evs)
    ge = collections.Counter()
    cibles = set(testes)
    for _ in range(n_perm):
        x = rng.permutation(bouts)
        c = collections.Counter(_cle(x[2 * i], x[2 * i + 1]) for i in range(len(evs)) if x[2 * i] != x[2 * i + 1])
        for k in cibles:
            if c[k] >= obs[k]:
                ge[k] += 1
    return {k: (ge[k] + 1) / (n_perm + 1) for k in cibles}


def _composantes(couples: list[Couple]) -> list[list[str]]:
    par = {}

    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for c in couples:
        par[f(c.a)] = f(c.b)
    g = collections.defaultdict(list)
    for x in list(par):
        g[f(x)].append(x)
    return sorted((sorted(v) for v in g.values()), key=lambda v: (-len(v), v))


def etage6_tikrar(r: Recensement, fiches, params: dict) -> Etage6:
    """M-40 : comptes sur le Coran entier. Un couple : paires de textes, sourates, part parmi les remplacements de
    chaque mot ; classe = mots reliés par des couples d'au moins `classes_paires_min` paires de textes dans au moins
    `classes_sourates_min` sourates. Le hasard (mots rebattus) en marque, jamais en filtre."""
    pr = params["regles"]
    evs = remplacements(r, fiches)
    s = _compte(evs)
    par_mot = collections.Counter(w for _, _, a, b in evs for w in (a, b))
    sour = collections.defaultdict(set)
    ex = collections.defaultdict(list)
    for t1, t2, a, b in evs:
        k = _cle(a, b)
        sour[k] |= set(r.textes[t1].suras) | set(r.textes[t2].suras)
        if len(ex[k]) < 4:
            ex[k].append(f"{r.textes[t1].refs[0]} / {r.textes[t2].refs[0]}")
    rng = np.random.default_rng(pr["moitie_graine"])
    testes = [k for k, n in s.items() if n >= 2]
    p = permutation(evs, testes, pr["permutations"], rng)
    couples = []
    for k, n in s.items():
        c = Couple(k[0], k[1], n, exemples=ex[k], sourates=len(sour[k]),
                   part_a=n / par_mot[k[0]], part_b=n / par_mot[k[1]])
        c.p_a = p.get(k)
        c.statut = ("se remplacent" if n >= pr["classes_paires_min"] and c.sourates >= pr["classes_sourates_min"]
                    else "une fois" if n == 1 else "une seule sourate" if c.sourates < pr["classes_sourates_min"]
                    else "pas assez de cas")
        couples.append(c)
    t = [c for c in couples if c.p_a is not None]
    for c, q in zip(t, RG._bh([c.p_a for c in t])):
        c.q_a = q
        c.marque_hasard = q <= pr["fdr"]
    forts = [c for c in couples if c.statut == "se remplacent"]
    return Etage6(couples, _composantes(forts), _composantes([c for c in forts if c.marque_hasard]), len(evs), 0, "tikrar")


def etage6(r: Recensement, fiches, params: dict) -> Etage6:
    pr = params["regles"]
    if pr.get("mode", "test") == "tikrar":
        return etage6_tikrar(r, fiches, params)
    a_set, b_set = RG.moities(params)
    evs = remplacements(r, fiches)
    dans = lambda k, s: bool(set(r.textes[k].suras) & s)  # noqa: E731
    ev_a = [e for e in evs if dans(e[0], a_set) and dans(e[1], a_set)]
    vus = {(e[0], e[1]) for e in ev_a}
    ev_b = [e for e in evs if dans(e[0], b_set) and dans(e[1], b_set) and (e[0], e[1]) not in vus]
    sa, sb = _compte(ev_a), _compte(ev_b)
    ex = collections.defaultdict(list)
    for t1, t2, a, b in ev_a:
        if len(ex[_cle(a, b)]) < 4:
            ex[_cle(a, b)].append(f"{r.textes[t1].refs[0]} / {r.textes[t2].refs[0]}")
    rng = np.random.default_rng(pr["moitie_graine"])
    testes = [k for k, s in sa.items() if s >= 2]
    pa = permutation(ev_a, testes, pr["permutations"], rng)
    couples = []
    for k, s in sa.items():
        c = Couple(k[0], k[1], s, exemples=ex[k])
        if k in pa:
            c.p_a, c.statut = pa[k], "observé"
        couples.append(c)
    t = [c for c in couples if c.p_a is not None]
    forts = []
    for c, q in zip(t, RG._bh([c.p_a for c in t])):
        c.q_a = q
        if q <= pr["fdr"]:
            c.statut = "au-dessus du hasard"
            forts.append(c)
    pb = permutation(ev_b, [(c.a, c.b) for c in forts if sb[(c.a, c.b)] >= 1], pr["permutations"], rng)
    for c in forts:
        c.s_b = sb[(c.a, c.b)]
        c.p_b = pb.get((c.a, c.b))
        if c.s_b >= 1 and c.p_b is not None and c.p_b <= pr["confirmation_p"]:
            c.statut = "confirmé"
    conf = [c for c in couples if c.statut == "confirmé"]
    return Etage6(couples, _composantes(conf), _composantes(forts), len(ev_a), len(ev_b))


def resume(t: Etage6) -> dict:
    st = collections.Counter(c.statut for c in t.couples)
    if t.mode == "tikrar":
        return {"remplacements": t.remplacements_a, "couples": len(t.couples), "statuts": dict(st),
                "marque_hasard": sum(c.marque_hasard for c in t.couples), "classes": len(t.classes),
                "mots_dans_les_classes": sum(map(len, t.classes)),
                "plus_grande_classe": max(map(len, t.classes)) if t.classes else 0,
                "classes_marque_hasard": len(t.classes_a),
                "mots_dans_les_classes_marque_hasard": sum(map(len, t.classes_a))}
    return {"remplacements_A": t.remplacements_a, "remplacements_B": t.remplacements_b, "couples": len(t.couples),
            "statuts": dict(st), "classes": len(t.classes), "mots_dans_les_classes": sum(map(len, t.classes)),
            "plus_grande_classe": max(map(len, t.classes)) if t.classes else 0,
            "classes_A": len(t.classes_a), "mots_dans_les_classes_A": sum(map(len, t.classes_a)),
            "plus_grande_classe_A": max(map(len, t.classes_a)) if t.classes_a else 0}


def table(t: Etage6) -> "pd.DataFrame":
    import pandas as pd
    r3 = lambda v: None if v is None else round(v, 5)  # noqa: E731
    if t.mode == "tikrar":                                        # M-40
        return pd.DataFrame([{"mot_a": c.a, "mot_b": c.b, "lecture": c.statut, "paires_de_textes": c.s_a,
                              "sourates": c.sourates, "part_parmi_les_remplacements_de_a": r3(c.part_a),
                              "part_parmi_les_remplacements_de_b": r3(c.part_b), "au_dela_du_hasard": c.marque_hasard,
                              "p_hasard": r3(c.p_a), "q_hasard": r3(c.q_a), "exemples": " || ".join(c.exemples)}
                             for c in t.couples])
    return pd.DataFrame([{"mot_a": c.a, "mot_b": c.b, "statut": c.statut, "paires_de_textes_A": c.s_a, "p_A": r3(c.p_a),
                          "q_A": r3(c.q_a), "paires_de_textes_B": c.s_b, "p_B": r3(c.p_b), "exemples": " || ".join(c.exemples)}
                         for c in t.couples])

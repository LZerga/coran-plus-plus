"""Étape 6 : les classes de substitution (JOURNAL M-30).

Deux mots se remplacent s'ils occupent les mêmes places (une place = une case d'un cadre) plus souvent que leurs
fréquences ne le prévoient. Les places sont faites séparément sur la moitié A (chercher) et B (confirmer). Les
classes sont les parties reliées du graphe des couples. Elles viennent du texte seul : aucune étiquette de grammaire
n'y entre (règle 4).
"""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass, field

from . import regles as RG

VIDES = {"Ø", "^", "$"}


@dataclass
class Couple:
    a: str
    b: str
    s_a: int
    e_a: float
    p_a: float | None = None
    q_a: float | None = None
    s_b: int = 0
    e_b: float = 0.0
    p_b: float | None = None
    statut: str = "pas assez de cas"
    places: list[str] = field(default_factory=list)       # exemples de places partagées (A)


@dataclass
class Etage6:
    couples: list[Couple]
    classes: list[list[str]]               # couples confirmés
    classes_a: list[list[str]]             # couples au-dessus du hasard (A)
    n_places_a: int
    n_mots_a: int


def places(lots: dict[str, RG.Etage3], sourates: set[int]) -> dict[str, set[str]]:
    """place -> mots d'un seul mot qui l'occupent, dans les lignes des sourates données."""
    out = collections.defaultdict(set)
    for lot, t in lots.items():
        sources = {g.cadre: g.source for g in t.regles}
        for cadre, lignes in t.lignes.items():
            if sources.get(cadre, "variation") != "variation":
                continue
            for l in lignes:
                if l.sourate not in sourates:
                    continue
                for case, v in l.cases.items():
                    if v not in VIDES and " " not in v:
                        out[f"{lot} | {cadre} | {case}"].add(v)
    return {k: v for k, v in out.items() if len(v) >= 2}


def poisson_sup(s: int, mu: float) -> float:
    """P(X ≥ s) pour X de Poisson de moyenne mu."""
    if s <= 0:
        return 1.0
    if mu <= 0:
        return 0.0
    terme, cumul = math.exp(-mu), 0.0
    for k in range(s):
        cumul += terme
        terme *= mu / (k + 1)
    return max(0.0, 1.0 - cumul)


def _cooc(pl: dict[str, set[str]]):
    freq = collections.Counter(w for ws in pl.values() for w in ws)
    total = sum(freq.values())
    s = collections.Counter()
    ex = collections.defaultdict(list)
    for nom, ws in pl.items():
        ws = sorted(ws)
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                s[(ws[i], ws[j])] += 1
                if len(ex[(ws[i], ws[j])]) < 3:
                    ex[(ws[i], ws[j])].append(nom)
    return s, freq, total, ex


def _attendu(a: str, b: str, tailles: dict[int, int], freq, total) -> float:
    """E = Σ sur les places de p(a)·p(b) ; les places sont regroupées par taille (même résultat)."""
    fa, fb = freq.get(a, 0), freq.get(b, 0)
    if not fa or not fb:
        return 0.0
    return sum(k * (1 - math.exp(-fa * n / total)) * (1 - math.exp(-fb * n / total)) for n, k in tailles.items())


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


def etage6(lots: dict[str, RG.Etage3], params: dict) -> Etage6:
    a_set, b_set = RG.moities(params)
    pa, pb = places(lots, a_set), places(lots, b_set)
    sa, fa, ta, ex = _cooc(pa)
    sb, fb, tb, _ = _cooc(pb)
    ka = collections.Counter(len(ws) for ws in pa.values())
    kb = collections.Counter(len(ws) for ws in pb.values())
    couples = []
    for (a, b), s in sa.items():
        c = Couple(a, b, s, 0.0, places=ex[(a, b)])
        if s >= 2:
            c.e_a = _attendu(a, b, ka, fa, ta)
            c.p_a = poisson_sup(s, c.e_a)
            c.statut = "observé"
        couples.append(c)
    testes = [c for c in couples if c.p_a is not None]
    for c, q in zip(testes, RG._bh([c.p_a for c in testes])):
        c.q_a = q
        if q <= params["regles"]["fdr"]:
            c.statut = "au-dessus du hasard"
            c.s_b = sb.get((c.a, c.b), 0)
            c.e_b = _attendu(c.a, c.b, kb, fb, tb)
            c.p_b = poisson_sup(c.s_b, c.e_b) if c.s_b else 1.0
            if c.s_b > c.e_b and c.p_b <= params["regles"]["confirmation_p"]:
                c.statut = "confirmé"
    conf = [c for c in couples if c.statut == "confirmé"]
    forts = [c for c in couples if c.statut in ("confirmé", "au-dessus du hasard")]
    return Etage6(couples, _composantes(conf), _composantes(forts), len(pa), len(fa))


def resume(t: Etage6) -> dict:
    st = collections.Counter(c.statut for c in t.couples)
    return {"places_A": t.n_places_a, "mots_A": t.n_mots_a, "couples": len(t.couples), "statuts": dict(st),
            "classes": len(t.classes), "mots_dans_les_classes": sum(map(len, t.classes)),
            "plus_grande_classe": max(map(len, t.classes)) if t.classes else 0,
            "tailles": dict(sorted(collections.Counter(min(len(c), 10) for c in t.classes).items())),
            "classes_A": len(t.classes_a)}


def table(t: Etage6) -> "pd.DataFrame":
    import pandas as pd
    r3 = lambda v: None if v is None else round(v, 5)  # noqa: E731
    return pd.DataFrame([{"mot_a": c.a, "mot_b": c.b, "statut": c.statut, "places_A": c.s_a, "attendu_A": round(c.e_a, 3),
                          "p_A": r3(c.p_a), "q_A": r3(c.q_a), "places_B": c.s_b, "attendu_B": round(c.e_b, 3), "p_B": r3(c.p_b),
                          "exemples": " || ".join(c.places)} for c in t.couples if c.statut != "pas assez de cas"])

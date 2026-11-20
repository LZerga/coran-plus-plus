"""Étape 7 : le test de surgénération et la prédiction à l'aveugle (JOURNAL M-29).

Tout est appris sur la moitié A des sourates ; la moitié B sert seulement à vérifier.
- **Règles d'un cadre** : les mots de chaque case vus dans A ; les liens entre deux cases significatifs sur A
  (valeur p corrigée ≤ `fdr`). Une combinaison est **permise** si chaque case porte un mot vu dans A et si chaque
  couple lié a été écrit ensemble dans A.
- **Surgénération** : combinaisons permises, contre combinaisons écrites dans A.
- **Couverture** : part des lignes de B dont la combinaison est permise (refus : mot jamais vu, ou couple exclu).
- **Prédiction** : pour chaque ligne de B et chaque point de choix, le mot prédit par le hasard, par la fréquence,
  par les règles (le lien le plus fort de la case). Le taux d'erreur des règles est « ce que nos règles ne devinent
  pas » : il mêle la liberté du texte et les limites de l'outil.
"""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass, field

from . import regles as RG


@dataclass
class Cadre7:
    cadre: str
    lot: str
    cases: list[str]
    valeurs: dict[str, int]                 # case -> nombre de mots vus dans A
    liens: list[tuple[str, str]]
    permises: int
    ecrites_a: int
    lignes_b: int
    acceptees_b: int
    refus_mot: int
    refus_lien: int


@dataclass
class Prediction:
    cadre: str
    lot: str
    case: str
    ref: str
    vrai: str
    hasard: float           # probabilité de réussite au hasard (Σ p²)
    frequence: str
    regles: str
    lien: str               # l'autre bout du lien utilisé, ou "" (fréquence)
    jamais_vu: bool


@dataclass
class Etage7:
    cadres: list[Cadre7] = field(default_factory=list)
    predictions: list[Prediction] = field(default_factory=list)


def compter_permises(valeurs: dict[str, set[str]], couples: dict[tuple[str, str], set[tuple[str, str]]]) -> int:
    """Nombre de combinaisons (un mot par case) qui respectent tous les couples permis des cases liées."""
    voisins = collections.defaultdict(set)
    for x, y in couples:
        voisins[x].add(y)
        voisins[y].add(x)
    total, vus = 1, set()
    for c in valeurs:
        if c in vus:
            continue
        comp, file = [], [c]                 # composante, dans un ordre où chaque case touche une case déjà placée
        vus.add(c)
        while file:
            u = file.pop(0)
            comp.append(u)
            for v in sorted(voisins[u]):
                if v not in vus:
                    vus.add(v)
                    file.append(v)
        partiels = [{}]
        for u in comp:
            suite = []
            for p in partiels:
                for v in valeurs[u]:
                    ok = True
                    for w, vw in p.items():
                        if (u, w) in couples and (v, vw) not in couples[(u, w)]:
                            ok = False
                            break
                        if (w, u) in couples and (vw, v) not in couples[(w, u)]:
                            ok = False
                            break
                    if ok:
                        suite.append({**p, u: v})
            partiels = suite
        total *= len(partiels)
    return total


def _valeur(l: RG.Ligne, nom: str) -> str:
    return RG._valeur(l, nom)


def etage7(lots: dict[str, RG.Etage3], params: dict) -> Etage7:
    fdr = params["regles"]["fdr"]
    a_set, b_set = RG.moities(params)
    out = Etage7()
    for lot, t in lots.items():
        par_cadre = collections.defaultdict(list)
        for g in t.regles:
            if g.source == "variation" and g.q_a is not None and g.q_a <= fdr:
                par_cadre[g.cadre].append(g)
        cases_cadre = collections.defaultdict(list)
        for c in t.cases:
            cases_cadre[c.cadre].append(c.nom)
        sources = {g.cadre: g.source for g in t.regles}
        for cadre, lignes in t.lignes.items():
            if sources.get(cadre, "variation") != "variation" or not lignes:
                continue
            la = [l for l in lignes if l.sourate in a_set]
            lb = [l for l in lignes if l.sourate in b_set]
            if not la or not lb:
                continue
            noms = cases_cadre[cadre]
            valeurs = {c: {l.cases[c] for l in la} for c in noms}
            liens = [g for g in par_cadre.get(cadre, []) if g.x in noms and g.y in noms]
            couples = {(g.x, g.y): {(l.cases[g.x], l.cases[g.y]) for l in la} for g in liens}
            permises = compter_permises(valeurs, couples)
            ecrites = len({tuple(l.cases[c] for c in noms) for l in la})
            acc = r_mot = r_lien = 0
            for l in lb:
                if any(l.cases[c] not in valeurs[c] for c in noms):
                    r_mot += 1
                elif any((l.cases[x], l.cases[y]) not in couples[(x, y)] for x, y in couples):
                    r_lien += 1
                else:
                    acc += 1
            out.cadres.append(Cadre7(cadre, lot, noms, {c: len(v) for c, v in valeurs.items()},
                                     [(g.x, g.y) for g in liens], permises, ecrites, len(lb), acc, r_mot, r_lien))
            # prédiction : chaque point de choix (au moins deux mots dans A)
            tous_liens = par_cadre.get(cadre, [])
            for c in noms:
                freq = collections.Counter(l.cases[c] for l in la)
                if len(freq) < 2:
                    continue
                n = sum(freq.values())
                hasard = sum((v / n) ** 2 for v in freq.values())
                top = freq.most_common(1)[0][0]
                liens_c = sorted([g for g in tous_liens if c in (g.x, g.y)], key=lambda g: (g.p_a, g.q_a))
                for l in lb:
                    pred, via = top, ""
                    for g in liens_c[:1]:
                        autre = g.y if g.x == c else g.x
                        v = _valeur(l, autre)
                        cond = collections.Counter(x.cases[c] for x in RG.lignes_du_lien(la, g.x, g.y)
                                                   if _valeur(x, autre) == v)
                        if cond:
                            pred, via = cond.most_common(1)[0][0], autre
                    out.predictions.append(Prediction(cadre, lot, c, l.ref, l.cases[c], hasard, top, pred, via,
                                                      l.cases[c] not in freq))
    return out


def _binomial_deux_cotes(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    m = min(k, n - k)
    p = sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n
    return min(1.0, 2 * p)


def resume(t: Etage7, lot: str | None = None) -> dict:
    cs = [c for c in t.cadres if lot is None or c.lot == lot]
    ps = [p for p in t.predictions if lot is None or p.lot == lot]
    lb = sum(c.lignes_b for c in cs)
    n = len(ps)
    ok_f = sum(p.frequence == p.vrai for p in ps)
    ok_r = sum(p.regles == p.vrai for p in ps)
    gagne = sum(p.regles == p.vrai and p.frequence != p.vrai for p in ps)
    perd = sum(p.regles != p.vrai and p.frequence == p.vrai for p in ps)
    err = [p for p in ps if p.regles != p.vrai]
    return {
        "cadres": len(cs), "cadres_avec_liens": sum(bool(c.liens) for c in cs), "lignes_B": lb,
        "couverture_B": round(sum(c.acceptees_b for c in cs) / lb, 4) if lb else None,
        "refus_mot_jamais_vu": sum(c.refus_mot for c in cs), "refus_lien": sum(c.refus_lien for c in cs),
        "combinaisons_permises_log10_mediane": round(sorted(math.log10(max(c.permises, 1)) for c in cs)[len(cs) // 2], 2) if cs else None,
        "part_ecrite_mediane": round(sorted(c.ecrites_a / max(c.permises, 1) for c in cs)[len(cs) // 2], 4) if cs else None,
        "predictions": n, "reussite_hasard": round(sum(p.hasard for p in ps) / n, 4) if n else None,
        "reussite_frequence": round(ok_f / n, 4) if n else None, "reussite_regles": round(ok_r / n, 4) if n else None,
        "predictions_par_un_lien": sum(bool(p.lien) for p in ps),
        "regles_gagnent": gagne, "regles_perdent": perd, "p_signe": _binomial_deux_cotes(gagne, gagne + perd),
        "erreurs_regles": len(err), "erreurs_mot_jamais_vu": sum(p.jamais_vu for p in err),
    }


def table_cadres(t: Etage7) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"cadre": c.cadre, "lot": c.lot, "cases": " | ".join(f"{k} ({v})" for k, v in c.valeurs.items()),
                          "liens": " | ".join(f"{x} × {y}" for x, y in c.liens), "combinaisons_permises": c.permises,
                          "combinaisons_ecrites_A": c.ecrites_a, "lignes_B": c.lignes_b, "acceptees_B": c.acceptees_b,
                          "refus_mot_jamais_vu": c.refus_mot, "refus_lien": c.refus_lien} for c in t.cadres])


def table_predictions(t: Etage7) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"cadre": p.cadre, "lot": p.lot, "case": p.case, "ref": p.ref, "vrai": p.vrai,
                          "frequence": p.frequence, "regles": p.regles, "par_le_lien_avec": p.lien,
                          "reussite_hasard": round(p.hasard, 4), "jamais_vu_dans_A": p.jamais_vu} for p in t.predictions])

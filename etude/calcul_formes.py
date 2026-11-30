"""Calcul de M-57 (python -m etude.calcul_formes) : revoir la typologie par la forme de ce que les paires partagent.

Écrit sorties/typologie_revue.html, sorties/tables/formes_paires_souple.csv et formes.json. Exploratoire : n'entre pas
dans le calcul principal ; rien ne change dans le classement."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

import yaml

from . import ajza as AJ
from . import corpus as C
from . import formes as FM
from . import portes as PO
from . import recensement as R
from . import typologie as TY
from . import validation as VA
from .chemins import ETUDE_DIR, SORTIES

BANDES = ("moins de 30 %", "30-39 %", "40-49 %", "50-59 %", "60-69 %", "70 % et plus")
CADRE_PAIRES_MIN = 5
VALIDATIONS = (("M-31", SORTIES / "tables" / "validation_cle.csv", SORTIES / "validation_reponses.csv"),
               ("M-47", SORTIES / "tables" / "validation_m47_cle.csv", SORTIES / "tables" / "validation_m47_reponses.csv"),
               ("M-48 bis", SORTIES / "tables" / "validation_m48_cle.csv", SORTIES / "tables" / "validation_m48_reponses.csv"),
               ("M-50", SORTIES / "tables" / "validation_m50_cle.csv", SORTIES / "tables" / "validation_m50_reponses.csv"))


def bande(q: float) -> str:
    return BANDES[0] if q < .3 else BANDES[1] if q < .4 else BANDES[2] if q < .5 else BANDES[3] if q < .6 else \
        BANDES[4] if q < .7 else BANDES[5]


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def croiser(xs, cle_ligne, cle_col, cols) -> dict[str, dict[str, int]]:
    c = collections.Counter((cle_ligne(x), cle_col(x)) for x in xs)
    lignes = sorted({cle_ligne(x) for x in xs}, key=lambda t: (TY.TYPES.index(t) if t in TY.TYPES else 99, t))
    return {l: {k: c[(l, k)] for k in cols} for l in lignes}


def dims(f: FM.Forme, g: FM.Forme) -> dict[str, str]:
    """Les dimensions d'une paire ; `g` : la variante sans mots surveillés isolés."""
    return {"forme": g.forme, "continuite": g.continuite, "plus_long": f.plus_long, "bords": g.bords,
            "quantite": bande(f.quantite), "forme_tous_mots": f.forme,
            "inclusion": "un texte contient l'autre" if f.inclusion else "aucun ne contient l'autre",
            "trous": f.sortes_trous,
            "moitie": "au moins la moitié identique" if f.quantite >= .5 else "moins de la moitié"}


def calculer(sorties=SORTIES) -> tuple[dict, dict]:
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    r = R.recenser(units, "souple", params)
    T = r.textes
    F = [t.forms for t in T]
    Q = PO.surveilles(T, params)
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    rows = _lire(sorties / "tables" / "typologie_souple.csv")
    paires = []
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        A, B = T[a].seg.els, T[b].seg.els
        res = FM.P.compare(A, B)
        f, g = FM.forme(A, B, Q, res), FM.forme(A, B, Q, res, sans_isoles=True)
        paires.append({"type": x["type"], "a": a, "b": b, "f": f, "g": g, "x": x, **dims(f, g)})
    out: dict = {"paires": len(paires)}
    out["type_forme"] = croiser(paires, lambda p: p["type"], lambda p: p["forme"], FM.FORMES)
    out["type_forme_tous_mots"] = croiser(paires, lambda p: p["type"], lambda p: p["forme_tous_mots"], FM.FORMES)
    out["type_continuite"] = croiser(paires, lambda p: p["type"], lambda p: p["continuite"], FM.CONTINUITE)
    out["type_plus_long"] = croiser(paires, lambda p: p["type"], lambda p: p["plus_long"], FM.TAILLES)
    out["type_quantite"] = croiser(paires, lambda p: p["type"], lambda p: p["quantite"], BANDES)
    out["forme_quantite"] = {fo: {b: sum(p["forme"] == fo and p["quantite"] == b for p in paires) for b in BANDES}
                             for fo in FM.FORMES}
    sortes = sorted({p["trous"] for p in paires}, key=lambda s: (s.count("+"), s))
    out["type_trous"] = croiser(paires, lambda p: p["type"], lambda p: p["trous"], sortes)
    out["sortes_trous"] = sortes
    nat = collections.Counter((p["type"], n) for p in paires for n in set(p["f"].natures))
    out["type_natures"] = {t: {n: nat[(t, n)] for n in FM.NATURES_FINES} for t in TY.TYPES}
    out["natures"] = {n: sum(nat[(t, n)] for t in TY.TYPES) for n in FM.NATURES_FINES}
    out["signatures"] = collections.Counter(p["g"].signature for p in paires).most_common(30)

    # 5. un cadre traverse-t-il les types ?
    cadres = AJ.cadres_xy(F, Q, trou_min=params["ajza"]["trou_min"], trou_max=params["ajza"]["trou_max"])
    ic = TY.index_cadres(cadres)
    par_cadre = collections.defaultdict(list)
    for n, p in enumerate(paires):
        for c in set(ic.get(p["a"], ())) & set(ic.get(p["b"], ())):
            cd = cadres[c]
            if not cd.frequents and cd.remplissage(F, p["a"]) != cd.remplissage(F, p["b"]):
                par_cadre[c].append(n)
    retenus = {c: ns for c, ns in par_cadre.items() if len(ns) >= CADRE_PAIRES_MIN}
    nb_types = collections.Counter(min(len({paires[n]["type"] for n in ns}), 5) for ns in retenus.values())
    xy = lambda cd: f"{'mot' if len(cd.x) == 1 else 'جزء'} … {'mot' if len(cd.y) == 1 else 'جزء'}"  # noqa: E731
    out["cadres"] = {
        "cadres_ancres_partages": len(par_cadre), "retenus": len(retenus), "paires_min": CADRE_PAIRES_MIN,
        "nombre_de_types": {str(k): nb_types[k] for k in range(1, 6)},
        "par_xy": {k: {"cadres": sum(xy(cadres[c]) == k for c in retenus),
                       "types_moyens": round(sum(len({paires[n]["type"] for n in ns}) for c, ns in retenus.items()
                                                 if xy(cadres[c]) == k) / max(1, sum(xy(cadres[c]) == k for c in retenus)), 2)}
                   for k in ("mot … mot", "mot … جزء", "جزء … mot", "جزء … جزء")},
        "familles": {fam: sum(1 for ns in retenus.values() if {paires[n]["type"][0] for n in ns} >= set(fam))
                     for fam in ("AB", "AC", "AD", "BC", "BD", "CD", "ABC", "ABCD")}}
    exemples_cadres = []
    for c, ns in sorted(retenus.items(), key=lambda kv: (-len({paires[n]["type"] for n in kv[1]}), -len(kv[1]), str(cadres[kv[0]]))):
        types = collections.Counter(paires[n]["type"] for n in ns)
        un_par_type = {}
        for n in ns:
            un_par_type.setdefault(paires[n]["type"], paires[n]["x"])
        exemples_cadres.append({"cadre": str(cadres[c]), "xy": xy(cadres[c]), "paires": len(ns), "types": dict(types),
                                "exemples": un_par_type})
        if len(exemples_cadres) == 12:
            break

    # 7. vos jugements, relus
    jug = []
    for nom, cle_p, rep_p in VALIDATIONS:
        rep_ = {int(z["num"]): z["reponse"].strip() for z in _lire(rep_p)}
        for c in _lire(cle_p):
            a, b = idx.get(c["texte_a"]), idx.get(c["texte_b"])
            if a is None or b is None:
                continue
            A, B = T[a].seg.els, T[b].seg.els
            res = FM.P.compare(A, B)
            f, g = FM.forme(A, B, Q, res), FM.forme(A, B, Q, res, sans_isoles=True)
            jug.append({"validation": nom, "reponse": rep_.get(int(c["num"]), ""), **dims(f, g)})
    vals = {"forme": FM.FORMES, "continuite": FM.CONTINUITE, "plus_long": FM.TAILLES, "bords": FM.BORDS,
            "quantite": BANDES, "trous": sorted({j["trous"] for j in jug})}
    out["jugements"] = {"paires": len(jug), "par_validation": dict(collections.Counter(j["validation"] for j in jug)),
                        "reponses": dict(collections.Counter(j["reponse"] or "sans réponse" for j in jug))}
    for d, vs in vals.items():
        tab = {}
        for v in vs:
            rr = [j["reponse"] for j in jug if j[d] == v]
            oui, non, inc = rr.count("oui"), rr.count("non"), rr.count("incertain")
            tab[v] = {"paires": len(rr), "oui": oui, "non": non, "incertain": inc,
                      "part_oui": oui / (oui + non) if oui + non else None, "wilson": VA.wilson(oui, oui + non),
                      "part_incertain": inc / len(rr) if rr else None}
        out["jugements"][d] = tab

    def taux(rr):
        oui, non, inc = rr.count("oui"), rr.count("non"), rr.count("incertain")
        return {"paires": len(rr), "oui": oui, "non": non, "incertain": inc,
                "part_oui": oui / (oui + non) if oui + non else None, "wilson": VA.wilson(oui, oui + non)}

    croix = {}
    for d1, d2 in (("forme", "inclusion"), ("continuite", "plus_long"), ("plus_long", "moitie"), ("forme", "moitie"),
                   ("continuite", "moitie")):
        croix[f"{d1} × {d2}"] = {f"{v1} · {v2}": taux([j["reponse"] for j in jug if j[d1] == v1 and j[d2] == v2])
                                for v1 in sorted({j[d1] for j in jug}) for v2 in sorted({j[d2] for j in jug})
                                if any(j[d1] == v1 and j[d2] == v2 for j in jug)}
    out["jugements_croises"] = croix

    # table de toutes les paires
    import pandas as pd
    pd.DataFrame([{"type": p["type"], "forme": p["forme"], "signature": p["g"].signature, "continuite": p["continuite"],
                   "blocs_ancres": p["g"].ancres, "plus_long": p["plus_long"], "bords": p["bords"],
                   "quantite": round(p["f"].quantite, 3), "forme_tous_mots": p["forme_tous_mots"], "trous": p["trous"],
                   "natures": " | ".join(p["f"].natures), "texte_a": p["x"]["texte_a"], "refs_a": p["x"]["refs_a"],
                   "texte_b": p["x"]["texte_b"], "refs_b": p["x"]["refs_b"]} for p in paires]
                 ).to_csv(sorties / "tables" / "formes_paires_souple.csv", index=False, encoding="utf-8-sig")
    # exemples par forme pour la page (B par place, D en cadre…)
    ex = collections.defaultdict(list)
    for p in sorted(paires, key=lambda p: (p["x"]["texte_a"], p["x"]["texte_b"])):
        for k in ((p["type"], p["forme"]), ("trous", p["type"], p["trous"])):
            if len(ex[k]) < 40:
                ex[k].append(p["x"])
    return out, {"cadres": exemples_cadres, "par_type_forme": ex}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out, ex = calculer()
    (SORTIES / "tables" / "formes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        from . import pages_formes as PFM
        (SORTIES / "typologie_revue.html").write_text(PFM.page_revue(out, ex), encoding="utf-8")
        from . import pages
        pages.refaire_nav(SORTIES)
    except ImportError:
        pass
    print(json.dumps({k: v for k, v in out.items() if k in ("paires", "cadres", "natures")}, ensure_ascii=False, indent=1))
    print(f"fait en {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()

"""Le dégradé des vues (JOURNAL M-62) : une carte continue des paires, la part des mots identiques sur un axe, le plus
long bloc commun sur l'autre, un panneau par nombre de blocs ; les vues proposées (M-59) tracées dessus ; vos jugements
placés dessus. Exploratoire : rien ne change dans le calcul. (python -m etude.degrade)"""

from __future__ import annotations

import collections
import csv
import json
import random

from . import tableau as TB
from .chemins import ETUDE_DIR, SORTIES

GRAINE = 20261202
PANNEAUX = ("1 bloc (continue)", "2 blocs", "3 blocs ou plus")
TRANCHES = tuple(f"{10 * k}–{10 * k + 9} %" if k < 9 else "90–100 %" for k in range(10))
LONGUEURS = ("1", "2", "3", "4", "5", "6–7", "8 et plus")
BANDES_JUG = ("moins de 30 %", "30–39 %", "40–49 %", "50–59 %", "60–69 %", "70 % et plus")
COURBES = ("un seul bloc", "plusieurs blocs dont une formule", "plusieurs blocs courts (mots ou جزء courts)")
VALIDATIONS = tuple(v[0] for v in TB.VALIDATIONS)


def tranche(q: float) -> int:
    return min(int(round(100 * q, 6)) // 10, 9)


def classe_longueur(n: int) -> int:
    return n - 1 if n <= 5 else 5 if n <= 7 else 6


def panneau(n: int) -> int:
    return 0 if n <= 1 else 1 if n == 2 else 2


def bande_jug(q: float) -> int:
    p = round(100 * q, 6)
    return 0 if p < 30 else 1 if p < 40 else 2 if p < 50 else 3 if p < 60 else 4 if p < 70 else 5


def courbe(n: int, L: int) -> int:
    return 0 if n == 1 else 1 if L >= 3 else 2


def echelle(x: dict) -> bool:
    return any(m in x["marques"] for m in TB.ECHELLE)


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def mesurer(rows: list[dict]) -> int:
    """Recalcule la forme de chaque paire (comme M-58) ; ajoute à chaque ligne le nombre de blocs et le plus long bloc.
    Rend le nombre de formes qui diffèrent de la table (attendu : 0)."""
    import yaml

    from . import corpus as C
    from . import formes as FM
    from . import pairs as P
    from . import portes as PO
    from . import recensement as R
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    r = R.recenser(C.load(), "souple", params)
    T = r.textes
    Q = PO.surveilles(T, params)
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    ecarts = 0
    for x in rows:
        A, B = T[idx[x["texte_a"]]].seg.els, T[idx[x["texte_b"]]].seg.els
        f = FM.forme(A, B, Q, P.compare(A, B), sans_isoles=True)
        ecarts += f.forme != x["forme"]
        x["blocs"] = len(f.blocs)
        x["plus_long"] = max((n for _, _, n in f.blocs), default=0)
    return ecarts


def jugements(rows: list[dict]) -> list[dict]:
    """Les paires jugées à l'aveugle, retrouvées dans la table par leurs deux textes (comme M-59)."""
    par_textes = {}
    for x in rows:
        par_textes[(x["texte_a"], x["texte_b"])] = x
        par_textes[(x["texte_b"], x["texte_a"])] = x
    out = []
    for nom, cle_p, rep_p in TB.VALIDATIONS:
        rep = {int(z["num"]): z["reponse"].strip() for z in _lire(rep_p)}
        for c in _lire(cle_p):
            x = par_textes.get((c["texte_a"], c["texte_b"]))
            if x:
                out.append({"validation": nom, "num": int(c["num"]), "reponse": rep.get(int(c["num"]), ""), "x": x})
    return out


def calculer(rows: list[dict]) -> dict:
    for x in rows:
        x["vue"] = TB.vue(x)
        x["q"] = float(x["quantite"])
    avec = [x for x in rows if x["blocs"]]
    out: dict = {"paires": len(rows), "sans_partie_commune": len(rows) - len(avec),
                 "echelle": sum(echelle(x) for x in avec)}

    # la carte : panneau × plus long bloc × tranche ; nombre de paires et vues
    carte = {}
    for x in avec:
        k = (panneau(x["blocs"]), classe_longueur(x["plus_long"]), tranche(x["q"]))
        c = carte.setdefault(k, {"paires": 0, "vues": collections.Counter(), "vues_hors_echelle": collections.Counter(),
                                 "echelle": 0})
        c["paires"] += 1
        c["vues"][x["vue"]] += 1
        if echelle(x):
            c["echelle"] += 1
        else:
            c["vues_hors_echelle"][x["vue"]] += 1
    out["carte"] = [{"panneau": p, "longueur": l, "tranche": t, "paires": c["paires"], "echelle": c["echelle"],
                     "vues": dict(c["vues"]), "vues_hors_echelle": dict(c["vues_hors_echelle"])}
                    for (p, l, t), c in sorted(carte.items())]

    # continu ou coupure : pas de 5 %, paires exactement sur la moitié
    pas = collections.defaultdict(collections.Counter)
    for x in avec:
        pas[min(int(round(100 * x["q"], 6)) // 5, 19)][x["vue"]] += 1
    out["pas_5"] = {f"{5 * k}–{5 * k + 4} %" if k < 19 else "95–100 %": dict(pas[k]) for k in range(20)}
    out["sur_la_moitie"] = {"paires": sum(abs(x["q"] - 0.5) < 1e-9 for x in avec),
                            "vues": dict(collections.Counter(x["vue"] for x in avec if abs(x["q"] - 0.5) < 1e-9))}
    out["valeurs_frequentes"] = [(round(q, 3), n) for q, n in
                                 collections.Counter(round(x["q"], 3) for x in avec).most_common(8)]
    out["longueurs"] = {PANNEAUX[p]: [sum(panneau(x["blocs"]) == p and classe_longueur(x["plus_long"]) == l for x in avec)
                                      for l in range(len(LONGUEURS))] for p in range(3)}

    # deux traversées en exemples
    rng = random.Random(GRAINE)
    tri = lambda xs: sorted(xs, key=lambda x: (x["texte_a"], x["texte_b"]))  # noqa: E731
    out["traversee_horizontale"] = []
    for t in range(10):
        xs = tri([x for x in avec if x["blocs"] >= 2 and x["plus_long"] == 2 and tranche(x["q"]) == t])
        out["traversee_horizontale"].append({"tranche": TRANCHES[t], "paires": len(xs),
                                             "exemple": _ex(rng.choice(xs)) if xs else None})
    out["traversee_verticale"] = []
    for L, nom in ((1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5 et plus")):
        xs = tri([x for x in avec if x["blocs"] >= 2 and tranche(x["q"]) == 4
                  and (x["plus_long"] == L if L < 5 else x["plus_long"] >= 5)])
        out["traversee_verticale"].append({"longueur": nom, "paires": len(xs),
                                           "exemple": _ex(rng.choice(xs)) if xs else None})

    # vos jugements
    jug = jugements(rows)
    out["jugements"] = {"retrouves": len(jug),
                        "points": [{"validation": j["validation"], "reponse": j["reponse"], "q": j["x"]["q"],
                                    "blocs": j["x"]["blocs"], "plus_long": j["x"]["plus_long"], "vue": j["x"]["vue"],
                                    "echelle": echelle(j["x"])} for j in jug]}
    out["jugements"]["courbes"] = {
        COURBES[c]: [TB.taux([j["reponse"] for j in jug if j["x"]["blocs"] and courbe(j["x"]["blocs"], j["x"]["plus_long"]) == c
                              and bande_jug(j["x"]["q"]) == b]) for b in range(len(BANDES_JUG))]
        for c in range(3)}
    out["jugements"]["courbes_hors_echelle"] = {
        COURBES[c]: [TB.taux([j["reponse"] for j in jug if j["x"]["blocs"] and not echelle(j["x"])
                              and courbe(j["x"]["blocs"], j["x"]["plus_long"]) == c and bande_jug(j["x"]["q"]) == b])
                     for b in range(len(BANDES_JUG))]
        for c in range(3)}
    out["jugements"]["validation_vue"] = {
        v: {w: TB.taux([j["reponse"] for j in jug if j["validation"] == v and j["x"]["vue"] == w]) for w in TB.VUES}
        for v in VALIDATIONS}
    out["jugements"]["validation"] = {v: TB.taux([j["reponse"] for j in jug if j["validation"] == v]) for v in VALIDATIONS}
    return out


def _ex(x: dict) -> dict:
    return {k: x[k] for k in ("texte_a", "refs_a", "texte_b", "refs_b", "forme", "composition", "trous", "natures",
                              "quantite", "type_ancien", "vue", "blocs", "plus_long")}


def main() -> None:
    import sys
    import time
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    rows = _lire(SORTIES / "tables" / "typologie_souple.csv")
    ecarts = mesurer(rows)
    out = calculer(rows)
    out["formes_differentes_de_la_table"] = ecarts
    (SORTIES / "tables" / "degrade.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        from . import pages_degrade as PDG
        (SORTIES / "typologie_degrade.html").write_text(PDG.page_degrade(out), encoding="utf-8")
        from . import pages
        pages.refaire_nav(SORTIES)
    except ImportError:
        pass
    print(json.dumps({k: out[k] for k in ("paires", "sans_partie_commune", "echelle", "sur_la_moitie", "valeurs_frequentes",
                                          "longueurs", "formes_differentes_de_la_table")}, ensure_ascii=False, indent=1))
    print(json.dumps(out["jugements"]["courbes"], ensure_ascii=False))
    print(json.dumps(out["jugements"]["validation_vue"], ensure_ascii=False))
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()

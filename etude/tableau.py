"""Le tableau général de la typologie (JOURNAL M-59) : forme × composition, vos jugements par case, ce que deviendraient
les familles selon les paires qui les construisent, la vue « à vérifier » et M-37 dans la nouvelle typologie.
Exploratoire : rien ne change dans le calcul. (python -m etude.tableau)"""

from __future__ import annotations

import collections
import csv
import json
import random
import statistics

from . import formes as FM
from .chemins import SORTIES

GRAINE = 20261201
VALIDATIONS = (("M-31", SORTIES / "tables" / "validation_cle.csv", SORTIES / "validation_reponses.csv"),
               ("M-47", SORTIES / "tables" / "validation_m47_cle.csv", SORTIES / "tables" / "validation_m47_reponses.csv"),
               ("M-48 bis", SORTIES / "tables" / "validation_m48_cle.csv", SORTIES / "tables" / "validation_m48_reponses.csv"),
               ("M-50", SORTIES / "tables" / "validation_m50_cle.csv", SORTIES / "tables" / "validation_m50_reponses.csv"))
COUPLES = set(FM.NATURES[:7])          # un mot pour un mot : تشابه et اختلاف


VUES = ("1 · variation d'un même texte", "2 · une partie partagée", "3 · des morceaux partagés", "4 · à vérifier")
ECHELLE = ("par bases", "par racines", "courte")


def zone_incertaine(x: dict) -> bool:
    """Une ouverture (ou une clôture) courte, le reste autre : un seul جزء court commun, au moins la moitié des mots,
    un trou de plusieurs mots sans couple mot pour mot."""
    return (x["composition"] == "continue · جزء court" and moitie(x) and "plusieurs mots" in x["trous"]
            and "un mot pour un mot" not in x["trous"])


def vue(x: dict) -> str:
    """M-59, proposition : les vues comme des zones du tableau général."""
    if zone_incertaine(x):
        return VUES[3]
    if moitie(x) or any(m in x["marques"] for m in ECHELLE):
        return VUES[0]
    if x["composition"].startswith("continue") or x["composition"].endswith("formule"):
        return VUES[1]
    return VUES[2]


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def moitie(x: dict) -> bool:
    return float(x["quantite"]) >= 0.5


def taux(rs: list[str]) -> dict:
    from .validation import wilson
    oui, non, inc = rs.count("oui"), rs.count("non"), rs.count("incertain")
    return {"paires": len(rs), "oui": oui, "non": non, "incertain": inc,
            "part_oui": oui / (oui + non) if oui + non else None, "wilson": wilson(oui, oui + non)}


def composantes(aretes: list[tuple[str, str]]) -> dict:
    parent: dict[str, str] = {}

    def trouver(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in aretes:
        ra, rb = trouver(a), trouver(b)
        if ra != rb:
            parent[ra] = rb
    tailles = collections.Counter(trouver(x) for x in parent)
    t = sorted(tailles.values(), reverse=True)
    return {"paires": len(aretes), "textes": len(parent), "parties": len(t), "plus_grande": t[0] if t else 0,
            "deuxieme": t[1] if len(t) > 1 else 0, "parties_de_20_ou_plus": sum(x >= 20 for x in t)}


def calculer() -> tuple[dict, dict]:
    rows = _lire(SORTIES / "tables" / "typologie_souple.csv")
    out: dict = {"paires": len(rows)}
    cases = collections.defaultdict(list)
    for x in rows:
        cases[(x["forme"], x["composition"])].append(x)
    rng = random.Random(GRAINE)
    grille, exemples = {}, {}
    for (f, c), xs in cases.items():
        trous = collections.Counter(x["trous"] for x in xs)
        nat = collections.Counter(n for x in xs for n in set(filter(None, x["natures"].split(" | "))))
        grille[f"{f} || {c}"] = {"forme": f, "composition": c, "paires": len(xs),
                                 "moitie": sum(moitie(x) for x in xs),
                                 "quantite_mediane": round(statistics.median(float(x["quantite"]) for x in xs), 3),
                                 "trous": trous.most_common(3), "natures": nat.most_common(4),
                                 "ancien": collections.Counter(x["type_ancien"] for x in xs).most_common(4)}
        exemples[f"{f} || {c}"] = rng.choice(sorted(xs, key=lambda x: (x["texte_a"], x["texte_b"])))
    out["grille"] = grille

    # vos jugements, par case
    par_textes = {}
    for x in rows:
        par_textes[(x["texte_a"], x["texte_b"])] = x
        par_textes[(x["texte_b"], x["texte_a"])] = x
    jug = []
    for nom, cle_p, rep_p in VALIDATIONS:
        rep_ = {int(z["num"]): z["reponse"].strip() for z in _lire(rep_p)}
        for c in _lire(cle_p):
            x = par_textes.get((c["texte_a"], c["texte_b"]))
            if x:
                jug.append({"validation": nom, "reponse": rep_.get(int(c["num"]), ""), "forme": x["forme"],
                            "composition": x["composition"], "moitie": moitie(x), "type_ancien": x["type_ancien"],
                            "marques": x["marques"], "trous": x["trous"], "x": x})
    out["jugements"] = {"retrouvees": len(jug)}
    out["jugements"]["par_case"] = {
        f"{f} || {c}": taux([j["reponse"] for j in jug if j["forme"] == f and j["composition"] == c])
        for f, c in {(j["forme"], j["composition"]) for j in jug}}
    out["jugements"]["par_composition_moitie"] = {
        f"{c} || {'au moins la moitié' if m else 'moins de la moitié'}":
            taux([j["reponse"] for j in jug if j["composition"] == c and j["moitie"] == m])
        for c, m in {(j["composition"], j["moitie"]) for j in jug}}
    out["jugements"]["par_forme_moitie"] = {
        f"{f} || {'au moins la moitié' if m else 'moins de la moitié'}":
            taux([j["reponse"] for j in jug if j["forme"] == f and j["moitie"] == m])
        for f, m in {(j["forme"], j["moitie"]) for j in jug}}

    # ce que deviendraient les familles
    var = [x for x in rows if moitie(x) and "par bases" not in x["marques"] and "par racines" not in x["marques"]
           and not ("à vérifier" in x["marques"] and x["type_ancien"] == "A3")]
    cont = [x for x in rows if x["composition"].startswith("continue")]
    form = [x for x in rows if x["composition"].endswith("formule")]
    cont_f = [x for x in rows if x["composition"] == "continue · formule"]
    ar = lambda xs: [(x["texte_a"], x["texte_b"]) for x in xs]  # noqa: E731
    out["familles"] = {"au moins la moitié (proche de la vue « variation »)": composantes(ar(var)),
                       "toutes les paires continues": composantes(ar(cont)),
                       "toutes les paires qui ont une formule": composantes(ar(form)),
                       "la moitié, plus les paires continues avec une formule": composantes(ar(var) + ar(cont_f))}

    # les vues proposées (zones du tableau) et vos jugements dans chacune
    vue_de = {}
    for x in rows:
        vue_de[(x["texte_a"], x["texte_b"])] = vue(x)
    out["vues"] = {}
    for v in VUES:
        xs = [x for x in rows if vue_de[(x["texte_a"], x["texte_b"])] == v]
        out["vues"][v] = {"paires": len(xs),
                          "par_forme": {f: sum(x["forme"] == f for x in xs) for f in FM.FORMES},
                          "jugements": taux([j["reponse"] for j in jug if vue(j["x"]) == v])}
    v1 = [x for x in rows if vue(x) == VUES[0] and "par bases" not in x["marques"] and "par racines" not in x["marques"]]
    out["familles"]["la vue 1 proposée (sans la zone incertaine)"] = composantes(ar(v1))

    # la vue « à vérifier »
    av = [x for x in rows if "à vérifier" in x["marques"] and x["type_ancien"] == "A3"]
    out["a_verifier"] = {"paires": len(av),
                         "cases": collections.Counter(f"{x['forme']} || {x['composition']}" for x in av).most_common(8),
                         "trous": collections.Counter(x["trous"] for x in av).most_common(5),
                         "m50_A3": collections.Counter(f"{j['forme']} || {j['composition']} || {j['trous']} : {j['reponse']}"
                                                       for j in jug if j["validation"] == "M-50"
                                                       and j["type_ancien"] == "A3").most_common(12)}

    # M-37 sur la nouvelle typologie
    couples = collections.Counter()
    for x in rows:
        for n in filter(None, x["natures"].split(" | ")):
            if n in COUPLES:
                couples[x["forme"]] += 1
    j = json.loads((SORTIES / "journal_calcul.json").read_text(encoding="utf-8"))
    out["m37"] = {"couples_dans_les_trous": sum(couples.values()), "par_forme": dict(couples),
                  "remplacements_m37_aujourdhui": j.get("mots", {}).get("souple", {}).get("remplacements")}
    return out, exemples


def main() -> None:
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    out, ex = calculer()
    (SORTIES / "tables" / "tableau.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        from . import pages_tableau as PTB
        (SORTIES / "typologie_tableau.html").write_text(PTB.page_tableau(out, ex), encoding="utf-8")
        from . import pages
        pages.refaire_nav(SORTIES)
    except ImportError:
        pass
    print(json.dumps({k: out[k] for k in ("familles", "a_verifier", "m37")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

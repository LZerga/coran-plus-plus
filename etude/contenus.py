"""Classer par la forme **et** par le contenu (JOURNAL M-60) : un groupe par partie commune identique, sans proche en
proche ; comparaison avec les parties reliées de proche en proche ; le même contenu sous plusieurs formes ;
l'emboîtement des groupes (l'arbre). Exploratoire : rien ne change dans le calcul. (python -m etude.contenus)"""

from __future__ import annotations

import collections
import csv
import json
import random
import statistics

from . import formes as FM
from . import tableau as TB
from .chemins import ETUDE_DIR, SORTIES

SEP = " … "
GRAINE = 20261130
CONTINUES = ("début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢")


def contenu(A, f: FM.Forme) -> str:
    """Les blocs communs, mot pour mot, dans l'ordre du texte A ; forme croisée : le plus petit des deux ordres (celui de
    A, celui de B), pour que la paire ait le même contenu dans les deux sens."""
    if not f.blocs:
        return ""
    blocs = [" ".join(A[k].form for k in range(i, i + n)) for i, _, n in f.blocs]
    if f.parallele:
        return SEP.join(blocs)
    ordre_b = [s for _, s in sorted(zip((j for _, j, _ in f.blocs), blocs))]
    return min(SEP.join(blocs), SEP.join(ordre_b))


SORTES = ("sans racine seulement", "à racine seulement", "mêlée")


def sorte(A, f: FM.Forme) -> str:
    """M-84 : la sorte de la partie commune, d'après la racine de ses mots dans l'annotation (texte A) : sans racine
    seulement, à racine seulement, ou mêlée ; « » sans partie commune."""
    r = {A[k].root is not None for i, _, n in f.blocs for k in range(i, i + n)}
    return "" if not r else SORTES[2] if len(r) == 2 else SORTES[1] if True in r else SORTES[0]


def parent(forme: str, c: str, cles: set[tuple[str, str]]) -> str | None:
    """Le groupe le plus proche qui a un contenu plus court du côté fixe, dans la même forme : fin commune, même fin ;
    début commun, même début ; milieu, contenu inclus. Seulement pour une partie continue."""
    if forme not in CONTINUES or SEP in c:
        return None
    w = c.split()
    for n in range(len(w) - 1, 0, -1):
        if forme == CONTINUES[0]:
            cands = [w[:n]]
        elif forme == CONTINUES[1]:
            cands = [w[-n:]]
        else:
            cands = [w[k:k + n] for k in range(len(w) - n + 1)]
        for s in cands:
            if (forme, " ".join(s)) in cles:
                return " ".join(s)
    return None


def grouper(paires: list[tuple[str, str, str, str]]) -> dict[tuple[str, str], dict]:
    """paires : (forme, contenu, texte a, texte b) → {clé : {paires, textes}}."""
    g: dict[tuple[str, str], dict] = {}
    for f, c, a, b in paires:
        x = g.setdefault((f, c), {"paires": 0, "textes": set()})
        x["paires"] += 1
        x["textes"].update((a, b))
    return g


def profondeurs(groupes: dict) -> dict[tuple[str, str], int]:
    cles = set(groupes)
    par = {k: parent(k[0], k[1], cles) for k in cles}
    prof: dict[tuple[str, str], int] = {}

    def p(k):
        if k not in prof:
            q = par[k]
            prof[k] = 0 if q is None else 1 + p((k[0], q))
        return prof[k]

    for k in cles:
        p(k)
    return prof, par


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def contenus_des_paires(rows: list[dict]) -> tuple[list[tuple[str, bool]], int]:
    """Recalcule la forme de chaque paire (comme M-58) pour en lire le contenu."""
    import yaml

    from . import corpus as C
    from . import pairs as P
    from . import portes as PO
    from . import recensement as R
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    r = R.recenser(C.load(), "souple", params)
    T = r.textes
    Q = PO.surveilles(T, params)
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    out, ecarts = [], 0
    for x in rows:
        A, B = T[idx[x["texte_a"]]].seg.els, T[idx[x["texte_b"]]].seg.els
        f = FM.forme(A, B, Q, P.compare(A, B), sans_isoles=True)
        ecarts += f.forme != x["forme"]
        out.append((contenu(A, f), f.ancres > 0))
    return out, ecarts


def calculer(rows: list[dict], cont: list[tuple[str, bool]]) -> tuple[dict, list[dict], dict]:
    out: dict = {"paires": len(rows)}
    for x, (c, a) in zip(rows, cont):
        x["contenu"], x["ancre"], x["vue"] = c, a, TB.vue(x)
    avec = [x for x in rows if x["contenu"]]
    g = grouper([(x["forme"], x["contenu"], x["texte_a"], x["texte_b"]) for x in avec])
    prof, par = profondeurs(g)
    membres = collections.defaultdict(list)
    for x in avec:
        membres[(x["forme"], x["contenu"])].append(x)

    tailles = [len(v["textes"]) for v in g.values()]
    out["groupes"] = {"groupes": len(g), "paires_avec_contenu": len(avec),
                      "groupes_de_2_paires_ou_plus": sum(v["paires"] >= 2 for v in g.values()),
                      "paires_dans_un_groupe_de_2_paires_ou_plus": sum(v["paires"] for v in g.values() if v["paires"] >= 2),
                      "plus_grand_groupe_textes": max(tailles), "textes_mediane": statistics.median(tailles)}
    bornes = ((2, 2), (3, 3), (4, 5), (6, 10), (11, 20), (21, 50), (51, 10 ** 6))
    out["tailles"] = {(f"{a}" if a == b else f"{a}–{b}" if b < 10 ** 6 else f"{a} et plus"):
                      {"groupes": sum(a <= t <= b for t in tailles),
                       "paires": sum(v["paires"] for v in g.values() if a <= len(v["textes"]) <= b)}
                      for a, b in bornes}

    # par forme : groupes par contenu contre parties reliées de proche en proche
    out["par_forme"] = {}
    for f in FM.FORMES[:-1]:
        xs = [x for x in avec if x["forme"] == f]
        gf = {k: v for k, v in g.items() if k[0] == f}
        out["par_forme"][f] = {
            "paires": len(xs), "groupes": len(gf),
            "paires_groupees": sum(v["paires"] for v in gf.values() if v["paires"] >= 2),
            "plus_grand_groupe": max((len(v["textes"]) for v in gf.values()), default=0),
            "proche_en_proche": TB.composantes([(x["texte_a"], x["texte_b"]) for x in xs])}
    out["proche_en_proche_toutes"] = TB.composantes([(x["texte_a"], x["texte_b"]) for x in avec])

    # par vue proposée (M-59)
    out["par_vue"] = {}
    for v in TB.VUES:
        xs = [x for x in avec if x["vue"] == v]
        ks = collections.Counter((x["forme"], x["contenu"]) for x in xs)
        out["par_vue"][v] = {"paires": len(xs), "groupes": len(ks),
                             "paires_groupees": sum(n for n in ks.values() if n >= 2),
                             "plus_grand_groupe_paires": max(ks.values(), default=0)}

    # pour chaque texte : le nombre de groupes où il entre
    n_gr = collections.Counter()
    for k, v in g.items():
        for t in v["textes"]:
            n_gr[t] += 1
    vals = list(n_gr.values())
    out["par_texte"] = {"textes": len(vals), "mediane": statistics.median(vals), "max": max(vals),
                        "un_seul_groupe": sum(v == 1 for v in vals),
                        "repartition": {k: sum(1 for v in vals if a <= v <= b) for k, (a, b) in
                                        {"1": (1, 1), "2": (2, 2), "3–4": (3, 4), "5–9": (5, 9), "10–19": (10, 19),
                                         "20 et plus": (20, 10 ** 6)}.items()}}

    # ajouté après lecture des premiers résultats : les groupes dont la partie commune n'a que des mots surveillés
    ancre = {(x["forme"], x["contenu"]): x["ancre"] for x in avec}
    out["sans_ancre"] = {"groupes": sum(not a for a in ancre.values()),
                         "paires": sum(not x["ancre"] for x in avec),
                         "par_vue": {v: [sum(not x["ancre"] for x in avec if x["vue"] == v),
                                         sum(x["vue"] == v for x in avec)] for v in TB.VUES},
                         "plus_grand_ancre": max(len(v["textes"]) for k, v in g.items() if ancre[k]),
                         "grands": sorted(((k[0], k[1], len(v["textes"]), v["paires"]) for k, v in g.items()
                                           if not ancre[k]), key=lambda z: -z[2])[:12]}

    # le même contenu sous plusieurs formes
    sous = collections.defaultdict(dict)
    for (f, c), v in g.items():
        sous[c][f] = len(v["textes"])
    multi = {c: d for c, d in sous.items() if len(d) >= 2}
    out["plusieurs_formes"] = {"contenus": len(sous), "sous_2_formes_ou_plus": len(multi),
                               "exemples": sorted(((c, d) for c, d in multi.items()),
                                                  key=lambda z: -sum(z[1].values()))[:12]}

    # l'emboîtement
    cont_g = [k for k in g if k[0] in CONTINUES and SEP not in k[1]]
    out["emboitement"] = {"groupes_continus": len(cont_g), "avec_parent": sum(par[k] is not None for k in cont_g),
                          "profondeur_max": max(prof[k] for k in cont_g),
                          "par_profondeur": dict(sorted(collections.Counter(prof[k] for k in cont_g).items()))}
    enfants = collections.defaultdict(list)
    for k in cont_g:
        if par[k] is not None:
            enfants[(k[0], par[k])].append(k)

    def branche(k):
        """Le groupe et ses descendants, les plus grands d'abord, sur 3 niveaux au plus."""
        return {"forme": k[0], "contenu": k[1], "textes": len(g[k]["textes"]), "paires": g[k]["paires"],
                "enfants": [branche(e) for e in sorted(enfants[k], key=lambda e: -len(g[e]["textes"]))[:6]]
                if prof[k] < 3 else []}

    racines = [k for k in cont_g if par[k] is None and enfants[k]]
    out["branches"] = [branche(k) for k in sorted(racines, key=lambda k: -sum(1 for e in cont_g if par[e] == k[1]
                                                                           and e[0] == k[0]) - len(g[k]["textes"]))[:8]]

    # les plus grands groupes, et la table complète
    table = []
    for k, v in g.items():
        xs = membres[k]
        table.append({"forme": k[0], "composition": collections.Counter(x["composition"] for x in xs).most_common(1)[0][0],
                      "contenu": k[1], "ancre": "oui" if ancre[k] else "non",
                      "textes": len(v["textes"]), "paires": v["paires"], "parent": par[k] or "",
                      "profondeur": prof.get(k, 0) if k in prof else 0,
                      "vues": " | ".join(f"{a} : {b}" for a, b in collections.Counter(x["vue"] for x in xs).most_common()),
                      "refs": " ; ".join(sorted({r for x in xs for r in (x["refs_a"].split()[0], x["refs_b"].split()[0])},
                                                key=lambda s: tuple(int(z) for z in s.split(":")))[:12])})
    table.sort(key=lambda z: (-z["textes"], -z["paires"], z["forme"], z["contenu"]))
    out["plus_grands"] = table[:40]

    # un exemple qui montre la différence : un texte B dans deux groupes, avec A et C qui ne partagent rien
    paires_set = {(x["texte_a"], x["texte_b"]) for x in rows} | {(x["texte_b"], x["texte_a"]) for x in rows}
    par_texte = collections.defaultdict(list)
    for x in avec:
        if x["vue"] == TB.VUES[1]:
            par_texte[x["texte_a"]].append(x)
            par_texte[x["texte_b"]].append(x)
    rng = random.Random(GRAINE)
    cands = []
    for b, xs in sorted(par_texte.items()):
        if len(b.split()) > 14:
            continue
        for x in xs:
            for y in xs:
                if (x["forme"], x["contenu"]) < (y["forme"], y["contenu"]) and x["forme"] != y["forme"]:
                    a = x["texte_b"] if x["texte_a"] == b else x["texte_a"]
                    c = y["texte_b"] if y["texte_a"] == b else y["texte_a"]
                    if (a != c and (a, c) not in paires_set and len(a.split()) <= 14 and len(c.split()) <= 14
                            and not set(a.split()) & set(c.split()) and x["ancre"] and y["ancre"]):
                        cands.append((b, x, y))
    out["exemple"] = None
    if cands:
        b, x, y = rng.choice(cands)
        out["exemple"] = {"b": b, "x": x, "y": y}
    return out, table, g


def main() -> None:
    import sys
    import time
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    rows = _lire(SORTIES / "tables" / "typologie_souple.csv")
    cont, ecarts = contenus_des_paires(rows)
    out, table, _ = calculer(rows, cont)
    out["formes_differentes_de_la_table"] = ecarts
    with open(SORTIES / "tables" / "contenus_groupes.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    (SORTIES / "tables" / "contenus.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=list),
                                                       encoding="utf-8")
    try:
        from . import pages_contenus as PCO
        (SORTIES / "typologie_contenus.html").write_text(PCO.page_contenus(out), encoding="utf-8")
        from . import pages
        pages.refaire_nav(SORTIES)
    except ImportError:
        pass
    print(json.dumps({k: out[k] for k in ("groupes", "tailles", "par_forme", "proche_en_proche_toutes", "par_vue",
                                          "par_texte", "emboitement", "sans_ancre", "formes_differentes_de_la_table")},
                     ensure_ascii=False, indent=1))
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()

"""La répétition dans un texte, lue comme une structure (JOURNAL M-71, essai de M-68 (5)) : dans chaque texte, les unités
qui s'y répètent (un mot ou une suite de mots) ; chaque paire réécrite avec des variables (X, Y…) pour ces unités, et la
relation entre ses deux textes (même structure ; une fois d'un côté, répétée de l'autre…). Trois variantes de ce qui
compte comme unité :
  (a) une suite d'au moins 2 mots ;
  (b) (a), plus un mot seul à racine (racine lue dans l'annotation) ;
  (c) (b), plus un mot seul sans racine, jamais la واو seule.
Contrôle au hasard, interne au Coran : H1, mots mélangés dans chaque texte ; H2, mots mélangés entre les textes.
Exploratoire : rien d'autre ne change. (python -m etude.variables)"""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time
from dataclasses import dataclass

from .chemins import SORTIES

GRAINE = 20261205
TIRAGES = 20
VARIANTES = ("a", "b", "c")
NOMS_VARIANTES = {"a": "(a) suites de 2 mots ou plus", "b": "(b) + mot seul à racine",
                  "c": "(c) + mot seul sans racine"}
WAW = "و"
TEXTE = "c_texte"        # la variante (c) lue texte par texte (M-71), gardée pour comparer (M-79)
LETTRES = "XYZUVWPQRST"
RELATIONS = ("une fois / répétée", "répétée des deux côtés, pas autant", "répétée d'un côté, absente de l'autre",
             "même structure", "prise dans une unité plus longue")


def admise(u: tuple[str, ...], a_racine: bool, variante: str) -> bool:
    """L'unité `u` compte-t-elle dans la variante ? Une suite (2 mots ou plus) compte toujours ; un mot seul à racine
    à partir de (b) ; un mot seul sans racine en (c), sauf la واو."""
    if len(u) >= 2:
        return True
    if variante == "a":
        return False
    if a_racine:
        return True
    return variante == "c" and u[0] != WAW


def _placer(forms: list[str], u: tuple[str, ...], pris: list[bool]) -> list[int]:
    """Les places de `u` dans `forms`, de gauche à droite, sans chevauchement, hors des places déjà prises."""
    n, out, k = len(u), [], 0
    while k + n <= len(forms):
        if tuple(forms[k:k + n]) == u and not any(pris[k:k + n]):
            out.append(k)
            k += n
        else:
            k += 1
    return out


def unites(forms: list[str], racines: list[bool], variante: str,
           pris: list[bool] | None = None) -> list[tuple[tuple[str, ...], list[int]]]:
    """Les unités répétées d'un texte : les plus longues d'abord ; à longueur égale, la plus fréquente puis la première
    dans le texte. Une unité prend ses places ; les suivantes ne cherchent que dans les places restantes (`pris` : des
    places déjà prises, qui sont alors remplies en place)."""
    L = len(forms)
    pris = pris if pris is not None else [False] * L
    out = []
    for n in range(L // 2, 0, -1):
        if n == 1 and variante == "a":
            break
        premiere: dict[tuple[str, ...], int] = {}
        compte: collections.Counter = collections.Counter()
        for i in range(L - n + 1):
            if any(pris[i:i + n]):
                continue
            u = tuple(forms[i:i + n])
            premiere.setdefault(u, i)
            compte[u] += 1
        for u in sorted((u for u, c in compte.items() if c >= 2), key=lambda u: (-compte[u], premiere[u])):
            if not admise(u, racines[premiere[u]], variante):
                continue
            pos = _placer(forms, u, pris)
            if len(pos) < 2:
                continue
            for p in pos:
                for k in range(p, p + n):
                    pris[k] = True
            out.append((u, pos))
    return out


def relation(n: int, m: int) -> str:
    if max(n, m) < 2:
        return RELATIONS[4]
    if min(n, m) == 0:
        return RELATIONS[2]
    if min(n, m) == 1:
        return RELATIONS[0]
    return RELATIONS[3] if n == m else RELATIONS[1]


@dataclass
class Ecriture:
    """Une paire écrite avec des variables."""
    a: str                      # le texte A réécrit (« … X … »)
    b: str
    legende: str                # « X = مَا فِى ; Y = … »
    motif: str                  # les seules variables, dans l'ordre : « X / X X »
    relations: list[str]        # une par unité
    classe: str                 # « sans unité », ou la relation la plus forte (ordre de RELATIONS)


def _prendre(pos: list[int], n: int, pris: list[bool]) -> None:
    for p in pos:
        for k in range(p, p + n):
            pris[k] = True


def communes(A: list[str], ra: list[bool], B: list[str], rb: list[bool], variante: str, pa: list[bool],
             pb: list[bool]) -> dict[tuple[str, ...], tuple[list[int], list[int]]]:
    """M-72 (2), lecture par paire, premier temps : les unités qui se répètent dans un texte **et** se trouvent dans
    l'autre, les plus longues d'abord (à longueur égale : la plus fréquente, puis la première dans A)."""
    places = {}
    for n in range(max(len(A), len(B)) // 2, 0, -1):
        if n == 1 and variante == "a":
            break
        def grams(T, pris):
            return {tuple(T[i:i + n]): i for i in range(len(T) - n, -1, -1) if not any(pris[i:i + n])}
        ga, gb = grams(A, pa), grams(B, pb)
        cands = []
        for u in set(ga) & set(gb):
            if not admise(u, ra[ga[u]], variante):
                continue
            xa, xb = _placer(A, u, pa), _placer(B, u, pb)
            if xa and xb and max(len(xa), len(xb)) >= 2:
                cands.append((-(len(xa) + len(xb)), ga[u], u))
        for _, _, u in sorted(cands):
            xa, xb = _placer(A, u, pa), _placer(B, u, pb)       # les places ont pu être prises par une unité voisine
            if xa and xb and max(len(xa), len(xb)) >= 2:
                _prendre(xa, n, pa)
                _prendre(xb, n, pb)
                places[u] = (xa, xb)
    return places


def ecrire_paire(A: list[str], ra: list[bool], B: list[str], rb: list[bool], variante: str,
                 par_paire: bool = True) -> Ecriture:
    """La paire écrite avec des variables. Par paire (M-72 (2), décision de l'auteur) : d'abord ce qui se répète et se
    trouve aussi dans l'autre texte, puis ce qui ne se répète que dans un texte. Texte par texte (M-71) :
    `par_paire=False`."""
    pa, pb = [False] * len(A), [False] * len(B)
    places = communes(A, ra, B, rb, variante, pa, pb) if par_paire else {}
    ca, cb = list(pa), list(pb)
    us = {u for u, _ in unites(A, ra, variante, ca)} | {u for u, _ in unites(B, rb, variante, cb)}
    if not us and not places:
        return Ecriture(" ".join(A), " ".join(B), "", "", [], "sans unité")
    def premiere(u):                       # ordre fixe à longueur égale (M-79 : l'ordre d'un ensemble varie d'un lancement à l'autre)
        n = len(u)
        ia = next((i for i in range(len(A) - n + 1) if tuple(A[i:i + n]) == u), len(A))
        ib = next((i for i in range(len(B) - n + 1) if tuple(B[i:i + n]) == u), len(B))
        return (ia, ib, u)

    for u in sorted(us - set(places), key=lambda u: (-len(u), premiere(u))):   # les plus longues d'abord, dans les deux textes
        xa, xb = _placer(A, u, pa), _placer(B, u, pb)
        _prendre(xa, len(u), pa)
        _prendre(xb, len(u), pb)
        places[u] = (xa, xb)
    debuts_a = {p: u for u, (xa, _) in places.items() for p in xa}
    debuts_b = {p: u for u, (_, xb) in places.items() for p in xb}
    nom: dict[tuple[str, ...], str] = {}
    for deb in (debuts_a, debuts_b):
        for p in sorted(deb):
            u = deb[p]
            if u not in nom:
                k = len(nom)
                nom[u] = LETTRES[k] if k < len(LETTRES) else f"X{k}"

    def reecrire(T: list[str], deb: dict) -> tuple[str, str]:
        out, motif, k = [], [], 0
        while k < len(T):
            if k in deb:
                out.append(nom[deb[k]])
                motif.append(nom[deb[k]])
                k += len(deb[k])
            else:
                out.append(T[k])
                k += 1
        return " ".join(out), " ".join(motif) or "—"

    a, ma = reecrire(A, debuts_a)
    b, mb = reecrire(B, debuts_b)
    rels = [relation(len(places[u][0]), len(places[u][1])) for u in sorted(nom, key=nom.get)]
    classe = next((r for r in RELATIONS if r in rels), "sans unité")
    if classe == RELATIONS[3] and any(r != RELATIONS[3] for r in rels):     # « même structure » : toutes les unités
        classe = next(r for r in RELATIONS if r in rels and r != RELATIONS[3])
    legende = " ; ".join(f"{nom[u]} = {' '.join(u)}" for u in sorted(nom, key=nom.get))
    return Ecriture(a, b, legende, f"{ma} / {mb}", rels, classe)


# --- les textes du Coran et le hasard ------------------------------------------------------------------------------

def compter(textes: list[tuple[list[str], list[bool]]]) -> dict:
    """Par variante : textes qui ont au moins une unité ; et, en (c), le nombre de textes où chaque unité est répétée."""
    out = {v: 0 for v in VARIANTES}
    par_unite: collections.Counter = collections.Counter()
    for forms, rac in textes:
        uc = unites(forms, rac, "c")
        if not uc:
            continue
        out["c"] += 1
        par_unite.update({u for u, _ in uc})
        out["b"] += bool(unites(forms, rac, "b"))
        out["a"] += any(len(u) >= 2 for u, _ in uc)        # les suites sont cherchées avant les mots seuls
    return {"textes": out, "par_unite": par_unite}


def melanges(textes: list[tuple[list[str], list[bool]]], graine: int = GRAINE, tirages: int = TIRAGES):
    """H1 : mots mélangés dans chaque texte ; H2 : mots (avec leur racine) mélangés entre tous les textes."""
    rng = random.Random(graine)
    h1, h2 = [], []
    tous = [(f, r) for forms, rac in textes for f, r in zip(forms, rac)]
    for _ in range(tirages):
        m = []
        for forms, rac in textes:
            x = list(zip(forms, rac))
            rng.shuffle(x)
            m.append(([f for f, _ in x], [r for _, r in x]))
        h1.append(compter(m))
        x = list(tous)
        rng.shuffle(x)
        m, k = [], 0
        for forms, _ in textes:
            seg = x[k:k + len(forms)]
            k += len(forms)
            m.append(([f for f, _ in seg], [r for _, r in seg]))
        h2.append(compter(m))
    return h1, h2


def _lire(p) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sources_jugements():
    from . import tableau as TB
    t = SORTIES / "tables"
    return list(TB.VALIDATIONS) + [("M-63", t / "validation_m63_cle.csv", t / "validation_m63_reponses.csv"),
                                   ("M-67", t / "validation_m67_cle.csv", t / "validation_m67_reponses.csv")]


def jugements(par_textes: dict[frozenset, int]) -> list[dict]:
    out = []
    for nom, cle_p, rep_p in sources_jugements():
        if not (cle_p.exists() and rep_p.exists()):
            continue
        rep = {int(z["num"]): (z["reponse"].strip(), z.get("commentaire", "") or "") for z in _lire(rep_p)}
        for c in _lire(cle_p):
            k = par_textes.get(frozenset((c["texte_a"], c["texte_b"])))
            r, com = rep.get(int(c["num"]), ("", ""))
            if k is not None and r:
                out.append({"periode": nom, "num": int(c["num"]), "paire": k, "reponse": r, "commentaire": com})
    return out


def calculer(r, rows: list[dict], graine: int = GRAINE, tirages: int = TIRAGES) -> dict:
    T = r.textes
    txt = [([e.form for e in t.seg.els], [e.root is not None for e in t.seg.els]) for t in T]
    idx = {" ".join(f): k for k, (f, _) in enumerate(txt)}
    obs = compter(txt)
    h1, h2 = melanges(txt, graine, tirages)
    racine_de = {}
    for forms, rac in txt:
        for f, x in zip(forms, rac):
            racine_de.setdefault(f, x)
    paires = []
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        e = {v: ecrire_paire(*txt[a], *txt[b], v) for v in VARIANTES}            # par paire (M-72 (2), M-79)
        e[TEXTE] = ecrire_paire(*txt[a], *txt[b], "c", par_paire=False)           # (c) texte par texte (M-71), pour comparer
        paires.append({"a": a, "b": b, "ecr": e})
    par_textes = {frozenset((rows[k]["texte_a"], rows[k]["texte_b"])): k for k in range(len(rows))}
    jug = jugements(par_textes)
    return {"T": T, "txt": txt, "obs": obs, "h1": h1, "h2": h2, "paires": paires, "jug": jug, "racine": racine_de}


def _stats(vals: list[int]) -> dict:
    return {"moyenne": round(sum(vals) / len(vals), 1), "max": max(vals)} if vals else {"moyenne": 0, "max": 0}


def variante_min(u: tuple[str, ...], a_racine: bool) -> str:
    return "a" if len(u) >= 2 else ("b" if a_racine else "c")


def marque(n: int, h: list[int]) -> str:
    """« dans le hasard » : l'observé ne dépasse pas le plus haut des tirages (M-71, point 3) ; « moins qu'au hasard » :
    il est sous le plus bas (description ajoutée au protocole, dite au journal)."""
    if n < min(h):
        return "moins qu'au hasard"
    return "dans le hasard" if n <= max(h) else ""


def table_unites(c: dict) -> list[dict]:
    out = []
    for u, n in c["obs"]["par_unite"].most_common():
        h1 = [h["par_unite"][u] for h in c["h1"]]
        h2 = [h["par_unite"][u] for h in c["h2"]]
        out.append({"unite": " ".join(u), "mots": len(u), "variante": variante_min(u, c["racine"].get(u[0], False)),
                    "textes": n, "h1_moyen": round(sum(h1) / len(h1), 2), "h1_max": max(h1),
                    "h2_moyen": round(sum(h2) / len(h2), 2), "h2_max": max(h2),
                    "marque_h1": marque(n, h1), "marque_h2": marque(n, h2)})
    return out


def resume(c: dict) -> dict:
    o = c["obs"]["textes"]
    s = {"textes": len(c["T"]), "paires": len(c["paires"]), "tirages": len(c["h1"]), "graine": GRAINE,
         "textes_avec_unite": {}, "paires_par_classe": {}, "unites_par_relation": {}, "motifs": {}, "jugements": {}}
    for v in VARIANTES:
        s["textes_avec_unite"][v] = {"observe": o[v], "H1": _stats([h["textes"][v] for h in c["h1"]]),
                                     "H2": _stats([h["textes"][v] for h in c["h2"]])}
        cl = collections.Counter(p["ecr"][v].classe for p in c["paires"])
        s["paires_par_classe"][v] = {k: cl[k] for k in ("sans unité",) + RELATIONS}
        ur = collections.Counter(r for p in c["paires"] for r in p["ecr"][v].relations)
        s["unites_par_relation"][v] = {k: ur[k] for k in RELATIONS}
        mo = collections.Counter(p["ecr"][v].motif for p in c["paires"] if p["ecr"][v].motif)
        s["motifs"][v] = mo.most_common(12)
        js = [j for j in c["jug"]]
        jc = collections.defaultdict(collections.Counter)
        for j in js:
            jc[c["paires"][j["paire"]]["ecr"][v].classe][j["reponse"]] += 1
        s["jugements"][v] = {k: dict(jc[k]) for k in ("sans unité",) + RELATIONS if jc[k]}
    s["jugements_retrouves"] = len(c["jug"])
    # M-79 : la variante (c) lue par paire, contre la même variante lue texte par texte
    cp = {k: collections.Counter(p["ecr"][k].classe for p in c["paires"]) for k in ("c", TEXTE)}
    s["lecture"] = {k: {r: cp[k][r] for r in ("sans unité",) + RELATIONS} for k in cp}
    s["lecture_changees"] = sum(p["ecr"]["c"].classe != p["ecr"][TEXTE].classe for p in c["paires"])
    s["lecture_ecriture_changee"] = sum((p["ecr"]["c"].a, p["ecr"]["c"].b) != (p["ecr"][TEXTE].a, p["ecr"][TEXTE].b)
                                        for p in c["paires"])
    jt = collections.defaultdict(collections.Counter)
    for j in c["jug"]:
        jt[c["paires"][j["paire"]]["ecr"][TEXTE].classe][j["reponse"]] += 1
    s["jugements_texte_par_texte"] = {k: dict(jt[k]) for k in ("sans unité",) + RELATIONS if jt[k]}
    tu = table_unites(c)
    s["unites"] = {v: sum(x["variante"] <= v for x in tu) for v in VARIANTES}
    s["unites_marques"] = {v: {h: dict(collections.Counter(x[f"marque_{h}"] or "au-dessus" for x in tu
                                                            if x["variante"] <= v)) for h in ("h1", "h2")}
                           for v in VARIANTES}
    # au-dessus du hasard : une suite, au-dessus de H1 et de H2 ; un mot seul, au-dessus de H2 (H1 garde les mots de
    # chaque texte : il ne peut pas dire si un mot seul revient plus qu'au hasard)
    s["unites_au_dessus"] = {v: sum(x["variante"] <= v and not x["marque_h2"] and (x["mots"] == 1 or not x["marque_h1"])
                                    for x in tu) for v in VARIANTES}
    return s


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_variables as PV
    from . import recensement as R
    from .chemins import ETUDE_DIR
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    d = "souple"
    r = R.recenser(C.load(), d, params)
    rows = _lire(SORTIES / "tables" / f"typologie_{d}.csv")
    c = calculer(r, rows)
    s = resume(c)
    tu = table_unites(c)
    tables = SORTIES / "tables"
    with open(tables / f"variables_unites_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tu[0]))
        w.writeheader()
        w.writerows(tu)
    with open(tables / f"variables_paires_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
        cols = ["texte_a", "refs_a", "texte_b", "refs_b"] + [f"{k}_{v}" for v in VARIANTES + (TEXTE,)
                                                             for k in ("classe", "ecriture_a", "ecriture_b", "legende")]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in c["paires"]:
            if p["ecr"]["c"].classe == "sans unité":
                continue
            ta, tb = c["T"][p["a"]], c["T"][p["b"]]
            z = {"texte_a": " ".join(ta.forms), "refs_a": " ".join(ta.refs), "texte_b": " ".join(tb.forms),
                 "refs_b": " ".join(tb.refs)}
            for v in VARIANTES + (TEXTE,):
                e = p["ecr"][v]
                z.update({f"classe_{v}": e.classe, f"ecriture_a_{v}": e.a, f"ecriture_b_{v}": e.b, f"legende_{v}": e.legende})
            w.writerow(z)
    s["duree_s"] = round(time.time() - t0)
    (tables / "variables.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / f"variables_{d}.html").write_text(PV.page_variables(s, c, tu), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print(json.dumps({k: v for k, v in s.items() if k != "motifs"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

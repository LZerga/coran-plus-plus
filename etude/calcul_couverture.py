"""Calcul de M-42 : couverture du Coran et paires manquées (python -m etude.calcul_couverture). Écrit
sorties/couverture.html et sorties/tables/couverture.json. Exploratoire : n'entre pas dans le calcul principal."""

from __future__ import annotations

import collections
import json
import subprocess
import sys
import time
from types import SimpleNamespace

import numpy as np
import yaml

from . import corpus as C
from . import pairs as P
from . import portes as PO
from . import variations as V
from .calcul_arbres import textes_de
from .chemins import ETUDE_DIR, SORTIES


def _surveilles_bases(T, params, cle=lambda e: e.base) -> set[str]:
    """Comme les mots surveillés, mais sur les bases (ou une autre écriture `cle`) : sans racine, ou dans au moins
    2 % des textes."""
    sorte = collections.defaultdict(set)
    for t in T:
        for e in t.seg.els:
            sorte[cle(e)].add(e.kind)
    sans = {b for b, k in sorte.items() if k == {"harf"}}
    df = collections.Counter(b for t in T for b in {cle(e) for e in t.seg.els})
    return sans | {b for b, c in df.items() if c >= params["porte"]["frequent"] * len(T)}


def racine_ou_forme(e) -> str:
    """M-44 : le mot écrit par sa racine quand il en a une (le même ensemble des صيغ), sinon par sa forme."""
    return e.root or e.form


def communs_bruts(F, nmin: int) -> dict[tuple[int, int], int]:
    """Paires (i < j) qui ont au moins `nmin` formes distinctes communes, tous mots compris."""
    voc, items = {}, []
    for x in F:
        items.append(sorted({voc.setdefault(f, len(voc)) for f in x}))
    post = collections.defaultdict(list)
    for k, it in enumerate(items):
        for v in it:
            post[v].append(k)
    post = {v: np.array(ks) for v, ks in post.items()}
    out = {}
    for i, it in enumerate(items):
        if len(it) < nmin:
            continue
        arr = np.concatenate([post[v] for v in it])
        arr = arr[arr > i]
        c = np.bincount(arr, minlength=len(F))
        for j in np.nonzero(c >= nmin)[0]:
            out[(i, int(j))] = int(c[j])
    return out


def couverture(units, d, params) -> dict:
    T = textes_de(units, d, params)
    F = [t.forms for t in T]
    po = PO.ouvrir(SimpleNamespace(textes=T, decoupage=d), params)
    vue = {}
    for f in po.fiches:
        v = PO.nom_vue(f, params)
        for k in (f.a, f.b):
            vue.setdefault(k, set()).add(v)
    cle = {tuple(t.forms): t.k for t in T}
    segs = V.load_segments(units, d)
    nocc = collections.Counter(cle[tuple(e.form for e in s.els)] for s in segs)
    cases = collections.Counter()
    mots, versets = collections.defaultdict(set), collections.defaultdict(set)
    par_sourate = collections.defaultdict(collections.Counter)
    for s in segs:
        k = cle[tuple(e.form for e in s.els)]
        if k in vue:
            cat = "en paire"
        elif nocc[k] >= 2:
            cat = "répété seulement"
        elif len(s.els) < params["niveaux"]["B"]:
            cat = "trop court (moins de 4 cases)"
        else:
            cat = "rien"
        cases[cat] += len(s.els)
        for e in s.els:
            mots[cat].add(e.ref.rstrip("abcdefgh"))          # le mot du texte (« 1:5:3a » et « 1:5:3b » : un mot)
            versets[cat].add(e.ref.rsplit(":", 1)[0])
        par_sourate[int(s.label.split(":")[0])][cat] += len(s.els)
        for v in vue.get(k, ()):
            cases["vue " + v] += len(s.els)
    tous_mots = set().union(*mots.values())
    tous_versets = set().union(*versets.values())
    # un mot / un verset compte dans la meilleure catégorie qui le touche
    ordre = ["en paire", "répété seulement", "trop court (moins de 4 cases)", "rien"]
    vus_m, vus_v, mots_c, vers_c = set(), set(), {}, {}
    for c in ordre:
        mots_c[c] = len(mots[c] - vus_m)
        vus_m |= mots[c]
        vers_c[c] = len(versets[c] - vus_v)
        vus_v |= versets[c]
    return {"T": T, "F": F, "po": po, "segments": len(segs), "textes": len(T), "fiches": len(po.fiches),
            "cases": dict(cases), "cases_total": sum(cases[c] for c in ordre),
            "mots": mots_c, "mots_total": len(tous_mots), "versets": vers_c, "versets_total": len(tous_versets),
            "par_sourate": {s: dict(v) for s, v in sorted(par_sourate.items())},
            "textes_en_paire": len(vue), "textes_courts": sum(len(t.forms) < params["niveaux"]["B"] for t in T),
            "occurrences_courts": sum(nocc[t.k] for t in T if len(t.forms) < params["niveaux"]["B"])}


def paires_courtes(T, Q: set[str]) -> dict:
    """(b), complément : paires de textes de 2 ou 3 cases qui ne diffèrent que par une seule zone et ont au moins 2 mots
    identiques (le critère des cadres courts du lot 4, M-26), ou au moins 2 mots identiques ou de même base."""
    court = [t for t in T if 2 <= len(t.forms) <= 3]
    post = collections.defaultdict(set)
    for t in court:
        for w in set(t.forms):
            if w not in Q:
                post[w].add(t.k)
        for u, v in zip(t.forms, t.forms[1:]):
            post[(u, v)].add(t.k)
    cand = {(a, b) for ks in post.values() for a in ks for b in ks if a < b}
    une_zone, par_base = [], 0
    for a, b in cand:
        res = P.compare(T[a].seg.els, T[b].seg.els, None)
        k = collections.Counter(c for _, c in res.matches.values())
        if k[0] >= 2 and len(PO.zones(res)) == 1:
            une_zone.append((a, b))
        elif k[0] + k[1] + k[2] >= 2 and len(PO.zones(res)) <= 1:
            par_base += 1
    une_zone.sort(key=lambda z: (-len(T[z[0]].refs) - len(T[z[1]].refs), z))
    return {"paires_une_zone": len(une_zone), "paires_par_base": par_base,
            "exemples": [_ex(T, a, b) for a, b in une_zone[:20]]}


def _ex(T, i, j, n=None) -> dict:
    return {"a": " ".join(T[i].forms), "refs_a": " ".join(T[i].refs[:4]), "b": " ".join(T[j].forms),
            "refs_b": " ".join(T[j].refs[:4]), **({"n": n} if n is not None else {})}


def sondes(units, cs: dict, ca: dict, params) -> dict:
    """Ce que la porte laisse dehors. M-117 : les sondes par bases (a) et par racines (e) sont retirées (l'échelle, M-46,
    prend leurs paires : il en restait 2 et 0)."""
    from . import hors_porte as HP
    T, F, po = cs["T"], cs["F"], cs["po"]
    dans = {(f.a, f.b) for f in po.fiches}
    tout = dans | {(f.a, f.b) for f in po.structures}
    nmin = params["porte"]["mots_comptes_min"]
    out = {}
    # (a) un texte court et un long, une zone, moins de la moitié du long
    cl = sorted(HP.court_long(T, po.surveilles, tout, params), key=lambda x: (-x[2], x[0], x[1]))
    out["court_long"] = {"paires": len(cl), "exemples": [_ex(T, a, b, round(p, 2)) for a, b, p in cl[:25]]}
    # (b) deux textes courts, une zone, sans mot non surveillé identique
    court = [k for k, x in enumerate(F) if 2 <= len(x) <= 3]
    post = collections.defaultdict(set)
    for k in court:
        for w in F[k]:
            post[w].add(k)
    deux = []
    for a, b in sorted({(a, b) for ks in post.values() for a in ks for b in ks if a < b} - tout):
        res = P.compare(T[a].seg.els, T[b].seg.els, None)
        if sum(c == 0 for _, c in res.matches.values()) >= 2 and len(PO.zones(res)) == 1:
            deux.append((a, b))
    out["courts"] = {"textes": cs["textes_courts"], "occurrences": cs["occurrences_courts"], "paires": len(deux),
                     "pris": sum(f.court for f in po.fiches), "exemples": [_ex(T, a, b) for a, b in deux[:12]]}
    # (c) mots surveillés seuls
    brut = communs_bruts(F, nmin)
    seuls = {k: n for k, n in brut.items() if k not in tout and min(len(F[k[0]]), len(F[k[1]])) >= params["niveaux"]["B"]}
    ex = sorted(seuls, key=lambda k: -seuls[k])
    out["surveilles"] = {"paires": len(seuls), "exemples": [_ex(T, i, j, seuls[(i, j)]) for i, j in ex[:12]]}
    # (d) coupure des segments : paires de versets sans aucun couple de segments en paire
    Ta = ca["T"]
    manquees = sorted(HP.versets_sans_segments(T, dans, Ta, ca["po"].fiches), key=lambda f: (-f.degre, -f.mots_communs))
    var = [f for f in manquees if PO.nom_vue(f, params) == "variation"]
    out["coupure"] = {"paires_versets": len(ca["po"].fiches), "sans_segments_en_paire": len(manquees),
                      "dont_variation": len(var),
                      "exemples": [_ex(Ta, f.a, f.b, round(f.degre, 2)) for f in manquees[:15]],
                      "exemples_variation": [_ex(Ta, f.a, f.b, round(f.degre, 2)) for f in var]}
    # ce que la porte a changé depuis M-42
    en_paire = {k for x in dans for k in x}
    seul_struct = {k for f in po.structures for k in (f.a, f.b)} - en_paire
    formules = {x["formule"] for x in _table("formules_souple.csv")}
    from . import description as DS
    out["porte"] = {"relue": sum(bool(f.lecture) for f in po.fiches), "structures": len(po.structures),
                    "textes_seulement_en_structure": len(seul_struct),
                    "formule_seule": sum(bool(DS.formule_seule(T[a].seg.els, T[b].seg.els, formules, params)) for a, b in dans)}
    return out


def _table(nom: str) -> list[dict]:
    import csv
    with open(SORTIES / "tables" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    code = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
    units = C.load()
    print("couverture : segments …", flush=True)
    cs = couverture(units, "souple", params)
    print("couverture : versets …", flush=True)
    ca = couverture(units, "aya", params)
    print("sondes …", flush=True)
    so = sondes(units, cs, ca, params)
    nettoie = lambda c: {k: v for k, v in c.items() if k not in ("T", "F", "po")}   # noqa: E731
    out = {"code": code, "date": time.strftime("%Y-%m-%d"), "souple": nettoie(cs), "aya": nettoie(ca), "sondes": so,
           "secondes": round(time.time() - t0, 1)}
    (SORTIES / "tables" / "couverture.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages_couverture as PC
    (SORTIES / "couverture.html").write_text(PC.page(out), encoding="utf-8")
    print("FIN", out["secondes"], flush=True)


if __name__ == "__main__":
    main()

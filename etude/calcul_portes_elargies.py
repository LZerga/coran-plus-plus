"""Calcul de M-45 : relation entre les portes par formes, par bases, par racines ; M-03 revue (textes courts face au
hasard). python -m etude.calcul_portes_elargies → sorties/portes_elargies.html, tables/portes_elargies.json."""

from __future__ import annotations

import collections
import json
import random
import subprocess
import sys
import time

import yaml

from . import corpus as C
from . import pairs as P
from . import portes as PO
from .calcul_couverture import _ex, _surveilles_bases, couverture, racine_ou_forme
from .chemins import ETUDE_DIR, SORTIES


class Reunion:
    def __init__(self, n):
        self.p = list(range(n))

    def __call__(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def joindre(self, a, b):
        self.p[self(a)] = self(b)


def paires_hors_formes(T, F, po, params) -> dict[str, list[tuple[int, int]]]:
    """Les paires qui atteignent la moitié des mots alignés seulement par les bases, ou seulement par les racines."""
    dans = {(f.a, f.b) for f in po.fiches}
    Fb = [[e.base for e in t.seg.els] for t in T]
    Fr = [[racine_ou_forme(e) for e in t.seg.els] for t in T]
    hors = (set(PO.porte1(Fb, _surveilles_bases(T, params), params)) |
            set(PO.porte1(Fr, _surveilles_bases(T, params, racine_ou_forme), params))) - dans
    out = {"bases": [], "racines": []}
    for i, j in hors:
        lmax = max(len(F[i]), len(F[j]))
        if min(len(F[i]), len(F[j])) < params["niveaux"]["B"]:
            continue
        k = collections.Counter(c for _, c in P.compare(T[i].seg.els, T[j].seg.els, None).matches.values())
        if k[0] >= 0.5 * lmax:
            continue
        if k[0] + k[1] + k[2] >= 0.5 * lmax:
            out["bases"].append((i, j))
        elif k[0] + k[1] + k[2] + k[3] >= 0.5 * lmax:
            out["racines"].append((i, j))
    return out


def relation(T, po, params, paires: dict) -> dict:
    var = [f for f in po.fiches if PO.nom_vue(f, params) == "variation"]
    en_paire = {k for f in po.fiches for k in (f.a, f.b)}
    voisins = collections.defaultdict(set)
    for f in po.fiches:
        voisins[f.a].add(f.b)
        voisins[f.b].add(f.a)
    U = Reunion(len(T))
    for f in var:
        U.joindre(f.a, f.b)
    out = {}
    for nom, ps in paires.items():
        c = collections.Counter()
        nouveaux = set()
        for i, j in ps:
            if j in voisins[i]:
                c["déjà une paire par formes"] += 1
            elif U(i) == U(j):
                c["déjà reliés de proche en proche"] += 1
            elif i in en_paire and j in en_paire:
                c["réunit deux ensembles"] += 1
            else:
                c["ajoute un texte sans paire"] += 1
                nouveaux |= {k for k in (i, j) if k not in en_paire}
        out[nom] = {"paires": len(ps), **dict(c), "textes_nouveaux": len(nouveaux)}
        for i, j in ps:
            U.joindre(i, j)          # les racines s'ajoutent après les bases : une échelle
    return out


def courtes(E: list[list], Q: set[str]) -> dict[str, int]:
    """Paires de textes de 2 ou 3 cases, une seule zone, au moins 2 mots identiques ; trois critères."""
    F = [[e.form for e in x] for x in E]
    court = [k for k, x in enumerate(F) if 2 <= len(x) <= 3]
    post = collections.defaultdict(set)
    for k in court:
        for w in set(F[k]):
            post[w].add(k)
    cand = set()
    for w, ks in post.items():
        if len(ks) > 1:
            ks = sorted(ks)
            cand |= {(a, b) for u, a in enumerate(ks) for b in ks[u + 1:]}
    n = collections.Counter()
    ex = collections.defaultdict(list)
    for a, b in cand:
        res = P.compare(E[a], E[b], None)
        ident = [i for i, (j, c) in res.matches.items() if c == 0]
        if len(ident) < 2 or len(PO.zones(res)) != 1:
            continue
        n["(a) tous"] += 1
        if any(F[a][i] not in Q for i in ident):
            n["(b) un mot non surveillé identique"] += 1
            ex["b"].append((a, b))
        s = set(ident)
        if any(i in s and i + 1 in s and res.matches[i + 1][0] == res.matches[i][0] + 1 and
               (F[a][i] not in Q or F[a][i + 1] not in Q) for i in s):
            n["(c) une suite identique de 2 mots ancrée"] += 1
    return dict(n), ex


def melange(E: list[list], graine: int) -> list[list]:
    pool = [e for x in E for e in x]
    random.Random(graine).shuffle(pool)
    out, p = [], 0
    for x in E:
        out.append(pool[p:p + len(x)])
        p += len(x)
    return out


def inclusion(F, Q) -> dict:
    """Textes de 3 cases (avec un mot non surveillé) contenus tels quels dans un texte plus long."""
    idx = collections.defaultdict(set)
    for k, f in enumerate(F):
        for i in range(len(f) - 2):
            idx[tuple(f[i:i + 3])].add(k)
    textes = paires = 0
    for k, f in enumerate(F):
        if len(f) == 3 and any(w not in Q for w in f):
            longs = {j for j in idx[tuple(f)] if len(F[j]) > 3}
            textes += bool(longs)
            paires += len(longs)
    return {"textes": textes, "paires": paires}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    code = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
    units = C.load()
    cs = couverture(units, "souple", params)
    T, F, po = cs["T"], cs["F"], cs["po"]
    print("portes …", flush=True)
    ph = paires_hors_formes(T, F, po, params)
    rel = relation(T, po, params, ph)
    ex_rel = {nom: [_ex(T, i, j) for i, j in ps[:10]] for nom, ps in ph.items()}
    print("courts …", flush=True)
    E = [t.seg.els for t in T]
    Q = po.surveilles
    reel, ex = courtes(E, Q)
    tirages = [courtes(melange(E, 1000 + g), Q)[0] for g in range(3)]
    hasard = {c: sum(t.get(c, 0) for t in tirages) / 3 for c in reel}
    exb = sorted(ex["b"], key=lambda z: -len(T[z[0]].refs) - len(T[z[1]].refs))[:12]
    out = {"code": code, "date": time.strftime("%Y-%m-%d"), "relation": rel, "exemples_relation": ex_rel,
           "courts": {"reel": reel, "hasard": hasard, "tirages": tirages, "exemples_b": [_ex(T, a, b) for a, b in exb]},
           "inclusion": inclusion(F, Q), "secondes": 0}
    out["secondes"] = round(time.time() - t0, 1)
    (SORTIES / "tables" / "portes_elargies.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages_portes_elargies as PE
    (SORTIES / "portes_elargies.html").write_text(PE.page(out), encoding="utf-8")
    print("FIN", out["secondes"], flush=True)


if __name__ == "__main__":
    main()

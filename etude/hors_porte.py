"""M-117 : ce que la porte laisse dehors, gardé et montré (rien n'est perdu).

- `court_long` : les paires à une zone d'un texte de 2 ou 3 cases et d'un texte de 4 cases ou plus (au moins 2 mots
  identiques dont un mot non surveillé) que la porte « une zone » laisse, faute de la moitié identique : table
  `court_long_<d>.csv`, montrée dans la page Couverture ;
- `versets_sans_segments` : les paires de versets dont aucun couple de segments n'est en paire (M-42, sonde (d)) ; celles
  de la vue « variation » sont signalées dans le registre des segments (table `versets_sans_segments.csv`)."""

from __future__ import annotations

import collections
import csv

from . import pairs as P
from . import portes as PO


def court_long(textes, Q: set[str], dans: set[tuple[int, int]], params: dict) -> list[tuple[int, int, float]]:
    """(a, b, part identique du plus long), hors de `dans`."""
    E = [t.seg.els for t in textes]
    F = [[e.form for e in x] for x in E]
    nmin = params["porte"]["porte2_court_min"]
    post = collections.defaultdict(list)
    for k, x in enumerate(F):
        for w in set(x):
            if w not in Q:
                post[w].append(k)
    cand = set()
    for ks in post.values():
        courts = [k for k in ks if 2 <= len(F[k]) < nmin]
        longs = [k for k in ks if len(F[k]) >= nmin]
        cand |= {(min(a, b), max(a, b)) for a in courts for b in longs}
    out = []
    for a, b in sorted(cand - dans):
        res = P.compare(E[a], E[b], None)
        ident = [i for i, (_, c) in res.matches.items() if c == 0]
        if len(ident) >= 2 and any(F[a][i] not in Q for i in ident) and len(PO.zones(res)) == 1:
            out.append((a, b, len(ident) / max(len(F[a]), len(F[b]))))
    return out


def versets_sans_segments(textes_s, dans_s, textes_v, fiches_v) -> list:
    """Les fiches de versets dont aucun couple de segments (mêmes versets) n'est une paire ni un même texte."""
    v2t = collections.defaultdict(set)
    for k, t in enumerate(textes_s):
        for ref in t.refs:
            v2t[ref].add(k)
    voisins = collections.defaultdict(set)
    for i, j in dans_s:
        voisins[i].add(j)
        voisins[j].add(i)
    out = []
    for f in fiches_v:
        SA = set().union(*(v2t[r] for r in textes_v[f.a].refs))
        SB = set().union(*(v2t[r] for r in textes_v[f.b].refs))
        if not (SA & SB) and not any(voisins[x] & SB for x in SA):
            out.append(f)
    return out


def ecrire(rec: dict, por: dict, formules: dict[str, set[str]], params: dict, tables) -> dict[str, list]:
    """Écrit les tables ; rend les signalements du registre des segments : {verset : [(autre verset, texte de verset, sa
    première sourate)]}."""
    from . import description as DS
    for d, r in rec.items():
        T = r.textes
        dans = {(f.a, f.b) for f in por[d].fiches} | {(f.a, f.b) for f in por[d].structures}
        with open(tables / f"court_long_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
            w = csv.writer(g)
            w.writerow(["texte_a", "refs_a", "texte_b", "refs_b", "part_identique", "formule"])
            for a, b, part in court_long(T, por[d].surveilles, dans, params):
                w.writerow([" ".join(T[a].forms), " ".join(T[a].refs), " ".join(T[b].forms), " ".join(T[b].refs),
                            round(part, 3), DS.formule_seule(T[a].seg.els, T[b].seg.els, formules[d], params)])
    signaux: dict[str, list] = collections.defaultdict(list)
    if not {"souple", "aya"} <= set(rec):
        return signaux
    Tv = rec["aya"].textes
    seules = [f for f in versets_sans_segments(rec["souple"].textes, {(f.a, f.b) for f in por["souple"].fiches}, Tv,
                                               por["aya"].fiches) if PO.nom_vue(f, params) == "variation"]
    with open(tables / "versets_sans_segments.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["texte_a", "refs_a", "texte_b", "refs_b", "porte", "degre"])
        for f in seules:
            w.writerow([" ".join(Tv[f.a].forms), " ".join(Tv[f.a].refs), " ".join(Tv[f.b].forms), " ".join(Tv[f.b].refs),
                        f.porte, round(f.degre, 3)])
            for x, y in ((f.a, f.b), (f.b, f.a)):
                for ref in Tv[x].refs:
                    signaux[ref].append((Tv[y].refs[0], x, int(Tv[x].refs[0].split(":")[0])))
    return signaux

"""La typologie des mots, par lettres (JOURNAL M-37).

Pour chaque mot remplacé par un mot dans les paires des types A1 à A6 et C : la sorte de chaque mot (à racine, sans
racine — nom, sans racine — autre), la catégorie du remplacement, les lettres qui changent et leur place (début, fin,
milieu, mot entier). Seules les notions du document : forme, racine, lettre, pronom. Description seulement.
"""

from __future__ import annotations

import collections
import unicodedata
from dataclasses import dataclass

from . import pairs as P
from . import typologie as TY

CATEGORIES = ("même base, pronom", "même base, lettre", "même racine, autre forme", "autre racine",
              "deux mots sans racine", "deux noms", "mélange")
PLACES = ("début", "fin", "milieu", "mot entier")


@dataclass
class Remplacement:
    type: str
    a: int
    b: int
    mot_a: str
    mot_b: str
    categorie: str
    lettres: str          # « x → y »
    place: str


def lettres(w: str) -> str:
    """Les lettres seules : on retire les signes posés sur les lettres (voyelles, marques coraniques, catégorie
    Unicode Mn) et le trait d'allongement ; toutes les lettres restent, l'alif de liaison compris."""
    return "".join(c for c in w if unicodedata.category(c) != "Mn" and c != "ـ")


def changement(a: str, b: str) -> tuple[str, str, str]:
    """Ce qui change d'un mot à l'autre une fois ôtés le début et la fin communs, et la place du changement."""
    x, y = lettres(a), lettres(b)
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    j = 0
    while j < min(len(x), len(y)) - i and x[-1 - j] == y[-1 - j]:
        j += 1
    place = "mot entier" if i == 0 and j == 0 else "début" if i == 0 else "fin" if j == 0 else "milieu"
    return x[i:len(x) - j] or "Ø", y[i:len(y) - j] or "Ø", place


def sorte(e: P.El) -> str:
    if e.root:
        return "racine"
    return "nom" if e.kind == "name" else "autre"


def categorie(ea: P.El, eb: P.El) -> str:
    c = P.code(ea, eb)
    if c == 2:
        return "même base, pronom"
    if c == 1:
        return "même base, lettre"
    if c == 3:
        return "même racine, autre forme"
    sa, sb = sorte(ea), sorte(eb)
    if sa == sb == "racine":
        return "autre racine"
    if sa == sb == "autre":
        return "deux mots sans racine"
    if sa == sb == "nom":
        return "deux noms"
    return "mélange"


def remplacements(r, classes: list[TY.Classe]) -> list[Remplacement]:
    E = [t.seg.els for t in r.textes]
    out = []
    for c in classes:
        if c.type.startswith("A"):
            res = P.compare(E[c.a], E[c.b], None)
            couples = [(o.a[0], o.b[0]) for o in res.ops if o.kind == "O2"]
        elif c.type == "C" and c.trou is not None:
            couples = [c.trou]
        else:
            continue
        for i, j in couples:
            ea, eb = E[c.a][i], E[c.b][j]
            x, y, place = changement(ea.form, eb.form)
            out.append(Remplacement(c.type, c.a, c.b, ea.form, eb.form, categorie(ea, eb), f"{x} → {y}", place))
    return out


def resume(rs: list[Remplacement]) -> dict:
    return {"remplacements": len(rs), "categories": {k: sum(x.categorie == k for x in rs) for k in CATEGORIES},
            "places": {k: sum(x.place == k for x in rs) for k in PLACES},
            "matrice": {t: {k: sum(x.type == t and x.categorie == k for x in rs) for k in CATEGORIES}
                        for t in ("A1", "A2", "A3", "A4", "A5", "A6", "C")}}


def frequents(rs: list[Remplacement], n: int = 40) -> list[tuple[tuple[str, str, str], int, list[Remplacement]]]:
    """Les changements de lettres les plus fréquents (hors « autre racine », où le mot entier change)."""
    g = collections.defaultdict(list)
    for x in rs:
        if x.categorie != "autre racine":
            a, b = x.lettres.split(" → ")
            cle = (x.categorie, x.place, " ↔ ".join(sorted((a, b))))
            g[cle].append(x)
    return sorted(((k, len(v), v) for k, v in g.items()), key=lambda z: -z[1])[:n]


def table(rs: list[Remplacement], r) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"type_de_paire": x.type, "mot_a": x.mot_a, "mot_b": x.mot_b, "categorie": x.categorie,
                          "lettres": x.lettres, "place": x.place, "refs_a": " ".join(r.textes[x.a].refs[:3]),
                          "refs_b": " ".join(r.textes[x.b].refs[:3])} for x in rs])

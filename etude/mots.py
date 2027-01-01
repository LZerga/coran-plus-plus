"""La typologie des mots, par lettres (JOURNAL M-37, refaite en M-61).

M-61 : dans **toutes** les paires, chaque couple « un mot pour un mot » que contient un trou (lecture des trous de M-58) :
sa nature (les sept natures تشابه et اختلاف de M-105), les lettres qui changent et leur place (début, fin, milieu, mot
entier). Seules les notions du document : forme, racine, lettre, pronom. Description seulement.
"""

from __future__ import annotations

import collections
import unicodedata
from dataclasses import dataclass

from . import formes as FM
from . import pairs as P

NATURES = FM.NATURES_MOTS                      # M-105 : تشابه (4), puis اختلاف (3)
GROUPES = (("تشابه", FM.TACHABUH), ("اختلاف", FM.IKHTILAF))
PLACES = ("début", "fin", "milieu", "mot entier", "mêmes lettres")        # M-61 : signes seulement
ANCIENS_LUS = ("A1", "A2", "A3", "A4", "A5", "A6", "C")      # les anciens types que M-37 lisait


@dataclass
class Remplacement:
    forme: str
    composition: str
    vue: str
    type_ancien: str
    a: int
    b: int
    mot_a: str
    mot_b: str
    nature: str
    lettres: str          # « x → y »
    place: str

    @property
    def groupe(self) -> str:
        return GROUPES[0][0] if self.nature in GROUPES[0][1] else GROUPES[1][0]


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
    if x == y:                       # M-61 : les mêmes lettres, seuls les signes changent
        return "Ø", "Ø", "mêmes lettres"
    place = "mot entier" if i == 0 and j == 0 else "début" if i == 0 else "fin" if j == 0 else "milieu"
    return x[i:len(x) - j] or "Ø", y[i:len(y) - j] or "Ø", place


def couples(A: list[P.El], B: list[P.El], res: P.PairResult, f: FM.Forme) -> list[tuple[int, int, str]]:
    """Les couples « un mot pour un mot » de la paire : ceux des trous ; pour une forme croisée (pas de trous), les
    remplacements du comparateur."""
    if f.forme == "croisée":
        return [(o.a[0], o.b[0], FM.nature_o2(A, B, o)) for o in res.ops if o.kind == "O2"]
    return [c for t in f.trous_lus for c in t.couples]


def remplacements(r, classes, Q: set[str]) -> list[Remplacement]:
    """`classes` : les paires classées (a, b, type ancien, marques) ; la forme est relue comme en M-58."""
    from . import tableau as TB
    E = [t.seg.els for t in r.textes]
    out = []
    for c in classes:
        A, B = E[c.a], E[c.b]
        res = P.aligner(A, B)
        f = FM.forme(A, B, Q, res, sans_isoles=True)
        vue = TB.vue({"composition": f.composition, "quantite": f.quantite, "trous": f.sorte_trous,
                      "marques": " | ".join(c.marques)})
        for i, j, nat in couples(A, B, res, f):
            x, y, place = changement(A[i].form, B[j].form)
            out.append(Remplacement(f.forme, f.composition, vue, c.type, c.a, c.b, A[i].form, B[j].form, nat,
                                    f"{x} → {y}", place))
    return out


def resume(rs: list[Remplacement]) -> dict:
    from . import tableau as TB
    formes = [f for f in FM.FORMES if any(x.forme == f for x in rs)]
    return {"remplacements": len(rs),
            "natures": {k: sum(x.nature == k for x in rs) for k in NATURES},
            "groupes": {g: sum(x.groupe == g for x in rs) for g, _ in GROUPES},
            "places": {k: sum(x.place == k for x in rs) for k in PLACES},
            "deja_lus": sum(x.type_ancien in ANCIENS_LUS for x in rs),
            "jamais_lus": {k: sum(x.nature == k and x.type_ancien not in ANCIENS_LUS for x in rs) for k in NATURES},
            "par_forme": {f: {k: sum(x.forme == f and x.nature == k for x in rs) for k in NATURES} for f in formes},
            "par_vue": {v: {g: sum(x.vue == v and x.groupe == g for x in rs) for g, _ in GROUPES} for v in TB.VUES},
            "nature_place": {k: {p: sum(x.nature == k and x.place == p for x in rs) for p in PLACES} for k in NATURES}}


def frequents(rs: list[Remplacement], nature: str, n: int = 12) -> list[tuple[tuple[str, str], int, list[Remplacement]]]:
    """Les changements de lettres les plus fréquents d'une nature (le sens du changement ne compte pas)."""
    g = collections.defaultdict(list)
    for x in rs:
        if x.nature == nature:
            a, b = x.lettres.split(" → ")
            g[(x.place, " ↔ ".join(sorted((a, b))))].append(x)
    return sorted(((k, len(v), v) for k, v in g.items()), key=lambda z: (-z[1], z[0]))[:n]


def table(rs: list[Remplacement], r) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"forme": x.forme, "composition": x.composition, "vue": x.vue, "type_ancien": x.type_ancien,
                          "mot_a": x.mot_a, "mot_b": x.mot_b, "groupe": x.groupe, "nature": x.nature,
                          "lettres": x.lettres, "place": x.place, "refs_a": " ".join(r.textes[x.a].refs[:3]),
                          "refs_b": " ".join(r.textes[x.b].refs[:3])} for x in rs])

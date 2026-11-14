"""Lot 1 : recensement des variations minimales dans tout le Coran (JOURNAL M-01 à M-04).

Pour un découpage (segment souple ou verset) :
- les segments sont réunis en *textes* distincts (mêmes formes, dans le même ordre) ; chaque
  texte garde toutes ses occurrences (références) et ses sourates ;
- deux textes forment une *paire de variation minimale* s'ils ne diffèrent que par 1 ou 2
  opérations (comparaison sans pivot, socle v2) et si, en plus, soit ils partagent au moins
  60 % des cases du plus long, soit le plus court est contenu en entier dans le long
  (*inclusion*, niveaux A et B seulement) (M-07) ;
- une paire prend le *niveau* de son plus court texte : A (5 cases et plus), B (4), C (moins) ;
  les paires C ne vont pas au catalogue (elles relèvent des cadres, lot 4) ;
- le *poids* d'une paire compte chaque texte une fois par sourate : nombre de sourates du
  premier × nombre de sourates du second (M-04) ;
- les textes répétés forment leur propre catalogue : *refrain* s'il reste dans une sourate,
  *formule* s'il passe d'une sourate à l'autre.
"""

from __future__ import annotations

import collections
import random
from dataclasses import dataclass, field

import pandas as pd

from . import pairs as P
from . import variations as V


@dataclass
class Texte:
    k: int
    seg: V.Seg                  # premier segment qui porte ce texte
    refs: list[str]             # sourate:verset de chaque occurrence
    niveau: str

    @property
    def forms(self) -> list[str]:
        return [e.form for e in self.seg.els]

    @property
    def suras(self) -> list[int]:
        return sorted({int(r.split(":")[0]) for r in self.refs})

    @property
    def n_occ(self) -> int:
        return len(self.refs)

    @property
    def sorte(self) -> str:
        if self.n_occ == 1:
            return "unique"
        return "refrain" if len(self.suras) == 1 else "formule"


@dataclass
class Operation:
    nom: str                    # O1, O2-E1…E4, O3
    pos_a: tuple[int, ...]      # cases touchées dans le premier texte
    pos_b: tuple[int, ...]


@dataclass
class Paire:
    a: int
    b: int
    niveau: str
    ops: list[Operation]
    commun: int                 # cases appariées
    poids: int                  # sourates(a) × sourates(b) (M-04)
    meme_sourate: bool          # les deux textes se trouvent dans une même sourate
    admise: str = "part"        # "part" (≥ 60 % du plus long) ou "inclusion" (M-07)


@dataclass
class Recensement:
    decoupage: str
    n_segments: int
    textes: list[Texte]
    paires: list[Paire]                     # niveaux A et B
    paires_c: list[Paire] = field(default_factory=list)


def niveau(longueur: int, seuils: dict) -> str:
    if longueur >= seuils["A"]:
        return "A"
    if longueur >= seuils["B"]:
        return "B"
    return "C"


def nom_op(op: P.Op) -> str:
    return op.kind + (f"-E{op.code}" if op.code is not None else "")


def chercher(types: list[V.Seg], params: dict) -> list[tuple[V.Variation, str]]:
    """Paires à 1 ou 2 opérations, chacune avec sa raison d'admission (M-07) :
    "part" si les cases communes couvrent au moins `part_commune_min` du plus long texte,
    "inclusion" sinon, si le plus court est apparié en entier et que la paire est de niveau A ou B."""
    v = params["variation"]
    seuils = params["niveaux"]
    _, toutes = V.scan(types, max_ops=v["max_operations"], min_share=0.0)
    out = []
    for var in toutes:
        la, lb = len(types[var.a].els), len(types[var.b].els)
        if var.res.common >= max(2, v["part_commune_min"] * max(la, lb)):
            out.append((var, "part"))
        elif v.get("inclusions") and var.res.common == min(la, lb) and niveau(min(la, lb), seuils) != "C":
            out.append((var, "inclusion"))
    return out


def recenser(units: pd.DataFrame, decoupage: str, params: dict) -> Recensement:
    segs = V.load_segments(units, decoupage)
    types, occ = V.segment_types(segs)
    seuils = params["niveaux"]
    textes = [Texte(k, s, occ[k], niveau(len(s.els), seuils)) for k, s in enumerate(types)]
    out = Recensement(decoupage, len(segs), textes, [])
    for var, admise in chercher(types, params):
        ta, tb = textes[var.a], textes[var.b]
        ops = [Operation(nom_op(o), tuple(o.a), tuple(o.b)) for o in var.ops]
        p = Paire(var.a, var.b, niveau(min(len(ta.forms), len(tb.forms)), seuils), ops,
                  var.res.common, len(ta.suras) * len(tb.suras), bool(set(ta.suras) & set(tb.suras)), admise)
        (out.paires_c if p.niveau == "C" else out.paires).append(p)
    return out


def hasard(r: Recensement, params: dict) -> dict:
    """Paires de variation minimale par niveau dans un texte aux mots mélangés entre segments,
    longueurs gardées (M-03). Rend, par niveau : moyenne, minimum et maximum des tirages ;
    sous "inclusion", la même chose pour les seules paires admises par inclusion (M-07)."""
    h = params["hasard"]
    rng = random.Random(h["graine"])
    seuils = params["niveaux"]
    types = [t.seg for t in r.textes]
    pool = [e for t in types for e in t.els]
    counts: dict[str, list[int]] = {n: [] for n in "ABC"}
    incl: dict[str, list[int]] = {n: [] for n in "AB"}
    for _ in range(h["tirages"]):
        rng.shuffle(pool)
        pos, mel = 0, []
        for t in types:
            mel.append(V.Seg(t.sid, t.label, pool[pos:pos + len(t.els)], t.aya_end))
            pos += len(t.els)
        trouve = [(niveau(min(len(mel[v.a].els), len(mel[v.b].els)), seuils), adm) for v, adm in chercher(mel, params)]
        c = collections.Counter(n for n, _ in trouve)
        ci = collections.Counter(n for n, adm in trouve if adm == "inclusion")
        for n in counts:
            counts[n].append(c[n])
        for n in incl:
            incl[n].append(ci[n])
    stat = lambda v: {"moyenne": sum(v) / len(v), "min": min(v), "max": max(v)}  # noqa: E731
    out = {n: stat(v) for n, v in counts.items()}
    out["inclusion"] = {n: stat(v) for n, v in incl.items()}
    return out


def _paires_de_versets(r: Recensement, paires: list[Paire]) -> set[frozenset]:
    out = set()
    for p in paires:
        for x in r.textes[p.a].refs:
            for y in r.textes[p.b].refs:
                if x != y:
                    out.add(frozenset((x, y)))
    return out


def recouvrement(seg: Recensement, ver: Recensement) -> dict:
    """Paires de versets (niveaux A, B) dont les deux versets portent aussi une paire de
    segments (tous niveaux), et l'inverse. Un segment souple ne déborde jamais de son verset."""
    vs = _paires_de_versets(seg, seg.paires + seg.paires_c)
    vv = _paires_de_versets(ver, ver.paires + ver.paires_c)
    ver_vu = sum(any(frozenset((x, y)) in vs for x in ver.textes[p.a].refs for y in ver.textes[p.b].refs)
                 for p in ver.paires)
    seg_vu = sum(any(frozenset((x, y)) in vv for x in seg.textes[p.a].refs for y in seg.textes[p.b].refs)
                 for p in seg.paires)
    return {"paires_versets": len(ver.paires), "versets_avec_paire_de_segments": ver_vu,
            "paires_segments": len(seg.paires), "segments_dans_paire_de_versets": seg_vu}


def table_paires(r: Recensement, paires: list[Paire] | None = None) -> pd.DataFrame:
    rows = []
    prefix = "S" if r.decoupage == "souple" else "V"
    for i, p in enumerate(r.paires if paires is None else paires, 1):
        ta, tb = r.textes[p.a], r.textes[p.b]
        rows.append({
            "id": f"{prefix}{i:04d}", "niveau": p.niveau,
            "operations": " + ".join(o.nom for o in p.ops), "n_operations": len(p.ops),
            "texte_a": " ".join(ta.forms), "refs_a": " ".join(ta.refs), "sourates_a": len(ta.suras),
            "texte_b": " ".join(tb.forms), "refs_b": " ".join(tb.refs), "sourates_b": len(tb.suras),
            "poids": p.poids, "meme_sourate": p.meme_sourate, "admise": p.admise,
            "elements_a": " | ".join(" ".join(ta.forms[k] for k in o.pos_a) or "Ø" for o in p.ops),
            "elements_b": " | ".join(" ".join(tb.forms[k] for k in o.pos_b) or "Ø" for o in p.ops),
        })
    return pd.DataFrame(rows)


def table_repetitions(r: Recensement) -> pd.DataFrame:
    rows = [{"texte": " ".join(t.forms), "occurrences": t.n_occ, "sourates": len(t.suras),
             "sorte": t.sorte, "niveau": t.niveau, "refs": " ".join(t.refs)}
            for t in r.textes if t.n_occ > 1]
    return pd.DataFrame(rows).sort_values(["occurrences", "sourates"], ascending=False)


def resume(r: Recensement) -> dict:
    rep = [t for t in r.textes if t.n_occ > 1]
    ops = collections.Counter((p.niveau, o.nom) for p in r.paires for o in p.ops)
    par = lambda f: {n: sum(1 for p in r.paires if p.niveau == n and f(p)) for n in "AB"}  # noqa: E731
    return {
        "segments": r.n_segments, "textes": len(r.textes),
        "textes_par_niveau": {n: sum(1 for t in r.textes if t.niveau == n) for n in "ABC"},
        "repetes": len(rep), "occurrences_repetees": sum(t.n_occ for t in rep),
        "refrains": sum(1 for t in rep if t.sorte == "refrain"),
        "formules": sum(1 for t in rep if t.sorte == "formule"),
        "paires": par(lambda p: True), "paires_c": len(r.paires_c),
        "poids": {n: sum(p.poids for p in r.paires if p.niveau == n) for n in "AB"},
        "une_operation": par(lambda p: len(p.ops) == 1),
        "inclusions": par(lambda p: p.admise == "inclusion"),
        "meme_sourate": par(lambda p: p.meme_sourate),
        "operations": {f"{n}|{o}": c for (n, o), c in sorted(ops.items())},
    }

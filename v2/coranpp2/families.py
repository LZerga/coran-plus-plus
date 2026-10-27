"""Level 2: families of segments, rewritten (SPEC §2.4, QUESTIONS Q23, Q36, Q43).

Decision v2 (taken on the author's delegation, 2026-10-27): two segments are linked when
they resemble each other **more than chance**. For each segment A, a null distribution is
built by comparing A with random segments of the Quran of similar length that do not
contain the form; the link threshold of A is the 99th percentile of that distribution.
A pair (A, B) is linked when its similarity exceeds the thresholds of both A and B.
The typology of the pair (R1/R2/R3) is unchanged and still describes every pair; the
threshold only decides which pairs draw a family boundary.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import corpus as C
from . import pairs as P


@dataclass
class Occ:
    seg_id: int
    ref: str               # reference of the pivot unit
    els: list[P.El]
    pivot: int             # index of the pivot in els
    refs: list[str]        # references of every unit of the segment

    @property
    def label(self) -> str:
        s, a = self.ref.split(":")[:2]
        return f"{s}:{a}"


def occurrences(units: pd.DataFrame, forms: set[str] | str, scheme: str = "souple") -> list[Occ]:
    if isinstance(forms, str):
        forms = {forms}
    col = f"seg_{scheme}"
    u = units[~units.basmala]
    hits = u[u.form.isin(forms)]
    out = []
    segs = dict(tuple(u[u[col].isin(set(hits[col]))].groupby(col)))
    for row in hits.itertuples(index=False):
        g = segs[getattr(row, col)]
        els = P.els_from(g)
        refs = list(g.ref)
        out.append(Occ(getattr(row, col), row.ref, els, refs.index(row.ref), refs))
    return out


def _sim_excl(A, B, res, ex_a, ex_b) -> float:
    na = sum(1 for k, e in enumerate(A) if e.content and k not in ex_a)
    nb = sum(1 for k, e in enumerate(B) if e.content and k not in ex_b)
    if na + nb == 0:
        return 0.0
    m = sum(P.CODE_W[c] for i, (j, c) in res.matches.items()
            if i not in ex_a and j not in ex_b and A[i].content and B[j].content)
    return 2 * m / (na + nb)


@dataclass
class PairTable:
    occ: list[Occ]
    res: dict[tuple[int, int], P.PairResult] = field(default_factory=dict)
    sim: np.ndarray | None = None
    thr: np.ndarray | None = None
    null: list[np.ndarray] = field(default_factory=list)

    def linked(self, i: int, j: int) -> bool:
        return self.sim[i, j] > max(self.thr[i], self.thr[j])


def compare_all(occ: list[Occ]) -> PairTable:
    n = len(occ)
    tab = PairTable(occ)
    tab.sim = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            a, b = occ[i], occ[j]
            r = P.compare(a.els, b.els, (a.pivot, b.pivot))
            tab.res[(i, j)] = r
            s = _sim_excl(a.els, b.els, r, {a.pivot}, {b.pivot})
            tab.sim[i, j] = tab.sim[j, i] = s
    return tab


def null_thresholds(tab: PairTable, units: pd.DataFrame, scheme: str = "souple", k: int = 300,
                    q: float = 0.99, seed: int = 20261027) -> None:
    """Threshold of each occurrence: the q-quantile of its similarity with k random segments
    (similar length, ±30 %, not containing the form). One random unit of B is left out, as
    the pivot is left out of a real pair."""
    rng = random.Random(seed)
    col = f"seg_{scheme}"
    u = units[~units.basmala]
    own = {o.seg_id for o in tab.occ}
    groups = [(sid, g) for sid, g in u.groupby(col) if sid not in own]
    by_len: dict[int, list] = {}
    for sid, g in groups:
        by_len.setdefault(len(g), []).append(g)
    lens = sorted(by_len)
    thr = []
    for o in tab.occ:
        n = len(o.els)
        lo, hi = max(1, int(n * 0.7)), max(2, int(np.ceil(n * 1.3)))
        pool = [g for L in lens if lo <= L <= hi for g in by_len[L]]
        sims = []
        for _ in range(k):
            g = rng.choice(pool)
            B = P.els_from(g)
            res = P.compare(o.els, B, None)
            drop = {rng.randrange(len(B))}
            sims.append(_sim_excl(o.els, B, res, {o.pivot}, drop))
        arr = np.array(sims)
        tab.null.append(arr)
        thr.append(float(np.quantile(arr, q)))
    tab.thr = np.array(thr)


@dataclass
class Family:
    members: list[int]
    cohesion: float
    cuts: list[tuple[int, int]]


def families(tab: PairTable) -> tuple[list[Family], list[int]]:
    """Average linkage against chance (decision v2): two groups merge when the mean
    similarity of their segments is higher than the mean of their chance thresholds.
    A link chain A~B~C can no longer pull C in when C does not resemble the group as a
    whole (the chaining problem of D-15, Q36, Q43)."""
    n = len(tab.occ)
    lim = np.maximum.outer(tab.thr, tab.thr)
    clusters = [[i] for i in range(n)]
    while True:
        best, pair = 0.0, None
        for x in range(len(clusters)):
            for y in range(x + 1, len(clusters)):
                X, Y = clusters[x], clusters[y]
                s = tab.sim[np.ix_(X, Y)].mean()
                margin = s - lim[np.ix_(X, Y)].mean()
                if margin > 0 and s > best:
                    best, pair = s, (x, y)
        if pair is None:
            break
        x, y = pair
        clusters[x] = sorted(clusters[x] + clusters[y])
        del clusters[y]
    fams, isolated = [], []
    for c in clusters:
        if len(c) == 1:
            isolated.append(c[0])
            continue
        m = len(c) * (len(c) - 1) / 2
        coh = sum(1 for a in c for b in c if a < b and tab.linked(a, b)) / m
        fams.append(Family(c, coh, []))
    fams.sort(key=lambda f: -len(f.members))
    return fams, sorted(isolated)


def families_by_components(tab: PairTable, cohesion_min: float = 0.5) -> tuple[list[Family], list[int]]:
    """The rule of SPEC §2.4 (connected components, then cuts): kept for comparison."""
    n = len(tab.occ)
    edges = {(i, j) for i in range(n) for j in range(i + 1, n) if tab.linked(i, j)}
    # occurrences of the form in the same segment are tied (SPEC §2.10)
    comps = _components(n, edges)
    fams, isolated = [], []
    for comp in comps:
        if len(comp) == 1:
            isolated.append(comp[0])
            continue
        cuts = []
        sub = {(i, j) for (i, j) in edges if i in comp and j in comp}
        pending = [comp]
        while pending:
            c = pending.pop()
            if len(c) == 1:
                isolated.append(c[0])
                continue
            inner = {(i, j) for (i, j) in sub if i in c and j in c}
            coh = len(inner) / (len(c) * (len(c) - 1) / 2)
            if coh >= cohesion_min or not inner:
                fams.append(Family(sorted(c), coh, cuts))
                continue
            weakest = min(inner, key=lambda e: tab.sim[e])
            sub.discard(weakest)
            cuts.append(weakest)
            pending.extend(_components_of(c, {e for e in sub if e[0] in c and e[1] in c}))
    fams.sort(key=lambda f: -len(f.members))
    return fams, sorted(isolated)


def _components(n, edges):
    return _components_of(list(range(n)), edges)


def _components_of(nodes, edges):
    parent = {x: x for x in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in edges:
        parent[find(i)] = find(j)
    groups: dict[int, list[int]] = {}
    for x in nodes:
        groups.setdefault(find(x), []).append(x)
    return list(groups.values())

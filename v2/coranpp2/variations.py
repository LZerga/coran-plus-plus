"""Transformations across the whole Quran: segments that are nearly identical
(المتشابهات), and what changes between them.

A pair of segments is a *minimal variation* when, compared without pivot (level 1
rules), it has at most `max_ops` operations and shares most of its units. Identical
segments are counted apart (repetition, التكرار). Every operation keeps its references.
"""

from __future__ import annotations

import collections
import math
import pickle
from dataclasses import dataclass, field

import pandas as pd

from . import corpus as C
from . import pairs as P


@dataclass
class Seg:
    sid: int
    label: str          # s:a (first unit)
    els: list[P.El]
    aya_end: bool       # the segment closes its aya


@dataclass
class Variation:
    a: int
    b: int
    ops: list[P.Op]
    res: P.PairResult


def segment_types(segs: list[Seg]) -> tuple[list[Seg], dict[int, list[str]]]:
    """Distinct segment texts (by forms). Returns one representative per text and, for
    each, the references of all its occurrences (exact repetitions, التكرار)."""
    first: dict[tuple, int] = {}
    occ: dict[int, list[str]] = {}
    types: list[Seg] = []
    for s in segs:
        key = tuple(e.form for e in s.els)
        if key not in first:
            first[key] = len(types)
            types.append(s)
            occ[first[key]] = []
        occ[first[key]].append(s.els[0].ref.rsplit(":", 1)[0] if s.els else s.label)
    return types, occ


def load_segments(units: pd.DataFrame, scheme: str = "souple") -> list[Seg]:
    out = []
    u = units[~units.basmala]
    col = f"seg_{scheme}"
    last_of_aya = u.groupby(["sura", "aya"])[col].transform("max")
    u = u.assign(_last=(u[col] == last_of_aya))
    for sid, g in u.groupby(col, sort=True):
        out.append(Seg(sid, f"{g.sura.iat[0]}:{g.aya.iat[0]}", P.els_from(g), bool(g._last.iat[0])))
    return out


def candidates(segs: list[Seg], n: int = 3) -> set[tuple[int, int]]:
    """Pairs sharing a run of n forms; short segments (< n + 1 units) share a run of 2."""
    index = collections.defaultdict(list)
    for k, s in enumerate(segs):
        forms = [e.form for e in s.els]
        m = n if len(forms) > n else 2
        for i in range(len(forms) - m + 1):
            index[(m, tuple(forms[i:i + m]))].append(k)
    pairs = set()
    for key, ks in index.items():
        ks = sorted(set(ks))
        if len(ks) > 400:  # refrains: compared within their own catalogue of repetitions
            ks = ks[:400]
        for x in range(len(ks)):
            for y in range(x + 1, len(ks)):
                pairs.add((ks[x], ks[y]))
    return pairs


def n_ops(res: P.PairResult) -> int:
    return len(res.ops)


def scan(segs: list[Seg], max_ops: int = 2, min_share: float = 0.6):
    identical, minimal = [], []
    for a, b in sorted(candidates(segs)):
        A, B = segs[a].els, segs[b].els
        if [e.form for e in A] == [e.form for e in B]:
            identical.append((a, b))
            continue
        if abs(len(A) - len(B)) > max_ops * 3:
            continue
        res = P.compare(A, B, None)
        if n_ops(res) > max_ops:
            continue
        if res.common < max(2, min_share * max(len(A), len(B))):
            continue
        minimal.append(Variation(a, b, res.ops, res))
    return identical, minimal


# --- description of one operation --------------------------------------------------

def suffix_diff(x: str, y: str) -> tuple[str, str]:
    """What differs at the end of two forms of the same base (ربّى / ربّك → ى / ك)."""
    k = 0
    while k < min(len(x), len(y)) and x[k] == y[k]:
        k += 1
    return x[k:], y[k:]


@dataclass
class OpRow:
    pair: tuple[int, int]
    op: str             # O1 O2-E1 … O3
    x: str              # element(s) in A ('' when added in B)
    y: str
    left: str           # unit before the change (in A)
    right: str
    relpos: float       # relative position of the change in A (0 = start, 1 = end)
    at_end: bool        # the change touches the last unit of the segment
    seg_end_aya: bool
    refs: str


def describe_ops(segs: list[Seg], var: list[Variation]) -> pd.DataFrame:
    rows = []
    for v in var:
        A, B = segs[v.a].els, segs[v.b].els
        for op in v.ops:
            if op.kind == "O1":
                side, pos = (A, op.a) if op.a else (B, op.b)
                x = " ".join(side[p].form for p in pos)
                left = side[pos[0] - 1].form if pos[0] > 0 else "^"
                right = side[pos[-1] + 1].form if pos[-1] + 1 < len(side) else "$"
                n = len(side)
                rows.append(OpRow((v.a, v.b), "O1", x if op.a else "", "" if op.a else x, left, right,
                                  (pos[0] + pos[-1]) / 2 / max(n - 1, 1), pos[-1] == n - 1,
                                  segs[v.a].aya_end, f"{side[pos[0]].ref}"))
            elif op.kind == "O2":
                i, j = op.a[0], op.b[0]
                rows.append(OpRow((v.a, v.b), f"O2-E{op.code}", A[i].form, B[j].form,
                                  A[i - 1].form if i > 0 else "^", A[i + 1].form if i + 1 < len(A) else "$",
                                  i / max(len(A) - 1, 1), i == len(A) - 1, segs[v.a].aya_end,
                                  f"{A[i].ref} / {B[j].ref}"))
            elif op.kind == "O3":
                i = op.a[0]
                rows.append(OpRow((v.a, v.b), "O3", " ".join(A[k].form for k in op.a), "", "", "",
                                  i / max(len(A) - 1, 1), max(op.a) == len(A) - 1, segs[v.a].aya_end,
                                  f"{A[i].ref}"))
    return pd.DataFrame([r.__dict__ for r in rows])


def substitution_table(ops: pd.DataFrame) -> pd.DataFrame:
    """Unordered substitution pairs {x, y} with counts and a chance comparison: under
    independence, the expected count of {x, y} is n_x · n_y / N over all substitution
    slots (Poisson upper tail, Benjamini-Hochberg)."""
    sub = ops[ops.op.str.startswith("O2")].copy()
    sub["key"] = [tuple(sorted((a, b))) for a, b in zip(sub.x, sub.y)]
    N = 2 * len(sub)
    marg = collections.Counter(list(sub.x) + list(sub.y))
    g = sub.groupby("key").agg(n=("op", "size"), code=("op", "first"), refs=("refs", lambda s: list(s)[:6]))
    g = g.reset_index()
    g["expected"] = [2 * marg[a] * marg[b] / N if a != b else marg[a] ** 2 / N for a, b in g.key]
    g["p"] = [_pois_sf(n, mu) for n, mu in zip(g.n, g.expected)]
    g = g.sort_values("p")
    m = len(g)
    g["q"] = (g.p * m / (pd.Series(range(1, m + 1), index=g.index))).clip(upper=1)
    g["q"] = g.q[::-1].cummin()[::-1]
    return g.sort_values("n", ascending=False)


def _pois_sf(k: int, mu: float) -> float:
    """P(X ≥ k) for X ~ Poisson(mu)."""
    if k <= 0:
        return 1.0
    term = math.exp(-mu)
    cdf = term
    for i in range(1, k):
        term *= mu / i
        cdf += term
    return max(0.0, 1.0 - cdf)


def paradigms(sub: pd.DataFrame, min_n: int = 2) -> list[list[tuple[str, int]]]:
    """Closed sets: connected groups of the substitution graph (edges seen ≥ min_n times)."""
    edges = [(a, b, n) for (a, b), n in zip(sub.key, sub.n) if n >= min_n and a != b]
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    deg = collections.Counter()
    for a, b, n in edges:
        parent[find(a)] = find(b)
        deg[a] += n
        deg[b] += n
    groups = collections.defaultdict(list)
    for x in deg:
        groups[find(x)].append((x, deg[x]))
    out = [sorted(g, key=lambda t: -t[1]) for g in groups.values()]
    return sorted(out, key=lambda g: -sum(n for _, n in g))

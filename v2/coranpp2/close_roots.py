"""Roots of close meaning compared by their association patterns (document p. 4:
« قلب و فؤاد تقارن كأنماط إرتباطات »). The choice of the roots is the author's example;
the comparison itself is descriptive: shared companions, proper companions, and for each
companion whether one root attracts it more than the other (G², Benjamini-Hochberg)."""

from __future__ import annotations

import collections
import math

import numpy as np
import pandas as pd

from .roots import _g2


def compare(sets: list[list[str]], roots: list[str], min_joint: int = 2) -> pd.DataFrame:
    occ = collections.Counter()
    comp = {r: collections.Counter() for r in roots}
    for s in sets:
        uniq = set(s)
        for r in roots:
            if r in uniq:
                occ[r] += 1
                comp[r].update(uniq - set(roots))
    allc = set().union(*[set(c) for c in comp.values()])
    rows = []
    for c in sorted(allc):
        row = {"companion": c}
        for r in roots:
            row[f"n_{r}"] = comp[r][c]
            row[f"share_{r}"] = comp[r][c] / occ[r]
        if sum(comp[r][c] for r in roots) < min_joint:
            continue
        # first root against the others pooled
        a, b = roots[0], roots[1:]
        ka, na = comp[a][c], occ[a]
        kb, nb = sum(comp[r][c] for r in b), sum(occ[r] for r in b)
        g = _g2(ka, na, ka + kb, na + nb) if 0 < ka + kb < na + nb else 0.0
        row["G2"] = g
        row["p"] = math.erfc(math.sqrt(max(g, 0) / 2))
        row["log_ratio"] = math.log2(((ka + 0.5) / (na + 1)) / ((kb + 0.5) / (nb + 1)))
        rows.append(row)
    df = pd.DataFrame(rows).sort_values("p")
    m = len(df)
    df["q"] = (df.p * m / np.arange(1, m + 1)).clip(upper=1)
    df["q"] = df.q[::-1].cummin()[::-1]
    df.attrs["occ"] = dict(occ)
    return df

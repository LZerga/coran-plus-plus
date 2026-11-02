"""Is the segment a real unit? (document: « المقطع هو البنية وهو وحدة التحليل »)

The whole method rests on the segment cut at the pause marks; it had never been tested. Two
content words at the same distance in a verse, with or without a pause between them: do they
recur together elsewhere in the Quran as often?

For every pair of content units of a verse at distance d (≤ `max_d` content units), `lift` is the
number of OTHER distinct verses holding both roots, against what their frequencies give. Pairs
across a real pause are compared with pairs across a false cut: as many cuts as the verse has
pauses, placed at random between its content units, on the same verses. Same words, same
distances; only the place of the boundary changes.
"""

from __future__ import annotations

import collections
import math

import numpy as np


def verses(units) -> list[dict]:
    """Distinct verses of at least two segments: keys of the content units, boundaries between
    them (index i: a pause stands between content units i - 1 and i)."""
    u = units[~units.basmala]
    seen, out, all_sets = set(), [], []
    for (s, a), g in u.groupby(["sura", "aya"], sort=False):
        forms = tuple(g.form)
        if forms in seen:
            continue
        seen.add(forms)
        c = g[g.kind != "harf"]
        keys = [r if isinstance(r, str) else "اسم:" + f for r, f in zip(c.root, c.form)]
        segs = list(c.seg_souple)
        all_sets.append(set(keys))
        cuts = [i for i in range(1, len(keys)) if segs[i] != segs[i - 1]]
        if cuts and len(keys) >= 4:
            out.append({"v": (s, a), "keys": keys, "cuts": cuts, "set": len(all_sets) - 1})
    return out, all_sets


def _together(all_sets):
    occ = collections.Counter()
    pair = collections.Counter()
    for s in all_sets:
        ks = sorted(s)
        occ.update(ks)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                pair[(ks[i], ks[j])] += 1
    return occ, pair


def analyse(units, rng, max_d: int = 6, draws: int = 200) -> dict:
    vs, all_sets = verses(units)
    occ, pair = _together(all_sets)
    n = len(all_sets)

    def lift(x, y):
        """log2((together elsewhere + 0.5) / expected): the tested verse is left out."""
        if x == y:
            return None
        k = (x, y) if x < y else (y, x)
        ox, oy = occ[x] - 1, occ[y] - 1
        if ox < 3 or oy < 3:
            return None
        return math.log2((pair[k] - 1 + 0.5) / (ox * oy / (n - 1) + 0.5))

    # table: for each verse, lift of all its pairs by (i, j)
    tabs = []
    for v in vs:
        ks = v["keys"]
        cell = {}
        for i in range(len(ks)):
            for j in range(i + 1, min(i + max_d + 1, len(ks))):
                val = lift(ks[i], ks[j])
                if val is not None:
                    cell[(i, j)] = val
        tabs.append(cell)

    def by_distance(cuts_of):
        s_cross = np.zeros(max_d + 1)
        n_cross = np.zeros(max_d + 1)
        s_in = np.zeros(max_d + 1)
        n_in = np.zeros(max_d + 1)
        for v, cell in zip(vs, tabs):
            cuts = cuts_of(v)
            for (i, j), val in cell.items():
                d = j - i
                if any(i < c <= j for c in cuts):
                    s_cross[d] += val
                    n_cross[d] += 1
                else:
                    s_in[d] += val
                    n_in[d] += 1
        return s_cross, n_cross, s_in, n_in

    cr, ncr, inn, nin = by_distance(lambda v: v["cuts"])
    real = cr[1:] / np.maximum(ncr[1:], 1)
    real_in = inn[1:] / np.maximum(nin[1:], 1)
    # false cuts: same number per verse, at random places
    null = np.zeros((draws, max_d))
    null_in = np.zeros((draws, max_d))
    for t in range(draws):
        def fake(v):
            L = len(v["keys"])
            return (rng.choice(np.arange(1, L), size=min(len(v["cuts"]), L - 1), replace=False)).tolist()
        a, b, c, d = by_distance(fake)
        null[t] = a[1:] / np.maximum(b[1:], 1)
        null_in[t] = c[1:] / np.maximum(d[1:], 1)
    weights = ncr[1:] / max(ncr[1:].sum(), 1)
    obs_all = float((real * weights).sum())
    nul_all = (null * weights).sum(axis=1)
    rows = [{"d": d + 1, "cross": float(real[d]), "cross_null": float(null[:, d].mean()), "inside": float(real_in[d]), "n_cross": int(ncr[d + 1]), "n_in": int(nin[d + 1]),
             "z": float((real[d] - null[:, d].mean()) / (null[:, d].std() + 1e-9))} for d in range(max_d)]
    return {"verses": len(vs), "by_distance": rows, "gap": obs_all - float(nul_all.mean()), "observed": obs_all, "null": float(nul_all.mean()),
            "p": float((np.sum(nul_all <= obs_all) + 1) / (draws + 1))}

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


# --- the scale of the pause marks, and the same place without a mark ---------------------------

SCALE = ["sans signe", "la", "sala", "jaiz", "qala", "lazim", "fin de verset"]


def _rows(units, max_d: int = 6):
    """One row per pair of content units crossing a boundary: verse, distance, kind of boundary,
    form written just after the boundary, association. A marked pair crosses exactly one sign and
    no other; an unmarked pair crosses no sign at all, and counts once per boundary it spans."""
    u = units[~units.basmala]
    seen = set()
    verses_, sets_ = [], []
    for (s_, a), g in u.groupby(["sura", "aya"], sort=False):
        forms = tuple(g.form)
        keep = forms not in seen
        seen.add(forms)
        keys, marks, nexts = [], {}, {}
        for r in g.itertuples(index=False):
            if r.kind != "harf":
                keys.append(r.root if isinstance(r.root, str) else "اسم:" + r.form)
                if len(keys) >= 2 and len(keys) - 1 not in nexts:
                    nexts[len(keys) - 1] = r.form
            if isinstance(r.pause, str) and r.part != 1:
                marks[len(keys)] = r.pause        # the boundary before content unit number len(keys)
            elif len(keys) not in nexts and keys:
                pass
        # the form just after each boundary: first unit after the content unit before it
        rows_ = list(g.itertuples(index=False))
        c = 0
        after = {}
        for k, r in enumerate(rows_):
            if r.kind != "harf":
                c += 1
                if k + 1 < len(rows_):
                    after[c] = rows_[k + 1].form
        sets_.append(set(keys))
        verses_.append({"v": (int(s_), int(a)), "keys": keys, "marks": marks, "after": after, "keep": keep, "set": len(sets_) - 1})
    occ, pair = _together(sets_)
    n = len(sets_)

    def lift(x, y, same_verse=True):
        if x == y:
            return None
        k = (x, y) if x < y else (y, x)
        d = 1 if same_verse else 0
        ox, oy = occ[x] - d, occ[y] - d
        if ox < 3 or oy < 3:
            return None
        return math.log2((pair[k] - d + 0.5) / (ox * oy / (n - d) + 0.5))

    vi, ds, kinds, nx, vals = [], [], [], [], []
    for iv, v in enumerate(verses_):
        if not v["keep"]:
            continue
        ks, marks = v["keys"], v["marks"]
        L = len(ks)
        for i in range(L):
            for j in range(i + 1, min(i + max_d + 1, L)):
                crossed = [b for b in marks if i < b <= j]
                if len(crossed) > 1:
                    continue
                val = lift(ks[i], ks[j])
                if val is None:
                    continue
                if crossed:
                    b = crossed[0]
                    vi.append(iv); ds.append(j - i); kinds.append(marks[b]); nx.append(v["after"].get(b, "")); vals.append(val)
                else:
                    for b in range(i + 1, j + 1):
                        vi.append(iv); ds.append(j - i); kinds.append("sans signe"); nx.append(v["after"].get(b, "")); vals.append(val)
        # across the end of the verse, into the next verse of the sura
        if iv + 1 < len(verses_) and verses_[iv + 1]["v"] == (v["v"][0], v["v"][1] + 1) and verses_[iv + 1]["keep"]:
            nk = verses_[iv + 1]["keys"]
            for i in range(max(L - max_d, 0), L):
                if any(b > i for b in marks):
                    continue
                for j in range(len(nk)):
                    d = (L - i) + j
                    if d > max_d or any(b <= j for b in verses_[iv + 1]["marks"]):
                        break
                    val = lift(ks[i], nk[j], same_verse=False)
                    if val is not None:
                        vi.append(iv); ds.append(d); kinds.append("fin de verset"); nx.append(""); vals.append(val)
    return np.array(vi), np.array(ds), np.array(kinds), np.array(nx), np.array(vals), len(verses_)


def scale(units, rng, max_d: int = 6, boots: int = 300, boots_matched: int = 100) -> dict:
    """Each kind of boundary against no sign at all, at the same distance: mean over distances
    (each counts the same) of the difference, with a bootstrap on the verses. Then the same place:
    a boundary followed by the same written form, with and without a sign."""
    vi, ds, kinds, nx, vals, nv = _rows(units, max_d)
    idx = {k: [np.where((kinds == k) & (ds == d))[0] for d in range(1, max_d + 1)] for k in SCALE}

    def table(w):
        return {k: np.array([np.average(vals[ix], weights=w[ix]) if len(ix) and w[ix].sum() > 0 else np.nan for ix in idx[k]]) for k in SCALE}

    base = table(np.ones(len(vals)))
    effect = {k: float(np.nanmean(base[k] - base["sans signe"])) for k in SCALE}
    boot = {k: [] for k in SCALE}
    for _ in range(boots):
        wv = np.bincount(rng.integers(nv, size=nv), minlength=nv)
        t = table(wv[vi].astype(float))
        for k in SCALE:
            boot[k].append(float(np.nanmean(t[k] - t["sans signe"])))
    rows = [{"mark": k, "pairs": int((kinds == k).sum()), "by_d": [None if np.isnan(x) else float(x) for x in base[k]], "effect": effect[k],
             "lo": float(np.nanpercentile(boot[k], 2.5)), "hi": float(np.nanpercentile(boot[k], 97.5))} for k in SCALE]
    signs = ("sala", "jaiz", "qala", "lazim")
    is_sign = np.isin(kinds, signs)
    none = kinds == "sans signe"
    matched = []
    for d in range(1, 5):
        md = ds == d
        c = collections.Counter(nx[is_sign & md])
        groups = []
        for f, n_ in c.items():
            if n_ < 10 or not f:
                continue
            a_ = np.where(is_sign & md & (nx == f))[0]
            b_ = np.where(none & md & (nx == f))[0]
            if len(b_) >= 10:
                groups.append((f, a_, b_))

        def diff(w):
            tot, weight = 0.0, 0.0
            for _, a_, b_ in groups:
                wa, wb = w[a_].sum(), w[b_].sum()
                if wa > 0 and wb > 0:
                    tot += len(a_) * (np.average(vals[a_], weights=w[a_]) - np.average(vals[b_], weights=w[b_]))
                    weight += len(a_)
            return tot / weight if weight else float("nan")

        bs = []
        for _ in range(boots_matched):
            wv = np.bincount(rng.integers(nv, size=nv), minlength=nv)
            bs.append(diff(wv[vi].astype(float)))
        matched.append({"d": d, "forms": len(groups), "pairs": int(sum(len(g[1]) for g in groups)),
                        "raw": float(vals[is_sign & md].mean() - vals[none & md].mean()), "diff": float(diff(np.ones(len(vals)))),
                        "lo": float(np.nanpercentile(bs, 2.5)), "hi": float(np.nanpercentile(bs, 97.5)),
                        "top": [g[0] for g in sorted(groups, key=lambda g: -len(g[1]))[:6]]})
    return {"rows": rows, "matched": matched}

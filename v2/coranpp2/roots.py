"""Association fields of roots (document p. 4: « عدد الجذور التي يرتبط بها جذر ما؟ … إنه
بمثابة هويته السردية العامة »), measured against chance.

Unit of co-occurrence: the segment (souple). An element is a content unit: its root, or
its form for a name without root. حروف وضمائر are left out (Q36).
"""

from __future__ import annotations

import collections
import math
import random

import numpy as np
import pandas as pd


def _top(counts: collections.Counter) -> tuple[str, int]:
    """The most frequent companion; a tie goes to the first in text order, whatever the run."""
    return min(counts.items(), key=lambda x: (-x[1], x[0])) if counts else ("", 0)


def segment_sets(units: pd.DataFrame, scheme: str = "souple") -> list[list[str]]:
    u = units[(~units.basmala) & (units.kind != "harf")]
    keys = np.where(u.root.notna(), u.root.astype(str), "اسم:" + u.form)
    u = u.assign(key=keys)
    return [list(g.key) for _, g in u.groupby(f"seg_{scheme}", sort=True)]


def fields(sets: list[list[str]], min_segments: int = 15, n_perm: int = 40, seed: int = 20261027) -> pd.DataFrame:
    """Breadth of the association field of each root, observed and under random placement
    (content tokens shuffled across segments, segment sizes kept)."""
    def breadth(ss):
        occ = collections.Counter()
        comp = collections.defaultdict(set)
        top = collections.defaultdict(collections.Counter)
        for s in ss:
            uniq = set(s)
            for r in uniq:
                occ[r] += 1
                others = uniq - {r}
                comp[r] |= others
                top[r].update(others)
        return occ, comp, top

    occ, comp, top = breadth(sets)
    roots = [r for r, n in occ.items() if n >= min_segments]
    tokens = [t for s in sets for t in s]
    sizes = [len(s) for s in sets]
    rng = random.Random(seed)
    null = collections.defaultdict(list)
    for _ in range(n_perm):
        rng.shuffle(tokens)
        it = iter(tokens)
        ss = [[next(it) for _ in range(k)] for k in sizes]
        o2, c2, _ = breadth(ss)
        for r in roots:
            # breadth per segment, to compare roots whose occupancy changes after shuffling
            null[r].append(len(c2[r]) / max(o2[r], 1))
    rows = []
    for r in roots:
        obs = len(comp[r]) / occ[r]
        mu, sd = float(np.mean(null[r])), float(np.std(null[r]) or 1e-9)
        first, n1 = _top(top[r])
        rows.append({"root": r, "segments": occ[r], "companions": len(comp[r]),
                     "breadth": obs, "breadth_null": mu, "ratio": obs / mu, "z": (obs - mu) / sd,
                     "top_companion": first, "top_share": n1 / occ[r]})
    return pd.DataFrame(rows).sort_values("ratio")


def attraction(sets: list[list[str]], min_joint: int = 5) -> pd.DataFrame:
    """Directional attraction ΔP(B|A) = P(B | A in segment) − P(B | A not in segment),
    with the log-likelihood ratio G² (1 df) for the association itself."""
    N = len(sets)
    occ = collections.Counter()
    joint = collections.Counter()
    for s in sets:
        uniq = sorted(set(s))
        occ.update(uniq)
        for i in range(len(uniq)):
            for j in range(i + 1, len(uniq)):
                joint[(uniq[i], uniq[j])] += 1
    rows = []
    for (a, b), k in joint.items():
        if k < min_joint:
            continue
        na, nb = occ[a], occ[b]
        dp_ba = k / na - (nb - k) / (N - na)
        dp_ab = k / nb - (na - k) / (N - nb)
        rows.append({"a": a, "b": b, "joint": k, "n_a": na, "n_b": nb,
                     "dP_b_given_a": dp_ba, "dP_a_given_b": dp_ab, "G2": _g2(k, na, nb, N)})
    df = pd.DataFrame(rows)
    df["p"] = [math.erfc(math.sqrt(max(g, 0) / 2)) for g in df.G2]
    df = df.sort_values("p")
    m = len(df)
    df["q"] = (df.p * m / np.arange(1, m + 1)).clip(upper=1)
    df["q"] = df.q[::-1].cummin()[::-1]
    df["asym"] = df.dP_b_given_a - df.dP_a_given_b
    return df


def _g2(k, na, nb, N):
    obs = [k, na - k, nb - k, N - na - nb + k]
    exp = [na * nb / N, na * (N - nb) / N, (N - na) * nb / N, (N - na) * (N - nb) / N]
    return 2 * sum(o * math.log(o / e) for o, e in zip(obs, exp) if o > 0)


def fields_exact(sets: list[list[str]], min_segments: int = 15) -> pd.DataFrame:
    """Breadth against chance, keeping each root in its own segments: the m other slots of
    its segments are filled at random from the pool of content tokens. Expected number of
    distinct companions: Σ_S 1 − (1 − f_S / T)^m (draws with replacement)."""
    pool = collections.Counter(t for s in sets for t in s)
    T = sum(pool.values())
    occ = collections.Counter()
    comp = collections.defaultdict(collections.Counter)
    slots = collections.Counter()
    for s in sets:
        uniq = set(s)
        for r in uniq:
            occ[r] += 1
            others = [t for t in s if t != r]
            slots[r] += len(others)
            comp[r].update(set(others))
    freqs = np.array(list(pool.values()), dtype=float)
    keys = list(pool.keys())
    idx = {k: i for i, k in enumerate(keys)}
    rows = []
    for r, n in occ.items():
        if n < min_segments:
            continue
        m = slots[r]
        f = freqs.copy()
        Tr = T - pool[r]
        f[idx[r]] = 0
        p = f / Tr
        exp = float(np.sum(1 - (1 - p) ** m))
        var = float(np.sum((1 - p) ** m * (1 - (1 - p) ** m)))  # independence approximation
        obs = len(comp[r])
        top, k = _top(comp[r])
        rows.append({"root": r, "segments": n, "slots": m, "companions": obs, "expected": exp,
                     "ratio": obs / exp if exp else float("nan"), "z": (obs - exp) / math.sqrt(var or 1),
                     "top_companion": top, "top_share": k / n})
    return pd.DataFrame(rows).sort_values("ratio")

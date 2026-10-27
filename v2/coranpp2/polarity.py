"""Negation around verbal forms (analysis layer; the grammatical tags are a cited source,
the Quranic Arabic Corpus, never used to build segments, families or matrices).

Starting point: the author's remark on قدر (« النفي في يقدر للإنسان والإثبات لله »).
Generalised: for every verb occurrence, is it negated (a NEG particle among the two units
before it, in the same segment)? Rates by person of the verb (read in the annotation)
and by root, compared with the overall rate (binomial, Benjamini-Hochberg).
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

PERSON_GROUP = {"1S": "1 مفرد", "1P": "1 جمع (نحن)", "2MS": "2 مفرد", "2FS": "2 مفرد",
                "2MP": "2 جمع", "2FP": "2 جمع", "2D": "2 مثنى", "3MS": "3 مفرد", "3FS": "3 مفرد",
                "3MP": "3 جمع", "3FP": "3 جمع", "3MD": "3 مثنى", "3FD": "3 مثنى", "3D": "3 مثنى"}


def verb_table(units: pd.DataFrame, scheme: str = "souple") -> pd.DataFrame:
    u = units[~units.basmala].reset_index(drop=True)
    col = f"seg_{scheme}"
    seg = u[col].to_numpy()
    pos = u.ann_pos.to_numpy()
    tags = u.ann_tag.to_numpy()
    rows = []
    for i in range(len(u)):
        if tags[i] != "V":
            continue
        neg = pro = False
        for d in (1, 2):
            k = i - d
            if k < 0 or seg[k] != seg[i]:
                break
            if pos[k] == "NEG":
                neg = True
            if pos[k] == "PRO":
                pro = True
        feats = u.ann_feats.iat[i].split("|")
        person = next((f for f in feats if f in PERSON_GROUP), "")
        aspect = next((f for f in ("PERF", "IMPF", "IMPV") if f in feats), "")
        rows.append({"ref": u.ref.iat[i], "root": u.root.iat[i], "form": u.form.iat[i], "person": person,
                     "group": PERSON_GROUP.get(person, "?"), "aspect": aspect, "neg": neg, "pro": pro})
    return pd.DataFrame(rows)


def _binom_two_sided(k: int, n: int, p: float) -> float:
    if n == 0:
        return 1.0
    lp, lq = math.log(p), math.log(1 - p)
    pmf = [math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
           for i in range(n + 1)]
    obs = pmf[k]
    return min(1.0, sum(x for x in pmf if x <= obs * (1 + 1e-9)))


def by_group(v: pd.DataFrame) -> pd.DataFrame:
    g = v[v.aspect != "IMPV"].groupby("group").agg(verbs=("neg", "size"), negated=("neg", "sum"))
    g["rate"] = g.negated / g.verbs
    z = 1.96
    g["lo"] = (g.rate + z * z / (2 * g.verbs) - z * np.sqrt(g.rate * (1 - g.rate) / g.verbs + z * z / (4 * g.verbs ** 2))) / (1 + z * z / g.verbs)
    g["hi"] = (g.rate + z * z / (2 * g.verbs) + z * np.sqrt(g.rate * (1 - g.rate) / g.verbs + z * z / (4 * g.verbs ** 2))) / (1 + z * z / g.verbs)
    return g.sort_values("rate")


def by_root(v: pd.DataFrame, min_n: int = 20) -> pd.DataFrame:
    w = v[v.aspect != "IMPV"]
    p0 = w.neg.mean()
    g = w.groupby("root").agg(verbs=("neg", "size"), negated=("neg", "sum"))
    g = g[g.verbs >= min_n].copy()
    g["rate"] = g.negated / g.verbs
    g["p"] = [_binom_two_sided(int(k), int(n), p0) for k, n in zip(g.negated, g.verbs)]
    g = g.sort_values("p")
    m = len(g)
    g["q"] = (g.p * m / np.arange(1, m + 1)).clip(upper=1)
    g["q"] = g.q[::-1].cummin()[::-1]
    g.attrs["p0"] = p0
    return g.sort_values("rate", ascending=False)

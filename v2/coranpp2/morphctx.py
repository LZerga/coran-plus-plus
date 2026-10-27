"""Morphological transformation ↔ transformation of the context (document p. 25:
« الربط بين المنطق الصرفي وتحويلاته لصيغ المجموعة المرجعية … ومنطق إرتباطاتها »).

For two forms f, g of the same root, the *continuity* of context is
    cosine(companions of f, companions of g) / mean cosine when the segments of f and g
    are pooled and split again at random (same sizes).
1 = changing the form does not change the context more than a random split;
0 = the two forms share no companion.
The type of transformation is read in the corpus annotation (analysis layer, cited
source): it labels the pairs, it never builds them.
"""

from __future__ import annotations

import collections
import math
import random

import numpy as np
import pandas as pd

from . import pairs as P


def form_profiles(units: pd.DataFrame, min_occ: int = 4, scheme: str = "souple"):
    u = units[~units.basmala]
    col = f"seg_{scheme}"
    key = np.where(u.root.notna(), u.root.astype(str), np.where(u.kind == "name", "اسم:" + u.form, ""))
    u = u.assign(key=key)
    seg_keys = {sid: list(g.key[g.key != ""]) for sid, g in u.groupby(col)}
    rows = u[u.kind == "root"]
    out = {}
    for (root, form), g in rows.groupby(["root", "form"]):
        if len(g) < min_occ:
            continue
        ctx = []
        for sid in g[col]:
            ctx.append(collections.Counter(k for k in seg_keys[sid] if k != root))
        a = g.iloc[0]
        out[(root, form)] = {
            "root": root, "form": form, "n": len(g), "ctx": ctx,
            "feats": collections.Counter(g.ann_feats).most_common(1)[0][0],
            "tag": a.ann_tag, "base": a.base, "has_pron": bool(a.has_pron), "has_prefix": bool(a.has_prefix),
        }
    return out


def _cos(a: collections.Counter, b: collections.Counter) -> float:
    if not a or not b:
        return 0.0
    num = sum(v * b.get(k, 0) for k, v in a.items())
    return num / math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))


def _sum(ctx):
    s = collections.Counter()
    for c in ctx:
        s.update(c)
    return s


def continuity(pf, pg, n_perm: int = 60, rng=None) -> tuple[float, float, float]:
    obs = _cos(_sum(pf["ctx"]), _sum(pg["ctx"]))
    pool = pf["ctx"] + pg["ctx"]
    rng = rng or random.Random(0)
    null = []
    for _ in range(n_perm):
        rng.shuffle(pool)
        null.append(_cos(_sum(pool[:pf["n"]]), _sum(pool[pf["n"]:])))
    mu = float(np.mean(null))
    p = (1 + sum(1 for x in null if x <= obs)) / (n_perm + 1)
    return obs, mu, p


def _dims(feats: str, tag: str) -> dict:
    fs = set(feats.split("|"))
    d = {"pos": tag}
    if tag == "V":
        d["aspect"] = next((x for x in ("PERF", "IMPF", "IMPV") if x in fs), "")
        d["vf"] = next((x for x in fs if x.startswith("VF:")), "VF:1")
        d["voice"] = "PASS" if "PASS" in fs else "ACT"
        d["person"] = next((x for x in fs if x[:1] in "123" and len(x) <= 3), "")
    else:
        d["ntype"] = next((x for x in ("ACT_PCPL", "PASS_PCPL", "VN") if x in fs), "N")
        d["vf"] = next((x for x in fs if x.startswith("VF:")), "")
        num = next((x for x in fs if x in ("MS", "FS", "MD", "FD", "MP", "FP", "M", "F", "D", "P", "S")), "")
        d["number"] = "P" if "P" in num else ("D" if "D" in num else "S")
    return d


def transformation(pf, pg) -> str:
    """Label of the passage from f to g (priority order, first match)."""
    if pf["base"] == pg["base"]:
        if pf["has_pron"] and pg["has_pron"]:
            return "ضمير متغير (E2)"
        return "حرف أو ضمير مضاف (E1)"
    a, b = _dims(pf["feats"], pf["tag"]), _dims(pg["feats"], pg["tag"])
    if a["pos"] != b["pos"]:
        return "فعل ↔ اسم"
    if a["pos"] == "V":
        if a["vf"] != b["vf"]:
            return "وزن فعلي آخر"
        if a["voice"] != b["voice"]:
            return "معلوم ↔ مجهول"
        if a["aspect"] != b["aspect"]:
            return "ماض ↔ مضارع ↔ أمر"
        return "إسناد آخر (شخص، عدد)"
    if a["ntype"] != b["ntype"] or a["vf"] != b["vf"]:
        return "نوع اسم آخر (مصدر، فاعل، مفعول…)"
    if a["number"] != b["number"]:
        return "عدد آخر (مفرد، مثنى، جمع)"
    return "صيغة اسمية أخرى"


def all_pairs(profiles: dict, seed: int = 20261027) -> pd.DataFrame:
    by_root = collections.defaultdict(list)
    for k, p in profiles.items():
        by_root[k[0]].append(p)
    rng = random.Random(seed)
    rows = []
    for root, ps in by_root.items():
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                f, g = ps[i], ps[j]
                obs, mu, p = continuity(f, g, rng=rng)
                rows.append({"root": root, "f": f["form"], "g": g["form"], "n_f": f["n"], "n_g": g["n"],
                             "cos": obs, "cos_null": mu, "continuity": obs / mu if mu else float("nan"),
                             "p_lower": p, "type": transformation(f, g)})
    return pd.DataFrame(rows)

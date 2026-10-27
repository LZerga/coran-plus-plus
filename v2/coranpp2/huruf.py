"""Typology of حروف وضمائر: one drawn from the data (surface only), compared with the
received one (corpus tags, cited source).

Data-driven profile of a harf form: what comes right after it and right before it (forms
of the 120 most frequent neighbours, others pooled by kind), and its place in the
segment. Forms are grouped by average linkage on cosine similarity.
"""

from __future__ import annotations

import collections
import math

import numpy as np
import pandas as pd

RECEIVED = {  # corpus tag -> family (analysis layer)
    "NEG": "نفي", "PRO": "نهي", "CONJ": "عطف", "REM": "استئناف", "CIRC": "حال", "SUP": "زائد",
    "P": "جر", "INTG": "استفهام", "COND": "شرط", "EMPH": "توكيد", "ACC": "توكيد ونصب",
    "RES": "حصر", "EXP": "استثناء", "REL": "موصول", "SUB": "مصدرية", "PRON": "ضمير",
    "DEM": "إشارة", "T": "ظرف زمان", "LOC": "ظرف مكان", "CERT": "تحقيق", "FUT": "استقبال",
    "VOC": "نداء", "RET": "إضراب", "AMD": "استدراك", "ANS": "جواب", "PREV": "كافة",
    "INC": "ابتداء", "SUR": "مفاجأة", "EQ": "تسوية", "CAUS": "سببية", "PRP": "تعليل",
    "EXL": "تفصيل", "IMPN": "اسم فعل", "INT": "تفسير", "AVR": "ردع", "COM": "معية", "RSLT": "جواب الشرط",
    "EXH": "تحضيض", "INL": "حروف مقطعة", "ATT": "تنبيه",
}


def profiles(units: pd.DataFrame, min_n: int = 40, n_neigh: int = 120, scheme: str = "souple"):
    u = units[~units.basmala].reset_index(drop=True)
    col = f"seg_{scheme}"
    seg, form, kind = u[col].to_numpy(), u.form.to_numpy(), u.kind.to_numpy()
    top = [f for f, _ in collections.Counter(form).most_common(n_neigh)]
    topset = set(top)

    def nb(k):
        return form[k] if form[k] in topset else f"<{kind[k]}>"

    prof = collections.defaultdict(collections.Counter)
    received = collections.defaultdict(collections.Counter)
    n = collections.Counter()
    for i in range(len(u)):
        if kind[i] != "harf":
            continue
        f = form[i]
        n[f] += 1
        received[f][RECEIVED.get(u.ann_pos.iat[i], u.ann_pos.iat[i])] += 1
        first = i == 0 or seg[i - 1] != seg[i]
        last = i == len(u) - 1 or seg[i + 1] != seg[i]
        prof[f]["^" if first else "<" + nb(i - 1)] += 1
        prof[f]["$" if last else ">" + nb(i + 1)] += 1
    forms = [f for f, k in n.items() if k >= min_n]
    return forms, prof, received, n


def cluster(forms, prof, k: int):
    keys = sorted({x for f in forms for x in prof[f]})
    X = np.array([[prof[f][x] for x in keys] for f in forms], dtype=float)
    X = X / np.linalg.norm(X, axis=1, keepdims=True)
    S = X @ X.T
    clusters = [[i] for i in range(len(forms))]
    merges = []
    while len(clusters) > k:
        best, pair = -1.0, None
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                s = S[np.ix_(clusters[a], clusters[b])].mean()
                if s > best:
                    best, pair = s, (a, b)
        a, b = pair
        merges.append((list(clusters[a]), list(clusters[b]), best))
        clusters[a] = clusters[a] + clusters[b]
        del clusters[b]
    return clusters, S, merges


def ari(labels_a, labels_b) -> float:
    """Adjusted Rand index between two partitions."""
    n = len(labels_a)
    cont = collections.Counter(zip(labels_a, labels_b))
    a = collections.Counter(labels_a)
    b = collections.Counter(labels_b)
    c2 = lambda x: x * (x - 1) / 2
    sij = sum(c2(v) for v in cont.values())
    sa = sum(c2(v) for v in a.values())
    sb = sum(c2(v) for v in b.values())
    exp = sa * sb / c2(n)
    mx = (sa + sb) / 2
    return (sij - exp) / (mx - exp) if mx != exp else 1.0

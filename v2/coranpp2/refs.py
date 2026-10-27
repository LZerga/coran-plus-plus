"""Pick units by references: "s:a" (a verse) or "s:a:w1-w2" (words w1 to w2)."""

from __future__ import annotations

import pandas as pd


def pick(units: pd.DataFrame, ref: str) -> pd.DataFrame:
    parts = ref.split(":")
    s, a = int(parts[0]), int(parts[1])
    u = units[(units.sura == s) & (units.aya == a)]
    if len(parts) == 3:
        w1, w2 = (int(x) for x in parts[2].split("-"))
        u = u[(u.word >= w1) & (u.word <= w2)]
    return u


def pivot_index(df: pd.DataFrame, form: str) -> int:
    forms = list(df.form)
    return forms.index(form)

"""Confrontation with الإسكافي, الكرماني and ابن الزبير (Q45): adds res["tradition"] to
sorties/resultats.pkl and writes two tables; then run rebuild_report.py.

    .venv/Scripts/python.exe v2/run_tradition.py
"""

from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import pairs as P  # noqa: E402
from coranpp2 import tradition as TR  # noqa: E402
from coranpp2 import variations as V  # noqa: E402

OUT = Path(__file__).resolve().parent / "sorties"
SEED = 20261027


def compute(u=None, segs=None, types=None, occ=None, mini=None) -> dict:
    if u is None:
        u = C.load()
        segs = V.load_segments(u)
        types, occ = V.segment_types(segs)
        _, mini = V.scan(types)
    return TR.analyse(u, segs, types, occ, mini, np.random.default_rng(SEED), P)


def write_tables(tr: dict) -> None:
    pd.DataFrame(tr["pairs"]).to_csv(OUT / "tradition_paires.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(tr["variations"]).to_csv(OUT / "variations_traitees.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    t = time.time()
    res = pickle.loads((OUT / "resultats.pkl").read_bytes())
    res["tradition"] = compute()
    write_tables(res["tradition"])
    (OUT / "resultats.pkl").write_bytes(pickle.dumps(res))
    print(f"tradition : {time.time() - t:.0f} s")

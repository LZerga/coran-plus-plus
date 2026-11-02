"""Minimal variations on free windows (Q48): adds res["windows"] to sorties/resultats.pkl
(needs res["tradition"], see run_tradition.py) and writes a table; then rebuild_report.py.

    .venv/Scripts/python.exe v2/run_windows.py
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
from coranpp2 import variations as V  # noqa: E402
from coranpp2 import windows as W  # noqa: E402

OUT = Path(__file__).resolve().parent / "sorties"
SEED = 20261027


def compute(tradition: dict, u=None, types=None, occ=None, mini=None) -> dict:
    if u is None:
        u = C.load()
        types, occ = V.segment_types(V.load_segments(u))
        _, mini = V.scan(types)
    cited = {tuple(p) for p in tradition["cited"]}
    res = W.analyse(u, types, occ, mini, tradition["pairs"], cited, P, np.random.default_rng(SEED))
    res["chunks"] = W.chunks_control(u, P)
    return res


def write_tables(wr: dict) -> None:
    cols = ["a", "b", "change_a", "change_b", "ops", "category", "seen", "edge", "cross_pause",
            "closes_segment", "opens_segment", "treated", "text_a", "text_b"]
    pd.DataFrame(wr["rows"])[cols].to_csv(OUT / "variations_fenetres.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    t = time.time()
    res = pickle.loads((OUT / "resultats.pkl").read_bytes())
    res["windows"] = compute(res["tradition"])
    write_tables(res["windows"])
    (OUT / "resultats.pkl").write_bytes(pickle.dumps(res))
    print(f"fenêtres : {time.time() - t:.0f} s")

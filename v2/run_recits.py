"""Parallel passages and the rhyme of the closings: adds res["recits"] to
sorties/resultats.pkl (needs res["windows"] and res["tradition"]); then rebuild_report.py.

    .venv/Scripts/python.exe v2/run_recits.py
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
from coranpp2 import recits as RC  # noqa: E402

OUT = Path(__file__).resolve().parent / "sorties"
SEED = 20261027


def compute(windows: dict, tradition: dict, u=None) -> dict:
    u = C.load() if u is None else u
    cited = {tuple(p) for p in tradition["cited"]}
    rng = np.random.default_rng(SEED)
    rc = RC.analyse(u, windows["rows"], cited, P, rng)
    rc["rhyme_dose"] = RC.rhyme_dose(windows["rows"], u, rng)
    return rc


def write_tables(rc: dict) -> None:
    pd.DataFrame([r for r in rc["rows"] if r["cover"] >= rc["min_cover"]]).to_csv(
        OUT / "recits_paralleles.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    t = time.time()
    res = pickle.loads((OUT / "resultats.pkl").read_bytes())
    res["recits"] = compute(res["windows"], res["tradition"])
    write_tables(res["recits"])
    (OUT / "resultats.pkl").write_bytes(pickle.dumps(res))
    print(f"récits : {time.time() - t:.0f} s")

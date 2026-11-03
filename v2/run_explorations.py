"""Order and exclusions, transformation as an operator, what decides the closing, formal and
narrative identity, the pause as a boundary (Q50–Q58): adds six keys to sorties/resultats.pkl (needs res["tradition"]);
then rebuild_report.py.

    .venv/Scripts/python.exe v2/run_explorations.py
"""

from __future__ import annotations

import hashlib
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coranpp2 import choix as X  # noqa: E402
from coranpp2 import cloture as K  # noqa: E402
from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import foncteur as Fo  # noqa: E402
from coranpp2 import identite as I  # noqa: E402
from coranpp2 import ordre as O  # noqa: E402
from coranpp2 import pause as PA  # noqa: E402

OUT = Path(__file__).resolve().parent / "sorties"
SEED = 20261102


def compute(tradition: dict, u=None) -> dict:
    u = C.load() if u is None else u
    cited = {tuple(p) for p in tradition["cited"]}
    rng = np.random.default_rng(SEED)
    out = {"ordre": O.analyse(u, cited, rng), "foncteur": Fo.analyse(u, rng),
           "cloture": K.analyse(u, rng), "identite": I.analyse(u, rng)}
    rng2 = np.random.default_rng(SEED + 1)   # its own stream: the numbers above do not move
    out["cloture"]["decompose"] = K.decompose(u, rng2)
    out["cloture"]["root_laws"] = K.root_laws(u, rng2)
    out["cloture"]["without_formulas"] = K.laws_without_formulas(u, rng2)
    out["cloture"]["sura_map"] = K.sura_map(u, rng2)
    out["cloture"]["open"] = K.open_closings(u, rng2)
    out["cloture"]["two_ways"] = K.two_ways(u, rng2)
    out["pause"] = PA.analyse(u, rng2)
    out["pause"]["scale"] = PA.scale(u, rng2)
    out["choix"] = X.analyse(u, rng2)
    return out


def write_tables(ex: dict) -> None:
    co = ex["ordre"]["coordinated"]["pairs"]
    pd.DataFrame([{k: r[k] for k in ("first", "second", "n", "k", "share", "q")} |
                  {"exceptions": " ".join(f"{s}:{a}" for _, _, s, a in r["exc"])} for r in co]).to_csv(
        OUT / "ordre_coordination.csv", index=False, encoding="utf-8-sig")
    xc = ex["ordre"]["exclusions"]["exclusions"]
    pd.DataFrame(xc, columns=["x", "y", "attendu", "observe", "q"]).to_csv(OUT / "exclusions.csv", index=False, encoding="utf-8-sig")
    rows = [{"cloture": s["closing"], "versets": s["n"], "racine_du_corps": x["root"], "observe": x["obs"], "attendu": x["expected"], "q": x["q"]}
            for s in ex["cloture"]["signatures"] for x in s["roots"]]
    pd.DataFrame(rows).to_csv(OUT / "cloture_signatures.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([dict(x, genre="interdit") for x in ex["choix"]["forbidden"]] + [dict(x, genre="obligation") for x in ex["choix"]["obliged"]]).to_csv(
        OUT / "choix_formes.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{"racine": r["root"], "versets": r["verses"], "entropie": r["entropy"], "hasard": r["null"], "gain": r["gain"], "q": r["q"],
                   "clotures": " ".join(f"{w}:{n}" for w, n in r["top"])} for r in ex["cloture"]["root_laws"]["table"]]).to_csv(
        OUT / "lois_cloture_racines.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    t = time.time()
    res = pickle.loads((OUT / "resultats.pkl").read_bytes())
    ex = compute(res["tradition"])
    res.update(ex)
    write_tables(ex)
    # every number must point at the code that made it (rule 6)
    code = sorted((Path(__file__).parent / "coranpp2").glob("*.py"))
    res["journal"]["code"] = hashlib.sha256(b"".join(f.read_bytes() for f in code)).hexdigest()[:12]
    res["journal"]["date"] = time.strftime("%Y-%m-%d %H:%M")
    (OUT / "resultats.pkl").write_bytes(pickle.dumps(res))
    print(f"explorations : {time.time() - t:.0f} s")

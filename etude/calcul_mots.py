"""M-61 : M-37 refaite, à part du calcul principal (python -m etude.calcul_mots). Relit les paires des tables
`typologie_*.csv` (calcul M-58) ; les pages `mots_*.html` et les tables `mots_*.csv` sont remplacées."""

from __future__ import annotations

import csv
import json
from types import SimpleNamespace

from .chemins import ETUDE_DIR, SORTIES


def main() -> None:
    import sys
    import time

    import yaml

    from . import corpus as C
    from . import mots as MO
    from . import pages
    from . import pages_mots as PMO
    from . import portes as PO
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    res = {}
    for d in ("souple", "aya"):
        r = R.recenser(units, d, params)
        idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
        with open(SORTIES / "tables" / f"typologie_{d}.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        cl = [SimpleNamespace(a=idx[x["texte_a"]], b=idx[x["texte_b"]], type=x["type_ancien"],
                              marques=[m for m in x["marques"].split(" | ") if m]) for x in rows]
        rs = MO.remplacements(r, cl, PO.surveilles(r.textes, params))
        res[d] = MO.resume(rs)
        MO.table(rs, r).to_csv(SORTIES / "tables" / f"mots_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"mots_{d}.html").write_text(PMO.page_mots(r, rs), encoding="utf-8")
        print(d, round(time.time() - t0))
    (SORTIES / "tables" / "mots.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    jf = SORTIES / "journal_calcul.json"
    if jf.exists():
        j = json.loads(jf.read_text(encoding="utf-8"))
        j["mots"] = res
        jf.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print(json.dumps({d: {k: x[k] for k in ("remplacements", "natures", "groupes", "deja_lus", "places")}
                      for d, x in res.items()}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

"""Calcul de M-52 (second moteur, M-49 ; M-102) : chaque racine, ses bases et ses صيغ (python -m etude.calcul_ensembles).

Écrit sorties/ensembles.html et sorties/tables/ensembles_*.csv / ensembles.json. Le calcul principal l'appelle aussi
(après la table تشابه) ; lancé seul, il relit les tables تشابه déjà écrites et met à jour journal_calcul.json."""

from __future__ import annotations

import csv
import json
import sys
import time

from . import corpus as C
from . import ensembles as EN
from . import pages_ensembles as PEN
from .chemins import SORTIES


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def calculer(units, sorties=SORTIES) -> dict:
    tables = sorties / "tables"
    ens, base_de = EN.ensembles(units)
    aya = None
    if (tables / "tachabuh_aya.csv").exists():
        aya = EN.substitutions(ens, base_de, _lire(tables / "tachabuh_aya.csv"))
    c = EN.substitutions(ens, base_de, _lire(tables / "tachabuh_souple.csv"))     # en dernier : les fiches en segments
    s = EN.resume(ens)
    lim = {"ta": EN.coupures_ta(ens)}
    EN.table_racines(ens).to_csv(tables / "ensembles_racines.csv", index=False, encoding="utf-8-sig")
    EN.table_sigha(ens).to_csv(tables / "ensembles_bases.csv", index=False, encoding="utf-8-sig")
    (sorties / "ensembles.html").write_text(PEN.page_ensembles(ens, s, c, aya, lim), encoding="utf-8")
    out = {**s, "substitutions_souple": c, "substitutions_aya": aya, "limites": lim}
    (tables / "ensembles.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    res = calculer(C.load())
    j = SORTIES / "journal_calcul.json"
    if j.exists():
        journal = json.loads(j.read_text(encoding="utf-8"))
        journal["ensembles"] = res
        j.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages, plan
    pages.refaire_nav(SORTIES)
    plan.ecrire(SORTIES)
    print(json.dumps({k: v for k, v in res.items() if not isinstance(v, dict)}, ensure_ascii=False))
    print(f"fait en {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()

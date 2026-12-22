"""Les racines (M-52, M-102, M-121) : l'inventaire commun, le moteur 1 (tout le Coran), le moteur 2 (dans les paires).

Écrit `tables/inventaire_mots.csv` ; sorties/ensembles.html et `tables/ensembles_*.csv` (moteur 1) ; racines_paires.html et
`tables/racines_paires.*` (moteur 2). Le calcul principal l'appelle après la description ; lancé seul
(`python -m etude.calcul_ensembles`), il relit la description déjà écrite et met à jour journal_calcul.json."""

from __future__ import annotations

import json
import sys
import time

from . import corpus as C
from . import ensembles as EN
from . import inventaire as IN
from . import pages_ensembles as PEN
from . import racines_paires as RP
from .chemins import SORTIES


def calculer(units, sorties=SORTIES) -> dict:
    tables = sorties / "tables"
    inv = IN.construire(units)
    IN.controler(inv, units)
    inv.to_csv(tables / "inventaire_mots.csv", index=False, encoding="utf-8-sig")
    ens, _ = EN.ensembles(inv)
    s = EN.resume(ens)
    if s["occurrences"] != int((inv["sorte"] == "racine").sum()):
        raise ValueError("racines : la somme des occurrences n'est pas celle de l'inventaire")
    lim = {"ta": EN.coupures_ta(ens)}
    EN.table_racines(ens).to_csv(tables / "ensembles_racines.csv", index=False, encoding="utf-8-sig")
    EN.table_sigha(ens).to_csv(tables / "ensembles_bases.csv", index=False, encoding="utf-8-sig")
    (tables / "ensembles.json").write_text(json.dumps({**s, "limites": lim}, ensure_ascii=False, indent=1), encoding="utf-8")
    p = RP.calculer(inv, sorties)
    avec = set(ens) - {r for r, _ in p["pas_vues_varier"]} - set(p["hors_des_paires"])      # pour le lien seulement
    (sorties / "ensembles.html").write_text(PEN.page_ensembles(ens, s, lim, avec), encoding="utf-8")
    return {**s, "limites": lim, "racines_en_substitution": p["racines_en_substitution"]}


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

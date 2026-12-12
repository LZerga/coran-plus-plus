"""Les pages des familles, de leurs cadres et du réseau, refaites hors du calcul principal (JOURNAL M-76) :
recensement, porte, familles (lot 2 bis), réseau, avec les mêmes fonctions et les mêmes paramètres que `python -m etude`.
Vérifie que les chiffres sont ceux du dernier calcul entier (`journal_calcul.json`). Les tables ne sont pas réécrites.
(python -m etude.calcul_familles)"""

from __future__ import annotations

import json
import sys
import time

import yaml

from .chemins import ETUDE_DIR, SORTIES


def main() -> None:
    from . import corpus as C
    from . import groupes as G
    from . import pages
    from . import pages_groupes as PG
    from . import pages_reseau as PR
    from . import portes as PO
    from . import recensement as R
    from . import reseau as RS
    from . import variations as V
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    versets = [[e.form for e in x.els] for x in V.load_segments(units, "aya")]
    jf = SORTIES / "journal_calcul.json"
    journal = json.loads(jf.read_text(encoding="utf-8")) if jf.exists() else {}
    ecarts = {}
    for d in params["decoupages"]:
        print(f"familles : {d} …", flush=True)
        r = R.recenser(units, d, params)
        por = PO.ouvrir(r, params)
        PO.noter_hasard(por, PO.hasard(r, por, params))
        vue_var = PO.vue_familles(por.fiches, params)
        e2 = G.etage2(r, params, aretes=[(f.a, f.b) for f in vue_var])
        rese = RS.construire(r, vue_var, e2.groupes, versets)
        PG.ecrire(d, r, e2, SORTIES)
        (SORTIES / f"reseau_{d}.html").write_text(PR.page_reseau(r, rese), encoding="utf-8")
        nouveau = {"lot2": G.resume(e2, r, params["groupes"]["ecart_max"]), "reseau": RS.resume(rese)}
        for cle, res in nouveau.items():
            avant = (journal.get(cle) or {}).get(d) or {}
            ecarts[f"{cle} {d}"] = {k: (avant.get(k), v) for k, v in res.items()
                                    if k in avant and not isinstance(v, (dict, list)) and avant.get(k) != v}
    pages.refaire_nav(SORTIES)
    print(json.dumps({"ecarts_avec_le_dernier_calcul": ecarts, "secondes": round(time.time() - t0)},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

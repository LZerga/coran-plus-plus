"""M-88 : refaire les seules pages des vues (`vue_*_{d}.html`), avec les mots communs en couleur, sans le calcul entier
(les portes sont rouvertes ; le hasard n'entre pas dans ces pages).

`python -m etude.pages_vues`."""

from __future__ import annotations

import sys
import time


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_portes as PP
    from . import portes as PO
    from . import recensement as R
    from .chemins import ETUDE_DIR, SORTIES
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        por = PO.ouvrir(r, params)
        for v in PO.VUES:
            if v != "formule":
                (SORTIES / f"vue_{v}_{d}.html").write_text(PP.page_vue(r, por, v, params), encoding="utf-8")
        for v in PP.SOUS_PARTAGE:
            (SORTIES / f"vue_{v}_{d}.html").write_text(PP.page_vue(r, por, v, params), encoding="utf-8")
        print(d, len(por.fiches), round(time.time() - t0), flush=True)
    pages.ajouter_scripts(SORTIES)
    pages.refaire_nav(SORTIES)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

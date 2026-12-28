"""Calcul de M-53 (second moteur, M-49) : les cases et leurs ensembles (python -m etude.calcul_cases).

Écrit sorties/cases.html, sorties/tables/cases_ensembles.csv et cases.json ; met à jour journal_calcul.json. Le calcul
principal l'appelle aussi, avec les cadres et les formules qu'il a déjà faits."""

from __future__ import annotations

import json
import sys
import time

import yaml

from . import cases as CA
from . import ensembles as EN
from . import inventaire as IN
from . import pages_cases as PCA
from .chemins import ETUDE_DIR, SORTIES


def calculer(units, r, cadres, fs, Q, sorties=SORTIES) -> dict:
    T = r.textes
    F = [t.forms for t in T]
    rb, amb = CA.correspondance(T)
    cs = CA.cases_cadres(cadres, F, Q, lambda k: T[k].refs[0]) + CA.cases_formules(fs)
    for c in cs:
        CA.mesurer(c, rb)
    for c in cs:
        if c.famille == "cadre":
            CA.etendre(c, rb)                                   # M-54
    s = CA.resume(cs, amb)
    s["etendu"] = CA.resume_etendu(cs)
    ctl = CA.controle(cs, rb)
    ctl["etendu"] = CA.controle_etendu(cs, rb)
    ens, _ = EN.ensembles(IN.construire(units))
    n_sigha = {k: len(v.sigha) for k, v in ens.items()}
    CA.table(cs).to_csv(sorties / "tables" / "cases_ensembles.csv", index=False, encoding="utf-8-sig")
    (sorties / "cases.html").write_text(PCA.page_cases(cs, rb, n_sigha, s, ctl), encoding="utf-8")
    out = {**s, "controle": ctl}
    (sorties / "tables" / "cases.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main() -> None:
    from . import ajza as AJ, corpus as C, formules as FO, portes as PO, recensement as R, regles as RG
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    r = R.recenser(units, "souple", params)
    F = [t.forms for t in r.textes]
    Q = PO.surveilles(r.textes, params)
    cadres = AJ.cadres_xy(F, Q, trou_min=params["ajza"]["trou_min"], trou_max=params["ajza"]["trou_max"])
    pf = params.get("formules", {})
    fs = FO.formules(r, AJ.ajza(F), Q, RG.occurrences(units, r), pf.get("mots_min", 3),
                     FO.waw_detachee(units) if pf.get("couper_waw_finale") else None,
                     FO.mots_pleins(r) if pf.get("courte_mot_plein") else None)
    res = calculer(units, r, cadres, fs, Q)
    j = SORTIES / "journal_calcul.json"
    if j.exists():
        journal = json.loads(j.read_text(encoding="utf-8"))
        journal["cases"] = res
        j.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages, plan
    pages.refaire_nav(SORTIES)
    plan.ecrire(SORTIES)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"fait en {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()

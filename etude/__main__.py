"""Tout recalculer et écrire les pages :  ../.venv/Scripts/python.exe -m etude [--ouvrir]"""

from __future__ import annotations

import datetime
import hashlib
import json
import subprocess
import sys
import time
import webbrowser

import yaml

from . import corpus as C
from . import groupes as G
from . import pages
from . import pages_groupes as PG
from . import pages_portes as PP
from . import portes as PO
from . import pages_reseau as PR
from . import reseau as RS
from . import variations as V
from . import recensement as R
from .chemins import ETUDE_DIR, SORTIES


def version_du_code() -> str:
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
        sale = subprocess.run(["git", "status", "--porcelain", "etude", "parametres.yaml"], cwd=ETUDE_DIR,
                              capture_output=True, text=True).stdout.strip()
        return h + (" (modifié)" if sale else "")
    except OSError:
        return "inconnue"


def main() -> None:
    t0 = time.time()
    texte_params = (ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8")
    params = yaml.safe_load(texte_params)
    units = C.load()
    rec, res, has, e2, res2 = {}, {}, {}, {}, {}
    por, has_p, res_p, crit = {}, {}, {}, {}
    rese, res_r = {}, {}
    versets = [[e.form for e in x.els] for x in V.load_segments(units, "aya")]
    for d in params["decoupages"]:
        print(f"recensement : {d} …", flush=True)
        rec[d] = R.recenser(units, d, params)
        res[d] = R.resume(rec[d])
        print(f"contrôle au hasard : {d} …", flush=True)
        has[d] = R.hasard(rec[d], params)
        print(f"porte et fiches : {d} …", flush=True)
        por[d] = PO.ouvrir(rec[d], params)
        has_p[d] = PO.hasard(rec[d], por[d], params)
        t, ok = PO.critere_deux_zones(has_p[d], params)
        crit[d] = {"hasard_deux_zones": round(t, 4), "gardees": ok}
        if not ok:      # décision 3 (M-16) : critère fixé avant calcul ; les paires à deux zones restent dehors
            print(f"  deux zones : hasard {t:.1%} > maximum, paires écartées", flush=True)
            hors = [f for f in por[d].fiches if f.deux_zones and f.porte == "2"]
            p2 = dict(params, porte=dict(params["porte"], porte2_deux_zones=False))
            por[d] = PO.ouvrir(rec[d], p2)
            has_p[d] = PO.hasard(rec[d], por[d], p2)
            por[d].hors, por[d].hors_hasard = hors, t         # liste à part (M-18)
        PO.noter_hasard(por[d], has_p[d])
        res_p[d] = PO.resume(por[d], has_p[d], params)
        print(f"groupes et cadres : {d} …", flush=True)
        vue_var = PO.vue(por[d].fiches, "variation", params)
        e2[d] = G.etage2(rec[d], params, aretes=[(f.a, f.b) for f in vue_var])      # lot 2 bis (M-18)
        print(f"réseau : {d} …", flush=True)
        rese[d] = RS.construire(rec[d], vue_var, e2[d].groupes, versets)
        res_r[d] = RS.resume(rese[d])
        res2[d] = G.resume(e2[d], rec[d], params["groupes"]["ecart_max"])
    recouv = R.recouvrement(rec["souple"], rec["aya"])
    journal = {
        "date": datetime.date.today().isoformat(), "code": version_du_code(),
        "parametres": params, "parametres_empreinte": hashlib.sha256(texte_params.encode()).hexdigest()[:10],
        "tirages": params["hasard"]["tirages"], "sources": units.attrs.get("sources", {}),
        "resultats": res, "hasard": has, "lot1bis": res_p, "lot1bis_hasard": has_p, "deux_zones": crit, "lot2": res2, "reseau": res_r, "recouvrement": recouv, "secondes": round(time.time() - t0, 1),
    }
    tables = SORTIES / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    for d, r in rec.items():
        R.table_paires(r).to_csv(tables / f"paires_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_paires(r, r.paires_c).to_csv(tables / f"paires_niveau_C_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_repetitions(r).to_csv(tables / f"repetitions_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"paires_{d}.html").write_text(pages.page_paires(r), encoding="utf-8")
        G.table_noyaux(e2[d], r).to_csv(tables / f"noyaux_{d}.csv", index=False, encoding="utf-8-sig")
        G.table_cadres(e2[d], r).to_csv(tables / f"cadres_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"groupes_{d}.html").write_text(PG.page_groupes(r, e2[d]), encoding="utf-8")
        (SORTIES / f"cadres_{d}.html").write_text(PG.page_cadres(r, e2[d]), encoding="utf-8")
        PO.table_fiches(r, por[d]).to_csv(tables / f"fiches_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"portes_{d}.html").write_text(PP.page_portes(r, por[d], has_p[d], params, (crit[d]["hasard_deux_zones"], crit[d]["gardees"])), encoding="utf-8")
        for v in ("variation", "formule"):
            (SORTIES / f"vue_{v}_{d}.html").write_text(PP.page_vue(r, por[d], v, params), encoding="utf-8")
        RS.table_carres(r, rese[d]).to_csv(tables / f"carres_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"reseau_{d}.html").write_text(PR.page_reseau(r, rese[d]), encoding="utf-8")
        (SORTIES / f"deux_zones_{d}.html").write_text(PP.page_hors(r, por[d], params), encoding="utf-8")
        PO.table_fiches(r, PO.Portes(por[d].surveilles, por[d].hors)).to_csv(tables / f"deux_zones_{d}.csv", index=False, encoding="utf-8-sig")
    (SORTIES / "repetitions.html").write_text(pages.page_repetitions(rec["souple"]), encoding="utf-8")
    (SORTIES / "index.html").write_text(pages.page_accueil(res, has, recouv, journal, PP.section_accueil(res_p, has_p, crit) + PR.section_accueil(res_r) + PG.section_accueil(res2, e2, rec)), encoding="utf-8")
    (SORTIES / "journal_calcul.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"fait en {journal['secondes']} s → {SORTIES / 'index.html'}")
    if "--ouvrir" in sys.argv:
        webbrowser.open((SORTIES / "index.html").as_uri())


if __name__ == "__main__":
    main()

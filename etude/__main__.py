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
from . import pages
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
    rec, res, has = {}, {}, {}
    for d in params["decoupages"]:
        print(f"recensement : {d} …", flush=True)
        rec[d] = R.recenser(units, d, params)
        res[d] = R.resume(rec[d])
        print(f"contrôle au hasard : {d} …", flush=True)
        has[d] = R.hasard(rec[d], params)
    recouv = R.recouvrement(rec["souple"], rec["aya"])
    journal = {
        "date": datetime.date.today().isoformat(), "code": version_du_code(),
        "parametres": params, "parametres_empreinte": hashlib.sha256(texte_params.encode()).hexdigest()[:10],
        "tirages": params["hasard"]["tirages"], "sources": units.attrs.get("sources", {}),
        "resultats": res, "hasard": has, "recouvrement": recouv, "secondes": round(time.time() - t0, 1),
    }
    tables = SORTIES / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    for d, r in rec.items():
        R.table_paires(r).to_csv(tables / f"paires_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_paires(r, r.paires_c).to_csv(tables / f"paires_niveau_C_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_repetitions(r).to_csv(tables / f"repetitions_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"paires_{d}.html").write_text(pages.page_paires(r), encoding="utf-8")
    (SORTIES / "repetitions.html").write_text(pages.page_repetitions(rec["souple"]), encoding="utf-8")
    (SORTIES / "index.html").write_text(pages.page_accueil(res, has, recouv, journal), encoding="utf-8")
    (SORTIES / "journal_calcul.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"fait en {journal['secondes']} s → {SORTIES / 'index.html'}")
    if "--ouvrir" in sys.argv:
        webbrowser.open((SORTIES / "index.html").as_uri())


if __name__ == "__main__":
    main()

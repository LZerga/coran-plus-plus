"""M-135 : le registre des segments, une fois les paires éparses triées (`tri_epars`). Une paire qui sort garde son numéro et reste dans les
tables de la porte ; elle se lit dans la page que donne `PAGE`. M-137 : le registre des versets suit le même tri (`versets_tri`).

`python -m etude.registre` : pages `registre_souple*.html` et `registre_aya*.html`, depuis les tables (sans refaire la porte)."""

from __future__ import annotations

import collections
import csv
import sys

from . import description as DS
from . import pages_registre as PRE
from . import portes as PO
from . import tri_epars as TR
from .chemins import ETUDE_DIR, SORTIES

PAGE = {TR.FORMULE: "formules_souple.html", TR.FORMULE_R: "formules_souple.html", TR.FORMULE_F: "formules_souple.html", TR.UN_SEUL: "epars_tri.html", TR.SAIT_PAS: "epars_tri.html",
        TR.NON: "epars_tri.html", TR.SEPARE: "epars_tri.html", TR.INV_NON: "inverses_juger.html", TR.INV_SAIT_PAS: "inverses_juger.html", TR.MIXTE: "moules_mixtes.html"}
PAGES = {"souple": PAGE, "aya": dict.fromkeys(PAGE, "versets_tri.html")}      # M-137


def lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def partager(rows: list[dict], tri: dict[str, str]) -> tuple[list[dict], dict[str, str]]:
    """(les paires qui restent, celles qui sortent : {numéro : sort}). Celles que l'auteur a jugées portent `jugee`."""
    inconnus = set(tri) - {x["id"] for x in rows}
    if inconnus:
        raise ValueError(f"registre : le tri parle de paires qui n'existent pas : {sorted(inconnus)[:5]}")
    sortent = {k: v for k, v in tri.items() if v not in TR.RESTENT}
    return [x | {"jugee": tri.get(x["id"]) in (TR.JUGEE, TR.INV_OUI, TR.DEHORS) or x.get("porte") == PO.JUGEE} for x in rows if x["id"] not in sortent], sortent


def signaux(idx: dict[str, int]) -> dict[str, list]:
    """M-117 : les versets proches sans aucune paire de segments, relus dans leur table (comme `hors_porte.ecrire`)."""
    out = collections.defaultdict(list)
    for x in lire("versets_sans_segments.csv"):
        for (t, r), s in (((x["texte_a"], x["refs_a"]), x["refs_b"]), ((x["texte_b"], x["refs_b"]), x["refs_a"])):
            for ref in r.split():
                out[ref].append((s.split()[0], idx[t], int(r.split()[0].split(":")[0])))
    return out


def ecrire(units, r, params: dict, sig: dict | None) -> dict:
    d = r.decoupage
    idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}

    def avec_index(xs):
        return [x | {"a": idx[x["texte_a"]], "b": idx[x["texte_b"]]} for x in xs]
    restent, sortent = partager(avec_index(lire(f"description_{d}.csv")), TR.lire(d=d))
    PRE.ecrire(units, r, restent, SORTIES, avec_index(lire(f"structures_{d}.csv")), bool(params["description"].get("formules_a_part")), sig, sortent)
    return {"restent": len(restent), "sortent": dict(collections.Counter(sortent.values()))}


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    aya = R.recenser(units, "aya", params)
    versets = {" ".join(t.forms): k for k, t in enumerate(aya.textes)}
    print(ecrire(units, R.recenser(units, "souple", params), params, signaux(versets)))
    print(ecrire(units, aya, params, None))


if __name__ == "__main__":
    main()

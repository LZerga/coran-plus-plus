"""Calcul de M-64 et M-65 hors du calcul principal (python -m etude.calcul_parties) : la partie commune de chaque paire,
son groupe, et la fiche de chaque groupe, pour les segments souples et les versets.

Lit `tables/typologie_*.csv` (les paires de la porte) et `tables/formules_*.csv` ; recalcule la forme de chaque paire
(comme M-58) pour lire la place de sa partie commune. Écrit `parties_*.html`, `tables/parties_*.csv`, `parties.json` et
met à jour `journal_calcul.json`. Le calcul principal fait la même chose avec ce qu'il a déjà calculé."""

from __future__ import annotations

import csv
import json
import sys
import time
from types import SimpleNamespace

import yaml

from . import cases as CA
from . import contenus as CO
from . import parties as PA
from .chemins import ETUDE_DIR, SORTIES


def _lire(p) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def classes_de_la_table(r, rows: list[dict], Q: set[str]) -> tuple[list[SimpleNamespace], int]:
    """Les paires de la table, avec leur forme recalculée, leur partie commune et ses blocs ; rend aussi le nombre de
    formes qui diffèrent de la table (attendu : 0)."""
    from . import formes as FM
    from . import pairs as P
    from . import typologie as TY
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    out, ecarts = [], 0
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        A, B = T[a].seg.els, T[b].seg.els
        f = FM.forme(A, B, Q, P.compare(A, B), sans_isoles=True)
        ecarts += f.forme != x["forme"]
        out.append(SimpleNamespace(a=a, b=b, forme=f.forme, composition=f.composition, partie=CO.contenu(A, f),
                                   blocs=list(f.blocs), groupe="", groupe_paires=0, groupe_textes=0,
                                   sorte=CO.sorte(A, f)))
    TY.numeroter(out, "S" if r.decoupage == "souple" else "V")
    return out, ecarts


def formules_de_la_table(d: str) -> dict[str, int]:
    p = SORTIES / "tables" / f"formules_{d}.csv"
    return {x["formule"]: int(x["occurrences"]) for x in _lire(p)} if p.exists() else {}


def ecrire(d: str, r, ps: list[PA.Partie], s: dict, sorties=SORTIES) -> None:
    from . import pages_parties as PPA
    PA.table(ps, r.textes).to_csv(sorties / "tables" / f"parties_{d}.csv", index=False, encoding="utf-8-sig")
    (sorties / f"parties_{d}.html").write_text(PPA.page_parties(r, ps, s), encoding="utf-8")


def calculer(units, r, classes, occ, formules: dict[str, int]) -> tuple[list[PA.Partie], dict]:
    rb, amb = CA.correspondance(r.textes)
    ps = PA.parties(r.textes, classes, occ, formules, rb)
    s = PA.resume(ps, amb)
    s["controle"] = CA.controle([c for p in ps for c in p.cases], rb)
    return ps, s


def main() -> None:
    from . import corpus as C
    from . import portes as PO
    from . import recensement as R
    from . import regles as RG
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    res = {}
    for d in params["decoupages"]:
        print(f"parties communes : {d} …", flush=True)
        r = R.recenser(units, d, params)
        Q = PO.surveilles(r.textes, params)
        cl, ecarts = classes_de_la_table(r, _lire(SORTIES / "tables" / f"typologie_{d}.csv"), Q)
        ps, s = calculer(units, r, cl, RG.occurrences(units, r), formules_de_la_table(d))
        s["formes_differentes_de_la_table"] = ecarts
        ecrire(d, r, ps, s)
        res[d] = s
    (SORTIES / "tables" / "parties.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    j = SORTIES / "journal_calcul.json"
    if j.exists():
        journal = json.loads(j.read_text(encoding="utf-8"))
        journal["parties"] = res
        j.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages
    pages.refaire_nav(SORTIES)
    print(json.dumps({d: {k: v for k, v in s.items() if k not in ("lecture_cases",)} for d, s in res.items()},
                     ensure_ascii=False, indent=1))
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()

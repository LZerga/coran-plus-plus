"""Moteur 2 des racines (M-121) : dans les paires seulement, quelle صيغة se tient en face de quelle autre.

Lu sur les couleurs de la description (`description_<d>.csv` : `r…=1`, `r…=2` même base, `r…=3` même racine, autre base),
donc sur ce que le registre montre. Chaque face-à-face est compté en **paires** et en **endroits** : les mots différents du
Coran qui s'y trouvent (lus dans l'inventaire), pour qu'un passage très répété ne pèse pas seul. Aucun chiffre du
moteur 1 ici ; une racine sans face-à-face n'est « pas vue varier dans les paires », rien de plus.

`python -m etude.racines_paires` : `tables/racines_paires.csv`, `tables/racines_paires.json`, page `racines_paires.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import couleurs as CL
from . import inventaire as IN
from .chemins import SORTIES

SORTES = {"base": "même base", "racine": "autre base"}
N_FACES, N_COULEUR = 15, 3


@dataclass
class Face:
    a: str
    b: str
    sorte: str
    paires: set[str] = field(default_factory=set)
    endroits: set[str] = field(default_factory=set)
    exemples: list[tuple[str, str]] = field(default_factory=list)      # (référence, référence)
    vue: dict | None = None                                           # la première paire, pour l'exemple en couleur


@dataclass
class RacineP:
    racine: str
    paires: set[str] = field(default_factory=set)
    endroits: set[str] = field(default_factory=set)
    faces: list[Face] = field(default_factory=list)
    presente: int = 0                                                 # endroits de la racine dans un segment en paire


def lire(lignes: list[dict], textes: dict[str, list]) -> tuple[dict[str, RacineP], dict]:
    """(racine -> ses face-à-face, comptes). `textes` : `inventaire.textes`."""
    out: dict[str, RacineP] = {}
    faces: dict[tuple, Face] = {}
    n = collections.Counter()
    vus: set[str] = set()
    ecartes: list[list[str]] = []
    for x in lignes:
        ta, tb = x["texte_a"], x["texte_b"]
        vus.update((ta, tb))
        ca, _ = CL.lire(x["couleurs"])
        for i, t in enumerate(ca):
            k, j, code, r, _ = CL.analyser(t)
            if k != "r":
                continue
            n["couples"] += 1
            if not r:
                n["sans_racine"] += 1                                 # عَلَيكُم / عَلَيهم : même base, aucune racine
                continue
            oa, ob = textes[ta], textes[tb]
            fa, fb = oa[0][i][1], ob[0][j][1]
            if oa[0][i][2] != r or ob[0][j][2] != r:                  # كُنَّا / لَكَ : la même base écrite, une seule a la racine
                n["ecartes"] += 1
                ecartes.append([fa, fb, r, x["id"]])
                continue
            sorte = "base" if code in (1, 2) else "racine"
            a, b = sorted((fa, fb))
            f = faces.setdefault((r, a, b), Face(a, b, sorte))
            pl = {o[i][0] for o in oa} | {o[j][0] for o in ob}
            f.paires.add(x["id"])
            f.endroits |= pl
            if len(f.exemples) < 3:
                f.exemples.append((_verset(oa[0][i][0]), _verset(ob[0][j][0])))
            f.vue = f.vue or x
            R = out.setdefault(r, RacineP(r))
            R.paires.add(x["id"])
            R.endroits |= pl
            n["couples_racine"] += 1
    for (r, _, _), f in faces.items():
        out[r].faces.append(f)
    presente = collections.Counter(rac for t in vus for o in textes[t] for _, _, rac in o if rac)
    for r, R in out.items():
        R.faces.sort(key=lambda f: (-len(f.endroits), -len(f.paires), f.a, f.b))
        R.presente = presente[r]
    n["textes"] = len(vus)
    return out, {**n, "presente": presente, "liste_ecartes": ecartes}


def _verset(ref: str) -> str:
    return ":".join(ref.split(":")[:2])


def controler(rs: dict[str, RacineP], inv) -> None:
    """Bloquant : chaque endroit est, dans l'inventaire, un mot de la même racine, avec une des formes du face-à-face."""
    ici = {ref: (r, f) for ref, r, f in zip(inv["ref"], inv["racine"], inv["forme"])}
    for r, R in rs.items():
        for f in R.faces:
            for e in f.endroits:
                if ici[e][0] != r or ici[e][1] not in (f.a, f.b):
                    raise ValueError(f"racines_paires : {e} n'est pas un mot de {r} écrit {f.a} ou {f.b}")
        if len(R.endroits) > R.presente:
            raise ValueError(f"racines_paires : {r} a plus d'endroits en face-à-face que d'endroits dans les paires")


def resume(rs: dict[str, RacineP], n: dict, inv) -> dict:
    faces = [f for R in rs.values() for f in R.faces]
    par = {s: [f for f in faces if f.sorte == s] for s in SORTES}
    lourdes = sorted(rs.values(), key=lambda R: -len(R.paires))[:10]
    tp, te = sum(len(R.paires) for R in rs.values()), sum(len(R.endroits) for R in rs.values())
    pr = n["presente"]
    return {"couples": n["couples"], "couples_racine": n["couples_racine"], "sans_racine": n.get("sans_racine", 0),
            "ecartes": n["liste_ecartes"],
            "racines_en_substitution": len(rs), "racines_presentes": len(pr), "endroits": te,
            "endroits_presents": sum(pr.values()), "faces": len(faces),
            "par_sorte": {s: {"faces": len(v), "paires": sum(len(f.paires) for f in v),
                              "endroits": len({e for f in v for e in f.endroits})} for s, v in par.items()},
            "dix_part_paires": sum(len(R.paires) for R in lourdes) / tp if tp else 0,
            "dix_part_endroits": sum(len(R.endroits) for R in lourdes) / te if te else 0,
            "dix": [R.racine for R in lourdes],
            "pas_vues_varier": sorted(((r, v) for r, v in pr.items() if r not in rs), key=lambda x: (-x[1], x[0])),
            "hors_des_paires": sorted(set(inv["racine"]) - set(pr) - {""})}


def ecrire_table(rs: dict[str, RacineP], chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["racine", "sigha_1", "sigha_2", "sorte", "paires", "endroits", "exemples"])
        for R in sorted(rs.values(), key=lambda R: (-len(R.endroits), R.racine)):
            for f in R.faces:
                w.writerow([R.racine, f.a, f.b, SORTES[f.sorte], len(f.paires), len(f.endroits),
                            " ".join(f"{a}/{b}" for a, b in f.exemples)])


def calculer(inv, sorties=SORTIES) -> dict:
    from . import pages_racines_paires as PRP
    csv.field_size_limit(10 ** 9)
    with open(sorties / "tables" / "description_souple.csv", encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    rs, n = lire(lignes, IN.textes(inv))
    controler(rs, inv)
    s = resume(rs, n, inv)
    ecrire_table(rs, sorties / "tables" / "racines_paires.csv")
    (sorties / "tables" / "racines_paires.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (sorties / "racines_paires.html").write_text(PRP.page_racines_paires(rs, s), encoding="utf-8")
    return s


def main() -> None:
    from . import corpus as C
    sys.stdout.reconfigure(encoding="utf-8")
    units = C.load()
    inv = IN.construire(units)
    IN.controler(inv, units)
    s = calculer(inv)
    print({k: v for k, v in s.items() if not isinstance(v, list)})


if __name__ == "__main__":
    main()

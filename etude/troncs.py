"""M-143 : le tronc à deux étages (décision de l'auteur, M-142 (2), solution C).

- **étage du haut, le tronc** : ce que les deux textes d'une paire ont en commun, chaque mot à racine écrit par sa racine, `[عذب] [ألم]` ; un mot
  sans racine reste tel quel ;
- **étage du bas, les branches** : la suite telle qu'elle est écrite dans chaque texte (`عَذَاب أَلِيم`, `عَذَابا أَلِيما`).

Lit `tables/seconde_lecture_<d>.csv` (colonnes `tronc`, `ecrit_a`, `ecrit_b`) et l'inventaire. Autour d'un tronc d'un seul tenant : tous les textes du
Coran qui le portent (M-139 : un texte peut être dans plusieurs arbres) ; en plusieurs morceaux : les textes de ses paires. Les parties communes
d'aujourd'hui (mots écrits pareil) ne changent pas. Description seulement.

`python -m etude.troncs` : `tables/troncs_<d>.csv`, `tables/troncs.json`, page `troncs.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import dehors as D
from .chemins import SORTIES
from .contenus import SEP

DECOUPAGES = ("souple", "aya")
WAW = "و"


@dataclass
class Tronc:
    cle: str
    paires: int = 0
    sans_partie: int = 0                                # ses paires qui n'avaient pas de partie commune écrite pareil
    croisees: int = 0
    des_paires: set = field(default_factory=set)        # les textes de ses paires
    textes: dict = field(default_factory=dict)          # texte -> la suite telle qu'il l'écrit

    @property
    def mots(self) -> list[str]:
        return self.cle.replace(SEP, " ").split()

    @property
    def racines(self) -> int:
        return sum(m.startswith("[") for m in self.mots)

    @property
    def continu(self) -> bool:
        return SEP not in self.cle

    @property
    def branches(self) -> list[tuple[str, list[str]]]:
        """[(la suite écrite, ses textes)], la plus fréquente d'abord."""
        g = collections.defaultdict(list)
        for t, e in self.textes.items():
            g[e].append(t)
        return sorted(g.items(), key=lambda x: (-len(x[1]), x[0]))


def suite(mots: list) -> tuple[str, ...]:
    return tuple(f"[{m.racine}]" if m.racine else m.forme for m in mots)


def arbres(lignes: list[dict], L: dict) -> dict[str, Tronc]:
    """`lignes` : les paires de la seconde lecture ; `L` : {texte : D.Texte}."""
    out: dict[str, Tronc] = {}
    for x in lignes:
        if not x["tronc"]:
            continue
        t = out.setdefault(x["tronc"], Tronc(x["tronc"]))
        t.paires += 1
        t.sans_partie += not x["partie_1"]
        t.croisees += x["forme_2"] == "croisée"
        for k in "ab":
            t.des_paires.add(x[f"texte_{k}"])
            t.textes.setdefault(x[f"texte_{k}"], x[f"ecrit_{k}"])
    continus = {tuple(t.mots): t for t in out.values() if t.continu}
    longueurs = sorted({len(c) for c in continus})
    for cle, t in L.items():
        s = suite(t.tous)
        for i in range(len(s)):
            for n in longueurs:
                if i + n > len(s):
                    break
                a = continus.get(s[i:i + n])
                if a is not None:
                    a.textes.setdefault(cle, " ".join(m.forme for m in t.tous[i:i + n]))
    return out


def montre(t: Tronc) -> bool:
    """Un arbre à montrer : au moins deux mots, dont un à racine, et au moins trois textes. Les autres sont dans la table.
    La واو seule ne fait pas le second mot (M-135)."""
    return sum(m != WAW for m in t.mots) >= 2 and t.racines >= 1 and len(t.textes) >= 3


def resume(lignes: list[dict], A: dict[str, Tronc]) -> dict:
    v = [t for t in A.values() if montre(t)]
    return {"paires": len(lignes), "avec_tronc": sum(bool(x["tronc"]) for x in lignes), "avec_partie": sum(bool(x["partie_1"]) for x in lignes),
            "troncs": len(A), "continus": sum(t.continu for t in A.values()), "un_mot": sum(len(t.mots) == 1 for t in A.values()),
            "sans_racine": sum(not t.racines for t in A.values()), "deux_textes": sum(len(t.textes) == 2 for t in A.values()),
            "montres": len(v), "montres_plusieurs_branches": sum(len(t.branches) > 1 for t in v),
            "textes_montres": len({x for t in v for x in t.textes})}


def lire(d: str) -> tuple[list[dict], dict]:
    from . import epars_problemes as EP
    from . import inventaire as IN
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"seconde_lecture_{d}.csv", encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    return lignes, {t.cle: t for t in D.textes(IN.lire(), d, EP.Contexte.lire()).values()}


def ecrire_table(A: dict[str, Tronc], L: dict, d: str) -> None:
    with open(SORTIES / "tables" / f"troncs_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["tronc", "mots", "racines", "continu", "textes", "textes_des_paires", "paires", "paires_sans_partie_commune", "paires_croisees", "branches", "refs"])
        for t in sorted(A.values(), key=lambda t: (-len(t.textes), t.cle)):
            w.writerow([t.cle, len(t.mots), t.racines, t.continu, len(t.textes), len(t.des_paires), t.paires, t.sans_partie, t.croisees,
                        " | ".join(f"{e} ({len(v)})" for e, v in t.branches), " ".join(L[x].refs[0] for x in t.textes)])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from . import pages_troncs as PT
    res, garde = {}, None
    for d in DECOUPAGES:
        lignes, L = lire(d)
        A = arbres(lignes, L)
        ecrire_table(A, L, d)
        res[d] = resume(lignes, A)
        garde = garde or (A, L)
    (SORTIES / "tables" / "troncs.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "troncs.html").write_text(PT.page_troncs(*garde, res), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()

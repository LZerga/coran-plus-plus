"""Lot 5 : le catalogue, les changements liés, les invariants (JOURNAL M-28).

Rien n'est recalculé : le lot 5 réunit les résultats des lots 3 et 4 (`regles.Etage3`).
- **Catalogue** : une fiche par cadre qui porte au moins un lien confirmé ou au-dessus du hasard ;
- **changements liés** : liens forts entre deux cases ; **indépendants** : deux cases testées, non distinctes du
  hasard, avec au moins `LIGNES_PUISSANCE` lignes dans chaque moitié ; sinon « on ne sait pas » ;
- **invariants** : une case qui porte toujours le même remplissage sur au moins `lignes_min` lignes.
Aucune interprétation (règle 5).
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

from . import regles as RG

FORTS = ("confirmé", "au-dessus du hasard")
NETS = ("toujours", "le plus souvent")          # M-40 : lecture par تكرارات
LIGNES_PUISSANCE = 16


@dataclass
class Fiche:
    cadre: str
    lot: str                       # "3" ou "4"
    source: str                    # "variation" ou "à vérifier"
    lignes: int
    points_de_choix: list[RG.Case]
    liens: list[RG.Regle]          # liens forts
    coins: list[RG.Regle]          # coins manquants forts
    invariants: list[RG.Case] = field(default_factory=list)

    @property
    def confirmes(self) -> int:
        return sum(g.statut == "confirmé" for g in self.liens)

    @property
    def toujours(self) -> int:
        return sum(g.statut == "toujours" for g in self.liens)


@dataclass
class Catalogue:
    fiches: list[Fiche]
    lies: list[tuple[str, RG.Regle]]
    independants: list[tuple[str, RG.Regle]]
    inconnus: int
    invariants: list[tuple[str, RG.Case]]


def _statut(g: RG.Regle) -> str:
    return g.statut if g.source == "variation" else g.statut_avec


def net(g: RG.Regle, pr: dict) -> bool:
    """M-40 : un lien « toujours » ou « le plus souvent », suivi par assez de lignes dans assez de sourates."""
    return (g.statut in NETS and len(g.suivent) >= pr["catalogue_suivent_min"]
            and g.sourates >= pr["catalogue_sourates_min"])


def construire(lots: dict[str, RG.Etage3], params: dict) -> Catalogue:
    pr = params["regles"]
    if pr.get("mode", "test") == "tikrar":
        return _construire_tikrar(lots, params)
    nmin = params["regles"]["lignes_min"]
    fiches, lies, indep, inconnus, invariants = [], [], [], 0, []
    for lot, t in lots.items():
        cases = collections.defaultdict(list)
        for c in t.cases:
            cases[c.cadre].append(c)
        regles = collections.defaultdict(list)
        for g in t.regles:
            regles[g.cadre].append(g)
        for cadre, gs in regles.items():
            for g in gs:
                if g.y in RG.CONTEXTES:
                    continue
                st = _statut(g)
                if st in FORTS:
                    lies.append((lot, g))
                elif st == "observé" and g.n_a >= LIGNES_PUISSANCE and g.n_b >= LIGNES_PUISSANCE:
                    indep.append((lot, g))
                else:
                    inconnus += 1
        for cadre, cs in cases.items():
            n = cs[0].n_lignes if cs else 0
            inv = [c for c in cs if not c.point_de_choix and c.n_lignes >= nmin]
            invariants += [(lot, c) for c in inv]
            gs = regles.get(cadre, [])
            forts = [g for g in gs if _statut(g) in FORTS]
            if not forts:
                continue
            coins = [g for g in gs if g.statut_raref in FORTS]
            fiches.append(Fiche(cadre, lot, gs[0].source, n, [c for c in cs if c.point_de_choix], forts, coins, inv))
    fiches.sort(key=lambda f: (f.source != "variation", -f.confirmes, -f.lignes, f.cadre))
    return Catalogue(fiches, lies, indep, inconnus, invariants)


def _construire_tikrar(lots: dict[str, RG.Etage3], params: dict) -> Catalogue:
    """M-40 : fiches = cadres qui portent au moins un lien net ; « sans lien net » = liens « parfois » d'au moins
    `LIGNES_PUISSANCE` lignes ; le reste n'a pas assez de cas ou n'est pas assez répandu."""
    pr = params["regles"]
    nmin = pr["lignes_min"]
    fiches, lies, indep, inconnus, invariants = [], [], [], 0, []
    for lot, t in lots.items():
        cases = collections.defaultdict(list)
        for c in t.cases:
            cases[c.cadre].append(c)
        regles = collections.defaultdict(list)
        for g in t.regles:
            regles[g.cadre].append(g)
        for cadre, gs in regles.items():
            for g in gs:
                if g.y in RG.CONTEXTES:
                    continue
                if net(g, pr):
                    lies.append((lot, g))
                elif g.statut == "parfois" and g.n_a >= LIGNES_PUISSANCE:
                    indep.append((lot, g))
                else:
                    inconnus += 1
        for cadre, cs in cases.items():
            n = cs[0].n_lignes if cs else 0
            inv = [c for c in cs if not c.point_de_choix and c.n_lignes >= nmin]
            invariants += [(lot, c) for c in inv]
            gs = regles.get(cadre, [])
            forts = sorted([g for g in gs if net(g, pr)], key=lambda g: (g.statut != "toujours", -len(g.suivent)))
            if not forts:
                continue
            fiches.append(Fiche(cadre, lot, gs[0].source, n, [c for c in cs if c.point_de_choix], forts, [], inv))
    fiches.sort(key=lambda f: (f.source != "variation", -f.toujours, -f.lignes, f.cadre))
    return Catalogue(fiches, lies, indep, inconnus, invariants)


def resume(cat: Catalogue) -> dict:
    var = [f for f in cat.fiches if f.source == "variation"]
    return {"fiches": len(var), "fiches_a_verifier": len(cat.fiches) - len(var),
            "fiches_par_lot": dict(collections.Counter(f.lot for f in var)),
            "fiches_avec_confirme": sum(f.confirmes > 0 for f in var),
            "fiches_avec_toujours": sum(f.toujours > 0 for f in var),
            "liens_toujours": sum(f.toujours for f in var),
            "liens_marque_hasard": sum(1 for f in var for g in f.liens if g.marque_hasard),
            "liens_forts": sum(len(f.liens) for f in var),
            "liens_marques": sum(1 for f in var for g in f.liens if g.construction or g.grammaire),
            "changements_lies": len(cat.lies), "changements_independants": len(cat.independants),
            "changements_inconnus": cat.inconnus, "invariants": len(cat.invariants)}


def table(cat: Catalogue) -> "pd.DataFrame":
    import pandas as pd
    rows = []
    for f in cat.fiches:
        for g in f.liens:
            rows.append({"cadre": f.cadre, "lot": f.lot, "source": f.source, "lignes": f.lignes, "case_x": g.x,
                         "case_y": g.y, "quand_x": g.combinaison[0], "y": g.combinaison[1], "statut": _statut(g),
                         "lignes_quand_x": g.quand_x, "suivent": len(g.suivent), "exceptions": len(g.exceptions),
                         "part": None if g.part is None else round(g.part, 3),
                         "part_dans_le_cadre": None if g.part_cadre is None else round(g.part_cadre, 3),
                         "sourates": g.sourates, "coins_manquants": g.coins_manquants,
                         "au_dela_du_hasard": g.marque_hasard,
                         "par_construction": g.construction, "la_grammaire_decide": g.grammaire,
                         "refs_suivent": " ".join(g.suivent), "refs_exceptions": " ".join(g.exceptions)})
    return pd.DataFrame(rows)

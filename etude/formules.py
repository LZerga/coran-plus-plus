"""Les formules (JOURNAL M-43, M-48).

Un seul sens : une **formule** est une suite fixe de mots identiques qui revient.
- un جزء fermé (M-34) d'au moins `mots_min` mots (3) : présent dans au moins 2 textes, pas toujours prolongé de la
  même façon ;
- un texte répété (même segment à plusieurs endroits) d'au moins `mots_min` mots, même s'il n'est jamais pris dans un
  texte plus long ;
- **formule courte** (marquée) : les mêmes, de 2 mots, dont au moins un mot non surveillé (M-16) ou un **mot plein** (M-135 : un mot à
  racine ou un nom propre, même très fréquent : فِى ٱلْأَرْض, ٱلَّذِين ءَامَنُوا ; la واو seule ne fait pas le second mot).
Pour chaque occurrence : la place dans le segment (tout le segment, début, fin, milieu) et la fin de verset. La formule
est **entière** dans un texte qu'elle remplit tout entier, **partagée** dans les autres. Description seulement.

    ../.venv/Scripts/python.exe -m etude.formules        # calcule seul (segments souples) et écrit table et page
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

PLACES = ("tout le segment", "début", "fin", "milieu")
DEBUT, FIN = "⟨début⟩", "⟨fin⟩"


@dataclass
class Formule:
    mots: tuple[str, ...]
    courte: bool
    occ: list[tuple[int, int]]                                  # (texte, place du premier mot)
    occurrences: int = 0                                        # segments du Coran qui la portent
    sourates: list[int] = field(default_factory=list)
    places: collections.Counter = field(default_factory=collections.Counter)      # par occurrence (segment)
    fin_verset: int = 0                                         # occurrences qui finissent un verset
    avant: collections.Counter = field(default_factory=collections.Counter)       # mot qui précède (par occurrence)
    apres: collections.Counter = field(default_factory=collections.Counter)
    plus_longues: list[tuple[str, int]] = field(default_factory=list)            # (formule, occurrences)
    plus_courtes: list[tuple[str, int]] = field(default_factory=list)
    refs: list[str] = field(default_factory=list)

    @property
    def texte(self) -> str:
        return " ".join(self.mots)

    @property
    def textes(self) -> int:
        return len({k for k, _ in self.occ})

    @property
    def entiere(self) -> int:
        return self.places["tout le segment"]

    @property
    def partagee(self) -> int:
        return self.occurrences - self.entiere


def _positions(g: tuple[str, ...], f: list[str]) -> list[int]:
    n = len(g)
    return [i for i in range(len(f) - n + 1) if tuple(f[i:i + n]) == g]


def place(i: int, n: int, L: int) -> str:
    if n == L:
        return "tout le segment"
    if i == 0:
        return "début"
    return "fin" if i + n == L else "milieu"


def waw_detachee(units) -> set[str]:
    """Les formes de la واو mise à part (D-02), prises dans les données (cases `part == 1`)."""
    return set(units.loc[units["part"] == 1, "form"])


def mots_pleins(r) -> set[str]:
    """M-135 : les formes à racine, ou nom propre dans l'annotation (la même définition que les mots épars, M-125)."""
    from . import huruf as HU
    pos = HU.contexte()[0]
    return {e.form for t in r.textes for e in t.seg.els if e.root or pos.get(e.ref) == "PN"}


def formules(r, aj: dict, Q: set[str], occ_textes: dict[int, list[tuple[str, bool]]] | None = None,
             mots_min: int = 3, couper_fin: set[str] | None = None, pleins: set[str] | None = None) -> list[Formule]:
    """`aj` : les أجزاء fermés (ajza.ajza) ; `Q` : mots surveillés ; `occ_textes` : pour chaque texte, (verset, fin de
    verset ?) de chaque occurrence (regles.occurrences) ; à défaut, la première occurrence vaut pour toutes.
    `couper_fin` (M-48, décision du 2026-11-30) : un mot de cet ensemble (la واو mise à part) en dernière position sort
    de la formule ; il reste visible dans « après ». `pleins` (M-135) : voir `mots_pleins`."""
    F = [t.forms for t in r.textes]

    def occs(k: int) -> list[tuple[str, bool]]:
        if occ_textes and occ_textes.get(k):
            return occ_textes[k]
        t = r.textes[k]
        return [(ref, bool(t.seg.aya_end)) for ref in t.refs]

    def garder(g) -> bool | None:                       # None : pas une formule ; sinon « courte » ?
        if len(g) >= mots_min:
            return False
        if len(g) == mots_min - 1 and (any(w not in Q for w in g) or (
                any(w in (pleins or ()) for w in g) and not any(w in (couper_fin or ()) for w in g))):
            return True
        return None

    def couper(g):
        while couper_fin and g and g[-1] in couper_fin:
            g = g[:-1]
        return g

    cand = {}
    for g, t in aj.items():
        g = couper(g)
        if garder(g) is not None:
            cand[g] = sorted(set(cand.get(g, [])) | set(t))
    for k, t in enumerate(r.textes):                    # les répétitions jamais prises dans un texte plus long
        g = couper(tuple(t.forms))
        if t.n_occ > 1 and g not in cand and garder(g) is not None:
            cand[g] = [k]
    out = {}
    for g, ks in cand.items():
        fo = Formule(g, garder(g), [])
        sour = set()
        for k in ks:
            L = len(F[k])
            for i in _positions(g, F[k]):
                fo.occ.append((k, i))
                o = occs(k)
                pl = place(i, len(g), L)
                fo.occurrences += len(o)
                fo.places[pl] += len(o)
                if i + len(g) == L:
                    fo.fin_verset += sum(fin for _, fin in o)
                fo.avant[F[k][i - 1] if i > 0 else DEBUT] += len(o)
                fo.apres[F[k][i + len(g)] if i + len(g) < L else FIN] += len(o)
                fo.refs.extend(ref for ref, _ in o)
                sour |= set(r.textes[k].suras)
        fo.sourates = sorted(sour)
        fo.refs = sorted(set(fo.refs), key=lambda x: tuple(int(p) for p in x.split(":")))
        out[g] = fo
    longues = collections.defaultdict(set)              # le dégradé
    for g in out:
        for a in range(len(g)):
            for b in range(a + 2, len(g) + 1):
                h = g[a:b]
                if h != g and h in out:
                    longues[h].add(g)
    for h, gs in longues.items():
        out[h].plus_longues = sorted(((" ".join(g), out[g].occurrences) for g in gs), key=lambda x: (-x[1], x[0]))
        for g in gs:
            out[g].plus_courtes.append((" ".join(h), out[h].occurrences))
    for fo in out.values():
        fo.plus_courtes.sort(key=lambda x: (-len(x[0].split()), -x[1], x[0]))
    return sorted(out.values(), key=lambda f: (-f.occurrences, -len(f.mots), f.texte))


def tranche_mots(f: Formule) -> str:
    n = len(f.mots)
    return "2 (courte)" if f.courte else "3" if n == 3 else "4" if n == 4 else "5–6" if n <= 6 else "7–10" if n <= 10 else "11 +"


TRANCHES_MOTS = ("2 (courte)", "3", "4", "5–6", "7–10", "11 +")
TRANCHES_SOURATES = ("1", "2", "3–5", "6–10", "11–20", "21 +")


def tranche_sourates(n: int) -> str:
    return "1" if n == 1 else "2" if n == 2 else "3–5" if n <= 5 else "6–10" if n <= 10 else "11–20" if n <= 20 else "21 +"


def resume(fs: list[Formule]) -> dict:
    longues = [f for f in fs if not f.courte]
    pl = collections.Counter()
    for f in longues:
        pl.update(f.places)
    occ = sum(f.occurrences for f in longues)
    return {"formules": len(longues), "courtes": sum(f.courte for f in fs),
            "dans_2_sourates_ou_plus": sum(len(f.sourates) >= 2 for f in longues),
            "seulement_entieres": sum(f.partagee == 0 for f in longues),
            "seulement_partagees": sum(f.entiere == 0 for f in longues),
            "par_mots": {t: sum(tranche_mots(f) == t for f in fs) for t in TRANCHES_MOTS},
            "par_sourates": {t: sum(tranche_sourates(len(f.sourates)) == t for f in longues) for t in TRANCHES_SOURATES},
            "places": {p: pl[p] for p in PLACES}, "occurrences": occ,
            "fin_verset": sum(f.fin_verset for f in longues)}


def harris(c: collections.Counter) -> int:
    return len(c)


def table(fs: list[Formule]) -> "pd.DataFrame":
    import pandas as pd
    top = lambda c, n=8: " | ".join(f"{w} ({v})" for w, v in c.most_common(n))  # noqa: E731
    return pd.DataFrame([{
        "formule": f.texte, "mots": len(f.mots), "courte": f.courte, "occurrences": f.occurrences, "textes": f.textes,
        "sourates": len(f.sourates), "entiere": f.entiere, "partagee": f.partagee,
        **{"place_" + p.replace(" ", "_"): f.places[p] for p in PLACES}, "fin_de_verset": f.fin_verset,
        "sortes_avant": harris(f.avant), "sortes_apres": harris(f.apres), "avant": top(f.avant), "apres": top(f.apres),
        "plus_longues": " | ".join(f"{g} ({n})" for g, n in f.plus_longues[:10]),
        "plus_courtes": " | ".join(f"{g} ({n})" for g, n in f.plus_courtes[:10]),
        "refs": " ".join(f.refs[:60])} for f in fs])


def main() -> None:
    import sys
    from pathlib import Path

    import yaml

    from . import ajza as AJ, corpus as C, portes as PO, recensement as R, regles as RG
    from .chemins import SORTIES
    from .pages_formules import page_formules
    sys.stdout.reconfigure(encoding="utf-8")
    params = yaml.safe_load((Path(__file__).resolve().parent.parent / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    r = R.recenser(units, "souple", params)
    Q = PO.surveilles(r.textes, params)
    pf = params.get("formules", {})
    fs = formules(r, AJ.ajza([t.forms for t in r.textes]), Q, RG.occurrences(units, r), pf.get("mots_min", 3),
                  waw_detachee(units) if pf.get("couper_waw_finale") else None, mots_pleins(r) if pf.get("courte_mot_plein") else None)
    table(fs).to_csv(SORTIES / "tables" / "formules_souple.csv", index=False, encoding="utf-8-sig")
    (SORTIES / "formules_souple.html").write_text(page_formules(fs, "souple"), encoding="utf-8")
    import json
    print(json.dumps(resume(fs), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

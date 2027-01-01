"""M-89 : la répétition, quatrième question de la typologie (M-75 (1)) ; variante (c) lue par paire (M-72, M-79).

`python -m etude.repetition` : ajoute (ou remplace) les colonnes `repetition`, `repetition_a`, `repetition_b`,
`repetition_legende` de `tables/typologie_*.csv` ; les autres colonnes ne changent pas. En segments, le résultat est
d'abord comparé à `variables_paires_souple.csv` (colonne `classe_c`) : s'il diffère, arrêt."""

from __future__ import annotations

import csv
import sys
import time

from . import variables as V
from .chemins import ETUDE_DIR, SORTIES
from .portes import JUGEE
from .terminaisons import squelette

SANS = "sans répétition"
RELATIONS = (V.RELATIONS[0], V.RELATIONS[1], V.RELATIONS[2], V.RELATIONS[3])
ORDRE = (SANS,) + RELATIONS
COLONNES = ("repetition", "repetition_a", "repetition_b", "repetition_legende")


def classe(e: V.Ecriture) -> str:
    return SANS if e.classe == "sans unité" else e.classe


def lire(r, rows: list[dict]) -> list[dict]:
    T = r.textes
    txt = [([e.form for e in t.seg.els], [e.root is not None for e in t.seg.els]) for t in T]
    idx = {" ".join(f): k for k, (f, _) in enumerate(txt)}
    out = []
    for x in rows:
        e = V.ecrire_paire(*txt[idx[x["texte_a"]]], *txt[idx[x["texte_b"]]], "c")
        out.append({"repetition": classe(e), "repetition_a": e.a, "repetition_b": e.b,
                    "repetition_legende": e.legende})
    return out


def coupes(units) -> set[str]:
    """M-152 : les mots dont la base est maintenant la préposition (لَهم, بِه) : l'essai M-79 les lisait autrement."""
    return set(units.loc[units["has_pron"] & units["base"].map(squelette).isin(("ل", "ب")), "form"])


def verifier(rows: list[dict], lignes: list[dict], coupes: set[str] = frozenset()) -> int:
    """Les écarts avec l'essai M-79 (segments) ; sans la table de l'essai (aux archives), rien n'est comparé."""
    if not (SORTIES / "tables" / "variables_paires_souple.csv").exists():
        print("table de l'essai M-79 absente : la répétition n'est pas comparée à l'essai")
        return 0
    with open(SORTIES / "tables" / "variables_paires_souple.csv", encoding="utf-8-sig", newline="") as f:
        ref = {(y["texte_a"], y["texte_b"]): y for y in csv.DictReader(f)}
    nouvelles = set()                    # M-109 : les paires que seule la porte relue fait entrer : l'essai ne les a pas vues
    fiches = SORTIES / "tables" / "fiches_souple.csv"
    if fiches.exists():
        with open(fiches, encoding="utf-8-sig", newline="") as f:
            nouvelles = {(y["texte_a"], y["texte_b"]) for y in csv.DictReader(f) 
                         if y.get("lecture") or y.get("court") == "True"        # M-117 : la porte « une zone » élargie
                         or y.get("commune") == "True"                          # M-126 : la base commune
                         or y.get("porte") == JUGEE}                            # M-138 : les paires que l'auteur a fait entrer
    ecarts = 0
    for x, y in zip(rows, lignes):
        if (x["texte_a"], x["texte_b"]) in nouvelles:
            continue
        z = ref.get((x["texte_a"], x["texte_b"]))
        if z is None:                    # l'essai ne garde que les paires qui ont une unité dans une variante
            par_la_coupe = all(coupes & set(x[c].split()) for c in ("texte_a", "texte_b"))      # M-152 : entrée par la coupe de لَهم, inconnue de l'essai
            ecarts += y["repetition"] != SANS and not par_la_coupe
            continue
        c = SANS if z["classe_c"] == "sans unité" else z["classe_c"]
        ecarts += c != y["repetition"] or z["ecriture_a_c"] != y["repetition_a"] or z["ecriture_b_c"] != y["repetition_b"]
    return ecarts


def ecrire_colonnes(chemin, lignes: list[dict], colonnes: tuple = COLONNES) -> None:
    csv.field_size_limit(10 ** 9)
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        champs, rows = list(rd.fieldnames), list(rd)
    assert len(rows) == len(lignes)
    champs += [c for c in colonnes if c not in champs]
    for x, y in zip(rows, lignes):
        x.update(y)
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    import collections

    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    csv.field_size_limit(10 ** 9)
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        p = SORTIES / "tables" / f"typologie_{d}.csv"
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        lignes = lire(r, rows)
        if d == "souple":
            e = verifier(rows, lignes, coupes(units))
            if e:
                raise SystemExit(f"arrêt : {e} paires diffèrent de l'essai M-79")
        ecrire_colonnes(p, lignes)
        print(d, dict(collections.Counter(y["repetition"] for y in lignes)), flush=True)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

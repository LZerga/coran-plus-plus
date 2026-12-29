"""M-140 : un texte tout entier dans l'autre, cinquième question de la typologie (demande de l'auteur).

Tous les mots du texte court se suivent dans le long, dans le même ordre : les mêmes mots, ou les mêmes à la base près (بِحُور / حُور). La واو seule
ne compte pas ; la base est celle du registre (`dehors.textes`). La colonne `inclusion` des fiches ne voyait que les mots identiques.

`python -m etude.entiers` : ajoute (ou remplace) la colonne `entier` de `tables/typologie_*.csv` ; les autres ne changent pas."""

from __future__ import annotations

import collections
import csv
import sys

from . import dehors as D
from . import epars_problemes as EP
from . import inventaire as IN
from . import repetition as RP
from .chemins import SORTIES

NON, MOTS, BASES, MEME = "non", "tout entier, les mêmes mots", "tout entier, à la base près", "le même texte, à la base près"
ORDRE = (NON, MOTS, BASES, MEME)


def lire(a: D.Texte, b: D.Texte) -> str:
    c, g = (a, b) if len(a.base) <= len(b.base) else (b, a)
    n = len(c.base)
    if not n:
        return NON
    ici = [i for i in range(len(g.base) - n + 1) if g.base[i:i + n] == c.base]
    if not ici:
        return NON
    if n == len(g.base):
        return MEME
    forme = [m.forme for m in c.mots]
    return MOTS if any([m.forme for m in g.mots[i:i + n]] == forme for i in ici) else BASES


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    csv.field_size_limit(10 ** 9)
    inv, cx = IN.lire(SORTIES), EP.Contexte.lire()
    for d in ("souple", "aya"):
        T, p = D.textes(inv, d, cx), SORTIES / "tables" / f"typologie_{d}.csv"
        with open(p, encoding="utf-8-sig", newline="") as f:
            lignes = [{"entier": lire(T[x["texte_a"]], T[x["texte_b"]])} for x in csv.DictReader(f)]
        RP.ecrire_colonnes(p, lignes, ("entier",))
        print(d, dict(collections.Counter(y["entier"] for y in lignes)), flush=True)


if __name__ == "__main__":
    main()

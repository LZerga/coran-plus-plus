"""L'inventaire des mots du Coran (M-121) : une ligne par mot, lue par tous les moteurs des racines et des حروف, pour que
leurs comptes concordent. Aucune paire ici.

Un mot : la forme écrite (صيغة), la واو de conjonction mise à part (D-02). Sa sorte : `racine` ; `harf` (`huruf.est_harf`) ;
`autre` (sans racine, et pas un حرف). Le mot avant et le mot après sont pris dans le segment souple ; au bord, rien.
La basmala écrite avant les sourates est laissée de côté, comme partout."""

from __future__ import annotations

import pandas as pd

from . import huruf as HU
from . import pairs as P

COLONNES = ["ref", "sourate", "forme", "base", "racine", "sorte", "segment", "place", "longueur", "avant", "apres",
            "racine_avant", "racine_apres"]


def construire(units) -> pd.DataFrame:
    u = units[~units["basmala"]]
    lignes = []
    for sid, g in u.groupby("seg_souple", sort=True):
        els = P.els_from(g)
        h = HU.drapeaux(els)
        n = len(els)
        rac = [e.root if e.kind == "root" and e.root else "" for e in els]
        for i, e in enumerate(els):
            lignes.append((e.ref, int(e.ref.split(":")[0]), e.form, e.base, rac[i],
                           "racine" if rac[i] else "harf" if h[i] else "autre", int(sid), i, n,
                           els[i - 1].form if i else "", els[i + 1].form if i + 1 < n else "",
                           next((r for r in reversed(rac[:i]) if r), ""), next((r for r in rac[i + 1:] if r), "")))
    return pd.DataFrame(lignes, columns=COLONNES)


def controler(inv: pd.DataFrame, units) -> None:
    """Bloquant : tous les mots du corpus, une fois chacun ; autant de mots à racine que dans l'annotation."""
    u = units[~units["basmala"]]
    if len(inv) != len(u) or set(inv["ref"]) != set(u["ref"]) or inv["ref"].duplicated().any():
        raise ValueError(f"inventaire : {len(inv)} mots pour {len(u)} dans le corpus")
    attendu = int(((u["kind"] == "root") & u["root"].notna()).sum())
    if int((inv["sorte"] == "racine").sum()) != attendu:
        raise ValueError("inventaire : le compte des mots à racine ne concorde pas")


def textes(inv: pd.DataFrame) -> dict[str, list[list[tuple[str, str, str]]]]:
    """Chaque texte de segment (ses formes) -> ses occurrences ; une occurrence : (référence, forme, racine) de chaque mot."""
    out: dict[str, list] = {}
    for _, g in inv.groupby("segment", sort=True):
        out.setdefault(" ".join(g["forme"]), []).append(list(zip(g["ref"], g["forme"], g["racine"])))
    return out


def lire(sorties=None) -> pd.DataFrame:
    """L'inventaire écrit par le calcul principal (`tables/inventaire_mots.csv`)."""
    from .chemins import SORTIES
    return pd.read_csv((sorties or SORTIES) / "tables" / "inventaire_mots.csv", encoding="utf-8-sig", keep_default_na=False)

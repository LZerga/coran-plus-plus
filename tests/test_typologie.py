"""Typologie des متشابهات (M-35). Tests fixés avant le calcul."""

from pathlib import Path

import pytest
import yaml

from etude import portes as PO
from etude import typologie as TY

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))


def test_natures():
    assert TY.natures_de(["O2-E3 : a → b", "O1 : Ø → c"]) == ["même racine", "ajout ou retrait"]
    assert TY.natures_de(["O3 + O2-E4 : a → b"]) == ["autre racine", "déplacement"]


@pytest.fixture(scope="module")
def classes():
    from etude import ajza as AJ, corpus as C, portes as PO, recensement as R
    r = R.recenser(C.load(), "souple", PARAMS)
    po = PO.ouvrir(r, PARAMS)
    cx = AJ.cadres_xy([t.forms for t in r.textes], po.surveilles, trou_min=1, trou_max=3)
    return r, po, TY.classer(r, po.fiches, cx, PARAMS)


def test_un_type_par_paire(classes):
    r, po, cl = classes
    assert len(cl) == len(po.fiches) and all(c.type in TY.TYPES for c in cl)
    s = PARAMS["vues"]["variation_degre_min"]
    for f, c in zip(po.fiches, cl):
        assert (f.degre >= s or f.porte in PO.ECHELLE or f.court) == c.type.startswith("A")      # M-46 : l'échelle en A
        assert c.type != "B" or max(f.suites or [0]) >= 3
        assert (c.type == "C") == bool(c.cadre)
        assert c.type != "C" or (c.cadre in c.cadres and len(c.cadres) >= 1)      # M-36 : tous les cadres ancrés notés


def test_exemple_du_document(classes):
    """16:11 / 13:3 : un mot remplacé, de même racine (A1)."""
    r, po, cl = classes
    k = {ref: {i for i, t in enumerate(r.textes) if ref in t.refs and len(t.forms) == 6} for ref in ("16:11", "13:3")}
    c = [c for c in cl if {c.a, c.b} & k["16:11"] and {c.a, c.b} & k["13:3"]]
    assert any(x.type == "A1" and x.natures == ["même racine"] for x in c)


def test_m46_echelle_en_type_a():
    """M-46 : les paires des portes « bases », « racines », « courte » sont rangées en A, avec leur marque."""
    from etude import corpus as C, portes as PO, recensement as R, ajza as AJ
    from etude import typologie as T2
    r = R.recenser(C.load(), "souple", PARAMS)
    po = PO.ouvrir(r, PARAMS)
    fs = [f for f in po.fiches if f.porte in ("bases", "racines") or f.court]          # M-117 : `court`
    assert fs
    cl = T2.classer(r, fs, [], PARAMS)
    noms = {"bases": "par bases", "racines": "par racines", "2": "courte"}
    assert all(c.type.startswith("A") and noms[f.porte] in c.marques for c, f in zip(cl, fs))


def test_m56_ouverture_change():
    """M-56 : une seule zone (remplacement) qui touche le début des deux textes : A6 ; la fin : A2 ; le milieu : A1."""
    from types import SimpleNamespace as S
    f = lambda pa, pb: S(contenu=["O2-E4 : x → y"], zones=1, pos_a=pa, pos_b=pb)  # noqa: E731
    assert TY.sous_type_a(f([0], [0]), 5, 5) == "A6"
    assert TY.sous_type_a(f([4], [4]), 5, 5) == "A2"
    assert TY.sous_type_a(f([0, 1, 2, 3, 4], [0, 1, 2, 3, 4]), 5, 5) == "A2"     # début et fin : reste A2
    assert TY.sous_type_a(f([2], [2]), 5, 5) == "A1"
    assert TY.sous_type_a(f([0], [2]), 5, 5) == "A1"                              # le début d'un seul texte
    assert "A6" in TY.TYPES and "A6" in TY.NOMS_TYPES


def test_m58_nouvelle_typologie(classes):
    """M-58 : chaque paire a une forme, une composition, ses trous ; l'ancien type reste à côté."""
    from etude import formes as FM
    r, po, cl = classes
    assert all(c.forme in FM.FORMES and c.composition in FM.COMPOSITIONS + ("—",) for c in cl)
    assert all((c.forme == "croisée") == (c.trous == "—") for c in cl)
    assert all(0 <= c.quantite <= 1 and set(c.natures_lues) <= set(FM.NATURES) for c in cl)
    assert all(c.forme == "début commun x ▢" for c in cl if c.type == "A2")        # la clôture change
    assert all(c.forme == "fin commune ▢ y" for c in cl if c.type == "A6")         # l'ouverture change
    t = TY.table(cl, r)
    assert {"type", "forme", "composition", "trous", "natures", "type_ancien"} <= set(t.columns)
    assert TY.resume(cl)["formes"] and sum(TY.resume(cl)["formes"].values()) == len(cl)

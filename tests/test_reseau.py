"""Lot 2 bis : le réseau de variations (M-08, M-10, M-18)."""

from pathlib import Path

import pytest
import yaml

from etude import corpus as C
from etude import groupes as G
from etude import portes as PO
from etude import recensement as R
from etude import reseau as RS
from etude import variations as V

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))
SANS_DEUX_ZONES = dict(PARAMS, porte=dict(PARAMS["porte"], porte2_deux_zones=False))   # critère non rempli (M-17)


@pytest.fixture(scope="module")
def tout():
    units = C.load()
    r = R.recenser(units, "souple", PARAMS)
    vv = PO.vue(PO.ouvrir(r, SANS_DEUX_ZONES).fiches, "variation", PARAMS)
    e = G.etage2(r, PARAMS, aretes=[(f.a, f.b) for f in vv])
    versets = [[x.form for x in s.els] for s in V.load_segments(units, "aya")]
    return r, vv, e, RS.construire(r, vv, e.groupes, versets)


def test_appliquer():
    A = ["a", "b", "c", "d"]
    remplace_b = ({1: "x"}, set(), {})
    retire_d = ({}, {3}, {})
    ajoute_apres_a = ({}, set(), {0: ["y"]})
    assert RS.appliquer(A, [remplace_b, retire_d]) == ["a", "x", "c"]
    assert RS.appliquer(A, [ajoute_apres_a, remplace_b]) == ["a", "y", "x", "c", "d"]
    assert RS.appliquer(A, [remplace_b, ({1: "z"}, set(), {})]) is None      # deux changements sur la même case


def test_fleches_viennent_des_paires_a_une_zone(tout):
    r, vv, e, rs = tout
    une = {frozenset((f.a, f.b)) for f in vv if f.zones == 1}
    assert all(frozenset((f.t, f.u)) in une for f in rs.fleches)


def test_carres(tout):
    r, vv, e, rs = tout
    textes = {tuple(t.forms) for t in r.textes}
    for c in rs.carres:
        assert c.x.t == c.y.t == c.t and c.x.axe != c.y.axe
        assert not RS._cases(c.x.iv) & RS._cases(c.y.iv)
        assert c.coin not in (r.textes[c.t].forms, r.textes[c.x.u].forms, r.textes[c.y.u].forms)
        assert c.trouve in ("segment", "verset", "")
        if c.trouve == "segment":
            assert tuple(c.coin) in textes
        assert c.groupe == next(gi for gi, g in enumerate(e.groupes, 1) if c.t in g)


def test_coin_manquant_jamais_ecrit(tout):
    """Un coin manquant n'est décrit que par ses deux changements et leurs références (règle de l'étude)."""
    r, vv, e, rs = tout
    t = RS.table_carres(r, rs)
    assert set(t["quatrieme_coin"]) <= {"segment", "verset", "absent"}
    phrases = {" ".join(c.coin) for c in rs.carres if not c.ferme}
    assert not phrases & set(t.astype(str).values.ravel())


def test_groupes_sur_la_vue_variation(tout):
    r, vv, e, rs = tout
    assert sorted(k for g in e.groupes for k in g) == sorted({k for f in vv for k in (f.a, f.b)})

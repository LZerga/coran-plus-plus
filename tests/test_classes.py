"""Étape 6 : classes de substitution (M-30 bis). Tests fixés avant le calcul."""

from pathlib import Path

import numpy as np
import pytest
import yaml

from etude import classes as CL

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))
PT = {**PARAMS, "regles": {**PARAMS["regles"], "mode": "test"}}      # avant M-40


def test_composantes():
    cs = [CL.Couple("a", "b", 2), CL.Couple("b", "c", 2), CL.Couple("x", "y", 2)]
    assert CL._composantes(cs) == [["a", "b", "c"], ["x", "y"]]


def test_permutation():
    rng = np.random.default_rng(1)
    autres = [("c", "e"), ("d", "f"), ("c", "g"), ("d", "h"), ("e", "g"), ("f", "h")] * 3 + [("c", "d")]
    evs = [(i, i + 1, "a", "b") for i in range(8)] + [(i, i + 1, w, v) for i, (w, v) in enumerate(autres)]
    p = CL.permutation(evs, [("a", "b"), ("c", "d")], 499, rng)
    assert p[("a", "b")] < 0.01 and p[("c", "d")] > 0.05


@pytest.fixture(scope="module")
def etape6():
    from etude import corpus as C, portes as PO, recensement as R, regles as RG
    r = R.recenser(C.load(), "souple", PARAMS)
    a, _ = RG.moities(PARAMS)
    vv = PO.vue(PO.ouvrir(r, PARAMS, a).fiches, "variation", PARAMS)
    return r, CL.etage6(r, vv, PT), vv


def test_chaque_remplacement_une_fois(etape6):
    r, t, _ = etape6
    conf = [c for c in t.couples if c.statut == "confirmé"]
    assert all(c.q_a is not None and c.q_a <= PARAMS["regles"]["fdr"] and c.s_b >= 1 for c in conf)
    assert {w for c in conf for w in (c.a, c.b)} == {w for cl in t.classes for w in cl}
    assert all(c.s_a == len(set(c.exemples)) or c.s_a > 4 for c in t.couples)     # une paire de textes = un compte


def test_tikrar(etape6):
    """M-40 : comptes sur toutes les remplacements ; « se remplacent » = au moins 2 paires de textes dans au moins 2
    sourates ; les classes sont faites de ces couples ; le hasard n'est qu'une marque."""
    from etude import corpus as C, portes as PO, recensement as R
    r = etape6[0]
    vv = PO.vue(PO.ouvrir(r, PARAMS).fiches, "variation", PARAMS)
    t = CL.etage6(r, vv, PARAMS)
    pr = PARAMS["regles"]
    assert t.mode == "tikrar" and t.couples
    assert sum(c.s_a for c in t.couples) == t.remplacements_a
    forts = [c for c in t.couples if c.statut == "se remplacent"]
    assert all(c.s_a >= pr["classes_paires_min"] and c.sourates >= pr["classes_sourates_min"] for c in forts)
    assert {w for c in forts for w in (c.a, c.b)} == {w for cl in t.classes for w in cl}
    assert all(0 < c.part_a <= 1 and 0 < c.part_b <= 1 for c in t.couples)
    assert all(not c.marque_hasard or c.q_a <= pr["fdr"] for c in t.couples)

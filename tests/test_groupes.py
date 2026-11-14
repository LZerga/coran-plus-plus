"""Lot 2 : groupes, noyaux, matrices, gabarits, cadres (M-03, M-08)."""

from pathlib import Path

import pytest
import yaml

from etude import corpus as C
from etude import groupes as G
from etude import recensement as R

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def souple():
    return R.recenser(C.load(), "souple", PARAMS)


@pytest.fixture(scope="module")
def e2(souple):
    return G.etage2(souple, PARAMS)


def test_chiffres(e2, souple):
    s = G.resume(e2, souple, PARAMS["groupes"]["ecart_max"])
    assert (s["groupes"], s["noyaux"], s["plus_grand_groupe"]) == (551, 598, 80)
    assert s["textes_groupes"] == len({x for p in souple.paires for x in (p.a, p.b)})


def test_noyaux_partagent_le_groupe(e2):
    """Les noyaux d'un groupe en forment une partition (M-03 : le groupe garde tous ses textes)."""
    for gi, g in enumerate(e2.groupes, 1):
        mem = [k for n in e2.noyaux if n.groupe == gi for k in n.membres]
        assert sorted(mem) == sorted(g)


def test_ordre_des_mots_garde(e2):
    for n in e2.noyaux:
        for m in (n.m_ab, n.m_a):
            if m is None:
                continue
            for i in range(len(m.lignes)):
                pos = [c.cells[i] for c in m.cols if i in c.cells and not c.deplacee]
                assert pos == sorted(pos)
                assert len({k for c in m.cols for r, k in c.cells.items() if r == i}) == len(m.formes[i])


def test_A_seul(e2, souple):
    for n in e2.noyaux:
        a = [k for k in n.membres if souple.textes[k].niveau == "A"]
        assert (n.m_a is None) == (len(a) < 2)
        if n.m_a:
            assert sorted(n.m_a.lignes) == sorted(a)


def test_exemple_inna_fi_dhalika(e2, souple):
    """L'exemple du 2026-11-13 : la case لَـَٔايَة / لَـَٔايَٰت est une alternance, et le cadre
    إِنّ فِى ذَٰلِك porte 25 textes distincts dans tout le Coran."""
    cad = next(c for c in e2.cadres if str(c.cadre) == "إِنّ فِى ذَٰلِك")
    assert len(cad.textes) == 25
    # 13:3 : إِنّ فِى ذَٰلِك لَـَٔايَٰت لِقَوْم يَتَفَكَّرُون (cherché par référence, jamais par littéral)
    n = next(n for n in e2.noyaux if any("13:3" in souple.textes[k].refs and
                                          souple.textes[k].forms[:3] == list(cad.cadre.formes) for k in n.membres))
    m = n.m_ab
    alt = [c for c, s in enumerate(m.sortes) if s == "alternance"]
    formes = {f for c in alt for f, _ in m.formes_col(c)}
    # la 4e case de 13:3 (لَـَٔايَٰت) et celle de 16:11 (لَـَٔايَة) sont dans la même alternance
    t = {ref: next(souple.textes[k] for k in n.membres if ref in souple.textes[k].refs) for ref in ("13:3", "16:11")}
    a, b = t["13:3"].forms[3], t["16:11"].forms[3]
    assert a != b and {a, b} <= formes


def test_contient():
    cad = G.Cadre(("a", "b", "c"), (0, 1))
    assert G.contient(list("xabzc"), cad)
    assert G.contient(list("abc"), cad)
    assert not G.contient(list("azbc"), cad)        # écart 1 entre a et b : interdit
    assert not G.contient(list("abzzc"), cad)       # écart 2 entre b et c : interdit
    assert not G.contient(list("acb"), cad)


def test_cadres_courts_au_lot_4(e2):
    assert all(len(c.formes) < PARAMS["groupes"]["cadre_min"] for c, _ in e2.cadres_courts)
    assert all(len(c.cadre.formes) >= PARAMS["groupes"]["cadre_min"] for c in e2.cadres)


def test_hors_paires_hors_groupe(e2):
    for c in e2.cadres:
        groupes = {n.groupe for n in e2.noyaux if n.nid in c.noyaux}
        dans = {k for g in groupes for k in e2.groupes[g - 1]}
        assert set(c.hors_paires) == set(c.textes) - dans

"""Lot 2 : groupes, noyaux, matrices, gabarits, cadres (M-03, M-08)."""

from pathlib import Path

import pytest
import yaml

from etude import corpus as C
from etude import groupes as G
from etude import portes as PO
from etude import recensement as R

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def souple():
    return R.recenser(C.load(), "souple", PARAMS)


@pytest.fixture(scope="module")
def vue_variation(souple):
    p = dict(PARAMS, porte=dict(PARAMS["porte"], porte2_deux_zones=False))    # critère non rempli (M-17)
    return PO.vue_familles(PO.ouvrir(souple, p).fiches, PARAMS)


@pytest.fixture(scope="module")
def e2(souple, vue_variation):
    """Lot 2 bis (M-18) : les groupes sur les paires de la vue « variation »."""
    return G.etage2(souple, PARAMS, aretes=[(f.a, f.b) for f in vue_variation])


def test_chiffres(e2, souple, vue_variation):
    """Lot 2 bis. (Lot 2, ancien recensement : 551 groupes, 598 noyaux, plus grand groupe 80 ; avant M-46 : 744, 920, 807 ; avant M-50 : 807, 984, 807 ; avant M-111 : 735, 1026, 1724.)"""
    s = G.resume(e2, souple, PARAMS["groupes"]["ecart_max"])
    assert (s["groupes"], s["noyaux"], s["plus_grand_groupe"]) == (800, 1067, 1400)     # M-152 (avant : 799, 1067, 1404) : la coupe de لَهم ; M-137 (avant : 793, 1055, 1399) : 181 paires courtes entrées ; M-134 (avant : 794, 1056, 1397) : لِلَّذِين lu comme ٱلَّذِين relie deux textes de plus ; M-111 (réponse C) : les paires qui passent la porte relue sans حروف construisent les familles
    assert s["textes_groupes"] == len({x for f in vue_variation for x in (f.a, f.b)})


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


def test_exemple_inna_fi_dhalika(souple):
    """L'exemple du 2026-11-13 au lot 2 bis (M-18). Les noyaux ne servent plus qu'à l'affichage, et celui de 13:3
    compte maintenant 22 textes : sa matrice range la 4e case parmi les cases libres. L'alternance se lit dans le
    réseau : 13:3 → 16:11 est une flèche qui ne change que la 4e case (cherché par référence, jamais par littéral)."""
    from etude import reseau as RS
    t = {ref: next(k for k, x in enumerate(souple.textes) if ref in x.refs and len(x.forms) == 6
                   and x.forms[0] == souple.textes[k].forms[0]) for ref in ("13:3", "16:11")}
    a, b = t["13:3"], t["16:11"]
    E = [x.seg.els for x in souple.textes]
    F = [x.forms for x in souple.textes]
    assert F[a][:3] == F[b][:3] and F[a][4:] == F[b][4:] and F[a][3] != F[b][3]
    f = RS.fleche(E, F, a, b)
    assert f is not None and (f.de, f.vers) == (F[a][3], F[b][3])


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

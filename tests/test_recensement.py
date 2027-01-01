"""Lot 1 : recensement selon les décisions M-01 à M-04."""

from pathlib import Path

import pytest
import yaml

from etude import corpus as C
from etude import recensement as R

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def units():
    return C.load()


@pytest.fixture(scope="module")
def souple(units):
    return R.recenser(units, "souple", PARAMS)


def test_niveaux():
    s = PARAMS["niveaux"]
    assert [R.niveau(n, s) for n in (2, 3, 4, 5, 9)] == ["C", "C", "B", "A", "A"]


def test_chiffres_souple(souple):
    res = R.resume(souple)
    assert res["paires"] == {"A": 1508, "B": 610}          # M-152 (avant : 1503, 609) : لَهم / لَكُم ont la même base, 7 paires entrent, 1 sort (2:107 / 9:74) ; M-148 : 9:55 / 9:85 face à face autrement (فَلَا / لَا), deux changements de plus comptés ; M-134 : 10:63 / 12:57 (ٱلَّذِين / لِلَّذِين ءَامَنُوا و كَانُوا يَتَّقُون)
    assert res["inclusions"] == {"A": 71, "B": 112}     # M-152 : 37:30 tout entier dans 14:22, 22:9 dans 2:114 ; M-134 : la même paire, 10:63 tout entier dans 12:57
    assert res["paires_c"] == 146
    assert (res["refrains"], res["formules"]) == (77, 422)


def test_niveau_du_plus_court(souple):
    for p in souple.paires + souple.paires_c:
        n = min(len(souple.textes[p.a].forms), len(souple.textes[p.b].forms))
        assert p.niveau == R.niveau(n, PARAMS["niveaux"])
    assert all(p.niveau in "AB" for p in souple.paires)
    assert all(p.niveau == "C" for p in souple.paires_c)


def test_une_fois_par_sourate(souple):
    for p in souple.paires:
        assert p.poids == len(souple.textes[p.a].suras) * len(souple.textes[p.b].suras)
    assert all(len(set(t.refs)) == len(t.refs) or t.n_occ > 1 for t in souple.textes)


def test_basmala_exclue(souple):
    assert not any(r.split(":")[1] == "0" for t in souple.textes for r in t.refs)


def _paires_entre(r, ref_a, ref_b):
    """Paires dont un texte apparaît en ref_a et l'autre en ref_b (sourate:verset)."""
    for p in r.paires:
        ra, rb = set(r.textes[p.a].refs), set(r.textes[p.b].refs)
        if (ref_a in ra and ref_b in rb) or (ref_a in rb and ref_b in ra):
            yield p


def test_cas_du_document(souple):
    """يبسط الرزق لمن يشاء من عباده ويقدر له : 29:62 et 34:39 sont reliés par une paire minimale.
    (34:36 n'en fait pas partie en découpage souple : son segment continue jusqu'à
    و لكن أكثر الناس لا يعلمون, il diffère donc de plus de deux opérations.)"""
    assert list(_paires_entre(souple, "29:62", "34:39"))


def test_exemple_aya_ayat(souple):
    """M-04 : لآية لقوم يتفكرون (16:11) / لآيات لقوم يتفكرون (13:3), une seule opération O2-E3."""
    found = list(_paires_entre(souple, "16:11", "13:3"))
    assert any([o.nom for o in p.ops] == ["O2-E3"] for p in found)


def test_verset(units):
    v = R.recenser(units, "aya", PARAMS)
    assert R.resume(v)["paires"] == {"A": 282, "B": 76}             # M-152 (avant : 278) ; M-134 : 10:63 / 12:57


def test_inclusions(souple):
    """M-07 : le plus court contenu en entier dans le long, niveaux A et B seulement."""
    incl = [p for p in souple.paires if p.admise == "inclusion"]
    for p in incl:
        la, lb = len(souple.textes[p.a].forms), len(souple.textes[p.b].forms)
        assert p.commun == min(la, lb) and p.commun < 0.6 * max(la, lb)
    assert all(p.admise == "part" for p in souple.paires_c)
    # 2:208 / 24:21 : ٱدْخُلُوا فِى ٱلسِّلْم كَافَّة و ajouté, admise par inclusion
    assert any(p.admise == "inclusion" for p in _paires_entre(souple, "2:208", "24:21"))
    # 5:106 / 66:6 : seuls les trois premiers mots en commun, toujours écartée
    assert not list(_paires_entre(souple, "5:106", "66:6"))


def test_sans_inclusions(units):
    p = dict(PARAMS, variation=dict(PARAMS["variation"], inclusions=False))
    assert R.resume(R.recenser(units, "souple", p))["paires"] == {"A": 1437, "B": 498}

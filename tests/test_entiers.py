"""M-140 : un texte tout entier dans l'autre."""

import csv

import pytest

from etude import dehors as D
from etude import entiers as EN
from etude import mots_epars as ME
from etude.chemins import SORTIES


def _t(mots):
    """Un mot « حُور+بِ » : la base, puis ce qui est collé."""
    m = [ME.Mot("1:1:1", x, x.split("+")[0], "", "racine") for x in mots.split()]
    return D.Texte(mots, m, m, ["1:1"], [("m", y.base) for y in m])


def test_lire():
    f = lambda a, b: EN.lire(_t(a), _t(b))                                               # noqa: E731
    assert f("a b", "c a b d") == f("c a b d", "a b") == EN.MOTS
    assert f("a b", "c a+x b") == EN.BASES
    assert f("a b", "c a+x b d a b") == EN.MOTS                                            # une des deux places est écrite pareil
    assert f("a b", "a+x b") == EN.MEME
    assert f("a b", "a c b") == f("a b", "b a c") == EN.NON                               # il faut une suite, dans l'ordre


def test_la_colonne():
    f = SORTIES / "tables" / "typologie_souple.csv"
    if not f.exists():
        pytest.skip("pas de table")
    csv.field_size_limit(10 ** 9)
    with open(f, encoding="utf-8-sig", newline="") as g:
        rows = list(csv.DictReader(g))
    if "entier" not in rows[0]:
        pytest.skip("colonne pas encore calculée")
    assert {x["entier"] for x in rows} == set(EN.ORDRE)
    v = {(x["refs_a"].split()[0], x["refs_b"].split()[0]): x["entier"] for x in rows if "عِين" in x["texte_a"] and "عِين" in x["texte_b"]}
    assert v[("44:54", "56:22")] == EN.BASES                                               # son exemple : و حُور عِين / زَوَّجْنَٰهم بِحُور عِين

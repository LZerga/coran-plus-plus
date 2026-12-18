"""M-99 : la composition des mots, en trois cases (lettres collées avant, base, pronoms après)."""

import pytest

from etude import composition as CO
from etude import corpus as C
from etude import text as T


@pytest.fixture(scope="module")
def coupe():
    return CO.unites_coupees()


def test_trois_cases(coupe):
    """فَأَقِيمُوا : ف avant, pronom وا après ; ٱلْكِتَٰب : l'article est une lettre collée (M-99, décision)."""
    u = C.load()
    par_forme = {}
    for r in u.itertuples(index=False):
        par_forme.setdefault(r.form, r.ref)
    c = coupe[par_forme["فَأَقِيمُوا"]]
    assert c["avant"] == ["فَ"] and c["n_pron"] == 1
    c = coupe[par_forme["ٱلْكِتَٰب"]]
    assert c["avant"] and T.skeleton(c["avant"][0]) == T.skeleton("ٱل") and c["n_pron"] == 0
    assert CO.schema(coupe[par_forme["فَأَقِيمُوا"]]) == "1 lettre avant + base + 1 pronom"


def test_tout_se_recompose(coupe):
    """Les lettres des cases, dans l'ordre écrit, redonnent la forme de chaque mot."""
    rows, _, ecarts = CO.recenser(C.load(), coupe)
    assert not ecarts and len(rows) > 80000


def test_waw_mot_a_part(coupe):
    """La واو de conjonction est un mot à part (D-02) : « base seule »."""
    u = C.load()
    r = u[(u.part == 1)].iloc[0]
    assert CO.schema(coupe[r.ref]) == "base"

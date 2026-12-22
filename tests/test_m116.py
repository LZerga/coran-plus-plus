"""M-116 : les outils de l'essai sur les portes."""

from etude import essai_m116 as M
from etude import pairs as P


def test_sans_tashabuh_n_aligne_que_les_formes_identiques():
    a = P.El("رَبّكَ", "رب", "ربب", "root", True, False, "1:1:1")
    b = P.El("رَبّكُم", "رب", "ربب", "root", True, False, "1:1:2")
    assert P.code(a, b) == 2                                   # même base, deux pronoms
    sa, sb = M.sans_tashabuh([a, b])
    assert P.code(sa, sb) == 4 and P.code(sa, sa) == 0         # formes seules : identique ou différent


def test_tranches():
    assert M.tranche(0.49) == 0.4 and M.tranche(0.4) == 0.4 and M.tranche(0.31) == 0.3 and M.tranche(0.05) == 0.0

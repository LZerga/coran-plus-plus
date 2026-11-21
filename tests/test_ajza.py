"""Les أجزاء et les cadres « جزء … جزء » (M-34). Tests fixés avant le calcul."""

from etude import ajza as AJ


def test_degrade():
    """« w m » n'apparaît jamais sans « k » : seul « w m k » est gardé ; « w » apparaît aussi ailleurs : gardé."""
    F = [["w", "m", "k", "a"], ["w", "m", "k", "b"], ["w", "z"], ["q", "w", "r"]]
    aj = AJ.ajza(F)
    assert ("w", "m", "k") in aj and ("w", "m") not in aj and ("m", "k") not in aj
    assert ("w",) in aj and aj[("w",)] == frozenset({0, 1, 2, 3})


def test_cadre_ferme():
    """« w m … L » : le trou varie (a, b, c) ; « m » suit toujours « w » : x devient « w m »."""
    F = [["w", "m", "a", "L"], ["w", "m", "b", "L"], ["w", "m", "c", "L", "z"]]
    cs = AJ.cadres_xy(F, set())
    c = next(c for c in cs if c.y == ("L",))
    assert c.x == ("w", "m") and len(c.occ) == 3 and set(c.remplissages(F)) == {"a", "b", "c"}


def test_trou_identique_n_est_pas_un_cadre():
    F = [["x", "a", "y"], ["x", "a", "y", "z"]]
    assert all(not (c.x == ("x",) and c.y == ("y",)) for c in AJ.cadres_xy(F, set()))


def test_marque_mots_frequents():
    F = [["w", "a", "L"], ["w", "b", "L"]]
    c = AJ.cadres_xy(F, {"w", "L"})[0]
    assert c.frequents

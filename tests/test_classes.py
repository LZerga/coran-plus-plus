"""Étape 6 : classes de substitution (M-30). Tests fixés avant le calcul."""

from etude import classes as CL


def test_poisson():
    assert CL.poisson_sup(0, 3.0) == 1.0
    assert abs(CL.poisson_sup(1, 2.0) - (1 - 2.718281828 ** -2)) < 1e-6
    assert CL.poisson_sup(10, 0.5) < 1e-8


def test_composantes():
    cs = [CL.Couple("a", "b", 2, 0), CL.Couple("b", "c", 2, 0), CL.Couple("x", "y", 2, 0)]
    assert CL._composantes(cs) == [["a", "b", "c"], ["x", "y"]]


def test_cooccurrence():
    pl = {"p1": {"a", "b", "c"}, "p2": {"a", "b"}, "p3": {"a", "d"}}
    s, freq, total, ex = CL._cooc(pl)
    assert s[("a", "b")] == 2 and s[("a", "d")] == 1 and freq["a"] == 3 and total == 7

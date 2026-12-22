"""M-119 : le passage des mots épars, la suite par-dessus une pause."""

from etude import essai_m119 as X


def test_passage():
    assert X.passage("a x b y a b z".split(), {"a", "b"}) == (4, 6)
    assert X.passage("a x b".split(), {"a", "b"}) == (0, 3)
    assert X.passage("x x a".split(), {"a"}) == (2, 3)


def test_classe_densite():
    assert [X.classe_densite(d) for d in (.2, .25, .6, 1.0)] == [X.DENSITES[k] for k in (0, 1, 2, 3)]


def test_suite_sur_pause():
    A, B = "a b c d e".split(), "x b c d y".split()
    assert X.suite_sur_pause(A, B, {2}, set()) == ["b", "c", "d"]
    assert X.suite_sur_pause(A, B, {1, 4}, set()) is None       # la suite est entière dans un segment
    assert X.suite_sur_pause(A, B, set(), {3}) == ["b", "c", "d"]
    assert X.suite_sur_pause("a b و c".split(), "x a b و d".split(), {2}, set()) is None       # la واو finale ne compte pas
    assert X.suite_sur_pause("a و b".split(), "x a و b".split(), {1}, set()) == ["a", "و", "b"]

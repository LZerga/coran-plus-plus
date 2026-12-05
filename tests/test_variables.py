from etude import variables as V


def _r(forms, sans=()):
    return [f not in sans for f in forms]


SANS = {"مَا", "فِى", "و", "مِن", "لَا"}


def test_suite_d_abord_puis_mots_seuls():
    A = "يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض".split()
    r = _r(A, SANS)
    assert V.unites(A, r, "a") == [(("مَا", "فِى"), [2, 6])]
    assert V.unites(A, r, "c") == [(("مَا", "فِى"), [2, 6])]      # pas de « مَا » seul en plus : places prises


def test_variantes_emboitees():
    A = "ٱللَّه و ٱللَّه مَا و مَا".split()
    r = _r(A, SANS)
    assert V.unites(A, r, "a") == []
    assert [u for u, _ in V.unites(A, r, "b")] == [("ٱللَّه",)]
    assert [u for u, _ in V.unites(A, r, "c")] == [("ٱللَّه",), ("مَا",)]     # jamais la واو seule


def test_admise():
    assert V.admise(("و", "لَا"), False, "a")
    assert not V.admise(("ٱللَّه",), True, "a")
    assert V.admise(("ٱللَّه",), True, "b")
    assert not V.admise(("مَا",), False, "b")
    assert V.admise(("مَا",), False, "c")
    assert not V.admise(("و",), False, "c")


def test_pas_de_chevauchement():
    A = "x x x".split()
    assert V.unites(A, _r(A), "b") == [(("x",), [0, 1, 2])]
    B = "a b a b a".split()
    assert V.unites(B, _r(B), "a") == [(("a", "b"), [0, 2])]


def test_ecriture_une_fois_repetee():
    A = "قُل لِمَن مَا فِى ٱلسَّمَٰوَٰت و ٱلْأَرْض".split()
    B = "يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض".split()
    e = V.ecrire_paire(A, _r(A, SANS), B, _r(B, SANS), "a")
    assert e.a == "قُل لِمَن X ٱلسَّمَٰوَٰت و ٱلْأَرْض"
    assert e.b == "يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض"
    assert e.legende == "X = مَا فِى"
    assert e.motif == "X / X X"
    assert e.classe == "une fois / répétée"


def test_relations_et_classe():
    assert V.relation(2, 2) == "même structure"
    assert V.relation(2, 3) == "répétée des deux côtés, pas autant"
    assert V.relation(0, 2) == "répétée d'un côté, absente de l'autre"
    assert V.relation(1, 1) == "prise dans une unité plus longue"
    A = "x y x y".split()
    e = V.ecrire_paire(A, _r(A), A, _r(A), "a")
    assert e.classe == "même structure" and e.motif == "X X / X X"
    e = V.ecrire_paire(["a"], [True], ["b"], [True], "c")
    assert e.classe == "sans unité" and e.legende == ""

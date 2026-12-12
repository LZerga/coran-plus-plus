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


def test_lecture_par_paire_n30():
    """M-72 (2), M-79 : ce qui se répète et se trouve dans l'autre texte passe d'abord (votre n° 30, 16:35 / 17:56)."""
    A = ("و قَال ٱلَّذِين أَشْرَكُوا لَو شَاء ٱللَّه مَا عَبَدْنَا مِن دُونه مِن شَىْء نَحْن و لَا ءَابَاؤنَا و لَا حَرَّمْنَا "
         "مِن دُونه مِن شَىْء").split()
    B = "قُل ٱدْعُوا ٱلَّذِين زَعَمْتُم مِن دُونه فَلَا يَمْلِكُون كَشْف ٱلضُّرّ عَنكُم و لَا تَحْوِيلا".split()
    sans = {"و", "لَا", "مِن", "مَا", "لَو", "فَلَا", "عَنكُم", "ٱلَّذِين", "نَحْن"}
    texte = V.ecrire_paire(A, _r(A, sans), B, _r(B, sans), "c", par_paire=False)
    assert texte.legende.startswith("X = مِن دُونه مِن شَىْء")              # texte par texte : le مِن دُونه commun est caché
    e = V.ecrire_paire(A, _r(A, sans), B, _r(B, sans), "c")
    assert e.legende == "X = مِن دُونه ; Y = مِن شَىْء ; Z = و لَا"
    assert e.b == "قُل ٱدْعُوا ٱلَّذِين زَعَمْتُم X فَلَا يَمْلِكُون كَشْف ٱلضُّرّ عَنكُم Z تَحْوِيلا"
    assert e.relations[0] == "une fois / répétée"


def test_lecture_par_paire_ne_change_pas_n11():
    A = "قُل لِمَن مَا فِى ٱلسَّمَٰوَٰت و ٱلْأَرْض".split()
    B = "يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض".split()
    e = V.ecrire_paire(A, _r(A, SANS), B, _r(B, SANS), "c")
    assert e.b == "يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض" and e.classe == "une fois / répétée"

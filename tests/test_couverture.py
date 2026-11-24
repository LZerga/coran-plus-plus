"""M-42 : sondes des paires manquées (textes jouets)."""

from etude import calcul_couverture as CC


def test_communs_bruts():
    F = [["a", "b", "c", "d", "a"], ["d", "c", "b", "a"], ["a", "b", "x", "y"], ["a", "b", "c"]]
    assert CC.communs_bruts(F, 4) == {(0, 1): 4}            # formes distinctes, ordre indifférent
    assert CC.communs_bruts(F, 3)[(0, 3)] == 3


def test_racine_ou_forme():
    from etude.pairs import El
    a = El(form="x1", base="x", root="r", kind="root", has_pron=False, has_prefix=False, ref="1:1:1")
    b = El(form="w", base="w", root=None, kind="harf", has_pron=False, has_prefix=False, ref="1:1:2")
    assert CC.racine_ou_forme(a) == "r" and CC.racine_ou_forme(b) == "w"


def test_b_dans_coran():
    import collections
    from etude import regles as RG
    c = collections.Counter({"a b": 3, "a": 7, "\0clôture:fin de verset": 5, "\0rime:ن": 4})
    assert RG.b_dans_coran(c, "après", "a b") == 3
    assert RG.b_dans_coran(c, "clôture", "fin de verset") == 5 and RG.b_dans_coran(c, "rime", "ن") == 4
    assert RG.b_dans_coran(c, "après", "$") is None and RG.b_dans_coran(c, "après", "zz") is None

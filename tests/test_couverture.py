"""M-42 : sondes des paires manquées (textes jouets)."""

from etude import calcul_couverture as CC


def test_communs_bruts():
    F = [["a", "b", "c", "d", "a"], ["d", "c", "b", "a"], ["a", "b", "x", "y"], ["a", "b", "c"]]
    assert CC.communs_bruts(F, 4) == {(0, 1): 4}            # formes distinctes, ordre indifférent
    assert CC.communs_bruts(F, 3)[(0, 3)] == 3

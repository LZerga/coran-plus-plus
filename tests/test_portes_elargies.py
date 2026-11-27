"""M-45 : outils de la relation entre portes et du texte mélangé."""

from etude import calcul_portes_elargies as PE


def test_reunion():
    u = PE.Reunion(4)
    u.joindre(0, 1)
    u.joindre(2, 3)
    assert u(0) == u(1) and u(2) == u(3) and u(0) != u(2)


def test_melange_garde_les_longueurs_et_les_mots():
    E = [["a", "b"], ["c"], ["d", "e", "f"]]
    M = PE.melange(E, 3)
    assert [len(x) for x in M] == [2, 1, 3]
    assert sorted(w for x in M for w in x) == list("abcdef")
    assert M == PE.melange(E, 3)

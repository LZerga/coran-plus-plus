"""M-41 : la méthode de lecture d'un arbre. Tests fixés avant le calcul, sur des textes jouets."""

import pytest

from etude import arbres as AR
from etude import lecture as LE
from etude.pairs import El


def _el(m, base=None, pron=False):
    return El(form=m, base=base or m, root=base or m, kind="root", has_pron=pron, has_prefix=False, ref="1:1:1")


F = [["p", "t", "a"], ["p", "t", "a"], ["p", "t", "fa"], ["q", "t", "b"], ["q", "t", "b"], ["q", "t", "b", "c"],
     ["q", "t", "b"], ["t", "a"], ["z"]]
EL = {m: _el(m) for f in F for m in f}
EL["fa"] = _el("fa", base="a")


def test_premier_noeud_et_liberte():
    L = LE.lignes(F, ("t",))
    assert len(L) == 8                                          # un texte sans le tronc
    ap = LE.branches(L, "après")
    assert ap["b"] == {3, 4, 5, 6} and ap["a"] == {0, 1, 7} and ap["fa"] == {2}
    av = LE.branches(L, "avant")
    assert av[AR.FIN] == {7}
    assert LE.liberte_noeud(ap) == pytest.approx(LE.liberte_noeud({"x": {0, 1, 2, 3}, "y": {4, 5, 6}, "z": {7}}))


def test_harris_suit_la_branche_dominante():
    h = LE.harris(F, ("t",), "après", pas=6)
    assert h[0]["variete"] == 3 and h[0]["dominant"] == "b"
    assert h[1]["variete"] == 2 and h[1]["textes"] == 4         # après « t b » : c ou le bord
    assert len(h) == 2                                          # le dominant suivant est le bord : arrêt


def test_chemins_lectures():
    L = LE.lignes(F, ("t",))
    ch = LE.chemins(L, lignes_min=4, souvent_min=0.5)
    q = next(c for c in ch if c["avant"] == "q")
    assert q["apres"] == "b" and q["suivent"] == 4 and q["quand"] == 4 and q["lecture"] == "toujours"
    assert q["part_dans_l_arbre"] == pytest.approx(4 / 8)
    assert next(c for c in ch if c["avant"] == "p")["lecture"] == "pas assez de cas"


def test_jumelles_et_absences():
    L = LE.lignes(F, ("t",))
    ap = LE.branches(L, "après")
    j = LE.jumelles(ap, EL)
    assert j == [{"a": "a", "b": "fa", "code": 1, "lettres": "f", "textes_a": 3, "textes_b": 1}]
    assert LE.liberte_noeud(ap, EL) < LE.liberte_noeud(ap)      # les jumelles réunies : moins libre
    ab = LE.absences(L, min_marge=3)
    assert {"avant": "p", "apres": "b", "attendu": pytest.approx(3 * 4 / 8)} in ab
    assert all(x["avant"] != x["apres"] for x in ab)


def test_concordance_triee():
    L = LE.lignes(F, ("t",))
    c = LE.concordance(F, L, {k: f"1:{k + 1}" for k in range(len(F))})
    assert len(c) == 8 and c[0]["tronc"] == "t"
    cles = [(x["avant_branche"], x["apres_branche"]) for x in c]
    assert cles == sorted(cles)
    assert {x["ref"] for x in c} == {f"1:{k + 1}" for k in range(8)}


def test_etendre_jusqu_a_la_jointure():
    G = [["x", "a", "b", "c"], ["x", "a", "b", "d"], ["y", "a", "b", "c"]]
    assert LE.etendre(G, ("b",)) == ("a", "b")
    assert LE.etendre(F, ("t",)) == ("t",)


def test_troncs_jumeaux():
    assert LE.troncs_jumeaux(F, ("a",), EL) == [{"forme": "fa", "textes": 1, "code": 1}]

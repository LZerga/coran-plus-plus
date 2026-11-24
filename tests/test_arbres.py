"""Les متشابهات vus comme des arbres (M-39). Tests fixés avant le calcul, sur des textes jouets."""

from etude import arbres as AR
from etude.pairs import El


def _els(mots):
    return [El(form=m, base=m, root=m, kind="root", has_pron=False, has_prefix=False, ref="1:1:1") for m in mots]


F = [["a", "b", "c", "d"], ["a", "b", "c", "e"], ["a", "b", "x"], ["z", "a", "b", "c", "d"], ["q"]]


def test_arbre_droit_compresse_et_compte():
    t = AR.arbre_droit(F, ("a", "b"))
    assert t.n == 4
    # a b → c (3 textes, puis d / e) ; a b → x (1 texte)
    c = t.enfants[0]
    assert c.mots == ("c",) and c.n == 3
    assert sorted(x.mots for x in c.enfants) == [("d",), ("e",)]
    d = next(x for x in c.enfants if x.mots == ("d",))
    assert d.n == 2 and d.enfants[0].mots == (AR.FIN,)


def test_compression_prolonge_le_tronc():
    G = [["a", "b", "c", "x"], ["a", "b", "c", "y"]]
    assert AR.arbre_droit(G, ("a",)).mots == ("a", "b", "c")


def test_arbre_inverse_lit_vers_le_debut():
    t = AR.arbre_inverse(F, ("c", "d"))
    assert t.n == 2
    assert t.mots == ("d", "c", "b", "a")                       # rangé du tronc vers le début ; « a b » pris dans le tronc
    assert sorted(x.mots for x in t.enfants) == [("z",), (AR.FIN,)]


def test_fuseau():
    G = [["x", "1", "y"], ["x", "2", "3", "y"], ["x", "y"], ["x", "1", "2", "3", "4", "y"]]
    r = AR.fuseau(G, ("x",), ("y",), trou_max=3)
    assert r == {0: "1", 1: "2 3", 2: "Ø"}


def test_formes_des_paires():
    assert AR.forme(_els("a b c d".split()), _els("a b c e".split()))[0] == "arbre droit"
    assert AR.forme(_els("d a b c".split()), _els("e a b c".split()))[0] == "arbre inversé"
    assert AR.forme(_els("p a b c q".split()), _els("r a b c s".split()))[0] == "deux faces"
    assert AR.forme(_els("a b x c d".split()), _els("a b y c d".split()))[0] == "fuseau"
    assert AR.forme(_els("a x b y c".split()), _els("a u b v c".split()))[0] == "chaîne de fuseaux"
    assert AR.forme(_els("a b c".split()), _els("a b c d".split()))[0] == "inclus"
    assert AR.forme(_els("a b c d".split()), _els("c d a b".split()))[0] == "croisé"
    # variante : un mot surveillé isolé (ici « w ») ne compte pas comme tronc
    assert AR.forme(_els("w p a b c".split()), _els("a b c q w".split()))[0] == "croisé"
    assert AR.forme(_els("w p a b c".split()), _els("a b c q w".split()), {"w"})[0] == "deux faces"


def test_prefixe_commun():
    assert AR.prefixe_commun(F) == [3, 3, 2, 0, 0]
    assert AR.prefixe_commun(F, inverse=True)[0] == 4          # « a b c d » est la fin de « z a b c d »


def test_divisions_des_ajza_fermes():
    aj = {("a", "b"): frozenset({0, 1, 2, 3}), ("a", "b", "c"): frozenset({0, 1, 3})}
    d = AR.divisions(F, aj)
    assert d["ajza"] == 2 and d["droite"] == 2

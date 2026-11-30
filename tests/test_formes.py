"""M-57 : la forme de ce que deux textes partagent (jouets ; aucune forme arabe)."""

from etude import formes as FM
from etude.pairs import El


def els(*ws, pron=(), harf=()):
    return [El(w, w.rstrip("+"), None if w in harf else "r" + w.rstrip("+"), "harf" if w in harf else "root",
               w in pron, False) for w in ws]


def test_cadre_un_mot_pour_un_mot():
    f = FM.forme(els("a", "b", "c", "d"), els("a", "b", "x", "d"), set())
    assert f.blocs == [(0, 0, 2), (3, 3, 1)] and f.parallele and f.debut and f.fin
    assert f.forme == "cadre x ▢ y" and f.signature == "J ▢ m" and f.continuite == "2 blocs"
    assert f.remplissages == [(1, 1)] and f.sortes_trous == FM.TROUS[1]
    assert f.natures == ["autre racine : deux mots à racine"]


def test_inclusion_et_debut_commun():
    f = FM.forme(els("a", "b", "c"), els("a", "b", "c", "e", "g"), set())
    assert f.inclusion and f.forme == "début commun x ▢" and f.bords == "début seulement"
    assert f.remplissages == [(0, 2)] and f.sortes_trous == FM.TROUS[0] and f.plus_long == "جزء de 3 +"
    assert f.natures == ["ajout ou retrait de plusieurs mots"]


def test_fin_milieu_croisee():
    assert FM.forme(els("p", "a", "b"), els("q", "a", "b"), set()).forme == "fin commune ▢ y"
    m = FM.forme(els("p", "a", "b", "c", "q"), els("r", "a", "b", "c", "s"), set())
    assert m.forme == "milieu ▢ x ▢" and m.continuite == "1 bloc" and m.signature == "▢ J ▢"
    c = FM.forme(els("a", "b", "c", "d"), els("c", "d", "a", "b"), set())
    assert c.forme == "croisée" and not c.parallele and c.remplissages == []
    assert FM.forme(els("a", "b"), els("x", "y"), set()).forme == "sans partie commune"


def test_inegal_et_quantite():
    f = FM.forme(els("a", "b", "c", "d"), els("a", "b", "x", "y", "z"), set())
    assert f.forme == "début commun x ▢" and f.remplissages == [(2, 3)] and f.sortes_trous == FM.TROUS[2]
    assert f.quantite == 2 / 5


def test_mot_surveille_isole_compte_seulement_au_bord():
    A, B = els("a", "b", "w", "x", "y"), els("a", "b", "k", "w", "z")
    tous, sans = FM.forme(A, B, {"w"}), FM.forme(A, B, {"w"}, sans_isoles=True)
    assert tous.continuite == "2 blocs" and sans.continuite == "1 bloc"
    bord = FM.forme(els("w", "a", "b"), els("w", "c", "d"), {"w"}, sans_isoles=True)
    assert bord.debut and bord.blocs == [(0, 0, 1)]


def test_natures_fines():
    # même base, un pronom d'un seul côté ; mot à racine contre mot sans racine ; deux mots sans racine
    p = FM.forme(els("a", "b", "c"), els("a", "b+", "c", pron=("b+",)), set())
    assert p.natures == ["même base : un pronom en plus"]
    h = FM.forme(els("a", "b", "c"), els("a", "h", "c", harf=("h",)), set())
    assert h.natures == ["autre racine : un mot à racine, un mot sans racine"]
    hh = FM.forme(els("a", "g", "c", harf=("g",)), els("a", "h", "c", harf=("h",)), set())
    assert hh.natures == ["deux mots sans racine"]


def test_m58_trous_lus_et_type():
    f = FM.forme(els("a", "b", "c", "d"), els("a", "b", "x", "d"), set(), sans_isoles=True)
    assert [t.sorte for t in f.trous_lus] == ["un mot pour un mot"]
    assert f.natures_lues == ["autre racine : deux mots à racine"]
    assert f.type == "cadre x ▢ y · discontinue · جزء court" and f.xy == "جزء … mot"
    g = FM.forme(els("a", "b", "c"), els("a", "b", "c", "e", "g"), set(), sans_isoles=True)
    assert g.sorte_trous == "vide d'un côté" and g.natures_lues == ["ajout ou retrait de plusieurs mots"]
    assert g.type == "début commun x ▢ · continue · formule"


def test_m58_remplacements_de_plusieurs_mots():
    u = FM.forme(els("a", "b", "c"), els("a", "b", "x", "y"), set(), sans_isoles=True)
    assert u.sorte_trous == "plusieurs mots" and u.natures_lues == ["un mot contre plusieurs"]
    p = FM.forme(els("a", "b", "c", "d"), els("a", "b", "x", "y", "z"), set(), sans_isoles=True)
    assert p.natures_lues == ["plusieurs mots contre plusieurs"]
    # un couple de même base (un pronom en plus) et un mot en plus du même côté : trou de plusieurs mots
    q = FM.forme(els("a", "b", "q+", "k", pron=("q+",)), els("a", "b", "q"), set(), sans_isoles=True)
    assert q.sorte_trous == "plusieurs mots"
    assert q.natures_lues == ["même base : un pronom en plus", "ajout ou retrait d'un mot à racine"]


def test_m58_petit_mot_isole_dans_le_trou():
    A, B = els("a", "b", "w", "x"), els("a", "b", "y", "w")
    f = FM.forme(A, B, {"w"}, sans_isoles=True)
    assert f.blocs == [(0, 0, 2)] and f.sorte_trous == "un mot pour un mot"
    c = FM.forme(els("a", "b", "c", "d"), els("c", "d", "a", "b"), set(), sans_isoles=True)
    assert c.trous_lus == [] and c.sorte_trous == "—" and c.natures_lues == c.natures

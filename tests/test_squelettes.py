"""M-66 : le squelette d'une paire (jouets ; aucune forme arabe)."""

from etude import squelettes as SQ
from etude.pairs import El

Q = {"w", "m", "il"}           # petits mots surveillés (jouets)


def els(phrase: str) -> list[El]:
    return [El(w, w, None if w in Q else "r" + w, "harf" if w in Q else "root", False, False, "1:1:1")
            for w in phrase.split()]


def test_le_squelette_garde_le_petit_mot_isole():
    A, B = els("w m a il b"), els("w m c d il e")
    s = SQ.squelette(A, B, Q)
    assert s.partie == "w m"                       # M-58 (5) : « il » isolé au milieu n'est pas dans la partie commune
    assert s.texte == "w m … il ▢" and s.ajout == 1 and s.sans_ancre
    assert s.trou_max == 2 and not s.croisee


def test_bords_et_lecture():
    A, B = els("x w y"), els("z w y")
    s = SQ.squelette(A, B, Q)
    assert s.texte == "▢ w y" and s.ajout == 0
    assert SQ.lire("▢ a b … c ▢") == (True, [["a", "b"], ["c"]], True)
    assert SQ.lire("a … c") == (False, [["a"], ["c"]], False)


def test_porte_dans_le_coran():
    d, blocs, f = SQ.lire("w m … il ▢")
    assert SQ.porte("w m a il b".split(), d, blocs, f, 2)
    assert SQ.porte("w m a b il".split(), d, blocs, f, 2)         # fin ouverte : le texte peut aussi finir sur « il »
    assert not SQ.porte("w m a b c il".split(), d, blocs, f, 2)   # trou de 3 > plus grand trou vu (2)
    assert not SQ.porte("x w m a il".split(), d, blocs, f, 2)     # début fermé : le premier bloc ouvre le texte
    assert SQ.porte("w m il a".split(), d, blocs, f, 2)           # deux blocs peuvent se toucher dans un texte
    d, blocs, f = SQ.lire("▢ a … b")
    assert SQ.porte("x a y b".split(), d, blocs, f, 1) and not SQ.porte("x a y b z".split(), d, blocs, f, 1)


def test_hasard_et_groupes():
    T = ["w m a il b".split(), "w m c il d".split(), "a b c".split()]
    g = SQ.Groupe("w m … il ▢", trou_max=1)
    SQ.chercher([g], T, [1, 2, 1], tirages=5)
    assert (g.coran_textes, g.coran_occ) == (2, 3) and len(g.hasard) == 5
    assert all(0 <= h <= 2 for h in g.hasard)


def test_la_waw_isolee_ne_compte_pas():
    """M-68 (2) : un bloc fait d'une seule واو est retiré du squelette ; la partie commune ne change pas."""
    W = SQ.WAW
    Qw = Q | {W}
    mk = lambda p: [El(w, w, None if w in Qw else "r" + w, "harf" if w in Qw else "root", False, False, "1:1:1")
                    for w in p.split()]
    s = SQ.squelette(mk(f"w m a {W} b"), mk(f"w m c d {W} e"), Qw)
    assert s.texte == "w m ▢" and s.ajout == 0 and s.waw == 1 and s.trou_max == 0
    s = SQ.squelette(mk(f"w m a {W} b il"), mk(f"w m c {W} d il"), Qw)
    assert s.texte == "w m … il" and s.ajout == 0 and s.trou_max == 3   # « il » tient le bord : dans la partie
    s = SQ.squelette(mk(f"{W} a b"), mk(f"{W} c d"), Qw)            # seule la واو en commun : plus de squelette
    assert s.texte == "" and not s.croisee and s.waw == 1

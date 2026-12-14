"""M-87 : la forme sans mot seul au milieu (règle (c)) ; le mot seul partagé gardé dans la description."""

from etude import contenus as CO
from etude import formes as FM
from etude import pairs as P
from etude import structure as ST


def _e(f, r=None):
    return P.El(f, f, r, "root" if r else "harf", False, False)


# كِتَٰب (à racine, non surveillé) est seul au milieu ; و ouvre les deux textes ; ٱلْعَظِيم ٱلْحَكِيم ferment
A = [_e("و"), _e("قَال", "قول"), _e("كِتَٰب", "كتب"), _e("نَزَل", "نزل"), _e("ٱلْعَظِيم", "عظم"), _e("ٱلْحَكِيم", "حكم")]
B = [_e("و"), _e("جَاء", "جيأ"), _e("كِتَٰب", "كتب"), _e("مِن", None), _e("ٱلْعَظِيم", "عظم"), _e("ٱلْحَكِيم", "حكم")]
Q = {"و"}


def test_regle_actuelle_garde_le_mot_a_racine_seul():
    f = FM.forme(A, B, Q, sans_isoles=True)
    assert CO.contenu(A, f) == "و … كِتَٰب … ٱلْعَظِيم ٱلْحَكِيم"


def test_regle_c_retire_tout_mot_seul_au_milieu_mais_garde_le_bord():
    f = FM.forme(A, B, Q, sans_isoles=True, regle="structure")
    assert CO.contenu(A, f) == "و … ٱلْعَظِيم ٱلْحَكِيم" and f.forme == "cadre x ▢ y"


def test_description_garde_chaque_mot_seul_avec_sa_place():
    y = ST.lire_paire(A, B, Q)
    assert y["seuls"] == [("و", "bord"), ("كِتَٰب", "milieu")]
    assert y["retires_c"] == ["كِتَٰب"]
    assert y["partie_a"] != y["partie_c"]


def test_couleurs_des_mots_communs():
    """M-88, règle de M-95 : suite identique, mot seul partagé, couple de même racine ; chaque mot coloré porte la place
    de son vis-à-vis ; le reste sans couleur."""
    from etude import couleurs as CL
    a = [_e("و"), _e("مَا"), _e("أَنفَقْتُم", "نفق"), _e("مِن"), _e("نَفَقَة", "نفق"), _e("فَإِنّ"), _e("ٱللَّه", "أله")]
    b = [_e("و"), _e("مَا"), _e("تُنفِقُوا", "نفق"), _e("مِن"), _e("شَىْء", "شيأ"), _e("فَإِنّ"), _e("ٱللَّه", "أله")]
    ca, cb = CL.codes(a, b)
    assert ca == ["b0", "b1", "r2=3:نفق", "s3", ".", "b5", "b6"] and cb == ["b0", "b1", "r2=3:نفق", "s3", ".", "b5", "b6"]
    assert CL.lire(CL.ecrire(ca, cb)) == (ca, cb)


def test_crochets_cliquables():
    from etude import pages_seconde_lecture as PSL
    h = PSL.crochets("و مَا [نفق] مِن", [[("أَنفَقْتُم", 1), ("تُنفِقُوا", 1)]])
    assert "class='rac'" in h and "أَنفَقْتُم" in h and "تُنفِقُوا" in h and h.count("[نفق]") == 1
    assert PSL.crochets("و مَا [نفق]", None) == "و مَا [نفق]"

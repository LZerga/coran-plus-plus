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

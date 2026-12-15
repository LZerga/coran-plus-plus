"""M-98 : chaque mot seul prend le couple le mieux placé (près de la partie commune), pas le premier lu dans A."""

from etude import couleurs as CL
from etude import pairs as P


def _e(f, r=None, base=None):
    return P.El(f, base or f, r, "root" if r else "harf", False, False)


def _t(s):
    return [_e(w) for w in s.split()]


A = (_t("إِنّ ٱلَّذِين") + [_e("ءَامَنُوا", "أمن", "ءامنوا")] + _t("و ٱلَّذِين هَادُوا و ٱلنَّصَٰرَى و ٱلصَّٰبِـِٔين مَن")
     + [_e("ءَامَن", "أمن", "ءامن")]
     + _t("بِٱللَّه و ٱلْيَوْم ٱلْـَٔاخِر و عَمِل صَٰلِحا فَلَهم أَجْرهم عِند رَبّهم و لَا خَوْف عَلَيهم و لَا هُم يَحْزَنُون"))
B = ([_e("يُؤْمِنُون", "أمن", "يؤمن")]
     + _t("بِٱللَّه و ٱلْيَوْم ٱلْـَٔاخِر و يَأْمُرُون بِٱلْمَعْرُوف و يَنْهَوْن عَن ٱلْمُنكَر و يُسَٰرِعُون فِى ٱلْخَيْرَٰت و "
          "أُولَٰئِك مِن ٱلصَّٰلِحِين"))


def test_exemple_de_l_auteur_2_62_3_114():
    """ءَامَن, collé à la partie commune, prend يُؤْمِنُون ; ءَامَنُوا (3e mot) reste sans couleur."""
    m = P.compare(A, B, choix="proche").matches
    assert m[11] == (0, 3) and 2 not in m
    old = P.compare(A, B).matches                       # l'ancienne lecture (la porte) : inchangée
    assert old[2] == (0, 3) and 11 not in old
    ca, _ = CL.codes(A, B)                              # la description : la nouvelle règle par défaut
    assert CL.sorte(ca[11]) == "r" and ca[2] == "."


def test_waw_de_la_fin_avec_celles_de_la_fin():
    """Les واو de la fin de A (après la partie commune) vont à des واو de la fin de B, dans l'ordre."""
    m = P.compare(A, B, choix="proche").matches
    assert 5 < m[23][0] < m[27][0]


def test_le_plus_de_couples_dans_l_ordre():
    """2:10 / 10:4 : la واو du début de A va à la واو du début de B, pour que لَهم reste dans l'ordre."""
    a = _t("و لَهم عَذَاب أَلِيم بِمَا كَانُوا يَكْذِبُون")
    b = _t("و ٱلَّذِين كَفَرُوا لَهم شَرَاب مِن حَمِيم و عَذَاب أَلِيم بِمَا كَانُوا يَكْفُرُون")
    m = P.compare(a, b, choix="proche").matches
    assert m[0] == (0, 0) and m[1] == (3, 0)


def test_meme_nombre_de_mots_alignes_sur_un_cas_simple():
    a, b = _t("قُل هُو ٱللَّه أَحَد"), _t("هُو ٱللَّه ٱلْوَٰحِد ٱلْقَهَّار")
    assert P.compare(a, b, choix="proche").matches == P.compare(a, b).matches

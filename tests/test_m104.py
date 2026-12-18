"""M-104 : un حرف compte s'il se répète avec un mot commun qui n'est pas un حرف (identique ou de même base)."""

from etude import essai_m104 as M
from etude import pairs as P


def _e(f, kind="harf", root=None, base=None, pron=False, ref=""):
    return P.El(f, base or f, root, kind, pron, False, ref or f)


def _t(*ws):
    return [_e(w, "root", "r" + w) if w.startswith("W") else _e(w) for w in ws]


def _h(els):
    return [M.est_harf(e, {}, {}) for e in els]


def test_harf_colle_au_mot_des_deux_cotes():
    A, B = _t("و", "مِن", "Wx", "Wy"), _t("مِن", "Wx", "Wz")
    res = P.compare(A, B, choix="proche")
    ca, cb = M.comptes(A, B, res, _h(A), _h(B), M.ANCRES["A"])
    assert ca == {1} and cb == {0}                     # مِن compte ; la و (sans vis-à-vis) non


def test_harf_d_un_seul_cote_ne_compte_pas():
    """تَجْرِى مِن تَحْتهَا / تَجْرِى تَحْتهَا : le مِن ne se répète pas avec le mot."""
    A, B = _t("Wa", "مِن", "Wb"), _t("Wa", "Wb")
    res = P.compare(A, B, choix="proche")
    assert M.comptes(A, B, res, _h(A), _h(B), M.ANCRES["A"]) == (set(), set())


def test_chaine_de_huruf_et_harf_isole():
    A, B = _t("و", "لَا", "Wa", "Wq", "مَا"), _t("و", "لَا", "Wa", "Wr", "مَا")
    res = P.compare(A, B, choix="proche")
    ca, _ = M.comptes(A, B, res, _h(A), _h(B), M.ANCRES["A"])
    assert ca == {0, 1}                                # la chaîne و لَا touche Wa ; مَا isolé ne compte pas


def test_pronom_colle_est_un_ism():
    assert not M.est_harf(_e("لَكُم", pron=True), {}, {})
    assert not M.est_harf(_e("ٱلَّذِين", ref="r1"), {"r1": "REL"}, {})
    assert M.est_harf(_e("فِى", ref="r2"), {"r2": "P"}, {})

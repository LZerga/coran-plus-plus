"""M-111 : le segment seul écrit comme une formule."""

from etude import pairs as P
from etude import segment_seul as SS


def _t(*ws):
    out = []
    for k, w in enumerate(ws):
        root = None if w in ("و", "فِى", "لَا", "مَا") else "r" + w[:2]
        kind = "harf" if root is None else "root"
        out.append(P.El(w, w, root, kind, False, False, f"t{k}"))
    return out


def test_64_1_la_lettre_est_ce_qui_varie():
    """M-148 : يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض : مَا فِى revient, il est fixe ; X, Y, Z varient (مَا ici compté terme)."""
    els = _t("يسبح", "لله", "ما", "فِى", "سموت", "و", "ما", "فِى", "ارض")
    h = [e.form in ("و", "فِى") for e in els]
    f = SS.lire(els, h)
    assert f["revient"] == [("ما فِى", 2)]
    assert f["formule_ac"] == f["formule_a"] == "X ما فِى Y و ما فِى Z"
    assert f["moule"] == "[·] فِى [·] و [·] فِى [·]"


def test_moule_repete_reste_ecrit():
    els = _t("و", "لَا", "Wa", "و", "لَا", "Wb")
    f = SS.lire(els, [e.form in ("و", "لَا") for e in els])
    assert f["revient"] == [] and f["moule_repete"] == [("و لَا", 2)] and f["formule_ac"] == "و لَا X و لَا Y"


def test_racine_sous_une_autre_forme_garde_sa_lettre():
    els = [P.El("ءامنوا", "ءامنوا", "امن", "root", False, False, "a"), P.El("و", "و", None, "harf", False, False, "b"),
           P.El("المؤمنين", "المؤمنين", "امن", "root", False, False, "c")]
    f = SS.lire(els, [False, True, False])
    assert f["revient"] == [] and f["racines"] == {"امن": 2}
    assert f["formule_ac"] == "X و X′" and f["formule_a"] == "X و Y"


def test_lettres_au_dela_de_onze():
    assert [SS.lettre(n) for n in (0, 10, 11)] == ["X", "T", "X2"]


def test_la_formule_se_lit_de_droite_a_gauche():
    """Un seul bloc, que `pages.isoler` ne coupe pas ; le signe ′ reste contre sa lettre."""
    from etude import pages, segment_seul as S
    h = S.de_droite_a_gauche("X مَا فِى Y Z و X′")
    assert h == "<bdi class='ar-i' dir='rtl'>X\u200f مَا فِى Y\u200f Z\u200f و X′\u200e\u200f</bdi>"
    assert pages.isoler(f"<div>formule : {h}</div>") == f"<div>formule : {h}</div>"

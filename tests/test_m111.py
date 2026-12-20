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


def test_64_1_x_devant_les_deux_termes():
    """يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض : X = مَا فِى (مَا ici compté terme)."""
    els = _t("يسبح", "لله", "ما", "فِى", "السموت", "و", "ما", "فِى", "الارض")
    h = [e.form in ("و", "فِى") for e in els]
    f = SS.lire(els, h)
    assert f["x"] == [("ما فِى", 2)]
    assert f["formule_a"] == "يسبح لله X السموت و X الارض"
    assert f["moule"] == "[·] فِى [·] و [·] فِى [·]"


def test_moule_repete_n_est_pas_un_x():
    els = _t("و", "لَا", "Wa", "و", "لَا", "Wb")
    h = [e.form in ("و", "لَا") for e in els]
    f = SS.lire(els, h)
    assert f["x"] == [] and f["moule_repete"] == [("و لَا", 2)]


def test_racine_sous_une_autre_forme():
    els = [P.El("ءامنوا", "ءامنوا", "امن", "root", False, False, "a"), P.El("و", "و", None, "harf", False, False, "b"),
           P.El("المؤمنين", "المؤمنين", "امن", "root", False, False, "c")]
    f = SS.lire(els, [False, True, False])
    assert f["x"] == [] and f["racines"] == {"امن": 2} and f["formule_ac"] == "⟨امن⟩ و ⟨امن⟩"

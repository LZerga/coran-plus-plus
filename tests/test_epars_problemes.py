"""M-124 : l'équation commune d'une paire éparse, sa sorte, les contrôles."""

import pytest

from etude import epars_problemes as EP
from etude import mots_epars as ME


def _t(s, txt):
    """« r:forme » : mot de racine r ; « h:forme » : حرف ; sinon mot sans racine. La base est la forme sans son dernier chiffre."""
    out = []
    for i, w in enumerate(txt.split()):
        r, _, f = w.rpartition(":")
        out.append(ME.Mot(f"{s}:1:{i + 1}", f, f.rstrip("0123456789"), "" if r in ("", "h") else r,
                          "harf" if r == "h" else "racine" if r else "autre"))
    return out


def _sorte(a, b, n=2):
    A, B = _t(1, a), _t(2, b)
    eq = EP.equation(A, B, {})
    return EP.sorte_de(eq, False, n, len(EP.communs(A, B, {}))), eq, A, B


def test_les_sortes():
    assert _sorte("r:a x s:b", "r:a1 y z s:b")[0] == EP.SORTES[1]                    # a / a1 : même base
    assert _sorte("r:a x s:b", "s:b y r:a")[0] == EP.INVERSE
    assert _sorte("r:a x s:b", "r:a y s:c")[0] == EP.SORTES[2]                       # b / c : la racine seule
    assert _sorte("h:min h:la r:a", "h:min t:z h:la r:a")[0] == EP.SORTES[3]
    assert _sorte("h:fi r:a s:b", "t:c h:fi r:a")[0] == EP.SORTES[4]                 # فِى ٱلْأَرْض
    assert _sorte("man r:a hum s:b", "man t:c hum u:d")[0] == EP.SORTES[5]           # مَن … فَأُولَٰئِك هُم
    assert EP.sorte_de([(0, 0, EP.P_BASE)], True, 2) == EP.SORTES[0]


def test_equation_au_contact_et_cle():
    _, eq, A, B = _sorte("h:fi t:c و h:fi r:a", "s:b h:fi r:a")
    assert [(i, j) for i, j, _ in eq] == [(3, 1), (4, 2)]                            # le حرف qui touche le mot, pas le premier
    assert EP.ecrire_cle(A, B, eq, {}) == (("fi", "constante"), ("a", "base", "r"))
    _, eq, A, B = _sorte("r:a x s:b", "r:a s:b")
    assert [c[0] for c in EP.ecrire_cle(A, B, eq, {})] == ["a", "…", "b"] and EP.densite(eq) == pytest.approx(2 / 3)


def test_mot_plein_jamais_en_face_d_une_constante():
    assert EP.poids(*_t(1, "r:a h:a"), {}) == 0
    assert EP.poids(*_t(1, "و و"), {}) == 0                                          # la واو seule ne compte pas
    x, y = _t(1, "musa musa")
    assert EP.poids(x, y, {}) == EP.P_CONST and EP.poids(x, y, {"1:1:1": "PN", "1:1:2": "PN"}) > EP.P_BASE


def test_controle_bloquant():
    A, B = _t(1, "r:a x s:b"), _t(2, "r:a y z s:b")
    a, b = (" ".join(m.forme for m in t) for t in (A, B))
    T = {a: [A], b: [B]}
    gr = ME.grouper([{"id": "S1", "texte_a": a, "texte_b": b, "couleurs": "s0 . s3 | s0 . . s2"}], T)
    ps, noms = EP.ranger(gr, T, {}, {"constantes_min": 2, "densite_min": 0.25})
    EP.controler(ps, gr, T)
    assert EP.nom(ps[0].cle, noms) == "a … b"
    with pytest.raises(ValueError):
        EP.controler([], gr, T)
    ps[0].eq = ps[0].eq[::-1]
    with pytest.raises(ValueError):
        EP.controler(ps, gr, T)

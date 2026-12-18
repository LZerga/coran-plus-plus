"""La typologie des mots, par lettres (M-37, refaite en M-61). Jouets ; aucune forme arabe."""

from types import SimpleNamespace as NS

from etude import formes as FM
from etude import mots as MO
from etude import pairs as P
from etude.pairs import El


def els(*ws, pron=(), harf=(), base=None):
    base = base or {}
    return [El(w, base.get(w, w), None if w in harf else "r" + base.get(w, w).rstrip("+"),
               "harf" if w in harf else "root", w in pron, False) for w in ws]


def test_changement_de_lettres():
    assert MO.changement("abcd", "abxd") == ("c", "x", "milieu")
    assert MO.changement("abc", "fabc") == ("Ø", "f", "début")
    assert MO.changement("abct", "abcx") == ("t", "x", "fin")
    assert MO.changement("abc", "xyz") == ("abc", "xyz", "mot entier")
    assert MO.changement("abَ", "abُ") == ("Ø", "Ø", "mêmes lettres")       # seuls les signes changent


def _couples(A, B):
    res = P.compare(A, B)
    f = FM.forme(A, B, set(), res, sans_isoles=True)
    return MO.couples(A, B, res, f), f


def test_couple_autre_racine_dans_un_cadre():
    c, f = _couples(els("a", "b", "c", "d"), els("a", "b", "x", "d"))
    assert f.forme == "cadre x ▢ y" and c == [(2, 2, MO.NATURES[3])]


def test_couple_meme_base_et_reste_dans_un_trou_de_plusieurs_mots():
    # le trou : « c+ e » contre « c g h » ; c+ et c ont la même base (une lettre en plus) ; e contre g h n'est pas un couple
    A = els("a", "b", "c+", "e", base={"c+": "c"})
    B = els("a", "b", "c", "g", "h")
    c, f = _couples(A, B)
    assert f.forme == "début commun x ▢" and c == [(2, 2, MO.NATURES[0])]
    assert f.natures_lues.count(MO.NATURES[0]) == 1


def test_le_total_retrouve_les_natures_des_trous():
    A = els("a", "b", "u", "c", "d", "v")
    B = els("a", "b", "w", "c", "d", "z", "y")
    c, f = _couples(A, B)
    assert len(c) == sum(n in MO.NATURES for n in f.natures_lues)


def test_remplacements_et_resume():
    r = NS(textes=[NS(seg=NS(els=els("a", "b", "c", "d")), refs=["1:1"]),
                   NS(seg=NS(els=els("a", "b", "x", "d")), refs=["2:2"])])
    rs = MO.remplacements(r, [NS(a=0, b=1, type="C", marques=[])], set())
    assert len(rs) == 1 and rs[0].nature == MO.NATURES[3] and rs[0].groupe == "اختلاف" and rs[0].place == "mot entier"
    s = MO.resume(rs)
    assert s["remplacements"] == 1 and s["deja_lus"] == 1 and s["groupes"]["اختلاف"] == 1

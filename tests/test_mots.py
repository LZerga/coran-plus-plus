"""La typologie des mots, par lettres (M-37). Tests fixés avant le calcul."""

from etude import mots as MO
from etude.pairs import El


def _el(form, base, root, kind="root", pron=False):
    return El(form=form, base=base, root=root, kind=kind, has_pron=pron, has_prefix=False, ref="1:1:1")


def test_changement_de_lettres():
    assert MO.changement("abcd", "abxd") == ("c", "x", "milieu")
    assert MO.changement("abc", "fabc") == ("Ø", "f", "début")
    assert MO.changement("abct", "abcx") == ("t", "x", "fin")
    assert MO.changement("abc", "xyz") == ("abc", "xyz", "mot entier")


def test_categories():
    assert MO.categorie(_el("a", "b", "r"), _el("c", "d", "s")) == "autre racine"
    assert MO.categorie(_el("a", "b", "r"), _el("c", "e", "r")) == "même racine, autre forme"
    assert MO.categorie(_el("a", "a", None, "harf"), _el("c", "c", None, "harf")) == "deux mots sans racine"
    assert MO.categorie(_el("a", "a", None, "name"), _el("c", "c", None, "name")) == "deux noms"
    assert MO.categorie(_el("a", "a", None, "harf"), _el("c", "d", "r")) == "mélange"

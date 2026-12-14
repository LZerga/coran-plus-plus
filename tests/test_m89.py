"""M-89 : la répétition, quatrième question de la typologie (variante (c), lue par paire)."""

from etude import repetition as RP
from etude import variables as V


def test_classe_et_ecriture():
    a = "قُل لِمَن مَا فِى ٱلسَّمَٰوَٰت و ٱلْأَرْض".split()
    b = "يُسَبِّح لِلَّه مَا فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض".split()
    e = V.ecrire_paire(a, [False] * len(a), b, [False] * len(b), "c")
    assert RP.classe(e) == "une fois / répétée"
    assert e.b == "يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض" and e.legende == "X = مَا فِى"


def test_sans_repetition():
    a, b = "و هُو ٱلْعَزِيز".split(), "و هُو ٱلْحَكِيم".split()
    assert RP.classe(V.ecrire_paire(a, [False] * 3, b, [False] * 3, "c")) == RP.SANS


def test_section_de_la_page():
    from etude import pages_typologie as PT
    x = {"texte_a": "a b a", "texte_b": "a c", "refs_a": "1:1", "refs_b": "1:2", "partie_commune": "", "type": "",
         "trous": "", "natures": "", "quantite": "0.3", "forme": "début commun x ▢", "composition": "continue · mot",
         "repetition": "une fois / répétée", "repetition_a": "X b X", "repetition_b": "X c", "repetition_legende": "X = a"}
    import random
    h = PT.section_repetition([x], "souple", random.Random(1))
    assert "une fois / répétée" in h and "class='var'" in h

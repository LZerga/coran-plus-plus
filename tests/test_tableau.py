"""M-59 : le tableau général, les vues proposées comme zones du tableau, les familles possibles."""

from etude import tableau as TB


def ligne(composition, quantite, trous, marques=""):
    return {"composition": composition, "quantite": str(quantite), "trous": trous, "marques": marques}


def test_zone_incertaine_et_vues():
    z = ligne("continue · جزء court", 0.5, "plusieurs mots")
    assert TB.zone_incertaine(z) and TB.vue(z) == TB.VUES[3]
    assert not TB.zone_incertaine(ligne("continue · جزء court", 0.5, "un mot pour un mot"))     # la porte « courte »
    assert not TB.zone_incertaine(ligne("continue · جزء court", 0.4, "plusieurs mots"))
    assert TB.vue(ligne("continue · formule", 0.7, "plusieurs mots")) == TB.VUES[0]
    assert TB.vue(ligne("discontinue · جزء court", 0.3, "plusieurs mots", "par bases")) == TB.VUES[0]
    assert TB.vue(ligne("continue · formule", 0.3, "plusieurs mots")) == TB.VUES[1]
    assert TB.vue(ligne("discontinue · formule", 0.3, "plusieurs mots")) == TB.VUES[1]
    assert TB.vue(ligne("discontinue · جزء court", 0.3, "plusieurs mots")) == TB.VUES[2]


def test_composantes():
    c = TB.composantes([("a", "b"), ("b", "c"), ("d", "e")])
    assert (c["paires"], c["textes"], c["parties"], c["plus_grande"], c["deuxieme"]) == (3, 5, 2, 3, 2)
    assert TB.composantes([])["plus_grande"] == 0

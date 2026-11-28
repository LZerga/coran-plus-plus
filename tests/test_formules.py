"""Formules (M-48) sur un jeu jouet."""

import collections
from types import SimpleNamespace as NS

from etude import ajza as AJ
from etude import formules as FO
from etude.pages_formules import page_formules


def _r(textes):
    """textes : (mots, refs, fin de verset)"""
    out = []
    for k, (mots, refs, fin) in enumerate(textes):
        out.append(NS(forms=mots.split(), refs=refs, n_occ=len(refs), suras=sorted({int(x.split(":")[0]) for x in refs}),
                      seg=NS(aya_end=fin)))
    return NS(textes=out)


JEU = [("a b c d", ["1:1"], True),
       ("x a b c", ["2:1"], False),
       ("a b c", ["3:1", "4:1"], True),
       ("p q r", ["5:1", "6:2"], True),          # répétition seule
       ("u v", ["7:1", "8:1"], False),           # répétition de 2 mots
       ("w v", ["9:1"], False)]


def _fs(Q=frozenset()):
    r = _r(JEU)
    return {f.texte: f for f in FO.formules(r, AJ.ajza([t.forms for t in r.textes]), set(Q))}


def test_definition():
    fs = _fs()
    assert "a b c" in fs and not fs["a b c"].courte
    assert "p q r" in fs and fs["p q r"].textes == 1 and fs["p q r"].entiere == 2 and fs["p q r"].partagee == 0
    assert "u v" in fs and fs["u v"].courte
    assert not any(len(f.mots) == 1 for f in fs.values())


def test_courte_de_mots_surveilles():
    assert "u v" not in _fs({"u", "v"})
    assert "u v" in _fs({"u"})


def test_places_fin_de_verset_voisins():
    f = _fs()["a b c"]
    assert f.occurrences == 4 and f.places == collections.Counter({"début": 1, "fin": 1, "tout le segment": 2})
    assert f.fin_verset == 2                       # « x a b c » ne ferme pas son verset ; « a b c » le ferme deux fois
    assert f.avant[FO.DEBUT] == 3 and f.avant["x"] == 1 and f.apres["d"] == 1 and f.apres[FO.FIN] == 3
    assert f.sourates == [1, 2, 3, 4] and f.refs[0] == "1:1"


def test_degrade():
    r = _r([("a b c d e", ["1:1"], True), ("a b c d f", ["2:1"], True), ("a b c g", ["3:1"], True)])
    fs = {f.texte: f for f in FO.formules(r, AJ.ajza([t.forms for t in r.textes]), set())}
    assert ("a b c d", 2) in fs["a b c"].plus_longues and ("a b c", 3) in fs["a b c d"].plus_courtes
    assert fs["a b c"].apres == collections.Counter({"d": 2, "g": 1})


def test_occurrences_par_segment():
    r = _r(JEU)
    occ = {2: [("3:1", True), ("4:1", False)]}
    f = {f.texte: f for f in FO.formules(r, AJ.ajza([t.forms for t in r.textes]), set(), occ)}["a b c"]
    assert f.fin_verset == 1


def test_page():
    fs = list(_fs().values())
    h = page_formules(fs, "souple")
    assert h.count("class='fiche'") == len(fs) and "formule courte" in h and h.count("<svg") == 3
    s = FO.resume(fs)
    assert s["formules"] == sum(not f.courte for f in fs) and s["seulement_entieres"] >= 1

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
    assert h.count("class='fiche'") == len(fs) and "formule courte" in h and "<svg" not in h      # M-118
    s = FO.resume(fs)
    assert s["formules"] == sum(not f.courte for f in fs) and s["seulement_entieres"] >= 1


def test_m48_waw_finale_coupee():
    """M-48 (décision du 2026-11-30) : la واو mise à part, seule en fin de formule, en sort ; au début elle reste."""
    from types import SimpleNamespace as S
    from etude import formules as FO
    W = "w"
    F = [["a", "b", "c", W, "x"], ["a", "b", "c", W, "y"], ["q", W, "a", "b", "c"], ["r", W, "a", "b", "c", "z"]]
    T = [S(forms=f, refs=[f"1:{i + 1}"], seg=S(aya_end=True), suras=[1], n_occ=1) for i, f in enumerate(F)]
    r = S(textes=T)
    aj = {("a", "b", "c", W): frozenset({0, 1}), (W, "a", "b", "c"): frozenset({2, 3})}
    sans = {f.texte for f in FO.formules(r, aj, set(), mots_min=3)}
    avec = {f.texte: f for f in FO.formules(r, aj, set(), mots_min=3, couper_fin={W})}
    assert "a b c w" in sans and "a b c w" not in avec and "w a b c" in avec
    assert avec["a b c"].apres[W] == 2 and avec["a b c"].occurrences == 2


def test_deux_mots_dont_un_mot_plein():
    """M-135 : فِى ٱلْأَرْض est une formule courte même si ses deux mots sont très fréquents ; la واو ne fait pas le second mot."""
    r = _r([("fi ard x", ["1:1"], True), ("y fi ard", ["2:1"], True), ("w ard z", ["3:1"], True), ("t w ard", ["4:1"], True)])
    aj, Q = AJ.ajza([t.forms for t in r.textes]), {"fi", "ard", "w"}
    assert not FO.formules(r, aj, Q, couper_fin={"w"})
    fs = {f.texte: f for f in FO.formules(r, aj, Q, couper_fin={"w"}, pleins={"ard"})}
    assert set(fs) == {"fi ard"} and fs["fi ard"].courte
    assert not FO.formules(r, aj, Q, couper_fin={"w"}, pleins={"autre"})          # deux constantes : pas une formule

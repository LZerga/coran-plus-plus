"""M-62 (le dégradé), M-64 (la partie commune et son groupe dans le calcul), M-65 (la fiche de chaque partie commune).
Jouets ; aucune forme arabe."""

from types import SimpleNamespace as NS

from etude import cases as CA
from etude import degrade as DG
from etude import parties as PA
from etude import typologie as TY

D, F, M = "début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢"
CADRE = "cadre x ▢ y"


def paire(a, b, forme, partie, blocs, composition="continue · formule"):
    return NS(a=a, b=b, forme=forme, composition=composition, partie=partie, blocs=blocs, groupe="", groupe_paires=0,
              groupe_textes=0)


def test_tranches_du_degrade():
    assert DG.tranche(0.5) == 5 and DG.tranche(0.4999) == 4 and DG.tranche(1.0) == 9 and DG.tranche(0.0) == 0
    assert DG.tranche(0.3) == 3                      # 0,3 n'est pas compté dans la tranche 20–29 par un arrondi
    assert [DG.classe_longueur(n) for n in (1, 2, 5, 6, 7, 8, 30)] == [0, 1, 4, 5, 5, 6, 6]
    assert DG.panneau(1) == 0 and DG.panneau(2) == 1 and DG.panneau(5) == 2
    assert DG.courbe(1, 2) == 0 and DG.courbe(2, 3) == 1 and DG.courbe(3, 2) == 2
    assert DG.bande_jug(0.5) == 3 and DG.bande_jug(0.49) == 2 and DG.bande_jug(0.7) == 5


def test_numeroter_un_groupe_par_forme_et_partie():
    cl = [paire(0, 1, F, "c d", [(2, 1, 2)]), paire(2, 3, F, "c d", [(1, 3, 2)]), paire(1, 4, D, "a", [(0, 0, 1)]),
          paire(5, 6, F, "", [])]
    num = TY.numeroter(cl, "S")
    assert num == {(F, "c d"): "S00001", (D, "a"): "S00002"}         # le plus grand groupe (en textes) d'abord
    assert [c.groupe for c in cl] == ["S00001", "S00001", "S00002", ""]
    assert (cl[0].groupe_paires, cl[0].groupe_textes) == (2, 4)


def _textes(*phrases):
    return [NS(forms=p.split(), refs=[f"1:{k + 1}"]) for k, p in enumerate(phrases)]


def test_fiche_debut_commun_et_cadre():
    T = _textes("a b c", "a b d e", "a b f", "x c y", "x d d y", "a z")
    cl = [paire(0, 1, D, "a b", [(0, 0, 2)]), paire(1, 2, D, "a b", [(0, 0, 2)]), paire(0, 2, D, "a b", [(0, 0, 2)]),
          paire(3, 4, CADRE, "x … y", [(0, 0, 1), (2, 3, 1)], "discontinue · mot"),
          paire(0, 5, D, "a", [(0, 0, 1)])]
    TY.numeroter(cl, "S")
    rb = {"c": ("r1", "c"), "d": ("r1", "d"), "f": ("r2", "f")}
    ps = {p.partie: p for p in PA.parties(T, cl, {0: [("1:1", True)], 2: [("1:3", False)]}, {"a b": 7}, rb)}
    ab = ps["a b"]
    assert ab.textes == 3 and len(ab.paires) == 3 and ab.formule == 7
    (c,) = ab.cases                                    # début commun : une case, le mot après
    assert c.sorte == "après" and c.remplissages == {"c": 1, "d": 1, "f": 1}
    assert c.couples == 6 and c.meme_racine == 2       # c et d ont la même racine
    assert ab.places == {"début": 3} and ab.cloture_textes == 0
    # le cadre : une case entre les deux morceaux, et ses morceaux
    xy = ps["x … y"]
    (k,) = xy.cases
    assert k.sorte == "cadre" and k.remplissages == {"c": 1, "d d": 1}
    assert xy.places == {"tout le texte": 2} and xy.cloture_textes == 2
    assert [g for _, g in xy.morceaux] == [None, None]
    # l'arbre : « a b » prolonge « a » (même début)
    assert ab.parent == ps["a"].groupe and ps["a"].enfants == [ab.groupe]
    assert ps["a"].places == {"début": 2} and ps["a"].formule is None


def test_place_et_bord():
    assert PA.place([(0, 3)], 3) == "tout le texte"
    assert PA.place([(0, 2)], 4) == "début" and PA.place([(2, 2)], 4) == "fin" and PA.place([(1, 1)], 4) == "milieu"
    T = _textes("u a b", "a b v")
    cl = [paire(0, 1, M, "a b", [(1, 0, 2)])]
    TY.numeroter(cl, "S")
    (p,) = PA.parties(T, cl, {}, {}, {})
    av, ap = p.cases
    assert av.remplissages == {"u": 1, CA.BORD: 1} and ap.remplissages == {CA.BORD: 1, "v": 1}

"""M-60 : un groupe par forme et contenu identique, sans proche en proche ; l'emboîtement des groupes."""

from types import SimpleNamespace as NS

from etude import contenus as CO


def mots(*ws):
    return [NS(form=w) for w in ws]


def test_contenu_ordre_et_croisee():
    A = mots("a", "b", "c", "d", "e")
    f = NS(blocs=[(0, 0, 2), (3, 4, 2)], parallele=True)
    assert CO.contenu(A, f) == "a b … d e"
    assert CO.contenu(A, NS(blocs=[], parallele=True)) == ""
    # croisée : le même contenu dans les deux sens de la paire
    g_ab = NS(blocs=[(0, 3, 1), (2, 0, 1)], parallele=False)     # dans A : a puis c ; dans B : c puis a
    B = mots("c", "x", "y", "a")
    g_ba = NS(blocs=[(0, 2, 1), (3, 0, 1)], parallele=False)     # dans B : c puis a ; dans A : a puis c
    assert CO.contenu(A, g_ab) == CO.contenu(B, g_ba) == "a … c"


def test_grouper_sans_proche_en_proche():
    g = CO.grouper([("fin", "x y", "A", "B"), ("fin", "x y", "C", "D"), ("début", "u v", "B", "E")])
    assert g[("fin", "x y")]["paires"] == 2 and g[("fin", "x y")]["textes"] == {"A", "B", "C", "D"}
    assert g[("début", "u v")]["textes"] == {"B", "E"}          # B est dans deux groupes, A et E restent séparés


def test_parent_du_cote_fixe():
    F, D, M = CO.CONTINUES[1], CO.CONTINUES[0], CO.CONTINUES[2]
    cles = {(F, "c d"), (F, "a b c d"), (D, "a b"), (M, "b c")}
    assert CO.parent(F, "a b c d", cles) == "c d"               # même fin
    assert CO.parent(F, "a b", cles) is None
    assert CO.parent(D, "a b c", cles) == "a b"                 # même début
    assert CO.parent(M, "a b c d", cles) == "b c"               # inclus
    assert CO.parent("cadre x ▢ y", "a … d", cles) is None
    prof, par = CO.profondeurs({k: {} for k in cles | {(F, "d")}})
    assert prof[(F, "a b c d")] == 2 and par[(F, "c d")] == "d"

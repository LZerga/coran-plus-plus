"""M-118 : les pages n'ont plus de graphiques ; les tableaux, le texte et les arbres de suites restent."""

from etude import pages


def test_graphique_legende_et_titre_vide():
    g = pages.barres(["a", "b"], [("n", [1, 2], "red")], "titre")
    h = pages.sans_graphiques(f"<h2>1. Vide</h2>\n{g}\n<h2>2. Plein</h2>{g}<p>texte</p><h3>Garde</h3><table></table>")
    assert "<svg" not in h and "width:10px" not in h and "class='wrap'" not in h
    assert "1. Vide" not in h and "<h2>2. Plein</h2><p>texte</p><h3>Garde</h3><table></table>" in h


def test_ce_qui_reste():
    arbre = "<div class='wrap'><svg class='arb' width='2'><text>x</text></svg></div>"
    assert pages.sans_graphiques(arbre) == arbre
    assert pages.sans_graphiques("<td><span class='bt' style='width:9px'></span> 12 textes</td>") == "<td>12 textes</td>"
    titres = "<h2>A</h2> <h3>B</h3><p>x</p>"
    assert pages.sans_graphiques(titres) == titres

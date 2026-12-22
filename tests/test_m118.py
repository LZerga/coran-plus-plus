"""M-118, M-119 : les pages n'ont plus de graphiques en colonnes ; les autres dessins, les tableaux et le texte restent."""

from etude import pages


def test_colonnes_legende_et_titre_vide():
    g = pages.barres(["a", "b"], [("n", [1, 2], "red")], "titre")
    h = pages.sans_batiments(f"<h2>1. Vide</h2>\n{g}\n<h2>2. Plein</h2>{g}<p>texte</p><h3>Garde</h3><table></table>")
    assert "<svg" not in h and "width:10px" not in h and "class='wrap'" not in h
    assert "1. Vide" not in h and "<h2>2. Plein</h2><p>texte</p><h3>Garde</h3><table></table>" in h


def test_ce_qui_reste():
    for x in ("<div class='wrap'><svg class='arb' width='2'><text>x</text></svg></div>",
              "<div class='wrap'><svg class='chart'><circle r='6'/></svg></div>",
              "<td><span class='bt' style='width:9px'></span> 12 textes</td>",
              "<h2>A</h2> <h3>B</h3><p>x</p>"):
        assert pages.sans_batiments(x) == x


def test_les_vrais_dessins():
    from etude import pages_couverture as PC, validation as VA
    pile = PC._pile("Les cases", {c: 1 for c, _ in PC.CATS}, len(PC.CATS))
    points = VA.intervalles(["a"], [.5], [(.3, .7)], "Part")
    assert pages.sans_batiments(pile) == pile and pages.sans_batiments(points) == points

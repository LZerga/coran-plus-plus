"""Étape 7 : surgénération et prédiction (M-29). Tests fixés avant le calcul."""

from etude import surgeneration as SG


def test_compter_permises():
    valeurs = {"x": {"a", "b"}, "y": {"c", "d"}, "z": {"e", "f", "g"}}
    assert SG.compter_permises(valeurs, {}) == 12                              # rien de lié : tout est permis
    couples = {("x", "y"): {("a", "c"), ("b", "d")}}
    assert SG.compter_permises(valeurs, couples) == 2 * 3                      # x et y liés : 2 couples, z libre
    couples[("y", "z")] = {("c", "e"), ("d", "e"), ("d", "f")}
    assert SG.compter_permises(valeurs, couples) == 1 + 2                      # (a,c,e) ; (b,d,e), (b,d,f)


def test_binomial():
    assert SG._binomial_deux_cotes(5, 10) == 1.0
    assert SG._binomial_deux_cotes(0, 10) < 0.01

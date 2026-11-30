"""Second moteur, deuxième pas (M-53) : les cases et leurs ensembles."""

import collections

import pytest

from etude import cases as CA

# forme -> (racine, base)
RB = {"a1": ("r", "a"), "a2": ("r", "a"), "b1": ("r", "b"), "c1": ("s", "c"), "d1": ("t", "d"), "h": (None, "h")}


def _case(rem, sorte="cadre"):
    return CA.mesurer(CA.Case(sorte, "x … y", sum(rem.values()), collections.Counter(rem)), RB)


def test_ranger():
    assert CA.ranger("a1", RB) == ("racine", "r", "a")
    assert CA.ranger("h", RB)[0] == CA.SANS and CA.ranger("inconnu", RB)[0] == CA.SANS
    assert CA.ranger("a1 h", RB)[0] == CA.PLUSIEURS and CA.ranger("⟨fin⟩", RB)[0] == CA.BORD


def test_mesurer_et_genres():
    c = _case({"a1": 2, "a2": 1, "b1": 1, "c1": 1, "h": 3, "a1 h": 1})
    assert sum(c.a_racine.values()) == 5 and c.autres[CA.SANS] == 3 and c.autres[CA.PLUSIEURS] == 1
    # couples pondérés de formes différentes : 5² − (4 + 1 + 1 + 1) = 18 ; même racine r : 4² − 6 = 10 ; même base a : 3² − 5 = 4
    assert (c.couples, c.meme_racine, c.meme_sigha) == (18, 10, 4)
    assert c.dominante == ("r", pytest.approx(0.8)) and c.genre == "un ensemble dominant"
    assert _case({"a1": 3, "b1": 2}).genre == "un seul ensemble"
    assert _case({"a1": 1, "c1": 1, "d1": 1}).genre == "dispersée"
    assert _case({"a1": 4, "h": 2}).genre == "pas assez"


def test_controle_reproductible_et_hasard_plus_bas():
    cs = [_case({"a1": 3, "b1": 3}), _case({"c1": 5}), _case({"a1": 2, "c1": 2}), _case({"b1": 4, "a2": 1}, "après")]
    for c in cs[:3]:
        c.sorte = "cadre"
    k1, k2 = CA.controle(cs, RB, tirages=50, graine=1), CA.controle(cs, RB, tirages=50, graine=1)
    assert k1 == k2 and set(k1) == {"cadre", "formule"}
    obs = sum(c.meme_racine for c in cs[:3]) / sum(c.couples for c in cs[:3])
    assert k1["cadre"]["part_meme_racine"] == pytest.approx(obs)
    assert 0 <= k1["cadre"]["hasard_part_moyenne"] <= 1 and 0 < k1["cadre"]["p_part"] <= 1


def test_table_et_resume():
    cs = [_case({"a1": 3, "b1": 2}), _case({"a1": 1, "c1": 1, "d1": 1}, "avant")]
    s = CA.resume(cs, 0)
    assert s["cadre"]["genres"]["un seul ensemble"] == 1 and s["formule"]["genres"]["dispersée"] == 1
    d = CA.table(cs)
    assert list(d["genre"]) == ["un seul ensemble", "dispersée"] and d.loc[0, "part_meme_racine"] == 1.0

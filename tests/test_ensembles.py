"""Second moteur, premier pas (M-52) : l'ensemble des صيغ de chaque racine."""

import collections

import pandas as pd
import pytest

from etude import ensembles as EN


def _units():
    # racine r1 : base b1 (formes f1 ×6, f1p ×2), base b2 (forme f2 ×2) ; racine r2 : une base ; une case sans racine
    rows = ([("f1", "b1", "r1", 1)] * 6 + [("f1p", "b1", "r1", 2)] * 2 + [("f2", "b2", "r1", 3)] * 2
            + [("g", "c", "r2", 1)] * 3 + [("h", "h", None, 1)])
    return pd.DataFrame([{"form": f, "base": b, "root": r, "sura": s, "kind": "root" if r else "harf"}
                         for f, b, r, s in rows])


def test_ensemble_et_attendu():
    ens, bd = EN.ensembles(_units())
    assert set(ens) == {"r1", "r2"}
    R = ens["r1"]
    assert R.occurrences == 10 and [s.affichage for s in R.sigha] == ["f1", "f2"]
    assert R.sigha[0].formes == collections.Counter({"f1": 6, "f1p": 2}) and R.sigha[0].sourates == {1, 2}
    # même صيغة : (8² − 6² − 2²) = 24 ; formes différentes : 10² − (36 + 4 + 4) = 56
    assert R.attendu_meme == pytest.approx(24 / 56)
    assert ens["r2"].attendu_meme is None and ens["r2"].pour_80 == 1
    assert R.pour_80 == 1 and R.part_dominante == pytest.approx(0.8)


def test_substitutions_rangees_dans_l_ensemble():
    ens, bd = EN.ensembles(_units())
    t = [{"forme_1": "f1p", "forme_2": "f1", "nature": "base", "racine": "r1", "paires": "7", "exemples": "1:1/2:2"},
         {"forme_1": "f2", "forme_2": "f1", "nature": "racine", "racine": "r1", "paires": "5", "exemples": "1:2/3:3"},
         {"forme_1": "x", "forme_2": "f1", "nature": "racine", "racine": "r1", "paires": "1", "exemples": ""},
         {"forme_1": "a", "forme_2": "b", "nature": "base", "racine": "", "paires": "9", "exemples": ""}]
    c = EN.substitutions(ens, bd, t)
    R = ens["r1"]
    assert (R.paires, R.paires_meme, R.mobilisees) == (12, 7, 2)
    assert c["paires"] == 12 and c["inconnues"] == 1 and c["nature_differe"] == 0
    assert [x["meme"] for x in R.couples] == [True, False] and R.couples[0]["sigha"] == ["f1"]
    assert R.q is not None                      # au moins 10 paires : comparée à l'attendu
    EN.substitutions(ens, bd, [])               # un second passage remet tout à zéro
    assert ens["r1"].paires == 0 and ens["r1"].q is None and ens["r1"].couples == []


def test_binom_et_bh():
    assert EN.binom_p(5, 10, 0.5) == pytest.approx(1.0)
    assert EN.binom_p(10, 10, 0.5) == pytest.approx(2 / 1024)
    assert EN.bh([0.01, 0.04, 0.5]) == pytest.approx([0.03, 0.06, 0.5])


def test_vrai_coran_et_limites():
    from etude import corpus as C
    ens, bd = EN.ensembles(C.load())
    s = EN.resume(ens)
    assert s["racines"] > 1500 and s["sigha"] >= s["racines"] and s["formes"] >= s["sigha"]
    assert sum(s["par_sigha"].values()) == s["racines"] == sum(s["par_bases"].values())
    assert s["bases"] <= s["sigha"] == s["formes"]          # M-102 : les صيغ sont les formes écrites, la base les regroupe
    assert all(R.attendu_meme is None or 0 <= R.attendu_meme <= 1 for R in ens.values())
    assert EN.coupures_ta(ens) > 0              # limite connue, signalée sur la page

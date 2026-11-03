"""Tests of what remains of the closing, inside the Quran (Q52)."""

import collections
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import cloture as K  # noqa: E402
from coranpp2 import corpus as C  # noqa: E402


@pytest.fixture(scope="module")
def u():
    return C.load()


def test_chain_leaves_the_verse_out():
    # a context seen only once tells nothing: the score must not reward it
    rows = [{"cls": c, "ctx": i} for i, c in enumerate("abcdefgh")]
    sc = K._chain_scores(rows, [("ctx", lambda r: r["ctx"])], sorted("abcdefgh"))
    assert np.allclose(sc["ctx"], sc["fréquences"])


def test_chain_rewards_a_repeated_context():
    rows = [{"cls": "a", "ctx": 1}] * 10 + [{"cls": "b", "ctx": 2}] * 10
    sc = K._chain_scores(rows, [("ctx", lambda r: r["ctx"])], ["a", "b"])
    assert np.log2(sc["ctx"]).mean() > np.log2(sc["fréquences"]).mean() + 0.5


def test_entropy():
    assert K._entropy(collections.Counter("aabb")) == 1.0
    assert K._entropy(collections.Counter("aaaa")) == 0.0


def test_units_before_tell_the_closing_and_the_control_removes_it(u):
    d = K.decompose(u, np.random.default_rng(1), shuffles=3)
    assert d["bits"]["1 unité avant"] > d["bits"]["fréquences"] + 2
    assert d["null"]["1 unité avant"] < d["null"]["fréquences"]
    assert d["bits"]["3 unités avant"] >= d["bits"]["1 unité avant"]


def test_root_laws_only_tighten(u):
    r = K.root_laws(u, np.random.default_rng(2), min_verses=60, draws=60)
    by = {x["root"]: x for x in r["table"]}
    assert by["كثر"]["top"][0][0] == "يَعْلَمُون"
    assert by["كثر"]["gain"] > 0.5
    assert np.median([x["gain"] for x in r["table"]]) > 0


def test_formula_and_rhyme_complement_each_other(u):
    r = K.two_ways(u, np.random.default_rng(3), n_perm=50)
    assert r["told_vs_not"]["diff"] < -0.1
    assert r["told_vs_not_share"]["diff"] < -0.03
    assert abs(sum(r["both"].values()) - 1) < 1e-9


def test_open_closings_compare_two_groups(u):
    r = K.open_closings(u, np.random.default_rng(4), n_perm=50)
    by = {x["feature"]: x for x in r["features"]}
    assert r["n_free"] > 100 and r["n_told"] > 100
    assert by["parallel"]["free"] < by["parallel"]["told"]
    assert by["on_rhyme"]["free"] > by["on_rhyme"]["told"]


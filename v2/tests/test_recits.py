"""Tests of the parallel passages and of the rhyme of the closings (Q49)."""

import collections
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import recits as RC  # noqa: E402
from coranpp2 import windows as W  # noqa: E402


@pytest.fixture(scope="module")
def ctx():
    u = C.load()
    uu = u[~u.basmala]
    vf = {(s, a): list(g.form) for (s, a), g in uu.groupby(["sura", "aya"], sort=False)}
    vr = RC.verse_rhymes(u)
    return {"u": u, "vf": vf, "vr": vr, "sr": RC.sura_rhymes(vr), "cands": W.candidate_pairs(vf)}


def test_rhyme_key():
    assert RC.rhyme("يَعْلَمُونَ") == RC.rhyme("ٱلْعَٰلَمِينَ") == "ي/و+ن"
    assert RC.rhyme("عَلِيمٌ") != RC.rhyme("قَدِيرٌ")
    assert RC.rhyme("حَكِيمًا") == "·+ا"


def test_dominant_leaves_the_verse_out():
    c = collections.Counter({"a": 2, "b": 2})
    assert RC.dominant(c, "a") == "b"


def test_known_narratives_form_blocks(ctx):
    blks = {(b.a, b.b) for b in RC.blocks(ctx["cands"])}
    assert ((15, 28, 40), (38, 71, 83)) in blks          # إبليس
    assert ((7, 106, 111), (26, 31, 36)) in blks         # موسى وفرعون


def test_blocks_never_overlap_themselves(ctx):
    for b in RC.blocks(ctx["cands"]):
        (sa, a0, a1), (sb, b0, b1) = b.a, b.b
        assert sa != sb or a1 < b0 or b1 < a0


def test_closing_follows_the_rhyme(ctx):
    r = RC.frame_end(ctx["cands"], ctx["vf"], ctx["vr"], ctx["sr"], np.random.default_rng(1))
    same, diff = r["counts"]["same"], r["counts"]["diff"]
    assert diff[0] / diff[1] > same[0] / same[1] + 0.1
    assert r["by_sura_pair"]["p"] < 0.01


def test_rhyme_dose_runs_on_window_rows(ctx):
    rows = [{"a": f"{s_}:1", "b": f"{s_ + 1}:1", "position": ("clôture", "ouverture", "milieu")[s_ % 3]} for s_ in range(2, 62)]
    d = RC.rhyme_dose(rows, ctx["u"], np.random.default_rng(3))
    assert [g["label"] for g in d["groups"]] == ["faible", "moyenne", "forte"]
    assert sum(g["n"] for g in d["groups"]) == len(rows)


"""Tests of the free-window minimal variations (Q48)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import pairs as P  # noqa: E402
from coranpp2 import windows as W  # noqa: E402


@pytest.fixture(scope="module")
def u_all():
    return C.load()


@pytest.fixture(scope="module")
def ve():
    u = C.load()
    u = u[~u.basmala]
    return {(s, a): P.els_from(g) for (s, a), g in u.groupby(["sura", "aya"], sort=False)}


def found(ve, va, vb):
    out = []
    for w in W.windows(ve[va], ve[vb], va, vb, P):
        g = w.gaps[0]
        out.append((" ".join(e.form for e in ve[va][g.a[0]:g.a[1]]), " ".join(e.form for e in ve[vb][g.b[0]:g.b[1]]),
                    " ".join(W.opname(o) for o in g.ops), g.edge))
    return out


def test_anchors_and_chain():
    a = "x y z q r s".split()
    b = "y z w q r t".split()
    assert W.anchors(a, b) == [(1, 0, 2), (3, 3, 2)]
    assert W.chain([(0, 5, 3), (1, 0, 2), (3, 3, 2)]) == [(1, 0, 2), (3, 3, 2)]


def test_insertion_inside_shared_context(ve):
    # يذبحون / ويذبحون (2:49 / 14:6), هو added (3:51 / 43:64)
    assert ("", "و", "O1", "") in found(ve, (2, 49), (14, 6))
    assert ("", "هُو", "O1", "") in found(ve, (3, 51), (43, 64))


def test_inversion_found(ve):
    assert any("O3" in ops for _, _, ops, _ in found(ve, (2, 62), (5, 69)))


def test_parallel_ending_on_a_variant_of_the_same_word(ve):
    # بغير الحق / بغير حق : the parallel stops, the frontier unit is the same base (E1)
    assert ("ٱلْحَقّ", "حَقّ", "O2-E1", "ouvert") in found(ve, (2, 61), (3, 21))


def test_open_windows_only_on_related_words(ve):
    for va, vb in [((2, 61), (3, 21)), ((2, 80), (3, 24)), ((2, 49), (14, 6)), ((10, 106), (39, 38))]:
        for w in W.windows(ve[va], ve[vb], va, vb, P):
            if w.gaps[0].edge == "ouvert":
                assert 1 <= w.gaps[0].ops[0].code <= 3


def test_windows_need_shared_context(ve):
    for va, vb in [((2, 58), (7, 161)), ((2, 136), (3, 84))]:
        for w in W.windows(ve[va], ve[vb], va, vb, P):
            assert w.common >= W.MIN_COMMON
            assert w.common >= 0.6 * max(w.a[1] - w.a[0], w.b[1] - w.b[0])
            assert w.n_ops <= W.MAX_OPS


def test_arbitrary_chunks_remove_the_asymmetry(u_all):
    c = W.chunks_control(u_all, P)
    assert c["verses"]["close"] > 1.5 * c["verses"]["open"]
    assert 0.7 < c["chunks"]["close"] / c["chunks"]["open"] < 1.4
    assert c["d_close"] > 0 > c["d_open"]

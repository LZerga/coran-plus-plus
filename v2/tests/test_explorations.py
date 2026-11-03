"""Tests of the order laws, operators, closing and identity experiments (Q50–Q53)."""

import collections
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import cloture as K  # noqa: E402
from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import foncteur as Fo  # noqa: E402
from coranpp2 import identite as I  # noqa: E402
from coranpp2 import ordre as O  # noqa: E402


@pytest.fixture(scope="module")
def u():
    return C.load()


@pytest.fixture(scope="module")
def segs(u):
    return O.segment_keys(u)


@pytest.fixture(scope="module")
def prof(u):
    return Fo.profiles(u)


def test_binomial_and_bh():
    assert O._binom_p(5, 10) == 1.0
    assert abs(O._binom_p(10, 10) - 2 * 0.5 ** 10) < 1e-12
    assert O._bh([0.01, 0.04, 0.5]) == [0.03, 0.06, 0.5]


def test_coordination_known_orders(u):
    c = O.coordinated(u, set())
    by = {(r["first"], r["second"]): r for r in c["pairs"]}
    assert by[("سمو", "أرض")]["share"] > 0.95
    assert by[("أمن", "عمل")]["k"] == by[("أمن", "عمل")]["n"]
    # 20:70 is the exception of موسى و هارون
    pair = by[("اسم:مُوسَى", "اسم:هَٰرُون")]
    assert any((s, a) == (20, 70) for _, _, s, a in pair["exc"])
    assert c["fixed"] > 10 * c["expected_fixed"]


def test_order_table_is_on_distinct_texts(u, segs):
    assert len(segs) == 9567
    rows = O.order_table(segs)
    assert all(r["k"] >= r["n"] - r["k"] for r in rows)


def test_hierarchy_has_few_cycles(segs):
    rows = O.order_table(segs)
    tr = O.transitivity(rows, np.random.default_rng(1), n_perm=50)
    assert tr["cyclic_share"] < 0.05 < tr["null_cyclic_share"]


def test_exclusions_are_real_on_every_segment(u):
    uu = u[~u.basmala]
    sets = [set(g.root.dropna()) for _, g in uu.groupby("seg_souple")]
    for a, b in [("حسن", "علم"), ("سمو", "هدي"), ("خلق", "رسل")]:
        assert sum(a in s and b in s for s in sets) == 0
        assert sum(a in s for s in sets) > 100


def test_exclusions_control_finds_nothing(segs):
    x = O.exclusions(segs, np.random.default_rng(2))
    assert len(x["exclusions"]) >= 1 and x["false_exclusions"] == 0


def test_operator_labels():
    def p(feats, tag="V", base="b"):
        return {"feats": feats, "tag": tag, "base": base, "has_pron": False, "root": "r", "form": feats, "n": 1, "ctx": []}
    assert Fo.operator_of(p("PERF|VF:1|3MS"), p("IMPF|VF:1|3MS")) == "ماض → مضارع"
    assert Fo.operator_of(p("IMPF|VF:1|3MS"), p("PERF|VF:1|3MS")) is None
    assert Fo.operator_of(p("PERF|VF:1|3MS"), p("PERF|VF:1|3MP")) == "مفرد → جمع (فعل)"
    assert Fo.operator_of(p("PERF|VF:1|3MP"), p("PERF|VF:1|2MP")) == "غائب → مخاطب"
    assert Fo.operator_of(p("M|INDEF|NOM", "N"), p("DET|M|NOM", "N")) == "نكرة → معرفة"


def test_world_of_rule_differs_from_the_text(prof):
    rng = np.random.default_rng(3)
    real = {r["op"]: r for r in Fo.own_vs_common(prof, rng, which=1, splits=4)}
    rule = {r["op"]: r for r in Fo.own_vs_common(prof, rng, which=1, splits=4, world_of_rule=True)}
    op = "نكرة → معرفة"
    assert real[op]["within"] > 10 * real[op]["between"]
    assert rule[op]["within"] < real[op]["within"] / 3      # no root identity left
    assert real[op]["common"] < rule[op]["common"]


def test_gain_of_a_true_operator():
    # toy world: every root moves along the same axis, so the operator helps on held-out roots
    rng = np.random.default_rng(4)
    F = rng.random((30, 6))
    G = F + np.array([3, 0, 0, 0, 0, 0.0])
    assert Fo._gain(F, G).mean() > 0


def test_closing_rows_and_echo(u):
    rows = K.verses(u)
    assert len({r["v"] for r in rows}) == len(rows)
    assert len({(r["sura"], r["close"], r["prev"], tuple(sorted(r["body"]))) for r in rows}) > 5000
    e = K.echo(rows, np.random.default_rng(5), n_perm=50)
    assert e["obs"] > 2 * e["null"]


def test_mantel_detects_identical_and_ignores_noise():
    rng = np.random.default_rng(6)
    A = rng.random((30, 30))
    A = (A + A.T) / 2
    assert I.mantel(A, A, rng, n_perm=50)["r"] > 0.99
    B = rng.random((30, 30))
    B = (B + B.T) / 2
    assert I.mantel(A, B, rng, n_perm=50)["p"] > 0.01


def test_letter_relations():
    rel = I.letter_relations(["قلب", "قبل", "قدر", "عمل"])
    assert (0, 1) in rel["mêmes lettres, autre ordre"]
    assert collections.Counter(len(v) > 0 for v in rel.values())[True] >= 1


def test_exclusions_meet_across_a_pause(u):
    r = O.exclusions_in_verses(u, [("حسن", "علم")])[0]
    assert r["same_verse"] > 0 and r["same_verse"] < r["expected"]


def test_thin_parallels_keeps_no_shared_run(u):
    rows = K.verses(u)
    sub = K.thin_parallels(rows, np.random.default_rng(7), run=5)
    seen = set()
    for r in sub:
        grams = {tuple(r["forms"][i:i + 5]) for i in range(len(r["forms"]) - 4)}
        assert not (grams & seen)
        seen |= grams


def test_sura_map_length_goes_with_recurrence(u):
    m = K.sura_map(u, np.random.default_rng(8), n_perm=100)
    assert m["rho"] > 0.5


def test_pause_is_a_real_boundary(u):
    from coranpp2 import pause as PA
    r = PA.analyse(u, np.random.default_rng(9), draws=10)
    first = r["by_distance"][0]
    assert first["cross"] < first["cross_null"] < first["inside"] + 0.2
    assert first["cross"] < 0.7 * first["inside"]


def test_scale_of_the_pause_marks(u):
    from coranpp2 import pause as PA
    r = PA.scale(u, np.random.default_rng(10), boots=5, boots_matched=3)
    by = {x["mark"]: x for x in r["rows"]}
    assert by["sans signe"]["effect"] == 0
    assert by["fin de verset"]["effect"] < by["qala"]["effect"] < 0
    assert abs(by["sala"]["effect"] - by["qala"]["effect"]) < 0.05
    assert r["matched"][0]["diff"] < -0.2
    assert r["matched"][0]["raw"] < r["matched"][0]["diff"]


def test_dimensions_of_a_form():
    from coranpp2 import choix as X
    assert X.dims("IMPF|VF:1|ROOT:قدر|3MS|MOOD:IND", "V") == {"nature": "verbe", "temps": "IMPF", "voix": "actif", "wazn": "VF:1", "personne": "3", "nombre": "S"}
    assert X.dims("DET|ROOT:كفر|MP|GEN|ACT_PCPL", "N")["nombre"] == "P"
    assert X.dims("DET|ROOT:كفر|MP|GEN|ACT_PCPL", "N")["défini"] == "défini"
    # a preposition is not a plural, a suffixed pronoun is not the number of the noun
    assert X.dims("P|PREF|LEM:ل|ROOT:قوم|LEM:قَوْم|M|GEN", "N")["nombre"] == "S"
    assert X.dims("DET|PREF|LEM:ال|ROOT:أرض|LEM:أَرْض|F|GEN", "N")["défini"] == "défini"
    assert X.dims("ROOT:كتب|LEM:كِتَاب|M|GEN|PRON|SUFF|3MP", "N")["nombre"] == "S"
    assert "défini" not in X.dims("PN|ROOT:أله|LEM:اللَّه|NOM", "N", closed=True)
    assert "nombre" not in X.dims("LOC|ROOT:عند|LEM:عِند|ACC", "N", closed=True)
    from coranpp2 import identite as I
    assert "IMPV" not in I.formal_vector("IMPV|PREF|LEM:ل|IMPF|VF:1|ROOT:صوم|3MS|MOOD:JUS", "V", False)
    noun = I.formal_vector("DET|PREF|LEM:ال|ROOT:كتب|M|GEN", "N", False)
    assert "DET" in noun and "nS" in noun
    assert "nP" not in I.formal_vector("P|PREF|LEM:ل|ROOT:كتب|M|GEN|PRON|SUFF|3MP", "N", True)


def test_form_choices_are_real_and_the_control_is_empty(u):
    from coranpp2 import choix as X
    toks = X.only_open(X.tokens(u))
    r = X.scan(toks)
    found = {(x["root"], x["dim"], x["value"]) for x in r["forbidden"]}
    assert ("جيأ", "temps", "IMPF") in found
    assert ("أرض", "nombre", "P") in found
    assert ("كون", "voix", "passif") in found
    assert not any(x["root"] == "أله" and x["value"] == "sans ال" and x["n"] > 500 for x in r["obliged"])  # الله is closed
    n = X.scan(X.shuffled(toks, np.random.default_rng(11)))
    assert len(n["forbidden"]) == 0 and len(n["obliged"]) == 0 and n["sig"] < 10


def test_form_preferences_repeat_between_groups_of_suras(u):
    from coranpp2 import choix as X
    s = X.split_half(X.only_open(X.tokens(u)), np.random.default_rng(12), splits=3)
    assert min(x["r"] for x in s) > 0.5
    assert max(x["null"] for x in s) < 0.2


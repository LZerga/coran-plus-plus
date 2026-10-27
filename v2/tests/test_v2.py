"""Tests of the v2 rebuild. Run: .venv/Scripts/python.exe -m pytest v2/tests -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import families as F  # noqa: E402
from coranpp2 import matrix as M  # noqa: E402
from coranpp2 import pairs as P  # noqa: E402
from coranpp2 import text as T  # noqa: E402
from coranpp2 import variations as V  # noqa: E402
from coranpp2.refs import pick, pivot_index  # noqa: E402


@pytest.fixture(scope="module")
def u():
    return C.load()


def test_text_is_never_changed(u):
    # concatenating the units of each word gives back the Tanzil word exactly
    raw = {f"{w.sura}:{w.aya}:{w.pos}": w.raw for w in C.read_tanzil()}
    joined = u.assign(w=u.ref.str.rstrip("ab")).groupby("w", sort=False).raw.apply("".join)
    assert len(joined) == len(raw)
    assert all(joined[k] == raw[k] for k in raw)


def test_counts(u):
    assert len(u) == 87416
    assert (u.part == 1).sum() == 9535               # six kinds of detached waw (Q20)
    assert u[~u.basmala].seg_souple.nunique() == 10515
    assert u[~u.basmala].seg_strict.nunique() == 6861
    assert u[~u.basmala].seg_aya.nunique() == 6236
    assert all(not T.unknown(t) for t in u.raw)


def test_yaqdir_twelve_verses(u):  # D-02
    y = u[u.form == "يَقْدِر"]
    assert sorted({f"{s}:{a}" for s, a in zip(y.sura, y.aya)}) == sorted(
        ["13:26", "16:75", "16:76", "17:30", "28:82", "29:62", "30:37", "34:36", "34:39", "39:52", "42:12", "90:5"])


def test_form_rules(u):
    f = dict(zip(u.ref, u.form))
    assert f["2:10:2"] == "قُلُوبهم"          # case vowel and vowel after ه left out (D-04, Q42)
    assert f["2:6:5"] == "عَلَيهم"             # sukun of the particle before the pronoun left out
    # person and gender vowels are kept (the old base merged كُنتَ and كُنتُ)
    forms = set(u.form)
    assert "كُنتَ" in forms and "كُنتُ" in forms
    assert "رَبّكَ" in forms and "رَبّكِ" in forms
    # Q42: قُلُوبُهُمْ and قُلُوبِهِمْ are one form
    assert not any(x in forms for x in ("قُلُوبُهُم", "قُلُوبِهِم"))


CASES = [("34:39:1-11", "34:36:1-8", ["R1"]), ("34:36:1-8", "17:30:1-7", ["R1", "R2"]),
         ("14:18:13-18", "2:264:28-33", ["R1"]), ("90:5:1-6", "16:75:4-9", ["R2"]), ("16:75:6-9", "42:12:7-9", ["R2"])]


@pytest.mark.parametrize("a,b,types", CASES)
def test_document_cases(u, a, b, types):  # SPEC §2.11
    A, B = pick(u, a), pick(u, b)
    piv = lambda d: pivot_index(d, "يَقْدِر") if "يَقْدِر" in list(d.form) else pivot_index(d, "يَقْدِرُون")
    r = P.compare(P.els_from(A), P.els_from(B), (piv(A), piv(B)))
    assert r.types == types
    kinds = [(o.kind, o.code) for o in r.ops]
    if a == "34:39:1-11":
        assert ("O1", None) in kinds
    if a == "34:36:1-8":
        assert ("O2", 2) in kinds
    if a == "14:18:13-18":
        assert r.inversions == 1
    if a == "90:5:1-6":
        assert ("O2", 1) in kinds
    if a == "16:75:6-9":
        assert ("O2", 3) in kinds and ("O5", None) in kinds


@pytest.mark.parametrize("scheme", ["souple", "strict", "aya"])
def test_families_reproduce_manual_partition(u, scheme):  # Q43
    occ = F.occurrences(u, "يَقْدِر", scheme)
    tab = F.compare_all(occ)
    F.null_thresholds(tab, u, scheme, k=200)
    fams, iso = F.families(tab)
    got = sorted(sorted(occ[i].label for i in f.members) for f in fams)
    assert got == [["13:26", "17:30", "28:82", "29:62", "30:37", "34:36", "34:39", "39:52", "42:12"], ["16:75", "16:76"]]
    assert [occ[i].label for i in iso] == ["90:5"]


def test_matrix_template_and_implication(u):
    occ = F.occurrences(u, "يَقْدِر")
    tab = F.compare_all(occ)
    F.null_thresholds(tab, u, k=200)
    fams, _ = F.families(tab)
    m = M.build(tab, fams[0].members)
    t = M.template(m)
    # compared on the skeleton: a typed literal may order shadda and vowel differently
    assert T.skeleton("{ٱلله|ربى|ربك} يبسط ٱلرزق لمن يشاء [من عباده] و يقدر") in T.skeleton(t)
    cons = {(c.kind, c.a, c.b): c for c in M.constraints(m)}
    c = cons[("implication", "لَه", "مِن عِبَاده")]
    assert c.support == 2 and c.status == "ملاحظ"


def test_minimal_variation_example(u):
    segs = V.load_segments(u)
    by = {s.label: s for s in segs if s.label in ("16:11", "16:12")}
    a = [s for s in segs if s.label == "16:11"][-1]
    b = [s for s in segs if s.label == "16:12"][-1]
    r = P.compare(a.els, b.els, None)
    assert len(r.ops) == 2 and {o.code for o in r.ops} == {3, 4}   # لآية/لآيات, يتفكرون/يعقلون
    assert by

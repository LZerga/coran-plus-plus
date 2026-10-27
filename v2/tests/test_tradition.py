"""Tests of the confrontation with the متشابه tradition (Q45)."""

import hashlib
import stat
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import pairs as P  # noqa: E402
from coranpp2 import tradition as TR  # noqa: E402
from coranpp2 import variations as V  # noqa: E402

SHA = {  # as written in data/sources.yaml
    "iskafi": "4c0f88789c7b3a0b2bded2f04788ce1e14c0ce0d5b55913ea7877f9fabcc1e32",
    "kirmani": "dfab41b44e8d602a42884d466123d57fe71b2843ed0ee9875a525561d0c9a312",
    "zubayr": "b78aa7f231986d2968cd7de8814e83362f4060751457177fd85a5db7d75fc050",
}


@pytest.fixture(scope="module")
def ctx():
    u = C.load()
    return {"u": u, "q": TR.quran_index(), "names": TR.sura_names(), "vf": TR.verse_forms(u)}


def test_sources_untouched():
    for b, h in SHA.items():
        p = TR.OPENITI / TR.BOOKS[b]["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h
        assert not p.stat().st_mode & stat.S_IWRITE


def test_key_bridges_the_two_spellings():
    assert TR.key("ٱلَّيْلَ") == TR.key("الليل")
    assert TR.key("ٱلصَّٰبِـِٔينَ") == TR.key("الصابئين")
    assert TR.key("يَٰٓأَيُّهَا") == TR.key("يا") + TR.key("أيها")
    assert TR.key("ٱلسَّمَٰوَٰتِ", True) == TR.key("السماوات", True)
    assert TR.key("ٱلنَّبِيِّـۧنَ", True) == TR.key("النبيين", True)
    assert TR.key("وَبِنِعْمَتِ", True) == TR.key("وبنعمة", True)


def test_sura_names_from_the_source(ctx):
    n = ctx["names"]
    assert n["البقرة"] == 2 and n["آل عمران"] == 3 and n["الأعراف"] == 7 and n["براءة"] == 9


def test_quotation_located(ctx):
    hits, loose = TR.find(ctx["q"], "فبدل الذين ظلموا منهم قولا".split())
    assert {ctx["q"].words[h[0]][:2] for h in hits} == {(7, 162)} and not loose
    # a quotation leaving out the attached conjunction (وَٱلصَّٰبِـِٔينَ)
    hits, _ = TR.find(ctx["q"], "الصابئين والنصارى".split())
    assert (22, 17) in {ctx["q"].words[h[0]][:2] for h in hits}


def test_kirmani_entry_pairs(ctx):
    ents, frs = TR.extract("kirmani", ctx["q"], ctx["names"], ctx["vf"])
    pairs = {(c.a, c.b) for c in TR.cited_pairs("kirmani", frs) if TR.resemble(ctx["vf"][c.a], ctx["vf"][c.b])}
    for p in [((2, 58), (7, 161)), ((2, 61), (3, 21)), ((2, 80), (3, 24)), ((2, 95), (62, 7)), ((2, 49), (14, 6))]:
        assert p in pairs, p
    # an argument verse cited in the same entry is not a parallel (2:61 ~ 6:151, ولا تقتلوا النفس)
    assert ((2, 61), (6, 151)) not in pairs


def test_resemblance_threshold_is_rare_by_chance(ctx):
    vf = ctx["vf"]
    pairs = [((2, 58), (7, 161)), ((3, 21), (4, 155)), ((26, 8), (26, 67))]
    null = TR.run_null(vf, pairs, np.random.default_rng(1), k=4000)
    assert null[3] < 0.03


def test_classification_of_known_pairs(ctx):
    u = ctx["u"]
    segs = V.load_segments(u)
    types, occ = V.segment_types(segs)
    _, mini = V.scan(types)
    tk = {tuple(e.form for e in s.els): i for i, s in enumerate(types)}
    minimal = {(min(m.a, m.b), max(m.a, m.b)): m for m in mini}
    sbv = TR.segment_index(segs, tk)
    # ولن يتمنوه / ولا يتمنونه : found by the scan
    assert TR.classify(((2, 95), (62, 7)), {"kirmani"}, sbv, minimal, P,
                       words_a={(2, 95, w) for w in (1, 2)}, words_b={(62, 7, w) for w in (1, 2)}).status == "minimal"
    # عذاب مهين / عذاب أليم (2:90 / 2:104): one substitution
    m = TR.classify(((2, 90), (2, 104)), {"kirmani"}, sbv, minimal, P)
    assert m.status == "minimal" and m.best_ops == 1

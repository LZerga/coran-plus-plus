"""Tests of the comparison with other Arabic texts (Q44, Q54)."""

import hashlib
import stat
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import langue as L  # noqa: E402


@pytest.fixture(scope="module")
def raw():
    return L.read_all()


@pytest.fixture(scope="module")
def func():
    return L.harf_list(C.load())


def test_control_files_match_the_manifest():
    root = Path(__file__).resolve().parents[2]
    man = yaml.safe_load((root / "data" / "sources.yaml").read_text(encoding="utf-8"))
    src = man["sources"] if isinstance(man, dict) else man
    ctrl = [s for s in src if s["id"].startswith("openiti-ctrl")]
    assert len(ctrl) == 72
    for s in ctrl:
        p = root / s["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == s["sha256"]
        assert not p.stat().st_mode & stat.S_IWRITE


def test_norm_is_the_same_for_all_spellings():
    assert L.norm("السَّمَاوَاتِ وَالأَرْضِ") == L.norm("السماوات والأرض") == ["السماوات", "والارض"]
    assert L.norm("مُوسَى") == ["موسي"]


def test_quran_reading(raw):
    q = raw["coran"]
    assert len(q) == 6236
    # the basmala written before the first verse of a sura is left out, but 1:1 stays
    assert q[0][:2] == ["بسم", "الله"]
    assert q[7][:1] == ["الم"]


def test_every_text_is_large_enough(raw):
    for k, u in raw.items():
        assert sum(len(x) for x in L.split_conjunction(L.distinct(u))) >= L.SAMPLE_WORDS, k


def test_preface_of_the_muwatta_is_left_out(raw):
    text = " ".join(" ".join(u) for u in raw["hadith"][:200])
    assert "المخطوطه" not in text and "الطبعه" not in text


def test_conjunction_rule():
    u = [["والارض", "الارض", "الارض"], ["وجد", "ولد"]]
    s = L.split_conjunction(u)
    assert s[0][:2] == ["و", "الارض"]
    assert s[1] == ["وجد", "ولد"]        # جد and لد are not words of this text


def test_quotations_are_removed():
    q = [["قل", "هو", "الله", "احد", "الله", "الصمد"]]
    keep, n = L.remove_quotations([["قال", "قل", "هو", "الله", "احد", "الله"], ["شعر", "اخر", "تماما", "هنا", "الان", "جدا"]], q)
    assert n == 1 and len(keep) == 1


def test_coordination_counts_on_a_toy_text():
    u = [["ليل", "و", "نهار"]] * 3 + [["نهار", "و", "ليل"]]
    c = L.coordination(u, {"و"})
    assert c["pairs"] == 1 and c["tokens"] == 4 and c["share"] == 0.75


def test_rhyme_key_and_continuity():
    assert L.rhyme_key("يعلمون") == L.rhyme_key("العالمين") == "ي/و+ن"
    assert L.rhyme_key("حكيما") == "·+ا"
    r = L.rhyme_continuity([["يعلمون"]] * 20 + [["قدير"]] * 20, np.random.default_rng(1))
    assert r["obs"] > r["null"]


def test_rechunk_ignores_the_units():
    assert [len(x) for x in L.rechunk([["a"] * 5, ["b"] * 12], size=7)] == [7, 7]


def test_the_rhymed_texts_rhyme(raw):
    rng = np.random.default_rng(2)
    r = {k: L.rhyme_continuity(u, rng)["excess"] for k, u in raw.items()}
    assert min(r["jahili"], r["omeyyade"], r["coran"], r["saj"]) > 0.2
    assert max(r["recit"], r["hadith"], r["adab"]) < 0.1


def test_arbitrary_chunks_remove_the_asymmetry_of_the_quran(raw, func):
    q = L.split_conjunction(L.distinct(raw["coran"]))
    rng = np.random.default_rng(3)
    v = L.variations(L.sample(q, rng), func, rng)
    c = L.variations(L.sample(L.rechunk(q), rng), func, rng)
    assert v["close_open"] > 1.5 and 0.7 < c["close_open"] < 1.4

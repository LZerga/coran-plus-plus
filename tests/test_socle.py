"""Lot 0 : le socle copié de la v2 redonne les chiffres de la v2 (rapport v2, section 5)."""

import pytest

from etude import corpus as C
from etude import variations as V


@pytest.fixture(scope="module")
def souple():
    units = C.load()
    segs = V.load_segments(units, "souple")
    return segs, *V.segment_types(segs)


def test_segments_et_textes_distincts(souple):
    segs, types, _ = souple
    assert len(segs) == 10515   # basmala exclue
    assert len(types) == 9567


def test_variations_minimales(souple):
    _, types, _ = souple
    identical, minimal = V.scan(types)
    assert len(minimal) == 2079
    assert sum(1 for v in minimal if len(v.ops) == 1) == 951


def test_donnees_lues_dans_le_projet():
    from etude.chemins import RAW
    assert (RAW / "tanzil" / "quran-uthmani.txt").exists()

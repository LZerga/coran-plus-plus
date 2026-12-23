"""M-126 : la base commune, lue sur les vrais mots du corpus (l'ordre des signes y est celui du corpus)."""

import pytest

from etude import composition as CO
from etude import inventaire as IN
from etude import pairs as P
from etude.chemins import SORTIES


@pytest.fixture(scope="module")
def mots():
    if not (SORTIES / "tables" / "inventaire_mots.csv").exists():
        pytest.skip("pas d'inventaire")
    inv = IN.lire()
    coupe = CO.unites_coupees()
    return {f: P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])}, inv, coupe


def test_les_mots_du_corpus(mots):
    m, inv, _ = mots
    par_racine = inv[inv["racine"] == "أله"]
    llah = {f for f in par_racine["forme"] if f.endswith(P.LLAH)}
    assert len(llah) >= 7 and len({m[f] for f in llah}) == 1                         # ٱللَّه, لِلَّه, بِٱللَّه, تَٱللَّه…
    assert m[next(iter(llah))] != m[next(f for f in par_racine["forme"] if f not in llah)]
    aya = {f for f, r, b in zip(inv["forme"], inv["racine"], inv["base"]) if r == "أيي" and b[:1] in "\u0621\u0640" and b.endswith("\u0670ت")}
    assert any("\u0640" in f for f in aya) and len({m[f] for f in aya}) == 1         # ءَايَٰت / بِـَٔايَٰت


def test_idempotente_et_jamais_vide(mots):
    m, inv, _ = mots
    for f, r in zip(inv["forme"], inv["racine"]):
        assert m[f] and P.base_commune(f, m[f], r or None) == m[f]


def test_meme_base_seulement_a_meme_racine():
    a = P.El("x", "b", "r", "root", False, False)
    assert P.code(a, P.El("y", "b", "r", "root", False, False)) == 1
    assert P.code(a, P.El("y", "b", "s", "root", False, False)) == 4

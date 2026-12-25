"""M-128 : ce qui reste hors des portes : le compte, l'échelle, les cas lus un par un."""

import pytest

from etude import dehors as D
from etude import pages_dehors as PD
from etude.chemins import SORTIES


@pytest.fixture(scope="module")
def o():
    if not (SORTIES / "tables" / "fiches_souple.csv").exists():
        pytest.skip("pas de porte calculée")
    return D.calculer()


def _lien(o, r, debut="", d="souple"):
    x = o["d"][d]
    return next((x["L"][k], x["liens"][k]) for k in x["dehors"] if r in x["L"][k].refs and debut in x["L"][k].cle)


def test_chaque_texte_une_fois(o):
    for d, x in o["d"].items():
        assert len(x["dehors"]) == len(x["L"]) - len(o["paires"][d]) == sum(x["resume"]["classes"].values())
        assert set(x["liens"]) == set(x["dehors"])
        for k in x["dehors"]:
            l = x["liens"][k]
            assert l.autre != x["L"][k].cle or l.classe == 0
            assert all(i < len(x["L"][k].mots) for i in l.a)
    assert not set(o["versets"]) & {r for d in o["T"] for c in o["paires"][d] for r in o["T"][d][c].refs}


def test_les_liens_sont_vrais(o):
    """Relu sans l'index : une suite est bien une suite des deux côtés, avec les mêmes clés."""
    for d, x in o["d"].items():
        for k in x["dehors"]:
            t, l = x["L"][k], x["liens"][k]
            if l.classe not in (1, 2, 4):
                continue
            a, cle = o["T"][d][l.autre], "rac" if l.classe == 4 else "base"
            assert list(l.a) == list(range(l.a[0], l.a[-1] + 1)) and list(l.b) == list(range(l.b[0], l.b[-1] + 1))
            assert [getattr(t, cle)[i] for i in l.a] == [getattr(a, cle)[i] for i in l.b]
            assert l.part >= 0.5 and not l.frequents
            if l.classe == 1:
                assert len(l.a) == len(t.mots)


@pytest.mark.parametrize("r, autre", [("93:9", "93:10"), ("35:20", "35:21"), ("82:14", "82:13")])
def test_le_meme_moule(o, r, autre):
    _, l = _lien(o, r)
    assert l.classe == 3 and autre in o["T"]["souple"][l.autre].refs


def test_tout_entier(o):
    assert _lien(o, "79:44")[1].classe == 1                                           # إِلَى رَبّكَ مُنتَهَىٰهَا / 53:42
    assert _lien(o, "36:1")[1].classe == 8                                            # يس


def test_un_mot_repete_ne_cache_pas_deux_mots():
    f = lambda t: list(enumerate(t.split()))  # noqa: E731
    assert len({"a b a".split()[i] for i, _ in D._commune(f("a b a"), f("a c a b"))}) == 2
    assert D._commune(f("a b"), f("b a")) == []


def test_la_page(o):
    h = PD.page_dehors(o)
    assert "Ce qui reste dehors" in h and "hasard" not in h.lower()

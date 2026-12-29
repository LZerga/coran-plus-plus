"""M-137 : la porte « une zone » lit une formule ; le tri des paires de versets."""

import pytest

from etude import epars_problemes as EP
from etude import mots_epars as ME
from etude import portes as PO
from etude import registre as RE
from etude import tri_epars as TR
from etude import versets_tri as VT
from etude.chemins import SORTIES


def test_tient_une_formule():
    f = lambda a, c, p={"ٱللَّه"}: PO.tient_une_formule(a.split(), c, p)                 # noqa: E731
    assert f("إِنّ ٱللَّه غَفُور", {0: 0, 1: 1})
    assert not f("و ٱللَّه قَدِير", {0: 0, 1: 1})                                         # la واو seule ne compte pas
    assert not f("إِنّ ٱللَّه غَفُور", {0: 0, 1: 2})                                      # ils ne se suivent pas dans l'autre texte
    assert not f("إِنّ هُم ٱللَّه", {0: 0, 1: 1})                                         # aucun des deux n'est un mot plein
    assert not f("إِنّ ٱللَّه غَفُور", {0: 0, 1: 1}, set())                               # paramètre faux : l'ancienne porte


def _mot(v, k, f, r=""):
    return ME.Mot(f"{v}:{k}", f, f, r, "racine" if r else "harf")


def test_un_long_verset_garde_ses_deux_mots():
    """Beaucoup de constantes collées ne passent pas avant le second mot plein."""
    c = [f"h{k}" for k in range(12)]
    A = [_mot("1:1", k, *x) for k, x in enumerate([("a", "r"), ("b", "s"), *((h,) for h in c), ("a", "r")])]
    B = [_mot("1:2", k, *x) for k, x in enumerate([("a", "r"), *((h,) for h in c), ("a", "r"), ("b", "s")])]
    assert EP.deux_mots_dans_l_ordre(A, B, EP.VIDE)
    assert len(EP.pleins(A, EP.equation(A, B, EP.VIDE))) == 2


def test_la_protection_et_les_reponses(monkeypatch):
    T = {t: [[_mot(v, 1, "x", "r")]] for t, v in (("a", "2:1"), ("b", "3:1"), ("c", "4:1"))}
    ps = [EP.Paire("V1", "a", "b", [], EP.COLLE, True), EP.Paire("V2", "a", "c", [], EP.COLLE, True),
          EP.Paire("V3", "b", "c", [], EP.MOULE, True, (("x", "mot", "r"),), genre=EP.G_SEPARE)]
    seg = [{"id": "S1", "refs_a": "2:1:4", "refs_b": "9:9:1 3:1:2"}, {"id": "S2", "refs_a": "2:1:4", "refs_b": "4:1:1"}]
    couples = VT.couples_de_versets(seg, {"S2": TR.NON})
    assert frozenset(("2:1", "3:1")) in couples and frozenset(("2:1", "4:1")) not in couples
    monkeypatch.setattr(TR, "avis", dict)
    f = lambda rep: VT.trier(ps, T, {"repandu_max": 0}, couples, rep)                     # noqa: E731
    assert f({}) == {"V1": TR.SEGMENT, "V2": TR.FORMULE, "V3": TR.SEPARE}
    assert f({"3:1/4:1": "non"})["V3"] == TR.NON and f({"3:1/4:1": "oui"})["V3"] == TR.JUGEE


def test_sans_oui_la_paire_sort():
    """M-140 : les 349 paires sans réponse sortent ; ses 5 « oui » restent, même si la page n'a plus ses réponses."""
    import json
    J = {x["versets"]: x["v"] for x in json.loads(VT.JUGEMENTS.read_text(encoding="utf-8"))}
    assert TR.SEPARE in TR.SORTS and TR.SEPARE not in TR.RESTENT and sorted(J.values()).count("oui") == 5
    f = SORTIES / "tables" / "epars_versets.csv"
    if not f.exists():
        pytest.skip("pas de table")
    tri = {f"{x['refs_a'].split()[0]}/{x['refs_b'].split()[0]}": x["tri"] for x in RE.lire(f.name)}
    assert all((tri[k] in TR.RESTENT) == (v == "oui") for k, v in J.items())
    assert TR.ATTEND not in tri.values() and list(tri.values()).count(TR.SEPARE) > 300


def test_les_paires_de_versets_sorties():
    f = SORTIES / "tables" / "epars_versets.csv"
    if not f.exists():
        pytest.skip("pas de table")
    L = RE.lire(f.name)
    ids = {x["id"] for x in RE.lire("description_aya.csv")}
    assert len({x["id"] for x in L}) == len(L) and {x["id"] for x in L} <= ids
    assert {x["tri"] for x in L} <= set(TR.SORTS)
    lues = (SORTIES / "versets_tri.html").read_text(encoding="utf-8")
    assert not [x["id"] for x in L if x["tri"] not in TR.RESTENT and x["id"] not in lues]


def test_les_paires_courtes_entrees():
    D = {frozenset((x["refs_a"].split()[0], x["refs_b"].split()[0])) for x in RE.lire("fiches_aya.csv")} if (SORTIES / "tables" / "fiches_aya.csv").exists() else set()
    if not D:
        pytest.skip("pas de table")
    assert frozenset(("75:12", "79:44")) in D                                             # إِلَى رَبّكَ يَوْمَئِذ ٱلْمُسْتَقَرّ / إِلَى رَبّكَ مُنتَهَىٰهَا

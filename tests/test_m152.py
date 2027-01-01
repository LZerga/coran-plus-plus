"""M-152 : la coupe de لَهم, « même verbe, autre personne », une seule définition de ce qui est fixe, toutes les questions restantes rangées."""

import collections
import csv

import pytest

from etude import composition as CO
from etude import corpus as C
from etude import fixe as FX
from etude import formes as FM
from etude import pairs as P
from etude import portes as PO
from etude import segment_seul as SS
from etude.chemins import SORTIES

TABLES = SORTIES / "tables"


@pytest.fixture(scope="module")
def mots():
    u = C.load()
    return u.set_index("ref")


@pytest.fixture(scope="module")
def coupe():
    return CO.unites_coupees()


def _par_forme(coupe, forme):
    return next(x for x in coupe.values() if x["ecrit"] == P._ordre(forme))


@pytest.mark.parametrize("forme, base", [("لَهم", "لَ"), ("لَكُم", "لَ"), ("لَه", "لَ"), ("بِه", "بِ"), ("لِى", "لِ")])
def test_la_preposition_est_la_base(coupe, forme, base):
    x = _par_forme(coupe, forme)
    assert x["base"] == P._ordre(base) and x["apres"]


@pytest.mark.parametrize("forme, base", [("هُم", "هم"), ("فَهُم", "هم"), ("لَهُو", "هو")])
def test_le_pronom_independant_reste_une_base(coupe, forme, base):
    from etude.terminaisons import squelette as sk
    assert sk(_par_forme(coupe, forme)["base"]) == base


def test_tous_les_mots_coupes(mots, coupe):
    """Une préposition collée et son pronom : toujours la même coupe, jamais le pronom pour base."""
    v = [coupe[r] for r in mots.index[(mots["ann_pos"] == "P") & mots["has_pron"]] if r in coupe]
    courts = [x for x in v if len([c for c in x["base"] if c.isalpha()]) == 1]
    assert len(courts) > 1900 and {x["base"][0] for x in courts} == {"ل", "ب"} and all(x["apres"] for x in courts)


@pytest.mark.parametrize("a, b, oui", [("يَعْلَم", "تَعْلَم", True), ("نَعْلَم", "أَعْلَم", True), ("يَعْلَم", "تُعَلِّم", False), ("يُرْجَع", "تَرْجِع", False),
                                       ("يَعْلَم", "يَعْلَم", False), ("ءَاتِى", "يَأْتِى", True)])
def test_meme_verbe(monkeypatch, a, b, oui):
    monkeypatch.setattr(FM, "_INACCOMPLIS", frozenset("ab"))
    x, y = (P.El(P._ordre(w), P._ordre(w), "r", "root", False, False, k) for w, k in ((a, "a"), (b, "b")))
    assert FM.meme_verbe(x, y) is oui


def test_un_nom_n_est_pas_un_verbe(monkeypatch):
    monkeypatch.setattr(FM, "_INACCOMPLIS", frozenset("a"))
    x, y = (P.El(w, w, "r", "root", False, False, k) for w, k in (("يعلم", "a"), ("أعلم", "b")))
    assert not FM.meme_verbe(x, y) and FM.nature_mots(x, y) == FM.NATURES_MOTS[3]


def test_ce_qui_est_fixe():
    assert FX.lettres([P._ordre("فَ"), P._ordre("بِ"), P._ordre("ٱلْ")]) == P._ordre("فَ") + P._ordre("بِ")
    assert FX.lettres(["ٱلْ"]) == FX.lettres(["لْ"]) == ""
    assert FX.ecrire("بِ") == "بِـ" and FX.ecrire("أَ") == "أَ" and FX.reste("بِرَبّ", "بِ") == "رَبّ"
    assert FX.mot_fixe(False, False) and not FX.mot_fixe(True, False) and not FX.mot_fixe(False, True)


def test_la_lettre_collee_est_dans_le_moule():
    els = [P.El("مِن", "مِن", None, "harf", False, False, "a"), P.El("رَبّ", "رَبّ", "ربب", "root", False, False, "b"), P.El("بِحَقّ", "حَقّ", "حقق", "root", False, False, "c")]
    f = SS.lire(els, FX.drapeaux(els), ["", "", "بِ"])
    assert f["moule"] == "مِن ▢ بِـ ▢" and f["valeurs"] == ["رَبّ", "حَقّ"] and f["formule_ac"] == "مِن X بِـ Y"


@pytest.mark.skipif(not (TABLES / "segment_seul_souple.csv").exists(), reason="calcul à faire")
def test_les_equations():
    csv.field_size_limit(10 ** 9)
    with open(TABLES / "segment_seul_souple.csv", encoding="utf-8-sig", newline="") as f:
        v = list(csv.DictReader(f))
    n = collections.Counter(x["moule"] for x in v)
    for x in v:
        trous = x["moule"].split(" ").count(FX.TROU)
        assert trous == (len(x["valeurs"].split(" | ")) if x["valeurs"] else 0), x["texte"]
        assert len(x["meme_moule"].split()) == n[x["moule"]] - 1


def test_les_restes():
    v = PO.restes()
    assert len({(p["decoupage"], frozenset((p["a"], p["b"]))) for p in v}) == len(v)
    assert all((p["v"] == "oui") == (p["va"] != "limite") and ("fixe" in p) == (p["va"] == "formule") for p in v)
    assert {p["va"] for p in v} == {"formule", "limite", "registre"} and collections.Counter(p["question"].split()[0] for p in v if p["va"] == "registre") == {"coupe": 78, "garde": 10}
    assert not any(p["va"] == "formule" for p in v if p["decoupage"] == "aya")
    assert not {(p["decoupage"], frozenset((p["a"], p["b"]))) for p in v} & {(p["decoupage"], frozenset((p["a"], p["b"]))) for p in PO.derniers()}


@pytest.mark.skipif(not (TABLES / "description_souple.csv").exists(), reason="calcul à faire")
def test_la_regle_des_deux_mots_voisins():
    from etude import cas_limites as CA
    from etude import dehors as D
    from etude import inventaire as IN
    inv = IN.lire()
    inv["base"] = [P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])]
    from etude import epars_problemes as EP
    T = {t.cle: t for t in D.textes(inv, "souple", EP.Contexte.lire()).values()}
    for p in PO.restes("souple"):
        if p["va"] != "registre" and "مِن عِبَاد" not in p.get("fixe", ""):                 # يَشَاء مِن عِبَاده : un حرف entre les deux
            assert bool(CA.voisins(T[p["a"]], T[p["b"]])) == (p["va"] == "formule"), p["refs"]


def test_le_catalogue_par_lettres():
    assert CO.par_lettres([("ٱلْ", 5), ("ٱل", 7), ("بِ", 3)]) == [("ٱل", 12, 2), ("بِ", 3, 1)]


def test_la_repetition_connait_la_coupe():
    """Le contrôle contre l'essai M-79 ne passe que sur une paire que l'essai n'a pas vue et dont les deux textes ont une préposition coupée."""
    from etude import repetition as RP
    from etude import terminaisons as T
    u = C.load()
    c = RP.coupes(u)
    assert {P._ordre(x) for x in ("لَهم", "لَكُم", "لَه")} <= {P._ordre(x) for x in c}
    assert u["form"].isin(c).sum() >= 1700 and not any(T.squelette(x) in ("هم", "عليهم", "الله") for x in c)

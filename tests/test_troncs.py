"""M-143 : le tronc à deux étages. La racine en haut, chaque forme écrite en branche ; les mots viennent des tables."""

import csv
import functools
from types import SimpleNamespace as N

import pytest

from etude import troncs as T
from etude.chemins import SORTIES

TABLES = SORTIES / "tables"


@functools.lru_cache(maxsize=None)
def lire(nom):
    csv.field_size_limit(10 ** 9)
    with open(TABLES / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def texte(s):
    """« a:R b » : a de racine R, b sans racine."""
    m = [N(forme=x.split(":")[0], racine=(x.split(":") + [None])[1]) for x in s.split()]
    return " ".join(x.forme for x in m), N(tous=m)


def paire(a, b, tronc, ea, eb, partie=""):
    return {"texte_a": a, "texte_b": b, "tronc": tronc, "ecrit_a": ea, "ecrit_b": eb, "partie_1": partie, "forme_2": "milieu ▢ x ▢"}


def test_un_tronc_deux_branches_et_un_texte_hors_des_paires():
    L = dict(texte(s) for s in ("a1:A b1:B x", "y a2:A b1:B", "z a1:A b1:B", "a1:A x b1:B"))
    A = T.arbres([paire("a1 b1 x", "y a2 b1", "[A] [B]", "a1 b1", "a2 b1")], L)
    t = A["[A] [B]"]
    assert [(e, len(v)) for e, v in t.branches] == [("a1 b1", 2), ("a2 b1", 1)]      # « z a1 b1 » le porte ; « a1 x b1 » non
    assert (t.paires, t.sans_partie, len(t.des_paires)) == (1, 1, 2) and T.montre(t)


def test_un_tronc_en_morceaux_ne_prend_que_ses_paires():
    L = dict(texte(s) for s in ("a:A x b:B", "a:A y b:B", "a:A z b:B"))
    A = T.arbres([paire("a x b", "a y b", "[A] … [B]", "a … b", "a … b", "a … b")], L)
    assert len(A["[A] … [B]"].textes) == 2 and not T.montre(A["[A] … [B]"])


def test_la_waw_seule_ne_fait_pas_le_second_mot():
    assert not T.montre(T.Tronc(f"{T.WAW} [A]", textes=dict.fromkeys("xyz", "a")))


def _A(*cles, croise=()):
    return {k: T.Tronc(k, textes={f"{k}{n}": k for n in "xyz"}, croisees=int(k in croise)) for k in cles}


def test_un_tronc_contenu_dans_un_autre():
    A = _A("[A] [B]", "[A] [B] c", "[A] [B] c [D]", "[D] … [A] [B]", "[A] x [B]")
    T.emboiter(A)
    assert (A["[A] [B]"].sous, A["[A] [B] c"].sous, A["[A] [B] c [D]"].sous, A["[D] … [A] [B]"].sous, A["[A] x [B]"].sous) == ("", "[A] [B]", "[A] [B] c", "[A] [B]", "")
    assert set(A["[A] [B]"].longs) == {"[A] [B] c", "[D] … [A] [B]"} and len(A["[A] [B]"].textes) == 12
    assert set(A["[A] [B]"].textes.values()) == {"[A] [B]"}                                  # chaque texte garde la seule suite du tronc court


def test_les_morceaux_dans_l_ordre():
    M = lambda k: [tuple(m.split()) for m in k.split(T.SEP)]  # noqa: E731
    assert T.places(M("a … c"), M("a b c")) == (0, 2) and T.places(M("a … c"), M("c … a")) is None
    assert T.places(M("a b"), M("a … b")) is None                                            # d'un seul tenant : dans un seul morceau
    A = _A("[A] … [C]", "[A] b [C]", croise=("[A] b [C]",))
    T.emboiter(A)
    assert not A["[A] b [C]"].sous                                                           # croisé : ses textes n'ont pas tous cet ordre


def test_la_waw_seule_ne_fait_pas_un_etage():
    A = _A("[A] [B]", "و … [A] [B]", "[C] و … [A] [B]")
    T.emboiter(A)
    assert A["و … [A] [B]"].fondu and A["[A] [B]"].longs == ["[C] و … [A] [B]"] and A["[C] و … [A] [B]"].sous == "[A] [B]"


@pytest.mark.skipif(not (TABLES / "troncs_souple.csv").exists(), reason="calcul à faire")
def test_l_exemple_de_l_auteur():
    v = {x["tronc"]: x for x in lire("troncs_souple")}
    ex = next(k for k in v if k.endswith("[قبل] أَن [أتي]") and "…" not in k and len(k.split()) == 4)
    assert sum(x["sous"] == ex and x["fondu"] == "False" for x in v.values()) >= 2
    assert all(int(x["textes"]) <= int(v[x["sous"]]["textes"]) for x in v.values() if x["sous"])


@pytest.mark.skipif(not (TABLES / "troncs_souple.csv").exists(), reason="calcul à faire")
@pytest.mark.parametrize("d", T.DECOUPAGES)
def test_chaque_paire_a_son_tronc(d):
    """Une paire qui a une partie commune a un tronc ; les deux écritures ont autant de mots que lui ; aucune paire n'est perdue."""
    v = lire(f"seconde_lecture_{d}")
    assert len(v) == len(lire(f"typologie_{d}")) and all(x["tronc"] for x in v if x["partie_1"])
    assert all(len(x["tronc"].split()) == len(x["ecrit_a"].split()) == len(x["ecrit_b"].split()) for x in v)
    assert all(bool(x["tronc"]) == bool(x["partie_2"]) for x in v)
    t = lire(f"troncs_{d}")
    assert sum(int(x["paires"]) for x in t) == sum(bool(x["tronc"]) for x in v)
    assert all(int(x["textes"]) >= int(x["textes_des_paires"]) for x in t)


@pytest.mark.skipif(not (TABLES / "troncs_souple.csv").exists(), reason="calcul à faire")
def test_les_mots_identiques_et_les_autres_ont_le_meme_tronc():
    x, = [x for x in lire("troncs_souple") if x["tronc"] == "[عذب] [ألم]"]
    b = [y.rsplit(" (", 1)[0] for y in x["branches"].split(" | ")]
    assert len(b) == len(set(b)) >= 3 and int(x["paires_sans_partie_commune"]) > 0

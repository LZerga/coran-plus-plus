"""M-146 : les paires de trois mots, rangées au registre ou dans « Formules » ; chacune à une seule place, aucune perdue."""

import collections
import csv
import re

import pytest

from etude import portes as PO
from etude import registre as RE
from etude import tri_epars as TR
from etude import trois_mots as TM
from etude.chemins import SORTIES


def test_les_decisions():
    v = TM.lire()
    assert len(v) == len({frozenset((p["a"], p["b"])) for p in v}) == 472
    assert collections.Counter((p["va"], p["raison"]) for p in v) == {
        ("registre", "la moitié du texte"): 177, ("registre", "deux parties communes"): 42, ("formule", "une seule partie fixe"): 253}
    assert collections.Counter(p["par"] == TM.AUTEUR for p in v) == {True: 290, False: 182}
    assert all(p["par"] == TM.AUTEUR for p in v if p["raison"] == "la moitié du texte")
    assert len({p["question"] for p in v}) == 277 and len({p["question"] for p in v if p["commentaire"]}) == 21


def test_la_partie_fixe_est_dans_un_des_textes():
    for p in TM.lire():
        a, b = (" ".join(m for m in p[k].split() if m != "و") for k in "ab")
        assert len(p["fixe"].split()) == 3 and (f" {p['fixe']} " in f" {a} " or f" {p['fixe']} " in f" {b} "), p["refs"]


def test_par_formule_est_dans_les_paires_entrees():
    f = PO.par_formule()
    assert len(f) == 253 + 9 + 162 and f < PO.jugees()    # M-151 : neuf de deux mots voisins ; M-152 : 162 par la règle
    assert TR.FORMULE_F not in TR.RESTENT and RE.PAGE[TR.FORMULE_F] == "formules_souple.html"


def test_chaque_paire_sur_une_seule_page():
    rows = []
    for n, p in enumerate(TM.lire() + TM.de_deux_mots(), 1):
        rows.append({"id": f"S{n:05d}", "texte_a": p["a"], "texte_b": p["b"], "refs_a": "1:1", "refs_b": "1:2",
                     "couleurs": " ".join("." for _ in p["a"].split()) + " | " + " ".join("." for _ in p["b"].split())})
    s, h = (re.findall(r"\bS\d{5}\b", x) for x in (TM.section(rows), TM.page_decisions(rows)))
    assert len(s) == len(set(s)) == 253 + 9 + 162 and len(h) == len(set(h)) == 219 and not set(s) & set(h)


def test_dans_les_tables():
    f = SORTIES / "tables" / "description_souple.csv"
    if not f.exists():
        pytest.skip("calcul à faire")
    csv.field_size_limit(10 ** 9)
    with open(f, encoding="utf-8-sig", newline="") as g:
        d = {frozenset((x["texte_a"], x["texte_b"])): x["id"] for x in csv.DictReader(g)}
    tri = TR.lire()
    for p in TM.lire():
        i = d[frozenset((p["a"], p["b"]))]
        assert (tri.get(i) == TR.FORMULE_F) == (p["va"] == "formule") and (p["va"] == "formule" or tri.get(i, TR.RESTE) in TR.RESTENT)

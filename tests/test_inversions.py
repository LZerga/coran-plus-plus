"""M-145 (1) : la page des inversions ; les échanges sont ceux que la description marque."""

import csv

import pytest

from etude import couleurs as CL
from etude import inversions as IV
from etude import pairs as P
from etude.chemins import SORTIES


def _t(s):
    """« a:R b » : a de racine R, b sans racine."""
    return [P.El(w.split(":")[0], w.split(":")[0], (w.split(":") + [None])[1], "root" if ":" in w else "harf", False, False) for w in s.split()]


def _paire(n, a, b):
    A, B = _t(a), _t(b)
    ta, tb = (" ".join(e.form for e in x) for x in (A, B))
    return {"id": n, "texte_a": ta, "texte_b": tb, "refs_a": "1:1", "refs_b": "1:2", "couleurs": CL.ecrire(*CL.codes(A, B))}, {ta: A, tb: B}


def test_un_echange_dans_les_deux_sens_est_le_meme():
    x, tx = _paire("S1", "k:K a:A و b:B", "k:K b:B و a:A")
    y, ty = _paire("S2", "m:M b:B و a:A", "m:M a:A و b:B")
    e, = IV.ranger([x, y], tx | ty)
    assert e.cle == ("[A]", "[B]") and [p["id"] for p in e.paires] == ["S1", "S2"] and e.racines


def test_un_mot_et_une_suite():
    x, tx = _paire("S1", "z:Z a:A f:F h g:G t:T", "z:Z f:F h g:G a:A t:T")
    e, = IV.ranger([x], tx)
    assert e.cle == ("[A]", "[F] h [G]") and e.nom == "[A] ⇄ [F] h [G]"


def test_sans_inversion_rien():
    x, tx = _paire("S1", "a:A b:B c:C", "a:A b:B d:D")
    assert IV.ranger([x], tx) == []


def test_la_table_a_toutes_les_paires_marquees():
    f, g = SORTIES / "tables" / "inversions.csv", SORTIES / "tables" / "description_souple.csv"
    if not f.exists():
        pytest.skip("calcul à faire")
    csv.field_size_limit(10 ** 9)
    lire = lambda p: csv.DictReader(open(p, encoding="utf-8-sig", newline=""))  # noqa: E731
    assert {x["id"] for x in lire(f)} == {x["id"] for x in lire(g) if "+x" in x["couleurs"]}

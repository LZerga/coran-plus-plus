"""M-135 : le registre des segments après le tri des mots épars ; لِلَّذِين et ٱلَّذِين restent deux formes."""

import pytest

from etude import pages_registre as PRE
from etude import registre as RE
from etude import text as T
from etude import tri_epars as TR
from etude.chemins import SORTIES

ROWS = [{"id": f"S{k}", "a": 0, "b": k, "couleurs": "x | y", "porte": "2", "marque": ""} for k in range(1, 6)]
TRI = {"S1": TR.FORMULE, "S2": TR.JUGEE, "S3": TR.NON, "S4": TR.ATTEND}


def test_partager():
    restent, sortent = RE.partager(ROWS, TRI)
    assert [x["id"] for x in restent] == ["S2", "S4", "S5"] and sortent == {"S1": TR.FORMULE, "S3": TR.NON}
    assert [x["jugee"] for x in restent] == [True, False, False]
    assert set(TR.SORTS) == set(TR.RESTENT) | set(RE.PAGE)                    # chaque sort reste, ou a sa page
    with pytest.raises(ValueError):
        RE.partager(ROWS, {"S9": TR.NON})


def test_la_marque_et_la_phrase():
    restent, sortent = RE.partager(ROWS, TRI)
    reg = PRE.construire([(k, f"1:{k + 1}") for k in range(6)], None, restent)
    assert [len(p) for p in reg["paires"][0]] == [7, 6, 6]                    # la marque « jugée par vous », sur S2 seule
    h = PRE._phrase_sorties(len(restent), sortent)
    assert "2 autres paires" in h and "formules_souple.html#paires" in h
    assert "Toutes les paires de la porte" in PRE._phrase_sorties(5, None)


def test_lilladhina_reste_une_autre_forme():
    """La règle de l'auteur : le mot est pris comme il est écrit. لِلَّذِين face à ٱلَّذِين : jamais « identique », seulement « même base »."""
    from etude import couleurs as CL
    f = SORTIES / "tables" / "description_souple.csv"
    if not f.exists():
        pytest.skip("pas de table")
    li, al, n = T.skeleton("للذين"), T.skeleton("ٱلذين"), 0
    for x in RE.lire(f.name):
        A, B = x["texte_a"].split(), x["texte_b"].split()
        if {li, al} <= {T.skeleton(w) for w in A + B if "ذ" in w}:
            for i, t in enumerate(CL.lire(x["couleurs"])[0]):
                s, j, code, _, _ = CL.analyser(t)
                if j is not None and {T.skeleton(A[i]), T.skeleton(B[j])} == {li, al}:
                    n += 1
                    assert (s, code) == ("r", 1), x["id"]
    assert n


def test_les_paires_sorties():
    f = SORTIES / "tables" / "epars_equations.csv"
    L = RE.lire(f.name) if f.exists() else []
    if not L or "formule" not in L[0]:
        pytest.skip("pas de table")
    F = {x["formule"] for x in RE.lire("formules_souple.csv")}
    assert all((x["tri"] in TR.FORMULES) == bool(x["formule"]) for x in L) and {x["formule"] for x in L if x["formule"]} <= F
    assert not [x["moule"] for x in L if "▢لَذ" in x["moule"]]                # ▢ٱلَّذِين, et non ▢لَذِين


def test_les_paires_du_fa_sont_revenues():
    """M-136 : مَن … فَـ▢ … نَفْسه : un moule qui tient seul, un mot plein commun ; accepté, donc dans le registre."""
    from etude import epars_problemes as EP
    f = SORTIES / "tables" / "epars_equations.csv"
    L = [x for x in RE.lire(f.name) if EP.FA in x["equation"]] if f.exists() else []
    if not L:
        pytest.skip("pas de table")
    assert not [x["id"] for x in L if x["genre"] == EP.G_SEPARE]
    assert {x["tri"] for x in L if x["genre"]} == {TR.RESTE}
    assert all(EP.FA in x["moule_sans_mot"] for x in L if x["genre"])


def test_chaque_sorte_qui_sort_a_sa_page():
    """M-140 : une sorte nouvelle sans page arrêtait le calcul au dernier contrôle."""
    sortent = {s for s in TR.SORTS if s not in TR.RESTENT}
    assert all(set(p) == sortent for p in RE.PAGES.values())


def test_le_nom_de_la_sourate_est_dans_le_titre_pas_dans_les_references():
    from etude import pages_registre as PRE
    n = PRE.noms_sourates()
    if not n:
        import pytest
        pytest.skip("fichier KFGQPC absent")
    assert sorted(n) == list(range(1, 115)) and all(n.values())
    assert PRE.nom(1, PRE.SEUL) == f"<bdi>{n[1]}</bdi>" and PRE.nom(200, PRE.SEUL) == ""
    assert not any(x in PRE.meta("2:255", ["2:255"]) for x in n.values())

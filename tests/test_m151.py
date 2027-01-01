"""M-151 : trois sortes de liens, les cas limites, la revue du mot et du segment."""

import collections
import csv
import json
import re

import pytest

from etude import cas_limites as CA
from etude import portes as PO
from etude import revue_mot_segment as RM
from etude import tri_epars as TR
from etude.chemins import SORTIES

TABLES = SORTIES / "tables"


def lire(nom):
    csv.field_size_limit(10 ** 9)
    with open(TABLES / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_les_decisions():
    v = PO.derniers()
    assert collections.Counter((p["decoupage"], p["va"]) for p in v) == {
        ("souple", "registre"): 87, ("souple", "formule"): 9, ("souple", "limite"): 23, ("aya", "registre"): 2, ("aya", "limite"): 1}
    assert all((p["v"] == "oui") == (p["va"] != "limite") and ("fixe" in p) == (p["va"] == "formule") for p in v)
    assert len({(p["decoupage"], frozenset((p["a"], p["b"]))) for p in v}) == len(v) and len({p["question"] for p in v}) == 69
    assert not any(p["reponse"] == "non" for p in v)


def test_ce_qui_entre_et_ce_qui_reste_dehors():
    lim = {d: {frozenset((p["a"], p["b"])) for p in PO.derniers(d) if p["va"] == "limite"} for d in ("souple", "aya")}
    assert len(PO.jugees("aya")) == 2 and all(not lim[d] & PO.jugees(d) for d in lim)
    assert PO.par_formule() <= PO.jugees()


@pytest.mark.skipif(not (TABLES / "inventaire.csv").exists() and not (TABLES / "dernieres_souple.csv").exists(), reason="calcul à faire")
def test_les_textes_existent_et_une_limite_n_a_pas_deux_mots_voisins():
    """Deux mots pleins voisins de même base des deux côtés : c'est « Formules », pas une limite (M-135, M-151)."""
    from etude import dehors as D
    from etude import epars_problemes as EP
    from etude import inventaire as IN
    from etude import pairs as P
    inv, cx = IN.lire(), EP.Contexte.lire()
    inv["base"] = [P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])]
    for d in ("souple", "aya"):
        T = {t.cle: t for t in D.textes(inv, d, cx).values()}
        for p in PO.derniers(d):
            a, b = T[p["a"]], T[p["b"]]
            ra, rb = p["refs"].split(" / ")
            assert any(r.startswith(ra) for r in a.refs) and any(r.startswith(rb) for r in b.refs)
            if p["va"] == "limite":
                assert not CA.voisins(a, b), p["refs"]
            elif p["va"] == "formule" and "7:194" not in p["refs"]:          # دعو, جوب : voisins par la racine seulement
                assert CA.voisins(a, b), p["refs"]


@pytest.mark.skipif(not (SORTIES / "cas_limites.html").exists(), reason="calcul à faire")
def test_la_page_des_cas_limites():
    h = (SORTIES / "cas_limites.html").read_text(encoding="utf-8")
    assert h.count("class='cas'") == 18 and "hasard" not in h and CA.REPONSES in h
    k = re.findall(r"data-k='([^']*)'", h)
    c = json.loads((TABLES / "dernieres.json").read_text(encoding="utf-8"))
    assert len(k) == len(set(k)) == c["souple"]["faibles"] + c["aya"]["faibles"] and not c["souple"]["fortes"] and not c["aya"]["fortes"]


@pytest.mark.skipif(not (TABLES / "fiches_aya.csv").exists(), reason="calcul à faire")
def test_les_paires_dans_les_tables():
    for d in ("souple", "aya"):
        x = {frozenset((z["texte_a"], z["texte_b"])): z["id"] for z in lire(f"description_{d}")}
        tri = TR.lire(d=d)
        for p in PO.derniers(d):
            i = x.get(frozenset((p["a"], p["b"])))
            if p["va"] == "limite":
                assert i is None, p["refs"]
            else:
                assert (tri.get(i, TR.RESTE) in TR.RESTENT) == (p["va"] == "registre"), (i, p["refs"])


@pytest.mark.parametrize("base, racine, moule", [("عَظِيم", "عظم", "1َ2ِي3"), ("أَلِيم", "ألم", "1َ2ِي3"), ("قَال", "قول", None)])
def test_le_moule_du_mot(base, racine, moule):
    assert RM.moule_du_mot(base, racine) == moule


def test_la_lettre_de_personne():
    assert RM.personne("يَعْلَم", "تَعْلَم") and not RM.personne("يَعْلَم", "يَعْمَل") and not RM.personne("عَلِم", "يَعْلَم")


@pytest.mark.skipif(not (TABLES / "revue_mot_segment.json").exists(), reason="calcul à faire")
def test_la_revue_compte_tout():
    s = json.loads((TABLES / "revue_mot_segment.json").read_text(encoding="utf-8"))
    c = s["couples"]
    assert sum(s["ou"].values()) == c["tous"] and c["moule_meme"] + c["moule_autre"] + c["moule_illisible"] == c[RM.DEUX]
    assert len({len(v) for _, v in s["equation"]["solutions"]}) == 1 and s["equation"]["formule"].split().count(RM.TROU) == len(s["equation"]["solutions"][0][1])
    h = (SORTIES / "revue_mot_segment.html").read_text(encoding="utf-8")
    assert "hasard" not in h

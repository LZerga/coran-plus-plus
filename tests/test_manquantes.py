"""M-141 : ce que les portes manquent. Les exemples sont pris dans le Coran ; une paire déjà faite n'est jamais proposée."""

import csv
import functools

import pytest

from etude import manquantes as M
from etude.chemins import SORTIES

TABLES = SORTIES / "tables"
pytestmark = pytest.mark.skipif(not (TABLES / "manquantes_souple.csv").exists(), reason="calcul à faire")


@functools.lru_cache(maxsize=None)
def lire(nom):
    csv.field_size_limit(10 ** 9)
    with open(TABLES / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def trouve(a, b):
    return [x for x in lire("manquantes_souple") if a in x["refs_a"].split() and b in x["refs_b"].split()]


def test_l_exemple_de_depart_est_entre():
    """M-142 : ses 320 « oui » sont des paires ; il ne reste ici aucune question forte."""
    x, = [x for x in lire("fiches_souple") if "19:64" in x["refs_a"].split() and "21:28" in x["refs_b"].split()]
    assert x["porte"] == "jugée" and not trouve("19:64", "21:28")
    assert all(int(x["mots_pleins"]) < M.FORT[x["sorte"]] for x in lire("manquantes_souple"))


def test_aucune_paire_deja_faite_et_aucun_double():
    deja = {frozenset((x["texte_a"], x["texte_b"])) for n in ("fiches_souple", "structures_souple") for x in lire(n)}
    v = [frozenset((x["texte_a"], x["texte_b"])) for x in lire("manquantes_souple")]
    assert len(v) == len(set(v)) and all(len(z) == 2 for z in v) and not set(v) & deja


def test_chaque_lien_tient_ce_qu_il_annonce():
    for x in lire("manquantes_souple"):
        a, b = x["commun_a"].split(), x["commun_b"].split()
        assert len(a) == len(b) >= 4 and all(w in x["texte_a"].split() for w in a) and all(w in x["texte_b"].split() for w in b)


def test_suite_commune_et_alignes():
    class T:
        def __init__(self, base, plein):
            self.base = self.rac = base
            self.plein = plein
    x, y = T(list("abcdz"), [1, 0, 1, 1, 1]), T(list("qabcd"), [1, 1, 0, 1, 1])
    assert M.suite_commune(x, y, "base") == (4, 0, 1)
    assert M.alignes(list("abcd"), list("axcd")) == [(0, 0), (2, 2), (3, 3)]
    assert M.meme_suite([x, y], "base", 4) == {(0, 1)}


def test_la_page_pose_chaque_question_une_fois():
    import re
    h = (SORTIES / "manquantes.html").read_text(encoding="utf-8")
    k = re.findall(r"data-k='([^']*)'", h)
    assert k and len(k) == len(set(k)) and M.REPONSES in h
    assert {z.split()[0] for z in k} <= set(M.SORTES)
    paires = sum(int(n.replace("\u202f", "").replace("\xa0", "").replace(" ", "")) for n in re.findall(r"textes, ([\d\s]+) paires?</span>", h.split("id='coupe'")[0]))      # M-152 : la dernière partie montre des paires déjà entrées
    assert paires == len(lire("manquantes_souple"))


EN_ATTENTE = set()          # M-151 : 39:14 / 98:5 (la base commune de مُخْلِصا et مُخْلِصِين, M-148) est entrée


def test_les_trois_mots_sont_tous_ranges():
    """M-143, M-146 : hors des paires, il ne reste « moitie » ou « autres » que ce qui attend l'auteur ; les nombres sont ceux annoncés."""
    import json
    c = json.loads((TABLES / "manquantes.json").read_text(encoding="utf-8"))["souple"]["comptes"]
    assert sum(c["cas"].values()) == c["trois"][1] and c["cas"]["moitie"] + c["cas"]["autres"] == len(EN_ATTENTE)
    assert {(x["refs_a"], x["refs_b"]) for x in lire("manquantes_trois")} == EN_ATTENTE

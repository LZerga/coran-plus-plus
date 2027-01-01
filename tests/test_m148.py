"""M-148 : une seule base pour le singulier, le pluriel en ون / ين et le duel ; une seule règle d'alignement, la structure avant l'élément ; la dernière recherche."""

import csv
import json

import pytest
import yaml

from etude import corpus as C
from etude import dernieres as DR
from etude import description as DE
from etude import pairs as P
from etude import terminaisons as TM
from etude import typologie_mots as TY
from etude.chemins import ETUDE_DIR, SORTIES

TABLE = json.loads(P.TERMINAISONS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def units():
    return C.load()


def mot(units, ref, forme):
    """Le mot du Coran à cet endroit, lu par ses lettres (l'ordre des signes du corpus)."""
    g = units[units["ref"].str.startswith(ref + ":")]
    return next(e for e in P.els_from(g) if TM.squelette(e.form) == TM.squelette(forme))


def el(f, base=None, root=None):
    return P.El(f, base or f, root, "root" if root else "harf", False, False)


@pytest.mark.parametrize("a, b", [
    (("2:41", "كافر"), ("2:19", "بٱلكافرين")), (("2:19", "بٱلكافرين"), ("2:254", "ٱلكافرون")),     # singulier, ين, ون
    (("2:132", "مسلمون"), ("2:128", "مسلمين")), (("2:128", "مسلمين"), ("3:67", "مسلما")),              # pluriel, duel, singulier
    (("2:16", "مهتدين"), ("2:157", "ٱلمهتدون")), (("2:157", "ٱلمهتدون"), ("57:26", "مهتد")),           # le ي qui tombe
    (("2:40", "يابني"), ("10:90", "بنوا")), (("18:31", "متكين"), ("36:56", "متكون"))])                  # devant un complément ; avec hamza
def test_une_seule_base(units, a, b):
    x, y = mot(units, *a), mot(units, *b)
    assert P.meme_base(x, y) and P.code(x, y) in (0, 1, 2)


@pytest.mark.parametrize("a, b", [(("2:14", "شياطينهم"), ("2:36", "ٱلشيطان")), (("2:83", "وٱلمساكين"), ("2:184", "مسكين"))])
def test_le_pluriel_brise_n_est_pas_touche(units, a, b):
    g = {r: P.els_from(units[units["ref"].str.startswith(r + ":")]) for r, _ in (a, b)}
    lettres = lambda r, f: next(e for e in g[r] if TM.squelette(f).lstrip("و") in TM.squelette(e.form))  # noqa: E731
    assert P.code(lettres(*a), lettres(*b)) == 3


def test_la_table_est_celle_de_l_annotation():
    assert TABLE == TM.construire()
    assert {TM.squelette(x["base"]) for x in TABLE if x["reste"] == x["base"]} == {"بنون", "عمون"}
    assert not {"شياطين", "مساكين", "قرون", "سنين", "بطون", "موالي", "بني ادم"} & {TM.squelette(x["base"]) for x in TABLE}


def test_un_nom_n_est_pas_reuni_a_un_verbe(units):
    """كَفَّيْه / كَفَّ, صَدَفَيْن / صَدَفَ, مَرَّتَيْن / فَمَرَّت, بَنُون / بَنَوْا : le contrôle des lemmes (`test_base_commune`) les a montrés."""
    b = {(le, P.base_commune(f, x, r)) for f, x, r, le in zip(units["form"], units["base"], units["root"], units["ann_lem"]) if r in ("كفف", "صدف", "مرر", "بني", "عمي")}
    par = lambda le: {y for x, y in b if x == P._ordre(le)}  # noqa: E731
    for nom, verbe in (("كَفَّي", "كَفَّ"), ("صَدَفَيْن", "صَدَفَ"), ("مَرَّة", "مَرَّ"), ("بُنَىّ", "بَنَى"), ("عَمي", "عَمِيَ")):
        assert par(nom) and par(verbe) and not par(nom) & par(verbe), nom


def test_la_terminaison_se_lit_apres_la_base(units):
    x, y = mot(units, "2:254", "ٱلكافرون"), mot(units, "3:28", "ٱلكافرين")
    vide = {"avant": [], "base": "", "apres": [], "autre": []}
    t = TY.type_couple(x, y, vide | {"base": x.ecrite}, vide | {"base": y.ecrite})
    assert t["base"] == "même base" and t["apres"] == "autre"


def test_la_structure_avant_l_element():
    """22:70 / 28:78 : أَلَم تَعْلَم أَنّ ٱللَّه face à أَوَلَم يَعْلَم أَنّ ٱللَّه ; le mot collé à أَنّ ٱللَّه passe avant le mot identique éloigné."""
    allah = el("ٱللَّه", root="أله")
    A = [el("تعلم", "تعلم", "علم"), el("أن"), allah]
    B = [el("يعلم", "يعلم", "علم"), el("أن"), allah, el("قد"), el("تعلم", "تعلم", "علم")]
    assert P.compare(A, B, choix="proche").matches[0] == (4, 0)
    assert P.aligner(A, B).matches == {0: (0, 3), 1: (1, 0), 2: (2, 0)}
    assert {i: j for j, (i, _) in P.aligner(B, A).matches.items()} == {0: 0, 1: 1, 2: 2}


def test_le_bord_du_texte_est_aussi_de_la_structure(units):
    """18:67 / 18:72 : les deux قَال ouvrent les deux textes ; أَقُل, collé à إِنّكَ لَن تَسْتَطِيع, ne prend pas leur place."""
    A, B = (P.els_from(units[units["ref"].str.startswith(r + ":")]) for r in ("18:67", "18:72"))
    m = P.aligner(A, B).matches
    assert A[0].form == B[0].form and m[0] == (0, 0) and m[1] == (3, 0) and len(m) == len(A)


def test_une_partie_sans_mot_plein_n_attire_pas():
    A = [el("تعلم", "تعلم", "علم"), el("ما"), el("لا")]
    B = [el("يعلم", "يعلم", "علم"), el("ما"), el("لا"), el("قد"), el("تعلم", "تعلم", "علم")]
    assert P.aligner(A, B).matches[0] == (4, 0)


def test_une_seule_regle_partout():
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    assert DE.alignement(params) == P.LECTURE == "colle"
    gardent = {"portes.py", "porte_huruf.py", "hors_porte.py", "calcul_portes_elargies.py",            # les portes
               "families.py", "matrix.py", "tradition.py", "pairs.py"}                                 # autour d'un pivot ; hors de l'étude
    for f in (ETUDE_DIR / "etude").glob("*.py"):
        if f.name not in gardent and not f.name.startswith("essai_"):
            assert all("choix=alignement" in x for x in f.read_text(encoding="utf-8").splitlines() if "P.compare(" in x), f.name


@pytest.mark.parametrize("c, rares, court, long, oui", [
    (3, 0, 3, 4, True), (3, 0, 3, 5, False), (4, 0, 5, 6, True), (4, 0, 5, 7, False), (2, 2, 3, 4, True), (2, 2, 3, 5, False), (2, 1, 2, 2, True), (2, 0, 2, 2, False)])
def test_ce_qui_est_propose(c, rares, court, long, oui):
    assert DR.assez(c, rares, court, long) is oui


@pytest.mark.skipif(not (SORTIES / "tables" / "dernieres_souple.csv").exists(), reason="calcul à faire")
def test_la_derniere_recherche_ne_repete_rien():
    csv.field_size_limit(10 ** 9)
    lire = lambda n: [frozenset((x["texte_a"], x["texte_b"])) for x in csv.DictReader(open(SORTIES / "tables" / f"{n}.csv", encoding="utf-8-sig", newline=""))]  # noqa: E731,SIM115
    v = lire("dernieres_souple")
    assert v and len(v) == len(set(v)) and not set(v) & set(lire("fiches_souple")) and not set(v) & DR.deja_jugees()

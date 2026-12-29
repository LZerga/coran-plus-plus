"""Lot 1 bis : porte, fiche, vues (M-13 à M-16). Tests fixés avant le code (JOURNAL M-16)."""

import collections
from pathlib import Path

import pytest
import yaml

from etude import corpus as C
from etude import portes as PO
from etude import recensement as R

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def souple():
    return R.recenser(C.load(), "souple", PARAMS)


@pytest.fixture(scope="module")
def portes(souple):
    return PO.ouvrir(souple, PARAMS)


def _fiches_entre(r, p, ref_a, ref_b):
    for f in p.fiches:
        ra, rb = set(r.textes[f.a].refs), set(r.textes[f.b].refs)
        if (ref_a in ra and ref_b in rb) or (ref_a in rb and ref_b in ra):
            yield f


def test_mot_surveille_compte_seulement_dans_une_suite():
    Q = {"w", "v"}
    # w et v sont communs mais isolés : ils ne comptent pas
    assert PO.compte(["w", "a", "b", "v"], ["v", "c", "w", "d"], Q) == set()
    # w v forme une suite commune : les deux comptent ; a compte toujours
    assert PO.compte(["w", "v", "a"], ["x", "w", "v", "y", "a"], Q) == {"w", "v", "a"}
    # une suite faite seulement de mots surveillés compte aussi (marquée à part dans la fiche)
    assert PO.compte(["a", "w", "v"], ["w", "v", "b"], Q) == {"w", "v"}


def test_ordre_blocs():
    """M-18 : le w isolé à la fin du premier texte ne compte pas pour l'ordre « blocs », il compte pour l'ordre
    sur tout le texte (les deux lignes sont gardées)."""
    Q = {"w"}
    A, B = ["a", "w", "b", "c", "x", "w"], ["a", "w", "b", "c", "y"]
    S = PO.compte(A, B, Q)
    assert S == {"a", "w", "b", "c"}
    assert PO.ordre_disposition_blocs(A, B, S, Q, 2) == (1.0, PO.DISPOSITIONS[0])
    assert PO.ordre_disposition(A, B, S)[1] != PO.DISPOSITIONS[0]


def test_mots_surveilles(souple, portes):
    sans_racine = {e.form for t in souple.textes for e in t.seg.els if e.kind == "harf"}
    avec_racine = {e.form for t in souple.textes for e in t.seg.els if e.kind != "harf"}
    assert sans_racine - avec_racine <= portes.surveilles
    df = collections.Counter(f for t in souple.textes for f in set(t.forms) if f in avec_racine)
    plus_frequent = df.most_common(1)[0][0]           # ٱللَّه, pris dans les données
    assert plus_frequent in portes.surveilles


@pytest.mark.parametrize("a,b", [("16:11", "13:3"), ("41:8", "98:7"), ("2:35", "7:19"), ("2:136", "3:84")])
def test_paires_suivies_entrent(souple, portes, a, b):
    assert list(_fiches_entre(souple, portes, a, b))


@pytest.mark.parametrize("a,b", [("13:16", "17:55"), ("7:185", "42:49")])
def test_paires_laches_restent_dehors(souple, portes, a, b):
    assert not list(_fiches_entre(souple, portes, a, b))


@pytest.mark.parametrize("a,b", [("2:32", "5:109"), ("4:32", "33:40"), ("4:107", "40:28")])
def test_porte_3_ne_perd_pas(souple, portes, a, b):
    """M-20 : deux zones de toute taille, ou un mot déplacé ; vue « à vérifier »."""
    assert any(f.porte == "3" for f in _fiches_entre(souple, portes, a, b))


def test_cloture_courte_par_la_porte_2(souple, portes):
    """2:7 / 3:188 : و لَهم عَذَاب عَظِيم / … أَلِيم ; 3 mots comptés seulement, une zone."""
    f = list(_fiches_entre(souple, portes, "2:7", "3:188"))
    assert f and all(x.porte == "2" and x.zones == 1 for x in f)


def test_exemple_du_document(souple, portes):
    """Plusieurs segments portent 16:11 et 13:3 ; celui de l'exemple (لآية / لآيات لقوم يتفكرون) entre par les
    deux portes, avec une zone, le même ordre et plus de 80 % de mots identiques. (Précisé le 2026-11-17 : la
    première version prenait la première paire venue entre ces deux références.)"""
    assert any(f.porte == "1+2" and f.zones == 1 and f.ordre == 1.0 and f.degre > 0.8
               for f in _fiches_entre(souple, portes, "16:11", "13:3"))


def test_fiches_completes_et_rien_rejete(souple, portes):
    souple_forms = lambda k: souple.textes[k].forms  # noqa: E731
    cles = [(f.a, f.b) for f in portes.fiches]
    assert len(cles) == len(set(cles))
    for f in portes.fiches:                    # M-109 : les critères d'une paire « sans حروف » se lisent sans les حروف
        assert f.porte in PO.PORTES
        assert f.lecture or f.porte != "3" or (f.zones <= PARAMS["porte"]["porte3_zones_max"]
                                  and f.degre >= PARAMS["vues"]["variation_degre_min"])
        assert f.niveau in "AB" or (f.niveau == "C" and (f.court or f.porte == PO.JUGEE))      # M-138
        c = f.composition                                                     # M-46
        assert c["identiques"] + c["base"] + c["racine"] <= min(len(souple_forms(f.a)), len(souple_forms(f.b)))
        lmax = max(len(souple_forms(f.a)), len(souple_forms(f.b)))
        assert f.lecture or f.porte != "bases" or c["identiques"] + c["base"] >= 0.5 * lmax
        assert f.lecture or f.porte != "racines" or (c["identiques"] + c["base"] < 0.5 * lmax <= c["identiques"] + c["base"] + c["racine"])
        assert len(f.tachabuh) == c["base"] + c["racine"]
        assert 0 <= f.degre <= f.degre_court <= 1
        assert f.zones >= 1 and len(f.contenu) >= 1
        assert 0 <= f.ordre <= 1 and 0 <= f.ordre_blocs <= 1
        assert f.disposition in PO.DISPOSITIONS and f.disposition_blocs in PO.DISPOSITIONS
        assert f.inclusion == (f.degre_court == 1)
        assert f.lecture or f.porte != "2" or f.zones <= 2
        assert not f.deux_zones or (f.porte in ("2", "1+2") and f.zones == 2)
    vues = [f for v in PO.VUES for f in PO.vue(portes.fiches, v, PARAMS)]
    assert sorted(id(f) for f in vues) == sorted(id(f) for f in portes.fiches)
    assert all(f.porte == "3" for f in PO.vue(portes.fiches, "a_verifier", PARAMS))


def test_composition_jouet():
    from etude.pairs import El
    mk = lambda f, b, r: El(form=f, base=b, root=r, kind="root", has_pron=False, has_prefix=False, ref="1:1:1")  # noqa: E731
    A = [mk("a", "a", "ra"), mk("x1", "x", "rx"), mk("y", "y", "ry")]
    B = [mk("a", "a", "ra"), mk("x2", "x", "rx"), mk("yy", "yz", "ry")]
    from etude import pairs as P
    c, t = PO.composition(P.compare(A, B, None), [e.form for e in A], [e.form for e in B])
    assert c == {"identiques": 1, "base": 1, "racine": 1}
    assert sorted(t) == ["x1 → x2 (base)", "y → yy (racine)"]


@pytest.mark.parametrize("a,b,porte", [("2:173", "4:23", "bases"), ("7:180", "52:16", "racines"), ("7:3", "7:10", "2")])
def test_echelle_et_courtes(souple, portes, a, b, porte):
    """غَفُور رَحِيم / كَان غَفُورا رَحِيما par les bases ; سَيُجْزَوْن / تُجْزَوْن par les racines ; قَلِيلا مَا تَذَكَّرُون /
    تَشْكُرُون par la porte courte (M-45)."""
    assert any(f.porte == porte for f in _fiches_entre(souple, portes, a, b))
    assert all(f.porte in PO.PORTES for f in _fiches_entre(souple, portes, a, b))


def test_echelle_en_variation(portes):
    for f in portes.fiches:
        if f.porte in ("bases", "racines") or f.court:
            assert PO.nom_vue(f, PARAMS) == "variation"


def test_m50_porte3_par_sous_type():
    """M-50 : les sous-types de la seule porte 3 nommés dans `vues.porte3_variation` passent dans « variation »."""
    from types import SimpleNamespace as S
    p = {**PARAMS, "vues": {**PARAMS["vues"], "porte3_variation": ["A3", "A4", "A5"]}}
    a5 = S(porte="3", contenu=["O3 : x"], zones=1, degre=0.6)
    a4 = S(porte="3", contenu=["O2 : x", "O1 : y"], zones=2, degre=0.6)
    a3 = S(porte="3", contenu=["O1 : x"], zones=1, degre=0.6)
    a1 = S(porte="3", contenu=["O2 : x"], zones=1, degre=0.6)
    assert [PO.sous_type_court(f) for f in (a5, a4, a3, a1)] == ["A5", "A4", "A3", ""]
    assert [PO.nom_vue(f, p) for f in (a5, a4, a3, a1)] == ["variation"] * 3 + ["a_verifier"]
    vide = {**PARAMS, "vues": {**PARAMS["vues"], "porte3_variation": []}}
    assert all(PO.nom_vue(f, vide) == "a_verifier" for f in (a5, a4, a3, a1))


def test_m50_porte3_et_familles(portes):
    """M-50 : avec `familles_porte3` (décision du 2026-11-30), les paires de la porte 3 passées dans « variation »
    construisent les familles ; sinon elles restent des ponts. Les autres paires de la porte 3 sont « à part »."""
    for oui in (True, False):
        p = {**PARAMS, "porte": {**PARAMS["porte"], "familles_porte3": oui}}
        fam, part = PO.vue_familles(portes.fiches, p), PO.vue_a_part(portes.fiches, p)
        p3_var = {id(f) for f in portes.fiches if f.porte == "3" and PO.nom_vue(f, p) == "variation" and not f.lecture and f.relue}   # M-111 (C)
        assert p3_var
        assert ({id(f) for f in fam} >= p3_var) == oui and ({id(f) for f in part} >= p3_var) != oui
        assert all(f.porte == "3" for f in part) and part


def test_m113_structures_hors_des_paires(portes):
    """M-113 : une paire sans aucun mot plein commun est une structure de حروف, hors des paires."""
    assert portes.structures and all(f.structure and not f.relue for f in portes.structures)
    assert not any(f.structure for f in portes.fiches)
    cles = {(f.a, f.b) for f in portes.fiches}
    assert not cles & {(f.a, f.b) for f in portes.structures}


def test_m117_une_zone_court_et_long(souple, portes):
    """M-117 : وَ ٱتَّقُوا ٱللَّه (3 cases) / … لَعَلّكُم تُفْلِحُون (5) : la porte « une zone », un pont hors des familles."""
    fs = [f for f in portes.fiches if f.court_long]
    assert fs and all(f.porte == "2" and f.court for f in fs)
    assert not any(f.court_long for f in PO.vue_familles(portes.fiches, PARAMS))
    for f in fs:
        a, b = souple.textes[f.a].forms, souple.textes[f.b].forms
        assert f.lecture or (2 <= min(len(a), len(b)) <= 3 and f.zones == 1 and 2 * f.composition["identiques"] >= max(len(a), len(b)))
    assert any(f.court_long for f in _fiches_entre(souple, portes, "5:7", "2:189"))


def test_m117_porte_courte_jouets():
    from etude import pairs as P
    t = lambda *ws: [P.El(w, w, None, "root", False, False, w) for w in ws]  # noqa: E731
    E = [t("a", "b", "c"), t("a", "b", "c", "d", "e"), t("a", "b", "c", "d", "e", "f", "g")]
    F = [[e.form for e in x] for x in E]
    assert set(PO.porte_courte(E, F, set(), PARAMS)) == {(0, 1)}             # 3 sur 5 : oui ; 3 sur 7 : non
    avant = {**PARAMS, "porte": {**PARAMS["porte"], "une_zone_long": False}}
    assert not PO.porte_courte(E, F, set(), avant)


@pytest.mark.parametrize("a, b", [("1:2", "45:36"), ("7:37", "32:22"), ("3:77", "3:199"), ("29:42", "40:20")])
def test_m126_la_base_commune_ne_fait_rien_sortir(souple, portes, a, b):
    """Réunies, des bases deviennent des mots surveillés ou déplacent un couple : la base annotée garde ces paires."""
    assert list(_fiches_entre(souple, portes, a, b))


def test_m126_entree_par_la_base_commune(souple, portes):
    assert any(f.commune for f in _fiches_entre(souple, portes, "23:35", "27:67"))      # إِذَا / أَءِذَا
    assert all(f.porte in PO.ECHELLE for f in portes.fiches if f.commune)


def test_m138_les_paires_du_dehors(souple, portes):
    """Elles entrent à la fin, sans numéro déplacé, ne construisent pas les familles, et ne sont pas des structures."""
    n = [k for k, f in enumerate(portes.fiches) if f.porte == PO.JUGEE]
    if not PARAMS["porte"].get("jugees"):
        pytest.skip("pas de paires jugées")
    assert n and n == list(range(n[0], len(portes.fiches)))
    couples = {frozenset((f.a, f.b)) for f in portes.fiches}
    assert len(couples) == len(portes.fiches)
    assert not {frozenset((f.a, f.b)) for f in portes.structures} & couples
    assert not any(f.porte == PO.JUGEE for f in PO.vue_familles(portes.fiches, PARAMS))
    txt = {frozenset((" ".join(souple.textes[f.a].forms), " ".join(souple.textes[f.b].forms))) for f in portes.fiches}
    assert PO.jugees() <= txt

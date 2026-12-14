"""M-92 (règle de la marque A3), M-83 (résultats), M-93 (revue de la description)."""

from etude import audit as AU
from etude import pages_audit as PA
from etude import validation as VA


def test_mots_seuls_waw_et_place_non_unique():
    rows = [{"texte_a": "و قَال مَا مَا", "texte_b": "و قَال مَا", "refs_a": "1:1", "refs_b": "1:2", "marque": "",
             "couleurs": "w0 . s2+nu . | w0 . s2+nu"},
            {"texte_a": "إِنّ ٱللَّه عَلِيم", "texte_b": "إِنّ ٱللَّه حَكِيم", "refs_a": "1:3", "refs_b": "1:4", "marque": "x",
             "couleurs": "b0 b1 . | b0 b1 ."}]
    m = AU.mots_seuls(rows)
    assert m["tous"] == 2 and m["waw"] == 1 and m["paires_a3"] == 1
    assert m["place_non_unique"] == 1 and m["place_non_unique_sans_waw"] == 1      # مَا revient dans le texte A


def test_mesurer83_rapporte_a_et_b_a_la_lecture():
    cle = [{"num": "1", "A_est": "seconde lecture", "forme_1": "x", "forme_2": "x"},
           {"num": "2", "A_est": "première lecture", "forme_1": "x", "forme_2": "y"}]
    res = VA.mesurer83(cle, {1: ("A", ""), 2: ("B", "")})
    assert res["choix"] == {"seconde lecture": 2}
    assert res["par_forme"]["la forme change"] == {"seconde lecture": 1}


def _res(t_oui, t_non, a_oui, a_non, a_inc=0):
    g = lambda o, n, i: {"oui": o, "non": n, "incertain": i, "part_oui": o / (o + n) if o + n else None}  # noqa: E731
    return {"groupes": {"témoin variation": g(t_oui, t_non, 0), "A3 ajout ou retrait": g(a_oui, a_non, a_inc)}}


def test_verdict92_regle_fixee_avant():
    assert "rien n'est appliqué" in VA.verdict92(_res(1, 2, 10, 0))["A3 ajout ou retrait"]
    assert "retirée" in VA.verdict92(_res(5, 0, 14, 6))["A3 ajout ou retrait"]
    assert "ne construisent pas" in VA.verdict92(_res(5, 0, 5, 10))["A3 ajout ou retrait"]
    assert VA.verdict92(_res(5, 0, 11, 9))["A3 ajout ou retrait"] == "la marque reste"
    assert "noté" in VA.verdict92(_res(5, 0, 6, 4, 10))["incertains"]


def test_page_de_la_revue():
    d = {"controles": [AU.controle("c", "o", True, "t")], "paires": 10,
         "montrees": {"variation": 4, "a_verifier": 1, "formule_partagee": 2, "partage_faible": 0},
         "mots_seuls": {"tous": 8, "waw": 3, "place_non_unique": 4, "place_non_unique_sans_waw": 2, "exemples": ["1:1 / 1:2 : مَا"]},
         "tashabuh": {"alignes": 6, "colores": 4, "sans_couleur": 2, "exemples": ["1:1 / 1:2 : a / b"]}}
    a = {"souple": d, "aya": d, "date": "2026-12-14", "code": "abc",
         "vues_tableau": {"1 · variation d'un même texte": 5}, "pages": {"tailles_mo": {}, "nombres_a_virgule": {}, "perimes": []}}
    h = PA.page_evaluation(a)
    assert "2 contrôles sur 2" in h and "3 (30" in h and "revue systématique" in h


def test_forme_a3_ouverture_et_mot_decale():
    from etude import couleurs as CL
    a, b = "و كَان ٱللَّه عَلِيما", "و كَان عِند ٱللَّه وَجِيها"
    fiches = [{"porte": "3", "type": "A3", "texte_a": a, "texte_b": b}]
    typo = [{"texte_a": a, "texte_b": b}]
    garde = dict(CL._TABLES)
    try:
        CL._TABLES["souple"] = {(a, b): {"couleurs": "b0 b1 s3 . | b0 b1 . s2 ."}}
        fa = VA.forme_a3(fiches, typo)
    finally:
        CL._TABLES.clear()
        CL._TABLES.update(garde)
    assert fa["comptes"]["ouverture de 2 mot(s)"] == 1 and fa["comptes"]["mot partagé décalé"] == 1
    assert fa["mots"] == [("ٱللَّه", 1)] and fa["ouvertures"] == [("و كَان", 1)]

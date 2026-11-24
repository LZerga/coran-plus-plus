"""Lot 3, première partie : cases, liberté, liens (M-21 à M-23). Tests fixés avant le code."""

from pathlib import Path

import numpy as np
import pytest
import yaml

from etude import regles as RG

PARAMS = yaml.safe_load((Path(__file__).resolve().parents[1] / "parametres.yaml").read_text(encoding="utf-8"))
PT = {**PARAMS, "regles": {**PARAMS["regles"], "mode": "test"}}      # avant M-40 (encore utilisé par l'étape 7)


def test_moities():
    a, b = RG.moities(PARAMS)
    assert len(a) == len(b) == 57 and not a & b and a | b == set(range(1, 115))
    assert RG.moities(PARAMS) == (a, b)


def test_place_du_cadre():
    from etude.groupes import Cadre
    cad = Cadre(("a", "b", "c"), (0, 2))
    assert RG.place(list("xabyzc"), cad) == [1, 2, 5]
    assert RG.place(list("abyyyc"), cad) is None          # écart de 3 : trop grand
    assert RG.remplissages(list("xabyzcw"), cad, [1, 2, 5]) == {"avant": "x", "écart 2": "y z", "après": "w", "fin": "Ø"}
    assert RG.remplissages(list("abc"), cad, [0, 1, 2]) == {"avant": "^", "écart 2": "Ø", "après": "$", "fin": "Ø"}


def test_cadre_de_fleche():
    from etude.pairs import El
    mk = lambda ws: [El(form=w, base=w, root="", kind="root", has_pron=False, has_prefix=False, ref=f"1:1:{i}") for i, w in enumerate(ws, 1)]  # noqa: E731
    cad = RG.cadre_de_fleche(mk("a b x c".split()), mk("a b y z c".split()))
    assert cad.formes == ("a", "b", "c") and cad.ecarts == (0, 2)


def test_apres_et_fin():
    """« après » et « fin » ne sont pas indépendantes par construction : seules les lignes qui ont un mot dans les
    deux cases comptent pour leur lien (M-23)."""
    L = [RG.Ligne(0, 1, "1:1", "fin de verset", "", {"après": "$", "fin": "Ø"}),
         RG.Ligne(1, 1, "1:2", "fin de verset", "", {"après": "a", "fin": "Ø"}),
         RG.Ligne(2, 1, "1:3", "fin de verset", "", {"après": "a", "fin": "b"})]
    assert [l.texte for l in RG.lignes_du_lien(L, "après", "fin")] == [2]
    assert len(RG.lignes_du_lien(L, "après", "clôture")) == 3


def test_variantes_grammaticales():
    info = {"qa": {("q", "NOM")}, "qab": {("q", "ACC")}, "r": {("r", "ACC")}, "Lqa": {("q", "ACC")}}
    assert RG.variantes_grammaticales("x qa", "x qab", info)
    assert not RG.variantes_grammaticales("x qa", "x Lqa", info)        # l'article, pas la terminaison
    assert not RG.variantes_grammaticales("x qa", "x r", info)          # base différente
    assert not RG.variantes_grammaticales("qa x", "qab y", info)        # deux mots différents
    assert not RG.variantes_grammaticales("qa", "qa", info)


def test_liberte():
    assert RG.liberte(["a"] * 6) == 0
    assert RG.liberte(["a", "b"] * 3) == pytest.approx(1.0)


def test_permutation():
    rng = np.random.default_rng(1)
    x = np.array([0, 1] * 20)
    t = RG.test_lien(x, x.copy(), None, 199, rng)
    assert t["p"] < 0.01 and t["p_raref"] < 0.01 and t["coins_manquants"] == 2    # lien parfait : 2 coins manquants
    y = np.array([0, 0, 1, 1] * 10)
    assert RG.test_lien(x, y, None, 199, rng)["p"] > 0.2                     # indépendants
    r1 = RG.test_lien(x, y, None, 199, np.random.default_rng(5))
    assert r1 == RG.test_lien(x, y, None, 199, np.random.default_rng(5))     # reproductible


@pytest.fixture(scope="module")
def lot3():
    from etude import corpus as C, groupes as G, portes as PO, recensement as R
    units = C.load()
    r = R.recenser(units, "souple", PARAMS)
    a, _ = RG.moities(PARAMS)
    po = PO.ouvrir(r, PARAMS, a)                      # porte de travail du lot 3 (M-24)
    vv, av = PO.vue(po.fiches, "variation", PARAMS), PO.vue(po.fiches, "a_verifier", PARAMS)
    e = G.etage2(r, PARAMS, aretes=[(f.a, f.b) for f in vv])
    return r, e, RG.etage3(units, r, e, PARAMS, vv, av, mode="test")


def test_statuts_et_rien_efface(lot3):
    r, e, t = lot3
    statuts = {"pas assez de cas", "observé", "au-dessus du hasard", "confirmé"}
    assert t.regles and all(x.statut in statuts | {"source à vérifier"} for x in t.regles)
    for x in t.regles:
        assert x.source in ("variation", "à vérifier")
        if x.source == "à vérifier":
            assert x.statut == x.statut_raref == "source à vérifier"
            continue
        assert (x.p_a is None) == (x.statut == "pas assez de cas") == (x.statut_raref == "pas assez de cas")
        assert x.statut_raref in statuts and x.statut_avec in statuts
        assert x.statut != "confirmé" or (x.q_a is not None and x.q_a <= PARAMS["regles"]["fdr"])
    assert len(t.cases) >= len({c.cadre for c in t.cases})
    assert all(x.y == "rime" for x in t.regles if x.construction)      # seule la rime peut être forcée (M-23)
    assert any(x.grammaire for x in t.regles)                           # M-25 : des liens portent la marque


def test_exemple_du_document_point_de_choix(lot3):
    """La 4e case de 13:3 et de 16:11 (لَـَٔايَٰت / لَـَٔايَة) est un point de choix d'un cadre qui porte les deux textes
    (cherché par référence, sans littéral arabe)."""
    r, e, t = lot3
    k = {ref: next(i for i, x in enumerate(r.textes) if ref in x.refs and len(x.forms) == 6) for ref in ("13:3", "16:11")}
    a, b = r.textes[k["13:3"]].forms[3], r.textes[k["16:11"]].forms[3]
    assert any(c.point_de_choix and {a, b} <= set(c.remplissages) for c in t.cases
               if {k["13:3"], k["16:11"]} <= set(c.textes))


def test_lot4_cadres_courts(lot3):
    """M-26 : des cadres de 2 formes, cherchés dans tout le Coran, avec leur hasard de répétition ; rien n'est retiré."""
    from etude import corpus as C
    r, e, _ = lot3
    t4 = RG.etage4(C.load(), r, e, PARAMS)
    assert t4.cadres and all(len(c.cadre.formes) == 2 for c in t4.cadres)
    assert all(c.hasard is not None for c in t4.cadres)
    assert set(t4.statut_cadre.values()) <= {"au-dessus du hasard", "non distinct du hasard"}
    assert {str(c.cadre) for c in t4.cadres} <= set(t4.analyse.lignes)          # tous analysés, même ceux du hasard


def test_rimes_casuelles():
    """M-27 : une partie des versets finit par l'alif du tanwin de l'accusatif ; jamais un verset dont le dernier mot
    porte un pronom."""
    from etude import corpus as C
    u = C.load()
    c = RG.rimes_casuelles(u)
    assert 500 < sum(c.values()) < len(c)
    last = u[~u.basmala].groupby(["sura", "aya"]).tail(1)
    assert not any(c[f"{s}:{a}"] for s, a, p in zip(last.sura, last.aya, last.has_pron) if p)


def test_lot5_catalogue(lot3):
    """M-28 : chaque fiche porte au moins un lien fort ; les changements liés relient deux cases ; un changement dit
    indépendant avait au moins 16 lignes dans chaque moitié ; un invariant n'a qu'un remplissage."""
    from etude import catalogue as CT
    r, e, t = lot3
    cat = CT.construire({"3": t}, PT)
    assert cat.fiches and all(any(CT._statut(g) in CT.FORTS for g in f.liens) for f in cat.fiches)
    assert all(g.y not in RG.CONTEXTES and g.x not in RG.CONTEXTES for _, g in cat.lies + cat.independants)
    assert all(g.n_a >= CT.LIGNES_PUISSANCE and g.n_b >= CT.LIGNES_PUISSANCE for _, g in cat.independants)
    assert all(len(c.remplissages) == 1 and c.n_lignes >= PARAMS["regles"]["lignes_min"] for _, c in cat.invariants)


def test_etape7(lot3):
    """M-29 : rien n'est appris sur B ; la couverture est une part ; chaque prédiction porte un mot vu dans A."""
    from etude import surgeneration as SG
    r, e, t = lot3
    t7 = SG.etage7({"3": t}, PARAMS)
    s = SG.resume(t7)
    assert t7.cadres and 0 <= s["couverture_B"] <= 1
    assert all(c.acceptees_b + c.refus_mot + c.refus_lien == c.lignes_b for c in t7.cadres)
    assert all(c.permises >= c.ecrites_a for c in t7.cadres)
    a, b = RG.moities(PARAMS)
    assert all(int(p.ref.split(":")[0]) in b for p in t7.predictions)
    assert 0 <= s["reussite_hasard"] <= 1 and 0 <= s["reussite_regles"] <= 1


# ---------------------------------------------------------------- M-40 : تكرارات sur le Coran entier (fixés avant calcul)

@pytest.fixture(scope="module")
def lot3_tikrar():
    from etude import corpus as C, groupes as G, portes as PO, recensement as R
    units = C.load()
    r = R.recenser(units, "souple", PARAMS)
    po = PO.ouvrir(r, PARAMS)                          # porte du Coran entier
    vv, av = PO.vue(po.fiches, "variation", PARAMS), PO.vue(po.fiches, "a_verifier", PARAMS)
    e = G.etage2(r, PARAMS, aretes=[(f.a, f.b) for f in vv])
    return r, e, RG.etage3(units, r, e, PARAMS, vv, av, mode="tikrar")


def test_tikrar_lectures(lot3_tikrar):
    """Comptes cohérents ; « toujours » = aucune exception ; le hasard n'est qu'une marque ; pas de moitiés."""
    r, e, t = lot3_tikrar
    pr = PARAMS["regles"]
    assert t.moitie_a == set()
    lectures = {"pas assez de cas", "parfois", "le plus souvent", "toujours"}
    assert t.regles and all(g.statut in lectures for g in t.regles)
    for g in t.regles:
        if g.combinaison:
            assert g.quand_x == len(g.suivent) + len(g.exceptions)
            assert g.sourates <= len(g.suivent)
        if g.statut == "pas assez de cas":
            assert not g.marque_hasard
            continue
        assert g.quand_x >= pr["lignes_min"] and g.p_a is not None and 0 < g.part <= 1
        assert (g.statut == "toujours") == (not g.exceptions)
        assert g.statut != "le plus souvent" or g.part >= pr["souvent_min"]
        assert g.statut != "parfois" or g.part < pr["souvent_min"]
        assert not g.marque_hasard or g.q_a <= pr["fdr"]
    assert any(g.statut == "parfois" and g.marque_hasard for g in t.regles) or \
        any(g.statut == "toujours" and not g.marque_hasard for g in t.regles)          # la marque ne filtre pas


def test_tikrar_catalogue(lot3_tikrar):
    from etude import catalogue as CT
    r, e, t = lot3_tikrar
    cat = CT.construire({"3": t}, PARAMS)
    pr = PARAMS["regles"]
    assert cat.fiches and all(f.liens and all(CT.net(g, pr) for g in f.liens) for f in cat.fiches)
    assert all(g.statut == "parfois" and g.n_a >= CT.LIGNES_PUISSANCE for _, g in cat.independants)

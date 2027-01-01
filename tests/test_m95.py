"""M-95 : la description arrêtée (couleurs au seul comparateur, marques, registre, pied, nombres, calcul entier)."""

import json
from types import SimpleNamespace

from etude import archives
from etude import couleurs as CL
from etude import pages
from etude import pages_registre as PRE
from etude import pairs as P
from etude import plan
from etude import tout


def _e(f, r=None, base=None):
    return P.El(f, base or f, r, "root" if r else "harf", False, False)


def _t(s):
    return [_e(w) for w in s.split()]


def test_orange_ou_qu_il_soit_et_vis_a_vis():
    """M-93 (2) : un couple de même racine est orange même hors d'un même trou (ici, déplacé)."""
    a = [_e("يُنفِقُون", "نفق"), _e("قَال", "قول"), _e("ٱلنَّاس", "نوس")]
    b = [_e("قَال", "قول"), _e("ٱلنَّاس", "نوس"), _e("أَنفَقُوا", "نفق")]
    ca, cb = CL.codes(a, b)
    assert ca[0].startswith("r2=3:نفق") and cb[2].startswith("r0=3:نفق")   # M-96 (2) : passé de l'autre côté, marqué ⇄
    assert ca[1:] == ["b0", "b1"] and cb[:2] == ["b1", "b2"]


def test_waw_soulignee_et_place_non_unique():
    """M-93 (3) : la واو seule est `w` ; un mot seul qui revient dans un des textes porte `+nu`."""
    ca, cb = CL.codes(_t("و قَال مِن مِن كِتَٰب"), _t("كِتَٰب و جَاء مِن"))
    assert ca[0].startswith("w") and CL.sorte(ca[0]) == "w"
    assert "nu" in CL.analyser(ca[2] if ca[2] != "." else ca[3])[4]
    assert CL.analyser(cb[0])[0] == "s"


def test_ordre_inverse_deux_mots_seuls_a_place_unique():
    """M-87 : 10:107 / 34:2 ; les deux mots sont marqués. Un mot seul décalé, sans inversion, ne l'est pas."""
    for ordre in CL.REGLES_ORDRE:
        ca, cb = CL.codes(_t("و هُو ٱلْغَفُور ٱلرَّحِيم"), _t("و هُو ٱلرَّحِيم ٱلْغَفُور"), ordre=ordre)
        assert ca == ["b0", "b1", "s3+x", "s2+x"] and cb == ["b0", "b1", "s3+x", "s2+x"]
        ca, cb = CL.codes(_t("و كَان ٱللَّه عَلِيما حَكِيما"), _t("و كَان عِند ٱللَّه وَجِيها"), ordre=ordre)
        assert ca == ["b0", "b1", "s3", ".", "."] and not any("x" in CL.analyser(t)[4] for t in ca + cb)
    ca, _ = CL.codes(_t("مِن و مِن ثُمّ"), _t("ثُمّ مِن"), ordre="places_uniques")   # M-95 : place non unique, rien
    assert not any("x" in CL.analyser(t)[4] for t in ca)


def test_croisements():
    assert CL.croisements([(0, 0), (1, 2), (2, 1)]) == {(1, 2), (2, 1)}
    assert CL.croisements([(0, 0), (1, 1)]) == set()


def test_html_classes_et_vis_a_vis():
    h = CL.html(["و", "قَال", "كِتَٰب"], ["w0", ".", "r1=1:كتب+nu"])
    assert h.startswith("<span class='tx'>") and "class='cw' data-i='0' data-p='0'" in h
    assert "class='cr nu' data-i='2' data-p='1'" in h and "même base" in h and "racine كتب" in h
    h = CL.html(["قَال"], ["r0=3:قول"])                  # M-96 (1) : la même racine a sa couleur
    assert "class='cq'" in h and "même racine قول" in h
    assert CL.analyser("s12+nu+x") == ("s", 12, None, None, {"nu", "x"}) and CL.analyser(".")[0] == "."


def test_milliers_espace_fine():
    h = pages.milliers("<p title='1,234'>12,824 paires ; 1,234,567 ; p < 0,001 ; 7,5 %</p><script>x=12,345</script>")
    assert "12 824" in h and "1 234 567" in h and "0,001" in h and "7,5 %" in h
    assert "title='1,234'" in h and "x=12,345" in h


def test_pied_de_page():
    from etude import trace
    h = pages.page("t", "<p>c</p>")
    assert "class='trace'" in h and "version 1.1" in h and trace.code() in h


def _rec():
    T = [SimpleNamespace(forms=f.split(), refs=r) for f, r in
         (("a b c", ["1:1", "2:3"]), ("a b d", ["1:2"]), ("x y", ["2:1"]), ("a b e", ["2:2"]))]
    return SimpleNamespace(textes=T, decoupage="souple")


def test_registre_chaque_paire_sous_ses_deux_textes():
    r = _rec()
    occ = [(0, "1:1"), (1, "1:2"), (2, "2:1"), (3, "2:2"), (0, "2:3")]
    rows = [{"a": 0, "b": 1, "couleurs": "b0 b1 . | b0 b1 .", "porte": "1", "marque": "", "id": "S00001"},
            {"a": 1, "b": 3, "couleurs": "b0 b1 . | b0 b1 .", "porte": "3", "marque": "à vérifier (A3)", "id": "S00002"}]
    reg = PRE.construire(occ, r, rows)
    assert reg["premiere"] == {0: (1, 0), 1: (1, 1), 2: (2, 2), 3: (2, 3)}
    assert [p[5] for p in reg["paires"][1]] == ["S00001", "S00002"]
    h1, c1 = PRE.page_sourate("souple", 1, r, reg, [1, 2])
    h2, c2 = PRE.page_sourate("souple", 2, r, reg, [1, 2])
    assert c1["textes"] == 2 and c2["textes"] == 2 and c2["renvois"] == 1        # « a b c » revient en 2:3
    assert "registre_souple_001.html#t0" in h2 and "à vérifier (A3)" in h1
    vus = []
    for h in (h1, h2):
        d = json.loads(h.split("id='donnees'>")[1].split("</script>")[0])
        vus += [x[5] for ps in d["p"].values() for x in ps]
    assert sorted(vus) == ["S00001", "S00001", "S00002", "S00002"]
    assert "class='e0' id='t2'" in h2                                          # « x y » : aucune paire


def test_navigation_entrees_pour_decrire():
    """M-95 : trois entrées ; M-114 : le segment seul devient une entrée à part, entre le matériau et les paires ; M-146 : les formules, à côté des paires."""
    ids = [e["id"] for e in plan.ETAGES if e["niveau"] == "description"]
    assert ids == ["materiau", "segment", "paires", "formules", "epars", "racines", "huruf"]
    assert "registre_" in plan.NAV_JS and "vue_a_verifier_souple.html" in archives.FICHIERS


def test_calcul_entier_dans_l_ordre():
    noms = [a[-1] for _, a in tout.ETAPES]
    assert noms[0] == "etude" and noms.index("etude.sortes") < noms.index("etude.pages_typologie")
    assert noms.index("etude.repetition") < noms.index("etude.pages_typologie") < noms.index("etude.audit")
    assert noms.index("etude.audit") < noms.index("etude.pages_audit")


def test_code_cite_garde_sa_virgule_et_arabe_isole():
    assert pages.milliers("<p>« <code>9,290</code> » et 9,290</p>") == "<p>« <code>9,290</code> » et 9 290</p>"
    assert plan._iso("1 651 racines, 7 685 صيغ ; 430") == "1 651 racines, 7 685 <bdi>صيغ</bdi> ; 430"


def test_les_pages_de_la_revue_ne_se_controlent_pas_elles_memes():
    from etude import audit as AU
    noms = AU.pages_du_calcul()
    assert "controle_description.html" not in noms and "evaluation_description.html" not in noms
    assert "materiau.html" in noms and "registre_souple.html" in noms


def test_les_etapes_en_fond_ne_dependent_que_du_calcul_principal():
    """M-142 : elles partent dès la fin du calcul principal ; elles sont parmi les étapes indépendantes."""
    from etude import tout as TO
    assert TO.EN_FOND <= TO.ENSEMBLE and TO.EN_FOND <= {a[-1] for _, a in TO.ETAPES[1:]}


def test_la_reprise_garde_les_etapes_reussies():
    """M-138 : on repart de la première étape qui a échoué, jamais après elle."""
    import pytest

    from etude import tout as TO
    e = [{"nom": n, "code_retour": 0} for n, _ in TO.ETAPES[:4]]
    assert [x["nom"] for x in TO.reussies({"code": "abc", "etapes": e})] == [n for n, _ in TO.ETAPES[:4]]
    assert TO.reussies({"code": "abc", "etapes": e})[0]["code"] == "abc"
    e[2]["code_retour"] = 1
    assert len(TO.reussies({"code": "abc", "etapes": e})) == 2
    with pytest.raises(SystemExit):
        TO.reussies({"code": "abc", "etapes": e, "fini": True})


def test_place_non_unique_au_survol_seulement():
    """M-96 (4) : le trait pointillé ne se voit qu'au survol ; la légende le dit."""
    assert ".nu:hover{" in pages.CSS and ".nu{" not in pages.CSS
    assert "class='cs nu'" not in CL.LEGENDE and "« place non unique »" in CL.LEGENDE

"""M-108 : la règle B des حروف dans la description, la vue des حروف."""

from etude import couleurs as CL
from etude import huruf as HU
from etude import pairs as P
from etude import vue_huruf as VH


def _t(*ws):
    out = []
    for k, w in enumerate(ws):
        if w.startswith("W"):
            out.append(P.El(w, w, "r" + w[1], "root", False, False, f"{w}{k}"))
        else:
            out.append(P.El(w, w, None, "harf", False, False, f"{w}{k}"))
    return out


def test_tajri_min_tahtiha(monkeypatch):
    """تَجْرِى مِن تَحْتهَا / تَجْرِى تَحْتهَا : le مِن d'un seul côté va à la vue des حروف (gris), les mots restent."""
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("Wa", "مِن", "Wb"), _t("Wa", "Wb")
    ca, cb = CL.codes(A, B, huruf="B")
    assert ca[1] == "h" and CL.sorte(ca[0]) != "." and CL.sorte(ca[2]) != "."
    assert "class='chf'" in CL.html(["a", "b", "c"], ca)


def test_regle_b_ancre_racine(monkeypatch):
    """فِى ٱلسَّمَاء / فِى ٱلسَّمَٰوَٰت : seule la règle B compte le فِى (même racine)."""
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("فِى", "Ws_x"), _t("فِى", "Ws_y")
    res = P.compare(A, B, choix="proche")
    assert res.matches[1][1] == 3
    ha, hb = HU.drapeaux(A), HU.drapeaux(B)
    assert HU.ancres(A, B, res, ha, hb, "A") == (set(), set())
    assert HU.ancres(A, B, res, ha, hb, "B") == ({0}, {0})
    assert CL.codes(A, B, huruf="B")[0][0] != "h" and CL.codes(A, B, huruf="A")[0][0] == "h"


def test_sans_regle_rien_ne_change(monkeypatch):
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("Wa", "مِن", "Wb"), _t("Wa", "Wb")
    assert "h" not in CL.codes(A, B)[0]


def test_vue_huruf_sortes(monkeypatch):
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("و", "لَا", "Wa", "مِن", "Wb", "Wq", "مَا"), _t("و", "لَا", "Wa", "Wb", "Wr", "مَا")
    res = P.compare(A, B, choix="proche")
    sa, sb, coa, cob, cat = VH.lire_paire(A, B, res, HU.drapeaux(A), HU.drapeaux(B), {})
    assert sa[0] == sa[1] == VH.SORTES[0]                 # و لَا : chaîne ancrée à Wa
    assert sa[3] == VH.SORTES[4]                          # مِن : en plus
    assert sa[6] == VH.SORTES[1]                          # مَا : partagé, sans ancre
    assert ("ajout", "مِن", (3,), ()) in cat
    assert VH.pont(A, HU.drapeaux(A), 3, coa) == (4, VH.PONTS[0])   # مِن touche Wb, commun


def test_huruf_deux_moteurs():
    """M-122 : le moteur 1 relit l'inventaire sans paire ; le moteur 2 compte en paires et en endroits, et s'arrête sur un écart."""
    import pytest

    from etude import corpus as C
    from etude import couleurs as CL
    from etude import huruf_coran as HC
    from etude import inventaire as IN
    from etude import text as T_
    from etude import variations as V
    u = C.load()
    inv = IN.construire(u)
    hs = HC.relever(inv)
    HC.controler(hs, inv)
    L = hs["لَا"]
    assert {"لَا", "فَلَا", "أَفَلَا"} <= set(L.formes) and L.occurrences == sum(len(v) for v in L.places.values())
    assert hs["مَا"].ailleurs["مَا"] > 0 and not hasattr(L, "paires")               # مَا est aussi un اسم : compté à part
    assert sum(n for f, n in hs["مَا"].plus_loin.items() if T_.skeleton(f) == "إلا") > 50          # مَا … إِلَّا
    with pytest.raises(ValueError):
        HC.controler(hs, inv.iloc[:-2000])
    els = {}
    for s in V.load_segments(u, "souple"):
        els.setdefault(" ".join(e.form for e in s.els), s.els)
    T = IN.textes(inv)
    a = next(t for t in T if "تَجْرِى مِن تَحْتهَا" in t and len(t.split()) < 9)
    b = next(t for t in T if "تَجْرِى تَحْتهَا" in t)
    ca, cb = CL.codes(els[a], els[b], huruf="B")
    x = {"id": "S1", "texte_a": a, "texte_b": b, "refs_a": T[a][0][0][0], "refs_b": T[b][0][0][0], "couleurs": CL.ecrire(ca, cb)}
    base_de = {r: b_ for r, b_, s in zip(inv["ref"], inv["base"], inv["sorte"]) if s == "harf"}
    h2, m = VH.mesurer([x], T, els, base_de, "proche")
    VH.controler(h2, m, inv)
    plus = h2["مِن"].sortes["en plus"]
    ici = {o[a.split().index("مِن")][0] for o in T[a]}
    libre = plus.endroits | h2["مِن"].sortes["partagé sans ancre"].endroits      # 9:100 a un autre مِن, plus haut
    assert ici <= libre and not ici & h2["مِن"].sortes[VH.SORTES[0]].endroits   # à toutes les places du texte A
    h2["مِن"].presente.add("1:1:1")
    with pytest.raises(ValueError):
        VH.controler(h2, m, inv)


def test_meme_base_seulement_avec_la_meme_racine():
    """M-122 : كُنَّا / لَكَ s'écrivent sur la même base ; un seul des deux a la racine."""
    from dataclasses import replace
    x = _t("Wa")[0]
    k, l = replace(x, form="كُنَّا", base="ك", root="كون"), replace(x, form="لَكَ", base="ك", root="")
    assert P.code(k, l) not in (1, 2) and P.code(k, replace(l, root="كون")) in (1, 2)


def test_un_harf_ne_coupe_pas_une_zone(monkeypatch):
    """La formule commune, puis tout diffère : une seule zone dans la vue des mots, même avec un لَا dedans."""
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("Wa", "Wb", "Wc", "لَا", "Wd", "We"), _t("Wa", "Wb", "Wc", "Wf", "Wg", "Wh", "Wi")
    res = P.compare(A, B, None)
    assert len(HU.zones_des_mots(res, HU.drapeaux(A), HU.drapeaux(B))) == 1


def test_un_harf_partage_sans_ancre_ne_separe_pas(monkeypatch):
    """يَٰأَيُّهَا ٱلَّذِين ءَامَنُوا X و لَا Y / … Z و لَا W : le و لَا partagé sans ancre ne fait pas deux zones."""
    monkeypatch.setattr(HU, "_CTX", ({}, {}))
    A, B = _t("Wa", "Wb", "Wc", "Wd", "و", "لَا", "We"), _t("Wa", "Wb", "Wc", "Wf", "و", "لَا", "Wg")
    res = P.compare(A, B, None)
    ha, hb = HU.drapeaux(A), HU.drapeaux(B)
    assert len(HU.zones_des_mots(res, ha, hb)) == 2
    assert len(HU.zones_des_mots(res, ha, hb, A=A, B=B)) == 1


def test_nom_porte_ordre_de_l_ancienne_porte():
    from etude import porte_huruf as PH
    assert PH.nom_porte({"1", "2", "3"}) == "1+2"
    assert PH.nom_porte({"3", "bases"}) == "3"
    assert PH.nom_porte({"racines", "courte"}) == "racines"


def test_familles_trois_reponses():
    """M-111 : A (false) écarte les paires « sans حروف » ; C (relue) écarte celles qui ne passent pas la relue ; B garde tout."""
    from types import SimpleNamespace as N
    from etude import portes as PO
    base = {"porte": {"familles_porte3": True, "familles_echelle": False}, "vues": {"variation_degre_min": 0.5,
                                                                                   "porte3_variation": ["A4", "A5"]}}
    fs = [N(porte="1", degre=0.9, lecture="", relue=True), N(porte="1", degre=0.9, lecture="", relue=False),
          N(porte="2", degre=0.9, lecture="sans حروف", relue=True)]
    def vue(mode):
        p = {**base, "porte": {**base["porte"], "familles_huruf": mode}}
        return [fs.index(f) for f in PO.vue_familles(fs, p)]
    assert vue(False) == [0, 1] and vue(True) == [0, 1, 2] and vue("relue") == [0, 2]

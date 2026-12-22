"""Validation humaine (M-31). Tests fixés avant le tirage."""

from etude import validation as VA


def _fiches():
    out = []
    for i in range(300):
        porte = "3" if i % 3 == 0 else "1"
        out.append({"porte": porte, "degre": "0.8" if i % 2 else "0.2", "texte_a": f"a{i}", "refs_a": "1:1",
                    "texte_b": f"b{i}", "refs_b": "1:2", "zones": "1"})
    return out


def test_tirage():
    c1, c2 = VA.tirer(_fiches()), VA.tirer(_fiches())
    assert [x["texte_a"] for x in c1] == [x["texte_a"] for x in c2]               # reproductible
    assert len(c1) == 100 and sorted(x["num"] for x in c1) == list(range(1, 101))
    for v, n in VA.PARTS.items():
        assert sum(x["vue"] == v for x in c1) == n


def test_page_a_l_aveugle():
    h = VA.page(VA.tirer(_fiches()))
    assert "a_verifier" not in h and "formule partagée" not in h and "degre" not in h
    assert h.count("class='item'") == 100


def test_mesures():
    cle = [{"num": "1", "vue": "variation"}, {"num": "2", "vue": "formule"}, {"num": "3", "vue": "a_verifier"},
           {"num": "4", "vue": "variation"}]
    rep = {1: ("oui", ""), 2: ("non", ""), 3: ("incertain", ""), 4: ("non", "pas la même chose")}
    m = VA.mesurer(cle, rep)
    assert m["vues"]["variation"]["oui"] == 1 and m["vues"]["variation"]["non"] == 1
    assert m["incertain"] == 1 and len(m["desaccords"]) == 1
    assert VA.kappa([("oui", "oui"), ("non", "non")]) == 1.0


# ---------------------------------------------------------------- M-47 (fixés avant le tirage)

def _fiches47():
    out = []
    for i in range(400):
        porte = ("bases", "racines", "courte", "1", "2")[i % 5]
        out.append({"porte": porte, "degre": "0.8" if i % 2 else "0.2", "suites": "2" if i % 3 else "4",
                    "texte_a": f"a{i}", "refs_a": "1:1", "texte_b": f"b{i}", "refs_b": "1:2", "zones": "1"})
    return out


def test_tirage_47():
    c1, c2 = VA.tirer_groupes(_fiches47()), VA.tirer_groupes(_fiches47())
    assert [x["texte_a"] for x in c1] == [x["texte_a"] for x in c2]
    assert len(c1) == 80 and sorted(x["num"] for x in c1) == list(range(1, 81))
    for g, (crit, n) in VA.GROUPES_47.items():
        assert sum(x["groupe"] == g for x in c1) == n and all(crit(x) for x in c1 if x["groupe"] == g)


def test_page_47_a_l_aveugle():
    h = VA.page(VA.tirer_groupes(_fiches47()), "t", "k47", "r.csv", "cle47.csv")
    for mot in ("racines", "bases", "courte", "témoin", "porte", "composition"):
        assert mot not in h
    assert h.count("class='item'") == 80 and "const N=80" in h


def test_mesures_47():
    cle = [{"num": str(i), "groupe": "bases"} for i in range(1, 4)] + [{"num": "4", "groupe": "racines"}]
    r = VA.mesurer_groupes(cle, {1: ("oui", ""), 2: ("oui", ""), 3: ("non", ""), 4: ("incertain", "")})
    assert r["groupes"]["bases"]["part_oui"] == 2 / 3 and r["groupes"]["bases"]["garde"] is True
    assert r["groupes"]["racines"]["part_oui"] is None and r["groupes"]["racines"]["incertain"] == 1


def test_resultats_47():
    cle = [{"num": str(i), "groupe": g, "texte_a": "x", "refs_a": "1:1", "texte_b": "y", "refs_b": "2:2",
            "composition": "1 identique(s)"} for i, g in enumerate(VA.GROUPES_47, 1)]
    rep = {1: ("oui", ""), 2: ("non", ""), 3: ("oui", ""), 4: ("oui", ""), 5: ("incertain", "")}
    h = VA.page_resultats47(VA.mesurer_groupes(cle, rep), cle, rep)
    assert "2 porte(s) sur 3" in h and "passe dans « à vérifier »" in h and h.count("<svg") == 1      # M-119
    rep[4] = ("non", "")       # le témoin « variation » tombe : la règle n'est pas appliquée
    assert "la règle n&#x27;est pas appliquée" in VA.page_resultats47(VA.mesurer_groupes(cle, rep), cle, rep)


# ---------------------------------------------------------------- M-48 (fixés avant le tirage)

def test_tirage_48_exclut_les_paires_deja_jugees():
    fs = _fiches47()
    deja = {("a3", "b3"), ("b8", "a8")}
    c = VA.tirer_groupes(fs, VA.GROUPES_48, VA.GRAINE_48, deja)
    assert len(c) == 40 and not {(x["texte_a"], x["texte_b"]) for x in c} & {("a3", "b3"), ("a8", "b8")}
    for g, (crit, n) in VA.GROUPES_48.items():
        assert sum(x["groupe"] == g for x in c) == n and all(crit(x) for x in c if x["groupe"] == g)
    assert all(x["porte"] in ("1", "2", "1+2") and float(x["degre"]) < 0.5 for x in c)
    h = VA.page(c, "t", "k48", "r.csv", "cle48.csv")
    assert "bloc de" not in h and "3 mots" not in h and "const N=40" in h


def test_verdict_et_resultats_48():
    g1, g2 = list(VA.GROUPES_48)
    cle = ([{"num": str(i), "groupe": g1, "texte_a": "x", "refs_a": "1:1", "texte_b": "y", "refs_b": "2:2", "suites": "3"}
            for i in range(1, 4)] +
           [{"num": str(i), "groupe": g2, "texte_a": "x", "refs_a": "1:1", "texte_b": "y", "refs_b": "2:2", "suites": "2"}
            for i in range(4, 7)])
    rep = {1: ("oui", ""), 2: ("oui", ""), 3: ("non", ""), 4: ("non", ""), 5: ("non", ""), 6: ("oui", "")}
    res = VA.mesurer_groupes(cle, rep, VA.GROUPES_48)
    assert VA.verdict48(res)[0] is True                  # 2/3 et 1/3
    assert "confirmé" in VA.page_resultats48(res, cle, rep)
    rep[5] = ("oui", "")                                 # 2/3 pour le bloc court : pas moins de la moitié
    assert VA.verdict48(VA.mesurer_groupes(cle, rep, VA.GROUPES_48))[0] is False


# ---------------------------------------------------------------- M-50 (fixés avant le tirage)

def _fiches50():
    out = []
    for i in range(600):
        porte = ("3", "3", "3", "1", "2")[i % 5]
        out.append({"porte": porte, "degre": "0.8" if i % 2 else "0.2", "suites": "2", "texte_a": f"a{i}", "refs_a": "1:1",
                    "texte_b": f"b{i}", "refs_b": "1:2", "zones": "2"})
    typo = [{"texte_a": f"a{i}", "texte_b": f"b{i}", "type": ("A4", "A5", "A3", "A1")[i % 4]} for i in range(600)]
    return VA.joindre_types(out, typo)


def test_tirage_50():
    fs = _fiches50()
    deja = {(f["texte_a"], f["texte_b"]) for f in fs[:40]}
    c = VA.tirer_groupes(fs, VA.GROUPES_50, VA.GRAINE_50, deja)
    assert len(c) == 70 and not {(x["texte_a"], x["texte_b"]) for x in c} & deja
    for g, (crit, n) in VA.GROUPES_50.items():
        assert sum(x["groupe"] == g for x in c) == n and all(crit(x) for x in c if x["groupe"] == g)
    h = VA.page(c, "t", "k50", "r.csv", "cle50.csv")
    for mot in ("A4", "A5", "A3", "témoin", "déplacé"):
        assert mot not in h


def test_verdict_50():
    gs = list(VA.GROUPES_50)
    cle, rep, n = [], {}, 0
    plan = {gs[0]: ["oui", "oui", "non"], gs[1]: ["oui", "non", "non"], gs[2]: ["oui", "non", "incertain", "oui", "non"],
            gs[3]: ["oui", "oui", "oui"]}
    for g, rs in plan.items():
        for r in rs:
            n += 1
            cle.append({"num": str(n), "groupe": g, "texte_a": "x", "refs_a": "1:1", "texte_b": "y", "refs_b": "2:2"})
            rep[n] = (r, "")
    res = VA.mesurer_groupes(cle, rep, VA.GROUPES_50)
    v = VA.verdict50(res)
    assert v[gs[0]] == "passe dans « variation »" and v[gs[1]] == "sort des vues de paires"
    assert v[gs[2]] == "reste « à vérifier »"                       # 2 oui sur 4 tranchés : la moitié
    assert "<svg" in VA.page_resultats50(res, cle, rep)       # M-119 : les points et leur marge
    rep[n] = ("non", ""); rep[n - 1] = ("non", "")                  # le témoin tombe
    assert all(x.startswith("rien") for x in VA.verdict50(VA.mesurer_groupes(cle, rep, VA.GROUPES_50)).values())


# ---------------------------------------------------------------- M-63 : rejugement à l'aveugle, zone incertaine

def _anciennes():
    out = []
    for v, plan in (("M-31", "oui oui oui oui oui oui oui non non incertain"), ("M-47", "oui oui non incertain incertain")):
        for k, r in enumerate(plan.split(), 1):
            out.append({"validation": v, "num_ancien": k, "reponse_ancienne": r, "commentaire_ancien": "",
                        "texte_a": f"x{len(out)}a", "refs_a": "1:1", "texte_b": f"x{len(out)}b", "refs_b": "1:2"})
    out.append({**out[0], "validation": "M-47", "num_ancien": 9})          # une paire jugée dans deux validations
    return out


def _typo(n_zone):
    base = {"composition": "continue · جزء court", "quantite": "0.6", "trous": "plusieurs mots", "marques": ""}
    return [{**base, "texte_a": f"za{i}", "refs_a": "3:1", "texte_b": f"zb{i}", "refs_b": "3:2"} for i in range(n_zone)]


def test_tirage_63():
    c = VA.tirer63(_anciennes(), _typo(10), par_reponse=2, zone_n=4)
    rej = [x for x in c if x["origine"] == "rejugée"]
    assert len({frozenset((x["texte_a"], x["texte_b"])) for x in c}) == len(c)          # aucune paire deux fois
    assert sum(x["validation"] == "M-31" for x in rej) == 5                              # 2 oui, 2 non, 1 incertain
    assert sum(x["origine"] == "zone incertaine" for x in c) == 4
    assert all(x["zone_incertaine"] == "oui" for x in c if x["origine"] == "zone incertaine")
    assert sorted(x["num"] for x in c) == list(range(1, len(c) + 1))
    h = VA.page(c, "t", "k63", "r.csv", "cle63.csv")
    for mot in ("M-31", "rejugée", "zone incertaine", "reponse_ancienne"):
        assert mot not in h


def test_accord_et_regles_63():
    assert VA.kappa_k([("oui", "oui"), ("non", "non"), ("incertain", "incertain")]) == 1
    a = VA.accord([("oui", "oui"), ("oui", "non"), ("non", "non"), ("incertain", "oui")],
                  {"oui": 0.5, "non": 0.25, "incertain": 0.25})
    assert a["identiques"] == 2 and a["tranchees_deux_fois"] == 3 and a["meme_sens"] == 2
    assert a["changements"]["incertain → tranché"] == 1 and a["changements"]["oui → non"] == 1
    assert abs(a["estimation_identiques"] - (0.5 * 0.5 + 0.25 * 1 + 0.25 * 0)) < 1e-9
    anc = _anciennes()
    cle = [{"num": str(i), "origine": "rejugée", "validation": x["validation"], "reponse_ancienne": x["reponse_ancienne"],
            "zone_incertaine": "non"} for i, x in enumerate(anc[:10], 1)]
    cle += [{"num": str(10 + i), "origine": "zone incertaine", "validation": "", "reponse_ancienne": "",
             "zone_incertaine": "oui"} for i in range(1, 7)]
    rep = {int(c["num"]): (c["reponse_ancienne"] or "oui", "") for c in cle}               # tout identique, zone : 6 oui
    res = VA.mesurer63(cle, rep, anc)
    v = VA.verdict63(res)
    assert v["R1 (cumuler ou lire par période)"] == "les 290 jugements se cumulent"
    assert v["R2 (zone incertaine, M-59 (3))"].startswith("non soutenue")
    rep[11] = rep[12] = ("incertain", "")                                                  # 2 incertains sur 6 : un tiers
    rep[1] = ("non", "")                                                                   # M-31 : un oui devient non
    rep[2] = ("non", "")
    v = VA.verdict63(VA.mesurer63(cle, rep, anc))
    assert v["R2 (zone incertaine, M-59 (3))"].startswith("soutenue")
    assert v["R1 (cumuler ou lire par période)"].startswith("les jugements se lisent par période")
    assert "<table" in VA.page_resultats63(VA.mesurer63(cle, rep, anc), [{**c, "num_ancien": "1", "commentaire_ancien": "",
                                                                          "texte_a": "x", "refs_a": "1:1", "texte_b": "y",
                                                                          "refs_b": "1:2"} for c in cle], rep)


def test_tirage_67():
    from etude import validation as V
    fiches = [{"texte_a": f"f{k}a", "texte_b": f"f{k}b", "refs_a": "1:1", "refs_b": "1:2", "porte": "1",
               "degre": "0.3" if k < 40 else "0.7", "suites": "2" if k < 20 else "3"} for k in range(60)]
    sq = [{"texte_a": f"s{k}a", "texte_b": f"s{k}b", "refs_a": "1:1", "refs_b": "1:2", "sans_mot_ancre": "1",
           "croisee": "0", "mots_ajoutes": "1" if k < 20 else "0", "squelette": "x … y ▢" if k < 20 else "x ▢"}
          for k in range(40)]
    sq.append({**sq[0], "texte_a": "f0a", "texte_b": "f0b"})           # une paire présente dans les deux sources
    deja = {frozenset(("f1a", "f1b"))}
    ch = V.tirer67({"fiches": fiches, "squelettes": sq}, deja)
    n = {g: sum(c["groupe"] == g for c in ch) for g in V.GROUPES_67}
    f0_en_g3 = any(c["texte_a"] == "f0a" and c["groupe"].startswith("G3") for c in ch)
    assert n["G1 partage faible"] == 19 - f0_en_g3           # f1 déjà jugée ; f0, si G3 l'a prise, n'est pas reprise
    assert [n[g] for g in ("G3 squelette enrichi", "G5 squelette non enrichi", "G2 formule partagée",
                           "G4 témoin variation")] == [15, 15, 20, 10]
    assert len({V._paire(c) for c in ch}) == len(ch) and frozenset(("f1a", "f1b")) not in {V._paire(c) for c in ch}
    assert sorted(c["num"] for c in ch) == list(range(1, len(ch) + 1))
    assert ch == V.tirer67({"fiches": fiches, "squelettes": sq}, deja)      # même graine, même tirage


def test_regles_67():
    from etude import validation as V

    def res(**parts):
        return {"groupes": {g: {"part_oui": parts.get(g.split()[0], 0.9)} for g in V.GROUPES_67}}
    v = V.verdict67(res(G1=0.4, G2=0.9, G3=0.9, G5=0.6))
    assert "tient" in v["R1 (M-48 bis revue)"] and "sépare" in v["R2 (le squelette, M-66)"]
    v = V.verdict67(res(G1=0.8, G3=0.9, G5=0.8))
    assert "fondre" in v["R1 (M-48 bis revue)"] and "ne sépare pas" in v["R2 (le squelette, M-66)"]
    assert "zone" in V.verdict67(res(G1=0.6))["R1 (M-48 bis revue)"]
    assert "rien" in V.verdict67(res(G4=0.5))["R1 (M-48 bis revue)"]

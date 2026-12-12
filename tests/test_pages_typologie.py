"""M-74 : une seule page pour la typologie (lue dans la table de la typologie)."""

from etude import pages_typologie as PTY


def ligne(forme, composition, a, b, trous="vide d'un côté", natures="ajout ou retrait de plusieurs mots", q=0.6):
    return {"type": f"{forme} · {composition}", "forme": forme, "composition": composition, "partie_commune": "x y",
            "groupe": "S1", "groupe_paires": "2", "groupe_textes": "3", "xy": "", "trous": trous, "natures": natures,
            "quantite": str(q), "type_ancien": "A3", "texte_a": a, "refs_a": "1:1", "texte_b": b, "refs_b": "2:2"}


def test_page_unique():
    rows = [ligne("début commun x ▢", "continue · formule", "a b c", "a b c d"),
            ligne("début commun x ▢", "continue · formule", "a b c e", "a b c"),
            ligne("cadre x ▢ y", "discontinue · mot", "a z b", "a w b", "un mot pour un mot", "deux mots sans racine", .5),
            ligne("sans partie commune", "—", "p", "q", "", "", 0)]
    h = PTY.page_typologie_unique(rows, "souple")
    for sec in ("id='lire'", "id='tableau'", "id='formes'", "id='composition'", "id='trous'", "id='natures'",
                "id='parties'", "id='vues'", "id='mesures'", "id='limites'"):
        assert sec in h
    assert "href='#c2-0'" in h and "id='c2-0'" in h            # la case mène à sa fiche
    assert "id='c6-6'" in h                                     # « sans partie commune », aucune composition
    assert "<mark>d</mark>" in h                                # les mots qui changent sont surlignés


def test_ancre_stable():
    assert PTY._ancre("cadre x ▢ y", "continue · formule") == "c0-0"
    assert PTY._ancre("sans partie commune", "—") == "c6-6"


def test_familles_redirection():
    """M-76 : l'ancien nom de la page des familles renvoie vers le nouveau."""
    from etude import pages_groupes as PG
    h = PG.REDIRECTION.format(n="familles_souple.html")
    assert "url=familles_souple.html" in h and "href='familles_souple.html'" in h


def test_plus_de_groupe_dans_la_section_des_parties():
    rows = [ligne("début commun x ▢", "continue · formule", "a b c", "a b c d")]
    h = PTY.section_parties(rows, "souple")
    assert "groupe" not in h.replace("groupe_", "") and "famille" in h


def test_fiche_claire_decoupe_et_phrase():
    """M-78 : un texte coupé sur sa partie commune ; la lecture d'une case sans jargon."""
    import collections
    from etude import cases as CA
    from etude import fiches_parties as FP
    f = "a b c d e f".split()
    assert FP.decouper(f, [(1, 1), (3, 2)]) == [("av", ["a"]), ("fixe", ["b"]), ("tr", ["c"]), ("fixe", ["d", "e"]),
                                                ("ap", ["f"])]
    c = CA.Case("après", "x", 3, collections.Counter({"w": 2, "bord": 1}))
    c.autres["bord"] = 1
    t = FP.phrase_case(c)
    assert "2 remplissages différents pour 3 textes" in t and "bord" in t and "genre" not in t


def test_niveaux_du_plan():
    """M-73 : chaque étage a un niveau connu ; la navigation les nomme."""
    from etude import plan
    ids = {n for n, _, _ in plan.NIVEAUX}
    assert all(e["niveau"] in ids for e in plan.ETAGES)
    n = plan.nav()
    assert "décrire" in n and "analyser" in n
    assert "vue_formule_partagee_souple.html" not in n and "familles_souple.html" in n

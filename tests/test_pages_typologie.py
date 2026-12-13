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


def test_fiche_en_tableau_colore():
    """M-80 : un même remplissage a la même couleur dans sa colonne ; une colonne toujours vide est retirée."""
    import collections
    from types import SimpleNamespace
    from etude import fiches_parties as FP
    textes = {0: "x y a", 1: "x y a", 2: "x y b", 3: "x y"}
    T = {k: SimpleNamespace(forms=v.split(), refs=[f"1:{k + 1}"]) for k, v in textes.items()}
    p = SimpleNamespace(pos={k: [(0, 2)] for k in T})
    h, couleurs = FP.matrice(p, T)
    assert couleurs["ap"] == {"a": FP.COULEURS[0]}             # « a » revient deux fois : une couleur ; « b » une fois : aucune
    assert "<th>avant</th>" not in h                           # la partie ouvre toujours le texte : pas de colonne « avant »
    assert h.count("Ø") == 1 and h.index("1:1") < h.index("1:3")


def test_fiche_de_la_page_des_parties():
    """M-81 : la fiche de la page des parties communes est le tableau coloré, repliée, avec les filtres."""
    from types import SimpleNamespace
    from etude import pages_parties as PPA
    from etude import parties as PA
    T = {0: SimpleNamespace(forms="x y a".split(), refs=["1:1"]), 1: SimpleNamespace(forms="x y a".split(), refs=["1:2"]),
         2: SimpleNamespace(forms="x y b".split(), refs=["1:3"])}
    p = PA.Partie("S1", "début commun x ▢", "x y", paires=[(0, 2), (1, 2)], pos={k: [(0, 2)] for k in T})
    h = PPA.fiche(p, {"S1": p}, T, {}, {"S1"}, "aya")
    assert h.startswith("<details class='fiche fcd' id='S1'") and "data-t='3'" in h
    assert "class='mxp'" in h and "Ses familles" in h and "aucune famille" not in h.split("Ses familles")[0]


def test_fiche_de_proche_en_proche():
    """M-82 : lignes rangées mot par mot depuis la partie, un seul ordre par place ; un mot par case, aligné."""
    from types import SimpleNamespace
    from etude import fiches_parties as FP
    textes = ["x a q s", "x b q s", "x a r", "x b q t", "x a q t", "x a", "x b r"]
    T = {k: SimpleNamespace(forms=v.split(), refs=[f"1:{k + 1}"]) for k, v in enumerate(textes)}
    p = SimpleNamespace(pos={k: [(0, 1)] for k in T})
    h, couleurs = FP.matrice(p, T)
    ordre = [h.index(f">1:{k}<") for k in (6, 1, 5, 3, 2, 4, 7)]
    # « x a » s'arrête : d'abord ; puis a q s, a q t, a r ; puis b q s, b q t, b r (même ordre sous a et sous b)
    assert ordre == sorted(ordre)
    assert "colspan='3'>après" in h and set(couleurs["ap"]) == {"a", "b"}
    assert h.count("class='v k0'") == 4 and "class='p0'" in h          # « q » revient plus loin : couleur pâle


def test_prolongements_en_arbre():
    """M-82 : la partie plus courte, la fiche, les plus longues ; les mots ajoutés en couleur ; les morceaux en tableau."""
    from etude import fiches_parties as FP
    from etude import parties as PA
    assert FP.ajoutes("b c", "a b c d") == "<span class='aj'>a</span> <span class='gr'>b c</span> <span class='aj'>d</span>"
    a = PA.Partie("S1", "début commun x ▢", "x y", pos=dict.fromkeys(range(5), []))
    b = PA.Partie("S2", "début commun x ▢", "x y z", pos=dict.fromkeys(range(3), []), parent="S1")
    a.enfants = ["S2"]
    par = {"S1": a, "S2": b}
    h = FP.prolongements(a, par, "", {"S1", "S2"})
    assert "cette fiche" in h and "plus longue" in h and "<a href='#S2'>" in h and "<span class='aj'>z</span>" in h
    c = PA.Partie("S3", "cadre x ▢ y", "x … w", pos=dict.fromkeys(range(4), []), morceaux=[("x", None), ("w", "S1")])
    h = FP.prolongements(c, par, "", {"S1"})
    assert "morceau 1" in h and "pas une partie commune à lui seul" in h and "<a href='#S1'>" in h

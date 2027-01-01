"""M-128 : ce qui reste hors des portes : le compte, l'échelle, les cas lus un par un."""

import pytest

from etude import dehors as D
from etude import pages_dehors as PD
from etude.chemins import SORTIES


@pytest.fixture(scope="module")
def o():
    if not (SORTIES / "tables" / "fiches_souple.csv").exists():
        pytest.skip("pas de porte calculée")
    return D.calculer()


def _lien(o, r, debut="", d="souple"):
    """Le lien du texte, comme s'il était dehors : beaucoup de ces exemples sont entrés dans le registre (M-137, M-138)."""
    L = o["d"][d]["L"]
    k = next(k for k, t in enumerate(L) if r in t.refs and debut in t.cle)
    l, m = D.lier(L, [k], 0.02)[k], D.memes_moules(L, [k])
    l.classe = D.classer(l, k in m)
    if l.classe == 3:
        l.autre = L[min(m[k], key=lambda j: (abs(j - k), j))].cle
    return L[k], l


def test_chaque_texte_une_fois(o):
    for d, x in o["d"].items():
        assert len(x["dehors"]) == len(x["L"]) - len(o["paires"][d]) == sum(x["resume"]["classes"].values())
        assert set(x["liens"]) == set(x["dehors"])
        for k in x["dehors"]:
            l = x["liens"][k]
            assert l.autre != x["L"][k].cle or l.classe == 0
            assert all(i < len(x["L"][k].mots) for i in l.a)
    assert not set(o["versets"]) & {r for d in o["T"] for c in o["paires"][d] for r in o["T"][d][c].refs}


def test_les_liens_sont_vrais(o):
    """Relu sans l'index : une suite est bien une suite des deux côtés, avec les mêmes clés."""
    for d, x in o["d"].items():
        for k in x["dehors"]:
            t, l = x["L"][k], x["liens"][k]
            if l.classe not in (1, 2, 4):
                continue
            a, cle = o["T"][d][l.autre], "rac" if l.classe == 4 else "base"
            assert list(l.a) == list(range(l.a[0], l.a[-1] + 1)) and list(l.b) == list(range(l.b[0], l.b[-1] + 1))
            assert [getattr(t, cle)[i] for i in l.a] == [getattr(a, cle)[i] for i in l.b]
            assert l.part >= 0.5 and not l.frequents
            if l.classe == 1:
                assert len(l.a) == len(t.mots)


@pytest.mark.parametrize("r, autre", [("93:9", "93:10"), ("35:20", "35:21"), ("82:14", "82:13")])
def test_le_meme_moule(o, r, autre):
    _, l = _lien(o, r)
    assert l.classe == 3 and autre in o["T"]["souple"][l.autre].refs


def test_tout_entier(o):
    assert _lien(o, "101:11")[1].classe == 1                                          # نَار حَامِيَة / 88:4 (79:44 est entré par la porte, M-137)
    assert _lien(o, "36:1")[1].classe == 8                                            # يس


def test_un_mot_repete_ne_cache_pas_deux_mots():
    f = lambda t: list(enumerate(t.split()))  # noqa: E731
    assert len({"a b a".split()[i] for i, _ in D._commune(f("a b a"), f("a c a b"))}) == 2
    assert D._commune(f("a b"), f("b a")) == []


def test_la_page(o):
    h = PD.page_dehors(o)
    assert "Ce qui reste dehors" in h and "hasard" not in h.lower()


def test_a_juger(o):
    """M-129 : chaque segment des classes 2 et 4 est dans une question et une seule ; les clés des réponses sont toutes différentes."""
    x = o["d"]["souple"]
    moules, entiers = D.a_juger(x)
    q = [k for _, ks in moules for k in ks if k in x["liens"] and x["liens"][k].classe == 3]
    e = [k for _, ks, _ in entiers for k in ks]
    assert sorted(q) == sorted(k for k in x["dehors"] if x["liens"][k].classe == 3)
    assert sorted(e) == sorted(k for k in x["dehors"] if x["liens"][k].classe == 1)
    for b, ks, ou in entiers:
        assert len(ks) + len(ou) >= 2 and all(tuple(x["L"][j].base[i:i + len(b)]) == b for j, i in ou)
    cles = [PD.signature(m) for m, _ in moules] + ["e " + PD.signature(b) for b, *_ in entiers]
    assert len(set(cles)) == len(cles)
    h = PD.page_juger(o)
    assert h.count("class='juge'") == len(cles) and "/reponses/" in h and "validation_m129" in h


def test_couleurs_de_la_page_a_juger(o):
    """9:30 / 33:4 : قَوْلهم / قَوْلكُم est de même base (orange), pas le même mot (bleu)."""
    L = o["d"]["souple"]["L"]
    a, b = (next(t for t in L if r in t.refs and "بِأَفْوَٰه" in t.cle) for r in ("9:30", "33:4"))
    pl = {i: i for i in range(len(a.mots))}
    h = PD._ligne(a, pl, PD.vis_a_vis(a, pl, [(b, pl)]), True)
    assert "class='cr'" in h and "class='f'" not in h


def test_les_reponses_du_dehors():
    """M-138 : 124 réponses gardées ; 86:8 (« j'hésite pour la 3 ») reste dehors ; un « non » ne donne aucune paire."""
    import collections
    import json

    from etude import portes as PO
    J = json.loads(PO.JUGEMENTS.read_text(encoding="utf-8"))
    assert collections.Counter(x["v"] for x in J) == {"oui": 116, "incertain": 6, "non": 2}
    assert not any(x["paires"] for x in J if x["v"] != "oui")
    P = {frozenset((p["a"], p["b"])) for x in J for p in x["paires"] if p["v"] == "oui"}
    assert len(P) == 475 and P <= PO.jugees() and all(len(p) == 2 for p in P)
    assert not any("رَجْعه لَقَادِر" in t for p in P for t in p) and sum(p["v"] == "incertain" for x in J for p in x["paires"]) == 4


def test_les_moules_entre_textes_du_registre():
    """M-139 : 128 paires, et aucune d'un moule qui a reçu « non » (إِنّه لَا ▢ ▢, إِنّه مِن ▢ ▢) ou « incertain »."""
    import collections
    import json

    from etude import portes as PO
    M, J = (json.loads(f.read_text(encoding="utf-8")) for f in (PO.MOULES, PO.JUGEMENTS))
    non = {x["question"] for x in J if x["v"] != "oui"}
    assert sum(len(x["paires"]) for x in M) == 128 and not non & {x["question"] for x in M}
    A = json.loads(PO.AUTRES.read_text(encoding="utf-8"))                                  # M-140 : ses 317 « oui »
    assert len(A) == 317 and {x["v"] for x in A} == {"oui"} and all(x["paires"] for x in A)
    assert sum(len(x["paires"]) for x in A) == 1900 and len(PO.jugees()) == 475 + 128 + 1900 + 1176 + 509 + 472 + 96 + 249      # M-151 : la dernière recherche
    B = json.loads(PO.MANQUANTES.read_text(encoding="utf-8"))                              # M-142 : les 320 questions fortes ; M-144 : les 217 autres, une par une
    assert collections.Counter(x["v"] for x in B) == {"oui": 320 + 204, "incertain": 12, "non": 1}
    assert sum(len(x["paires"]) for x in B if x["v"] == "oui") == 1176 + 509 and all(p["v"] == x["v"] for x in B for p in x["paires"])


def test_les_autres_questions(o):
    """Chaque texte du dehors des classes « même suite » et « par les racines » est dans une question ; rien de déjà en paire ; une formule n'est pas demandée."""
    x = o["d"]["souple"]
    qs, L = PD.questions(o), x["L"]
    for sorte, classe in (("suite", 2), ("racines", 4)):
        assert sorted(k for q in qs if q.sorte == sorte for k, _ in q.textes[:q.n]) == sorted(k for k in x["dehors"] if x["liens"][k].classe == classe)
    cles = [(q.sorte, PD.signature(q.cle)) for q in qs]
    assert len(set(cles)) == len(cles)
    for q in qs:
        cle = "rac" if q.sorte == "racines" else "base"
        assert len(q.textes) >= 2 and 0 <= q.part <= 1
        if q.sorte != "moule":
            assert all(tuple(getattr(L[k], cle)[pl[z]] for z in range(len(q.cle))) == q.cle for k, pl in q.textes)
        if q.sorte == "entier":
            k = q.textes[0][0]
            assert k not in x["liens"] and len({b for b, p in zip(L[k].base, L[k].plein) if p}) >= 2
    h = PD.page_autres(o, qs)
    assert h.count("class='juge'") == len(qs) and "validation_m139" in h

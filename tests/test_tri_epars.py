"""M-134 : les trois sortes, et les réponses de l'auteur attachées aux paires."""

import collections
import json

import pytest

from etude import epars_problemes as EP
from etude import tri_epars as TR
from etude import text as T


def test_les_reponses_gardees():
    J = json.loads(TR.JUGEMENTS.read_text(encoding="utf-8"))
    assert collections.Counter(x["reponse"] for x in J) == {"oui": 49, "non": 52, "incertain": 35, "partie": 3}
    av = TR.avis()
    assert len(av) == sum(len(x["paires"]) for x in J) == 292
    man = next(x for x in J if T.skeleton(x["equation"]) == T.skeleton("مَن … ٱللَّه"))          # M-135 : chacun des huit groupes à part
    assert man["reponse"] == "non" and len(man["paires"]) == 52 and all(p["v"] == ("oui" if "revu" in p else "non") for p in man["paires"])
    assert sum("revu" in p for x in J for p in x["paires"]) == 17                                 # M-136 : revenues avec leur ف


def test_une_partie_seulement():
    """إِن … ٱللَّه : oui entre deux groupes cochés (4:131, 2:143, 8:61, 8:62, 9:3), non ailleurs."""
    x = next(x for x in json.loads(TR.JUGEMENTS.read_text(encoding="utf-8")) if T.skeleton(x["equation"]) == T.skeleton("إِن … ٱللَّه"))
    coches = set(" ".join(x["groupes_coches"]).split())
    for p in x["paires"]:
        r = {":".join(z.split(":")[:2]) for z in p["refs"]}
        assert "revu" in p or (p["v"] == "oui") == (r <= coches), p["refs"]


def _p(id_, sorte, genre="", cle=(), a="a", b="b"):
    return EP.Paire(id_, a, b, [], sorte, True, cle, genre=genre)


def test_chaque_sorte_a_son_sort(monkeypatch):
    monkeypatch.setattr(TR, "avis", lambda: {frozenset("ab"): {"v": "non"}, frozenset("cd"): {"v": "oui"}, frozenset("ef"): {"v": "incertain"}})
    monkeypatch.setattr(TR, "repandus", lambda T: lambda c: {"rare": 5, "frequent": 900}[c[0]])
    fr, ra = (("مَا", "harf"), ("…", ""), ("frequent", "mot", "r")), (("مَا", "harf"), ("…", ""), ("frequent", "mot", "r"), ("…", ""), ("rare", "racine"))
    S = EP.G_SEPARE
    ps = [_p("1", EP.DEUX), _p("2", EP.COLLE), _p("3", EP.SEUL), _p("4", EP.SANS), _p("5", EP.RACINE, EP.G_RACINE), _p("6", EP.MOULE, S, fr), _p("7", EP.MOULE, S, fr, "c", "d"),
          _p("8", EP.MOULE, S, fr, "e", "f"), _p("9", EP.MOULE, S, fr, "g", "h"), _p("10", EP.RACINE, S, ra), _p("11", EP.INVERSE), _p("12", EP.MOULE, EP.G_MOULE)]
    assert list(TR.trier(ps, {}, {"repandu_max": 110}).values()) == [TR.RESTE, TR.FORMULE, TR.UN_SEUL, TR.MIXTE, TR.FORMULE_R, TR.NON, TR.JUGEE, TR.SAIT_PAS, TR.ATTEND, TR.RARE,
                                                                   TR.INV_ATTEND, TR.RESTE]


def test_l_ordre_inverse_par_couple_de_mots(monkeypatch):
    """M-138 : la réponse vaut pour l'ensemble exact des mots communs ; un « oui » déjà donné à la paire passe avant ; une paire entrée du dehors reste."""
    inv = TR.inverses()
    assert (inv["أرض", "سمو"], inv["أرض", "أله"], inv[("أله",)]) == ("oui", "non", "oui") and collections.Counter(inv.values()) == {"oui": 43, "incertain": 85, "non": 35}
    monkeypatch.setattr(TR, "inverses", lambda: {("أرض", "سمو"): "oui", ("أرض", "أله"): "non"})
    ps = [_p(str(n), EP.INVERSE, a=a, b=b) for n, (a, b) in enumerate(("ab", "cd", "ef", "gh"))] + [_p("4", EP.COLLE, a="i", b="j"), _p("5", EP.SANS, a="k", b="l")]
    for p, c in zip(ps, (("أرض", "سمو"), ("أرض", "أله"), ("أرض", "أله", "سمو"), ("أرض", "أله"))):
        p.croises = c
    monkeypatch.setattr(TR, "avis", dict)
    monkeypatch.setattr(TR.PO, "jugees", lambda d="souple": {frozenset("ij"), frozenset("kl")})
    assert list(TR.trier(ps, {}, {"repandu_max": 110}, {frozenset("gh"): "oui"}).values()) == [TR.INV_OUI, TR.INV_NON, TR.INV_ATTEND, TR.INV_OUI, TR.DEHORS, TR.DEHORS]


def test_je_ne_sais_pas_la_distance_decide():
    """M-145 : deux mots communs proches dans les deux textes, la paire reste ; loin, elle sort ; dans le même ordre, elle reste. La واو seule ne compte pas."""
    from types import SimpleNamespace as N
    T_ = {t: [[N(forme=m, racine=m if m in "ABC" else "", base=m) for m in t.split()]] for t in ("A x B", "B و y و A", "B x y A", "A x y z B", "A B")}
    sort = lambda a, b: TR.sans_avis(N(a=a, b=b, croises=("A", "B")), T_)  # noqa: E731
    assert sort("A x B", "B و y و A") == TR.INV_PROCHE and sort("A x B", "B x y A") == TR.INV_SAIT_PAS and sort("A x y z B", "A B") == TR.INV_DROIT
    assert TR.INV_PROCHE in TR.RESTENT and TR.INV_DROIT in TR.RESTENT and TR.INV_SAIT_PAS not in TR.RESTENT


def test_les_groupes_les_plus_lies_d_abord():
    """M-134 : 2:74 va avec 11:123 (بِغَٰفِل عَمَّا تَعْمَلُون) et non avec 41:22, plus faible mais cité plus tôt."""
    forts = {frozenset(("2:74", "41:22")): (1, 1, 3), frozenset(("2:74", "11:123")): (3, 2, 4)}
    assert EP.noyaux(["2:74", "11:123", "41:22"], forts) == [["2:74", "11:123"], ["41:22"]]
    assert EP.noyaux(["2:74", "41:22", "11:123"], forts) == [["2:74", "11:123"], ["41:22"]]


def test_chaque_paire_une_seule_fois():
    from etude.chemins import SORTIES
    import csv
    f = SORTIES / "tables" / "epars_equations.csv"
    L = list(csv.DictReader(open(f, encoding="utf-8-sig"))) if f.exists() else []
    if not L or "tri" not in L[0]:
        pytest.skip("tri pas encore calculé")
    assert len({x["id"] for x in L}) == len(L) and {x["tri"] for x in L} <= set(TR.SORTS)
    assert all((x["sorte"] == EP.COLLE) == (x["tri"] == TR.FORMULE) for x in L if x["tri"] != TR.DEHORS)


def test_la_paire_signalee_par_l_auteur():
    """16:84 / 48:22 : لِلَّذِين كَفَرُوا et ٱلَّذِين كَفَرُوا sont les deux mêmes mots, de la base jusqu'à l'équation."""
    from etude import inventaire as IN
    from etude import mots_epars as ME
    from etude import pairs as P
    from etude.chemins import SORTIES
    if not (SORTIES / "tables" / "inventaire_mots.csv").exists():
        pytest.skip("pas d'inventaire")
    inv = IN.lire()
    cx = EP.Contexte.lire()

    def mot(v, sq):
        r = next(r for r in inv[inv["ref"].str.startswith(v + ":")].itertuples() if T.skeleton(r.forme) == T.skeleton(sq))
        return ME.Mot(r.ref, r.forme, P.base_commune(r.forme, r.base, r.racine or None), r.racine, r.sorte)
    a, b = mot("16:84", "للذين"), mot("48:22", "ٱلذين")
    assert a.base == b.base and EP.poids(a, b, cx) == EP.P_CONST_BASE
    c, d = mot("2:25", "لهم"), mot("2:25", "به")                         # لَه n'est toujours pas بِه
    assert EP.poids(c, d, cx) == 0


def test_un_ancien_oui_garde_la_paire(monkeypatch):
    """M-135 : 30:21 / 46:12 et 6:148 / 22:52, un seul mot commun, jugées « oui » à l'aveugle : elles restent."""
    monkeypatch.setattr(TR, "avis", dict)
    ps = [_p("1", EP.SEUL), _p("2", EP.SEUL, a="c", b="d"), _p("3", EP.SEUL, a="e", b="f")]
    assert list(TR.trier(ps, {}, {"repandu_max": 110}, {frozenset("ab"): "oui", frozenset("cd"): "non"}).values()) == [TR.JUGEE, TR.UN_SEUL, TR.UN_SEUL]

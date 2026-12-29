"""M-124, M-125 : l'équation commune d'une paire éparse, sa sorte, son moule, les contrôles, les pages."""

import collections

import pytest

from etude import epars_problemes as EP
from etude import mots_epars as ME
from etude import pages_moules as PM
from etude import tri_epars as TR

CX = EP.VIDE


def _t(s, txt):
    """« r:forme » : mot de racine r ; « h:forme » : حرف ; sinon mot sans racine. La base est la forme sans son dernier chiffre."""
    out = []
    for i, w in enumerate(txt.split()):
        r, _, f = w.rpartition(":")
        out.append(ME.Mot(f"{s}:1:{i + 1}", f, f.rstrip("0123456789"), "" if r in ("", "h") else r,
                          "harf" if r == "h" else "racine" if r else "autre"))
    return out


def _sorte(a, b, serree=False, cx=CX):
    A, B = _t(1, a), _t(2, b)
    eq = EP.equation(A, B, cx)
    return EP.sorte_de(A, B, eq, serree, cx), eq, A, B


def test_les_sortes():
    assert _sorte("r:a x s:b", "r:a1 y z s:b")[0] == EP.DEUX                         # a / a1 : même base
    assert _sorte("r:a x s:b", "s:b y r:a")[0] == EP.INVERSE
    assert _sorte("r:a x s:b", "r:a y s:c")[0] == EP.RACINE                          # b / c : la racine seule
    assert _sorte("h:la t:z r:a", "h:la r:a")[0] == EP.MOULE
    assert _sorte("h:fi r:a s:b", "t:c h:fi r:a")[0] == EP.COLLE                     # فِى ٱلْأَرْض
    assert _sorte("man r:a hum s:b", "man t:c hum u:d")[0] == EP.SANS                # مَن … فَأُولَٰئِك هُم
    assert _sorte("t:z alladhin r:a", "alladhin r:a u:d")[0] == EP.BLOC              # ٱلَّذِين كَفَرُوا
    assert _sorte("r:a s:b", "s:b r:a", serree=True)[0] == EP.BLOC


def test_un_seul_mot():
    assert _sorte("s:b r:a h:in h:lam", "h:in h:lam t:c r:a")[1][-1][2] >= EP.P_BASE  # 2:265 / 2:279 : le mot plein passe avant فَإِن لَم
    assert _sorte("s:b r:a h:in h:lam", "h:in h:lam t:c r:a")[0] == EP.SEUL
    assert _sorte("ma r:a ma s:b", "ma t:c ma")[0] == EP.SEUL                        # مَا … مَا : une constante répétée
    assert _sorte("r:a x r:a", "r:a y r:a")[0] == EP.SEUL                            # un mot répété compte une fois


def test_mot_repete_ne_cache_pas_deux_mots():
    q, eq, A, B = _sorte("r:a s:b h:anna r:a", "s:b t:c r:a u:d h:anna r:a")
    assert q == EP.DEUX and {A[i].forme for i, *_ in eq} == {"a", "b", "anna"}


def test_harf_jarr_reste_seul():
    cx = EP.Contexte({"1:1:1": "P", "2:1:1": "P"}, {})
    _, eq, A, _ = _sorte("h:fi r:a s:b", "h:fi t:c r:a s:b", cx=cx)                  # فِى … سَبِيل ٱللَّه -> سَبِيل ٱللَّه
    assert [A[i].forme for i, *_ in eq] == ["a", "b"]
    _, eq, A, _ = _sorte("h:fi r:a", "h:fi r:a", cx=cx)
    assert [A[i].forme for i, *_ in eq] == ["fi", "a"]


def test_le_meme_mot():
    def m(forme, base, racine="", sorte="racine", ref="1:1:1"):
        return ME.Mot(ref, forme, base, racine, sorte)
    assert EP.poids(m("إِلَٰه", "إِلَٰه", "أله"), m("ٱللَّه", "ٱللَّه", "أله"), CX) == EP.P_RACINE
    assert EP.poids(m("مَا", "مَا", sorte="harf"), m("مَا", "مَا", sorte="autre"), CX) == 0
    cx = EP.Contexte({"1:1:1": "PRON", "1:1:2": "PRON"}, {"1:1:1": ("بِ",), "1:1:2": ()})
    assert EP.poids(m("بِه", "ه", sorte="autre"), m("لَه", "ه", sorte="autre", ref="1:1:2"), cx) == 0
    assert EP.poids(m("فَلَه", "ه", sorte="autre", ref="1:1:2"), m("لَه", "ه", sorte="autre", ref="1:1:2"), cx) == EP.P_CONST_BASE
    assert EP.poids(*_t(1, "و و"), CX) == 0


def test_le_moule():
    def ty(a, b):
        A, B = _t(1, a), _t(2, b)
        return EP.typer(A, B, EP.equation(A, B, CX), CX)
    assert ty("man r:a", "man r:a") == (EP.FAIT[3], EP.TENUE[1], (EP.MILIEU[0], EP.BORDS[0]))
    assert ty("man x r:a t:c", "man r:a") == (EP.FAIT[3], EP.TENUE[2], (EP.MILIEU[1], EP.BORDS[2]))
    assert ty("و man r:a x s:b t:c", "man r:a s:b t:c")[1] == EP.TENUE[4]
    assert ty("man h:la r:a", "man h:la s:b") == (EP.FAIT[2], EP.TENUE[1], (EP.MILIEU[0], EP.BORDS[2]))


def _ranges():
    A, B = _t(1, "r:a x s:b"), _t(2, "r:a y z s:b")
    a, b = (" ".join(m.forme for m in t) for t in (A, B))
    T = {a: [A], b: [B]}
    gr = ME.grouper([{"id": "S1", "texte_a": a, "texte_b": b, "couleurs": "s0 . s3 | s0 . . s2"}], T)
    return gr, T, *EP.ranger(gr, T, CX, {"densite_min": 0.25})


def test_controles_bloquants():
    gr, T, ps, noms = _ranges()
    EP.controler(ps, gr, T, CX)
    assert EP.nom(ps[0].cle, noms) == "a … b"
    with pytest.raises(ValueError):
        EP.controler([], gr, T, CX)
    ps[0].sorte = EP.COLLE
    with pytest.raises(ValueError):                                                  # relu sans l'équation : deux mots dans l'ordre
        EP.controler(ps, gr, T, CX)
    ps[0].sorte, ps[0].eq = EP.DEUX, ps[0].eq[::-1]
    with pytest.raises(ValueError):
        EP.controler(ps, gr, T, CX)


def test_les_pages():
    gr, T, ps, noms = _ranges()
    s = EP.resume(ps, {}) | {"tri": {p.id: TR.ATTEND for p in ps}}
    for f in PM.PAGES.values():
        assert "<h1>" in f(ps, noms, T, CX, s)
    ps[0].sorte, ps[0].genre = EP.MOULE, EP.G_SEPARE
    h = PM.page_juger(ps, noms, T, CX, s)
    assert f"data-k='{EP.signature(ps[0].cle)}'" in h and h.count("type='radio'") == 3


def test_petit_vide():
    """M-127 : ▢ du côté qui change ; ce que les deux bords ont en commun reste écrit."""
    cx = EP.Contexte({}, {}, {"1:1:1": ((), "قبل", ("هم",)), "1:1:2": ((), "قبل", ("ك",)), "1:1:3": (("ب", "ال"), "يوم", ()),
                              "1:1:4": (("ال",), "يوم", ()), "1:1:5": ((), "بعد", ()), "1:1:6": (("ف",), "بعد", ("ه",))})
    m = lambda k, f, b: ME.Mot(f"1:1:{k}", f, b, "r", "racine")  # noqa: E731
    a, b = m(1, "قبلهم", "قبل"), m(2, "قبلك", "قبل")
    assert EP.petit_vide(a, b, cx) == ("قبل\u0640▢", 2)
    assert EP.petit_vide(a, a, cx) == ("قبلهم", 0)
    assert EP.petit_vide(m(3, "باليوم", "يوم"), m(4, "اليوم", "يوم"), cx) == ("▢اليوم", 1)
    assert EP.petit_vide(m(5, "بعد", "بعد"), m(6, "فبعده", "بعد"), cx) == ("▢بعد▢", 3)      # د ne s'attache pas


def test_petit_vide_vrais_mots():
    """Les vrais mots du corpus : لِلَّه / ٱللَّه s'écrit ▢ٱللَّه ; أُولَٰئِك garde sa chaise."""
    from etude import inventaire as IN
    from etude import pairs as P
    from etude.chemins import SORTIES
    if not (SORTIES / "tables" / "inventaire_mots.csv").exists():
        pytest.skip("pas d'inventaire")
    inv, cx = IN.lire(), EP.Contexte.lire()

    def mots(prem, dern, racine):
        v = inv[(inv["racine"] == racine) & inv["forme"].str.startswith(prem) & inv["forme"].str.endswith(dern)]
        r = v.iloc[0]
        return ME.Mot(r["ref"], r["forme"], P.base_commune(r["forme"], r["base"], racine or None), racine, "racine" if racine else "autre")
    li, allah = mots("\u0644\u0650", P.LLAH, "أله"), mots("\u0671", P.LLAH, "أله")
    assert EP.petit_vide(li, allah, cx) == EP.petit_vide(allah, li, cx) == ("▢" + allah.forme, 1)
    o, fo = mots("\u0623\u064f\u0648", "\u0643", ""), mots("\u0641\u064e\u0623\u064f\u0648", "\u0643", "")
    assert EP.petit_vide(o, fo, cx) == ("▢" + o.forme, 1)


def test_le_genre():
    """M-130 : où est le mot plein : collé à une constante, à part d'un moule qui tient seul, ou tout séparé."""
    def g(a, b):
        q, eq, A, B = _sorte(a, b)
        assert q == EP.MOULE
        return EP.genre_de(A, B, eq)
    assert g("law t:c h:ma r:a", "law u:d h:ma r:a") == EP.G_COLLE                       # لَو … مَا فَعَلُوه
    assert g("huwa alladhi t:c r:a", "huwa alladhi u:d r:a") == EP.G_MOULE           # هُو ٱلَّذِى … جَعَل
    assert g("ma t:c r:a", "ma u:d r:a") == EP.G_SEPARE                              # مَا … ٱلْكِتَٰب


def test_les_noyaux():
    """Pas de chaîne : A lié à B, B lié à C, mais pas A à C : deux noyaux."""
    f = {frozenset(x) for x in ("AB", "BC", "DE", "EF", "DF")}
    assert EP.noyaux(list("ABCDEFG"), f) == [["D", "E", "F"], ["A", "B"], ["C"], ["G"]]


def test_mot_et_moule():
    cle = (("مَا", "harf"), ("…", ""), ("قول", "racine"), ("…", ""), ("مِن", "harf"), ("أَرْض", "mot", "أرض"), ("…", ""), ("كون", "racine"))
    assert EP.mot_du_moule(cle) == ("أَرْض", "mot", "أرض")
    assert EP.moule_seul(cle) == (("مَا", "harf"), ("…", ""), ("مِن", "harf"), ("▢", ""))


def test_une_racine_ne_suffit_pas():
    """M-130 (2) : [كون] … فِى ٱلْأَرْض se juge ; avec une constante de plus, l'équation est acceptée."""
    gr, T, ps, _ = _ranges()
    c = (("كون", "racine"), ("…", ""), ("فِي", "harf"), ("أَرْض", "mot", "أرض"))
    assert len(EP.moule_seul(c)) == 2 and len(EP.moule_seul((("لَو", "harf"), ("…", "")) + c)) > 2
    ps[0].sorte, ps[0].genre = EP.RACINE, EP.G_RACINE
    assert EP.place(ps[0]) == "à juger"
    ps[0].genre = EP.G_COLLE
    assert EP.place(ps[0]) == "acceptée"


def test_un_lien_qui_ne_dit_rien_de_plus():
    """M-131 : 4:87, 4:122 / 13:33, 22:18 : liés dans le registre, mais il n'y a entre eux que مَن … ٱللَّه."""
    T = {k: [_t(n, x)] for n, (k, x) in enumerate((("a", "man s:b h:min r:a u:c"), ("b", "man s:b h:min r:a u:d"),
                                                   ("c", "man v:e r:a h:fama lahu h:min w:f"), ("d", "man x:g r:a h:fama lahu h:min y:h")), 1)}
    forts = {frozenset(x) for x in ("ab", "ac", "ad", "bc", "bd", "cd")}
    cle = (("man", "autre"), ("…", ""), ("a", "mot", "r"))
    assert EP.noyaux(list("abcd"), forts) == [["a", "b", "c", "d"]]
    assert EP.noyaux(list("abcd"), EP.liens_proches(list("abcd"), cle, T, forts, CX)) == [["a", "b"], ["c", "d"]]


def test_le_fa_du_moule():
    """M-135 : مَن … فَـ▢ : un ف collé dans les deux textes, dans le même vide, après un ouvrant."""
    def paire(a, b, fa):
        A, B = _t(1, a), _t(2, b)
        cx = EP.Contexte({}, {r: ("فَ",) for r in fa})
        eq = EP.equation(A, B, cx)
        p = EP.Paire("S1", "a", "b", eq, EP.MOULE, True, EP.avec_fa(EP.ecrire_cle(A, B, eq, cx), EP.fa_du_moule(A, B, eq, cx)))
        p.petits = tuple((A[i].forme, 0) for i, *_ in eq)
        noms = {c: collections.Counter({c[0]: 1}) for c in p.cle if c[1]}
        assert EP.ecrire_moule(p, noms) == EP.nom(p.cle, noms)
        return EP.nom(p.cle, noms)
    assert paire("مَن x:a y:b r:z", "مَن v:c t:d r:z", {"1:1:3", "2:1:3"}) == f"مَن … {EP.FA} … z"
    assert paire("مَن r:z y:b", "مَن r:z t:d", {"1:1:3", "2:1:3"}) == f"مَن z … {EP.FA}"
    assert paire("مَن x:a y:b r:z", "مَن v:c t:d r:z", {"1:1:3"}) == "مَن … z"                  # un seul des deux textes
    assert paire("hum x:a y:b r:z", "hum v:c t:d r:z", {"1:1:3", "2:1:3"}) == "hum … z"           # pas d'ouvrant


def test_la_formule_de_la_paire():
    T = {"a": [_t(1, "x h:fi r:ard")], "b": [_t(2, "h:fi r:ard s:y")]}
    p = EP.Paire("S1", "a", "b", EP.equation(T["a"][0], T["b"][0], CX), EP.COLLE, True)
    assert EP.formule_de(p, T, {("fi", "ard")}) == "fi ard" and EP.formule_de(p, T, set()) == ""

"""M-83 (seconde lecture de la forme) et M-84 (sorte de la partie commune ; règle « sans racine »)."""

from types import SimpleNamespace

from etude import contenus as CO
from etude import formes as FM
from etude import pairs as P
from etude import seconde_lecture as SL
from etude import sortes as SO


def _e(f, r=None, k=None):
    return P.El(f, f, r, k or ("root" if r else "harf"), False, False)


A = [_e("و"), _e("مَا"), _e("أَنفَقْتُم", "نفق"), _e("مِن"), _e("نَفَقَة", "نفق"), _e("فَإِنّ"), _e("ٱللَّه", "أله")]
B = [_e("و"), _e("مَا"), _e("تُنفِقُوا", "نفق"), _e("مِن"), _e("شَىْء", "شيأ"), _e("فَإِنّ"), _e("ٱللَّه", "أله")]
Q = {"و", "مَا", "مِن", "فَإِنّ", "ٱللَّه"}


def test_premiere_lecture_inchangee():
    """Par défaut, `forme` ne change pas : le couple de même racine reste dans le trou, مِن seul au milieu ne compte pas."""
    f = FM.forme(A, B, Q, sans_isoles=True)
    assert CO.contenu(A, f) == "و مَا … فَإِنّ ٱللَّه" and f.forme == "cadre x ▢ y"


def test_seconde_lecture_place_de_racine():
    """M-83 : le couple أَنفَقْتُم / تُنفِقُوا devient une place [نفق], qui se colle à و مَا et à مِن."""
    y = SL.lire_paire(A, B, Q)
    assert y["partie_2"] == "و مَا [نفق] مِن … فَإِنّ ٱللَّه" and y["places"] == ["نفق"]
    assert y["composition_1"] == "discontinue · جزء court" and y["composition_2"] == "discontinue · formule"


def test_meme_base_sans_racine_reste_dans_le_trou():
    a = [_e("قَال"), _e("هُو"), _e("ذَٰلِك")]
    b = [_e("قَال"), _e("هُم"), _e("ذَٰلِك")]
    a[0] = _e("قَال", "قول")
    b[0] = _e("قَال", "قول")
    a[1] = P.El("هُو", "هُ", None, "harf", True, False)
    b[1] = P.El("هُم", "هُ", None, "harf", True, False)
    y = SL.lire_paire(a, b, set())
    assert "[" not in y["partie_2"]


def test_controle_et_tirage_reproductibles():
    lignes = [dict(a=2 * k, b=2 * k + 1, forme_1="début commun x ▢", forme_2="début commun x ▢", partie_1="x",
                   partie_2=f"x [{'r' if k % 2 else 's'}]", composition_1="", composition_2="", places=["r"],
                   meme_base_sans_racine=0) for k in range(6)]
    c1, c2 = SL.controle(lignes, tirages=20), SL.controle(lignes, tirages=20)
    assert c1 == c2 and c1["observe"] == 2
    T = {k: SimpleNamespace(forms=[f"m{k}"], refs=[f"1:{k + 1}"]) for k in range(12)}
    t = SL.tirer(lignes, T, n=4)
    assert len(t) == 4 and {x["A_est"] for x in t} <= {"première lecture", "seconde lecture"}
    assert all("x" in (x["ecriture_A"], x["ecriture_B"]) and x["ecriture_A"] != x["ecriture_B"] for x in t)


def test_sorte_de_la_partie():
    f = FM.forme(A, B, Q, sans_isoles=True)
    assert CO.sorte(A, f) == "mêlée"                              # و مَا (sans racine) … ٱللَّه (à racine)
    g = FM.Forme(len(A), len(B), [(0, 0, 2)], 0, True, True, False, 0, False, 2)
    assert CO.sorte(A, g) == "sans racine seulement"
    assert CO.sorte(A, FM.Forme(1, 1, [], 0, True, False, False, 0, False, 0)) == ""


def test_regle_sans_racine():
    """M-84 (4) : ٱللَّه (à racine, surveillé) seul au milieu compte avec la règle « sans racine »."""
    a = [_e("قُل", "قول"), _e("إِنّ"), _e("ٱللَّه", "أله"), _e("غَفُور", "غفر")]
    b = [_e("و"), _e("كَان"), _e("ٱللَّه", "أله"), _e("عَلِيم", "علم")]
    q = {"إِنّ", "ٱللَّه", "و", "كَان"}
    assert FM.forme(a, b, q, sans_isoles=True).forme == "sans partie commune"
    y = SO.lire_paire(a, b, q)
    assert y["forme_3"] == "milieu ▢ x ▢" and y["ajoutes"] == ["ٱللَّه"] and y["partie_3"] == "ٱللَّه"

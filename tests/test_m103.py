"""M-103 : la typologie des mots ; deux mots face à face, case par case."""

from etude import pairs as P
from etude import typologie_mots as TM


def _e(f, base, root=None, kind="root"):
    return P.El(f, base, root, kind, False, False)


def _c(av, base, ap):
    return {"avant": av, "base": base, "apres": ap, "autre": []}


def test_meme_base_lettre_et_pronom():
    """ٱلرَّسُول / رَسُوله : même base, l'article d'un seul côté, le pronom d'un seul côté (caché avant M-103)."""
    t = TM.type_couple(_e("ٱلرَّسُول", "رسول", "رسل"), _e("رَسُوله", "رسول", "رسل"),
                       _c(["ٱل"], "رَّسُول", []), _c([], "رَسُول", ["ه"]))
    assert t == {"base": "même base", "avant": "d'un seul côté", "apres": "d'un seul côté"}


def test_autre_racine_memes_cases():
    """فَٱتَّقُوا / فَٱعْبُدُوا : autre racine, mais le même فَ et le même pronom."""
    t = TM.type_couple(_e("فَٱتَّقُوا", "ٱتَّق", "وقي"), _e("فَٱعْبُدُوا", "ٱعْبُد", "عبد"),
                       _c(["فَ"], "ٱتَّقُ", ["وا"]), _c(["فَ"], "ٱعْبُدُ", ["وا"]))
    assert t == {"base": "autre racine : deux mots à racine", "avant": "même", "apres": "même"}


def test_alif_du_tanwin():
    t = TM.type_couple(_e("عَذَاب", "عذاب", "عذب"), _e("عَذَابا", "عذاب", "عذب"),
                       _c([], "عَذَاب", []), _c([], "عَذَابا", []))
    assert t["base"] == "même base, écrite autrement" and t["avant"] == t["apres"] == "rien"


def test_meme_sigha_et_cases_par_lettres():
    assert TM.type_couple(_e("و", "و", None, "harf"), _e("و", "و", None, "harf"), None, None)["base"] == "même صيغة"
    assert TM.case("ٱلْ", "ٱل") == "même" and TM.case("", "") == "rien" and TM.case("فَ", "") == "d'un seul côté"

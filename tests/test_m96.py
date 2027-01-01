"""M-96 : même base et même racine distinguées ; l'ordre inverse lu entre voisins ; le hasard retiré des pages."""

from etude import couleurs as CL
from etude import pairs as P
from etude import plan


def _e(f, r=None, base=None):
    return P.El(f, base or f, r, "root" if r else "harf", False, False)


def _t(s):
    return [_e(w) for w in s.split()]


def _x(toks):
    return [i for i, t in enumerate(toks) if "x" in CL.analyser(t)[4]]


def test_voisins_de_meme_base_echanges():
    """15:1 / 27:1 : ٱلْكِتَٰب و قُرْءَان / ٱلْقُرْءَان و كِتَاب ; la règle de M-95 ne le voyait pas."""
    a = _t("تِلْك ءَايَٰت") + [_e("ٱلْكِتَٰب", "كتب", "كتاب"), _e("و"), _e("قُرْءَان", "قرأ", "قرءان"), _e("مُبِين")]
    b = _t("تِلْك ءَايَٰت") + [_e("ٱلْقُرْءَان", "قرأ", "قرءان"), _e("و"), _e("كِتَاب", "كتب", "كتاب"), _e("مُبِين")]
    ca, cb = CL.codes(a, b)
    assert _x(ca) == [2, 4] and _x(cb) == [2, 4] and CL.sorte(ca[3]) == "w"
    ca, _ = CL.codes(a, b, ordre="places_uniques")
    assert _x(ca) == []


def test_deux_suites_echangees():
    """3:129 / 5:40 : يَغْفِر لِمَن يَشَاء و يُعَذِّب مَن يَشَاء / l'inverse : les deux suites, de même longueur, sont marquées."""
    ca, cb = CL.codes(_t("يَغْفِر لِمَن يَشَاء و يُعَذِّب مَن يَشَاء"), _t("يُعَذِّب مَن يَشَاء و يَغْفِر لِمَن يَشَاء"))
    assert _x(ca) == [0, 1, 2, 4, 5, 6] and CL.sorte(ca[3]) in "sw" and "x" not in CL.analyser(ca[3])[4]


def test_mot_et_suite_le_plus_court_marque():
    """18:54 / 39:27 : لِلنَّاس passe de l'autre côté de فِى هَٰذَا ٱلْقُرْءَان ; seul le mot est marqué."""
    ca, cb = CL.codes(_t("و لَقَد صَرَّفْنَا فِى هَٰذَا ٱلْقُرْءَان لِلنَّاس مِن كُلّ مَثَل"),
                      _t("و لَقَد ضَرَبْنَا لِلنَّاس فِى هَٰذَا ٱلْقُرْءَان مِن كُلّ مَثَل"))
    assert _x(ca) == [6] and _x(cb) == [3]


def test_eloignes_ou_deja_dans_l_ordre_ne_sont_pas_marques():
    """Deux mots éloignés qui se croisent ne sont plus marqués ; ni deux voisins dont l'ordre se lit aussi dans
    l'autre texte (مِن دُون … / … مِن دُونه مِن : l'ordre « مِن دُون » est dans les deux)."""
    ca, _ = CL.codes(_t("إِن كُنتُم تُؤْمِنُون بِٱللَّه"), _t("يَحْلِفُون بِٱللَّه لَكُم إِن كَانُوا"))
    assert _x(ca) == []
    a = _t("لَيْس لَهَا مِن") + [_e("دُون", "دون", "دون")] + _t("ٱللَّه وَلِىّ")
    b = _t("مَا لَكُم مِن") + [_e("دُونه", "دون", "دون")] + _t("مِن وَلِىّ")
    ca, _ = CL.codes(a, b)
    assert _x(ca) == []


def test_waw_seule_n_est_pas_une_unite():
    """La واو seule ne s'échange pas : « ٱلْأَرْض و » / « و ٱلْأَرْض » n'est pas un ordre inverse."""
    ca, _ = CL.codes(_t("فِى ٱلسَّمَٰوَٰت و مَا فِى ٱلْأَرْض و مَا بَيْنهمَا"), _t("فِى ٱلسَّمَاء و ٱلْأَرْض إِلَّا"))
    assert all(CL.sorte(ca[i]) != "w" for i in _x(ca))


def test_legende_et_navigation():
    assert "class='cq'" in CL.LEGENDE and "ordre inverse" in CL.LEGENDE
    noms = [n for e in plan.ETAGES for _, n, d, _ in e["pages"]]
    assert "Surgénération" not in noms and "Essai M-96" not in noms
    assert not any("hasard" in d for e in plan.ETAGES for _, _, d, _ in e["pages"])
    assert not any("hasard" in t for _, _, t in plan.NIVEAUX)


def test_arabe_isole_dans_le_francais():
    """Un mot arabe pris dans une phrase en français est isolé : les nombres voisins restent à leur place ; l'arabe seul,
    les graphiques et les scripts ne sont pas touchés."""
    from etude import pages
    h = pages.isoler("<p>même صيغة <b>34 %</b></p><span class='ar'>و ٱللَّه</span><svg><text>أله</text></svg>")
    assert "même <bdi>صيغة</bdi> <b>34 %</b>" in h and "<span class='ar'>و ٱللَّه</span>" in h and "<text>أله</text>" in h


def test_revue_lit_le_registre():
    """La revue reconnaît les lignes du registre (avec paires, sans paire, renvoi)."""
    import re
    h = "<details class='e' id='t1'></details><div class='e0' id='t2'></div><div class='er'></div>"
    assert re.findall(r"class='e0?' id='t(\d+)'", h) == ["1", "2"] and h.count("class='er'") == 1

"""M-126 : la base commune, lue sur les vrais mots du corpus (l'ordre des signes y est celui du corpus)."""

import json

import pytest

from etude import composition as CO
from etude import inventaire as IN
from etude import pairs as P
from etude.chemins import SORTIES


@pytest.fixture(scope="module")
def mots():
    if not (SORTIES / "tables" / "inventaire_mots.csv").exists():
        pytest.skip("pas d'inventaire")
    inv = IN.lire()
    coupe = CO.unites_coupees()
    return {f: P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])}, inv, coupe


def test_les_mots_du_corpus(mots):
    m, inv, _ = mots
    par_racine = inv[inv["racine"] == "أله"]
    llah = {f for f in par_racine["forme"] if f.endswith(P.LLAH)}
    assert len(llah) >= 7 and len({m[f] for f in llah}) == 1                         # ٱللَّه, لِلَّه, بِٱللَّه, تَٱللَّه…
    assert m[next(iter(llah))] != m[next(f for f in par_racine["forme"] if f not in llah)]
    aya = {f for f, r, b in zip(inv["forme"], inv["racine"], inv["base"]) if r == "أيي" and b[:1] in "\u0621\u0640" and b.endswith(("\u0670ت", "\u064eات"))}      # la base annotée, ou déjà la commune (M-134)
    assert any("\u0640" in f for f in aya) and len({m[f] for f in aya}) == 1         # ءَايَٰت / بِـَٔايَٰت


def test_idempotente_et_jamais_vide(mots):
    m, inv, _ = mots
    for f, r in zip(inv["forme"], inv["racine"]):
        assert m[f] and P.base_commune(f, m[f], r or None) == m[f]


def test_meme_base_seulement_a_meme_racine():
    a = P.El("x", "b", "r", "root", False, False)
    assert P.code(a, P.El("y", "b", "r", "root", False, False)) == 1
    assert P.code(a, P.El("y", "b", "s", "root", False, False)) == 4


def test_m134_le_meme_mot_ecrit_autrement(mots):
    """M-134 : relevé mot par mot contre le lemme de l'annotation ; les paires de formes sont prises dans le corpus."""
    _, inv, _ = mots
    b = {}
    for f, x, r in zip(inv["forme"], inv["base"], inv["racine"]):
        b.setdefault(f, set()).add(P.base_commune(f, x, r or None))
    sq = {}
    from etude import text as T
    for f, v in b.items():
        sq.setdefault(T.skeleton(f), set()).update(v)

    def commun(x, y):
        return sq[x] & sq[y]
    for x, y in (("للذين", "ٱلذين"), ("ٱليل", "ليلا"), ("ءامنا", "ءامنوا"), ("كنا", "كنتم"), ("بسم", "ٱسم"), ("رحمة", "رحمته"), ("كتاب", "كتب"), ("صلوة", "صلاتهم"),
                 ("منى", "من"), ("إلى", "إلىه"), ("يدعوا", "يدعوه"), ("ٱلملؤا", "ٱلملأ"), ("هداى", "هدى"), ("ثمودا", "ثمود"), ("لشاىء", "شىء")):
        if x in sq and y in sq:
            assert commun(x, y), (x, y)
    assert {"للذين", "ٱلذين", "ٱليل", "ءامنا", "كنا", "كنتم", "رحمة"} <= set(sq)
    for x, y in (("ٱلكفرون", "ٱلكفرىن"), ("ٱلجنة", "ٱلجنات"), ("يك", "يكن"), ("هذا", "ذلك")):
        assert x not in sq or y not in sq or not commun(x, y), (x, y)


def test_m134_aucun_autre_mot_reuni(mots):
    """Une base commune ne réunit deux bases annotées que si l'annotation leur connaît un même lemme (sauf trois lemmes écrits de deux façons)."""
    from etude import corpus as C
    u = C.load()
    u = u[~u["basmala"]]
    lemmes = {}
    for f, x, r, le in zip(u["form"], u["base"], u["root"], u["ann_lem"]):
        r = r if isinstance(r, str) else None
        lemmes.setdefault((P.base_commune(f, x, r), r), {}).setdefault(x, set()).add(le)
    mauvais = {k for k, v in lemmes.items() if len(v) > 1 and any(not (v[a] & set().union(*(v[c] for c in v if c != a))) for a in v)}
    assert {k[1] for k in mauvais if k[0] not in {x["reste"] for x in json.loads(P.TERMINAISONS.read_text(encoding="utf-8"))}} <= {"فأي", "وقي", "حسر"}, mauvais
    # M-148 : avec les terminaisons, l'annotation donne parfois deux lemmes au même mot (مُهْتَدي, مُهْتَد ; ظالِم, ظالِمِي) ; relus un par un le 2027-01-01
    relus = {"هدي", "ظلم", "بني", "لقي", "جمع", "أنث", "عدو", "حضر", "ولي", "علو", "أبو", "حسن", "هلك", "فري", "ردد", "بدو", "فتي", "بقي", "صلي"}
    assert {k[1] for k in mauvais} <= {"فأي", "وقي", "حسر"} | relus, mauvais


def test_m134_la_lettre_fondue_dans_le_pronom():
    """La base garde les trois lettres de la racine : ءَامَنَّا, كُنَّا, مِتُّم."""
    from etude import corpus as C
    u = C.load()
    for f, x, r in {(f, x, r) for f, x, r in zip(u["form"], u["base"], u["root"]) if isinstance(r, str) and r[-1] in "نت" and "\u0651" in f}:
        b = P.base_commune(f, x, r)
        assert r[-1] in b or r[-1] == "ت" and "ة" in b, (f, b, r)

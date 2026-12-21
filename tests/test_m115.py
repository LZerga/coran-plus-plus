"""M-115 : la paire « formule seule » (tout le commun est une formule) et son renvoi dans le registre."""

from etude import description as DS
from etude import pages_registre as PRE
from etude import pairs as P

PARAMS = {"description": {"alignement": "proche"}}
APPEL = "يا أيها الذين"


def _t(*ws):
    return [P.El(w, w, "r" + w, "root", False, False, f"t{k}") for k, w in enumerate(ws)]


def test_formule_seule():
    a = _t("يا", "أيها", "الذين", "قتال", "عليكم", "فيه", "شيء")
    b = _t("يا", "أيها", "الذين", "صيام", "لكم", "منه", "دين")
    assert DS.formule_seule(a, b, {APPEL}, PARAMS) == APPEL


def test_autre_chose_en_commun_n_est_pas_formule_seule():
    a = _t("يا", "أيها", "الذين", "قتال", "عليكم", "فيه", "شيء")
    b = _t("يا", "أيها", "الذين", "صيام", "عليكم", "منه", "دين")
    assert DS.formule_seule(a, b, {APPEL}, PARAMS) == ""


def test_bloc_qui_n_est_pas_une_formule_ou_trop_long():
    a = _t("يا", "أيها", "الذين", "قتال", "عليكم", "فيه", "شيء")
    b = _t("يا", "أيها", "الذين", "صيام", "لكم", "منه", "دين")
    assert DS.formule_seule(a, b, set(), PARAMS) == ""
    c, e = _t("يا", "أيها", "الذين", "قتال"), _t("يا", "أيها", "الذين", "صيام")
    assert DS.formule_seule(c, e, {APPEL}, PARAMS) == ""          # la moitié ou plus du plus long texte


def test_registre_renvoie_a_la_formule():
    occ = [(0, "1:1"), (1, "1:2"), (2, "1:3")]
    rows = [{"a": 0, "b": 1, "couleurs": "x | y", "porte": "2", "marque": "", "id": "S1", "formule": APPEL},
            {"a": 0, "b": 2, "couleurs": "x | y", "porte": "2", "marque": "", "id": "S2", "formule": ""}]
    reg = PRE.construire(occ, None, rows, None, True)
    assert [p[0] for p in reg["paires"][0]] == [2] and 1 not in reg["paires"]
    assert reg["formules"][0][APPEL] == 1 and reg["textes_formule"][APPEL] == {0, 1}
    avant = PRE.construire(occ, None, rows, None, False)
    assert len(avant["paires"][0]) == 2

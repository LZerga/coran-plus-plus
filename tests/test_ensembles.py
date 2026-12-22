"""Les racines (M-52, M-121) : l'inventaire commun, le moteur 1 (tout le Coran), le moteur 2 (dans les paires)."""

import collections

import pandas as pd
import pytest

from etude import ensembles as EN
from etude import inventaire as IN
from etude import racines_paires as RP


def _inv():
    # segment 1 : f1(r1) h f2(r1) ; segment 2 : f1p(r1) h g(r2) ; segment 3 : comme le segment 1
    segs = [(1, [("f1", "b1", "r1"), ("h", "h", ""), ("f2", "b2", "r1")]), (2, [("f1p", "b1", "r1"), ("h", "h", ""), ("g", "c", "r2")]),
            (3, [("f1", "b1", "r1"), ("h", "h", ""), ("f2", "b2", "r1")])]
    rows = []
    for s, ws in segs:
        rac = [r for _, _, r in ws]
        for i, (f, b, r) in enumerate(ws):
            rows.append((f"{s}:1:{i + 1}", s, f, b, r, "racine" if r else "harf", s, i, 3, ws[i - 1][0] if i else "",
                         ws[i + 1][0] if i < 2 else "", next((x for x in reversed(rac[:i]) if x), ""),
                         next((x for x in rac[i + 1:] if x), "")))
    return pd.DataFrame(rows, columns=IN.COLONNES)


def test_moteur_1():
    ens, bd = EN.ensembles(_inv())
    R = ens["r1"]
    assert set(ens) == {"r1", "r2"} and R.occurrences == 5 and R.sourates == {1, 2, 3}
    assert R.sigha[0].formes == collections.Counter({"f1": 2, "f1p": 1}) and bd[("f1p", "r1")] == "b1"
    assert R.places["f2"] == ["1:1:3", "3:1:3"] and R.apres == {"h": 3} and R.racine_apres == {"r1": 2, "r2": 1}
    assert R.place == {"début": 3, "fin": 2} and not hasattr(R, "paires")          # rien des paires dans le moteur 1


def _paire(id_, couleurs):
    return {"id": id_, "texte_a": "f1 h f2", "refs_a": "1:1 3:1", "texte_b": "f1p h g", "refs_b": "2:1", "couleurs": couleurs}


def test_moteur_2_paires_et_endroits():
    inv = _inv()
    rs, n = RP.lire([_paire("S1", "r0=1:r1 . . | r0=1:r1 . .")], IN.textes(inv))
    f = rs["r1"].faces[0]
    assert (f.a, f.b, f.sorte) == ("f1", "f1p", "base") and f.paires == {"S1"}
    assert f.endroits == {"1:1:1", "3:1:1", "2:1:1"}                # le texte A est à deux endroits du Coran
    assert rs["r1"].presente == 5 and n["presente"]["r2"] == 1
    RP.controler(rs, inv)
    s = RP.resume(rs, n, inv)
    assert s["pas_vues_varier"] == [("r2", 1)] and s["hors_des_paires"] == []


def test_meme_base_ecrite_sans_la_racine():
    inv = _inv()
    rs, n = RP.lire([_paire("S1", ". . r2=1:r1 | . . r2=1:r1")], IN.textes(inv))        # g est de r2, pas de r1
    assert rs == {} and n["ecartes"] == 1 and n["liste_ecartes"] == [["f2", "g", "r1", "S1"]]


def test_controle_bloquant():
    inv = _inv()
    rs, _ = RP.lire([_paire("S1", "r0=1:r1 . . | r0=1:r1 . .")], IN.textes(inv))
    rs["r1"].faces[0].endroits.add("1:1:2")                          # un mot qui n'est pas de la racine
    with pytest.raises(ValueError):
        RP.controler(rs, inv)


def test_vrai_coran_un_seul_inventaire():
    from etude import corpus as C
    u = C.load()
    inv = IN.construire(u)
    IN.controler(inv, u)
    ens, _ = EN.ensembles(inv)
    s = EN.resume(ens)
    assert s["occurrences"] == int((inv["sorte"] == "racine").sum()) and s["racines"] > 1500
    assert sum(s["par_sigha"].values()) == s["racines"] == sum(s["par_bases"].values())
    assert s["bases"] <= s["sigha"] == s["formes"]          # M-102 : les صيغ sont les formes écrites, la base les regroupe
    assert EN.coupures_ta(ens) > 0              # limite connue, signalée sur la page
    with pytest.raises(ValueError):
        IN.controler(inv.iloc[1:], u)

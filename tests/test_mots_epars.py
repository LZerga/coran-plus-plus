"""M-123 : les mots épars : unités, groupe, équation, variantes, contrôles."""

import pandas as pd
import pytest

from etude import mots_epars as ME
from etude import pages_mots_epars as PG


def _t(s, txt):
    """« r:forme » : un mot de racine r ; « h:forme » : un حرف ; sinon un mot sans racine."""
    out = []
    for i, w in enumerate(txt.split()):
        r, _, f = w.rpartition(":")
        out.append(ME.Mot(f"{s}:1:{i + 1}", f, f[0], "" if r in ("", "h") else r, "harf" if r == "h" else "racine" if r else "autre"))
    return out


def _donnees():
    A = _t(1, "r1:a1 x r2:b1 h:m r3:c1")
    B = _t(2, "r1:a2 z r2:b1 h:m r3:c1 y")
    C = _t(3, "r2:b1 r1:a1 r3:c1")
    T = {" ".join(m.forme for m in t): [t] for t in (A, B, C)}
    a, b, c = T
    L = [{"id": "S1", "texte_a": a, "texte_b": b, "couleurs": "r0=1:r1 . s2 s3 s4 | r0=1:r1 . s2 s3 s4 ."},
         {"id": "S2", "texte_a": a, "texte_b": c, "couleurs": "s1 . s0 h s2 | s1 s0 s4"}]
    return T, L, (a, b, c)


def test_groupe_equation_variante():
    T, L, (a, b, c) = _donnees()
    gr = ME.grouper(L, T)
    cle = frozenset({("r1", "racine"), ("r2", "racine"), ("r3", "racine")})
    assert set(gr) == {cle}                                        # a1 / a2 : une variante, pas un autre groupe ; le حرف n'est pas une unité
    G = gr[cle]
    assert G.revient and len(G.paires) == 2 and G.paires[0][4] == {("r1", "racine")}
    x, y, z = (G.textes[t] for t in (a, b, c))
    assert x.equation == y.equation and x.intervalles == (ME.TROU, "m") and x.formes != y.formes
    assert z.ordre != x.ordre and z.serre and not x.serre
    assert dict(G.variantes()[("r1", "racine")]) == {"a1": 2, "a2": 1}
    s = ME.resume(gr, {cle: 1}, {frozenset((a, b)): "oui"})
    assert s["paires"] == 2 and s["compte"]["même équation"] == 1 and s["compte"]["autre ordre"] == 1
    assert s["compte"]["même équation et variante"] == 1 and s["jugements"]["même équation"] == {"oui": 1}
    h = PG.page_epars(gr, {cle: 1}, T, s)
    assert h.count("<table class='eq'>") == 2 and "class='cr'>a2" in h                 # même base (a) : orange


def test_plus_petit_passage():
    t = _t(1, "r1:a x x r2:b r1:a")
    L = ME.lire_texte(t, frozenset({("r1", "racine"), ("r2", "racine")}))
    assert L.places == (3, 4) and L.serre


def test_harf_en_face_d_un_ism():
    A, B = _t(1, "h:ma r1:a"), _t(2, "ma r1:a")
    p, v = ME.unites_de_la_paire({"couleurs": "s0 s1 | s0 s1"}, A, B)
    assert p == {("r1", "racine")} and not v


def test_controles_bloquants():
    T, L, _ = _donnees()
    gr = ME.grouper(L, T)
    inv = pd.DataFrame([m for o in T.values() for m in o[0]])
    ME.controler(gr, L, inv)
    with pytest.raises(ValueError):
        ME.controler(gr, L[:1], inv)
    with pytest.raises(ValueError):
        ME.controler(gr, L, inv[inv.racine != "r3"])
    with pytest.raises(ValueError):
        ME.lire_texte(_t(1, "r1:a"), frozenset({("r1", "racine"), ("r2", "racine")}))

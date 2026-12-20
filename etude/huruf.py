"""Les حروف (M-104, M-107, M-108) : qui est un حرف, quand il est commun (ancré), et la vue des mots.

- Un **حرف** : un mot sans racine, sans pronom collé (`لَكُم`, `بِه` sont des أسماء), que l'annotation range parmi les
  particules, et qui n'est pas un اسم شرط ou استفهام (مَن، مَا… comme dans le الصرف).
- Un حرف est **ancré** (commun) s'il est aligné à un حرف identique et relié, dans les deux textes, du même côté, par une
  chaîne de حروف communs, à un mot commun qui n'est pas un حرف : identique, de même base ou (règle B, décision de
  l'auteur) de même racine.
- **La vue des mots** : les opérations du comparateur faites seulement de حروف ne sont pas des différences (elles vont à
  la vue des حروف) ; les zones se comptent sans elles."""

from __future__ import annotations

import dataclasses

from . import pairs as P
from . import text as T

NOMINAUX = {"PRON", "DEM", "REL", "T", "LOC", "N", "PN", "IMPN", "ADJ", "V"}       # étiquettes de l'annotation : أسماء
ISM_SHART_ISTIFHAM = {T.skeleton(w) for w in (                                      # lus sur la base, sans signes
    "مَن", "مَا", "م", "مَاذَا", "مَال", "أَى", "أَي", "أَيّا", "أَيُّهَا", "أَيَّمَا", "أَيِّى", "كَيْف", "أَنَّى", "أَيْن", "أَيْنَمَا",
    "مَتَى", "أَيَّان", "كَم", "حَيْث", "مَهْمَا")}
ANCRES = {"A": (0, 1, 2), "B": (0, 1, 2, 3)}
REGLE = "B"                                         # M-108 : décision de l'auteur

_CTX: tuple[dict, dict] | None = None


def contexte() -> tuple[dict, dict]:
    """(étiquette de l'annotation par référence, trois cases de chaque mot : M-99), lus une fois."""
    global _CTX
    if _CTX is None:
        from . import composition as CO
        from . import corpus as C
        u = C.load()
        _CTX = (dict(zip(u["ref"], u["ann_pos"])), CO.unites_coupees())
    return _CTX


def est_harf(e: P.El, pos: dict | None = None, coupe: dict | None = None) -> bool:
    if pos is None or coupe is None:
        pos, coupe = contexte()
    if e.kind != "harf" or e.has_pron:
        return False
    p = pos.get(e.ref, "")
    if p in NOMINAUX:
        return False
    if p in ("COND", "INTG"):
        c = coupe.get(e.ref)
        if c is not None and T.skeleton(c["base"]) in ISM_SHART_ISTIFHAM:
            return False
    return True


def drapeaux(els: list[P.El]) -> list[bool]:
    pos, coupe = contexte()
    return [est_harf(e, pos, coupe) for e in els]


def ancres(A, B, res: P.PairResult, ha: list[bool], hb: list[bool], regle: str = REGLE) -> tuple[set, set]:
    """Les حروف ancrés (communs), dans A et dans B."""
    codes = ANCRES[regle]
    m = res.matches
    out_a, out_b = set(), set()
    for i, (j, c) in m.items():
        if c != 0 or not (ha[i] and hb[j]):
            continue
        for d in (-1, 1):
            k, l = i + d, j + d
            while 0 <= k < len(A) and 0 <= l < len(B) and m.get(k) == (l, 0) and ha[k] and hb[l]:
                k, l = k + d, l + d
            if 0 <= k < len(A) and 0 <= l < len(B) and k in m and m[k][0] == l and m[k][1] in codes \
                    and not ha[k] and not hb[l]:
                out_a.add(i)
                out_b.add(j)
                break
    return out_a, out_b


def vue_des_mots(res: P.PairResult, ha: list[bool], hb: list[bool]) -> P.PairResult:
    """Le résultat du comparateur sans les opérations faites seulement de حروف (elles vont à la vue des حروف)."""
    def de_huruf(o: P.Op) -> bool:
        pos = [ha[k] for k in o.a] + [hb[k] for k in o.b]
        return bool(pos) and all(pos) and o.kind in ("O1", "O2", "O3")
    return dataclasses.replace(res, ops=[o for o in res.ops if not de_huruf(o)])


def de_huruf(o: P.Op, ha: list[bool], hb: list[bool]) -> bool:
    pos = [ha[k] for k in o.a] + [hb[k] for k in o.b]
    return bool(pos) and all(pos) and o.kind in ("O1", "O2", "O3")


def sans_huruf_libres(res: P.PairResult, A, B, ha: list[bool], hb: list[bool], regle: str = REGLE) -> P.PairResult:
    """Le comparateur relu sans les couples de حروف non ancrés : un حرف non ancré n'est ni commun ni une différence ; il
    ne sépare pas deux zones et ne fait pas croiser deux couples (M-108, correction). Les opérations sont refaites."""
    anc_a, _ = ancres(A, B, res, ha, hb, regle)
    garde = {i: v for i, v in res.matches.items() if not ((ha[i] or hb[v[0]]) and i not in anc_a)}
    if len(garde) == len(res.matches):
        return res
    r2 = dataclasses.replace(res, matches=garde, ops=[], inversions=0)
    P._operations(A, B, r2, None)
    return r2


def zones_des_mots(res: P.PairResult, ha: list[bool], hb: list[bool], regle: str = REGLE, A=None, B=None) -> list:
    """Les zones (M-11) de la vue des mots : sans les zones faites seulement de حروف ; avec `A`, `B`, sur le comparateur
    relu sans les couples de حروف non ancrés (`sans_huruf_libres`)."""
    from .portes import zones
    if A is not None and B is not None:
        res = sans_huruf_libres(res, A, B, ha, hb, regle)
    return [g for g in zones(res) if not all(de_huruf(o, ha, hb) for o in g)]


def places_harf_differents(res: P.PairResult, ha: list[bool], hb: list[bool], ca: set, cb: set) -> tuple[set, set]:
    """Les حروف qui ne sont pas communs (ni ancrés) : en plus, remplacés, ou partagés sans ancre."""
    return ({i for i in range(len(ha)) if ha[i] and i not in ca}, {j for j in range(len(hb)) if hb[j] and j not in cb})

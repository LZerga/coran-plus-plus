"""La fiche de chaque partie commune (JOURNAL M-65 ; M-60 (2), décision de l'auteur ; fiche commune de M-49 ;
remaniements 2 et 3).

Une fiche par groupe (même forme, même partie commune, M-64) :
1. la partie : ses mots, sa forme, sa composition, ses textes et ses paires ;
2. ses prolongements : pour une partie d'un seul tenant, le groupe plus court du côté fixe et les groupes plus longs qui
   en partent (l'arbre de M-60) ; pour une partie en plusieurs morceaux (cadre, chaîne…), ses morceaux quand ils sont
   eux-mêmes la partie d'un groupe d'un seul tenant : cadres et أجزاء dans une seule liste ;
3. ce qui change autour : les cases (le trou entre deux morceaux ; le mot avant ou après du côté ouvert), lues par les
   ensembles comme M-53 et M-54 ;
4. la place de la partie dans chaque texte et la clôture (la partie finit-elle le texte, et le verset ?).
Chaque texte du groupe compte une fois. Description seulement (règle 5).
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

from . import cases as CA
from . import contenus as CO

PLACES = ("tout le texte", "début", "fin", "milieu")
OUVERT_AVANT = ("fin commune ▢ y", "milieu ▢ x ▢")          # la partie ne tient pas le début : un mot avant
OUVERT_APRES = ("début commun x ▢", "milieu ▢ x ▢")         # la partie ne tient pas la fin : un mot après
AVEC_DEBUT = ("cadre x ▢ y", "chaîne x ▢ y ▢ z", "début commun x ▢")
AVEC_FIN = ("cadre x ▢ y", "chaîne x ▢ y ▢ z", "fin commune ▢ y")
SORTES = ("avant", "cadre", "après")                          # « cadre » : le trou entre deux morceaux (famille M-53)
NOM_SORTE = {"avant": "avant", "cadre": "entre deux morceaux", "après": "après"}


@dataclass
class Partie:
    groupe: str
    forme: str
    partie: str
    paires: list[tuple[int, int]] = field(default_factory=list)
    pos: dict[int, list[tuple[int, int]]] = field(default_factory=dict)   # texte -> [(début, longueur)] par morceau
    compositions: collections.Counter = field(default_factory=collections.Counter)
    ecarts: int = 0                         # textes dont la place diffère d'une paire à l'autre (la première est gardée)
    parent: str | None = None
    enfants: list[str] = field(default_factory=list)
    morceaux: list[tuple[str, str | None]] = field(default_factory=list)
    cases: list[CA.Case] = field(default_factory=list)
    places: collections.Counter = field(default_factory=collections.Counter)
    cloture_textes: int = 0                 # textes que la partie finit
    cloture_occ: int = 0                    # leurs occurrences dans le Coran
    cloture_fin_verset: int = 0             # dont celles qui finissent un verset
    formule: int | None = None              # segments de la formule M-48 de mêmes mots, dans tout le Coran
    sorte: str = ""                         # M-84 : sans racine seulement, à racine seulement, mêlée

    @property
    def textes(self) -> int:
        return len(self.pos)

    @property
    def composition(self) -> str:
        return self.compositions.most_common(1)[0][0] if self.compositions else ""

    @property
    def continue_(self) -> bool:
        return CO.SEP not in self.partie


def _morceau_groupe(m: str, k: int, n: int, forme: str, cles: dict[tuple[str, str], str]) -> str | None:
    """Le groupe d'un seul tenant dont la partie est ce morceau : du même côté d'abord (début pour le premier morceau
    d'un cadre, fin pour le dernier), puis au milieu, puis ailleurs."""
    ordre = []
    if k == 0 and forme in AVEC_DEBUT:
        ordre.append(CO.CONTINUES[0])
    if k == n - 1 and forme in AVEC_FIN:
        ordre.append(CO.CONTINUES[1])
    ordre += [f for f in (CO.CONTINUES[2], CO.CONTINUES[0], CO.CONTINUES[1]) if f not in ordre]
    for f in ordre:
        if (f, m) in cles:
            return cles[(f, m)]
    return None


def _remplissages(p: Partie, F: list[list[str]]) -> list[tuple[str, str, dict[int, str]]]:
    """Les cases d'une partie : (sorte, partie fixe écrite, {texte : remplissage})."""
    if p.forme == "croisée":
        return []
    mor = p.partie.split(CO.SEP)
    out = []
    if p.forme in OUVERT_AVANT:
        rem = {}
        for t, ps in p.pos.items():
            s0 = ps[0][0]
            rem[t] = F[t][s0 - 1] if s0 > 0 else CA.BORD
        out.append(("avant", f"▢ {mor[0]}", rem))
    for m in range(len(mor) - 1):
        rem = {}
        for t, ps in p.pos.items():
            if len(ps) == len(mor):
                e, s = ps[m][0] + ps[m][1], ps[m + 1][0]
                rem[t] = " ".join(F[t][e:s]) or "Ø"
        out.append(("cadre", f"{mor[m]} ▢ {mor[m + 1]}", rem))
    if p.forme in OUVERT_APRES:
        rem = {}
        for t, ps in p.pos.items():
            e = ps[-1][0] + ps[-1][1]
            rem[t] = F[t][e] if e < len(F[t]) else CA.BORD
        out.append(("après", f"{mor[-1]} ▢", rem))
    return out


def place(ps: list[tuple[int, int]], L: int) -> str:
    debut, fin = ps[0][0], ps[-1][0] + ps[-1][1]
    return PLACES[0] if debut == 0 and fin == L else PLACES[1] if debut == 0 else PLACES[2] if fin == L else PLACES[3]


def parties(T, classes, occ: dict[int, list[tuple[str, bool]]], formules: dict[str, int], rb: dict) -> list[Partie]:
    """`T` : les textes du recensement ; `classes` : les paires (a, b, forme, composition, partie, blocs, groupe : M-64) ;
    `occ` : pour chaque texte, (verset, fin de verset ?) de chaque occurrence ; `formules` : formule M-48 -> segments ;
    `rb` : forme -> (racine, base) (cases.correspondance)."""
    F = [t.forms for t in T]
    par: dict[str, Partie] = {}
    for c in classes:
        if not c.groupe:
            continue
        p = par.get(c.groupe)
        if p is None:
            p = par[c.groupe] = Partie(c.groupe, c.forme, c.partie)
            p.sorte = getattr(c, "sorte", "")
        p.paires.append((c.a, c.b))
        p.compositions[c.composition] += 1
        for t, ps in ((c.a, sorted((i, n) for i, _, n in c.blocs)), (c.b, sorted((j, n) for _, j, n in c.blocs))):
            if t in p.pos:
                p.ecarts += p.pos[t] != ps
            else:
                p.pos[t] = ps
    cles = {(p.forme, p.partie): g for g, p in par.items()}
    cles_set = set(cles)
    for g, p in par.items():
        if p.forme in CO.CONTINUES and p.continue_:
            q = CO.parent(p.forme, p.partie, cles_set)
            if q is not None:
                p.parent = cles[(p.forme, q)]
                par[p.parent].enfants.append(g)
        elif not p.continue_:
            mor = p.partie.split(CO.SEP)
            p.morceaux = [(m, _morceau_groupe(m, k, len(mor), p.forme, cles)) for k, m in enumerate(mor)]
        if p.continue_:
            p.formule = formules.get(p.partie)
        for sorte, fixe, rem in _remplissages(p, F):
            cnt = collections.Counter(rem.values())
            refs = collections.defaultdict(list)
            for t in sorted(rem):
                if len(refs[rem[t]]) < 3:
                    refs[rem[t]].append(T[t].refs[0])
            c = CA.mesurer(CA.Case(sorte, fixe, len(rem), cnt, dict(refs)), rb)
            if sorte == "cadre":
                CA.etendre(c, rb)
            p.cases.append(c)
        for t, ps in p.pos.items():
            pl = place(ps, len(F[t]))
            p.places[pl] += 1
            if pl in (PLACES[0], PLACES[2]):
                p.cloture_textes += 1
                o = occ.get(t, [])
                p.cloture_occ += len(o)
                p.cloture_fin_verset += sum(1 for _, fin in o if fin)
    for p in par.values():
        p.enfants.sort(key=lambda g: (-par[g].textes, g))
    return sorted(par.values(), key=lambda p: p.groupe)


def resume(ps: list[Partie], ambigues: int = 0) -> dict:
    cs = [c for p in ps for c in p.cases]
    s = CA.resume(cs, ambigues)
    cont = [p for p in ps if p.continue_ and p.forme in CO.CONTINUES]
    disc = [p for p in ps if not p.continue_]
    occ = sum(p.cloture_occ for p in ps)
    return {"groupes": len(ps), "textes_par_groupe": {k: sum(1 for p in ps if lo <= p.textes <= hi) for k, (lo, hi) in
                                                      {"2": (2, 2), "3": (3, 3), "4–5": (4, 5), "6–10": (6, 10),
                                                       "11–20": (11, 20), "21 et plus": (21, 10 ** 6)}.items()},
            "par_forme": dict(collections.Counter(p.forme for p in ps)),
            "continues": len(cont), "avec_parent": sum(p.parent is not None for p in cont),
            "avec_enfants": sum(bool(p.enfants) for p in cont),
            "en_morceaux": len(disc), "morceaux": sum(len(p.morceaux) for p in disc),
            "morceaux_avec_groupe": sum(g is not None for p in disc for _, g in p.morceaux),
            "en_morceaux_tous_trouves": sum(all(g for _, g in p.morceaux) for p in disc),
            "formules": sum(p.formule is not None for p in ps),
            "cases": {so: sum(c.sorte == so for c in cs) for so in SORTES},
            "genres": {so: {g: sum(c.sorte == so and c.genre == g for c in cs) for g in CA.SORTES_CASE} for so in SORTES},
            "places": {pl: sum(p.places[pl] for p in ps) for pl in PLACES},
            "cloture": {"textes": sum(p.cloture_textes for p in ps), "occurrences": occ,
                        "fin_de_verset": sum(p.cloture_fin_verset for p in ps)},
            "ecarts_de_place": sum(p.ecarts for p in ps),
            "lecture_cases": {k: s[k] for k in ("cadre", "formule") if k in s}}


def resume_case(c: CA.Case) -> str:
    pm = c.part_meme_racine
    return (f"{NOM_SORTE[c.sorte]} : {len(c.remplissages)} remplissages pour {c.textes} textes ; "
            f"même racine {'—' if pm is None else f'{100 * pm:.0f} %'} ; {c.genre}")


def table(ps: list[Partie], T) -> "pd.DataFrame":
    import pandas as pd
    top = lambda c, n=8: " | ".join(f"{w} ({v})" for w, v in c.most_common(n))  # noqa: E731
    return pd.DataFrame([{
        "groupe": p.groupe, "forme": p.forme, "composition": p.composition, "partie_commune": p.partie,
        "textes": p.textes, "paires": len(p.paires), "parent": p.parent or "", "enfants": " ".join(p.enfants),
        "morceaux": " || ".join(f"{m} ({g or '—'})" for m, g in p.morceaux),
        "formule_segments": "" if p.formule is None else p.formule,
        "cases": " || ".join(resume_case(c) for c in p.cases),
        "remplissages": " || ".join(f"{NOM_SORTE[c.sorte]} : {top(c.remplissages)}" for c in p.cases),
        "places": " | ".join(f"{k} ({v})" for k, v in p.places.most_common()),
        "cloture_textes": p.cloture_textes, "cloture_occurrences": p.cloture_occ,
        "cloture_fin_de_verset": p.cloture_fin_verset, "ecarts_de_place": p.ecarts,
        "refs": " ".join(sorted({T[t].refs[0] for t in p.pos}, key=lambda s: tuple(int(z) for z in s.split(":"))))[:600],
        "sorte": p.sorte}
        for p in ps])

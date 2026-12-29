"""M-128 : ce qui reste hors des portes. Combien, et y a-t-il un تشابه ? Description : rien n'entre dans le registre.

Chaque texte qui n'est dans aucune paire est comparé à tous les autres textes du Coran (même découpage) et rangé à son
lien le plus fort (`LIENS`). La واو seule ne compte pas ; mot plein, constante, même mot : comme `epars_problemes`.

`python -m etude.dehors` : `tables/dehors_<d>.csv` (un texte du dehors par ligne), `tables/dehors.json`, page `dehors.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

import numpy as np

from . import epars_problemes as EP
from . import inventaire as IN
from . import mots_epars as ME
from .chemins import ETUDE_DIR, SORTIES

LIENS = ("répété tel quel", "tout entier dans un autre texte", "une suite de deux mots pleins ou plus",
         "la même suite, par les racines", "deux mots pleins ou plus, séparés", "deux mots pleins ou plus, séparés, par les racines",
         "deux mots pleins, jamais dans le même ordre", "un seul mot plein et ses constantes", "un seul mot plein", "rien")
CLASSES = ("répété tel quel", "tout entier dans un autre texte", "la même suite de mots pleins", "le même moule de constantes",
           "la même suite, par les racines", "une petite partie commune", "des mots communs, séparés", "un seul mot commun", "rien")
POSSIBLES = (1, 2, 3, 4)                                # à regarder comme un تشابه possible (l'auteur juge)
FENETRE = 12                                            # longueur de la plus longue suite cherchée


@dataclass
class Texte:
    cle: str
    mots: list                                          # sans la واو seule
    tous: list                                          # avec elle
    refs: list                                          # sourate:verset de chaque occurrence
    base: list = field(default_factory=list)            # clé de chaque mot : le même mot
    rac: list = field(default_factory=list)             # clé de chaque mot : la même racine
    plein: list = field(default_factory=list)


@dataclass
class Lien:
    niveau: int
    part: float = 0.0                                   # mots pleins tenus / mots pleins du texte
    autre: str = ""                                     # le texte d'en face
    a: tuple = ()                                       # places tenues dans le texte, dans l'autre
    b: tuple = ()
    frequents: bool = False                             # tous les mots pleins du lien sont très fréquents

    classe: int = 8
    part_autre: float = 0.0                             # la même part, dans le texte d'en face

    @property
    def deux_cotes(self) -> bool:
        """Le lien tient la moitié des deux textes, pas seulement du texte du dehors."""
        return self.classe == 3 or min(self.part, self.part_autre) >= 0.5


def classer(l: Lien, moule_commun: bool) -> int:
    """La première des neuf classes qui va au texte."""
    tenu = l.part >= 0.5 and not l.frequents
    if l.niveau == 0:
        return 0
    if l.niveau in (1, 2) and tenu:
        return l.niveau
    if moule_commun:
        return 3
    if l.niveau == 3 and tenu:
        return 4
    return 5 if l.niveau <= 3 else 6 if l.niveau <= 6 else 7 if l.niveau <= 8 else 8


def textes(inv, d: str, cx: EP.Contexte) -> dict[str, Texte]:
    T: dict[str, Texte] = {}
    versets = [":".join(r.split(":")[:2]) for r in inv["ref"]]
    for _, g in inv.assign(verset=versets).groupby("segment" if d == "souple" else "verset", sort=False):
        cle = " ".join(g["forme"])
        if cle in T:
            T[cle].refs.append(g["verset"].iat[0])
            continue
        tous = [ME.Mot(*x) for x in zip(g["ref"], g["forme"], g["base"], g["racine"], g["sorte"])]
        mots = [m for m in tous if m.forme != "و"]
        t = Texte(cle, mots, tous, [g["verset"].iat[0]])
        for m in mots:
            p = EP.mot_plein(m, cx)
            t.plein.append(p)
            c = ("m", m.base, m.racine) if p else ("c", m.base, m.sorte, EP.lettres_de_sens(m, cx))
            t.base.append(c)
            t.rac.append(("r", EP.nom_plein(m)) if p else c)
        T[cle] = t
    return T


def en_paire(d: str) -> set[str]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"fiches_{d}.csv", encoding="utf-8-sig", newline="") as f:
        return {t for x in csv.DictReader(f) for t in (x["texte_a"], x["texte_b"])}


def _suites(L: list[Texte], cle: str) -> dict:
    """Chaque suite d'un mot ou plus (`FENETRE` au plus), qui tient un mot plein : les textes où elle est, avec sa place."""
    idx = collections.defaultdict(dict)
    for k, t in enumerate(L):
        K = getattr(t, cle)
        for i in range(len(K)):
            for j in range(i + 1, min(len(K), i + FENETRE) + 1):
                if any(t.plein[i:j]):
                    idx[tuple(K[i:j])].setdefault(k, i)
    return idx


def _commune(fa: list, fb: list) -> list[tuple[int, int]]:
    """La plus longue suite commune, dans l'ordre, qui a deux clés différentes ; [] s'il n'y en a pas."""
    n, m = len(fa), len(fb)
    P = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            P[i][j] = P[i + 1][j + 1] + 1 if fa[i][1] == fb[j][1] else max(P[i + 1][j], P[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if fa[i][1] == fb[j][1]:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif P[i + 1][j] >= P[i][j + 1]:
            i += 1
        else:
            j += 1
    if len({fa[i][1] for i, _ in out}) >= 2:
        return [(fa[i][0], fb[j][0]) for i, j in out]
    for i in range(n):                                  # un mot répété a pu cacher deux mots différents
        for k in range(i + 1, n):
            if fa[i][1] != fa[k][1]:
                for j in range(m):
                    if fb[j][1] == fa[i][1]:
                        for q in range(j + 1, m):
                            if fb[q][1] == fa[k][1]:
                                return [(fa[i][0], fb[j][0]), (fa[k][0], fb[q][0])]
    return []


def lier(L: list[Texte], dehors: list[int], frequent: float) -> dict[int, Lien]:
    """Le lien le plus fort de chaque texte du dehors ; à égalité : la plus grande part tenue, puis le texte d'en face le plus court."""
    ib, ir = _suites(L, "base"), _suites(L, "rac")
    df = {c: collections.Counter(x for t in L for x in {k for k, p in zip(getattr(t, c), t.plein) if p}) for c in ("base", "rac")}
    seuil = frequent * len(L)
    post = collections.defaultdict(list)
    for k, t in enumerate(L):
        for x in {k_ for k_, p in zip(t.rac, t.plein) if p}:
            post[x].append(k)
    post = {x: np.array(v) for x, v in post.items()}
    out = {}
    for k in dehors:
        t = L[k]
        npl = sum(t.plein)

        def lien(niv, j, a, b, cle) -> tuple:
            tenus = [i for i in a if t.plein[i]]
            K = getattr(t, cle)
            fr = all(df[cle][K[i]] >= seuil for i in tenus)
            return (niv, -len(tenus) / npl, fr, len(L[j].mots), j), Lien(niv, len(tenus) / npl, L[j].cle, tuple(a), tuple(b), fr)
        meil: list = []

        def suite(cle, idx, niv, mini) -> None:
            K = getattr(t, cle)
            for i in range(len(K)):
                for e in range(i + mini, min(len(K), i + FENETRE) + 1):
                    ou = idx.get(tuple(K[i:e]))
                    if ou is None or len(ou) < 2:
                        if any(t.plein[i:e]):
                            break
                        continue
                    f = len({K[x] for x in range(i, e) if t.plein[x]})
                    entier = cle == "base" and i == 0 and e == len(K) and len(K) >= 2
                    n = 1 if entier else niv if f >= 2 else 7
                    if n == 7 and cle == "rac":
                        continue
                    for j, p in ou.items():
                        if j != k:
                            meil.append(lien(n, j, range(i, e), range(p, p + e - i), cle))
        if len(t.refs) >= 2:
            out[k] = Lien(0, 1.0, t.cle)
            continue
        if not npl:
            out[k] = Lien(9)
            continue
        suite("base", ib, 2, 2)
        if not meil or min(x[0] for x in meil)[0] > 2:
            suite("rac", ir, 3, 2)
        if not meil or min(x[0] for x in meil)[0] > 3:
            pr = {x for x, p in zip(t.rac, t.plein) if p}
            c = np.bincount(np.concatenate([post[x] for x in pr]), minlength=len(L))
            c[k] = 0
            for niv, cle in ((4, "base"), (5, "rac")):
                fa = [(i, x) for i, (x, p) in enumerate(zip(getattr(t, cle), t.plein)) if p]
                for j in np.nonzero(c >= 2)[0]:
                    j = int(j)
                    fb = [(i, x) for i, (x, p) in enumerate(zip(getattr(L[j], cle), L[j].plein)) if p]
                    com = {x for _, x in fa} & {x for _, x in fb}
                    if len(com) < 2:
                        continue
                    s = _commune([z for z in fa if z[1] in com], [z for z in fb if z[1] in com])
                    if s:
                        meil.append(lien(niv, j, [x for x, _ in s], [y for _, y in s], cle))
                    elif cle == "rac":
                        meil.append(lien(6, j, [i for i, x in fa if x in com], [i for i, x in fb if x in com], cle))
                if meil and min(x[0] for x in meil)[0] <= niv:
                    break
            if not meil:
                for j in np.nonzero(c)[0]:
                    j = int(j)
                    com = pr & {x for x, p in zip(L[j].rac, L[j].plein) if p}
                    meil.append(lien(8, j, [i for i, x in enumerate(t.rac) if x in com], [i for i, x in enumerate(L[j].rac) if x in com], "rac"))
        out[k] = min(meil, key=lambda x: x[0])[1] if meil else Lien(9)
    return out


def moule(t: Texte) -> tuple:
    return tuple("▢" if p else k for k, p in zip(t.base, t.plein))


def memes_moules(L: list[Texte], dehors: list[int]) -> dict[int, list[int]]:
    """Les textes du dehors dont un autre texte a les mêmes constantes aux mêmes places (deux constantes et un mot plein au moins ;
    les constantes font la moitié des mots)."""
    g = collections.defaultdict(list)
    for k, t in enumerate(L):
        m = moule(t)
        if len(m) - m.count("▢") >= max(2, m.count("▢")) and "▢" in m:
            g[m].append(k)
    return {k: [j for j in g[moule(L[k])] if j != k] for k in dehors if len(g.get(moule(L[k]), ())) >= 2}


def a_juger(x: dict) -> tuple[list, list]:
    """M-129 : ce que l'auteur juge. Les moules : (moule, [places de ses textes]) ; les segments tout entiers ailleurs : (clés du segment,
    [ses places], [(texte qui le contient, place du début)]). Un moule, ou un segment, est une seule question."""
    L, dehors = x["L"], [k for k in x["dehors"]]
    g = collections.defaultdict(list)
    for k, t in enumerate(L):
        g[moule(t)].append(k)
    ms = {moule(L[k]) for k in dehors if x["liens"][k].classe == 3}
    # les textes du dehors d'abord, puis les autres, dans l'ordre du texte
    moules = sorted(((m, sorted(g[m], key=lambda k: (k not in x["liens"], k))) for m in ms), key=lambda z: (-len(z[1]), z[1][0]))
    ent = collections.defaultdict(list)
    for k in dehors:
        if x["liens"][k].classe == 1:
            ent[tuple(L[k].base)].append(k)
    entiers = []
    for b, ks in ent.items():
        ou = [(j, i) for j, t in enumerate(L) if j not in ks for i in range(len(t.base) - len(b) + 1) if tuple(t.base[i:i + len(b)]) == b]
        entiers.append((b, ks, list({j: (j, i) for j, i in reversed(ou)}.values())[::-1]))
    entiers.sort(key=lambda z: (-len(z[0]), len(z[2]), z[1][0]))
    return moules, entiers


@dataclass
class Question:
    """M-139 : une question de la page « D'autres متشابهات » ; un « oui » vaut pour les textes montrés."""
    sorte: str                                          # moule, suite, racines, entier
    cle: tuple                                          # le moule, ou la suite, en clés
    textes: list                                        # [(place du texte dans L, {n° de l'élément : sa place})] ; les textes de la question d'abord
    n: int                                              # combien de textes sont « de la question » : chacun va avec tous les autres
    part: float = 0.0                                   # ce que la suite tient du plus rempli des textes d'en face et de celui-ci


def _part(L: list[Texte], k: int, places) -> float:
    return sum(L[k].plein[i] for i in places) / max(1, sum(L[k].plein))


def autres(x: dict, paires: set[frozenset], juges: dict[str, str], signer) -> list[Question]:
    """Ce qui se ressemble encore sans être en paire : (moule) le même moule, jamais montré, ou dont le « non » portait sur un texte du dehors ;
    (suite, racines) un texte du dehors et tous ceux qui ont la même suite ; (entier) un texte tout entier dans un autre, tous deux au registre :
    un seul mot plein et ses constantes, c'est une formule (M-135), elle n'est pas demandée."""
    L, li, hors = x["L"], x["liens"], set(x["dehors"])
    libre = lambda a, b: frozenset((L[a].cle, L[b].cle)) not in paires                                    # noqa: E731
    out, g = [], collections.defaultdict(list)
    for k, t in enumerate(L):
        m = moule(t)
        if len(m) - m.count("▢") >= max(2, m.count("▢")) and "▢" in m:
            g[m].append(k)
    for m, ks in g.items():
        v = juges.get("moule " + signer(m), "")
        if v in ("oui", "incertain"):
            continue
        ks = [k for k in ks if not (v and k in hors)]
        ks = [k for k in ks if any(j != k and libre(k, j) for j in ks)]
        if ks:
            ks.sort(key=lambda k: (k not in hors, k))
            out.append(Question("moule", m, [(k, {i: i for i in range(len(m))}) for k in ks], len(ks), 1.0))
    for sorte, classe, cle in (("suite", 2, "base"), ("racines", 4, "rac")):
        idx, par = _suites(L, cle), collections.defaultdict(list)
        for k in x["dehors"]:
            if li[k].classe == classe:
                par[tuple(getattr(L[k], cle)[i] for i in li[k].a)].append(k)
        for s, ks in par.items():
            ou = {j: {z: p + z for z in range(len(s))} for j, p in idx[s].items()}
            face = [j for j in ou if j not in ks]
            tenu = lambda k: _part(L, k, ou[k].values())                                                  # noqa: E731
            face.sort(key=lambda j: (-tenu(j), j))
            v = [(k, ou[k]) for k in ks] + [(j, ou[j]) for j in face]
            if len(v) >= 2:
                haut = sorted((tenu(k) for k, _ in v), reverse=True)
                out.append(Question(sorte, s, v, len(ks), min(max(tenu(k) for k in ks), tenu(face[0]) if face else haut[1])))
    idx = collections.defaultdict(list)
    for k, t in enumerate(L):
        if k not in hors and len({b for b, p in zip(t.base, t.plein) if p}) >= 2:
            idx[tuple(t.base)].append(k)
    par, longueurs = collections.defaultdict(dict), {len(b) for b in idx}
    for j, t in enumerate(L):
        if j in hors:
            continue
        for n in longueurs:
            for i in range(len(t.base) - n + 1):
                b = tuple(t.base[i:i + n])
                if b in idx and any(k != j and libre(k, j) for k in idx[b]):
                    par[b].setdefault(j, {z: i + z for z in range(n)})
    for b, ou in par.items():
        ks = [k for k in idx[b] if any(j != k and libre(k, j) for j in ou)]
        face = sorted((j for j in ou if j not in ks and any(libre(k, j) for k in ks)), key=lambda j: (-_part(L, j, ou[j].values()), j))
        if ks and (face or len(ks) > 1):
            out.append(Question("entier", b, [(k, {z: z for z in range(len(b))}) for k in ks] + [(j, ou[j]) for j in face], len(ks),
                                _part(L, face[0], ou[face[0]].values()) if face else 1.0))
    return sorted(out, key=lambda q: (-q.part, -len(q.cle), q.textes[0][0]))


def versets_dehors(T: dict[str, dict[str, Texte]], paires: dict[str, set]) -> tuple[list[str], int]:
    """Les versets entièrement dehors : ni le verset ni un de ses segments n'est dans une paire."""
    dedans, tous = set(), set()
    for d in ("souple", "aya"):
        for c, t in T[d].items():
            tous |= set(t.refs)
            if c in paires[d]:
                dedans |= set(t.refs)
    return sorted(tous - dedans, key=lambda r: tuple(map(int, r.split(":")))), len(tous)


def resume(L, dehors, liens) -> dict:
    c = collections.Counter(liens[k].classe for k in dehors)
    return {"textes": len(L), "dehors": len(dehors), "mots_dehors": sum(len(L[k].tous) * len(L[k].refs) for k in dehors),
            "mots": sum(len(t.tous) * len(t.refs) for t in L), "courts": sum(len(L[k].tous) < 4 for k in dehors),
            "classes": {CLASSES[i]: c[i] for i in range(len(CLASSES))}, "possibles": sum(c[i] for i in POSSIBLES),
            "deux_cotes": {CLASSES[i]: sum(liens[k].classe == i and liens[k].deux_cotes for k in dehors) for i in POSSIBLES},
            "liens": dict(collections.Counter(LIENS[liens[k].niveau] for k in dehors))}


def classe_des_versets(versets: list[str], res: dict) -> dict[str, tuple[int, str, int]]:
    """Chaque verset entièrement dehors : sa meilleure classe, lui-même ou un de ses segments : (classe, découpage, place)."""
    vu: dict[str, tuple[int, str, int]] = {}
    for d in ("aya", "souple"):
        for k in res[d]["dehors"]:
            for r in res[d]["L"][k].refs:
                x = (res[d]["liens"][k].classe, d, k)
                if r not in vu or x[0] < vu[r][0]:
                    vu[r] = x
    return {v: vu[v] for v in versets}


def calculer() -> dict:
    import yaml
    par = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    inv, cx = IN.lire(), EP.Contexte.lire()
    from . import pairs as P
    inv["base"] = [P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])]
    T = {d: textes(inv, d, cx) for d in ("souple", "aya")}
    paires = {d: en_paire(d) for d in T}
    out = {"T": T, "paires": paires, "cx": cx, "d": {}}
    for d in T:
        if paires[d] - set(T[d]):
            raise ValueError(f"dehors : {len(paires[d] - set(T[d]))} textes des paires ({d}) ne sont pas dans l'inventaire")
        L = list(T[d].values())
        dehors = [k for k, t in enumerate(L) if t.cle not in paires[d]]
        liens = lier(L, dehors, par["porte"]["frequent"])
        moules = memes_moules(L, dehors)
        for k, l in liens.items():
            l.classe = classer(l, k in moules)
            if l.b:
                o = T[d][l.autre]
                l.part_autre = sum(o.plein[i] for i in l.b) / sum(o.plein)
            if l.classe == 3:                           # le texte d'en face est celui du moule : d'abord le plus proche dans le texte
                j = min(moules[k], key=lambda j: (abs(j - k), j))
                ici = tuple(i for i, p in enumerate(L[k].plein) if not p or L[k].base[i] == L[j].base[i])     # et un mot plein pareil
                liens[k] = Lien(l.niveau, 0.0, L[j].cle, ici, ici, False, 3)
        out["d"][d] = {"L": L, "dehors": dehors, "liens": liens, "resume": resume(L, dehors, liens)}
    vs, out["n_versets"] = versets_dehors(T, paires)
    out["versets"] = classe_des_versets(vs, out["d"])
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from . import pages_dehors
    pages_dehors.main()

"""M-124, M-125 : ranger les paires de mots épars, et montrer celles qui posent problème. Description : rien n'est exclu du registre.

- **Mot plein** : un mot à racine, ou un nom propre. Tout le reste (les حروف, ٱلَّذِين, مَن, هُم…) est une **constante**.
- **Le même mot** (M-125) : même base et même racine, à l'écriture près (`pairs.base_commune`, M-126). Une constante :
  même base, même nature (مَا حرف n'est pas مَا اسم), et la même lettre de sens collée avant (بِه n'est pas لَه).
- **L'équation commune** : la plus longue suite d'éléments dans le même ordre dans les deux textes, **d'abord ce qui est collé** ; puis un
  حرف جر resté seul, loin de son mot, est retiré (M-125 : فِى … سَبِيل ٱللَّه). La واو seule ne compte pas.
- **Les sortes** : voir `sorte_de`. Un mot répété dans l'équation compte une fois.
- **Le moule** (M-125) : trois questions, `typer` : de quoi il est fait, comment il se tient, où est le vide.

`python -m etude.epars_problemes` : `tables/epars_equations.csv` (une paire par ligne), `tables/epars_problemes.json`, pages
`epars_problemes.html`, `epars_juger.html`, `moules.html`, `moules_mixtes.html` (`pages_moules`)."""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
from dataclasses import dataclass

from . import composition as CO
from . import huruf as HU
from . import mots_epars as ME
from . import revue_portes as RV
from .chemins import ETUDE_DIR, SORTIES

BLOC, DEUX, MOULE, RACINE = ("un petit bloc", "deux mots pleins ou plus", "un mot plein dans un moule",
                             "un mot plein et un mot de même racine")
INVERSE, SANS = "deux mots pleins, en ordre inverse", "un moule sans mot plein"
COLLE, SEUL = "un mot plein et ses constantes, collés", "un seul élément commun"
SORTES = (BLOC, DEUX, MOULE, RACINE, INVERSE, SANS, COLLE, SEUL)
PLACE = {BLOC: "paires", DEUX: "paires", MOULE: "à juger", RACINE: "à juger", INVERSE: "à voir", SANS: "moules mixtes",
         COLLE: "liste à part", SEUL: "liste à part"}
P_BASE, P_RACINE, P_CONST, P_CONST_BASE, P_JARR, P_CONTACT = 100000, 500, 300, 290, 100, 350   # un mot plein passe avant tout ; la racine seule, après une constante collée
REPONSES = "validation_m125"


@dataclass
class Contexte:
    """Ce que l'annotation dit de chaque place : sa nature (`pos`), ses lettres collées avant (`avant`)."""
    pos: dict
    avant: dict

    @classmethod
    def lire(cls) -> "Contexte":
        return cls(HU.contexte()[0], {r: tuple(c["avant"]) for r, c in CO.unites_coupees().items()})


VIDE = Contexte({}, {})


def lettres_de_sens(m: ME.Mot, cx: Contexte) -> tuple:
    """بِ, لِ, كَ collées avant une constante ; فَ, أَ, وَ et la لَ d'insistance n'en changent pas le sens."""
    out = [x for x in cx.avant.get(m.ref, ()) if x[:1] in "بك" or x == "لِ"]
    if cx.pos.get(m.ref) == "PRON" and re.match("(أَ|فَ|أَوَ)?لَ(ه|كُ|كَ|نَا|هُم)", m.forme) and not re.search("لَه(ُو|ِى|ُم)", m.forme):
        out.append("لِ")                                                # لَه, لَهم, لَكُم : la لِ devant un pronom s'écrit لَ
    return tuple(out)


def mot_plein(m: ME.Mot, cx: Contexte) -> bool:
    return m.sorte == "racine" or cx.pos.get(m.ref) == "PN"


def identite(m: ME.Mot) -> tuple:
    return m.base, m.racine


def poids(x: ME.Mot, y: ME.Mot, cx: Contexte) -> int:
    if "و" in (x.forme, y.forme):
        return 0
    px, py = mot_plein(x, cx), mot_plein(y, cx)
    if px and py:
        if identite(x) == identite(y):
            return P_BASE + (x.forme == y.forme)
        return P_RACINE if x.racine and x.racine == y.racine else 0
    if px or py or x.sorte != y.sorte or x.base != y.base or lettres_de_sens(x, cx) != lettres_de_sens(y, cx):
        return 0
    if x.sorte == "harf" and cx.pos.get(x.ref) == "P":
        return P_JARR
    return P_CONST if x.forme == y.forme else P_CONST_BASE


def touche(W: list[ME.Mot], i: int, j: int) -> bool:
    """Rien entre les deux places, ou la واو seule."""
    return all(m.forme == "و" for m in W[i + 1:j])


def equation(A: list[ME.Mot], B: list[ME.Mot], cx: Contexte) -> list[tuple[int, int, int]]:
    """[(place dans A, place dans B, poids)] : la suite de même ordre la plus lourde, sans les حروف جر restés seuls. Un mot répété
    (ٱللَّه … ٱللَّه) ne passe pas avant deux mots différents (ٱعْلَمُوا … ٱللَّه)."""
    eq = _suite(A, B, cx)
    f = pleins(A, eq)
    return _suite(A, B, cx, next(iter(f))) if len(f) == 1 and deux_mots_dans_l_ordre(A, B, cx) else eq


def _suite(A, B, cx: Contexte, faible: tuple | None = None) -> list[tuple[int, int, int]]:
    P = [[(0, None)] * (len(B) + 1) for _ in range(len(A) + 1)]
    M: dict = {}
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            best, w = max(P[i][j + 1], P[i + 1][j], key=lambda z: z[0]), poids(x, y, cx)
            if w:
                lourd = P_BASE // 100 if w >= P_BASE and identite(x) == faible else w
                av, colle = P[i][j], M.get((i - 1, j - 1))
                if colle and colle[0] + P_CONTACT >= av[0]:
                    av = (colle[0] + P_CONTACT, colle[1])
                M[i, j] = (av[0] + lourd, (av[1], i, j, w))
                if M[i, j][0] >= best[0]:
                    best = M[i, j]
            P[i + 1][j + 1] = best
    out, q = [], P[-1][-1][1]
    while q:
        out.append(q[1:])
        q = q[0]
    out = out[::-1]

    def colles(u, v):
        return touche(A, u[0], v[0]) and touche(B, u[1], v[1])
    return [e for k, e in enumerate(out) if e[2] != P_JARR or (k and colles(out[k - 1], e)) or (k + 1 < len(out) and colles(e, out[k + 1]))]


def blocs(A, B, eq) -> list[list]:
    """L'équation, coupée où deux éléments ne se touchent pas dans les deux textes."""
    out: list[list] = []
    for e in eq:
        if out and touche(A, out[-1][-1][0], e[0]) and touche(B, out[-1][-1][1], e[1]):
            out[-1].append(e)
        else:
            out.append([e])
    return out


@dataclass
class Paire:
    id: str
    a: str
    b: str
    eq: list
    sorte: str
    meme_ordre: bool
    cle: tuple = ()
    type: tuple = ()                                    # (de quoi il est fait, comment il se tient, où est le vide)
    eloignee: bool = False
    croises: tuple = ()                                 # INVERSE : les mots communs que l'ordre écarte


def nom_plein(m: ME.Mot) -> str:
    return m.racine or m.base


def communs(A: list[ME.Mot], B: list[ME.Mot], cx: Contexte) -> set:
    """Les racines (ou les noms propres) des mots pleins présents dans les deux textes, sans regarder l'ordre."""
    return set.intersection(*({nom_plein(m) for m in W if mot_plein(m, cx)} for W in (A, B)))


def pleins(A, eq) -> set:
    return {identite(A[i]) for i, _, w in eq if w >= P_BASE}


def tient_un_mot_sans_racine(A, B, eq) -> bool:
    """Un mot plein touche, dans les deux textes, un mot sans racine qui n'est pas un حرف : ٱلَّذِين كَفَرُوا, لَعَلّهم يَرْجِعُون."""
    return any((u[2] >= P_BASE and v[2] < P_RACINE and A[v[0]].sorte == "autre") or (v[2] >= P_BASE and u[2] < P_RACINE and A[u[0]].sorte == "autre")
               for b in blocs(A, B, eq) for u, v in zip(b, b[1:]))


def sorte_de(A, B, eq: list, serree: bool, cx: Contexte) -> str:
    com = communs(A, B, cx)
    memes = set.intersection(*({identite(m) for m in W if mot_plein(m, cx)} for W in (A, B)))
    f = pleins(A, eq)                                                   # un mot répété compte une fois
    r = {A[i].racine for i, _, w in eq if w == P_RACINE} - {x[1] for x in f}
    if serree and f and len(com) >= 2:
        return BLOC
    if len(f) >= 2:
        return DEUX
    if f and tient_un_mot_sans_racine(A, B, eq):
        return BLOC
    if len(memes) >= 2:
        return INVERSE
    if f and r:
        return RACINE
    if f and len(com) >= 2:
        return INVERSE
    if len({(A[i].base, w >= P_RACINE) for i, _, w in eq}) < 2:          # un seul élément, même répété (مَا … مَا)
        return SEUL
    if not f:
        return SANS
    return COLLE if len(blocs(A, B, eq)) == 1 else MOULE


FAIT = ("des حروف seuls", "des mots sans racine seuls", "mixte : حروف et mots sans racine", "un mot plein et des constantes",
        "un mot plein seul", "plusieurs mots pleins et des constantes", "plusieurs mots pleins seuls", "rien de fixe : la racine seule")
TENUE = ("un seul mot", "collé", "séparé", "un bloc et des mots séparés", "des blocs séparés")
MILIEU, BORDS = ("pas de vide au milieu", "un vide au milieu", "plusieurs vides au milieu"), ("ni avant ni après", "avant", "après", "avant et après")


def typer(A, B, eq, cx: Contexte) -> tuple[str, str, tuple[str, str]]:
    """Les trois questions du moule."""
    if not eq:
        return FAIT[7], TENUE[0], (MILIEU[0], BORDS[3])
    f = len(pleins(A, eq))
    c = {A[i].sorte for i, _, w in eq if w < P_RACINE}
    if f:
        fait = FAIT[(3 if c else 4) if f == 1 else (5 if c else 6)]
    else:
        fait = FAIT[7] if not c else FAIT[2] if len(c) > 1 else FAIT[0] if c == {"harf"} else FAIT[1]
    bl = blocs(A, B, eq)
    longs = sum(len(b) >= 2 for b in bl)
    tenue = TENUE[0] if len(eq) == 1 else TENUE[1] if len(bl) == 1 else TENUE[2] if not longs else TENUE[3] if longs == 1 else TENUE[4]
    av = not (touche(A, -1, eq[0][0]) and touche(B, -1, eq[0][1]))
    ap = not (touche(A, eq[-1][0], len(A)) and touche(B, eq[-1][1], len(B)))
    return fait, tenue, (MILIEU[min(len(bl) - 1, 2)], BORDS[av + 2 * ap])


def densite(A, eq: list) -> float:
    """Entre le premier et le dernier mot plein : la part du passage que l'équation tient (le texte le moins dense)."""
    k = [n for n, x in enumerate(eq) if x[2] >= P_BASE]
    if len(k) < 2:
        return 1.0
    e = eq[k[0]:k[-1] + 1]
    return min(len(e) / (e[-1][z] - e[0][z] + 1) for z in (0, 1))


def ecrire_cle(A, B, eq, cx: Contexte) -> tuple:
    """L'équation, en clés : (nom, sorte) et « … » entre deux blocs."""
    out = []
    for k, b in enumerate(blocs(A, B, eq)):
        if k:
            out.append(("…", ""))
        for i, _, w in b:
            m = A[i]
            out.append((m.racine, "racine") if w == P_RACINE else (m.base, "mot", m.racine) if w >= P_BASE
                       else ("".join(lettres_de_sens(m, cx)) + m.base, m.sorte))
    return tuple(out)


def ranger(gr: dict, T: dict, cx: Contexte, par: dict) -> tuple[list[Paire], dict]:
    """Toutes les paires éparses, rangées ; et le nom écrit de chaque élément (sa forme la plus fréquente)."""
    out, noms = [], collections.defaultdict(collections.Counter)
    for k, G in gr.items():
        for id_, a, b, *_ in G.paires:
            A, B, x, y = T[a][0], T[b][0], G.textes[a], G.textes[b]
            eq = equation(A, B, cx)
            p = Paire(id_, a, b, eq, sorte_de(A, B, eq, len(k) >= 2 and x.serre and y.serre, cx), x.ordre == y.ordre,
                      ecrire_cle(A, B, eq, cx), typer(A, B, eq, cx))
            p.eloignee = p.sorte == DEUX and densite(A, eq) < par["densite_min"]
            if p.sorte == INVERSE:
                com = communs(A, B, cx)
                p.croises = tuple(sorted(com))
                for W in (A, B):
                    for m in W:
                        if mot_plein(m, cx) and nom_plein(m) in com:
                            noms[nom_plein(m), "commun"][m.forme] += 1
            out.append(p)
            for (i, j, _), c in zip(eq, (c for c in p.cle if c[0] != "…")):
                noms[c].update((A[i].forme, B[j].forme))
    return out, noms


def nom(cle: tuple, noms: dict) -> str:
    return " ".join("…" if c[0] == "…" else f"[{c[0]}]" if c[1] == "racine" else noms[c].most_common(1)[0][0] for c in cle) or "rien"


def nom_inverse(p: Paire, noms: dict) -> str:
    return " ⇄ ".join(noms[r, "commun"].most_common(1)[0][0] for r in p.croises)


def signature(cle: tuple) -> str:
    """L'équation comme clé stable, pour garder le jugement de l'auteur d'un calcul à l'autre."""
    return " ".join(":".join(c) if c[1] else c[0] for c in cle)


def reponses() -> dict:
    f = SORTIES / "tables" / f"{REPONSES}_reponses.json"
    return {k: v.get("v", "") for k, v in json.loads(f.read_text(encoding="utf-8")).items() if v} if f.exists() else {}


def deux_mots_dans_l_ordre(A, B, cx: Contexte) -> bool:
    """Relu sans l'équation : deux mots pleins différents, chacun dans les deux textes, le premier avant le second des deux côtés."""
    a, b = ([(k, identite(m)) for k, m in enumerate(W) if mot_plein(m, cx)] for W in (A, B))
    dans_b = {(x, y) for k, x in b for q, y in b if k < q and x != y}
    return any(k < q and x != y and (x, y) in dans_b for k, x in a for q, y in a)


def controler(ps: list[Paire], gr: dict, T: dict, cx: Contexte) -> None:
    ids = [q[0] for G in gr.values() for q in G.paires]
    if sorted(p.id for p in ps) != sorted(ids):
        raise ValueError("epars_problemes : une paire manque ou est rangée deux fois")
    for p in ps:
        deux = deux_mots_dans_l_ordre(T[p.a][0], T[p.b][0], cx)
        if deux != (p.sorte == DEUX) and not (deux and p.sorte == BLOC):
            raise ValueError(f"epars_problemes : {p.id}, « {p.sorte} », mais deux mots pleins dans le même ordre : {deux}")
        for (i, j, _), (k, l, _) in zip(p.eq, p.eq[1:]):
            if not (i < k and j < l):
                raise ValueError(f"epars_problemes : {p.id}, l'équation n'est pas dans le même ordre des deux côtés")


def resume(ps: list[Paire], juges: dict) -> dict:
    c, J = collections.Counter(p.sorte for p in ps), collections.defaultdict(collections.Counter)
    t, e = collections.defaultdict(set), collections.defaultdict(set)
    for p in ps:
        t[p.sorte] |= {p.a, p.b}
        e[p.sorte].add(p.croises if p.sorte == INVERSE else p.cle)
        j = juges.get(frozenset((p.a, p.b)))
        if j:
            J[p.sorte][j] += 1
    return {"paires": len(ps), "sortes": dict(c), "eloignees": sum(p.eloignee for p in ps), "textes": {k: len(v) for k, v in t.items()},
            "equations": {k: len(v) for k, v in e.items()}, "jugements": {k: dict(v) for k, v in J.items()}}


def forme_du_moule(p: Paire) -> str:
    """Le vide du moule, dit avec les formes de la typologie des paires (M-58)."""
    milieu, bords = p.type[2]
    if p.sorte == INVERSE:
        return "croisée"
    if bords == BORDS[0]:
        return "chaîne x ▢ y ▢ z" if milieu == MILIEU[2] else "cadre x ▢ y"
    return {BORDS[1]: "fin commune ▢ y", BORDS[2]: "début commun x ▢", BORDS[3]: "milieu ▢ x ▢"}[bords]


def lien_typologie(ps: list[Paire], lignes: list[dict]) -> dict:
    """M-126 : ce que la typologie des paires dit des mêmes paires."""
    ty = {frozenset((x["texte_a"], x["texte_b"])): x for x in lignes}
    c, comp, desaccord = 0, collections.Counter(), collections.Counter()
    for p in ps:
        x = ty[frozenset((p.a, p.b))]
        comp[x["composition"]] += 1
        f = forme_du_moule(p)
        c += f == x["forme"]
        if f != x["forme"]:
            desaccord[x["forme"], f] += 1
    return {"accord": c, "composition": dict(comp.most_common()), "desaccord": [[*k, v] for k, v in desaccord.most_common()]}


def main() -> None:
    import yaml

    from . import pages_moules as PM
    sys.stdout.reconfigure(encoding="utf-8")
    par = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))["epars"]
    gr, _, T, _ = ME.calculer()
    cx = Contexte.lire()
    ps, noms = ranger(gr, T, cx, par)
    controler(ps, gr, T, cx)
    s, rep = resume(ps, RV.jugements()), reponses()
    with open(SORTIES / "tables" / "typologie_souple.csv", encoding="utf-8-sig", newline="") as g:
        s["typologie"] = lien_typologie(ps, list(csv.DictReader(g)))
    with open(SORTIES / "tables" / "epars_equations.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["id", "sorte", "place", "equation", "ordre_inverse", "fait_de", "tenue", "vide_milieu", "vide_bords", "eloignee", "jugement",
                    "refs_a", "refs_b", "texte_a", "texte_b"])
        for p in sorted(ps, key=lambda p: p.id):
            r = [" ".join(o[0].ref.rsplit(":", 1)[0] for o in T[t]) for t in (p.a, p.b)]
            w.writerow([p.id, p.sorte, PLACE[p.sorte], nom(p.cle, noms), nom_inverse(p, noms), *p.type[:2], *p.type[2], p.eloignee,
                        rep.get(signature(p.cle), "") if PLACE[p.sorte] == "à juger" else "", *r, p.a, p.b])
    (SORTIES / "tables" / "epars_problemes.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    for nom_page, fonction in PM.PAGES.items():
        (SORTIES / nom_page).write_text(fonction(ps, noms, T, cx, s), encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()

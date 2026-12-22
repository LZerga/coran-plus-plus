"""Classement des paires par types d'تشابه et matrice des types (JOURNAL M-33 à M-35).

Axe 1, la structure (ce que les deux textes partagent) :
- **A, variation d'un même texte** : au moins la moitié des mots du plus long texte identiques ; sous-types A5 un mot
  déplacé, A4 deux zones ou plus, A3 ajout ou retrait, A2 la clôture change, A6 l'ouverture change (M-56), A1 un mot
  ou un bloc remplacé au milieu ;
- **B, formule partagée** : un bloc identique d'au moins 3 mots à la suite (critère tiré de la validation M-31,
  confirmé à l'aveugle en M-48 bis) ;
- **C, construction partagée** : un même cadre « x … y » ancré (x ou y contient un mot non surveillé ; inventaire M-34),
  avec des remplissages différents ; tous les cadres ancrés partagés sont notés (M-36) ;
- **D, partage faible**.
Axe 2, la nature des changements : même racine, lettre ou pronom, autre racine, ajout ou retrait, déplacement,
plusieurs mots. Description seulement (règle 5).
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

from . import ajza as AJ
from . import contenus as CO
from . import formes as FM
from . import pairs as P
from . import portes as PO

TYPES = ("A1", "A2", "A3", "A4", "A5", "A6", "B", "C", "D")
NOMS_TYPES = {"A1": "A1 un mot ou un bloc remplacé au milieu", "A2": "A2 la clôture change", "A3": "A3 ajout ou retrait",
              "A6": "A6 l'ouverture change",
              "A4": "A4 plusieurs changements", "A5": "A5 un mot déplacé", "B": "B formule partagée",
              "C": "C construction partagée", "D": "D partage faible"}
NATURES = ("même racine", "lettre ou pronom", "autre racine", "ajout ou retrait", "déplacement", "plusieurs mots")
_CODE = {1: "lettre ou pronom", 2: "lettre ou pronom", 3: "même racine", 4: "autre racine"}


@dataclass
class Classe:
    a: int
    b: int
    type: str
    natures: list[str]
    cadre: str = ""                                            # le cadre affiché (le plus long)
    marques: list[str] = field(default_factory=list)
    cadres: list[str] = field(default_factory=list)            # tous les cadres ancrés partagés (M-36)
    trou: tuple[int, int] | None = None                         # C : un mot contre un mot (places dans A et B, M-37)
    # M-58 : la nouvelle typologie (l'attribut `type` ci-dessus est l'ancien type, gardé pour la traçabilité)
    forme: str = ""
    composition: str = ""
    xy: str = ""
    trous: str = ""
    natures_lues: list[str] = field(default_factory=list)
    quantite: float = 0.0
    signature: str = ""
    # M-64 : la partie commune (règle de M-60) et son groupe (même forme, même partie commune)
    partie: str = ""
    blocs: list[tuple[int, int, int]] = field(default_factory=list)      # (place dans A, place dans B, longueur)
    groupe: str = ""
    groupe_paires: int = 0
    groupe_textes: int = 0
    sorte: str = ""                          # M-84 : sans racine seulement, à racine seulement, mêlée

    @property
    def nouveau(self) -> str:
        return self.forme if self.composition in ("", "—") else f"{self.forme} · {self.composition}"


def natures_de(contenu: list[str]) -> list[str]:
    out = set()
    for z in contenu:
        ops = z.split(" : ")[0]
        if "E3" in ops:
            out.add("même racine")
        if "E1" in ops or "E2" in ops:
            out.add("lettre ou pronom")
        if "E4" in ops:
            out.add("autre racine")
        if "O1" in ops:
            out.add("ajout ou retrait")
        if "O3" in ops:
            out.add("déplacement")
    return [n for n in NATURES if n in out]


def sous_type_a(f, la: int, lb: int) -> str:
    st = PO.sous_type_court(f)
    if st:
        return st
    if f.pos_a and f.pos_b and max(f.pos_a) == la - 1 and max(f.pos_b) == lb - 1:
        return "A2"
    if f.pos_a and f.pos_b and min(f.pos_a) == 0 and min(f.pos_b) == 0:      # M-56 : le début des deux textes
        return "A6"
    return "A1"


def index_cadres(cadres: list[AJ.CadreXY]) -> dict[int, list[int]]:
    idx = collections.defaultdict(list)
    for n, c in enumerate(cadres):
        for k in c.occ:
            idx[k].append(n)
    return idx


def decrire(c: Classe, E, Q: set[str]) -> Classe:
    """M-58 : la forme, la composition, les trous et leurs natures, la quantité (mesure)."""
    f = FM.forme(E[c.a], E[c.b], Q, sans_isoles=True)
    c.forme, c.composition, c.xy, c.trous = f.forme, f.composition, f.xy, f.sorte_trous
    c.natures_lues, c.quantite, c.signature = f.natures_lues, f.quantite, f.signature
    c.partie, c.blocs = CO.contenu(E[c.a], f), list(f.blocs)                  # M-64
    c.sorte = CO.sorte(E[c.a], f)                                              # M-84
    return c


def numeroter(cl: list[Classe], prefixe: str) -> dict[tuple[str, str], str]:
    """M-64 : le groupe de chaque paire, les paires de même forme et de même partie commune ; numéros dans l'ordre des
    textes (du plus grand groupe au plus petit), puis des paires, de la forme, de la partie."""
    g: dict[tuple[str, str], list] = {}
    for c in cl:
        if c.partie:
            x = g.setdefault((c.forme, c.partie), [0, set()])
            x[0] += 1
            x[1].update((c.a, c.b))
    ordre = sorted(g, key=lambda k: (-len(g[k][1]), -g[k][0], k[0], k[1]))
    num = {k: f"{prefixe}{i:05d}" for i, k in enumerate(ordre, 1)}
    for c in cl:
        if c.partie:
            k = (c.forme, c.partie)
            c.groupe, c.groupe_paires, c.groupe_textes = num[k], g[k][0], len(g[k][1])
    return num


def classer(r, fiches, cadres: list[AJ.CadreXY], params: dict, Q: set[str] | None = None) -> list[Classe]:
    out = _classer_ancien(r, fiches, cadres, params)
    E = [t.seg.els for t in r.textes]
    Q = PO.surveilles(r.textes, params) if Q is None else Q
    cl = [decrire(c, E, Q) for c in out]
    numeroter(cl, "S" if r.decoupage == "souple" else "V")                     # M-64
    return cl


def _classer_ancien(r, fiches, cadres: list[AJ.CadreXY], params: dict) -> list[Classe]:
    F = [t.forms for t in r.textes]
    E = [t.seg.els for t in r.textes]
    seuil = params["vues"]["variation_degre_min"]
    idx = index_cadres(cadres)
    out = []
    for f in fiches:
        A, B = F[f.a], F[f.b]
        marques = ["à vérifier"] if f.porte == "3" else []
        court = getattr(f, "court", False)                      # M-117 : la porte « une zone », un texte de 2 ou 3 cases
        if f.porte in ("bases", "racines") or court:            # M-46 : l'échelle et M-03 assouplie
            marques = marques + ["courte" if court else {"bases": "par bases", "racines": "par racines"}[f.porte]]
        if f.degre >= seuil or f.porte in ("bases", "racines") or court:
            out.append(Classe(f.a, f.b, sous_type_a(f, len(A), len(B)), natures_de(f.contenu), "", marques))
            continue
        if max(f.suites or [0]) >= 3:
            out.append(Classe(f.a, f.b, "B", natures_de(f.contenu), "", marques))      # seuil confirmé (M-48 bis)
            continue
        communs = set(idx.get(f.a, ())) & set(idx.get(f.b, ()))
        partages = [cadres[n] for n in communs if cadres[n].remplissage(F, f.a) != cadres[n].remplissage(F, f.b)]
        ancres = [c for c in partages if not c.frequents]          # M-36 : x ou y contient un mot non surveillé
        if ancres:
            ancres.sort(key=lambda c: (-(len(c.x) + len(c.y)), -len(c.occ), str(c)))
            c = ancres[0]
            _, a1, b0, _ = c.occ[f.a]
            _, c1, d0, _ = c.occ[f.b]
            trou = None
            if b0 - a1 == 2 and d0 - c1 == 2:              # un mot contre un mot dans le trou
                nat = [_CODE[P.code(E[f.a][a1 + 1], E[f.b][c1 + 1])]]
                trou = (a1 + 1, c1 + 1)
            else:
                nat = ["plusieurs mots"]
            out.append(Classe(f.a, f.b, "C", nat, str(c), marques, [str(x) for x in ancres], trou))
            continue
        if partages:
            marques = marques + ["cadres de mots fréquents"]
        out.append(Classe(f.a, f.b, "D", natures_de(f.contenu), "", marques))
    return out


def matrice(cl: list[Classe]) -> dict[str, dict[str, int]]:
    m = {t: {n: 0 for n in NATURES} for t in TYPES}
    for c in cl:
        for n in c.natures:
            m[c.type][n] += 1
    return m


def _croiser(cl, cle, cols) -> dict[str, dict[str, int]]:
    c = collections.Counter((x.forme, v) for x in cl for v in cle(x))
    return {f: {k: c[(f, k)] for k in cols} for f in FM.FORMES}


def resume(cl: list[Classe]) -> dict:
    nat = collections.Counter(n for c in cl for n in set(c.natures_lues))
    return {"paires": len(cl), "formes": {f: sum(c.forme == f for c in cl) for f in FM.FORMES},
            "forme_composition": _croiser(cl, lambda c: [c.composition], FM.COMPOSITIONS),
            "forme_trous": _croiser(cl, lambda c: [s for s in FM.TROU_SORTES if s in c.trous.split(" + ")], FM.TROU_SORTES),
            "forme_natures": _croiser(cl, lambda c: set(c.natures_lues), FM.NATURES),
            "forme_quantite": _croiser(cl, lambda c: [FM.bande(c.quantite)], FM.BANDES),
            "natures": {n: nat[n] for n in FM.NATURES},
            "xy": dict(collections.Counter(c.xy for c in cl if c.xy)),
            "ancien_forme": {t: {f: sum(c.type == t and c.forme == f for c in cl) for f in FM.FORMES} for t in TYPES},
            "types": {t: sum(c.type == t for c in cl) for t in TYPES},
            "a_verifier_par_type": {t: sum(c.type == t and "à vérifier" in c.marques for c in cl) for t in TYPES},
            "D_cadres_mots_frequents": sum(c.type == "D" and "cadres de mots fréquents" in c.marques for c in cl),
            "A_par_marque": {m: sum(c.type.startswith("A") and m in c.marques for c in cl)
                             for m in ("par bases", "par racines", "courte")},
            "C_cadres_par_paire": round(sum(len(c.cadres) for c in cl if c.type == "C") / max(1, sum(c.type == "C" for c in cl)), 2),
            "parties": _resume_parties(cl)}


def _resume_parties(cl: list[Classe]) -> dict:
    """M-64 : les groupes (même forme, même partie commune)."""
    g = {}
    for c in cl:
        if c.groupe:
            g[c.groupe] = (c.groupe_paires, c.groupe_textes, c.forme, c.partie)
    return {"groupes": len(g), "paires_avec_partie": sum(bool(c.groupe) for c in cl),
            "groupes_de_2_paires_ou_plus": sum(v[0] >= 2 for v in g.values()),
            "paires_dans_un_groupe_de_2_paires_ou_plus": sum(v[0] for v in g.values() if v[0] >= 2),
            "plus_grand_groupe_textes": max((v[1] for v in g.values()), default=0),
            "par_forme": {f: sum(v[2] == f for v in g.values()) for f in FM.FORMES[:-1]},
            "plus_grands": sorted(([k, *v] for k, v in g.items()), key=lambda z: z[0])[:15]}


def table(cl: list[Classe], r) -> "pd.DataFrame":
    import pandas as pd
    return pd.DataFrame([{"type": c.nouveau, "forme": c.forme, "composition": c.composition,
                          "partie_commune": c.partie, "groupe": c.groupe, "groupe_paires": c.groupe_paires or "",
                          "groupe_textes": c.groupe_textes or "", "xy": c.xy, "trous": c.trous,
                          "natures": " | ".join(c.natures_lues), "quantite": round(c.quantite, 3), "signature": c.signature,
                          "type_ancien": c.type, "nature_ancienne": " | ".join(c.natures), "cadre": c.cadre, "tous_les_cadres": " || ".join(c.cadres), "marques": " | ".join(c.marques),
                          "texte_a": " ".join(r.textes[c.a].forms), "refs_a": " ".join(r.textes[c.a].refs),
                          "texte_b": " ".join(r.textes[c.b].forms), "refs_b": " ".join(r.textes[c.b].refs), "sorte": c.sorte} for c in cl])

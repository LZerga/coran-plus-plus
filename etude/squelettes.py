"""Le squelette de chaque paire (JOURNAL M-66) : tous les mots identiques alignés, dans le même ordre, y compris les petits
mots surveillés isolés que M-58 (5) laisse hors de la partie commune ; les squelettes qui reviennent, cherchés dans tout
le Coran, comparés au hasard (mots mélangés dans chaque texte) ; vos jugements par période.
M-68 (2), décision de l'auteur : un bloc fait d'une seule واو (واو isolée) ne compte pas dans le squelette.
Exploratoire : la typologie M-58 et le calcul principal ne changent pas. (python -m etude.squelettes)"""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time
from dataclasses import dataclass, field

from . import contenus as CO
from . import formes as FM
from .chemins import SORTIES

GRAINE = 20261204
TIRAGES = 20
BORD = "▢"
SEP = " … "
MIN_BLOCS = 2            # squelettes cherchés dans le Coran : au moins 2 blocs …
MIN_PAIRES = 2           # … portés par au moins 2 paires
WAW = "و"                # M-68 (2) : la واو isolée (un bloc d'un seul mot « و ») est retirée du squelette


@dataclass
class Squel:
    """Le squelette d'une paire : blocs (i, j, n) de l'alignement complet, le texte du squelette, ce qu'il ajoute."""
    texte: str                         # « » si la paire est croisée ou sans bloc
    blocs: list[tuple[int, int, int]]
    ajout: int                         # mots du squelette hors de la partie commune (M-64)
    trou_max: int                      # le plus grand trou entre deux blocs, dans l'un ou l'autre texte
    croisee: bool
    sans_ancre: bool                   # la partie commune M-64 n'a que des mots surveillés (M-60 (3))
    partie: str
    waw: int = 0                       # blocs « و » retirés (M-68 (2))


def ecrire(A, la: int, lb: int, blocs: list[tuple[int, int, int]]) -> str:
    """Le squelette écrit : blocs mot pour mot dans l'ordre de A, séparés par « … » ; « ▢ » pour un bord ouvert."""
    if not blocs:
        return ""
    corps = SEP.join(" ".join(A[k].form for k in range(i, i + n)) for i, _, n in blocs)
    i0, j0, _ = blocs[0]
    i1, j1, n1 = blocs[-1]
    debut = "" if i0 == 0 and j0 == 0 else BORD + " "
    fin = "" if i1 + n1 == la and j1 + n1 == lb else " " + BORD
    return debut + corps + fin


def squelette(A, B, Q: set[str], res=None) -> Squel:
    from . import pairs as P
    res = res or P.compare(A, B)
    plein = FM.forme(A, B, Q, res, sans_isoles=False)
    part = FM.forme(A, B, Q, res, sans_isoles=True)
    partie = CO.contenu(A, part)
    sans_ancre = bool(part.blocs) and part.ancres == 0
    if not plein.blocs or not plein.parallele:
        return Squel("", [], 0, 0, bool(plein.blocs), sans_ancre, partie)
    bl = [b for b in plein.blocs if not (b[2] == 1 and A[b[0]].form == WAW)]
    waw = len(plein.blocs) - len(bl)
    if not bl:
        return Squel("", [], 0, 0, False, sans_ancre, partie, waw)
    dans_partie = {i + k for i, _, n in part.blocs for k in range(n)}
    ajout = sum(i + k not in dans_partie for i, _, n in bl for k in range(n))
    trous = [max(b1[0] - (b0[0] + b0[2]), b1[1] - (b0[1] + b0[2])) for b0, b1 in zip(bl, bl[1:])]
    return Squel(ecrire(A, len(A), len(B), bl), bl, ajout, max(trous, default=0), False, sans_ancre, partie, waw)


def lire(s: str) -> tuple[bool, list[list[str]], bool]:
    """« ▢ a b … c ▢ » → (début ouvert, [[a, b], [c]], fin ouverte)."""
    w = s.split(SEP)
    debut = w[0].startswith(BORD + " ")
    fin = w[-1].endswith(" " + BORD)
    if debut:
        w[0] = w[0][len(BORD) + 1:]
    if fin:
        w[-1] = w[-1][:-len(BORD) - 1]
    return debut, [x.split() for x in w], fin


def porte(mots: list[str], debut_ouvert: bool, blocs: list[list[str]], fin_ouverte: bool, trou_max: int) -> bool:
    """Le texte `mots` porte-t-il le squelette ? Blocs dans l'ordre, d'un seul tenant, trous de 0 à `trou_max` mots, bords
    respectés. Un trou de 0 mot est possible : deux blocs qui se touchent dans un texte sont séparés dans l'autre (écart
    au protocole M-66, qui disait « au moins 1 mot » : les textes des paires elles-mêmes n'étaient pas retrouvés)."""
    L = len(mots)

    def place(k: int, debut: int) -> bool:          # le bloc k peut-il commencer en `debut` (et la suite suivre) ?
        b = blocs[k]
        if mots[debut:debut + len(b)] != b:
            return False
        fin = debut + len(b)
        if k == len(blocs) - 1:
            return fin_ouverte or fin == L
        return any(place(k + 1, fin + g) for g in range(0, trou_max + 1) if fin + g < L)

    if not debut_ouvert:
        return place(0, 0)
    return any(place(0, d) for d in range(L))


@dataclass
class Groupe:
    texte: str
    paires: list[int] = field(default_factory=list)
    textes: set[int] = field(default_factory=set)
    trou_max: int = 0
    ajout: int = 0
    coran_textes: int = 0
    coran_occ: int = 0
    hasard: list[int] = field(default_factory=list)
    vus: set[int] = field(default_factory=set)

    @property
    def nb_blocs(self) -> int:
        return self.texte.count(SEP) + 1

    @property
    def hasard_moyen(self) -> float:
        return sum(self.hasard) / len(self.hasard) if self.hasard else 0.0

    @property
    def dans_le_hasard(self) -> bool:
        return bool(self.hasard) and self.coran_textes <= max(self.hasard)


def grouper(paires: list[tuple[int, int]], sq: list[Squel]) -> dict[str, Groupe]:
    g: dict[str, Groupe] = {}
    for k, ((a, b), s) in enumerate(zip(paires, sq)):
        if not s.texte:
            continue
        x = g.setdefault(s.texte, Groupe(s.texte))
        x.paires.append(k)
        x.textes.update((a, b))
        x.trou_max = max(x.trou_max, s.trou_max)
        x.ajout = max(x.ajout, s.ajout)
    return g


def chercher(groupes: list[Groupe], textes: list[list[str]], occ: list[int], graine: int = GRAINE,
             tirages: int = TIRAGES) -> None:
    """Le compte dans tout le Coran, puis sur `tirages` Corans aux mots mélangés dans chaque texte."""
    index = collections.defaultdict(set)
    for t, mots in enumerate(textes):
        for w in mots:
            index[w].add(t)
    rng = random.Random(graine)
    melanges = []
    for _ in range(tirages):
        m = []
        for mots in textes:
            x = list(mots)
            rng.shuffle(x)
            m.append(x)
        melanges.append(m)
    for gr in groupes:
        d, blocs, f = lire(gr.texte)
        mots = {w for b in blocs for w in b}
        cands = set.intersection(*(index[w] for w in mots)) if mots else set()
        trou = max(gr.trou_max, 1)
        vus = [t for t in cands if porte(textes[t], d, blocs, f, trou)]
        gr.vus = set(vus)
        gr.coran_textes, gr.coran_occ = len(vus), sum(occ[t] for t in vus)
        gr.hasard = [sum(porte(m[t], d, blocs, f, trou) for t in cands) for m in melanges]


def jugements(par_textes: dict[frozenset, int], sq: list[Squel]) -> list[dict]:
    """Vos réponses retrouvées dans la table, avec leur période (M-31, M-47, M-48 bis, M-50, M-63)."""
    from . import tableau as TB
    sources = list(TB.VALIDATIONS) + [("M-63", SORTIES / "tables" / "validation_m63_cle.csv",
                                        SORTIES / "tables" / "validation_m63_reponses.csv")]
    out = []
    for nom, cle_p, rep_p in sources:
        if not (cle_p.exists() and rep_p.exists()):
            continue
        rep = {int(z["num"]): z["reponse"].strip() for z in _lire(rep_p)}
        for c in _lire(cle_p):
            k = par_textes.get(frozenset((c["texte_a"], c["texte_b"])))
            r = rep.get(int(c["num"]), "")
            if k is not None and r:
                s = sq[k]
                out.append({"periode": nom, "reponse": r, "enrichie": s.ajout > 0, "sans_ancre": s.sans_ancre,
                            "croisee": s.croisee})
    return out


def taux(js: list[dict]) -> dict:
    oui = sum(j["reponse"] == "oui" for j in js)
    non = sum(j["reponse"] == "non" for j in js)
    inc = sum(j["reponse"] == "incertain" for j in js)
    return {"n": len(js), "oui": oui, "non": non, "incertain": inc, "part_oui": oui / (oui + non) if oui + non else None}


PERIODES = ("M-31", "M-47", "M-48 bis", "M-50", "M-63")


def resume(sq: list[Squel], groupes: dict[str, Groupe], jug: list[dict]) -> dict:
    avec = [s for s in sq if s.texte]
    ajouts = collections.Counter(min(s.ajout, 4) for s in avec)
    cherches = [g for g in groupes.values() if g.coran_textes or g.hasard]
    out = {"paires": len(sq), "croisees": sum(s.croisee for s in sq), "sans_bloc": sum(not s.blocs and not s.croisee
                                                                                         for s in sq),
           "waw_retiree": sum(s.waw > 0 for s in sq),
           "vides_apres_waw": sum(s.waw > 0 and not s.blocs for s in sq),
           "avec_squelette": len(avec), "enrichies": sum(s.ajout > 0 for s in avec),
           "ajout": {("4 et plus" if k == 4 else str(k)): ajouts[k] for k in range(5)},
           "sans_ancre": sum(s.sans_ancre for s in avec),
           "sans_ancre_enrichies": sum(s.sans_ancre and s.ajout > 0 for s in avec),
           "groupes": len(groupes), "groupes_cherches": len(cherches),
           "groupes_dans_le_hasard": sum(g.dans_le_hasard for g in cherches),
           "groupes_textes_des_paires_non_retrouves": sum(not g.textes <= g.vus for g in cherches),   # attendu : 0
           "groupes_cherches_enrichis": sum(g.ajout > 0 for g in cherches),
           "jugements": {"retrouves": len(jug)}}
    for p in PERIODES:
        js = [j for j in jug if j["periode"] == p]
        out["jugements"][p] = {
            "toutes": {"enrichie": taux([j for j in js if j["enrichie"]]),
                       "non enrichie": taux([j for j in js if not j["enrichie"] and not j["croisee"]])},
            "sans mot ancré": {"enrichie": taux([j for j in js if j["enrichie"] and j["sans_ancre"]]),
                               "non enrichie": taux([j for j in js if not j["enrichie"] and j["sans_ancre"]
                                                     and not j["croisee"]])}}
    return out


def _lire(p) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def calculer(r, Q: set[str], rows: list[dict]) -> tuple[list[tuple[int, int]], list[Squel], dict[str, Groupe], dict]:
    from . import pairs as P
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    paires, sq = [], []
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        A, B = T[a].seg.els, T[b].seg.els
        paires.append((a, b))
        sq.append(squelette(A, B, Q, P.compare(A, B)))
    groupes = grouper(paires, sq)
    cherches = [g for g in groupes.values() if g.nb_blocs >= MIN_BLOCS and len(g.paires) >= MIN_PAIRES]
    chercher(cherches, [list(t.forms) for t in T], [t.n_occ for t in T])
    par_textes = {frozenset((rows[k]["texte_a"], rows[k]["texte_b"])): k for k in range(len(rows))}
    jug = jugements(par_textes, sq)
    return paires, sq, groupes, resume(sq, groupes, jug)


def table(groupes: dict[str, Groupe], paires, T) -> list[dict]:
    out = []
    for g in sorted(groupes.values(), key=lambda g: (-len(g.textes), -len(g.paires), g.texte)):
        a, b = paires[g.paires[0]]
        out.append({"squelette": g.texte, "blocs": g.nb_blocs, "paires": len(g.paires), "textes": len(g.textes),
                    "mots_ajoutes": g.ajout, "trou_max": g.trou_max,
                    "coran_textes": g.coran_textes if g.hasard else "", "coran_occurrences": g.coran_occ if g.hasard else "",
                    "hasard_moyen": round(g.hasard_moyen, 2) if g.hasard else "",
                    "hasard_max": max(g.hasard) if g.hasard else "",
                    "marque": "dans le hasard" if g.dans_le_hasard else "",
                    "texte_a": " ".join(T[a].forms), "refs_a": " ".join(T[a].refs),
                    "texte_b": " ".join(T[b].forms), "refs_b": " ".join(T[b].refs)})
    return out


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_squelettes as PS
    from . import portes as PO
    from . import recensement as R
    from .chemins import ETUDE_DIR
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    d = "souple"
    r = R.recenser(C.load(), d, params)
    Q = PO.surveilles(r.textes, params)
    rows = _lire(SORTIES / "tables" / f"typologie_{d}.csv")
    paires, sq, groupes, s = calculer(r, Q, rows)
    tab = table(groupes, paires, r.textes)
    with open(SORTIES / "tables" / f"squelettes_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tab[0]))
        w.writeheader()
        w.writerows(tab)
    with open(SORTIES / "tables" / f"squelettes_paires_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["texte_a", "texte_b", "partie_commune", "squelette", "mots_ajoutes",
                                          "sans_mot_ancre", "croisee"])
        w.writeheader()
        for x, q in zip(rows, sq):
            w.writerow({"texte_a": x["texte_a"], "texte_b": x["texte_b"], "partie_commune": q.partie,
                        "squelette": q.texte, "mots_ajoutes": q.ajout, "sans_mot_ancre": int(q.sans_ancre),
                        "croisee": int(q.croisee)})
    s["duree_s"] = round(time.time() - t0)
    (SORTIES / "tables" / "squelettes.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / f"squelettes_{d}.html").write_text(PS.page_squelettes(s, tab), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print(json.dumps(s, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

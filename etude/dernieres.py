"""M-148 : la dernière recherche des متشابهات que les portes ne prennent pas, par les seules racines, dans n'importe quel ordre.

Les portes comptent des mots écrits pareil ou de même base ; `manquantes` (M-141) cherche la même suite. Restent des textes courts qui ont les mêmes racines sous
d'autres formes, ou dans un autre ordre (`فَسَبِّح بِٱسْم رَبّكَ ٱلْعَظِيم` / `سَبِّح ٱسْم رَبّكَ ٱلْأَعْلَى`). Chaque texte est comparé à tous les autres par l'ensemble des racines de ses
mots pleins (un nom propre compte par sa base). Un couple qui n'est pas déjà une paire est proposé si les deux textes ont en commun :
- trois racines ou plus, qui font les trois quarts de celles du texte qui en a le plus ;
- ou quatre ou plus, qui en font 60 % ;
- ou deux racines rares (12 textes au plus), qui en font la moitié ;
- ou deux racines qui sont toutes celles des deux textes, dont une rare.
Une question par ensemble de racines communes. Elle est **forte** si deux au moins de ces racines ne sont pas très répandues (`porte.frequent` : 2 % des textes), **faible** sinon
(`أله`, `علم`, `قول`, `كون`… seuls). Les seuils ont été choisis en regardant combien de couples ils donnent : ils rangent ce qui est à lire, ils ne prouvent rien.

Ce que l'auteur a déjà jugé n'est pas reproposé. En versets : seulement les couples que rien ne relie par leurs segments. Rien n'entre avant sa réponse.

`python -m etude.dernieres` : `tables/dernieres_<d>.csv`, `tables/dernieres.json`, page `dernieres.html`."""

from __future__ import annotations

import collections
import json
import sys

import numpy as np
import yaml

from . import dehors as D
from . import manquantes as MQ
from . import pages_dehors as PD
from . import tri_epars as TR
from . import versets_tri as VT
from .chemins import ETUDE_DIR, SORTIES
from .pages import nb, page
from .pages_ensembles import STYLE
from .pages_moules import CSS, SCRIPT_JUGER

RARE = 12
REPONSES = "validation_m148"


def racines(t: D.Texte) -> frozenset:
    return frozenset(r for r, p in zip(t.rac, t.plein) if p)


def assez(c: int, rares: int, court: int, long: int) -> bool:
    """`c` racines communes, dont `rares` ; `court`, `long` : celles des deux textes."""
    return (c >= 3 and 4 * c >= 3 * long) or (c >= 4 and 5 * c >= 3 * long) or (rares >= 2 and 2 * c >= long) or (c >= 2 and c == long and rares >= 1)


def deja_jugees() -> set[frozenset]:
    """Les couples de textes que l'auteur a déjà lus sur une page à juger, quelle que soit sa réponse."""
    out = set()
    for f in sorted(ETUDE_DIR.glob("jugements_*.json")):
        for x in json.loads(f.read_text(encoding="utf-8")):
            out |= {frozenset((p["a"], p["b"])) for p in x.get("paires") or [] if "a" in p}
    return out


def _places(x: D.Texte, y: D.Texte, r) -> tuple[int, int]:
    """Une place de la racine dans chaque texte : le même mot d'abord, puis la même base, puis la première."""
    c = [(x.mots[i].forme != y.mots[j].forme, x.base[i] != y.base[j], i, j) for i, a in enumerate(x.rac) if a == r and x.plein[i]
         for j, b in enumerate(y.rac) if b == r and y.plein[j]]
    return min(c)[2:]


def chercher(L: list[D.Texte], paires: set[tuple[int, int]], lus: set[frozenset], frequent: float) -> tuple[list[MQ.Manque], set]:
    R = [racines(t) for t in L]
    n = collections.Counter(r for x in R for r in x)
    num = {r: k for k, r in enumerate(n)}
    X = np.zeros((len(L), len(num)), np.float32)
    for k, x in enumerate(R):
        X[k, [num[r] for r in x]] = 1
    C = X @ X.T
    rares = (X * np.array([n[r] <= RARE for r in num], np.float32)) @ X.T
    out = []
    for a, b in zip(*np.nonzero(np.triu(C >= 2, 1))):
        la, lb = len(R[a]), len(R[b])
        if (a, b) in paires or not assez(int(C[a, b]), int(rares[a, b]), min(la, lb), max(la, lb)) or frozenset((L[a].cle, L[b].cle)) in lus:
            continue
        com = sorted(R[a] & R[b], key=str)
        pl = sorted(_places(L[a], L[b], r) for r in com)
        out.append(MQ.Manque(int(a), int(b), "racines", tuple(com), tuple(i for i, _ in pl), tuple(j for _, j in pl)))
    return out, {r for r in n if n[r] >= frequent * len(L)}


def questions(L: list[D.Texte], ms: list[MQ.Manque], repandues: set) -> tuple[list, list]:
    """(les fortes, les faibles), chacune {racines : couples} en liste, les plus nettes d'abord."""
    g = collections.defaultdict(list)
    for m in ms:
        g[m.cle].append(m)
    part = lambda m: len(m.cle) / max(len(racines(L[m.a])), len(racines(L[m.b])))  # noqa: E731
    q = sorted(g.items(), key=lambda z: (-sum(r not in repandues for r in z[0]), -max(map(part, z[1])), -len(z[0]), str(z[0])))
    fort = [x for x in q if sum(r not in repandues for r in x[0]) >= 2]
    return fort, [x for x in q if x not in fort]


def _blocs(L, qs, d: str) -> str:
    out = []
    for n, (cle, v) in enumerate(qs):
        lg = MQ._lignes(L, v)
        t = " … ".join(L[v[0].a].mots[i].forme for i in v[0].pa)
        out.append(PD._question(f"{d} {PD.signature((c,) for c in cle)}", t, f"{nb(len(lg))} textes, {nb(len(v))} paire{'s' if len(v) > 1 else ''}", lg, f"{d}{n}"))
    return "".join(out)


def page_dernieres(o: dict) -> str:
    noms = {"souple": "segments", "aya": "versets"}
    lig, blocs = [], []
    for d, nom in noms.items():
        L, (fort, faible) = o[d]["L"], o[d]["q"]
        np_ = lambda q: sum(len(v) for _, v in q)  # noqa: E731
        lig.append(f"<tr><td><a href='#{d}'>{nom}</a></td><td class='n'>{nb(len(fort))}</td><td class='n'>{nb(np_(fort))}</td><td class='n'>{nb(len(faible))}</td><td class='n'>{nb(np_(faible))}</td></tr>")
        blocs.append(f"<h2 id='{d}'>{len(blocs) + 1}. Les {nom}</h2>{_blocs(L, fort, d + 'f')}"
                     + (f"<details><summary>{nb(len(faible))} questions plus faibles : au plus une racine commune n'est pas très répandue</summary>{_blocs(L, faible, d + 'x')}</details>" if faible else ""))
    corps = f"""{STYLE}{CSS}<style>.lg{{padding:2px 0}}.lg .ar{{font-size:20px;line-height:1.8}}.juge{{padding:12px 0}}</style>
<h1>La dernière recherche : à juger</h1>
<p>Des textes courts qui ont <b>les mêmes racines</b>, mais sous d'autres formes ou dans un autre ordre. Les portes ne les prennent pas : elles comptent les mots écrits presque pareil.
Chaque texte du Coran a été comparé à tous les autres (M-148).</p>
<div class='wrap'><table><tr><th></th><th class='n'>questions</th><th class='n'>paires</th><th class='n'>questions plus faibles</th><th class='n'>paires</th></tr>{''.join(lig)}</table></div>
<p>Pour chaque question : <b>ces textes sont-ils de vrais <bdi>متشابهات</bdi> ?</b> Rien n'entre avant votre réponse. Les plus nettes sont en haut ; vous pouvez vous arrêter quand vous voulez.</p>
<p class='small'>Proposé : trois racines communes ou plus qui font les trois quarts du texte le plus long, ou quatre qui en font 60 %, ou deux racines rares. En versets, seulement ceux que rien ne relie par leurs segments.
Ce que vous avez déjà jugé ailleurs n'est pas repris. En dessous de ces seuils, il reste des ressemblances plus lâches, non proposées.</p>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span>.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
{''.join(blocs)}
{SCRIPT_JUGER % (REPONSES, "questions jugées")}"""
    return page("La dernière recherche", corps)


def calculer() -> dict:
    from . import epars_problemes as EP
    from . import inventaire as IN
    from . import pairs as P
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    inv, cx = IN.lire(), EP.Contexte.lire()
    inv["base"] = [P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])]
    lus, o = deja_jugees(), {}
    for d in ("souple", "aya"):
        L = list(D.textes(inv, d, cx).values())
        ms, rep = chercher(L, MQ.lire_paires(d, L), lus, params["porte"]["frequent"])
        if d == "aya":
            S = o["souple"]
            liees = VT.couples_de_versets(VT._table("description_souple"), TR.lire())
            liees |= {frozenset((x, y)) for m in S["ms"] for x in S["L"][m.a].refs for y in S["L"][m.b].refs}
            ms = MQ.couverts(L, ms, liees)
        o[d] = {"L": L, "ms": ms, "q": questions(L, ms, rep)}
    return o


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    o = calculer()
    res = {d: {"fortes": len(x["q"][0]), "paires_fortes": sum(len(v) for _, v in x["q"][0]), "faibles": len(x["q"][1]),
               "paires_faibles": sum(len(v) for _, v in x["q"][1])} for d, x in o.items()}
    for d, x in o.items():
        MQ.ecrire_table(x["L"], x["ms"], d, "dernieres")
    (SORTIES / "tables" / "dernieres.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "dernieres.html").write_text(page_dernieres(o), encoding="utf-8")
    print(res)


if __name__ == "__main__":
    main()

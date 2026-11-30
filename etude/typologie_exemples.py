"""La typologie en exemples (JOURNAL M-33, M-55) : une page pour discuter la liste des types avec l'auteur.

Lit `tables/typologie_souple.csv` ; pour chaque type, 3 paires tirées au hasard (graine fixée), les mots qui changent mis
en évidence. Propose aussi « l'ouverture change » (pendant de A2) parmi les paires A1. Présentation seulement.
(python -m etude.typologie_exemples)
"""

from __future__ import annotations

import collections
import csv
import difflib
import random

from . import typologie as TY
from .chemins import SORTIES
from .pages import E, barres, page

GRAINE = 20261201
N_EX = 3
DEFINITIONS = {
    "A1": "au moins la moitié des mots identiques ; une seule zone change, ailleurs qu'à la fin : un mot ou un bloc remplacé",
    "A2": "au moins la moitié des mots identiques ; une seule zone change, et elle touche la fin des deux textes",
    "A3": "au moins la moitié des mots identiques ; un ou des mots ajoutés ou retirés, rien de remplacé",
    "A4": "au moins la moitié des mots identiques ; deux zones de changement ou plus",
    "A5": "au moins la moitié des mots identiques ; un mot change de place",
    "B": "moins de la moitié des mots identiques, mais un bloc identique d'au moins 3 mots à la suite",
    "C": "moins de la moitié des mots identiques ; un même cadre « x … y » ancré, rempli autrement",
    "D": "moins de la moitié des mots identiques ; rien de plus : quelques mots communs",
}


def _lire() -> list[dict]:
    with open(SORTIES / "tables" / "typologie_souple.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ouverture_change(x: dict) -> bool:
    a, b = x["texte_a"].split(), x["texte_b"].split()
    return x["type"] == "A1" and bool(a) and bool(b) and a[0] != b[0]


def marquer(a: list[str], b: list[str]) -> tuple[str, str]:
    """Les deux textes, les mots hors des blocs communs mis en évidence."""
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    ga, gb = set(), set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            ga.update(range(i1, i2))
            gb.update(range(j1, j2))
    f = lambda ws, g: " ".join(f"<mark>{E(w)}</mark>" if i in g else E(w) for i, w in enumerate(ws))  # noqa: E731
    return f(a, ga), f(b, gb)


def exemple(x: dict) -> str:
    ta, tb = marquer(x["texte_a"].split(), x["texte_b"].split())
    cadre = f"<div class='small'>cadre : <bdi class='ar'>{E(x['cadre'])}</bdi></div>" if x.get("cadre") else ""
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div>"
            f"<div class='small'>nature : {E(x['nature'] or '—')}</div>{cadre}</div>")


def tirer(xs: list[dict], n: int, rng: random.Random) -> list[dict]:
    xs = sorted(xs, key=lambda x: (x["texte_a"], x["texte_b"]))
    return rng.sample(xs, min(n, len(xs)))


def page_exemples(rows: list[dict]) -> str:
    rng = random.Random(GRAINE)
    par = collections.defaultdict(list)
    for x in rows:
        par[x["type"]].append(x)
    ouv = [x for x in par["A1"] if ouverture_change(x)]
    g1 = barres(list(TY.TYPES), [("paires", [len(par[t]) for t in TY.TYPES], "var(--s1)")],
                "Paires par type (segments souples)")
    sections = []
    for t in TY.TYPES:
        nat = collections.Counter(n for x in par[t] for n in (x["nature"] or "—").split(" | "))
        nats = " · ".join(f"{E(k)} {v:,}" for k, v in nat.most_common(6))
        exs = "".join(exemple(x) for x in tirer(par[t], N_EX, rng))
        sections.append(f"<section class='type'><h2>{E(TY.NOMS_TYPES[t])} <span class='small'>— {len(par[t]):,} paires</span></h2>"
                        f"<p>{E(DEFINITIONS[t])}.</p><p class='small'>Natures des changements : {nats}</p>{exs}</section>")
    prop = "".join(exemple(x) for x in tirer(ouv, N_EX, rng))
    corps = f"""
<style>.type{{border-top:1px solid var(--line);margin-top:14px}}.ex{{border-left:3px solid var(--s1);padding:4px 10px;margin:10px 0}}
.ex .t{{font-size:20px;line-height:1.9}}mark{{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}}
.prop{{border:1.5px dashed var(--s3);border-radius:8px;padding:2px 14px 8px;margin-top:16px}}</style>
<h1>La typologie en exemples</h1>
<p>M-33, M-55 : la liste des types, telle que le code l'emploie depuis M-35, pour la discuter. Pour chaque type : sa
définition, son nombre de paires, les natures de ses changements, et {N_EX} paires tirées au hasard (graine {GRAINE}).
Les mots qui changent sont surlignés ; les références ouvrent le verset. Deux axes : la <b>structure</b> (le type) et la
<b>nature</b> de chaque changement (même racine, lettre ou pronom, autre racine, ajout ou retrait, déplacement,
plusieurs mots). Les validations à l'aveugle ont déjà jugé A3, A4, A5 (M-50) et la séparation de B et D (M-48 bis).</p>
{g1}
{''.join(sections)}
<section class='prop'><h2>Proposition : « l'ouverture change » <span class='small'>— {len(ouv):,} paires</span></h2>
<p>Votre remarque : A2 dit « la clôture change » ; il y a aussi les débuts qui changent. Aujourd'hui, une paire dont la
seule zone de changement touche le <b>début</b> des deux textes est rangée en A1 (« ailleurs qu'à la fin »). Parmi les
{len(par['A1']):,} paires A1, <b>{len(ouv):,}</b> ont un premier mot différent dans les deux textes. Elles pourraient former
un type à part, le pendant de A2 (par exemple « A2 bis, l'ouverture change »), ou bien A2 pourrait devenir « un bord
change » (début ou fin). Rien n'est changé dans le classement tant que vous n'avez pas décidé. {N_EX} exemples :</p>
{prop}</section>
<h2>À discuter</h2>
<ul><li>Les noms et les frontières des types vous conviennent-ils ? Faut-il en fusionner ou en séparer ?</li>
<li>L'ouverture : type à part, ou A2 élargi à « un bord change » ?</li>
<li>C (construction partagée) et D (partage faible) : la frontière par le cadre ancré vous paraît-elle juste ?</li></ul>"""
    return page("La typologie en exemples", corps)


def ecrire(sorties=SORTIES) -> dict:
    rows = _lire()
    (sorties / "typologie_exemples.html").write_text(page_exemples(rows), encoding="utf-8")
    return {"paires": len(rows), "ouverture_change": sum(ouverture_change(x) for x in rows),
            "types": dict(collections.Counter(x["type"] for x in rows))}


def main() -> None:
    import json
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(ecrire(), ensure_ascii=False))
    from . import pages
    pages.refaire_nav(SORTIES)


if __name__ == "__main__":
    main()

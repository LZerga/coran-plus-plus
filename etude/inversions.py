"""M-145 (1) : l'inversion est une propriété de la paire, pas une famille (décision de l'auteur). Cette page réunit les paires de segments où deux
voisins échangent leur place (M-96 (2), la marque `+x` de la description), rangées par échange.

Un échange : les deux unités (un mot, ou une suite de mots identiques), sans tenir compte de leur ordre ; un mot à racine est écrit par sa racine,
un autre tel quel. Une paire qui a deux échanges est sous chacun. Rien n'est ajouté au registre ni retiré.

`python -m etude.inversions` : `tables/inversions.csv`, page `inversions.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import couleurs as CL
from . import formes as FM
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar

SIGNE = " ⇄ "
CSS = """<style>.pr{display:grid;grid-template-columns:1fr 1fr;gap:2px 22px;border-bottom:1px solid var(--line);padding:6px 0}.pr:last-child{border-bottom:0}
.pr .ar{font-size:20px}.pr .small{grid-column:1/-1}@media (max-width:700px){.pr{grid-template-columns:1fr}}</style>"""


@dataclass
class Echange:
    cle: tuple                                          # les deux unités, par racine ou par base
    racines: bool                                       # un mot à racine de chaque côté
    noms: collections.Counter = field(default_factory=collections.Counter)
    paires: list = field(default_factory=list)          # les lignes de la description

    @property
    def nom(self) -> str:
        return self.noms.most_common(1)[0][0]


def unites(A: list[P.El], B: list[P.El], ca: list[str], alignement: str = P.LECTURE) -> list[tuple]:
    """Les échanges d'une paire dont la marque est restée dans la description : la règle des حروف (M-108) en efface."""
    res = P.compare(A, B, choix=alignement)
    blocs = FM._blocs(res)
    sorte = {i + t: "b" if n >= 2 else "w" if A[i + t].form == CL.WAW else "s" for i, _, n in blocs for t in range(n)}
    couples = sorted((i, j, c) for i, (j, c) in res.matches.items())
    marque = lambda w: any("x" in CL.analyser(ca[i])[4] for i in w[0] if ca[i] not in "h.")  # noqa: E731
    out = []
    for u, v in CL.unites_echangees(A, B, blocs, couples, sorte):
        n = min(len(u[0]), len(v[0]))
        if any(marque(w) for w in (u, v) if len(w[0]) == n):
            out.append((u, v))
    return out


def ecrire_unite(A: list[P.El], places: list[int], cle: bool) -> str:
    return " ".join(f"[{A[i].root}]" if A[i].root else A[i].base if cle else A[i].form for i in places)


def ranger(rows: list[dict], textes: dict[str, list[P.El]], alignement: str = P.LECTURE) -> list[Echange]:
    """Les échanges, celui qui a le plus de paires d'abord."""
    g: dict[tuple, Echange] = {}
    for x in rows:
        A, B = textes[x["texte_a"]], textes[x["texte_b"]]
        for u, v in unites(A, B, CL.lire(x["couleurs"])[0], alignement):
            c = sorted(((ecrire_unite(A, w[0], True), ecrire_unite(A, w[0], False)) for w in (u, v)), key=lambda z: (len(z[0].split()), z[0]))
            cle = tuple(z[0] for z in c)
            e = g.setdefault(cle, Echange(cle, all("[" in z for z in cle)))
            e.noms[SIGNE.join(z[1] for z in c)] += 1
            if x not in e.paires:
                e.paires.append(x)
    return sorted(g.values(), key=lambda e: (-len(e.paires), e.cle))


def fiche(e: Echange, dehors: set[str]) -> str:
    prs = []
    for x in e.paires:
        ca, cb = CL.lire(x["couleurs"])
        ra, rb = (" ".join(x[k].split()[:6]) + (" …" if len(x[k].split()) > 6 else "") for k in ("refs_a", "refs_b"))
        prs.append(f"<div class='pr'><div class='ar'>{CL.html(x['texte_a'].split(), ca)}</div><div class='ar'>{CL.html(x['texte_b'].split(), cb)}</div>"
                   f"<div class='small'>{ra} / {rb} · {x['id']}{' · sortie du registre' if x['id'] in dehors else ''}</div></div>")
    n = len(e.paires)
    return (f"<details class='fiche' data-t='{E(e.nom)}'><summary>{_ar(e.nom, 20)} <span class='small'>— {nb(n)} paire{'s' if n > 1 else ''}</span></summary>"
            f"<div class='corps'>{''.join(prs)}</div></details>")


def page_inversions(ech: list[Echange], n: int, dehors: set[str]) -> str:
    parts = (("racines", "1. Un mot à racine de chaque côté", "Deux mots, ou deux suites, échangent leur place.", [e for e in ech if e.racines]),
             ("petits", "2. D'un côté, seulement des <bdi>حروف</bdi>, des pronoms ou des mots sans racine", "Un mot plein passe de l'autre côté d'un petit mot.", [e for e in ech if not e.racines]))
    lig = "".join(f"<tr><td><a href='#{i}'>{t[3:]}</a></td><td class='n'>{nb(len(v))}</td><td class='n'>{nb(sum(len(e.paires) > 1 for e in v))}</td>"
                  f"<td class='n'>{nb(len({x['id'] for e in v for x in e.paires}))}</td></tr>" for i, t, _, v in parts)
    blocs = "".join(f"<h2 id='{i}'>{t}</h2><p>{p}</p>{''.join(fiche(e, dehors) for e in v)}" for i, t, p, v in parts)
    corps = f"""{STYLE}{CSS}
<h1>Les inversions</h1>
<p>Les {nb(n)} paires de segments où <b>deux voisins échangent leur place</b> : l'un avant l'autre ici, après là, sans rien entre eux qu'une <bdi>واو</bdi> (M-96).
Elles sont rangées par échange ; un mot à racine est écrit par sa racine.</p>
<p>L'inversion est une <b>propriété</b> de la paire, pas une famille (votre décision, M-145) : chaque paire garde sa place dans <a href='registre_souple.html'>le registre</a>. Cette page les réunit seulement, pour les lire ensemble.</p>
<div class='wrap'><table><tr><th></th><th class='n'>échanges</th><th class='n'>dans plusieurs paires</th><th class='n'>paires</th></tr>{lig}</table></div>
<p class='small'>Une paire qui a plusieurs échanges est sous chacun d'eux. Dans les textes, le signe ⇄ marque la plus courte des deux parties échangées, ou les deux si elles ont la même longueur.
Les mots <b>éloignés</b> qui sont dans l'ordre contraire ne sont pas ici : voir <a href='inverses_juger.html'>Ordre inverse</a>. Table : <code>tables/inversions.csv</code>.</p>
{CL.LEGENDE}
<p><input id='q' placeholder='chercher un mot ou une racine' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
{CHERCHER}"""
    return page("Les inversions", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import description as DE
    from . import recensement as R
    from . import tri_epars as TR
    sys.stdout.reconfigure(encoding="utf-8")
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    r = R.recenser(C.load(), "souple", params)
    textes = {" ".join(t.forms): t.seg.els for t in r.textes}
    rows = [x for x in DE.lire_paires("souple", avec_structures=False) if "+x" in x["couleurs"]]
    dehors = {k for k, v in TR.lire().items() if v not in TR.RESTENT}
    ech = ranger(rows, textes, DE.alignement(params))
    vues = {x["id"] for e in ech for x in e.paires}
    if vues != {x["id"] for x in rows}:
        raise ValueError(f"inversions : {len(rows) - len(vues)} paires marquées sans échange retrouvé")
    with open(SORTIES / "tables" / "inversions.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["echange", "racine_des_deux_cotes", "paires", "id", "refs_a", "refs_b", "au_registre"])
        for e in ech:
            for x in e.paires:
                w.writerow([e.nom, e.racines, len(e.paires), x["id"], x["refs_a"], x["refs_b"], x["id"] not in dehors])
    (SORTIES / "inversions.html").write_text(page_inversions(ech, len(rows), dehors), encoding="utf-8")
    print(json.dumps({"paires": len(rows), "sorties": len(dehors & vues), "echanges": len(ech), "plusieurs": sum(len(e.paires) > 1 for e in ech)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""M-111 : les familles avant et après les حروف (réponse C, décision de l'auteur).

A : les familles de l'ancienne porte (paires « sans حروف » écartées) ; C : les familles construites par les seules paires
qui passent la porte relue sans les حروف non ancrés (`porte.familles_huruf: relue`). Lit `fiches_<d>.csv` ; refait les
groupes (`groupes.etage2`) pour A et pour C. `python -m etude.familles_huruf` : `tables/familles_huruf.json`, page
`familles_huruf.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import groupes as G
from . import portes as PO
from .chemins import ETUDE_DIR, SORTIES
from .description import fiches_de_la_table
from .pages import E, barres, nb, page

N_LISTE = 8


def groupes(r, fiches, params: dict, mode) -> list[list[int]]:
    p = {**params, "porte": {**params["porte"], "familles_huruf": mode}}
    v = PO.vue_familles(fiches, p)
    return G.etage2(r, params, aretes=[(f.a, f.b) for f in v]).groupes, len(v)


def comparer(gA: list[list[int]], gC: list[list[int]]) -> tuple[list, list]:
    """Les familles de A qui se séparent dans C, et les familles de C qui en rejoignent plusieurs de A."""
    ouA = {k: n for n, g in enumerate(gA) for k in g}
    ouC = {k: n for n, g in enumerate(gC) for k in g}
    separees, jointes = [], []
    for n, g in enumerate(gA):
        parts = collections.defaultdict(list)
        for k in g:
            parts[ouC.get(k, -1)].append(k)
        if len(parts) > 1:
            separees.append((n, sorted(parts.values(), key=len, reverse=True)))
    for n, g in enumerate(gC):
        parts = collections.defaultdict(list)
        for k in g:
            parts[ouA.get(k, -1)].append(k)
        if len(parts) > 1:
            jointes.append((n, sorted(parts.values(), key=len, reverse=True)))
    separees.sort(key=lambda t: -sum(map(len, t[1])))
    jointes.sort(key=lambda t: -sum(map(len, t[1])))
    return separees, jointes


def mesurer(d: str, r, params: dict) -> dict:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"fiches_{d}.csv", encoding="utf-8-sig", newline="") as f:
        fiches = fiches_de_la_table(r, list(csv.DictReader(f)))
    gA, nA = groupes(r, fiches, params, False)
    gC, nC = groupes(r, fiches, params, "relue")
    sep, jo = comparer(gA, gC)
    txt = lambda k: {"texte": " ".join(r.textes[k].forms), "refs": " ".join(r.textes[k].refs[:3])}  # noqa: E731

    def montrer(lst):
        return [{"taille": sum(map(len, parts)), "parts": [{"n": len(p), "textes": [txt(k) for k in p[:3]]}
                                                          for p in parts[:6]], "n_parts": len(parts)}
                for _, parts in lst[:N_LISTE]]

    def chiffres(g, n):
        return {"paires": n, "groupes": len(g), "plus_grand": max(map(len, g)), "textes": sum(map(len, g)),
                "tailles": dict(collections.Counter(min(len(x), 50) // 10 * 10 if len(x) >= 10 else len(x) for x in g))}
    return {"A": chiffres(gA, nA), "C": chiffres(gC, nC), "separees": len(sep), "jointes": len(jo),
            "liste_separees": montrer(sep), "liste_jointes": montrer(jo)}


def _bloc(x: dict) -> str:
    parts = "".join(f"<div class='part'><b>{nb(p['n'])} textes</b> : " + " · ".join(
        f"<span class='ar-i'>{E(t['texte'][:90])}</span> <span class='small'>({E(t['refs'])})</span>" for t in p["textes"])
        + (" …" if p["n"] > 3 else "") + "</div>" for p in x["parts"])
    plus = f"<p class='small'>… et {nb(x['n_parts'] - 6)} autres morceaux.</p>" if x["n_parts"] > 6 else ""
    return (f"<details class='fiche'><summary>{nb(x['taille'])} textes, en {nb(x['n_parts'])} morceaux</summary>"
            f"{parts}{plus}</details>")


def page_familles(m: dict) -> str:
    s, v = m["souple"], m["aya"]
    t = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(s['A'][k])}</td><td class='n'>{nb(s['C'][k])}</td>"
                f"<td class='n'>{nb(v['A'][k])}</td><td class='n'>{nb(v['C'][k])}</td></tr>"
                for n, k in (("paires qui construisent les familles", "paires"), ("familles (groupes)", "groupes"),
                             ("textes rangés dans une famille", "textes"), ("la plus grande famille (textes)", "plus_grand")))
    g = barres(["familles", "plus grande", "textes rangés / 10"],
               [("A : avant", [s["A"]["groupes"], s["A"]["plus_grand"], s["A"]["textes"] // 10], "var(--grey)"),
                ("C : sans حروف", [s["C"]["groupes"], s["C"]["plus_grand"], s["C"]["textes"] // 10], "var(--s1)")],
               "Segments souples : les familles avant (A) et après (C)")
    corps = f"""
<style>.fiche{{margin:6px 0}}.part{{margin:4px 0 4px 14px;line-height:1.9}}</style>
<h1>Familles : avant et après les حروف</h1>
<p>Votre décision M-111 (réponse C) : une famille est faite des paires qui se ressemblent <b>par leurs mots</b>, c'est-à-dire
qui passent la porte relue sans les حروف non ancrés. Les paires qui n'entrent que grâce aux حروف (<span class='ar-i'>و لَا</span>,
<span class='ar-i'>و مَا</span> partagés) restent dans le matériau, comme ponts ; les paires nouvelles « sans حروف » construisent.
A : les familles d'avant ; C : celles d'aujourd'hui.</p>
<div class='wrap'><table><tr><th></th><th class='n'>segments A</th><th class='n'>segments C</th><th class='n'>versets A</th>
<th class='n'>versets C</th></tr>{t}</table></div>
{g}
<h2>Les familles d'avant qui se séparent</h2>
<p>Segments : {nb(s['separees'])} familles d'avant se répartissent sur plusieurs familles d'aujourd'hui (ou en partie hors
des familles : morceau de textes non rangés). Les plus grandes :</p>
{''.join(_bloc(x) for x in s['liste_separees'])}
<h2>Les familles d'aujourd'hui qui en rejoignent plusieurs</h2>
<p>Segments : {nb(s['jointes'])} familles d'aujourd'hui réunissent des textes de plusieurs familles d'avant (ou de textes
qui n'étaient dans aucune). Les plus grandes :</p>
{''.join(_bloc(x) for x in s['liste_jointes'])}
<p class='small'>Versets : {nb(v['separees'])} familles se séparent, {nb(v['jointes'])} en rejoignent plusieurs. Table :
<code>tables/familles_huruf.json</code>.</p>"""
    return page("Familles : avant et après les حروف", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    m = {}
    for d in params["decoupages"]:
        m[d] = mesurer(d, R.recenser(units, d, params), params)
        print(d, m[d]["A"], m[d]["C"], m[d]["separees"], m[d]["jointes"], round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "familles_huruf.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "familles_huruf.html").write_text(page_familles(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()

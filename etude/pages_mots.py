"""Page de la typologie des mots, par lettres (JOURNAL M-37)."""

from __future__ import annotations

from . import mots as MO
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def page_mots(r: Recensement, rs: list[MO.Remplacement]) -> str:
    s = MO.resume(rs)
    g1 = barres([c.replace(", ", ", ") for c in MO.CATEGORIES], [("remplacements", [s["categories"][c] for c in MO.CATEGORIES], "var(--s1)")],
                "Les mots remplacés, par catégorie", hauteur=220)
    sans = [x for x in rs if x.categorie != "autre racine"]
    g2 = barres(list(MO.PLACES), [("remplacements (hors autre racine)", [sum(x.place == p for x in sans) for p in MO.PLACES], "var(--s3)")],
                "Où le mot change (hors « autre racine »)")
    tete_m = "<tr><th>type de paire</th>" + "".join(f"<th>{E(c)}</th>" for c in MO.CATEGORIES) + "</tr>"
    vmax = max(max(v.values()) for v in s["matrice"].values()) or 1
    mat = "".join(f"<tr><th>{E(t)}</th>" + "".join(
        f"<td class='n' style='background:color-mix(in srgb, var(--s1) {int(60 * v / vmax)}%, transparent)'>{v:,}</td>"
        for v in s["matrice"][t].values()) + "</tr>" for t in s["matrice"])
    lignes = ""
    for (cat, place, ch), n, ex in MO.frequents(rs):
        exemples = " ; ".join(f"{x.mot_a} / {x.mot_b} ({r.textes[x.a].refs[0]} / {r.textes[x.b].refs[0]})" for x in ex[:3])
        lignes += (f"<tr><td class='n'>{n}</td><td class='small'>{E(cat)}</td><td class='small'>{E(place)}</td>"
                   f"<td class='ar' style='font-size:18px'>{E(ch)}</td><td class='ar' style='font-size:15px'>{E(exemples)}</td></tr>")
    corps = f"""
<h1>La typologie des mots — {NOMS[r.decoupage]}</h1>
<p>M-37. Dans les paires des types A1 à A6 et C, chaque mot remplacé par un mot est décrit avec les seules notions du
document : sa forme, sa racine, ses lettres, son pronom. La <b>catégorie</b> dit ce qui relie les deux mots (même base
avec un pronom ou une lettre en plus, même racine sous une autre forme, autre racine, deux mots sans racine, deux noms,
mélange) ; les <b>lettres</b> disent ce qui change une fois ôtés le début et la fin communs, et la <b>place</b> où cela
change. « Sans racine » et « nom » viennent de l'annotation. Description seulement.</p>
<p><b>{s['remplacements']:,}</b> remplacements.</p>
{g1}{g2}
<h2>Catégorie × type de paire</h2><div class='wrap'><table>{tete_m}{mat}</table></div>
<h2>Les changements de lettres les plus fréquents (hors « autre racine »)</h2>
<div class='wrap'><table><tr><th>fois</th><th>catégorie</th><th>place</th><th>lettres</th><th>exemples (références)</th></tr>{lignes}</table></div>
<p class='small'>Tous les remplacements sont dans <code>tables/mots_{r.decoupage}.csv</code>.</p>"""
    return page(f"Mots — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['remplacements']:,}</td>" +
                   "".join(f"<td class='n'>{x['categories'][c]:,}</td>" for c in MO.CATEGORIES) +
                   f"<td><a href='mots_{d}.html'>mots</a></td></tr>" for d, x in res.items())
    return f"""
<h2>La typologie des mots (M-37)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>remplacements</th>{''.join(f'<th>{E(c)}</th>' for c in MO.CATEGORIES)}<th></th></tr>{rows}</table></div>"""

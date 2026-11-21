"""Page des أجزاء et des cadres « جزء … جزء » (JOURNAL M-34)."""

from __future__ import annotations

from . import ajza as AJ
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def _ligne(c: AJ.CadreXY, r: Recensement, F) -> str:
    rem = c.remplissages(F)
    detail = " | ".join(f"{k} ({v})" for k, v in rem.most_common(8))
    refs = ", ".join(r.textes[k].refs[0] for k in sorted(c.occ)[:6])
    return (f"<tr><td class='ar' style='font-size:17px'>{E(' '.join(c.x))} <span class='small'>…</span> {E(' '.join(c.y))}</td>"
            f"<td class='n'>{len(c.occ)}</td><td class='n'>{c.trou_median(F)}</td><td class='n'>{100 * c.part_vide(F):.0f} %</td>"
            f"<td class='ar' style='font-size:15px'>{E(detail)}</td><td class='refs'>{E(refs)}</td></tr>")


def page_ajza(r: Recensement, aj: dict, cadres: list[AJ.CadreXY]) -> str:
    F = [t.forms for t in r.textes]
    s = AJ.resume(aj, cadres, F)
    lg = s["ajza_par_longueur"]
    g1 = barres(["1", "2", "3", "4", "5", "6 +"], [("أجزاء fermés", [lg.get(k, 0) for k in range(1, 7)], "var(--s1)")],
                "أجزاء fermés selon leur nombre de mots")
    tm = s["trou_median"]
    g2 = barres(["0 (collés)", "1", "2", "3", "4", "5", "6 +"], [("cadres", [tm.get(k, 0) for k in range(0, 7)], "var(--s2)")],
                "Cadres « x … y » : taille habituelle (médiane) du trou")
    deux = sorted((g for g in aj if len(g) == 2), key=lambda g: -len(aj[g]))
    racine = deux[0] if deux else ()
    branches = sorted((g for g in aj if len(g) > 2 and g[:2] == racine), key=lambda g: (-len(aj[g]), g))[:12]
    deg = "".join(f"<li><bdi class='ar' style='font-size:17px'>{E(' '.join(g))}</bdi> — {len(aj[g])} textes</li>"
                  for g in branches)
    tete = ("<tr><th>cadre</th><th>textes</th><th>trou médian</th><th>trous vides</th>"
            "<th>remplissages (textes)</th><th>réf.</th></tr>")
    rempli = [c for c in cadres if not c.frequents and 1 <= c.trou_median(F) <= 3]
    frequents = [c for c in cadres if c.frequents and 1 <= c.trou_median(F) <= 3]
    corps = f"""
<h1>Les أجزاء et les cadres « جزء … جزء » — {NOMS[r.decoupage]}</h1>
<p>M-34. Un <b>جزء</b> est une suite de mots présente dans au moins deux textes ; il est gardé s'il n'est pas toujours
prolongé de la même façon (le dégradé : un جزء court n'est gardé que s'il apparaît aussi sans son prolongement). Un
<b>cadre « x … y »</b> : un جزء x, puis plus loin un جزء y, dans au moins deux textes, avec au moins deux remplissages
différents dans le trou ; le trou est libre. Un mot seul est le plus petit جزء. La marque « mots fréquents » (x et y
faits seulement de mots surveillés) n'écarte rien. Description seulement : aucun test.</p>
<p><b>{s['ajza']:,}</b> أجزاء fermés ; <b>{s['cadres']:,}</b> cadres, dont {s['cadres_mots_frequents']:,} marqués « mots fréquents » et
{s['cadres_x_y_d_un_mot']:,} où x et y sont d'un seul mot. Le trou libre : dans {s['trou_vide_majoritaire']:,} cadres, x et y sont
collés dans plus de la moitié des textes (un جزء continu, avec quelques occurrences éloignées) ; ce sont les cadres dont
le trou porte d'habitude un à trois mots qui ressemblent le plus à une construction.</p>
{g1}{g2}
<h2>Un dégradé : <bdi class='ar'>{E(' '.join(racine))}</bdi> ({len(aj.get(racine, ()))} textes) et ses prolongements</h2>
<ul>{deg}</ul>
<h2>Cadres dont le trou porte d'habitude 1 à 3 mots (les 300 plus répandus)</h2>
<div class='wrap'><table>{tete}{''.join(_ligne(c, r, F) for c in rempli[:300])}</table></div>
<h2>Les mêmes, marqués « mots fréquents » (les 100 plus répandus)</h2>
<div class='wrap'><table>{tete}{''.join(_ligne(c, r, F) for c in frequents[:100])}</table></div>
<p class='small'>Tous les أجزاء et tous les cadres sont dans <code>tables/ajza_{r.decoupage}.csv</code> et
<code>tables/cadres_xy_{r.decoupage}.csv</code>.</p>"""
    return page(f"أجزاء — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['ajza']:,}</td><td class='n'>{x['cadres']:,}</td>"
                   f"<td class='n'>{x['cadres_mots_frequents']:,}</td><td><a href='ajza_{d}.html'>أجزاء et cadres</a></td></tr>"
                   for d, x in res.items())
    return f"""
<h2>Les أجزاء et les cadres « جزء … جزء » (M-34)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>أجزاء fermés</th><th>cadres x … y</th><th>dont mots fréquents</th>
<th></th></tr>{rows}</table></div>"""

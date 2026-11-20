"""Page du lot 5 : le catalogue (JOURNAL M-28)."""

from __future__ import annotations

from . import catalogue as CT
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def _refs(refs: list[str], n: int = 10) -> str:
    return E(", ".join(refs[:n]) + (f" … (+{len(refs) - n})" if len(refs) > n else ""))


def _fiche(f: CT.Fiche) -> str:
    pdc = "".join(
        f"<li><b>{E(c.nom)}</b> — liberté {c.liberte:.2f} bit ; <bdi class='ar'>"
        f"{E(' | '.join(f'{k} ({v})' for k, v in list(c.remplissages.items())[:6]))}</bdi>{' …' if len(c.remplissages) > 6 else ''}</li>"
        for c in f.points_de_choix)
    liens = ""
    for g in f.liens:
        a, b = g.combinaison
        marques = (" <span class='tag'>par construction</span>" if g.construction else "") + \
                  (" <span class='tag'>la grammaire décide</span>" if g.grammaire else "")
        sourate = " ; tient aussi dans la sourate" if g.p_a_sourate is not None and g.p_a_sourate <= 0.05 else ""
        liens += (f"<li>quand <b>{E(g.x)}</b> porte <bdi class='ar'>{E(a)}</bdi>, <b>{E(g.y)}</b> porte "
                  f"<bdi class='ar'>{E(b)}</bdi> — {E(CT._statut(g))}{sourate}{marques}<br>"
                  f"<span class='small'>{len(g.suivent)} lignes : {_refs(g.suivent)} ; exceptions {len(g.exceptions)} : "
                  f"{_refs(g.exceptions)} ; coins manquants : {E(g.statut_raref)}</span></li>")
    inv = (f"<p class='small'>Invariants : {', '.join(E(c.nom) + ' = ' + E(next(iter(c.remplissages))) for c in f.invariants)}</p>"
           if f.invariants else "")
    return (f"<details><summary><bdi class='ar' style='font-size:18px'>{E(f.cadre)}</bdi> "
            f"<span class='small'>lot {f.lot} · {f.lignes} lignes · {f.confirmes} confirmé(s), {len(f.liens)} lien(s) fort(s)</span>"
            f"</summary><p class='small'>Points de choix :</p><ul>{pdc}</ul><p class='small'>Liens :</p><ul>{liens}</ul>{inv}</details>")


def page_catalogue(r: Recensement, cat: CT.Catalogue) -> str:
    s = CT.resume(cat)
    g1 = barres(["liés", "indépendants", "on ne sait pas"],
                [("couples de cases", [s["changements_lies"], s["changements_independants"], s["changements_inconnus"]], "var(--s1)")],
                "Changements liés ou indépendants (couples de cases d'un même cadre)")
    lots = s["fiches_par_lot"]
    g2 = barres(["lot 3 (cadres longs)", "lot 4 (cadres courts)"],
                [("fiches", [lots.get("3", 0), lots.get("4", 0)], "var(--s3)")], "Fiches du catalogue par lot")
    var = [f for f in cat.fiches if f.source == "variation"]
    av = [f for f in cat.fiches if f.source != "variation"]
    inv = "".join(f"<tr><td class='ar' style='font-size:16px'>{E(c.cadre)}</td><td>{E(lot)}</td><td class='small'>{E(c.nom)}</td>"
                  f"<td class='ar' style='font-size:16px'>{E(next(iter(c.remplissages)))}</td><td class='n'>{c.n_lignes}</td></tr>"
                  for lot, c in sorted(cat.invariants, key=lambda x: -x[1].n_lignes)[:400])
    corps = f"""
<h1>Catalogue — {NOMS[r.decoupage]}</h1>
<p>Lot 5 (M-28). Le catalogue réunit les résultats des lots 3 (cadres longs) et 4 (cadres courts) : une fiche par cadre
qui porte au moins un lien confirmé sur l'autre moitié des sourates ou au-dessus du hasard. Chaque fiche décrit les
points de choix du cadre et les combinaisons de mots qui vont ensemble, avec leurs références et leurs exceptions. Elle
ne dit jamais ce qu'un choix signifie. Les marques « par construction » et « la grammaire décide » restent visibles :
ces liens ne sont pas des choix du texte.</p>
<p><b>{s['fiches']}</b> fiches ({s['fiches_avec_confirme']} avec au moins un lien confirmé) ; {s['liens_forts']} liens forts, dont
{s['liens_marques']} marqués. Changements : {s['changements_lies']} liés, {s['changements_independants']} indépendants (le test
avait au moins {CT.LIGNES_PUISSANCE} lignes dans chaque moitié), {s['changements_inconnus']:,} sans conclusion possible.
{s['invariants']:,} invariants (une case qui porte toujours le même mot sur au moins 4 lignes).</p>
{g1}{g2}
<h2>Fiches</h2>{''.join(_fiche(f) for f in var)}
<h2>Fiches venues de la vue « à vérifier »</h2>{''.join(_fiche(f) for f in av) or "<p class='small'>Aucune.</p>"}
<h2>Invariants (les 400 qui ont le plus de lignes)</h2>
<div class='wrap'><table><tr><th>cadre</th><th>lot</th><th>case</th><th>remplissage unique</th><th>lignes</th></tr>{inv}</table></div>
<p class='small'>Tous les liens des fiches sont dans <code>tables/catalogue_{r.decoupage}.csv</code>.</p>"""
    return page(f"Catalogue — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['fiches']}</td><td class='n'>{x['fiches_avec_confirme']}</td>"
                   f"<td class='n'>{x['changements_lies']}</td><td class='n'>{x['changements_independants']}</td>"
                   f"<td class='n'>{x['invariants']:,}</td><td><a href='catalogue_{d}.html'>catalogue</a></td></tr>"
                   for d, x in res.items())
    return f"""
<h2>Lot 5 : le catalogue (M-28)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>fiches</th><th>avec un lien confirmé</th><th>changements liés</th>
<th>indépendants</th><th>invariants</th><th></th></tr>{rows}</table></div>"""

"""Page du lot 5 : le catalogue (JOURNAL M-28)."""

from __future__ import annotations

from . import catalogue as CT
from .pages import E, NOMS, barres, page
from .pages_regles import coran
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
        marques += " <span class='tag'>au-delà du hasard</span>" if g.marque_hasard else ""
        part = "—" if g.part is None else f"{100 * g.part:.0f} %"
        cadre = "—" if g.part_cadre is None else f"{100 * g.part_cadre:.0f} %"
        liens += (f"<li>quand <b>{E(g.x)}</b> porte <bdi class='ar'>{E(a)}</bdi>, <b>{E(g.y)}</b> porte "
                  f"<bdi class='ar'>{E(b)}</bdi> dans <b>{part}</b> des lignes ({len(g.suivent)} sur {g.quand_x}) ; "
                  f"b dans tout le cadre : {cadre} ; b dans tout le Coran : "
                  f"{coran(g).replace('<br>', ' → ').replace('<b>', '').replace('</b>', '')} ; {g.sourates} sourates{marques}<br>"
                  f"<span class='small'>{_refs(g.suivent)} ; exceptions {len(g.exceptions)} : {_refs(g.exceptions)} ; "
                  f"coins manquants : {g.coins_manquants if g.coins_manquants is not None else '—'}</span></li>")
    inv = (f"<p class='small'>Invariants : {', '.join(E(c.nom) + ' = ' + E(next(iter(c.remplissages))) for c in f.invariants)}</p>"
           if f.invariants else "")
    return (f"<details><summary><bdi class='ar' style='font-size:18px'>{E(f.cadre)}</bdi> "
            f"<span class='small'>lot {f.lot} · {f.lignes} lignes · {len(f.liens)} lien(s) d'au moins 50 %, dont {f.toujours} à 100 %</span>"
            f"</summary><p class='small'>Points de choix :</p><ul>{pdc}</ul><p class='small'>Liens :</p><ul>{liens}</ul>{inv}</details>")


def page_catalogue(r: Recensement, cat: CT.Catalogue, params: dict) -> str:
    s = CT.resume(cat)
    pr = params["regles"]
    g1 = barres(["liens nets (≥ 50 %)", "moins de 50 % (≥ 16 lignes)", "le reste"],
                [("couples de cases", [s["changements_lies"], s["changements_independants"], s["changements_inconnus"]], "var(--s1)")],
                "Couples de cases d'un même cadre (hors clôture et rime)")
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
<p>Lot 5 (M-28), en تكرارات sur le Coran entier (M-40). Le catalogue réunit les lots 3 (cadres longs) et 4 (cadres
courts) : une fiche par cadre qui porte au moins un <b>lien net</b> : quand x porte a, y porte b dans au moins 50 % des
lignes, suivi par au moins {pr['catalogue_suivent_min']} lignes dans au moins {pr['catalogue_sourates_min']} sourates. Chaque fiche
décrit les points de choix du cadre et les combinaisons de mots qui vont ensemble, avec leurs comptes, leurs références
et leurs exceptions. Elle ne dit jamais ce qu'un choix signifie. Les marques « par construction », « la grammaire
décide » et « au-delà du hasard » restent visibles ; aucune ne filtre.</p>
<p><b>{s['fiches']}</b> fiches ({s['fiches_avec_toujours']} avec au moins un lien à 100 %) ; {s['liens_forts']} liens nets,
dont {s['liens_toujours']} à 100 %, {s['liens_marques']} marqués par construction ou par la grammaire, {s['liens_marque_hasard']}
marqués au-delà du hasard. Couples de cases : {s['changements_lies']} liens nets, {s['changements_independants']} de moins de 50 % sur
au moins {CT.LIGNES_PUISSANCE} lignes, {s['changements_inconnus']:,} autres (peu de lignes ou peu de sourates).
{s['invariants']:,} invariants (une case qui porte toujours le même mot sur au moins 4 lignes).</p>
{g1}{g2}
<h2>Fiches</h2>{''.join(_fiche(f) for f in var)}
<h2>Fiches venues de la vue « à vérifier »</h2>{''.join(_fiche(f) for f in av) or "<p class='small'>Aucune.</p>"}
<h2>Invariants (les 400 qui ont le plus de lignes)</h2>
<div class='wrap'><table><tr><th>cadre</th><th>lot</th><th>case</th><th>remplissage unique</th><th>lignes</th></tr>{inv}</table></div>
<p class='small'>Tous les liens des fiches sont dans <code>tables/catalogue_{r.decoupage}.csv</code>.</p>"""
    return page(f"Catalogue — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['fiches']}</td><td class='n'>{x['fiches_avec_toujours']}</td>"
                   f"<td class='n'>{x['changements_lies']}</td><td class='n'>{x['changements_independants']}</td>"
                   f"<td class='n'>{x['invariants']:,}</td><td><a href='catalogue_{d}.html'>catalogue</a></td></tr>"
                   for d, x in res.items())
    return f"""
<h2>Lot 5 : le catalogue (M-28, en تكرارات M-40)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>fiches</th><th>avec un lien à 100 %</th><th>liens nets</th>
<th>moins de 50 % sur 16 lignes ou plus</th><th>invariants</th><th></th></tr>{rows}</table></div>"""

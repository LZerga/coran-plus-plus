"""Page du lot 3, première partie : points de choix, liberté, liens (JOURNAL M-21 à M-23)."""

from __future__ import annotations

import collections

from . import regles as RG
from .pages import E, NOMS, barres, page
from .recensement import Recensement

STATUTS = ("pas assez de cas", "observé", "au-dessus du hasard", "confirmé")
LIMITE = 2500
TAG_GRAMMAIRE = ("<br><span class='tag' title='deux remplissages ne diffèrent que par le cas ou le mode (même base), ou la "
                 "rime vient de la terminaison de l’accusatif : la langue peut imposer l’option'>la grammaire décide</span>")
TAG_CONSTRUCTION = ("<br><span class='tag' title='la case porte le dernier mot du verset : la rime en découle'>"
                    "par construction</span>")


def _refs(refs: list[str], n: int = 8) -> str:
    return E(", ".join(refs[:n]) + (f" … (+{len(refs) - n})" if len(refs) > n else ""))


def _p(v) -> str:
    return "—" if v is None else ("< 0,001" if v <= 0.001 else f"{v:.3f}".replace(".", ","))


def _fiche(g: RG.Regle) -> str:
    a, b = g.combinaison
    return (f"<tr data-s='{STATUTS.index(g.statut)}'><td class='ar' style='font-size:16px'>{E(g.cadre)}</td>"
            f"<td class='small'>quand <b>{E(g.x)}</b> porte <bdi class='ar'>{E(a)}</bdi>, <b>{E(g.y)}</b> porte "
            f"<bdi class='ar'>{E(b)}</bdi></td>"
            f"<td class='small'>{len(g.suivent)} : {_refs(g.suivent)}</td><td class='small'>{len(g.exceptions)} : {_refs(g.exceptions)}</td>"
            f"<td class='small'>A : {g.n_a} lignes, p {_p(g.p_a)}, corrigé {_p(g.q_a)}<br>dans la sourate : {_p(g.p_a_sourate)}"
            f"<br>B : {g.n_b} lignes, p {_p(g.p_b)}<br>coins manquants (A) : {g.coins_manquants if g.coins_manquants is not None else '—'}, "
            f"raréfaction p {_p(g.p_raref_a)} / B {_p(g.p_raref_b)} — {E(g.statut_raref)}</td><td class='small'>{E(g.statut)}"
            f"{TAG_CONSTRUCTION if g.construction else ''}{TAG_GRAMMAIRE if g.grammaire else ''}</td></tr>")


def page_regles(r: Recensement, t: RG.Etage3, params: dict, titre: str = "Règles : points de choix et liens",
                 fichier: str = "regles", avant: str = "") -> str:
    s = RG.resume(t, params)
    st = collections.Counter(g.statut for g in t.regles)
    g1 = barres(list(STATUTS), [("liens", [st[x] for x in STATUTS], "var(--s1)")], "Les liens et leur statut")
    pdc = [c for c in t.cases if c.point_de_choix]
    bins = [(0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 99)]
    g2 = barres(["< 0,5", "0,5–1", "1–1,5", "1,5–2", "≥ 2"],
                [("points de choix", [sum(a <= c.liberte < b for c in pdc) for a, b in bins], "var(--s3)")],
                "Liberté des points de choix (bits)")
    nb = [(0, 4), (4, 8), (8, 16), (16, 32), (32, 10_000)]
    g3 = barres(["< 4", "4–7", "8–15", "16–31", "≥ 32"],
                [("liens", [sum(a <= g.n_a < b for g in t.regles) for a, b in nb], "var(--s2)")],
                "Nombre de lignes dans la moitié A, par lien (la puissance du test)")
    sr = collections.Counter(g.statut_raref for g in t.regles)
    g4 = barres(list(STATUTS), [("coins manquants", [sr[x] for x in STATUTS], "var(--s2)")],
                "Coins manquants : statut des tables (sans la vue « à vérifier »)")
    raref = sorted([g for g in t.regles if g.statut_raref in ("confirmé", "au-dessus du hasard")],
                   key=lambda g: (g.statut_raref != "confirmé", g.q_raref_a, g.cadre))
    forts = sorted([g for g in t.regles if g.statut in ("confirmé", "au-dessus du hasard")],
                   key=lambda g: (g.statut != "confirmé", g.q_a, g.cadre))
    observes = sorted([g for g in t.regles if g.statut == "observé"], key=lambda g: (g.p_a, g.cadre))[:LIMITE]
    tete = ("<tr><th>cadre</th><th>combinaison la plus sur-représentée</th><th>lignes qui la suivent</th>"
            "<th>exceptions</th><th>tests</th><th>statut</th></tr>")
    top_pdc = sorted(pdc, key=lambda c: (-c.n_lignes, c.cadre))[:300]
    rows_pdc = "".join(
        f"<tr><td class='ar' style='font-size:16px'>{E(c.cadre)}</td><td class='small'>{E(c.nom)}</td><td class='n'>{c.n_lignes}</td>"
        f"<td class='n'>{c.liberte:.2f}</td><td class='ar' style='font-size:15px'>"
        f"{E(' | '.join(f'{k} ({v})' for k, v in list(c.remplissages.items())[:8]))}{' …' if len(c.remplissages) > 8 else ''}</td></tr>"
        for c in top_pdc)
    corps = f"""
<h1>{E(titre)} — {NOMS[r.decoupage]}</h1>{avant}
<p>Lot 3, première partie (M-21 à M-23). Pour chaque cadre du lot 2 bis, chaque texte qui le porte compte une fois par
sourate (une <b>ligne</b>). Une <b>case</b> est un endroit du cadre où le texte peut écrire autre chose : le mot avant le
cadre, un écart entre deux formes fixes, le mot après, le dernier mot. Un <b>point de choix</b> est une case où le
texte a écrit au moins deux mots différents ; sa <b>liberté</b> se mesure en bits. Un <b>lien</b> relie deux points de
choix, ou un point de choix et le contexte (clôture du segment, rime du verset). Il est cherché sur la moitié A des
sourates, comparé au hasard (mots échangés entre les lignes du cadre ; second contrôle : échangés seulement dans la
même sourate), corrigé pour tout le catalogue, puis confirmé sur la moitié B.</p>
<p><b>Rien n'est effacé</b> (M-22) : « pas assez de cas » veut dire que le test n'avait pas de quoi conclure, pas que le
lien n'existe pas ; « observé » veut dire que le lien n'est pas distinct du hasard. Une fiche décrit une combinaison
de mots ; elle ne dit jamais ce qu'un choix signifie.</p>
<p>{s['cadres']} cadres, {s['lignes']:,} lignes ; {s['points_de_choix']:,} points de choix (liberté moyenne {s['liberte_moyenne']} bit) ;
{s['remplissages_uniques']:,} remplissages n'apparaissent qu'une fois (cas uniques, gardés comme observations) ;
{s['liens']:,} liens : {st['confirmé']} confirmés, {st['au-dessus du hasard']} au-dessus du hasard sans confirmation,
{st['observé']} observés, {st['pas assez de cas']:,} sans assez de cas. {s['tiennent_dans_la_sourate']} des liens au-dessus du hasard
tiennent aussi quand on n'échange les mots qu'à l'intérieur d'une sourate. Parmi les liens au-dessus du hasard ou confirmés,
{s['par_construction']} sont marqués « par construction » : la case porte le dernier mot du verset, et la rime en découle ; ils
restent affichés, mais ce ne sont pas des choix du texte. Hors construction : {s['forts_hors_construction'].get('confirmé', 0)}
confirmés, {s['forts_hors_construction'].get('au-dessus du hasard', 0)} au-dessus du hasard.</p>
{g1}{g2}{g3}
<p><b>La grammaire décide</b> (M-12, M-25) : un lien est marqué quand sa combinaison touche deux remplissages qui ne
diffèrent que par le cas ou le mode d'un mot de même base (<bdi class='ar'>قَدِير / قَدِيرا</bdi>) : la langue peut
imposer l'option ; ou quand le lien porte sur la rime et que, dans toutes les lignes qui le suivent, la rime vient de la
terminaison de l'accusatif (l'alif du tanwin, M-27). Liens marqués, par statut : {E(str(s['grammaire_decide']))} ; liens au-dessus du hasard ou confirmés
sans la marque : {E(str(s['forts_sans_grammaire']))}.</p>
<h2>Coins manquants (les carrés réunis par cadre, M-24)</h2>
<p>Un coin manquant : deux remplissages, chacun écrit dans le cadre, jamais écrits ensemble. On compare le nombre de
combinaisons écrites à celui des tirages (mots échangés entre les lignes du cadre) : moins de combinaisons que le
hasard veut dire que des coins manquent plus qu'il ne le prévoit. Statuts : {E(str(s['statuts_rarefaction']))}.</p>
{g4}
<div class='wrap'><table>{tete}{''.join(_fiche(g) for g in raref)}</table></div>
<h2>Avec la vue « à vérifier » (M-20, M-24)</h2>
<p>{s['liens_source_a_verifier']:,} liens viennent de cadres de la vue « à vérifier ». Corrigés avec tout le catalogue,
les statuts deviennent : {E(str(s['statuts_avec_a_verifier']))} (sans eux : {E(str(dict(st)))}).</p>
<h2>Liens confirmés et au-dessus du hasard</h2>
<div class='wrap'><table>{tete}{''.join(_fiche(g) for g in forts)}</table></div>
<h2>Liens observés (non distincts du hasard), du plus petit p au plus grand</h2>
<p class='small'>Les {len(observes):,} premiers ; tous les liens, y compris ceux sans assez de cas, sont dans <code>tables/{fichier}_{r.decoupage}.csv</code>.</p>
<div class='wrap'><table>{tete}{''.join(_fiche(g) for g in observes)}</table></div>
<h2>Points de choix (les 300 qui ont le plus de lignes)</h2>
<p class='small'>Tous sont dans <code>tables/cases_{r.decoupage}.csv</code>.</p>
<div class='wrap'><table><tr><th>cadre</th><th>case</th><th>lignes</th><th>liberté (bits)</th><th>remplissages (lignes)</th></tr>{rows_pdc}</table></div>"""
    return page(f"{titre} — {NOMS[r.decoupage]}", corps)


def page_cadres_courts(r: Recensement, t4: RG.Etage4, params: dict) -> str:
    s4 = RG.resume4(t4, params)
    au = [c for c in t4.cadres if t4.statut_cadre[str(c.cadre)] == "au-dessus du hasard"]
    ratio = lambda c: len(c.textes) / max(c.hasard["moyenne"], 0.5)  # noqa: E731
    bins = [(0, 2), (2, 5), (5, 10), (10, 50), (50, 1e9)]
    g = barres(["< 2", "2–5", "5–10", "10–50", "≥ 50"],
               [("cadres courts", [sum(a <= ratio(c) < b for c in t4.cadres) for a, b in bins], "var(--s1)")],
               "Textes qui portent le cadre, divisé par la moyenne du hasard")
    rows = "".join(
        f"<tr><td class='ar' style='font-size:16px'>{E(str(c.cadre))}</td><td class='small'>{E(c.noyaux[0])}</td>"
        f"<td class='n'>{len(c.textes)}</td><td class='n'>{c.hasard['moyenne']:.1f} (max {c.hasard['max']})</td>"
        f"<td class='small'>{E(t4.statut_cadre[str(c.cadre)])}</td></tr>"
        for c in sorted(t4.cadres, key=lambda c: -len(c.textes)))
    avant = f"""
<p>Lot 4 (M-26). Les textes de 3 mots ou moins ne passent par aucune porte ; leurs variations sont étudiées par des
<b>cadres courts</b> : deux formes fixes dans l'ordre (venus des noyaux du lot 2 bis, et des paires de textes courts à une
seule zone), cherchés dans tout le Coran. {s4['cadres_courts']} cadres courts ({E(str(s4['sources']))}) ; leur répétition
comparée au hasard : {E(str(s4['repetition']))}. Rien n'est retiré (M-22) : tous sont analysés comme au lot 3, avec une
correction sur le seul catalogue du lot 4.</p>{g}
<details><summary class='small'>Les {s4['cadres_courts']} cadres courts, leur répétition et le hasard</summary>
<div class='wrap'><table><tr><th>cadre</th><th>source</th><th>textes</th><th>hasard</th><th>répétition</th></tr>{rows}</table></div></details>"""
    return page_regles(r, t4.analyse, params, "Cadres courts : points de choix et liens", "regles_courts", avant)


def section_accueil4(res: dict) -> str:
    rows = "".join(
        f"<tr><td>{NOMS[d]}</td><td class='n'>{x['cadres_courts']}</td><td class='n'>{x['repetition'].get('au-dessus du hasard', 0)}</td>"
        f"<td class='n'>{x['statuts'].get('confirmé', 0)}</td><td class='n'>{x['statuts'].get('au-dessus du hasard', 0)}</td>"
        f"<td><a href='cadres_courts_{d}.html'>cadres courts</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Lot 4 : les cadres courts (M-26)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>cadres courts</th><th>répétés plus que le hasard</th><th>liens confirmés</th>
<th>au-dessus du hasard</th><th></th></tr>{rows}</table></div>"""


def section_accueil(res: dict) -> str:
    rows = "".join(
        f"<tr><td>{NOMS[d]}</td><td class='n'>{x['cadres']}</td><td class='n'>{x['points_de_choix']:,}</td>"
        f"<td class='n'>{x['statuts'].get('confirmé', 0)}</td><td class='n'>{x['statuts'].get('au-dessus du hasard', 0)}</td>"
        f"<td class='n'>{x['statuts'].get('observé', 0)}</td><td class='n'>{x['statuts'].get('pas assez de cas', 0):,}</td>"
        f"<td><a href='regles_{d}.html'>règles</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Lot 3 (première partie) : points de choix et liens (M-23)</h2>
<p>Liens cherchés sur une moitié des sourates, confirmés sur l'autre ; rien n'est effacé (M-22).</p>
<div class='wrap'><table><tr><th>découpage</th><th>cadres</th><th>points de choix</th><th>confirmés</th>
<th>au-dessus du hasard</th><th>observés</th><th>pas assez de cas</th><th></th></tr>{rows}</table></div>"""

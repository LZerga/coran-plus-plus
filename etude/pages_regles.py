"""Pages des lots 3 et 4 : points de choix et liens, en تكرارات sur le Coran entier (JOURNAL M-21 à M-26, M-40)."""

from __future__ import annotations

import collections

from . import regles as RG
from .pages import E, NOMS, barres, page
from .recensement import Recensement

LECTURES = ("pas assez de cas", "parfois", "le plus souvent", "toujours")
# M-44 : les lectures se disent en pourcentages (la part des lignes où y porte b quand x porte a)
PARTS = {"toujours": "100 %", "le plus souvent": "50 à 99 %", "parfois": "moins de 50 %",
         "pas assez de cas": "moins de 4 lignes"}
LIMITE = 2500
TAG_GRAMMAIRE = ("<br><span class='tag' title='deux remplissages ne diffèrent que par le cas ou le mode (même base), ou la "
                 "rime vient de la terminaison de l’accusatif : la langue peut imposer l’option'>la grammaire décide</span>")
TAG_CONSTRUCTION = ("<br><span class='tag' title='la case porte le dernier mot du verset : la rime en découle'>"
                    "par construction</span>")
TAG_HASARD = ("<br><span class='tag' title='la combinaison revient plus souvent que lorsque les mots sont échangés au "
              "hasard entre les lignes du cadre (marque seulement, M-22, M-40)'>au-delà du hasard</span>")


def _refs(refs: list[str], n: int = 8) -> str:
    return E(", ".join(refs[:n]) + (f" … (+{len(refs) - n})" if len(refs) > n else ""))


def _pc(v) -> str:
    return "—" if v is None else "< 1 %" if 0 < v < 0.005 else f"{100 * v:.0f} %"


def coran(g: RG.Regle) -> str:
    """b dans tout le Coran : occurrences, et la part qui est dans ce cadre après a (M-44)."""
    if not g.b_coran:
        return "—"
    return f"{g.suivent_occ} / {g.b_coran:,}<br><b>{_pc(g.part_coran)}</b>"


def _fiche(g: RG.Regle) -> str:
    a, b = g.combinaison
    return (f"<tr><td class='ar' style='font-size:16px'>{E(g.cadre)}</td>"
            f"<td class='small'>quand <b>{E(g.x)}</b> porte <bdi class='ar'>{E(a)}</bdi>, <b>{E(g.y)}</b> porte "
            f"<bdi class='ar'>{E(b)}</bdi></td>"
            f"<td class='n'>{len(g.suivent)} / {g.quand_x}<br><b>{_pc(g.part)}</b></td>"
            f"<td class='n'>{_pc(g.part_cadre)}<br><span class='small'>sur {g.n_a} lignes</span></td>"
            f"<td class='n'>{coran(g)}</td>"
            f"<td class='n'>{g.sourates}</td>"
            f"<td class='small'>{_refs(g.suivent)}</td><td class='small'>{len(g.exceptions)} : {_refs(g.exceptions)}</td>"
            f"<td class='small'>{TAG_HASARD if g.marque_hasard else ''}"
            f"{TAG_CONSTRUCTION if g.construction else ''}{TAG_GRAMMAIRE if g.grammaire else ''}</td></tr>")


TETE = ("<tr><th>cadre</th><th>combinaison</th><th>quand x porte a : y porte b</th><th>b dans tout le cadre</th>"
        "<th>b dans tout le Coran : dont ici</th><th>sourates</th><th>lignes qui suivent</th><th>exceptions</th>"
        "<th>marques</th></tr>")


def page_regles(r: Recensement, t: RG.Etage3, params: dict, titre: str = "Règles : points de choix et liens",
                 fichier: str = "regles", avant: str = "") -> str:
    s = RG.resume(t, params)
    var = [g for g in t.regles if g.source == "variation"]
    st = collections.Counter(g.statut for g in var)
    g1 = barres([PARTS[x] for x in LECTURES], [("liens", [st[x] for x in LECTURES], "var(--s1)"),
                                 ("dont au-delà du hasard", [sum(g.marque_hasard for g in var if g.statut == x) for x in LECTURES], "var(--grey)")],
                "Les liens par part des lignes où y porte b quand x porte a (tout le Coran)")
    pdc = [c for c in t.cases if c.point_de_choix]
    bins = [(0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 99)]
    g2 = barres(["< 0,5", "0,5–1", "1–1,5", "1,5–2", "≥ 2"],
                [("points de choix", [sum(a <= c.liberte < b for c in pdc) for a, b in bins], "var(--s3)")],
                "Liberté des points de choix (bits)")
    lus = [g for g in var if g.statut != "pas assez de cas"]
    nb = [(1, 2), (2, 3), (3, 5), (5, 10), (10, 200)]
    g3 = barres(["1", "2", "3–4", "5–9", "≥ 10"],
                [("liens lus", [sum(a <= g.sourates < b for g in lus) for a, b in nb], "var(--s2)")],
                "Dans combien de sourates la combinaison est suivie")
    pb = [(0, .25), (.25, .5), (.5, .75), (.75, 1), (1, 1.01)]
    g4 = barres(["< 25 %", "25–50 %", "50–75 %", "75–99 %", "100 %"],
                [("liens d'au moins 4 lignes", [sum(a <= g.part < b for g in lus) for a, b in pb], "var(--s1)")],
                "Même mesure, en tranches plus fines")
    lc = [g for g in lus if g.part_coran is not None]
    g5 = barres(["< 5 %", "5–25 %", "25–50 %", "50–99 %", "100 %"],
                [("liens d'au moins 4 lignes", [sum(a <= g.part_coran < b for g in lc) for a, b in
                                                 [(0, .05), (.05, .25), (.25, .5), (.5, 1), (1, 1.01)]], "var(--s3)")],
                "b dans tout le Coran : part de ses occurrences qui sont dans ce cadre après a")
    nets = sorted([g for g in var if g.statut in ("toujours", "le plus souvent")],
                  key=lambda g: (g.statut != "toujours", -len(g.suivent), -g.sourates, g.cadre))
    parfois = sorted([g for g in var if g.statut == "parfois"], key=lambda g: (-len(g.suivent), g.cadre))[:LIMITE]
    av = [g for g in t.regles if g.source != "variation" and g.statut in ("toujours", "le plus souvent")]
    top_pdc = sorted(pdc, key=lambda c: (-c.n_lignes, c.cadre))[:300]
    rows_pdc = "".join(
        f"<tr><td class='ar' style='font-size:16px'>{E(c.cadre)}</td><td class='small'>{E(c.nom)}</td><td class='n'>{c.n_lignes}</td>"
        f"<td class='n'>{c.liberte:.2f}</td><td class='ar' style='font-size:15px'>"
        f"{E(' | '.join(f'{k} ({v})' for k, v in list(c.remplissages.items())[:8]))}{' …' if len(c.remplissages) > 8 else ''}</td></tr>"
        for c in top_pdc)
    corps = f"""
<h1>{E(titre)} — {NOMS[r.decoupage]}</h1>{avant}
<p>Lots 3 et 4, comptés sur le Coran entier (M-40). Chaque texte qui porte un cadre compte une fois par sourate (une
<b>ligne</b>). Une <b>case</b> est un endroit du cadre où le texte peut écrire autre chose : le mot avant le cadre, un
écart entre deux formes fixes, le mot après, le dernier mot. Un <b>point de choix</b> est une case où le texte a écrit au
moins deux mots différents ; sa <b>liberté</b> se mesure en bits. Un <b>lien</b> relie deux points de choix, ou un point
de choix et le contexte (clôture du segment, rime du verset).</p>
<p>Pour chaque lien, la combinaison la plus fréquente par rapport à ce que donnent ses deux cases séparément, puis des
<b>تكرارات</b> : quand x porte a, combien de lignes ont b en y (et la part), combien de lignes ont b dans tout le cadre,
dans combien de sourates, et (M-44) combien de fois b s'écrit dans tout le Coran, et quelle part de ces
occurrences est dans ce cadre après a. Exemple : dans le cadre <bdi class='ar'>ٱلْحَمْد لِلَّه</bdi>, quand le mot
après est <bdi class='ar'>رَبّ</bdi>, le dernier mot est <bdi class='ar'>ٱلْعَٰلَمِين</bdi> dans 6 lignes sur 6 (100 %) ;
dans tout le cadre, ce dernier mot n'est <bdi class='ar'>ٱلْعَٰلَمِين</bdi> que dans 32 % des lignes. Un lien de moins de
{params['regles']['lignes_min']} lignes où x porte a n'est pas lu. Le hasard n'est plus qu'une <b>marque</b> (« au-delà du
hasard ») : rien n'est filtré par lui. Une fiche décrit une combinaison de mots ; elle ne dit jamais ce qu'un choix
signifie.</p>
<p>{s['cadres']} cadres, {s['lignes']:,} lignes ; {s['points_de_choix']:,} points de choix (liberté moyenne {s['liberte_moyenne']} bit) ;
{s['remplissages_uniques']:,} remplissages n'apparaissent qu'une fois. {len(var):,} liens : {st['toujours']:,} à 100 %,
{st['le plus souvent']:,} de 50 à 99 %, {st['parfois']:,} de moins de 50 %, {st['pas assez de cas']:,} de moins de 4 lignes ;
{s['marque_hasard']:,} portent la marque du hasard. Parmi les liens d'au moins 50 %, {s['par_construction']}
sont « par construction » (la case porte le dernier mot du verset : la rime en découle) et {s['grammaire_decide']} portent
« la grammaire décide » ; {s['nets_hors_marques']:,} n'ont aucune des deux marques.</p>
{g1}{g4}{g5}{g3}{g2}
<h2>Liens d'au moins 50 %</h2>
<p class='small'>Rangés : les liens à 100 % d'abord, puis par nombre de lignes qui suivent.</p>
<div class='wrap'><table>{TETE}{''.join(_fiche(g) for g in nets)}</table></div>
<h2>Liens de moins de 50 % (les {len(parfois):,} qui ont le plus de lignes)</h2>
<p class='small'>Tous les liens, y compris ceux sans assez de cas, sont dans <code>tables/{fichier}_{r.decoupage}.csv</code>.</p>
<div class='wrap'><table>{TETE}{''.join(_fiche(g) for g in parfois)}</table></div>
<h2>Cadres de la vue « à vérifier » (M-20, M-24)</h2>
<p>{s['liens_source_a_verifier']:,} liens viennent de cadres de la vue « à vérifier », gardés à part : {E(str(s['lecture_a_verifier']))}.</p>
<div class='wrap'><table>{TETE}{''.join(_fiche(g) for g in av)}</table></div>
<h2>Points de choix (les 300 qui ont le plus de lignes)</h2>
<p class='small'>Tous sont dans <code>tables/cases_{r.decoupage}.csv</code>.</p>
<div class='wrap'><table><tr><th>cadre</th><th>case</th><th>lignes</th><th>liberté (bits)</th><th>remplissages (lignes)</th></tr>{rows_pdc}</table></div>"""
    return page(f"{titre} — {NOMS[r.decoupage]}", corps)


def page_cadres_courts(r: Recensement, t4: RG.Etage4, params: dict) -> str:
    s4 = RG.resume4(t4, params)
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
comparée au hasard (une marque) : {E(str(s4['repetition']))}. Tous sont lus comme au lot 3.</p>{g}
<details><summary class='small'>Les {s4['cadres_courts']} cadres courts, leur répétition et le hasard</summary>
<div class='wrap'><table><tr><th>cadre</th><th>source</th><th>textes</th><th>hasard</th><th>répétition</th></tr>{rows}</table></div></details>"""
    return page_regles(r, t4.analyse, params, "Cadres courts : points de choix et liens", "regles_courts", avant)


def _ligne_accueil(d: str, x: dict, lien: str, nom: str, extra: str = "") -> str:
    st = x["statuts"]
    return (f"<tr><td>{NOMS[d]}</td>{extra}<td class='n'>{x['points_de_choix']:,}</td><td class='n'>{st.get('toujours', 0):,}</td>"
            f"<td class='n'>{st.get('le plus souvent', 0):,}</td><td class='n'>{st.get('parfois', 0):,}</td>"
            f"<td class='n'>{st.get('pas assez de cas', 0):,}</td><td class='n'>{x['marque_hasard']:,}</td>"
            f"<td><a href='{lien}_{d}.html'>{nom}</a></td></tr>")


_TETE_ACC = ("<th>points de choix</th><th>liens à 100 %</th><th>50 à 99 %</th><th>moins de 50 %</th><th>moins de 4 lignes</th>"
             "<th>marque du hasard</th><th></th></tr>")


def section_accueil4(res: dict) -> str:
    rows = "".join(_ligne_accueil(d, x, "cadres_courts", "cadres courts", f"<td class='n'>{x['cadres_courts']}</td>")
                   for d, x in res.items())
    return f"""
<h2>Lot 4 : les cadres courts (M-26, en تكرارات M-40)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>cadres courts</th>{_TETE_ACC}{rows}</table></div>"""


def section_accueil(res: dict) -> str:
    rows = "".join(_ligne_accueil(d, x, "regles", "règles", f"<td class='n'>{x['cadres']}</td>") for d, x in res.items())
    return f"""
<h2>Lot 3 : points de choix et liens (M-23, en تكرارات sur le Coran entier M-40)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>cadres</th>{_TETE_ACC}{rows}</table></div>"""

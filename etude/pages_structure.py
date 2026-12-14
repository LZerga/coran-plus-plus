"""Page de M-87 : la forme sans mot seul au milieu (règle (c)) ; le mot seul partagé gardé dans la description."""

from __future__ import annotations

from .pages import E, NOMS, barres, page as page_etude
from .structure import NOMS_REGLES, REGLES

STYLE = """<style>
.arx{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:19px;unicode-bidi:isolate}
td.arx{text-align:right}
.bt{display:inline-block;height:9px;background:var(--s1);border-radius:2px;vertical-align:middle;margin-right:6px}
.alerte{border-left:4px solid var(--s2);padding:4px 10px;background:var(--soft)}
</style>"""
COULEURS = {"a": "var(--grey)", "b": "var(--s3)", "c": "var(--s1)"}


def _n(v) -> str:
    return f"{v:,}".replace(",", " ")


def _pc(x: float) -> str:
    return f"{100 * x:.1f} %".replace(".", ",")


def _barre(v: int, vmax: int) -> str:
    return f"<span class='bt' style='width:{max(2, round(150 * v / max(vmax, 1)))}px'></span>{_n(v)}"


def _mots(lst: list) -> str:
    vmax = max((v for _, v in lst), default=1)
    return "".join(f"<tr><td class='arx'>{E(w)}</td><td>{_barre(v, vmax)}</td></tr>" for w, v in lst)


def page(res: dict) -> str:
    ds = list(res)
    s = res.get("souple") or res[ds[0]]
    tab = "".join(
        f"<tr><td>{E(NOMS[d])}</td><td>{E(NOMS_REGLES[k])}</td><td class='n'>{_n(r['parties'])}</td>"
        f"<td class='n'>{_n(r['parties_3_textes'])}</td><td class='n'>{_n(r['croisees'])}</td>"
        f"<td class='n'>{_n(r['sans_partie'])}</td><td class='n'>{_n(r['forme_change'])} "
        f"({_pc(r['forme_change'] / res[d]['paires'])})</td></tr>"
        for d in ds for k, r in res[d]["regles"].items())
    g1 = barres([NOMS[d] for d in ds], [(NOMS_REGLES[k], [res[d]["regles"][k]["parties"] for d in ds], COULEURS[k])
                                       for k in REGLES], "Les parties communes, selon la règle")
    g2 = barres([NOMS[d] for d in ds], [(NOMS_REGLES[k], [res[d]["regles"][k]["croisees"] for d in ds], COULEURS[k])
                                       for k in REGLES], "Les paires croisées (sans trous lisibles), selon la règle")
    tr = "".join(f"<tr><td>{E(k)}</td><td class='n'>{_n(v)}</td></tr>" for k, v in s["transitions_c"].items())
    ex = "".join(
        f"<tr><td class='small'>{E(x['refs'])}</td><td class='small'>{E(x['forme_a'])}</td>"
        f"<td class='arx'>{E(x['partie_a']) or '—'}</td><td class='small'>{E(x['forme_c'])}</td>"
        f"<td class='arx'>{E(x['partie_c']) or '—'}</td><td class='arx'>{E(' '.join(x['retires']))}</td></tr>"
        for x in s["exemples"])
    rc = s["regles"]["c"]
    seuls = " ; ".join(f"{E(NOMS[d])} : {_n(res[d]['seuls_total']['milieu'])} au milieu, "
                       f"{_n(res[d]['seuls_total']['bord'])} au bord ({_n(res[d]['paires_avec_seul_milieu'])} paires "
                       f"ont au moins un mot seul au milieu)" for d in ds)
    corps = f"""{STYLE}
<h1>La forme sans mot seul au milieu ; le mot seul partagé gardé (M-87)</h1>
<p><b>M-87</b> (2026-12-14), protocole de la proposition (d) que vous avez retenue (M-84 (5), M-86). Deux choses :</p>
<ul><li><b>Description</b> : chaque mot identique seul (un bloc d'un seul mot) est noté « mot seul partagé », avec sa
place : <i>bord</i> (il ouvre les deux textes, ou les ferme) ou <i>milieu</i>. Rien n'est retiré : il reste visible comme
fait de متشابه.</li>
<li><b>Forme, règle (c)</b> : un mot seul ne compte qu'au bord, quel qu'il soit ; au milieu, il ne compte pas. Aucun
seuil, aucune annotation : une règle de structure.</li></ul>
<p>La règle (c) est mesurée à côté de (a), la règle actuelle (un mot <i>surveillé</i> seul ne compte qu'au bord), et de
(b), la règle « sans racine » (M-84). <b>Rien n'est appliqué</b> : les tables de la typologie restent inchangées. Pas de
hasard ici : ce sont des comptes, aucun choix n'en dépend (M-85).</p>
<h2>1. Les mots seuls partagés (description)</h2>
<p>{seuls}.</p>
<div style='display:flex;gap:30px;flex-wrap:wrap'>
<div><p class='small'>Au <b>bord</b> ({E(NOMS['souple'])}) :</p><table><tr><th>mot</th><th>fois</th></tr>{_mots(s['seuls_bord'])}</table></div>
<div><p class='small'>Au <b>milieu</b> ({E(NOMS['souple'])}) :</p><table><tr><th>mot</th><th>fois</th></tr>{_mots(s['seuls_milieu'])}</table></div>
</div>
<h2>2. La forme selon les trois règles</h2>
<div class='wrap'><table><tr><th>découpage</th><th>règle</th><th>parties communes</th><th>dont 3 textes ou plus</th>
<th>paires croisées</th><th>paires sans partie commune</th><th>forme différente de (a)</th></tr>{tab}</table></div>
{g1}{g2}
<h2>3. Ce que (c) retire, par rapport à (a) ({E(NOMS['souple'])})</h2>
<p>Les mots seuls du milieu que la règle actuelle gardait (des mots à racine, peu fréquents) et que (c) retire de la
forme : {_n(s['paires_retires_c'])} paires. Ils restent dans la description (point 1).</p>
<table><tr><th>mot</th><th>fois</th></tr>{_mots(s['retires_c'])}</table>
<h3>D'une forme à l'autre</h3>
<p>Une paire « croisée » qui ne l'est plus a souvent deux mots seuls en ordre inverse : 10:107 / 34:2,
<span class='arx'>و هُو ٱلْغَفُور ٱلرَّحِيم</span> / <span class='arx'>و هُو ٱلرَّحِيم ٱلْغَفُور</span>. Avec (c), la forme est
« début commun » (<span class='arx'>و هُو</span>) ; l'inversion reste visible dans la description (les deux mots seuls
partagés, à leur place), plus dans la forme. {E(NOMS['souple'])} : {_n(sum(v for k, v in s['transitions_c'].items() if k.startswith('croisée')))}
paires croisées changent de forme.</p>
<div class='wrap'><table><tr><th>(a) → (c)</th><th>paires</th></tr>{tr}</table></div>
<h3>Exemples (une paire sur {max(1, rc['forme_change'] // 30)} parmi celles qui changent de forme)</h3>
<div class='wrap'><table><tr><th>paire</th><th>forme (a)</th><th>partie commune (a)</th><th>forme (c)</th>
<th>partie commune (c)</th><th>mot seul retiré</th></tr>{ex}</table></div>
<p class='small'>Tables : <code>tables/structure_souple.csv</code>, <code>tables/structure_aya.csv</code> (chaque paire,
avec la colonne <code>mots_seuls_partages</code>) ; <code>tables/structure.json</code>.</p>"""
    return page_etude("La forme sans mot seul au milieu (M-87)", corps)

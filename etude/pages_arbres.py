"""Page de M-39 : les متشابهات vus comme des arbres."""

from __future__ import annotations

from . import arbres as AR
from .pages import E, barres, page as _page

TYPES = ("A1", "A2", "A3", "A4", "A5", "B", "C", "D")
ARBRE = ("arbre droit", "arbre inversé", "deux faces", "inclus", "fuseau", "chaîne de fuseaux")


def _pc(a, b) -> str:
    return f"{100 * a / b:.0f} %" if b else "—"


def page(out: dict, dessins: dict) -> str:
    s = out["decoupages"]["souple"]
    v = out["decoupages"].get("aya", {})
    n = s["textes"]
    fo = s["formes"]
    fo2 = s["formes_ancrees"]
    tot = {t: sum(fo.get(t, {}).values()) for t in TYPES}
    un_arbre = ("arbre droit", "arbre inversé", "deux faces", "inclus", "fuseau")
    g_formes2 = barres(list(TYPES), [
        ("un tronc ou un fuseau", [100 * sum(fo2[t].get(f, 0) for f in un_arbre) / tot[t] for t in TYPES], "var(--s3)"),
        ("chaîne de fuseaux", [100 * fo2[t].get("chaîne de fuseaux", 0) / tot[t] for t in TYPES], "var(--s1)"),
        ("croisé", [100 * fo2[t].get("croisé", 0) / tot[t] for t in TYPES], "var(--s2)")],
        "Même mesure, sans les mots surveillés isolés (%)", fmt=lambda x: f"{x:.0f}")
    lig2 = "".join(f"<tr><th>{t}</th>" + "".join(f"<td class='n'>{_pc(fo2[t].get(f, 0), tot[t])}</td>" for f in AR.FORMES) + "</tr>"
                   for t in TYPES)
    vmax = max(fo[t].get(f, 0) / tot[t] for t in TYPES for f in AR.FORMES if tot[t])
    tete = "<tr><th>type</th>" + "".join(f"<th>{E(f)}</th>" for f in AR.FORMES) + "<th>paires</th><th>dans un seul arbre ou fuseau</th></tr>"
    lig = ""
    for t in TYPES:
        cases = "".join(
            f"<td class='n' style='background:color-mix(in srgb, var(--s1) {int(60 * fo[t].get(f, 0) / tot[t] / vmax)}%, transparent)'>"
            f"{fo[t].get(f, 0):,}<br><span class='small'>{_pc(fo[t].get(f, 0), tot[t])}</span></td>" for f in AR.FORMES)
        un = sum(fo[t].get(f, 0) for f in ("arbre droit", "arbre inversé", "deux faces", "inclus", "fuseau"))
        lig += f"<tr><th>{t}</th>{cases}<td class='n'>{tot[t]:,}</td><td class='n'><b>{_pc(un, tot[t])}</b></td></tr>"
    g_formes = barres(list(TYPES), [
        ("un tronc ou un fuseau", [100 * sum(fo[t].get(f, 0) for f in ("arbre droit", "arbre inversé", "deux faces", "inclus", "fuseau")) / tot[t] for t in TYPES], "var(--s3)"),
        ("chaîne de fuseaux", [100 * fo[t].get("chaîne de fuseaux", 0) / tot[t] for t in TYPES], "var(--s1)"),
        ("croisé", [100 * fo[t].get("croisé", 0) / tot[t] for t in TYPES], "var(--s2)")],
        "Forme d'arbre des paires, par type (% des paires du type)", fmt=lambda x: f"{x:.0f}")
    g_couv = barres(["1 mot", "2 mots", "3 mots", "4 mots"], [
        ("début commun", [100 * s["debut_commun"][k] / n for k in (1, 2, 3, 4)], "var(--s1)"),
        ("fin commune", [100 * s["fin_commune"][k] / n for k in (1, 2, 3, 4)], "var(--s2)")],
        f"Part des {n:,} textes qui partagent avec un autre texte au moins leurs k premiers / derniers mots (%)",
        fmt=lambda x: f"{x:.0f}")
    pa = s["positions_ajza"]
    tot_pa = sum(pa.values())
    g_pos = barres(["toujours au début", "toujours à la fin", "tout le texte", "ailleurs"],
                   [("أجزاء fermés", [pa.get(k, 0) for k in ("toujours au début", "toujours à la fin", "tout le texte", "ailleurs")], "var(--s3)")],
                   f"Place des {tot_pa:,} أجزاء fermés d'au moins 2 mots dans le segment", fmt=lambda x: f"{x:,.0f}")
    dv, apt = s["divisions"], s["arbres_par_texte"]
    ds = s["dessins"]
    ex = s["explosion"]
    fu = s["fuseaux"]
    so = s["soeurs"]
    so_tot = sum(so.values())
    so_ex = "".join(f"<li><b>{E(k)}</b> : <span class='ar' style='font-size:16px'>{E(' ; '.join(x[:4]))}</span></li>"
                    for k, x in s["soeurs_exemples"].items())
    taille = lambda dct: " ; ".join(f"<bdi class='ar' style='font-size:16px'>{E(m)}</bdi> {a:,} textes → {b:,} nœuds" for m, (a, b) in dct.items())
    fa = s["formes"]
    croise = sum(fa[t].get("croisé", 0) for t in TYPES)
    croise2 = sum(fo2[t].get("croisé", 0) for t in TYPES)
    pcA = lambda d, ts, fs: _pc(sum(d[t].get(f, 0) for t in ts for f in fs), sum(tot[t] for t in ts))
    bilan = f"""<h2>En bref</h2>
<ul>
<li><b>Les types A sont des arbres.</b> A1 à A4 : aucune paire croisée ; A2 (la clôture change) est un arbre droit dans
{pcA(fo, ['A2'], ['arbre droit'])} des paires ; A1 (un mot remplacé) est un arbre inversé ou un fuseau ; A3 (ajout) un arbre droit,
inversé, un texte inclus ou un fuseau ; A4 surtout un fuseau ou une chaîne de fuseaux.</li>
<li><b>A5 (un mot déplacé) est le seul type A croisé</b> ({pcA(fo, ['A5'], ['croisé'])}) ; quand on ignore les mots surveillés
isolés, il n'en reste que {pcA(fo2, ['A5'], ['croisé'])} : le plus souvent, le mot qui se déplace est un mot surveillé.</li>
<li><b>B</b> : {pcA(fo2, ['B'], ['croisé'])} de paires croisées dans la variante ; les autres sont un tronc (début, fin, deux faces)
ou un fuseau. <b>C et D</b> restent croisés pour {pcA(fo2, ['C'], ['croisé'])} et {pcA(fo2, ['D'], ['croisé'])} des paires.</li>
<li><b>Les أجزاء fermés sont exactement les nœuds où les arbres se divisent</b>, et la pause est le bord où ils s'arrêtent.</li>
<li><b>Les problèmes</b> : les mots surveillés font exploser les arbres ; un texte est dans plusieurs arbres à la fois ;
dans un fuseau, les deux arbres sont inégaux (y appelle x bien plus souvent que x n'appelle y) ; des branches sœurs ne
diffèrent que par une lettre ou un pronom.</li>
</ul>"""
    corps = f"""
<h1>Les متشابهات vus comme des arbres (M-39)</h1>
<p class='small'>{out['date']} · code {E(out['code'])} · segments souples (quelques chiffres des versets en contrôle) ·
seulement des تكرارات et des pourcentages par rapport au Coran entier, sans hasard ni moitiés de sourates.</p>
<p><b>L'idée de l'auteur</b> : un début commun est un tronc, les suites différentes sont les branches ; une fin commune est
le tronc d'un arbre inversé ; le type C est fait de deux arbres dont les branches se font face. Les dessins se lisent de
droite à gauche, comme le texte : <b>ce qui suit le tronc est à gauche, ce qui le précède est à droite</b>. Chaque nœud
porte son nombre de textes (t) et de sourates (s) ; le survol donne les références. Une chaîne qui ne se divise pas est
écrite en un seul nœud ; les branches d'un seul texte sont réunies (« textes seuls »).</p>

{bilan}
<h2>1. Quatre arbres tirés du texte</h2>
<p>Troncs choisis par une règle, sans forme tapée (journal M-39, point 2).</p>
<h3 style='font-size:14px'>(a) Arbre droit : le début de segment de 2 mots le plus fréquent (avec un mot non surveillé)</h3>
<p class='small'>{ds['a_textes']} textes ouvrent leur segment par <bdi class='ar'>{E(ds['a'])}</bdi>.</p>
{dessins['a'][0]}
<h3 style='font-size:14px'>(b) Arbre inversé : la fin de segment de 2 mots la plus fréquente (avec un mot non surveillé)</h3>
<p class='small'>{ds['b_textes']} textes ferment leur segment par <bdi class='ar'>{E(ds['b'])}</bdi> ; l'arbre pousse vers la droite, vers le début des textes.</p>
{dessins['b'][0]}
<h3 style='font-size:14px'>(c) Deux faces (type B) : le جزء fermé d'au moins 4 mots le plus fréquent</h3>
<p class='small'>{ds['c_textes']} textes portent <bdi class='ar'>{E(ds['c'])}</bdi> ; à droite ce qui le précède, à gauche ce qui le suit
(2 niveaux de chaque côté). Le dégradé se lit sur le tronc : à chaque nœud, des textes partent en branches.</p>
{dessins['c'][0]}
<h3 style='font-size:14px'>(d) Fuseau (type C) : le cadre « x … y » ancré des deux côtés, d'au moins 20 textes, aux remplissages les plus variés</h3>
<p class='small'><bdi class='ar'>{E(ds['d'])}</bdi> : {ds['d_textes']} textes (trou de 0 à 3 mots ; {ds['d_textes_table']} dans la table M-34,
qui ferme les cadres), {ds['d_remplissages']} remplissages. x à droite, y à gauche ; les branches partent de x et se rejoignent en y.</p>
{dessins['d'][0]}

<h2>2. Les types sont-ils des arbres ?</h2>
<p>Pour chacune des {sum(tot.values()):,} paires classées : les troncs sont les suites de mots identiques côte à côte dans
les deux textes (alignement du comparateur). Un tronc au début des deux textes : <b>arbre droit</b> ; à la fin :
<b>arbre inversé</b> ; ailleurs : <b>deux faces</b> ; un texte entier dans l'autre : <b>inclus</b> ; deux troncs :
<b>fuseau</b> ; trois ou plus : <b>chaîne de fuseaux</b> ; l'ordre change : <b>croisé</b> (pas d'arbre). Un mot identique
seul compte comme un tronc d'un mot.</p>
{g_formes}
<div class='wrap'><table>{tete}{lig}</table></div>
<p><b>Variante</b> : un mot surveillé isolé (<bdi class='ar'>و</bdi>, <bdi class='ar'>ٱللَّه</bdi>… seul, hors d'une
suite commune) ne compte pas comme tronc, comme à la porte (M-14).</p>
{g_formes2}
<div class='wrap'><table><tr><th>type</th>{''.join(f'<th>{E(f)}</th>' for f in AR.FORMES)}</tr>{lig2}</table></div>
<p class='small'>Toutes les paires et leurs deux formes : <code>tables/arbres_formes_souple.csv</code>.</p>

<h2>3. Combien du texte entre dans des arbres ?</h2>
{g_couv}
<p>{_pc(s['debut_commun'][2], n)} des textes partagent leurs 2 premiers mots avec un autre texte, {_pc(s['fin_commune'][2], n)} leurs 2
derniers, {_pc(s['debut_ou_fin_2'], n)} l'un ou l'autre. Avec un mot non surveillé dans ces 2 mots : début {_pc(s['debut_ancre_2'], n)},
fin {_pc(s['fin_ancree_2'], n)}. Versets : début commun de 2 mots {_pc(v['debut_commun'][2], v['textes']) if v else '—'}, fin commune
{_pc(v['fin_commune'][2], v['textes']) if v else '—'}.</p>
{g_pos}

<h2>4. Les أجزاء fermés sont les nœuds des arbres</h2>
<p>Un جزء fermé ne peut pas être prolongé d'un mot sans perdre des textes (le dégradé, M-34) : il se divise donc, sauf là
où il touche toujours le bord du segment. Vérification sur {dv['ajza']:,} أجزاء fermés d'au moins 2 mots :
{dv['droite']:,} ont au moins deux suites différentes (le bord comptant comme une suite) et les {dv['ajza'] - dv['droite']:,}
autres sont exactement ceux qui finissent toujours le segment ({pa.get('toujours à la fin', 0):,}) ; {dv['gauche']:,} ont au
moins deux débuts différents, et les {dv['ajza'] - dv['gauche']:,} autres ouvrent toujours le segment
({pa.get('toujours au début', 0):,}) ; {dv['deux_cotes']:,} se divisent des deux côtés. <b>La liste des أجزاء est donc déjà
le squelette des arbres</b>, et la pause est l'endroit où les arbres s'arrêtent.</p>
<p>Mais <b>un texte est dans beaucoup d'arbres à la fois</b> : par texte, médiane {apt['median']:g} أجزاء fermés d'au moins
2 mots (maximum {apt['max']:,}) ; {apt['aucun']:,} textes n'en portent aucun. Avec un mot non surveillé : médiane
{apt['median_ancres']:g}, {apt['aucun_ancre']:,} textes sans aucun. Les arbres ne partagent pas le texte en morceaux séparés :
ils se recouvrent, comme les familles.</p>

<h2>5. Les problèmes que l'idée pose</h2>
<ol>
<li><b>Les paires croisées</b> : {croise:,} paires changent l'ordre de leurs mots communs ({croise2:,} quand on ignore les mots
surveillés isolés) ; aucun arbre ne les contient d'un seul tenant (surtout A5, C et D). Il faut les montrer comme deux arbres qui se croisent, ou à part.</li>
<li><b>Les mots surveillés font exploser les arbres</b> : un mot surveillé a en médiane {ex['degre_median_surveilles']:g} suites
différentes ({ex['mots_surveilles']:,} mots), un mot non surveillé {ex['degre_median_ancres']:g} ({ex['mots_ancres']:,} mots).
Arbres complets (nœuds d'au moins 2 textes) : {taille(ex['taille_surveilles'])} ; contre {taille(ex['taille_ancres'])}.
Un arbre lisible doit partir d'un tronc ancré.</li>
<li><b>Où l'arbre commence</b> : au bord du segment (dessins a et b) ou n'importe où (dessin c). Les deux disent des choses
différentes, et le bord dépend du découpage (pauses).</li>
<li><b>Les deux arbres d'un fuseau se rencontrent rarement</b> : sur {fu['cadres']:,} cadres « x … y » ancrés d'au moins 10
textes, x est suivi de y (trou de 0 à 3 mots) dans {100 * fu['x_suivi_de_y_median']:.0f} % de ses textes et y précédé de x
dans {100 * fu['y_precede_de_x_median']:.0f} % des siens (médianes) ; {fu['un_cote_fort']:,} cadres atteignent 50 % d'un côté au
moins ; {fu['deux_faibles']:,} restent sous 10 % des deux côtés. Et la moitié des textes d'un fuseau (médiane
{100 * fu['textes_seuls_median']:.0f} %) sont sur une branche d'un seul texte. Le dessin d'un fuseau a donc beaucoup de
branches fines : c'est un fait du texte, mais il faut le savoir pour le lire. Table : <code>tables/arbres_fuseaux_souple.csv</code>.</li>
<li><b>Des branches presque jumelles</b> : sur {so_tot:,} couples de branches sœurs (le mot juste avant ou juste après un même
جزء), {so.get('une lettre', 0):,} ne diffèrent que par une lettre et {so.get('un pronom', 0):,} que par un pronom (même base),
{so.get('même racine', 0):,} sont deux formes d'une même racine. L'arbre les sépare, car il compare des formes telles
qu'écrites ; la typologie des mots (M-37) les rapproche.<ul>{so_ex}</ul></li>
<li><b>Un arbre ne voit qu'un côté à la fois</b> : un arbre droit ne dit pas ce qui précède, un arbre inversé ne dit pas ce
qui suit ; il faut les deux faces (dessin c) pour un جزء, et le fuseau pour un cadre.</li>
</ol>
<p class='small'>Chiffres : <code>tables/arbres.json</code> ({out['secondes']} s de calcul).</p>"""
    return _page("Arbres — segment souple", corps)

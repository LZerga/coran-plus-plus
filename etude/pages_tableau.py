"""Page « Le tableau général de la typologie » (JOURNAL M-59) : le tableau forme × composition, sa lecture, les vues
proposées comme zones du tableau, la vue « variation », M-37, les décisions à prendre."""

from __future__ import annotations

from . import formes as FM
from . import tableau as TB
from .pages import E, barres, page
from .pages_formes import taux as graphe_taux
from .typologie_exemples import marquer

NOMS_FORMES = {"cadre x ▢ y": "le cadre", "chaîne x ▢ y ▢ z": "la chaîne", "début commun x ▢": "la clôture change",
               "fin commune ▢ y": "l'ouverture change", "milieu ▢ x ▢": "le milieu commun",                 # M-59 (5), M-77
               "croisée": "l'ordre change", "sans partie commune": "sans partie commune"}
SCHEMA = {"cadre x ▢ y": "x ▢ y", "chaîne x ▢ y ▢ z": "x ▢ y ▢ z", "début commun x ▢": "x ▢", "fin commune ▢ y": "▢ y",
          "milieu ▢ x ▢": "▢ x ▢", "croisée": "x … y croisés", "sans partie commune": "▢"}
DEFINITIONS_VUES = {
    TB.VUES[0]: "la partie commune fait au moins la moitié du plus long texte (et les paires des portes « bases », "
                "« racines », « courte ») : un même texte qui varie ; ces paires construisent les familles",
    TB.VUES[1]: "moins de la moitié, mais une partie commune continue ou une formule (3 mots ou plus) : un passage partagé "
                "par des textes différents",
    TB.VUES[2]: "moins de la moitié, en petits morceaux discontinus (جزء courts ou mots) : un partage faible",
    TB.VUES[3]: "une ouverture ou une clôture courte (un seul جزء court commun), au moins la moitié des mots, et un trou de "
                "plusieurs mots : le reste est autre"}


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def _paire(x: dict) -> str:
    ta, tb = marquer(x["texte_a"].split(), x["texte_b"].split())
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div>"
            f"<div class='small'>trous : {E(x['trous'])} · natures : {E(x['natures'] or '—')} · "
            f"{100 * float(x['quantite']):.0f} % de mots identiques · ancien type {E(x['type_ancien'])}</div></div>")


def grille(o: dict) -> str:
    g, pc = o["grille"], o["jugements"]["par_case"]
    vmax = max(c["paires"] for c in g.values())
    tete = "".join(f"<th>{E(c)}</th>" for c in FM.COMPOSITIONS)
    lignes = []
    for f in FM.FORMES:
        tot = sum(v["paires"] for k, v in g.items() if v["forme"] == f)
        tete_f = f"<th class='f'><span class='sch'>{E(SCHEMA[f])}</span><br>{E(NOMS_FORMES[f])}</th>"
        if f == "sans partie commune":
            j = pc.get(f"{f} || —")
            jt = f" · vos oui : {j['oui']}/{j['oui'] + j['non']}" if j and j["oui"] + j["non"] else ""
            lignes.append(f"<tr>{tete_f}<td colspan='{len(FM.COMPOSITIONS)}' class='m'>{tot:,} paires, aucune composition "
                          f"(paires trouvées par bases ou par racines){jt}</td><td class='tot'>{tot:,}</td></tr>")
            continue
        cases = []
        for c in FM.COMPOSITIONS:
            k = f"{f} || {c}"
            if k not in g:
                cases.append("<td class='vide'>·</td>")
                continue
            x = g[k]
            j = pc.get(k)
            jt = (f"<div class='j'>vos oui : {j['oui']}/{j['oui'] + j['non']}"
                  f"{' · ' + str(j['incertain']) + ' inc.' if j['incertain'] else ''}</div>") if j and j["oui"] + j["non"] else ""
            fond = f"color-mix(in srgb, var(--s1) {8 + 60 * (x['paires'] / vmax) ** .5:.0f}%, transparent)"
            cases.append(f"<td style='background:{fond}'><div class='n'>{x['paires']:,}</div>"
                         f"<div class='m'>≥ ½ : {_pc(x['moitie'] / x['paires'])}</div>{jt}</td>")
        lignes.append(f"<tr>{tete_f}{''.join(cases)}<td class='tot'>{tot:,}</td></tr>")
    tot_c = "".join(f"<td class='tot'>{sum(v['paires'] for v in g.values() if v['composition'] == c):,}</td>" for c in FM.COMPOSITIONS)
    return (f"<div class='wrap'><table class='grille'><tr><th>forme \\ composition</th>{tete}<th>total</th></tr>"
            f"{''.join(lignes)}<tr><th>total</th>{tot_c}<td class='tot'>{o['paires']:,}</td></tr></table></div>")


def page_tableau(o: dict, ex: dict) -> str:
    g = o["grille"]
    cle_ex = "début commun x ▢ || continue · formule"
    x0 = ex.get(cle_ex)
    lecture = ""
    if x0:
        lecture = f"""
<ol class='lect'>
<li><b>La ligne : où est la partie commune ?</b> Ici les deux textes ont le même début, la suite change : ligne
<span class='sch'>x ▢</span>, « la clôture change ».</li>
<li><b>La colonne : de quoi est-elle faite ?</b> Une seule partie commune (continue), de 3 mots ou plus : colonne
« continue · formule ». Le <b>type</b> de la paire est la case : « début commun x ▢ · continue · formule ».</li>
<li><b>Les trous : que contient chaque trou, des deux côtés ?</b> Ici : {E(x0['trous'])}.</li>
<li><b>Les natures : que change chaque trou ?</b> Ici : {E(x0['natures'] or '—')}. (Au plus fin, M-37 refait dira quelles lettres
changent, et où.)</li>
<li><b>La portée : quelle part des textes est commune ?</b> Ici {100 * float(x0['quantite']):.0f} % des mots du plus long texte.
C'est elle qui dit la <b>relation</b> entre les deux textes, donc la vue : un même texte qui varie (au moins la moitié) ou un
passage partagé par des textes différents.</li></ol>
{_paire(x0)}"""
    vues = o["vues"]
    lignes_vues = "".join(
        f"<tr><th>{E(v)}</th><td>{E(DEFINITIONS_VUES[v])}</td><td class='n'>{vues[v]['paires']:,}</td>"
        f"<td class='n'>{vues[v]['jugements']['oui']}/{vues[v]['jugements']['oui'] + vues[v]['jugements']['non']}"
        f" ({_pc(vues[v]['jugements']['part_oui'])})</td><td class='n'>{vues[v]['jugements']['incertain']}</td></tr>"
        for v in TB.VUES)
    g_vues = graphe_taux(list(TB.VUES), {v: vues[v]["jugements"] for v in TB.VUES}, "Vos « oui » dans chaque vue proposée")
    fam = o["familles"]
    noms_fam = list(fam)
    g_fam = barres([n.split(" (")[0].replace("toutes les paires ", "").replace("la moitié, plus les paires continues avec une formule", "moitié + continues formule").replace("la vue 1 proposée", "vue 1 proposée")[:28] for n in noms_fam],
                   [("textes dans la plus grande famille", [fam[n]["plus_grande"] for n in noms_fam], "var(--s2)")],
                   "Familles construites par d'autres paires : taille de la plus grande", hauteur=230)
    m37 = o["m37"]
    av = o["a_verifier"]
    cases_details = []
    for k in sorted(g, key=lambda k: -g[k]["paires"]):
        c = g[k]
        if c["paires"] < 20 or k not in ex:
            continue
        cases_details.append(
            f"<details class='fiche'><summary><b>{E(c['forme'])} · {E(c['composition'])}</b> <span class='small'>— {c['paires']:,} paires ; "
            f"au moins la moitié : {_pc(c['moitie'] / c['paires'])} ; part de mots identiques médiane {100 * c['quantite_mediane']:.0f} %</span></summary>"
            f"<div class='corps'><p class='small'>Trous les plus fréquents : {E(' ; '.join(f'{t} {n:,}' for t, n in c['trous']))}<br>"
            f"Natures : {E(' ; '.join(f'{t} {n:,}' for t, n in c['natures']))}<br>Anciens types : "
            f"{E(' ; '.join(f'{t} {n:,}' for t, n in c['ancien']))}</p>{_paire(ex[k])}</div></details>")
    corps = f"""
<style>.grille td,.grille th{{text-align:center;vertical-align:middle;padding:6px 8px;border:1px solid var(--line)}}
.grille .n{{font-size:17px;font-weight:700}}.grille .m,.grille .j{{font-size:11.5px;color:var(--ink2)}}.grille .j{{color:var(--s3)}}
.grille .vide{{color:var(--line)}}.grille th.f{{text-align:left;white-space:nowrap}}.grille .tot{{font-weight:700}}
.sch{{font-family:monospace;font-size:15px}}.ex{{border-left:3px solid var(--s1);padding:4px 10px;margin:8px 0}}
.ex .t{{font-size:19px;line-height:1.9}}mark{{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}}
.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}.fiche .corps{{padding:2px 0 8px 18px}}
.lect li{{margin:6px 0}}.avis{{border:1px solid var(--line);border-radius:8px;padding:4px 16px 10px;background:var(--soft);margin:14px 0}}</style>
<h1>Le tableau général de la typologie</h1>
<p>M-58 et M-59. Toute paire de متشابهات est une case de ce tableau : sa <b>ligne</b> dit où est la partie commune (la forme),
sa <b>colonne</b> de quoi elle est faite (la composition). Dans chaque case : le nombre de paires (segments souples), la part
des paires dont la partie commune fait au moins la moitié du plus long texte (≥ ½), et vos réponses à l'aveugle quand vous
avez jugé des paires de cette case (vos « oui » sur vos réponses tranchées, et vos incertains).</p>
{grille(o)}
<h2>Comment le lire : cinq questions, dans l'ordre</h2>
<p>Une paire se lit du plus large au plus fin. Exemple, une paire tirée au hasard dans la plus grande case :</p>
{lecture}
<p>Une paire s'écrit donc en une ligne : <b>forme · composition | trous et natures | portée → relation</b>.</p>

<h2>Les vues : des zones du tableau</h2>
<div class='avis'><p><b>Mon avis.</b> Les vues ne répondent pas à la même question que la typologie. La typologie dit la
<b>forme</b> d'une paire ; une vue dit la <b>relation</b> entre les deux textes : un même texte qui varie, un passage partagé
par des textes différents, ou un partage faible. Vos jugements le montrent : ils changent avec la portée et la composition
(continu, formule), presque pas avec la forme seule. Je propose donc des vues <b>définies dans les termes du tableau</b>
(portée et composition), et, dans chaque vue, les paires <b>rangées par forme</b>.</p>
<p>Les familles <b>de proche en proche</b> (si A est relié à B et B à C, alors A, B, C sont ensemble) ne peuvent pas se
construire à partir de la forme seule : une formule partagée relie des textes différents.
Construites sur toutes les paires continues, ou sur toutes celles qui ont une formule, elles feraient une seule grande famille
de {fam['toutes les paires continues']['plus_grande']:,} à {fam['la moitié, plus les paires continues avec une formule']['plus_grande']:,} textes,
les deux tiers des textes reliés. Elles restent donc construites sur la vue 1, « un même texte qui varie ».
<b>Précision (M-60)</b> : classer par la forme <b>et par le contenu</b> (un groupe par partie commune identique, sans proche
en proche) ne fait pas ce bloc : voir la page <a href='typologie_contenus.html'>Forme et contenu</a>.</p></div>
<div class='wrap'><table><tr><th>vue</th><th>définition, dans les termes du tableau</th><th>paires</th><th>vos oui</th><th>incertains</th></tr>{lignes_vues}</table></div>
{g_vues}{g_fam}
<p>Ces quatre vues retrouvent presque exactement les anciens grands types : la vue 1 est A, la vue 2 est B, la vue 3 est C et D.
<b>Les anciennes lettres étaient des vues, pas des types</b> : c'est pourquoi elles cachaient des choses quand on les lisait
comme une typologie. Le seul vrai changement est la vue 4. Elle devient une zone du tableau, une ouverture ou une clôture
courte dont le reste est autre : {vues[TB.VUES[3]]['paires']:,} paires, où vous avez répondu « incertain » {vues[TB.VUES[3]]['jugements']['incertain']} fois
sur {vues[TB.VUES[3]]['jugements']['paires']}. Aujourd'hui, seules les {av['paires']} paires A3 de la porte 3 y sont ; les A4 et A5 de cette zone
sont dans « variation » depuis M-50.</p>

<h2>La vue « variation »</h2>
<div class='avis'><p><b>Mon avis.</b> C'est la pièce la mieux validée de l'étude : vos « oui » y sont à {_pc(vues[TB.VUES[0]]['jugements']['part_oui'])}
hors de la zone incertaine. Je la garde comme base des familles, avec la moitié des mots comme critère : ici, la quantité n'est pas
une forme, c'est la <b>portée</b> du partage, ce qui fait qu'un texte est « le même ». Deux choix restent ouverts : (1) la décrire
par le tableau (ses paires rangées par forme et composition) plutôt que par les anciens sous-types ; (2) en retirer la zone
incertaine. Le second changerait les familles : la plus grande passerait de {fam['au moins la moitié (proche de la vue « variation »)']['plus_grande']:,}
à {fam['la vue 1 proposée (sans la zone incertaine)']['plus_grande']:,} textes. Comme il revient en partie sur M-50, je propose de le confirmer
d'abord par un échantillon à l'aveugle de cette zone.</p></div>

<h2>La typologie des mots (M-37)</h2>
<div class='avis'><p><b>Mon avis.</b> M-37 lit les mots remplacés un pour un, mais seulement dans les anciens types A et C :
{m37['remplacements_m37_aujourdhui']:,} remplacements. Dans la nouvelle typologie, c'est exactement le niveau le plus fin des
<b>natures</b> : chaque couple « un mot pour un mot » d'un trou (تشابه et اختلاف), dans toutes les formes. Il y en a
<b>{m37['couples_dans_les_trous']:,}</b> (cadre {m37['par_forme'].get('cadre x ▢ y', 0):,}, début commun {m37['par_forme'].get('début commun x ▢', 0):,},
fin commune {m37['par_forme'].get('fin commune ▢ y', 0):,}, milieu {m37['par_forme'].get('milieu ▢ x ▢', 0):,}, croisée {m37['par_forme'].get('croisée', 0):,}).
Je propose de refaire M-37 sur ces couples, avec ses catégories ramenées aux sept natures, pour en faire la lecture
<b>par lettres</b> des natures : quelle lettre change, au début, à la fin ou au milieu du mot. Aucune notion nouvelle.</p></div>

<h2>Les décisions à prendre</h2>
<ol>
<li><b>Les vues</b> : définies dans les termes du tableau (portée et composition), les paires rangées par forme dans chaque vue ?</li>
<li><b>Les familles</b> : construites seulement sur la vue 1, « un même texte qui varie » ?</li>
<li><b>La zone incertaine</b> (une ouverture ou une clôture courte, le reste autre) : devient-elle la vue « à vérifier », après un
échantillon à l'aveugle de confirmation ?</li>
<li><b>M-37</b> : refaite sur tous les couples « un mot pour un mot » des trous, catégories ramenées aux natures ?</li>
<li><b>Les noms</b> des lignes (« le cadre », « la chaîne », « la clôture change », « l'ouverture change », « un جزء commun au
milieu », « l'ordre change ») vous conviennent-ils ?</li>
</ol>

<h2>Les cases une par une</h2>
<p class='small'>Les cases d'au moins 20 paires : leurs trous et natures les plus fréquents, leurs anciens types, et une paire tirée au
hasard.</p>
{''.join(cases_details)}"""
    return page("Le tableau général", corps)

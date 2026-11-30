"""Page « Classer par la forme et par le contenu » (JOURNAL M-60) : un groupe par partie commune identique, la
différence avec les familles reliées de proche en proche, l'emboîtement des groupes."""

from __future__ import annotations

from . import formes as FM
from . import tableau as TB
from .pages import E, barres, page
from .pages_tableau import NOMS_FORMES, SCHEMA
from .typologie_exemples import marquer

SEP = " … "
COURTS = {"cadre x ▢ y": "cadre", "chaîne x ▢ y ▢ z": "chaîne", "début commun x ▢": "clôture change",
          "fin commune ▢ y": "ouverture change", "milieu ▢ x ▢": "milieu", "croisée": "ordre change"}


def _ar(s: str) -> str:
    return f"<span class='ar' dir='rtl'>{E(s)}</span>"


def _paire(x: dict) -> str:
    ta, tb = marquer(x["texte_a"].split(), x["texte_b"].split())
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div>"
            f"<div class='small'>{E(NOMS_FORMES[x['forme']])} ({E(SCHEMA[x['forme']])}) · partie commune : "
            f"<bdi class='ar'>{E(x['contenu'])}</bdi></div></div>")


def _exemple(o: dict) -> str:
    z = o.get("exemple")
    if not z:
        return ""
    b, x, y = z["b"], z["x"], z["y"]
    a, ra = (x["texte_b"], x["refs_b"]) if x["texte_a"] == b else (x["texte_a"], x["refs_a"])
    c, rc = (y["texte_b"], y["refs_b"]) if y["texte_a"] == b else (y["texte_a"], y["refs_a"])
    rb = x["refs_a"] if x["texte_a"] == b else x["refs_b"]
    lignes = "".join(f"<tr><th>{n}</th><td class='ar'>{E(t)}</td><td class='refs'>{E(r)}</td></tr>"
                     for n, t, r in (("A", a, ra), ("B", b, rb), ("C", c, rc)))
    return f"""
<p>Un exemple tiré au hasard parmi les paires de la vue 2 (une partie partagée). Le texte <b>B</b> partage une partie avec
<b>A</b>, et une autre partie avec <b>C</b> ; A et C n'ont aucun mot en commun.</p>
<div class='wrap'><table class='abc'>{lignes}</table></div>
<div class='trois'>
<div><b>A et B</b> : {E(NOMS_FORMES[x['forme']])}{_paire(x)}</div>
<div><b>B et C</b> : {E(NOMS_FORMES[y['forme']])}{_paire(y)}</div></div>
<div class='wrap'><table class='cmp'><tr><th>de proche en proche (les familles d'aujourd'hui)</th><th>par la forme et le contenu (votre critère)</th></tr>
<tr><td>une seule famille : A, B, C. A et C y sont ensemble alors qu'ils n'ont aucun mot en commun.</td>
<td>deux groupes, B est dans les deux, A et C restent séparés :
<div class='ar'>{E(x['contenu'])} <span class='small'>(A, B)</span></div>
<div class='ar'>{E(y['contenu'])} <span class='small'>(B, C)</span></div></td></tr></table></div>"""


def _branche(n: dict, niveau: int = 0) -> str:
    enfants = "".join(_branche(e, niveau + 1) for e in n["enfants"])
    tete = (f"<span class='ar'>{E(n['contenu'])}</span> <span class='small'>— {n['textes']} textes, "
            f"{n['paires']} paires</span>")
    return f"<li>{tete}{'<ul>' + enfants + '</ul>' if enfants else ''}</li>"


def page_contenus(o: dict) -> str:
    gr, pf, pv, pt, em = o["groupes"], o["par_forme"], o["par_vue"], o["par_texte"], o["emboitement"]
    formes = [f for f in FM.FORMES[:-1] if pf[f]["paires"]]
    noms = [SCHEMA[f] for f in formes]
    g_cmp = barres(noms, [("de proche en proche : plus grande partie reliée",
                           [pf[f]["proche_en_proche"]["plus_grande"] for f in formes], "var(--s2)"),
                          ("par contenu : plus grand groupe", [pf[f]["plus_grand_groupe"] for f in formes], "var(--s1)")],
                   "Textes dans le plus grand ensemble, forme par forme", hauteur=240,
                   notes=[COURTS[f] for f in formes])
    tl = o["tailles"]
    g_tailles = barres(list(tl), [("groupes", [tl[k]["groupes"] for k in tl], "var(--s1)")],
                       "Les groupes de 2 paires ou plus… et les autres : nombre de groupes selon leurs textes",
                       hauteur=220)
    g_tailles_p = barres(list(tl), [("paires", [tl[k]["paires"] for k in tl], "var(--s3)")],
                         "Paires dans ces groupes, selon la taille du groupe (textes)", hauteur=220)
    g_vues = barres([v.split(" · ")[0] + " · " + v.split(" · ")[1][:18] for v in TB.VUES],
                    [("paires dans un groupe d'au moins 2 paires (%)",
                      [100 * pv[v]["paires_groupees"] / pv[v]["paires"] if pv[v]["paires"] else 0 for v in TB.VUES],
                      "var(--s1)")],
                    "Part des paires qui partagent leur contenu exact avec une autre paire, par vue (M-59)",
                    fmt=lambda v: f"{v:.0f} %", hauteur=220)
    rp = pt["repartition"]
    g_textes = barres(list(rp), [("textes", list(rp.values()), "var(--s2)")],
                      "Dans combien de groupes entre chaque texte ?", hauteur=220)
    pp = o["proche_en_proche_toutes"]
    lignes_formes = "".join(
        f"<tr><th>{E(NOMS_FORMES[f])} <span class='sch'>{E(SCHEMA[f])}</span></th><td class='n'>{pf[f]['paires']:,}</td>"
        f"<td class='n'>{pf[f]['groupes']:,}</td><td class='n'>{pf[f]['paires_groupees']:,}"
        f" ({100 * pf[f]['paires_groupees'] / pf[f]['paires']:.0f} %)</td><td class='n'>{pf[f]['plus_grand_groupe']:,}</td>"
        f"<td class='n'>{pf[f]['proche_en_proche']['plus_grande']:,}</td></tr>" for f in formes)
    lignes_vues = "".join(
        f"<tr><th>{E(v)}</th><td class='n'>{pv[v]['paires']:,}</td><td class='n'>{pv[v]['groupes']:,}</td>"
        f"<td class='n'>{pv[v]['paires_groupees']:,} ({100 * pv[v]['paires_groupees'] / max(pv[v]['paires'], 1):.0f} %)</td>"
        f"<td class='n'>{pv[v]['plus_grand_groupe_paires']:,}</td></tr>" for v in TB.VUES)
    grands = "".join(
        f"<tr><td>{E(NOMS_FORMES[z['forme']])}<br><span class='sch'>{E(SCHEMA[z['forme']])}</span></td>"
        f"<td class='ar'>{E(z['contenu'])}</td><td class='n'>{z['textes']}</td><td class='n'>{z['paires']}</td>"
        f"<td class='small'>{E(z['composition'])}<br>{E(z['vues'])}</td><td class='refs'>{E(z['refs'])}</td></tr>"
        for z in o["plus_grands"])
    multi = "".join(
        f"<tr><td class='ar'>{E(c)}</td><td class='small'>"
        f"{'<br>'.join(E(f'{NOMS_FORMES[f]} ({SCHEMA[f]}) : {n} textes') for f, n in sorted(d.items(), key=lambda z: -z[1]))}"
        f"</td></tr>" for c, d in o["plusieurs_formes"]["exemples"])
    branches = "".join(f"<div class='br'><div class='small'>{E(NOMS_FORMES[b['forme']])} "
                       f"<span class='sch'>{E(SCHEMA[b['forme']])}</span></div><ul>{_branche(b)}</ul></div>"
                       for b in o["branches"])
    sa = o["sans_ancre"]
    g_ancre = barres([v.split(" · ")[0] + " · " + v.split(" · ")[1][:18] for v in TB.VUES],
                     [("paires dont la partie commune n'a que des mots surveillés (%)",
                       [100 * sa["par_vue"][v][0] / max(sa["par_vue"][v][1], 1) for v in TB.VUES], "var(--s2)")],
                     "Part des paires dont la partie commune n'a que des mots surveillés, par vue (M-59)",
                     fmt=lambda v: f"{v:.0f} %", hauteur=220)
    lignes_sa = "".join(f"<tr><td>{E(NOMS_FORMES[f])} <span class='sch'>{E(SCHEMA[f])}</span></td><td class='ar'>{E(c)}</td>"
                        f"<td class='n'>{t}</td><td class='n'>{n}</td></tr>" for f, c, t, n in sa["grands"])
    par_prof = " ; ".join(f"profondeur {k} : {v:,}" for k, v in em["par_profondeur"].items())
    corps = f"""
<style>.ex{{border-left:3px solid var(--s1);padding:4px 10px;margin:8px 0}}.ex .t{{font-size:19px;line-height:1.9}}
mark{{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}}
.trois{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}}.cmp td{{max-width:420px}}
.sch{{font-family:monospace;font-size:13px}}.br{{border-top:1px solid var(--line);padding:6px 0}}.br ul{{margin:2px 0}}
.br li{{margin:3px 0}}.avis{{border:1px solid var(--line);border-radius:8px;padding:4px 16px 10px;background:var(--soft);margin:14px 0}}
.lect li{{margin:6px 0}}</style>
<h1>Classer par la forme et par le contenu</h1>
<p>M-60, exploratoire (rien ne change dans le calcul). Votre critère : <b>les paires dont la partie commune est faite des
mêmes mots, à la même place, sont classées ensemble</b> ; deux paires de même forme mais de contenu différent ne le sont
pas. On le mesure sur les {o['paires']:,} paires des segments souples (table de M-58). Le contenu d'une paire est sa partie
commune (ses blocs de mots identiques, M-58), écrite mot pour mot ; la clé du groupe est la forme et ce contenu.</p>

<h2>1. Ce que voulait dire la remarque de M-59</h2>
<p>Les familles d'aujourd'hui sont construites <b>de proche en proche</b> : si A est relié à B, et B à C, alors A, B et C
sont dans la même famille, même si A et C ne partagent rien. C'est juste pour « un même texte qui varie ». Avec les paires
qui partagent seulement une partie, ce n'est plus juste : un texte partage une partie avec un texte et une autre partie
avec un autre, et la chaîne finit par tout relier. Votre critère ne fait pas de chaîne : un groupe = un contenu.</p>
{_exemple(o)}

<h2>2. La différence, forme par forme</h2>
{g_cmp}
<p>Sur toutes les paires qui ont une partie commune ({gr['paires_avec_contenu']:,}), le proche en proche relie
{pp['textes']:,} textes et sa plus grande partie en compte <b>{pp['plus_grande']:,}</b>. Par contenu, le plus grand groupe
compte <b>{gr['plus_grand_groupe_textes']:,}</b> textes.</p>
<div class='wrap'><table><tr><th>forme</th><th>paires</th><th>groupes (contenus différents)</th><th>paires dans un groupe
d'au moins 2 paires</th><th>plus grand groupe (textes)</th><th>de proche en proche : plus grande partie (textes)</th></tr>
{lignes_formes}</table></div>
{g_textes}
<p>Un texte entre en moyenne dans plusieurs groupes (médiane {pt['mediane']}, au plus {pt['max']}) ; {pt['un_seul_groupe']:,}
textes sur {pt['textes']:,} n'en ont qu'un. C'est ce qui fait la chaîne quand on relie de proche en proche ; par contenu,
ce n'est plus un problème : le texte est simplement rangé dans chacun de ses groupes.</p>

<h2>3. Les groupes</h2>
<p>{gr['groupes']:,} groupes (contenus différents). {gr['groupes_de_2_paires_ou_plus']:,} ont au moins 2 paires ; ils
rassemblent {gr['paires_dans_un_groupe_de_2_paires_ou_plus']:,} paires
({100 * gr['paires_dans_un_groupe_de_2_paires_ou_plus'] / gr['paires_avec_contenu']:.0f} %). Les autres sont des paires dont
la partie commune n'appartient qu'à elles.</p>
{g_tailles}{g_tailles_p}

<h2>4. Les groupes dans les vues proposées (M-59)</h2>
{g_vues}
<div class='wrap'><table><tr><th>vue</th><th>paires</th><th>groupes</th><th>paires dans un groupe d'au moins 2 paires</th>
<th>plus grand groupe (paires)</th></tr>{lignes_vues}</table></div>

<h2>5. Le même contenu sous plusieurs formes</h2>
<p>{o['plusieurs_formes']['sous_2_formes_ou_plus']:,} contenus sur {o['plusieurs_formes']['contenus']:,} se trouvent sous
au moins deux formes (par exemple au début d'un texte dans une paire, au milieu dans une autre). Les plus fréquents :</p>
<div class='wrap'><table><tr><th>contenu</th><th>formes (textes)</th></tr>{multi}</table></div>

<h2>6. L'emboîtement : les groupes forment des arbres</h2>
<p>Parmi les {em['groupes_continus']:,} groupes à partie continue (début, fin, milieu), <b>{em['avec_parent']:,}</b> ont un
parent : un autre groupe de même forme dont le contenu est plus court du côté fixe (même fin pour « l'ouverture change »,
même début pour « la clôture change », contenu inclus pour le milieu). Profondeur au plus {em['profondeur_max']}
({E(par_prof)}). C'est l'arbre du dégradé (M-41, fondu dans M-49) : on part de la partie la plus courte, et chaque branche
l'allonge. Les plus grandes branches :</p>
{branches}

<h2>7. Les groupes dont la partie commune n'a que des mots surveillés</h2>
<p>Ajouté après lecture des premiers résultats. Un mot surveillé est un mot sans racine dans l'annotation, ou présent
dans au moins 2 % des textes (M-16 : و, مَا, لَا, ٱللَّه, كَان, ٱلْأَرْض…). <b>{sa['groupes']:,}</b> groupes ont une partie
commune faite seulement de ces mots ({sa['paires']:,} paires). Ce sont eux, les plus grands groupes ; le plus grand
groupe dont la partie a un mot non surveillé compte {sa['plus_grand_ancre']} textes.</p>
{g_ancre}
<div class='wrap'><table><tr><th>forme</th><th>partie commune</th><th>textes</th><th>paires</th></tr>{lignes_sa}</table></div>

<h2>8. Les plus grands groupes</h2>
<p class='small'>Tous les groupes sont dans <code>tables/contenus_groupes.csv</code>.</p>
<div class='wrap'><table><tr><th>forme</th><th>partie commune</th><th>textes</th><th>paires</th><th>composition, vues</th>
<th>références (12 au plus)</th></tr>{grands}</table></div>
"""
    return page("Forme et contenu", corps + avis(o))


def avis(o: dict) -> str:
    """L'avis donné à l'auteur après lecture des résultats (JOURNAL M-60)."""
    gr, pp, pt, em, sa = o["groupes"], o["proche_en_proche_toutes"], o["par_texte"], o["emboitement"], o["sans_ancre"]
    v4 = sa["par_vue"][TB.VUES[3]]
    v2 = sa["par_vue"][TB.VUES[1]]
    return f"""
<h2>9. Avis et décisions</h2>
<div class='avis'>
<p><b>Votre critère tient, et ma remarque de M-59 ne le visait pas.</b> Elle visait le proche en proche : sur toutes les
paires, il fait une seule partie de {pp['plus_grande']:,} textes sur {pp['textes']:,}. Par la forme et le contenu, rien ne
se colle : le plus grand groupe a {gr['plus_grand_groupe_textes']} textes, la moitié des groupes en ont 2.</p>
<p><b>Ce que votre critère classe, ce sont des parties, et les paires qui les partagent.</b> Un texte entre dans
{pt['mediane']:.0f} groupes en médiane : il porte plusieurs parties communes, et il est rangé dans chacune. Ce n'est pas un
défaut, c'est ce qui le distingue d'une famille.</p>
<p><b>Deux ensembles, deux relations.</b> La <b>famille</b> (de proche en proche) reste juste pour « un même texte qui
varie » (vue 1) : chaque lien couvre au moins la moitié du texte. Le <b>groupe</b> (forme + contenu) classe toutes les
paires, et il porte le nom de sa partie commune. Les deux se lisent ensemble : chaque paire a son groupe ; celles de la
vue 1 font en plus les familles.</p>
<p><b>Les groupes s'emboîtent</b> ({em['avec_parent']:,} sur {em['groupes_continus']:,} ont un parent ; profondeur au plus
{em['profondeur_max']}). Par exemple, dans « la clôture change » : <bdi class='ar'>و</bdi>, puis
<bdi class='ar'>و مَا</bdi>, puis <bdi class='ar'>و مَا كَان</bdi>, puis <bdi class='ar'>و مَا كَان ٱللَّه</bdi>. C'est la fiche commune de M-49 et le remaniement en attente « unifier cadres et
أجزاء » : une partie fixe, ses prolongements, puis ses cases. Votre critère est le pivot qui manquait pour le faire.</p>
<p><b>Une limite à marquer, pas à filtrer</b> : les plus grands groupes ont une partie faite seulement de mots surveillés
(<bdi class='ar'>و مَا</bdi>, <bdi class='ar'>و لَا</bdi>, <bdi class='ar'>و ٱللَّه</bdi>…). La vue « à vérifier » en est
faite à {100 * v4[0] / v4[1]:.0f} % ({v4[0]:,} paires sur {v4[1]:,}), la vue 2 à {100 * v2[0] / v2[1]:.0f} %. C'est
l'explication de vos incertains : quand la partie commune n'est qu'une ouverture de petits mots, le contenu ne dit
presque rien. Dans l'arbre, ces groupes sont des troncs ; ce qui distingue les textes vient dans les branches.</p>
<p><b>La typologie se lit alors en six questions</b> : la forme (ligne), la composition (colonne), <b>le contenu (le
groupe, sa place dans l'arbre)</b>, les trous, les natures, la portée. Une paire s'écrit : <i>forme · composition |
partie commune | trous et natures | portée → relation</i>.</p>
<p><b>Décisions proposées</b> (A_TRANCHER, M-60) : (1) le contenu devient le niveau qui suit la case : chaque paire est
rangée dans le groupe de sa partie commune, sans proche en proche ; (2) les groupes rangés en arbres, comme fiche commune
de M-49 ; (3) une marque « partie sans mot ancré » pour les groupes faits seulement de mots surveillés ; et M-59 (2) se
précise : les familles de proche en proche, seulement sur la vue 1.</p></div>"""

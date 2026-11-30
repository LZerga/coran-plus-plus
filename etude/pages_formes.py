"""Page « Revoir la typologie » (JOURNAL M-57) : la forme de ce que les paires partagent, vos jugements relus, une
proposition à discuter."""

from __future__ import annotations

import random

from . import formes as FM
from . import typologie as TY
from .calcul_formes import BANDES
from .pages import E, barres, page
from .typologie_exemples import marquer

GRAINE = 20261201
SCHEMAS = {"cadre x ▢ y": "les deux bords sont communs, un trou au milieu",
           "chaîne x ▢ y ▢ z": "les deux bords sont communs, plusieurs trous",
           "début commun x ▢": "le début est commun, la fin change (la clôture change)",
           "fin commune ▢ y": "la fin est commune, le début change (l'ouverture change)",
           "milieu ▢ x ▢": "une partie commune au milieu, les deux bords changent",
           "croisée": "les parties communes ne sont pas dans le même ordre",
           "sans partie commune": "aucune partie commune (paires trouvées par bases ou par racines, ou un seul petit mot isolé en commun)"}


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def taux(noms: list[str], tab: dict, titre: str) -> str:
    """Part de « oui » parmi vos réponses tranchées (point) et marge de Wilson (trait), avec le nombre de paires."""
    noms = [n for n in noms if tab.get(n, {}).get("paires")]
    W, top, lh, left, right = 660, 30, 30, 250, 60
    H = top + lh * len(noms) + 26
    x = lambda v: left + (W - left - right) * v  # noqa: E731
    out = [f"<svg class='chart' width='{W}' height='{H}' role='img' aria-label='{E(titre)}' viewBox='0 0 {W} {H}'>",
           f"<text class='t' x='0' y='14'>{E(titre)}</text>"]
    bas = top + lh * len(noms)
    for v in (0, .25, .5, .75, 1):
        out.append(f"<line x1='{x(v):.1f}' x2='{x(v):.1f}' y1='{top - 4}' y2='{bas}' style='stroke:var(--line)'/>"
                   f"<text x='{x(v):.1f}' y='{bas + 14}' text-anchor='middle'>{100 * v:.0f} %</text>")
    for i, n in enumerate(noms):
        t = tab[n]
        y = top + lh * i + lh / 2
        out.append(f"<text x='0' y='{y + 4:.1f}'>{E(n)}</text>")
        out.append(f"<text x='{W - 4}' y='{y + 4:.1f}' text-anchor='end' class='small'>{t['oui'] + t['non']} tranchées</text>")
        p = t["part_oui"]
        if p is None:
            continue
        a, b = t["wilson"]
        col = "var(--s3)" if p >= .8 else "var(--s1)" if p >= .6 else "var(--s2)"
        out.append(f"<line x1='{x(a):.1f}' x2='{x(b):.1f}' y1='{y:.1f}' y2='{y:.1f}' style='stroke:{col};stroke-width:3;stroke-linecap:round'/>"
                   f"<circle cx='{x(p):.1f}' cy='{y:.1f}' r='6' style='fill:{col};stroke:var(--bg);stroke-width:2'>"
                   f"<title>{E(n)} · {100 * p:.0f} % (marge {100 * a:.0f}–{100 * b:.0f} %) · {t['incertain']} incertains</title></circle>"
                   f"<text x='{x(p):.1f}' y='{y - 9:.1f}' text-anchor='middle' class='t'>{100 * p:.0f} %</text>")
    out.append("</svg>")
    return f"<div class='wrap'>{''.join(out)}</div>"


def chaleur(m: dict[str, dict[str, int]], cols: list[str], titre: str, noms_lignes=None) -> str:
    """Tableau croisé ; chaque case teintée selon sa part dans la ligne."""
    tete = "".join(f"<th>{E(c)}</th>" for c in cols)
    lignes = []
    for l, row in m.items():
        tot = sum(row.values()) or 1
        cases = "".join(
            f"<td class='n' style='background:color-mix(in srgb, var(--s1) {min(85, 100 * v / tot):.0f}%, transparent)'>"
            f"{v:,}</td>" if v else "<td class='n small'>·</td>" for v in (row.get(c, 0) for c in cols))
        lignes.append(f"<tr><th>{E((noms_lignes or {}).get(l, l))}</th>{cases}<td class='n'><b>{tot:,}</b></td></tr>")
    return (f"<p class='small'><b>{E(titre)}</b> (la teinte suit la part de chaque case dans sa ligne)</p>"
            f"<div class='wrap'><table><tr><th></th>{tete}<th>total</th></tr>{''.join(lignes)}</table></div>")


def _paire(x: dict) -> str:
    ta, tb = marquer(x["texte_a"].split(), x["texte_b"].split())
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div></div>")


def page_revue(o: dict, ex: dict) -> str:
    rng = random.Random(GRAINE)
    tf = o["type_forme"]
    tot_f = {f: sum(tf[t][f] for t in tf) for f in FM.FORMES}
    g_formes = barres([f.split(" ")[0] if f != "sans partie commune" else "sans" for f in FM.FORMES],
                      [("paires", [tot_f[f] for f in FM.FORMES], "var(--s1)")],
                      "Les 29 443 paires selon la forme de ce qu'elles partagent")
    B = tf["B"]
    g_b = barres(["début commun", "fin commune", "milieu", "cadre", "chaîne", "croisée"],
                 [("paires B", [B["début commun x ▢"], B["fin commune ▢ y"], B["milieu ▢ x ▢"], B["cadre x ▢ y"],
                                B["chaîne x ▢ y ▢ z"], B["croisée"]], "var(--s3)")],
                 "Le type B (formule partagée) par place")
    tc, tl = o["type_continuite"], o["type_plus_long"]
    types = [t for t in TY.TYPES if t in tc]
    g_cont = barres(types, [(c, [100 * tc[t][c] / max(1, sum(tc[t].values())) for t in types], col)
                            for c, col in zip(FM.CONTINUITE, ("var(--s3)", "var(--s1)", "var(--s2)"))],
                    "Continu ou discontinu : part des paires de chaque type (%)")
    g_long = barres(types, [(c, [100 * tl[t][c] / max(1, sum(tl[t].values())) for t in types], col)
                            for c, col in zip(FM.TAILLES, ("var(--grey)", "var(--s1)", "var(--s3)"))],
                    "Le plus long bloc commun : part des paires de chaque type (%)")
    cad = o["cadres"]
    g_cad = barres(["1 type", "2 types", "3 types", "4 types", "5 types ou plus"],
                   [("cadres", [cad["nombre_de_types"][str(k)] for k in range(1, 6)], "var(--s1)")],
                   f"Les {cad['retenus']} cadres « x … y » ancrés partagés par au moins {cad['paires_min']} paires : "
                   f"dans combien de types ?")
    xy = cad["par_xy"]
    g_xy = barres(list(xy), [("types en moyenne", [xy[k]["types_moyens"] for k in xy], "var(--s3)")],
                  "Nombre moyen de types traversés, selon x et y (mot ou جزء)", fmt=lambda v: f"{v:.1f}",
                  notes=[f"{xy[k]['cadres']} cadres" for k in xy])
    fq = o["forme_quantite"]
    g_q = barres(list(BANDES), [(f.split(" ")[0], [fq[f][b] for b in BANDES], col) for f, col in
                                zip(("début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢", "cadre x ▢ y"),
                                    ("var(--s1)", "var(--s3)", "var(--s2)", "var(--grey)"))],
                 "Part des mots identiques, selon la forme (paires) : une pente, pas de marche à 50 %", hauteur=220)
    J = o["jugements"]
    jq = taux(list(BANDES), J["quantite"], "Vos « oui » selon la part des mots identiques")
    X = o["jugements_croises"]
    cm = X["continuite × moitie"]
    jcm = taux(list(cm), cm, "Vos « oui » : continu ou discontinu, au-dessus ou en dessous de la moitié")
    pm = X["plus_long × moitie"]
    jpm = taux(list(pm), pm, "Vos « oui » : le plus long bloc, au-dessus ou en dessous de la moitié")
    jf = taux(list(FM.FORMES), J["forme"], "Vos « oui » selon la forme")
    fm = X["forme × moitie"]
    jfm = taux([k for k in fm if fm[k]["paires"] >= 5], fm, "Vos « oui » : la forme, au-dessus ou en dessous de la moitié (5 paires ou plus)")
    ab = {FM.TROUS[0]: "vide d'un côté", FM.TROUS[1]: "un mot pour un mot", FM.TROUS[2]: "inégal", "—": "croisée (pas de trous lisibles)"}
    court = lambda s: " + ".join(ab.get(x, x) for x in s.split(" + "))  # noqa: E731
    sortes = o["sortes_trous"]
    tt = {t: {court(k): v for k, v in o["type_trous"][t].items()} for t in o["type_trous"]}
    tab_trous = chaleur(tt, [court(s) for s in sortes], "Types actuels × ce que contiennent leurs trous (paires)", TY.NOMS_TYPES)
    jt = {court(k): v for k, v in o["jugements"]["trous"].items()}
    j_trous = taux(list(jt), jt, "Vos « oui » selon ce que contiennent les trous")
    a3 = o["type_trous"]["A3"]
    a3_inegal, a3_vide = a3.get(FM.TROUS[2], 0), a3.get(FM.TROUS[0], 0)
    ex_a3 = "".join(_paire(x) for x in rng.sample(ex["par_type_forme"].get(("trous", "A3", FM.TROUS[2]), []), 2))
    nat = o["natures"]
    groupes_nat = [("تشابه", FM.NATURES_FINES[:4]), ("اختلاف", FM.NATURES_FINES[4:7]), ("ajout ou retrait", FM.NATURES_FINES[7:10]),
                   ("déplacement", FM.NATURES_FINES[10:])]
    nat_rows = "".join(f"<tr><td>{E(g)}</td><td>{E(n)}</td><td class='n'>{nat[n]:,}</td></tr>" for g, ns in groupes_nat for n in ns)

    def un(t, f):
        xs = ex["par_type_forme"].get((t, f), [])
        return _paire(rng.choice(xs)) if xs else "<p class='small'>aucune</p>"

    exemples_b = "".join(f"<h3 class='small'>B · {E(f)}</h3>{un('B', f)}" for f in ("début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢"))
    exemples_d = f"<h3 class='small'>D (partage faible) · cadre x ▢ y</h3>{un('D', 'cadre x ▢ y')}"
    exemples_a3 = "".join(f"<h3 class='small'>A3 · {E(f)}</h3>{un('A3', f)}" for f in ("début commun x ▢", "fin commune ▢ y", "cadre x ▢ y"))
    cad_ex = []
    for c in ex["cadres"][:6]:
        ts = " · ".join(f"{t} {n}" for t, n in sorted(c["types"].items(), key=lambda kv: TY.TYPES.index(kv[0])))
        pa = "".join(f"<h3 class='small'>{E(t)}</h3>{_paire(x)}" for t, x in
                     sorted(c["exemples"].items(), key=lambda kv: TY.TYPES.index(kv[0]))[:3])
        cad_ex.append(f"<details class='fiche'><summary><bdi class='ar' style='font-size:19px'>{E(c['cadre'])}</bdi> "
                      f"<span class='small'>— {E(c['xy'])} ; {c['paires']} paires ; types : {E(ts)}</span></summary>"
                      f"<div class='corps'>{pa}</div></details>")
    corresp = "".join(
        f"<tr><th>{E(TY.NOMS_TYPES[t])}</th><td>{E(', '.join(f'{f.split(chr(32))[0]} {v:,}' for f, v in sorted(tf[t].items(), key=lambda kv: -kv[1]) if v)[:160])}</td></tr>"
        for t in TY.TYPES if t in tf)
    corps = f"""
<style>.ex{{border-left:3px solid var(--s1);padding:4px 10px;margin:8px 0}}.ex .t{{font-size:19px;line-height:1.9}}
mark{{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}}
.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}.fiche .corps{{padding:2px 0 8px 18px}}
.cle{{border:1px solid var(--line);border-radius:8px;padding:6px 16px;background:var(--soft)}}
.prop{{border:1.5px dashed var(--s3);border-radius:8px;padding:4px 16px 10px;margin-top:16px}}
.sch{{font-family:monospace;font-size:15px;white-space:nowrap}}</style>
<h1>Revoir la typologie : la forme de ce que les paires partagent</h1>
<p>M-57, exploratoire. Vos intuitions : le seuil « la moitié des mots » et le « partage faible » cachent des choses ; un
cadre « x … y » parcourt les types ; le continu et le discontinu, le mot et le جزء, la place (début, fin, milieu) comptent
peut-être plus. Pour les éprouver, chacune des 29 443 paires (segments souples) est réalignée par le comparateur ; ses
mots identiques alignés forment des <b>blocs communs</b> (un bloc d'un mot : un <b>mot</b> ; de 2 : un <b>جزء court</b> ;
de 3 ou plus : une <b>formule</b>, seuil validé en M-48 bis). Un petit mot surveillé isolé (و, ٱللَّه…) ne compte comme
partie commune que s'il tient un bord : ailleurs, c'est le plus souvent un appariement de hasard (M-39). Puis vos
290 jugements à l'aveugle (M-31, M-47, M-48 bis, M-50) sont relus selon ces dimensions. <b>Rien ne change dans le
classement</b> tant que vous n'avez pas décidé.</p>
<div class='cle'><h2>Ce que la revue montre</h2><ol>
<li><b>La forme traverse les types.</b> B se range par place, comme A : début commun {B['début commun x ▢']:,}, milieu
{B['milieu ▢ x ▢']:,}, fin commune {B['fin commune ▢ y']:,}. La forme « x ▢ y » se trouve en A1, A3, A4, B, C et D, dont
{tf['D']['cadre x ▢ y']:,} paires du « partage faible ».</li>
<li><b>Un même cadre traverse les types.</b> Sur {cad['retenus']} cadres « x … y » ancrés partagés par au moins
{cad['paires_min']} paires, {sum(cad['nombre_de_types'][str(k)] for k in range(2, 6))} se retrouvent dans au moins deux
types, {sum(cad['nombre_de_types'][str(k)] for k in range(3, 6))} dans trois ou plus. Plus x et y sont courts, plus le cadre
traverse : {xy['mot … mot']['types_moyens']:.1f} types en moyenne quand x et y sont des mots, {xy['جزء … جزء']['types_moyens']:.1f}
quand ce sont des أجزاء.</li>
<li><b>La moitié est une pente, pas une frontière.</b> Vos « oui » montent régulièrement avec la part des mots identiques :
{', '.join(_pc(J['quantite'][b]['part_oui']) for b in BANDES)} (de moins de 30 % à 70 % et plus) ; pas de marche à 50 %.</li>
<li><b>Ce qui compte d'abord, c'est le continu.</b> Un seul bloc commun : {_pc(cm['1 bloc · au moins la moitié identique']['part_oui'])}
de « oui » au-dessus de la moitié, {_pc(cm['1 bloc · moins de la moitié']['part_oui'])} en dessous : la moitié n'y change rien.
Un partage coupé en deux blocs : {_pc(cm['2 blocs · au moins la moitié identique']['part_oui'])} au-dessus,
<b>{_pc(cm['2 blocs · moins de la moitié']['part_oui'])}</b> en dessous. Une formule (3 mots ou plus) :
{_pc(pm['جزء de 3 + · au moins la moitié identique']['part_oui'])} et {_pc(pm['جزء de 3 + · moins de la moitié']['part_oui'])}.
La moitié ne sépare vraiment que les paires dont le partage est coupé en petits morceaux.</li>
<li><b>A3 « ajout ou retrait » n'est le plus souvent pas un ajout.</b> Sur {sum(a3.values()):,} paires A3, {a3_vide:,}
seulement ont des trous vides d'un côté (un vrai ajout ou retrait) ; <b>{a3_inegal:,}</b> ont un trou rempli des deux
côtés, de longueurs inégales (un mot contre deux, par exemple) : le comparateur ne sait nommer « remplacement » qu'un mot
contre un mot, et compte le reste en ajouts et retraits. Ce sont surtout des clôtures qui changent, comme en A2.</li>
<li><b>La place compte.</b> Une fin commune (« ▢ y », la clôture partagée) : {_pc(J['forme']['fin commune ▢ y']['part_oui'])} de « oui »
({J['forme']['fin commune ▢ y']['oui']} sur {J['forme']['fin commune ▢ y']['oui'] + J['forme']['fin commune ▢ y']['non']}) ; un début commun :
{_pc(J['forme']['début commun x ▢']['part_oui'])}, avec beaucoup d'incertains ({J['forme']['début commun x ▢']['incertain']} sur
{J['forme']['début commun x ▢']['paires']}) ; l'ordre changé (croisée) : {_pc(J['forme']['croisée']['part_oui'])}.</li>
</ol><p class='small'>Prudence : vos 290 paires ont été tirées par groupes, pour d'autres questions ; elles décrivent vos
jugements, pas le Coran entier. Les dimensions sont liées entre elles ; certaines cases ont peu de paires (la marge le dit).</p></div>

<h2>1. La forme de ce qui est commun</h2>
<p>Sept formes, lues sur l'alignement (x, y, z : des parties communes ; ▢ : un trou, ce qui change) :</p>
<div class='wrap'><table><tr><th>forme</th><th>ce qu'elle dit</th><th>paires</th></tr>
{''.join(f"<tr><td class='sch'>{E(f)}</td><td>{E(SCHEMAS[f])}</td><td class='n'>{tot_f[f]:,}</td></tr>" for f in FM.FORMES)}</table></div>
{g_formes}
{chaleur({t: tf[t] for t in TY.TYPES if t in tf}, list(FM.FORMES), "Types actuels × formes (paires)", TY.NOMS_TYPES)}
<p>Lecture : A1, A2 et A6 ont chacun une seule forme (le cadre, le début commun, la fin commune) ; A3 et A4 se
répartissent selon la place ; B, C et D couvrent toutes les formes.</p>
{g_b}{exemples_b}
<p>Le « partage faible » contient des cadres complets, les deux bords communs :</p>{exemples_d}
<p>A3 (ajout ou retrait) se range aussi par place :</p>{exemples_a3}

<h2>2. Continu et discontinu, mot et جزء</h2>
<p>Le <b>continu</b> : un seul bloc commun ; le <b>discontinu</b> : plusieurs blocs, séparés par des trous. Le plus long
bloc dit si la paire tient par un mot, un جزء court ou une formule.</p>
{g_cont}{g_long}

<h2>2 bis. Ce que contient chaque trou</h2>
<p>Chaque trou est lu des deux côtés : <b>vide d'un côté</b> (un vrai ajout ou retrait), <b>un mot pour un mot</b>, ou
<b>inégal</b> (plusieurs mots d'un côté, un ou plusieurs de l'autre). Cette lecture ne dépend pas de la façon dont le
comparateur nomme ses opérations.</p>
{tab_trous}
<p>Deux paires A3 aux trous inégaux (tirées au hasard) :</p>{ex_a3}
{j_trous}

<h2>3. Un cadre « x … y » traverse les types</h2>
<p>Pour chaque cadre ancré (x ou y porte un mot non surveillé ; M-34), les paires dont les deux textes le portent, remplis
autrement, et le type de chacune. Le type actuel range ces paires selon la quantité qu'elles partagent par ailleurs ; le
cadre, lui, reste le même.</p>
{g_cad}{g_xy}
<p class='small'>Les cadres qui traversent le plus de types (ouvrir pour voir une paire de chaque type) :</p>
{''.join(cad_ex)}

<h2>4. La moitié des mots : une mesure, pas une frontière</h2>
{g_q}{jq}{jcm}{jpm}

<h2>5. Vos jugements, relus par forme</h2>
{jf}{jfm}

<h2>6. La nature des changements, plus fine</h2>
<p>Paires qui ont au moins un changement de chaque nature (une paire peut en avoir plusieurs). La nature « une lettre ou
un pronom » est coupée en deux ; « autre racine » est coupée selon que les mots ont une racine ou non (mot sans racine :
particule, pronom, nom propre) ; l'ajout et le déplacement selon qu'ils portent sur un mot ou sur plusieurs (un جزء).</p>
<div class='wrap'><table><tr><th>groupe</th><th>nature</th><th>paires</th></tr>{nat_rows}</table></div>

<section class='prop'><h2>Proposition à discuter : décrire chaque paire par ce qui est fixe et ce qui varie</h2>
<p>Au lieu de seuils, trois questions, qui rejoignent le second moteur (M-49 : la partie fixe, puis chaque case) :</p>
<ol>
<li><b>Où est la partie commune ?</b> La forme : cadre « x ▢ y », chaîne « x ▢ y ▢ z », début commun « x ▢ » (la clôture
change), fin commune « ▢ y » (l'ouverture change), milieu « ▢ x ▢ », croisée.</li>
<li><b>De quoi est-elle faite ?</b> Continue (un bloc) ou discontinue (plusieurs) ; son plus long bloc : un mot, un جزء
court (2 mots), une formule (3 mots ou plus). Pour un cadre : x et y, chacun mot ou جزء.</li>
<li><b>Que contient chaque trou, et que change-t-il ?</b> Son remplissage des deux côtés (vide d'un côté, un mot pour un
mot, inégal : section 2 bis), puis la nature, plus fine (section 6) : تشابه (même base : une lettre en plus, un pronom en
plus, un autre pronom ; même racine : une autre صيغة), اختلاف (autre racine ; un mot à racine contre un mot sans racine ;
deux mots sans racine), ajout ou retrait (d'une particule, d'un mot à racine, d'un جزء), déplacement (d'un mot, d'un
جزء).</li>
</ol>
<p>La <b>quantité</b> (part des mots identiques) reste une mesure, montrée par bandes ; elle ne définit plus un type. Une
écriture courte résume la forme, dans l'ordre de lecture : par exemple <span class='sch'>J ▢ m ▢</span> (un جزء au début,
un trou, un mot commun, un trou à la fin). Les plus fréquentes : {', '.join(f"<span class='sch'>{E(s)}</span> {n:,}" for s, n in o['signatures'][:8])}.</p>
<p>Ce que deviennent les types actuels (formes de leurs paires) :</p>
<div class='wrap'><table>{corresp}</table></div>
<h3>À trancher</h3><ol>
<li>La forme devient-elle le premier axe, à la place du seuil de la moitié ?</li>
<li>Le deuxième axe : continu / discontinu, et mot / جزء court / formule ?</li>
<li>La quantité seulement comme mesure ? Et les vues de paires (variation, partage) : garder la moitié comme réglage
d'affichage, ou les ranger par forme et continuité ?</li>
<li>Les natures plus fines (12, en quatre groupes) vous conviennent-elles ? Et le remplissage de chaque trou (vide d'un
côté, un mot pour un mot, inégal) à la place de « ajout ou retrait » comme type ?</li>
<li>Un petit mot surveillé isolé (و, ٱللَّه) ne compte comme partie commune que s'il tient un bord : d'accord ?</li>
</ol></section>"""
    return page("Revoir la typologie", corps)

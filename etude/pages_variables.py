"""La page de l'essai de la répétition (JOURNAL M-71) : les textes qui ont une unité répétée, contre le hasard ; les
paires écrites avec des variables, par relation et par variante ; les motifs ; les unités les plus répétées ; vos
jugements."""

from __future__ import annotations

import html
import math

from . import pages
from .variables import NOMS_VARIANTES, RELATIONS, TEXTE, VARIANTES

E = html.escape
COURT = {"une fois / répétée": "une fois / répétée", "répétée des deux côtés, pas autant": "pas autant",
         "répétée d'un côté, absente de l'autre": "absente de l'autre", "même structure": "même structure",
         "prise dans une unité plus longue": "dans une plus longue"}
COUL = {"a": "var(--s1)", "b": "var(--s3)", "c": "var(--s2)"}
UNITES = 30
EXEMPLES = 8


def _n(v) -> str:
    return f"{v:,}".replace(",", " ")


def ar(t: str, taille: int = 16) -> str:
    return f"<bdi class='ar' style='font-size:{taille}px'>{E(t)}</bdi>"


def graphe_textes(s: dict) -> str:
    t = s["textes_avec_unite"]
    cats = [NOMS_VARIANTES[v] for v in VARIANTES]
    notes = [" · ".join(f"{h} : {'au-dessus' if t[v]['observe'] > t[v][h]['max'] else 'dans le hasard'}"
                        for h in ("H1", "H2")) for v in VARIANTES]
    return pages.barres(cats, [("textes du Coran", [t[v]["observe"] for v in VARIANTES], "var(--s1)"),
                               ("H1 : mots mélangés dans chaque texte", [t[v]["H1"]["moyenne"] for v in VARIANTES],
                                "var(--s3)"),
                               ("H2 : mots mélangés entre les textes", [t[v]["H2"]["moyenne"] for v in VARIANTES],
                                "var(--grey)")],
                        "Textes qui ont au moins une unité répétée (hasard : moyenne de 20 tirages)",
                        fmt=lambda v: _n(round(v)), hauteur=240, notes=notes)


def graphe_paires(s: dict) -> str:
    cats = [COURT[r] for r in RELATIONS]
    return pages.barres(cats, [(NOMS_VARIANTES[v], [s["paires_par_classe"][v][r] for r in RELATIONS], COUL[v])
                               for v in VARIANTES],
                        "Paires par relation (une paire est rangée par sa relation la plus marquée)",
                        fmt=lambda v: _n(round(v)), hauteur=240)


def barres_unites(tu: list[dict]) -> str:
    xs = tu[:UNITES]
    if not xs:
        return ""
    m = math.log10(max(max(x["textes"], x["h1_moyen"], x["h2_moyen"]) for x in xs) + 1) or 1
    lignes = ""
    for x in xs:
        w = [100 * math.log10(v + 1) / m for v in (x["textes"], x["h1_moyen"], x["h2_moyen"])]
        barres = "".join(f"<div style='background:{c};height:7px;width:{wi:.1f}%;margin-top:2px'></div>"
                         for wi, c in zip(w, ("var(--s1)", "var(--s3)", "var(--grey)")))
        lignes += (f"<tr><td>{ar(x['unite'])}</td><td class='n'>{x['variante']}</td><td style='width:40%'>{barres}</td>"
                   f"<td class='n'>{x['textes']}</td><td class='n'>{x['h1_moyen']}</td><td class='n'>{x['h2_moyen']}</td>"
                   f"<td class='small'>{E(x['marque_h1'])}</td><td class='small'>{E(x['marque_h2'])}</td></tr>")
    return (f"<div class='wrap'><table><tr><th>unité</th><th>variante</th><th>textes du Coran (bleu) · H1 (vert) · "
            f"H2 (gris), échelle logarithmique</th><th>textes</th><th>H1</th><th>H2</th><th>marque H1</th><th>marque H2</th></tr>{lignes}"
            f"</table></div>")


def table_motifs(s: dict) -> str:
    cols = [s["motifs"][v] for v in VARIANTES]
    n = max(len(c) for c in cols)
    lignes = ""
    for i in range(n):
        lignes += "<tr>" + "".join(
            (f"<td style='font-family:monospace'>{E(c[i][0])}</td><td class='n'>{_n(c[i][1])}</td>" if i < len(c)
             else "<td></td><td></td>") for c in cols) + "</tr>"
    tete = "".join(f"<th>{E(NOMS_VARIANTES[v])}</th><th>paires</th>" for v in VARIANTES)
    return f"<div class='wrap'><table><tr>{tete}</tr>{lignes}</table></div>"


def ligne_paire(c: dict, k: int, v: str, extra: str = "") -> str:
    p = c["paires"][k]
    e = p["ecr"][v]
    ta, tb = c["T"][p["a"]], c["T"][p["b"]]
    return (f"<tr>{extra}<td class='small'>{E(e.classe)}</td>"
            f"<td>{ar(e.a)}<div class='refs'>{E(' '.join(ta.refs)[:60])}</div>"
            f"{ar(e.b)}<div class='refs'>{E(' '.join(tb.refs)[:60])}</div></td><td>{ar(e.legende, 15)}</td></tr>")


def table_jugements(s: dict, c: dict) -> str:
    rel = ("sans unité",) + RELATIONS
    lignes = ""
    for v in VARIANTES:
        j = s["jugements"][v]
        for r in rel:
            if r in j:
                x = j[r]
                lignes += (f"<tr><td>{E(NOMS_VARIANTES[v])}</td><td>{E(r)}</td><td class='n'>{x.get('oui', 0)}</td>"
                           f"<td class='n'>{x.get('non', 0)}</td><td class='n'>{x.get('incertain', 0)}</td></tr>")
    t1 = (f"<div class='wrap'><table><tr><th>variante</th><th>relation de la paire</th><th>oui</th><th>non</th>"
          f"<th>incertain</th></tr>{lignes}</table></div>")
    vus = [j for j in c["jug"] if c["paires"][j["paire"]]["ecr"]["c"].classe != "sans unité"]
    vus.sort(key=lambda j: (not (j["periode"] == "M-67" and j["num"] in (11, 30)), j["periode"], j["num"]))
    lignes = ""
    for j in vus:
        extra = (f"<td class='small'>{E(j['periode'])} n° {j['num']}<br>{E(j['reponse'])}"
                 f"{'<br><i>' + E(j['commentaire']) + '</i>' if j['commentaire'] else ''}</td>")
        e = c["paires"][j["paire"]]["ecr"]
        vmin = next((v for v in VARIANTES if e[v].classe != "sans unité"), "c")
        lignes += ligne_paire(c, j["paire"], "c", extra + f"<td class='n'>{vmin}</td>")
    t2 = (f"<div class='wrap'><table><tr><th>jugement</th><th>vue dès</th><th>relation en (c)</th><th>écriture en (c)</th>"
          f"<th>variables</th></tr>{lignes}</table></div>")
    return t1 + f"<p>Les {len(vus)} paires jugées qui ont une unité en (c) ; « vue dès » : la première variante qui la voit.</p>" + t2


def exemples(c: dict, v: str) -> str:
    out = ""
    for r in RELATIONS:
        ks = [k for k, p in enumerate(c["paires"]) if p["ecr"][v].classe == r][:EXEMPLES]
        if not ks:
            continue
        out += (f"<h3>{E(r)}</h3><div class='wrap'><table><tr><th>relation</th><th>écriture</th><th>variables</th></tr>"
                + "".join(ligne_paire(c, k, v) for k in ks) + "</table></div>")
    return out


def section_lecture(s: dict, c: dict) -> str:
    """Variante (c) : par paire contre texte par texte ; vos n° 11 et 30 de M-67."""
    lec = s["lecture"]
    g = pages.barres([COURT[r] for r in RELATIONS],
                     [("texte par texte (M-71)", [lec[TEXTE][r] for r in RELATIONS], "var(--grey)"),
                      ("par paire (M-79)", [lec["c"][r] for r in RELATIONS], "var(--s2)")],
                     "Variante (c) : paires par relation, selon la lecture", fmt=lambda v: _n(round(v)), hauteur=240)
    ex = []
    for j in c["jug"]:
        if j["periode"] == "M-67" and j["num"] in (11, 30):
            k = j["paire"]
            ex.append(ligne_paire(c, k, TEXTE, f"<td class='small'>n° {j['num']}<br>texte par texte</td>")
                      + ligne_paire(c, k, "c", f"<td class='small'>n° {j['num']}<br><b>par paire</b></td>"))
    t = (f"<div class='wrap'><table><tr><th></th><th>relation</th><th>écriture</th><th>variables</th></tr>{''.join(ex)}"
         f"</table></div>") if ex else ""
    texte = (f"<p>Votre décision (M-72 (2)) : on cherche d'abord ce qui se répète dans un texte <b>et</b> se trouve aussi "
             f"dans l'autre, puis ce qui ne se répète que dans un texte. Lu texte par texte, votre n° 30 cachait le "
             f"<bdi class='ar'>مِن دُونه</bdi> commun aux deux textes, pris dans une suite plus longue. Sur "
             f"{_n(s['paires'])} paires, la lecture par paire change l'écriture de {_n(s['lecture_ecriture_changee'])} "
             f"paires et la relation de {_n(s['lecture_changees'])}. Les comptes des textes et le hasard (plus haut) ne "
             f"changent pas : ils portent sur les textes seuls.</p>")
    return texte + g + t


def page_variables(s: dict, c: dict, tu: list[dict]) -> str:
    t = s["textes_avec_unite"]
    pc = s["paires_par_classe"]
    lignes_t = "".join(
        f"<tr><td>{E(NOMS_VARIANTES[v])}</td><td class='n'>{_n(t[v]['observe'])}</td>"
        f"<td class='n'>{t[v]['H1']['moyenne']} (max {t[v]['H1']['max']})</td>"
        f"<td class='n'>{t[v]['H2']['moyenne']} (max {t[v]['H2']['max']})</td>"
        f"<td class='n'>{_n(s['unites'][v])}</td><td class='n'>{s['unites_au_dessus'][v]}</td>"
        f"<td class='n'>{_n(s['paires'] - pc[v]['sans unité'])}</td><td class='n'>{_n(pc[v]['même structure'])}</td>"
        f"<td class='n'>{_n(pc[v]['une fois / répétée'])}</td></tr>" for v in VARIANTES)
    corps = f"""
<h1>La répétition comme structure : l'essai à trois variantes (M-71)</h1>
<p>Votre « x qui se répète dans une équation » (M-68 (5)). Dans chaque texte, une <b>unité</b> est un mot ou une suite
de mots qui y revient au moins deux fois (les plus longues d'abord, sans chevauchement). Chaque paire est réécrite avec
une lettre par unité, la même dans les deux textes : par exemple 6:12 {ar("قُل لِمَن X ٱلسَّمَٰوَٰت و ٱلْأَرْض")} et 64:1
{ar("يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض")}, X = {ar("مَا فِى")} : X une fois d'un côté, répétée de l'autre.
Trois variantes de ce qui compte comme unité : <b>(a)</b> une suite d'au moins 2 mots ; <b>(b)</b> (a) plus un mot seul
à racine (racine de l'annotation : {ar("ٱللَّه", 15)}, {ar("كَان", 15)} en ont une) ; <b>(c)</b> (b) plus un mot seul
sans racine, jamais la {ar("و", 15)} seule. Segments souples ; {_n(s['textes'])} textes distincts ;
{_n(s['paires'])} paires de la typologie. Votre choix : la variante <b>(c)</b> (M-72 (1)), lue <b>par paire</b> (M-72 (2), section plus bas). Les trois variantes restent montrées pour mémoire.</p>
<h2>En bref</h2>
<div class='wrap'><table><tr><th>variante</th><th>textes avec une unité</th><th>H1 (moyenne)</th><th>H2 (moyenne)</th>
<th>unités différentes</th><th>dont au-dessus du hasard (suite : H1 et H2 ; mot seul : H2)</th><th>paires avec une unité</th><th>même structure</th>
<th>une fois / répétée</th></tr>{lignes_t}</table></div>
<h2>Les textes qui ont une unité répétée, contre le hasard</h2>
<p>H1 : les mots mélangés à l'intérieur de chaque texte (il ne change que l'ordre : il touche les suites, pas les mots
seuls). H2 : les mots de tout le Coran mélangés entre les textes, chaque texte gardant sa longueur (il dit si un mot
revient dans un même texte plus que par sa seule fréquence). {s['tirages']} tirages, graine {s['graine']}. Une marque,
pas un filtre.</p>
{graphe_textes(s)}
<h2>Les paires, par relation</h2>
<p>Pour chaque unité, ses apparitions dans les deux textes : <b>même structure</b> (répétée des deux côtés, autant de
fois) ; <b>une fois / répétée</b> (votre a(b + c) / ab + ac) ; <b>pas autant</b> (répétée des deux côtés, pas autant) ;
<b>absente de l'autre</b> ; <b>dans une plus longue</b> (l'unité n'est plus répétée une fois les unités plus longues
placées). Une paire est « même structure » quand toutes ses unités le sont ; sinon elle est rangée par sa relation la
plus marquée (dans l'ordre de la légende). Paires sans unité : (a) {_n(pc['a']['sans unité'])}, (b)
{_n(pc['b']['sans unité'])}, (c) {_n(pc['c']['sans unité'])}. Description : aucun de ces comptes n'est présenté comme
significatif.</p>
{graphe_paires(s)}
<h2>Les motifs qui reviennent</h2>
<p>Le motif d'une paire : ses seules variables, dans l'ordre, texte A / texte B (« — » : aucune dans ce texte).</p>
{table_motifs(s)}
<h2>Les unités les plus répétées (les {UNITES} premières), contre le hasard</h2>
<p>Nombre de textes où l'unité revient au moins deux fois ; « variante » : la première qui la compte. Pour un mot seul, seul H2 est un contrôle (H1 garde les mots de chaque texte) ; « moins qu'au hasard » : sous le plus bas des tirages.</p>
{barres_unites(tu)}
<h2>La lecture par paire (M-72 (2), M-79)</h2>
{section_lecture(s, c)}
<h2>Vos jugements</h2>
<p>{s['jugements_retrouves']} de vos réponses retrouvées (M-31, M-47, M-48 bis, M-50, M-63, M-67), par variante et par
relation de la paire. n° 11 et 30 de M-67 en tête. Les échantillons n'ont pas été tirés pour cette question.</p>
{table_jugements(s, c)}
<h2>Exemples par relation, variante (b)</h2>
{exemples(c, "b")}
<p class='small'>Tables : <code>tables/variables_unites_souple.csv</code> (une unité par ligne, observé et hasard),
<code>tables/variables_paires_souple.csv</code> (les paires qui ont une unité en (c), écrites dans les trois variantes) ;
mesures : <code>tables/variables.json</code>. Description, pas d'interprétation.</p>"""
    return pages.page("La répétition comme structure (M-71)", corps)

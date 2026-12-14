"""La page du squelette (JOURNAL M-66) : ce que le squelette ajoute à la partie commune, les squelettes cherchés dans tout
le Coran contre le hasard, vos jugements par période, la table des squelettes."""

from __future__ import annotations

import html
import math

from . import pages
from .couleurs import LEGENDE
from .squelettes import PERIODES

E = html.escape
LIGNES_TABLE = 300
BARRES = 30


def _pc(t: dict) -> float:
    return 100 * t["part_oui"] if t["part_oui"] is not None else 0.0


def _note(t: dict) -> str:
    return f"{t['oui']}/{t['oui'] + t['non']}" if t["oui"] + t["non"] else "—"


def jugements(s: dict, cle: str) -> str:
    j = s["jugements"]
    cats = [p for p in PERIODES if p in j]
    en = [j[p][cle]["enrichie"] for p in cats]
    ne = [j[p][cle]["non enrichie"] for p in cats]
    notes = [f"{_note(a)} · {_note(b)}" for a, b in zip(en, ne)]
    return pages.barres(cats, [("squelette enrichi", [_pc(t) for t in en], "var(--s3)"),
                               ("non enrichi", [_pc(t) for t in ne], "var(--grey)")],
                        f"Part de « oui » parmi vos réponses tranchées ({cle}), par période",
                        fmt=lambda v: f"{v:.0f} %", hauteur=220, notes=notes)


def nuage(tab: list[dict]) -> str:
    """Chaque squelette cherché : en x le compte moyen au hasard, en y le compte observé (textes du Coran), échelles
    logarithmiques ; la diagonale est « autant qu'au hasard »."""
    xs = [x for x in tab if x["hasard_moyen"] != ""]
    if not xs:
        return ""
    W, H, G, B, HA = 560, 380, 46, 34, 14
    vmax = max(max(x["coran_textes"], x["hasard_moyen"]) for x in xs) + 1

    def lx(v: float) -> float:
        return G + (W - G - 10) * math.log10(v + 1) / math.log10(vmax + 1)

    def ly(v: float) -> float:
        return H - B - (H - B - HA) * math.log10(v + 1) / math.log10(vmax + 1)

    out = [f"<svg class='chart' viewBox='0 0 {W} {H}' style='max-width:{W}px;width:100%'>"]
    for v in (0, 1, 3, 10, 30, 100, 300, 1000):
        if v <= vmax:
            out.append(f"<line x1='{lx(v):.1f}' x2='{lx(v):.1f}' y1='{HA}' y2='{H - B}' style='stroke:var(--line)'/>"
                       f"<text x='{lx(v):.1f}' y='{H - B + 14}' text-anchor='middle'>{v}</text>"
                       f"<line x1='{G}' x2='{W - 10}' y1='{ly(v):.1f}' y2='{ly(v):.1f}' style='stroke:var(--line)'/>"
                       f"<text x='{G - 5}' y='{ly(v) + 4:.1f}' text-anchor='end'>{v}</text>")
    out.append(f"<line x1='{lx(0):.1f}' y1='{ly(0):.1f}' x2='{lx(vmax):.1f}' y2='{ly(vmax):.1f}' "
               f"style='stroke:var(--ink2);stroke-dasharray:4 3'/>")
    for x in sorted(xs, key=lambda x: x["mots_ajoutes"] > 0):
        col = "var(--s3)" if x["mots_ajoutes"] > 0 else "var(--s1)"
        out.append(f"<circle cx='{lx(x['hasard_moyen']):.1f}' cy='{ly(x['coran_textes']):.1f}' r='3' "
                   f"style='fill:{col};fill-opacity:.55'><title>{E(x['squelette'])} : {x['coran_textes']} textes, "
                   f"hasard {x['hasard_moyen']}</title></circle>")
    out.append(f"<text x='{(G + W) / 2}' y='{H - 4}' text-anchor='middle'>textes au hasard (moyenne de 20 tirages)</text>"
               f"<text x='12' y='{(H - B) / 2}' transform='rotate(-90 12 {(H - B) / 2})' text-anchor='middle'>"
               f"textes du Coran</text></svg>")
    leg = ("<span style='display:inline-block;width:10px;height:10px;background:var(--s3);margin:0 4px 0 12px'></span>"
           "le squelette ajoute des mots à la partie commune"
           "<span style='display:inline-block;width:10px;height:10px;background:var(--s1);margin:0 4px 0 12px'></span>"
           "il n'ajoute rien ; pointillé : autant qu'au hasard")
    return f"<div class='wrap'>{''.join(out)}</div><div class='small'>{leg}</div>"


def barres_coran(tab: list[dict]) -> str:
    """Les squelettes enrichis les plus portés dans le Coran : barre pleine, l'observé ; barre claire, le hasard ; longueur
    sur une échelle logarithmique (sinon le premier écrase les autres)."""
    xs = [x for x in tab if x["hasard_moyen"] != "" and x["mots_ajoutes"] > 0]
    xs = sorted(xs, key=lambda x: -x["coran_textes"])[:BARRES]
    if not xs:
        return ""
    m = math.log10(max(x["coran_textes"] for x in xs) + 1) or 1
    lignes = ""
    for x in xs:
        w1, w2 = (100 * math.log10(v + 1) / m for v in (x["coran_textes"], x["hasard_moyen"]))
        lignes += (f"<tr><td class='ar' style='font-size:16px;white-space:nowrap'>{E(x['squelette'])}</td>"
                   f"<td style='width:45%'><div style='background:var(--s3);height:9px;width:{w1:.1f}%'></div>"
                   f"<div style='background:var(--grey);height:9px;width:{w2:.1f}%;margin-top:2px'></div></td>"
                   f"<td class='n'>{x['coran_textes']}</td><td class='n'>{x['hasard_moyen']}</td>"
                   f"<td class='small'>{E(x['marque'])}</td></tr>")
    return (f"<div class='wrap'><table><tr><th>squelette</th><th>observé (vert) · hasard (gris), échelle logarithmique</th><th>textes du Coran"
            f"</th><th>au hasard</th><th>marque</th></tr>{lignes}</table></div>")


def table(tab: list[dict]) -> str:
    from . import couleurs as CL
    lignes = ""
    for x in tab[:LIGNES_TABLE]:
        ha, hb = CL.paire_html(x["texte_a"], x["texte_b"])
        lignes += (f"<tr><td class='ar' style='font-size:16px'>{E(x['squelette'])}</td><td class='n'>{x['paires']}</td>"
                   f"<td class='n'>{x['textes']}</td><td class='n'>{x['mots_ajoutes']}</td>"
                   f"<td class='n'>{x['coran_textes']}</td><td class='n'>{x['hasard_moyen']}</td>"
                   f"<td class='small'>{E(x['marque'])}</td>"
                   f"<td class='ar' style='font-size:16px'>{ha}<div class='refs'>{E(x['refs_a'][:80])}</div>"
                   f"{hb}<div class='refs'>{E(x['refs_b'][:80])}</div></td></tr>")
    return (f"<div class='wrap'><table><tr><th>squelette</th><th>paires</th><th>textes (en paire)</th><th>mots ajoutés "
            f"(au plus)</th><th>textes du Coran</th><th>au hasard</th><th>marque</th><th>une paire</th></tr>{lignes}"
            f"</table></div>")


def page_squelettes(s: dict, tab: list[dict]) -> str:
    aj = s["ajout"]
    corps = f"""
<h1>Le squelette des paires (M-66)</h1>
<p>Le <b>squelette</b> d'une paire : tous les mots identiques alignés, dans le même ordre, y compris les petits mots
isolés au milieu (<bdi class='ar' style='font-size:15px'>إِلَّا، مِن، بِمَا</bdi>…) que la partie commune laisse de
côté (M-58, point 5). « … » sépare deux blocs ; « ▢ » marque un bord ouvert (un texte continue). Exemple : 2:26 / 11:88,
partie commune <bdi class='ar' style='font-size:15px'>و مَا</bdi>, squelette
<bdi class='ar' style='font-size:15px'>و مَا … إِلَّا ▢</bdi>. Une <bdi class='ar' style='font-size:15px'>و</bdi>
isolée (un bloc d'un seul mot <bdi class='ar' style='font-size:15px'>و</bdi>) ne compte pas (M-68 (2), votre décision du
2026-12-04) : elle a été retirée de {s['waw_retiree']:,} paires ; {s['vides_apres_waw']:,} n'ont plus de squelette.
Segments souples. Exploratoire : la typologie ne change pas.</p>
<h2>Ce que le squelette ajoute à la partie commune</h2>
<p>{s['paires']:,} paires ; {s['avec_squelette']:,} ont un squelette ({s['croisees']:,} croisées n'en ont pas) ;
<b>{s['enrichies']:,}</b> ont un squelette plus riche que leur partie commune. Parmi les {s['sans_ancre']:,} paires dont
la partie commune n'a que des mots surveillés, {s['sans_ancre_enrichies']:,} sont enrichies.</p>
{pages.barres(list(aj), [("paires", list(aj.values()), "var(--s1)")], "Mots ajoutés par le squelette (paires)",
              fmt=lambda v: f"{v:,.0f}")}
<h2>Les squelettes dans tout le Coran, contre le hasard</h2>
<p>{s['groupes']:,} squelettes différents ; {s['groupes_cherches']:,} ont au moins 2 blocs et 2 paires : chacun est
cherché dans tous les textes du Coran (blocs dans l'ordre, trous de 0 mot (deux blocs qui se touchent dans un texte) jusqu'au plus grand trou vu dans ses paires,
bords fermés respectés), puis dans 20 Corans dont les mots sont mélangés à l'intérieur de chaque texte (mêmes mots,
mêmes longueurs). {s['groupes_dans_le_hasard']:,} sont marqués « dans le hasard » (l'observé ne dépasse pas le plus haut
des 20 tirages). Une marque, pas un filtre.</p>
{nuage(tab)}
<h2>Les squelettes enrichis les plus portés</h2>
{barres_coran(tab)}
<h2>Vos jugements, par période</h2>
<p>{s['jugements']['retrouves']} de vos réponses retrouvées dans la table. Lues par période (M-63, règle R1). Sous
chaque période : oui / tranchées, squelette enrichi · non enrichi. Description de vos jugements ; les échantillons n'ont
pas été tirés pour cette question (M-67 le fera).</p>
{jugements(s, "toutes")}
{jugements(s, "sans mot ancré")}
<h2>Les squelettes (les {LIGNES_TABLE} plus portés en paire)</h2>
{LEGENDE}
{table(tab)}
<p class='small'>Tables : <code>tables/squelettes_souple.csv</code> (un squelette par ligne),
<code>tables/squelettes_paires_souple.csv</code> (une paire par ligne) ; mesures : <code>tables/squelettes.json</code>.
Description, pas d'interprétation.</p>"""
    return pages.page("Le squelette des paires (M-66)", corps)

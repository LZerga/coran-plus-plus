"""La page du squelette (JOURNAL M-66) : ce que le squelette ajoute à la partie commune, les squelettes cherchés dans tout
le Coran, vos jugements par période, la table des squelettes."""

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


def barres_coran(tab: list[dict]) -> str:
    """Les squelettes enrichis les plus portés dans le Coran : le nombre de textes qui les portent, sur une échelle
    logarithmique (sinon le premier écrase les autres)."""
    xs = [x for x in tab if x["coran_textes"] != "" and x["mots_ajoutes"] > 0]
    xs = sorted(xs, key=lambda x: -x["coran_textes"])[:BARRES]
    if not xs:
        return ""
    m = math.log10(max(x["coran_textes"] for x in xs) + 1) or 1
    lignes = ""
    for x in xs:
        w1 = 100 * math.log10(x["coran_textes"] + 1) / m
        lignes += (f"<tr><td class='ar' style='font-size:18px;white-space:nowrap'>{E(x['squelette'])}</td>"
                   f"<td style='width:45%'><div style='background:var(--s3);height:9px;width:{w1:.1f}%;border-radius:2px'></div></td>"
                   f"<td class='n'>{x['coran_textes']}</td></tr>")
    return (f"<div class='wrap'><table><tr><th>squelette</th><th>textes du Coran qui le portent (échelle logarithmique)</th>"
            f"<th class='n'>textes</th></tr>{lignes}</table></div>")


def table(tab: list[dict]) -> str:
    from . import couleurs as CL
    lignes = ""
    for x in tab[:LIGNES_TABLE]:
        ha, hb = CL.paire_html(x["texte_a"], x["texte_b"])
        lignes += (f"<tr><td class='ar' style='font-size:16px'>{E(x['squelette'])}</td><td class='n'>{x['paires']}</td>"
                   f"<td class='n'>{x['textes']}</td><td class='n'>{x['mots_ajoutes']}</td>"
                   f"<td class='n'>{x['coran_textes']}</td>"
                   f"<td class='ar' style='font-size:16px'>{ha}<div class='refs'>{E(x['refs_a'][:80])}</div>"
                   f"{hb}<div class='refs'>{E(x['refs_b'][:80])}</div></td></tr>")
    return (f"<div class='wrap'><table><tr><th>squelette</th><th>paires</th><th>textes (en paire)</th><th>mots ajoutés "
            f"(au plus)</th><th>textes du Coran</th><th>une paire</th></tr>{lignes}"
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
<h2>Les squelettes dans tout le Coran</h2>
<p>{s['groupes']:,} squelettes différents ; {s['groupes_cherches']:,} ont au moins 2 blocs et 2 paires : chacun est
cherché dans tous les textes du Coran (blocs dans l'ordre, trous de 0 mot (deux blocs qui se touchent dans un texte) jusqu'au plus grand trou vu dans ses paires,
bords fermés respectés).</p>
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

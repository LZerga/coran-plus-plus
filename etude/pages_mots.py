"""Page de la typologie des mots, par lettres (JOURNAL M-37, refaite en M-61)."""

from __future__ import annotations

from . import formes as FM
from . import mots as MO
from . import tableau as TB
from .pages import E, NOMS, barres, page
from .recensement import Recensement

COURTS = ("une lettre en plus", "un pronom en plus", "un autre pronom", "autre base", "deux mots à racine",
          "à racine / sans", "deux sans racine")
NOMS_FORMES = {"cadre x ▢ y": "le cadre x ▢ y", "chaîne x ▢ y ▢ z": "la chaîne", "début commun x ▢": "la clôture change x ▢",
               "fin commune ▢ y": "l'ouverture change ▢ y", "milieu ▢ x ▢": "milieu ▢ x ▢", "croisée": "l'ordre change",
               "sans partie commune": "sans partie commune"}


def _chaleur(lignes: list[str], colonnes: list[str], val, entete: str, par_colonne: bool = True) -> str:
    """Un tableau de comptes ; la couleur dit la part de chaque case dans sa colonne (ou sa ligne)."""
    tot_c = {c: sum(val(l, c) for l in lignes) or 1 for c in colonnes}
    tot_l = {l: sum(val(l, c) for c in colonnes) or 1 for l in lignes}
    tete = f"<tr><th>{E(entete)}</th>" + "".join(f"<th>{E(c)}</th>" for c in colonnes) + "<th>total</th></tr>"
    corps = ""
    for l in lignes:
        cells = ""
        for c in colonnes:
            v = val(l, c)
            part = v / (tot_c[c] if par_colonne else tot_l[l])
            cells += (f"<td class='n' style='background:color-mix(in srgb, var(--s1) {int(70 * part)}%, transparent)'>"
                      f"{v:,}<div class='pc'>{100 * part:.0f} %</div></td>")
        corps += f"<tr><th>{E(l)}</th>{cells}<td class='n'><b>{sum(val(l, c) for c in colonnes):,}</b></td></tr>"
    pied = "<tr><th>total</th>" + "".join(f"<td class='n'><b>{sum(val(l, c) for l in lignes):,}</b></td>" for c in colonnes)
    pied += f"<td class='n'><b>{sum(val(l, c) for l in lignes for c in colonnes):,}</b></td></tr>"
    return f"<div class='wrap'><table class='chaleur'>{tete}{corps}{pied}</table></div>"


def page_mots(r: Recensement, rs: list[MO.Remplacement]) -> str:
    s = MO.resume(rs)
    nat = s["natures"]
    jl = s["jamais_lus"]
    g1 = barres(list(COURTS), [("paires des anciens types A et C (déjà lues par M-37)", [nat[k] - jl[k] for k in MO.NATURES], "var(--s1)"),
                               ("paires des anciens types B et D (jamais lues)", [jl[k] for k in MO.NATURES], "var(--s2)")],
                "Les couples « un mot pour un mot » des trous, par nature", hauteur=240,
                notes=["تشابه"] * 4 + ["اختلاف"] * 3)
    pv = s["par_vue"]
    g2 = barres(["1 · variation", "2 · partie partagée", "3 · morceaux", "4 · à vérifier"],
                [(g, [100 * pv[v][g] / max(sum(pv[v].values()), 1) for v in TB.VUES], col)
                 for (g, _), col in zip(MO.GROUPES, ("var(--s3)", "var(--s2)"))],
                "Dans chaque vue proposée (M-59) : part des couples تشابه et اختلاف", fmt=lambda v: f"{v:.0f} %",
                hauteur=220, notes=[f"{sum(pv[v].values()):,} couples" for v in TB.VUES])
    formes = list(s["par_forme"])
    t_forme = _chaleur(list(MO.NATURES), [NOMS_FORMES[f] for f in formes],
                       lambda l, c: s["par_forme"][formes[[NOMS_FORMES[f] for f in formes].index(c)]][l], "nature \\ forme")
    t_place = _chaleur(list(MO.NATURES), list(MO.PLACES), lambda l, c: s["nature_place"][l][c], "nature \\ place",
                       par_colonne=False)
    details = ""
    for g, ks in MO.GROUPES:
        details += f"<h3>{E(g)}</h3>"
        for k in ks:
            lignes = ""
            for (place, ch), n, ex in MO.frequents(rs, k):
                exemples = " ; ".join(f"{x.mot_a} / {x.mot_b} ({r.textes[x.a].refs[0]} / {r.textes[x.b].refs[0]})" for x in ex[:3])
                lignes += (f"<tr><td class='n'>{n}</td><td class='small'>{E(place)}</td>"
                           f"<td class='ar' style='font-size:18px'>{E(ch)}</td><td class='ar' style='font-size:15px'>{E(exemples)}</td></tr>")
            details += (f"<details class='fiche'><summary><b>{E(k)}</b> <span class='small'>— {nat[k]:,} couples, dont "
                        f"{jl[k]:,} dans des paires jamais lues par M-37</span></summary><div class='wrap'><table><tr><th>fois</th>"
                        f"<th>place</th><th>lettres qui changent</th><th>exemples (références)</th></tr>{lignes}</table></div></details>")
    corps = f"""
<style>.chaleur td,.chaleur th{{text-align:center}}.chaleur th:first-child{{text-align:left}}.pc{{font-size:10.5px;color:var(--ink2)}}
.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}</style>
<h1>La typologie des mots — {NOMS[r.decoupage]}</h1>
<p>M-37, refaite en M-61 (décision de l'auteur du 2026-12-01). Le dernier niveau de la typologie : dans chaque trou d'une
paire, les mots qui se répondent <b>un pour un</b>. Chaque couple reçoit sa <b>nature</b> (les sept natures de la typologie
M-58 : quatre تشابه, trois اختلاف), puis ses <b>lettres</b> : ce qui change une fois ôtés le début et la fin communs, et la
<b>place</b> où cela change. Description seulement.</p>
<p><b>{s['remplacements']:,}</b> couples dans toutes les paires. M-37 n'en lisait qu'une partie : les anciens types A et C.
{s['deja_lus']:,} couples sont dans des paires de ces types ; <b>{s['remplacements'] - s['deja_lus']:,}</b> sont dans des
paires des anciens types B et D, que M-37 ne lisait pas. تشابه : {s['groupes']['تشابه']:,} ; اختلاف :
{s['groupes']['اختلاف']:,}.</p>
{g1}
<h2>Ce qui change, forme par forme</h2>
<p class='small'>La couleur dit la part de chaque nature dans sa forme (colonne).</p>
{t_forme}
<h2>Ce qui change, vue par vue</h2>
{g2}
<h2>Où le mot change</h2>
<p class='small'>La couleur dit la part de chaque place dans sa nature (ligne). « Mot entier » : les deux mots n'ont ni début
ni fin en commun. « Mêmes lettres » : seuls les signes changent.</p>
{t_place}
<h2>Les lettres qui changent, nature par nature</h2>
{details}
<p class='small'>Tous les couples sont dans <code>tables/mots_{r.decoupage}.csv</code>.</p>"""
    return page(f"Mots — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['remplacements']:,}</td>" +
                   "".join(f"<td class='n'>{x['natures'][c]:,}</td>" for c in MO.NATURES) +
                   f"<td><a href='mots_{d}.html'>mots</a></td></tr>" for d, x in res.items())
    return f"""
<h2>La typologie des mots (M-37, refaite en M-61)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>couples</th>{''.join(f'<th>{E(c)}</th>' for c in MO.NATURES)}<th></th></tr>{rows}</table></div>"""

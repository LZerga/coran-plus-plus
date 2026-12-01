"""Page de la typologie des متشابهات (JOURNAL M-33 à M-36 ; M-58 : la typologie par la forme)."""

from __future__ import annotations

from . import formes as FM
from . import typologie as TY
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def chaleur(m: dict[str, dict[str, int]], cols: list[str], titre: str, noms_lignes=None) -> str:
    """Tableau croisé ; chaque case teintée selon sa part dans la ligne."""
    tete = "".join(f"<th>{E(c)}</th>" for c in cols)
    lignes = []
    for l, row in m.items():
        tot = sum(row.get(c, 0) for c in cols)
        if not tot:
            continue
        cases = "".join(
            f"<td class='n' style='background:color-mix(in srgb, var(--s1) {min(85, 100 * v / tot):.0f}%, transparent)'>"
            f"{v:,}</td>" if v else "<td class='n small'>·</td>" for v in (row.get(c, 0) for c in cols))
        lignes.append(f"<tr><th>{E((noms_lignes or {}).get(l, l))}</th>{cases}<td class='n'><b>{tot:,}</b></td></tr>")
    return (f"<p class='small'><b>{E(titre)}</b> (la teinte suit la part de chaque case dans sa ligne)</p>"
            f"<div class='wrap'><table><tr><th></th>{tete}<th>total</th></tr>{''.join(lignes)}</table></div>")


def _court(f: str) -> str:
    return {"sans partie commune": "sans partie"}.get(f, f.split(" ")[0] if not f.startswith("fin") else "fin")


def page_typologie(r: Recensement, cl: list[TY.Classe]) -> str:
    s = TY.resume(cl)
    g1 = barres([_court(f) for f in FM.FORMES], [("paires", [s["formes"][f] for f in FM.FORMES], "var(--s1)")],
                "Les paires de la porte, par forme")
    xy = s["xy"]
    ks = [k for k in ("mot … mot", "mot … جزء", "جزء … mot", "جزء … جزء") if k in xy]
    g2 = barres(ks, [("cadres et chaînes", [xy[k] for k in ks], "var(--s3)")],
                "Cadres et chaînes : x et y, mot ou جزء") if ks else ""
    t_comp = chaleur(s["forme_composition"], list(FM.COMPOSITIONS), "Forme × composition (paires)")
    t_trous = chaleur(s["forme_trous"], list(FM.TROU_SORTES),
                      "Forme × sorte des trous (paires qui ont au moins un trou de chaque sorte)")
    nat_formes = {n: {f: s["forme_natures"][f][n] for f in FM.FORMES} for n in FM.NATURES}
    t_nat = chaleur(nat_formes, list(FM.FORMES), "Natures × formes (paires qui ont au moins un changement de chaque nature)")
    groupes = "".join(f"<tr><td>{E(g)}</td><td>{E(n)}</td><td class='n'>{s['natures'][n]:,}</td></tr>"
                      for g, ns in FM.GROUPES_NATURES for n in ns)
    t_q = chaleur(s["forme_quantite"], list(FM.BANDES), "Forme × part des mots identiques (une mesure, plus une frontière)")
    t_anc = chaleur(s["ancien_forme"], list(FM.FORMES), "Ancien type × forme (paires)", TY.NOMS_TYPES)
    suf = r.decoupage
    pa = s["parties"]
    gp = "".join(f"<tr><td class='small'><a href='parties_{suf}.html#{E(g)}'>{E(g)}</a></td><td class='small'>{E(f)}</td>"
                 f"<td class='ar' style='font-size:16px'>{E(c)}</td><td class='n'>{t:,}</td><td class='n'>{n:,}</td></tr>"
                 for g, n, t, f, c in pa["plus_grands"])
    parties = f"""
<h2>La partie commune de chaque paire (M-64)</h2>
<p>Décision de l'auteur (M-60 (1), 2026-12-01) : chaque paire est rangée sous sa <b>partie commune</b>, après sa forme et
sa composition (la ligne et la colonne du tableau général). La partie commune : les blocs communs mot pour mot, tels
qu'écrits, séparés par « … ». Les paires de même forme et de même partie commune forment un <b>groupe</b>, sans proche en
proche : {pa['groupes']:,} groupes pour {pa['paires_avec_partie']:,} paires ; {pa['groupes_de_2_paires_ou_plus']:,} groupes
ont au moins 2 paires et en rassemblent {pa['paires_dans_un_groupe_de_2_paires_ou_plus']:,} ; le plus grand a
{pa['plus_grand_groupe_textes']:,} textes. Chaque groupe a sa fiche : <a href='parties_{suf}.html'>les parties
communes</a> (M-65).</p>
<div class='wrap'><table><tr><th>groupe</th><th>forme</th><th>partie commune</th><th>textes</th><th>paires</th></tr>{gp}</table></div>
<p class='small'>Colonnes de la table : <code>partie_commune</code>, <code>groupe</code>, <code>groupe_paires</code>,
<code>groupe_textes</code>.</p>"""
    corps = f"""
<h1>Typologie des متشابهات — {NOMS[suf]}</h1>
<p><b>M-58, décision de l'auteur (2026-11-30)</b> : la typologie se lit par la <b>forme</b> de ce que les deux textes
partagent, et non plus par le seuil de la moitié des mots (revue M-57). Chaque paire est réalignée ; ses mots identiques
alignés forment des <b>parties communes</b> (un petit mot surveillé isolé n'en est une que s'il tient un bord). Trois axes :</p>
<ol><li><b>La forme</b> : où est la partie commune. Cadre « x ▢ y » (les deux bords communs, un trou), chaîne « x ▢ y ▢ z »
(plusieurs trous), début commun « x ▢ » (la clôture change), fin commune « ▢ y » (l'ouverture change), milieu « ▢ x ▢ »,
croisée (l'ordre change), sans partie commune.</li>
<li><b>La composition</b> : continue (une seule partie commune) ou discontinue (plusieurs) ; son plus long bloc : un mot, un
جزء court (2 mots) ou une formule (3 mots ou plus). Pour un cadre ou une chaîne : x et y, chacun mot ou جزء.</li>
<li><b>Chaque trou</b>, lu des deux côtés : vide d'un côté (ajout ou retrait), un mot pour un mot, plusieurs mots ; et la
<b>nature</b> de chaque changement, en cinq groupes (تشابه, اختلاف, ajout ou retrait, remplacement de plusieurs mots,
déplacement).</li></ol>
<p>Le <b>type</b> d'une paire s'écrit forme · composition (par exemple « fin commune ▢ y · continue · formule »). La part des
mots identiques n'est plus qu'une mesure. L'ancien type (A1 à A6, B, C, D) reste dans la table (colonne
<code>type_ancien</code>). {s['paires']:,} paires.</p>
{g1}
<h2>La composition</h2>{t_comp}{g2}
<h2>Les trous</h2>{t_trous}
<h2>Les natures</h2>
<div class='wrap'><table><tr><th>groupe</th><th>nature</th><th>paires</th></tr>{groupes}</table></div>
{t_nat}
{parties}
<h2>La quantité, comme mesure</h2>{t_q}
<h2>D'où viennent les formes : l'ancien classement</h2>{t_anc}
<p>Exemples de chaque forme et de chaque composition : <a href='typologie_exemples.html'>la typologie en exemples</a>
(segments souples). Vos jugements à l'aveugle relus par forme et par composition : <a href='typologie_revue.html'>revoir la
typologie</a> (M-57).</p>
<h2>Limites connues</h2>
<ul>
<li>Pour une paire croisée, les trous ne se lisent pas : ses natures viennent des opérations du comparateur, qui compte un
remplacement de plusieurs mots en ajouts et retraits.</li>
<li>Un mot sans racine (particule, pronom, nom propre) n'a pas de racine dans l'annotation : son remplacement est
« autre racine » ou « deux mots sans racine ».</li>
<li>La base coupe parfois une même صيغة en deux (ة / ت devant un pronom ; <bdi class='ar'>لِلَّه</bdi>, M-52) : ces cas
comptent comme « autre صيغة ».</li>
<li>La vue « variation » de la porte 3 garde son critère par anciens sous-types (A4, A5 ; M-50) ; la typologie des mots
(M-37) reste sur l'ancien classement.</li>
</ul>
<p class='small'>Toutes les paires, leur type et leur ancien type sont dans <code>tables/typologie_{suf}.csv</code>.</p>"""
    return page(f"Typologie — {NOMS[suf]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td>" + "".join(f"<td class='n'>{x['formes'][f]:,}</td>" for f in FM.FORMES) +
                   f"<td><a href='typologie_{d}.html'>typologie</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Typologie des متشابهات, par la forme (M-58)</h2>
<div class='wrap'><table><tr><th>découpage</th>{''.join(f'<th>{E(f)}</th>' for f in FM.FORMES)}<th></th></tr>{rows}</table></div>"""

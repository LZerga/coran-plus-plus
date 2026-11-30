"""Page de la typologie des متشابهات : types, natures, matrice, validation (JOURNAL M-33 à M-35)."""

from __future__ import annotations

import collections
import csv
import random

from . import typologie as TY
from .chemins import SORTIES
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def _validation(r: Recensement, cl: list[TY.Classe]) -> dict[str, collections.Counter]:
    """Réponses de l'auteur (M-31) par type, quand les 100 paires sont dans les fiches (segments seulement)."""
    cle, rep = SORTIES / "tables" / "validation_cle.csv", SORTIES / "validation_reponses.csv"
    if r.decoupage != "souple" or not cle.exists() or not rep.exists():
        return {}
    with open(rep, encoding="utf-8-sig", newline="") as f:
        reponses = {int(x["num"]): x["reponse"] for x in csv.DictReader(f)}
    par_textes = {(" ".join(r.textes[c.a].forms), " ".join(r.textes[c.b].forms)): c.type for c in cl}
    out = collections.defaultdict(collections.Counter)
    with open(cle, encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            t = par_textes.get((x["texte_a"], x["texte_b"])) or par_textes.get((x["texte_b"], x["texte_a"]))
            if t:
                out[t][reponses.get(int(x["num"]), "")] += 1
    return out


def page_typologie(r: Recensement, cl: list[TY.Classe]) -> str:
    s = TY.resume(cl)
    g1 = barres(list(TY.TYPES), [("paires", [s["types"][t] for t in TY.TYPES], "var(--s1)")],
                "Les paires de la porte, par type d'تشابه")
    m = TY.matrice(cl)
    vmax = max(max(v.values()) for v in m.values()) or 1
    tete = "<tr><th>type \\ nature</th>" + "".join(f"<th>{E(n)}</th>" for n in TY.NATURES) + "<th>paires</th></tr>"
    lignes = ""
    for t in TY.TYPES:
        cases = "".join(
            f"<td class='n' style='background:color-mix(in srgb, var(--s1) {int(60 * m[t][n] / vmax)}%, transparent)'>{m[t][n]:,}</td>"
            for n in TY.NATURES)
        lignes += f"<tr><th>{E(TY.NOMS_TYPES[t])}</th>{cases}<td class='n'><b>{s['types'][t]:,}</b></td></tr>"
    val = _validation(r, cl)
    val_html = ""
    if val:
        g2 = barres(list(TY.TYPES), [(x, [val.get(t, collections.Counter())[x] for t in TY.TYPES], col)
                                     for x, col in (("oui", "var(--s3)"), ("non", "var(--s2)"), ("incertain", "var(--grey)"))],
                    "Vos 100 réponses (validation à l'aveugle) selon le type")
        val_html = (f"<h2>Le lien avec votre validation</h2><p>Les 100 paires que vous avez jugées à l'aveugle (M-31), "
                    f"rangées par type. Le critère du type B (bloc de 3 mots) a été tiré de ces mêmes réponses : il demande "
                    f"une confirmation sur d'autres paires.</p>{g2}")
    rng = random.Random(35)
    ex = ""
    for t in TY.TYPES:
        L = [c for c in cl if c.type == t]
        for c in rng.sample(L, min(3, len(L))):
            ex += (f"<tr><td>{E(t)}</td><td class='ar'>{E(' '.join(r.textes[c.a].forms))}<br><span class='refs'>{E(r.textes[c.a].refs[0])}</span></td>"
                   f"<td class='ar'>{E(' '.join(r.textes[c.b].forms))}<br><span class='refs'>{E(r.textes[c.b].refs[0])}</span></td>"
                   f"<td class='small'>{E(' | '.join(c.natures))}<br><bdi class='ar'>{E(c.cadre)}</bdi><br>{E(' | '.join(c.marques))}</td></tr>")
    corps = f"""
<h1>Typologie des متشابهات — {NOMS[r.decoupage]}</h1>
<p>M-33 à M-35. Chaque paire de la porte reçoit un <b>type</b> selon ce que les deux textes partagent : <b>A</b> presque
tout le texte (au moins la moitié des mots identiques ; A1 un mot remplacé au milieu, A2 la clôture change, A3 ajout ou retrait,
A4 plusieurs changements, A5 un mot déplacé, A6 l'ouverture change, M-56) ; <b>B</b> un bloc identique d'au moins 3 mots dans des textes différents ;
<b>C</b> un cadre « x … y » ancré (au moins un mot non surveillé) avec des remplissages différents ; <b>D</b> seulement des mots dispersés. Et une ou plusieurs
<b>natures</b> selon ce qui change : un mot de même racine, une lettre ou un pronom, un mot d'une autre racine, un ajout
ou un retrait, un déplacement, plusieurs mots (le trou d'un cadre C). Description seulement.</p>
<p>{s['paires']:,} paires. Marques : « à vérifier » (seulement la porte 3) surtout en A4 ({s['a_verifier_par_type']['A4']:,}) et A5
({s['a_verifier_par_type']['A5']:,}). Type C (M-36) : seulement des cadres ancrés (x ou y contient un mot non surveillé) ;
une paire C partage en moyenne {s['C_cadres_par_paire']} cadres ancrés, tous notés dans la table ; {s['D_cadres_mots_frequents']:,} paires D
ne partagent que des cadres de mots fréquents (marque). Entrées par l'échelle et la porte courte (M-46), rangées en A
avec leur marque : {s.get('A_par_marque', {}).get('par bases', 0):,} « par bases », {s.get('A_par_marque', {}).get('par racines', 0):,}
« par racines », {s.get('A_par_marque', {}).get('courte', 0):,} « courtes ».</p>
{g1}
<h2>La matrice des types</h2>
<p>Une paire compte dans chaque nature qu'elle porte ; la couleur suit le nombre de paires.</p>
<div class='wrap'><table>{tete}{lignes}</table></div>
{val_html}
<h2>Exemples par type (tirés au sort)</h2>
<div class='wrap'><table><tr><th>type</th><th>texte 1</th><th>texte 2</th><th>nature, cadre, marques</th></tr>{ex}</table></div>
<h2>Limites connues</h2>
<ul>
<li>Les mots sans racine (لَهم / لَكُم) n'ont pas de racine dans l'annotation : leur remplacement sort comme « autre
racine ».</li>
<li>Un bloc commun ne compte que des mots identiques : <bdi class='ar'>أُولَٰئِك / فَأُولَٰئِك هُم ٱلْمُفْلِحُون</bdi> n'a qu'un
bloc de 2 mots et peut tomber en D.</li>
<li>Les paires hors de la porte ne sont pas classées.</li>
</ul>
<p class='small'>Toutes les paires et leur type sont dans <code>tables/typologie_{r.decoupage}.csv</code>.</p>"""
    return page(f"Typologie — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td>" + "".join(f"<td class='n'>{x['types'][t]:,}</td>" for t in TY.TYPES) +
                   f"<td><a href='typologie_{d}.html'>typologie</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Typologie des متشابهات (M-35)</h2>
<div class='wrap'><table><tr><th>découpage</th>{''.join(f'<th>{t}</th>' for t in TY.TYPES)}<th></th></tr>{rows}</table></div>"""

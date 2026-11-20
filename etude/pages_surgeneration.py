"""Page de l'étape 7 : surgénération et prédiction à l'aveugle (JOURNAL M-29)."""

from __future__ import annotations

import random

from . import surgeneration as SG
from .pages import E, NOMS, barres, page
from .recensement import Recensement


def _pc(v) -> float:
    return 0.0 if v is None else 100 * v


def page_surgeneration(r: Recensement, t: SG.Etage7) -> str:
    rs = {k: SG.resume(t, k) for k in ("3", "4")}
    rs["tous"] = SG.resume(t)
    lots = ["lot 3 (cadres longs)", "lot 4 (cadres courts)", "ensemble"]
    cle = ["3", "4", "tous"]
    g1 = barres(lots, [("hasard", [_pc(rs[k]["reussite_hasard"]) for k in cle], "var(--grey)"),
                       ("fréquence", [_pc(rs[k]["reussite_frequence"]) for k in cle], "var(--s2)"),
                       ("règles", [_pc(rs[k]["reussite_regles"]) for k in cle], "var(--s1)")],
                "Prédiction à l'aveugle sur la moitié B : mots bien devinés (%)", fmt=lambda v: f"{v:.0f}",
                notes=[f"{rs[k]['predictions']:,} prédictions" for k in cle])
    g2 = barres(lots, [("acceptées", [rs[k]["lignes_B"] - rs[k]["refus_mot_jamais_vu"] - rs[k]["refus_lien"] for k in cle], "var(--s3)"),
                       ("mot jamais vu dans A", [rs[k]["refus_mot_jamais_vu"] for k in cle], "var(--s2)"),
                       ("couple exclu par un lien", [rs[k]["refus_lien"] for k in cle], "var(--s1)")],
                "Couverture : lignes de B que les règles apprises sur A acceptent")
    bins = [(0, 1e-3), (1e-3, 1e-2), (1e-2, 1e-1), (1e-1, .5), (.5, 2)]
    parts = [c.ecrites_a / max(c.permises, 1) for c in t.cadres]
    g3 = barres(["< 0,1 %", "0,1–1 %", "1–10 %", "10–50 %", "≥ 50 %"],
                [("cadres", [sum(a <= x < b for x in parts) for a, b in bins], "var(--s1)")],
                "Surgénération : part des combinaisons permises qui sont écrites (dans A)")
    err = rs["tous"]
    g4 = barres(["mot jamais vu dans A", "autre"],
                [("erreurs des règles", [err["erreurs_mot_jamais_vu"], err["erreurs_regles"] - err["erreurs_mot_jamais_vu"]], "var(--s2)")],
                "Ce que les règles ne devinent pas : les erreurs")
    rng = random.Random(29)
    gagnes = [p for p in t.predictions if p.regles == p.vrai and p.frequence != p.vrai]
    perdus = [p for p in t.predictions if p.regles != p.vrai and p.frequence == p.vrai]

    def lignes(ps):
        return "".join(f"<tr><td class='ar' style='font-size:16px'>{E(p.cadre)}</td><td class='small'>{E(p.case)} (lien : {E(p.lien)})</td>"
                       f"<td class='refs'>{E(p.ref)}</td><td class='ar' style='font-size:16px'>{E(p.vrai)}</td>"
                       f"<td class='ar' style='font-size:16px'>{E(p.frequence)}</td><td class='ar' style='font-size:16px'>{E(p.regles)}</td></tr>"
                       for p in rng.sample(ps, min(10, len(ps))))
    tete = "<tr><th>cadre</th><th>case</th><th>réf.</th><th>mot écrit</th><th>prédit par la fréquence</th><th>prédit par les règles</th></tr>"
    tab = "".join(f"<tr><td>{n}</td><td class='n'>{x['cadres']}</td><td class='n'>{x['cadres_avec_liens']}</td><td class='n'>{x['lignes_B']:,}</td>"
                  f"<td class='n'>{_pc(x['couverture_B']):.0f} %</td><td class='n'>{x['predictions']:,}</td>"
                  f"<td class='n'>{_pc(x['reussite_hasard']):.0f} %</td><td class='n'>{_pc(x['reussite_frequence']):.0f} %</td>"
                  f"<td class='n'>{_pc(x['reussite_regles']):.0f} %</td><td class='n'>{x['regles_gagnent']} / {x['regles_perdent']}</td>"
                  f"<td class='n'>{x['p_signe']:.2g}</td></tr>" for n, x in zip(lots, [rs[k] for k in cle]))
    corps = f"""
<h1>Surgénération et prédiction à l'aveugle — {NOMS[r.decoupage]}</h1>
<p>Étape 7 (M-29). Tout est appris sur la moitié A des sourates : les mots de chaque case, et les liens significatifs
sur A. Les règles d'un cadre permettent une combinaison si chaque case porte un mot vu dans A et si chaque couple lié a
été écrit ensemble dans A. La moitié B sert seulement à vérifier : les règles acceptent-elles ses textes (couverture) ?
devinent-elles ses mots (prédiction) ? Trois façons de deviner sont comparées : le hasard (selon les fréquences de A),
le mot le plus fréquent de la case, et les règles (le mot le plus fréquent quand l'autre bout du lien le plus fort a la
même valeur).</p>
<p>Le taux d'erreur des règles est <b>ce que nos règles ne devinent pas</b> : il mêle la liberté du texte et les limites
de l'outil (cadres, cas rares, mots jamais vus) ; il n'est pas présenté comme la liberté du texte seule.</p>
<div class='wrap'><table><tr><th></th><th>cadres</th><th>avec liens</th><th>lignes B</th><th>couverture</th><th>prédictions</th>
<th>hasard</th><th>fréquence</th><th>règles</th><th>règles gagnent / perdent</th><th>p (signe)</th></tr>{tab}</table></div>
{g1}{g2}{g3}{g4}
<h2>Où les règles devinent et la fréquence non (tirés au sort)</h2><div class='wrap'><table>{tete}{lignes(gagnes)}</table></div>
<h2>Où la fréquence devine et les règles non (tirés au sort)</h2><div class='wrap'><table>{tete}{lignes(perdus)}</table></div>
<p class='small'>Tables complètes : <code>tables/surgeneration_cadres_{r.decoupage}.csv</code>,
<code>tables/predictions_{r.decoupage}.csv</code>.</p>"""
    return page(f"Surgénération — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{_pc(x['couverture_B']):.0f} %</td><td class='n'>{_pc(x['reussite_hasard']):.0f} %</td>"
                   f"<td class='n'>{_pc(x['reussite_frequence']):.0f} %</td><td class='n'>{_pc(x['reussite_regles']):.0f} %</td>"
                   f"<td><a href='surgeneration_{d}.html'>surgénération</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Étape 7 : surgénération et prédiction à l'aveugle (M-29)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>couverture de B</th><th>hasard</th><th>fréquence</th><th>règles</th><th></th></tr>{rows}</table></div>"""

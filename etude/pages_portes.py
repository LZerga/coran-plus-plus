"""Pages du lot 1 bis : la porte, les fiches, les vues (JOURNAL M-16)."""

from __future__ import annotations

import collections

from . import portes as PO
from .pages import E, NOMS, barres, page, texte_marque
from .recensement import Recensement

LIMITE_FORMULES = 3000      # la vue « formule » est longue : la page montre les premières, le CSV a tout


def _m(has: dict, cle: str) -> tuple[float, float]:
    x = has.get(cle)
    return (x["reel"], x["moyenne"]) if x else (0, 0.0)


def _pc(h: float, r: float) -> str:
    return f"{100 * h / r:.1f} %" if r else "—"


def graphiques(portes: PO.Portes, has: dict, params: dict) -> str:
    out = []
    for porte, nom in (("1", "porte 1 seulement"), ("2", "porte 2 seulement"), ("1+2", "les deux portes")):
        rv = [_m(has, f"porte|{porte}|{t}") for t in range(len(PO.TRANCHES))]
        out.append(barres(PO.NOMS_TRANCHES, [("texte réel", [a for a, _ in rv], "var(--s1)"),
                                             ("hasard (moyenne)", [h for _, h in rv], "var(--grey)")],
                          f"Paires entrées par {nom}, selon la longueur du plus court texte",
                          notes=[f"hasard {_pc(h, a)}" for a, h in rv]))
    q = [_m(has, f"degre|{k}") for k in range(4)]
    out.append(barres(["< 25 %", "25–50 %", "50–75 %", "≥ 75 %"],
                      [("texte réel", [a for a, _ in q], "var(--s1)"), ("hasard (moyenne)", [h for _, h in q], "var(--grey)")],
                      "Toutes les paires : part des mots identiques du plus long texte",
                      notes=[f"hasard {_pc(h, a)}" for a, h in q]))
    var = PO.vue(portes.fiches, "variation", params)
    z = collections.Counter(min(f.zones, 4) for f in var)
    d = collections.Counter(f.disposition for f in var)
    out.append(barres(["1", "2", "3", "4 +"], [("paires", [z[k] for k in (1, 2, 3, 4)], "var(--s3)")],
                      "Vue « variation » : nombre de zones"))
    out.append(barres(["groupés (deux)", "dispersés (un)", "dispersés (deux)"],
                      [("paires", [d[k] for k in PO.DISPOSITIONS], "var(--s2)")],
                      "Vue « variation » : disposition des mots comptés"))
    return "".join(out)


def page_portes(r: Recensement, portes: PO.Portes, has: dict, params: dict, critere: tuple[float, bool]) -> str:
    fs = portes.fiches
    pp = params["porte"]
    tot, toth = _m(has, "total")
    dz, dzh = _m(has, "deux_zones")
    ps, psh = _m(has, "par_suites")
    var, varh = _m(has, "vue|variation")
    frm, frmh = _m(has, "vue|formule")
    d = NOMS[r.decoupage]
    suf = r.decoupage
    corps = f"""
<h1>La porte et les fiches — {d}</h1>
<p>Trois étages (M-16). La <b>porte</b> dit quelles paires de textes on examine ; elle ne conclut rien. La
<b>fiche</b> de chaque paire note tout, sans rien rejeter. Les <b>vues</b> trient les fiches ; leurs seuils sont des
réglages, et le hasard (mots mélangés entre les textes, {params['hasard']['tirages']} tirages) est donné à côté.</p>
<ul>
<li><b>Porte 1</b> : au moins {pp['mots_comptes_min']} mots communs comptés, où qu'ils soient. Les {len(portes.surveilles)} mots
surveillés (sans racine dans l'annotation, ou présents dans au moins {100 * pp['frequent']:.0f} % des textes) ne comptent que
pris dans une suite commune d'au moins {pp['suite_min']} mots identiques.</li>
<li><b>Porte 2</b> : une seule zone de changement, tout le reste identique et à la même place (plus court texte d'au
moins {pp['porte2_court_min']} mots, au moins {pp['porte2_identiques_min']} mots identiques) ; ou deux zones d'un seul mot
chacune (marque « deux zones »).</li>
</ul>
<p><b>{tot:,}</b> paires entrent (hasard {toth:.0f}, {_pc(toth, tot)}). Vue « variation d'un même texte » (au moins
{100 * params['vues']['variation_degre_min']:.0f} % de mots identiques) : <a href='vue_variation_{suf}.html'><b>{var:,}</b> paires</a>
(hasard {varh:.0f}, {_pc(varh, var)}). Vue « formule partagée » : <a href='vue_formule_{suf}.html'>{frm:,} paires</a>
(hasard {frmh:.0f}, {_pc(frmh, frm)}). Liste à part : <a href='deux_zones_{suf}.html'>{len(portes.hors):,} paires à deux
zones</a>.</p>
<p>Paires à <b>deux zones</b> d'un mot chacune (porte 2 élargie, M-16) : hasard mesuré
<b>{100 * critere[0]:.1f} %</b> ; critère fixé avant le calcul : au plus {100 * pp['porte2_deux_zones_hasard_max']:.0f} %, donc
{f'gardées ({dz:,} paires)' if critere[1] else '<b>écartées</b> de la porte'}.
Marques : <b>par des suites de mots surveillés seulement</b> {ps:,} paires
(hasard {psh:.0f}) ; inclusions {sum(f.inclusion for f in fs):,}.</p>
{graphiques(portes, has, params)}
<p class='small'>Le tableau complet des fiches est dans <code>tables/fiches_{suf}.csv</code>.</p>"""
    return page(f"Porte et fiches — {d}", corps)


def page_vue(r: Recensement, portes: PO.Portes, nom: str, params: dict) -> str:
    fs = sorted(PO.vue(portes.fiches, nom, params), key=lambda f: (-f.degre, f.zones))
    total = len(fs)
    if nom == "formule":
        fs = fs[:LIMITE_FORMULES]
    titre = {"variation": "Vue « variation d'un même texte »", "formule": "Vue « formule partagée »"}[nom]
    s = 100 * params["vues"]["variation_degre_min"]
    expl = (f"Paires dont au moins {s:.0f} % des mots du plus long texte sont identiques (réglage d'affichage)."
            if nom == "variation" else
            f"Paires dont moins de {s:.0f} % des mots du plus long texte sont identiques : surtout des formules prises dans "
            f"des textes différents. La page montre les {len(fs):,} premières sur {total:,}, par part décroissante ; le "
            f"tableau complet est dans <code>tables/fiches_{r.decoupage}.csv</code>.")
    return _page_liste(r, fs, titre, expl)


def page_hors(r: Recensement, portes: PO.Portes, params: dict) -> str:
    fs = sorted(portes.hors, key=lambda f: (-f.degre, f.zones))
    t = portes.hors_hasard
    expl = (f"Liste à part (M-18) : paires de deux zones d'un seul mot chacune, le reste identique. Elles n'entrent pas dans "
            f"la porte : leur hasard est de <b>{100 * t:.1f} %</b> (critère fixé d'avance : au plus "
            f"{100 * params['porte']['porte2_deux_zones_hasard_max']:.0f} %). Elles ne sont comptées nulle part ; elles portent "
            f"deux changements à la fois et pourront servir de diagonales aux carrés du réseau." if t is not None else
            "Les paires à deux zones sont dans la porte (critère rempli) ; cette liste est vide.")
    return _page_liste(r, fs, "Paires à deux zones (liste à part)", expl)


def _page_liste(r: Recensement, fs: list, titre: str, expl: str) -> str:
    rows = []
    for f in fs:
        ta, tb = r.textes[f.a], r.textes[f.b]
        tags = f"<span class='tag'>porte {f.porte}</span>"
        tags += "<span class='tag'>deux zones</span>" if f.deux_zones else ""
        tags += "<span class='tag' title='n’entre que par des suites de mots surveillés'>suites surv.</span>" if f.par_suites_surveillees else ""
        tags += "<span class='tag'>inclusion</span>" if f.inclusion else ""
        z = min(f.zones, 4)
        rows.append(
            f"<tr data-n='{f.niveau}' data-p='{f.porte}' data-z='{z}' data-d='{PO.DISPOSITIONS.index(f.disposition)}'>"
            f"<td class='niv-{f.niveau}'><b>{f.niveau}</b><br>{tags}</td>"
            f"<td class='ar'>{texte_marque(ta.forms, set(f.pos_a))}</td><td class='refs'>{E(', '.join(ta.refs))}</td>"
            f"<td class='ar'>{texte_marque(tb.forms, set(f.pos_b))}</td><td class='refs'>{E(', '.join(tb.refs))}</td>"
            f"<td class='small'>{f.zones} : {'<br>'.join(E(c) for c in f.contenu)}</td>"
            f"<td class='n'>{100 * f.degre:.0f} %</td><td class='small'>{E(f.disposition)}<br>ordre {100 * f.ordre:.0f} %</td></tr>")
    corps = f"""
<h1>{titre} — {NOMS[r.decoupage]}</h1>
<p>{expl} Les mots changés sont surlignés. Zones : nombre de zones « milieu », puis leur contenu (opérations, mots du
premier texte → mots du second). Niveau A : le plus court a 5 mots ou plus ; B : 4.</p>
<div class='filters'>
<label>Niveau <select id='fn'><option value=''>tous</option><option>A</option><option>B</option></select></label>
<label>Porte <select id='fp'><option value=''>toutes</option><option value='1'>1 seulement</option><option value='2'>2 seulement</option><option value='1+2'>les deux</option></select></label>
<label>Zones <select id='fz'><option value=''>toutes</option><option>1</option><option>2</option><option>3</option><option value='4'>4 et plus</option></select></label>
<label>Disposition <select id='fd'><option value=''>toutes</option>{''.join(f"<option value='{k}'>{E(x)}</option>" for k, x in enumerate(PO.DISPOSITIONS))}</select></label>
<label>Chercher <input id='fq' placeholder='mot ou référence'></label>
<span id='cnt' class='small'></span></div>
<div class='wrap'><table id='t'><tr><th>niv.</th><th>texte 1</th><th>réf.</th><th>texte 2</th><th>réf.</th><th>zones</th><th>mots identiques</th><th>disposition</th></tr>
{''.join(rows)}</table></div>
<script>
const f=()=>{{const q=fq.value.trim();let c=0;
for(const tr of document.querySelectorAll('#t tr[data-n]')){{
 const ok=(!fn.value||tr.dataset.n===fn.value)&&(!fp.value||tr.dataset.p===fp.value)&&(!fz.value||tr.dataset.z===fz.value)&&(!fd.value||tr.dataset.d===fd.value)&&(!q||tr.textContent.includes(q));
 tr.style.display=ok?'':'none';if(ok)c++;}}cnt.textContent=c+' paires';}};
for(const el of [fn,fp,fz,fd]) el.onchange=f; fq.oninput=f; f();
</script>"""
    return page(f"{titre} — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict, has: dict, crit: dict) -> str:
    rows = ""
    for d, x in res.items():
        h = has[d]
        rows += (f"<tr><td>{NOMS[d]}</td><td class='n'>{x['fiches']:,}</td><td class='n'>{h['total']['moyenne']:.0f}</td>"
                 f"<td class='n'><a href='vue_variation_{d}.html'>{x['vue_variation']:,}</a></td>"
                 f"<td class='n'>{h['vue|variation']['moyenne']:.0f}</td>"
                 f"<td class='n'><a href='vue_formule_{d}.html'>{x['vue_formule']:,}</a></td>"
                 f"<td class='n'>{x['deux_zones']:,}</td><td class='n'>{x['par_suites_surveillees']:,}</td>"
                 f"<td><a href='portes_{d}.html'>porte et graphiques</a></td></tr>")
    return f"""
<h2>Lot 1 bis : la porte, les fiches, les vues (M-16)</h2>
<p>La porte remplace la règle d'admission du lot 1 (60 %, inclusion, filtre de 6 cases). Aucune paire n'est
rejetée après la porte : chacune a sa fiche, et les vues sont des tris. Le lot 2 ci-dessous travaille encore sur
l'ancien recensement ; il sera refait sur la vue « variation » (lot 2 bis).</p>
<div class='wrap'><table><tr><th>découpage</th><th>paires (fiches)</th><th>hasard</th><th>vue « variation »</th><th>hasard</th>
<th>vue « formule »</th><th>deux zones</th><th>par suites surveillées</th><th></th></tr>{rows}</table></div>"""

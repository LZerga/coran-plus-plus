"""Page du réseau de variations (lot 2 bis ; JOURNAL M-08, M-10, M-18)."""

from __future__ import annotations

import collections

from . import reseau as RS
from .pages import E, NOMS, barres, page
from .recensement import Recensement

LIMITE = 3000


def _refs(r: Recensement, k: int, n: int = 3) -> str:
    refs = r.textes[k].refs
    return ", ".join(refs[:n]) + (" …" if len(refs) > n else "")


def page_reseau(r: Recensement, rs: RS.Reseau) -> str:
    s = RS.resume(rs)
    g1 = barres(["fermé (segment)", "fermé (verset)", "ouvert"],
                [("carrés", [s["fermes_segment"], s["fermes_verset"], s["ouverts"]], "var(--s1)")],
                "Carrés : le quatrième coin est-il écrit dans le Coran ?")
    par = collections.defaultdict(collections.Counter)
    for c in rs.carres:
        par[c.groupe]["fermé" if c.ferme else "ouvert"] += 1
    top = sorted(par, key=lambda g: -sum(par[g].values()))[:10]
    g2 = barres([f"G{g}" for g in top], [("fermés", [par[g]["fermé"] for g in top], "var(--s3)"),
                                         ("ouverts", [par[g]["ouvert"] for g in top], "var(--s2)")],
                "Les dix familles qui portent le plus de carrés",
                notes=[f"{len(rs.groupes[g - 1])} textes" for g in top])
    carres = sorted(rs.carres, key=lambda c: (c.groupe, not c.ferme, c.t))
    rows = []
    for c in carres[:LIMITE]:
        etat = (f"<b style='color:var(--s3)'>fermé</b> ({E(c.trouve)})" if c.ferme
                else "<b style='color:var(--s2)'>ouvert</b> : les deux changements ensemble ne sont écrits nulle part")
        rows.append(
            f"<tr data-g='{c.groupe}' data-e='{int(c.ferme)}'><td class='n'>G{c.groupe}</td>"
            f"<td class='ar'>{E(' '.join(r.textes[c.t].forms))}<br><span class='refs'>{E(_refs(r, c.t))}</span></td>"
            f"<td class='small'><bdi class='ar'>{E(c.x.de)} → {E(c.x.vers)}</bdi><br>comme en {E(_refs(r, c.x.u))}</td>"
            f"<td class='small'><bdi class='ar'>{E(c.y.de)} → {E(c.y.vers)}</bdi><br>comme en {E(_refs(r, c.y.u))}</td>"
            f"<td class='small'>{etat}</td></tr>")
    note = (f"<p class='small'>La page montre les {LIMITE:,} premiers carrés sur {len(carres):,} ; tous sont dans "
            f"<code>tables/carres_{r.decoupage}.csv</code>.</p>" if len(carres) > LIMITE else "")
    corps = f"""
<h1>Réseau de variations — {NOMS[r.decoupage]}</h1>
<p>Lot 2 bis (M-08, M-18). Une <b>flèche</b> va d'un texte à un autre quand leur paire (vue « variation ») n'a qu'une
zone de changement. Deux flèches qui partent du même texte et touchent deux places différentes forment un
<b>carré</b> ; son quatrième coin (les deux changements ensemble) est cherché dans tout le Coran. <b>Fermé</b> : il
est écrit (comme segment, ou comme suite dans un verset) ; <b>ouvert</b> : il ne l'est nulle part. Un coin manquant
n'est jamais écrit ici comme une phrase : il est décrit par ses deux changements et leurs références. Aucun test
statistique sur cette page : les carrés seront comparés au hasard à l'échelle d'un cadre (lot 3).</p>
<p><b>{s['fleches']:,}</b> flèches, {s['axes']:,} places de changement ; <b>{s['carres']:,}</b> carrés dans
{s['groupes_avec_carres']} familles : {s['fermes_segment'] + s['fermes_verset']:,} fermés, {s['ouverts']:,} ouverts.</p>
{g1}{g2}
<div class='filters'><label>Famille <input id='fg' size='5' placeholder='ex. 1'></label>
<label>État <select id='fe'><option value=''>tous</option><option value='1'>fermés</option><option value='0'>ouverts</option></select></label>
<span id='cnt' class='small'></span></div>
{note}<div class='wrap'><table id='t'><tr><th>famille</th><th>texte de départ</th><th>premier changement</th>
<th>second changement</th><th>quatrième coin</th></tr>{''.join(rows)}</table></div>
<script>
const f=()=>{{const g=fg.value.trim().replace(/^G/i,'');let c=0;
for(const tr of document.querySelectorAll('#t tr[data-g]')){{
 const ok=(!g||tr.dataset.g===g)&&(!fe.value||tr.dataset.e===fe.value);tr.style.display=ok?'':'none';if(ok)c++;}}
cnt.textContent=c+' carrés';}};fg.oninput=f;fe.onchange=f;f();
</script>"""
    return page(f"Réseau — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(
        f"<tr><td>{NOMS[d]}</td><td class='n'>{x['fleches']:,}</td><td class='n'>{x['carres']:,}</td>"
        f"<td class='n'>{x['fermes_segment'] + x['fermes_verset']:,}</td><td class='n'>{x['ouverts']:,}</td>"
        f"<td><a href='reseau_{d}.html'>réseau</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Lot 2 bis : le réseau de variations (M-08)</h2>
<p>Flèches (paires de la vue « variation » à une zone), carrés et quatrième coin. Les familles sont les parties du
réseau ; les noyaux ne servent qu'à l'affichage.</p>
<div class='wrap'><table><tr><th>découpage</th><th>flèches</th><th>carrés</th><th>fermés</th><th>ouverts</th><th></th></tr>{rows}</table></div>"""

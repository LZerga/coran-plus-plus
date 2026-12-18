"""Page « Les racines » (JOURNAL M-49, M-52, M-102) : chaque racine, ses bases et ses صيغ (les formes écrites)."""

from __future__ import annotations

from . import ensembles as EN
from .pages import E, barres, page

N_BASES, N_COUPLES = 30, 15


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def _ar(t: str, taille: int = 16) -> str:
    return f"<bdi class='ar' style='font-size:{taille}px'>{E(t)}</bdi>"


def fiche(R: EN.Racine) -> str:
    sig = "".join(f"<tr><td class='ar'>{_ar(s.affichage, 18)}</td><td class='n'>{s.occurrences}</td><td class='n'>{len(s.sourates)}</td>"
                  f"<td class='ar l'>{' · '.join(f'{_ar(f)} <span class=small>{v}</span>' for f, v in s.formes.most_common(8))}"
                  f"{' …' if len(s.formes) > 8 else ''}</td></tr>" for s in R.sigha[:N_BASES])
    reste = f"<p class='small'>… et {len(R.sigha) - N_BASES} autres bases (table <code>ensembles_bases.csv</code>).</p>" \
        if len(R.sigha) > N_BASES else ""
    if R.couples:
        cpl = "".join(
            f"<tr><td>{'même base' if c['meme'] else 'autre base'}</td><td class='ar'>{' / '.join(_ar(s, 17) for s in c['sigha'])}</td>"
            f"<td class='n'>{c['paires']}</td><td class='ar l'>{' · '.join(f'{_ar(a)} / {_ar(b)} <span class=small>{k}</span>' for a, b, k in c['formes'])}</td>"
            f"<td class='refs'>{E(c['exemples'])}</td></tr>" for c in R.couples[:N_COUPLES])
        comp = (f"<p><b>Dans les متشابهات</b> : {R.paires} paires où deux صيغ de la racine se font face ; même base "
                f"{R.paires_meme} ({_pc(R.part_meme)}) ; {R.mobilisees} bases sur {len(R.sigha)} "
                f"mobilisées.</p><div class='wrap'><table><tr><th>sorte</th><th>bases</th><th>paires</th><th>صيغ face à face</th>"
                f"<th>exemples (verset / verset)</th></tr>{cpl}</table></div>")
    else:
        comp = "<p class='small'>Aucune substitution de cette racine dans les paires.</p>"
    return f"""<details class='fiche' data-t='{E(R.racine + ' ' + ' '.join(s.affichage for s in R.sigha))}'><summary>{_ar(R.racine, 19)}
<span class='small'> — {R.occurrences} occurrences, {len(R.sourates)} sourates, {len(R.formes)} <bdi>صيغ</bdi>, {len(R.sigha)} bases ;
{R.paires} paires</span></summary><div class='corps'>
<p><b>La racine</b> : la صيغة la plus fréquente ({_ar(R.formes.most_common(1)[0][0])}) fait {_pc(R.part_sigha_dominante)} des
occurrences ; la base la plus fréquente {_pc(R.part_dominante)} ; {R.pour_80} bases font 80 % des occurrences.</p>
<div class='wrap'><table><tr><th>base (sa صيغة la plus fréquente)</th><th>occurrences</th><th>sourates</th><th>ses صيغ (les formes écrites)</th></tr>
{sig}</table></div>{reste}{comp}</div></details>"""


def page_ensembles(ens: dict[str, EN.Racine], s: dict, c: dict, aya: dict | None, limites: dict) -> str:
    rs = sorted(ens.values(), key=lambda R: (-R.paires, -R.occurrences))
    g1 = barres(list(EN.TRANCHES_SIGHA), [("par leurs صيغ", [s["par_sigha"][t] for t in EN.TRANCHES_SIGHA], "var(--s1)"),
                                          ("par leurs bases", [s["par_bases"][t] for t in EN.TRANCHES_SIGHA], "var(--s2)")],
                "Racines selon le nombre de leurs صيغ et de leurs bases (Coran entier)")
    g2 = barres(["même base (une lettre ou un pronom change)", "autre base"],
                [("paires", [c["paires_meme"], c["paires"] - c["paires_meme"]], "var(--s3)")],
                "Deux صيغ d'une même racine face à face dans les paires (segments souples)")
    top = rs[:12]
    g4 = barres([R.racine for R in top], [("même base", [R.paires_meme for R in top], "var(--s3)"),
                                         ("autre base", [R.paires - R.paires_meme for R in top], "var(--s1)")],
                "Les 12 racines les plus substituées : paires par sorte", hauteur=210)
    ay = (f" En versets : {aya['paires']:,} paires, même base {_pc(aya['paires_meme'] / aya['paires'])}."
          if aya and aya["paires"] else "")
    corps = f"""
<style>.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}
.fiche .corps{{padding:2px 0 8px 18px}}.fiche p{{margin:4px 0}}td.l{{text-align:right;line-height:1.9}}#q{{font-size:18px;padding:4px 8px;width:min(100%,420px)}}</style>
<h1>Les racines : leurs bases et leurs صيغ</h1>
<p>Le Coran est fait de <bdi>صيغ</bdi> : une <b>صيغة</b> est le mot tel qu'il est écrit. La <b>racine</b> est l'ensemble des
<bdi>صيغ</bdi> qui la portent. La <b>base (الجذع)</b> est une catégorie d'analyse : la صيغة sans ses lettres collées ni ses pronoms
collés ; elle regroupe des <bdi>صيغ</bdi> (<bdi class='ar'>رَبّكَ</bdi>, <bdi class='ar'>رَبّكُم</bdi> : deux صيغ, une base).
Une racine se lit donc en trois niveaux : la racine, ses bases, ses <bdi>صيغ</bdi> (M-102, votre décision). Puis, dans
les paires, les places où deux صيغ d'une même racine se font face (M-49, M-52).</p>
<p><b>{s['racines']:,}</b> racines, {s['occurrences']:,} occurrences, <b>{s['sigha']:,}</b> <bdi>صيغ</bdi> regroupées en
<b>{s['bases']:,}</b> bases. {s['racines_une_sigha']:,} racines n'ont qu'une صيغة, {s['racines_une_base']:,} qu'une base.
{s['racines_en_substitution']:,} racines ont au moins une substitution dans les paires (elles portent
{s['occurrences_racines_en_substitution']:,} occurrences) ; elles y mobilisent {s['bases_mobilisees']:,} de leurs
{s['bases_des_racines_en_substitution']:,} bases.</p>
{g1}
<h2>Dans les متشابهات : même base ou autre base ?</h2>
<p>Quand deux صيغ d'une même racine se font face dans une paire (segments souples, toutes portes, table
<code>tachabuh_souple.csv</code>), soit la base reste la même et seule une lettre collée ou un pronom change, soit la base
change. <b>{c['paires']:,}</b> paires : même base <b>{_pc(c['paires_meme'] / c['paires'])}</b>, autre base
<b>{_pc(1 - c['paires_meme'] / c['paires'])}</b>.{ay}</p>
{g2}{g4}
<h2>Ce qui compte comme une autre base : votre règle, et les cas à signaler</h2>
<p class='small'>Décision de l'auteur (2026-11-30, M-52) : ce qui s'écrit autrement est autre. La base reste donc telle
quelle. Cas à signaler, où l'écriture seule sépare ce qu'on pourrait réunir : la ة devient ت devant un pronom
(<bdi class='ar'>ءَالِهَة</bdi> / <bdi class='ar'>ءَالِهَتنَا</bdi> : au moins {limites['ta']} bases) ;
<bdi class='ar'>لِلَّه</bdi> a une base à part de <bdi class='ar'>ٱللَّه</bdi> (la lettre ل et l'article se fondent dans
l'écriture). Ces cas comptent comme « autre base ».</p>
<h2>Les fiches, une par racine</h2>
<p class='small'>Par nombre de paires, puis par occurrences. Une fiche : la racine (chaque base, ses occurrences, ses
sourates, ses صيغ), puis ses substitutions dans les paires, avec les صيغ face à face et des exemples. Tables complètes :
<code>tables/ensembles_racines.csv</code>, <code>tables/ensembles_bases.csv</code>.</p>
<p><input id='q' placeholder='chercher une racine ou une forme' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(R) for R in rs)}
<script>
(function(){{const q=document.getElementById('q'),nq=document.getElementById('nq'),fs=[...document.querySelectorAll('.fiche')];
const nu=s=>s.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'').replace(/\\u0671/g,'\\u0627');
const tx=fs.map(f=>nu(f.dataset.t));
q.oninput=()=>{{const v=nu(q.value.trim());let n=0;fs.forEach((f,i)=>{{const ok=!v||tx[i].includes(v);f.style.display=ok?'':'none';if(ok)n++}});
nq.textContent=v?n+' fiches':''}};}})();
</script>"""
    return page("Les racines : bases et صيغ", corps)

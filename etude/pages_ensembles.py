"""Page « Ensembles des صيغ » (JOURNAL M-49, M-52) : le second moteur, premier pas."""

from __future__ import annotations

from . import ensembles as EN
from .pages import E, barres, page

N_SIGHA, N_COUPLES = 30, 15


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def nuage(rs: list[EN.Racine], titre: str) -> str:
    """Part observée de « même صيغة » (verticale) contre la part attendue (horizontale), une racine par point."""
    W, H, m = 560, 330, 40
    sx = lambda v: m + (W - m - 12) * v  # noqa: E731
    sy = lambda v: H - m - (H - m - 24) * v  # noqa: E731
    out = [f"<svg class='chart' width='{W}' height='{H}' role='img' aria-label='{E(titre)}' viewBox='0 0 {W} {H}'>",
           f"<text class='t' x='0' y='14'>{E(titre)}</text>",
           f"<line x1='{sx(0)}' y1='{sy(0)}' x2='{sx(1)}' y2='{sy(1)}' style='stroke:var(--grey);stroke-dasharray:4 3'/>"]
    for v in (0, 0.25, 0.5, 0.75, 1):
        out.append(f"<text x='{sx(v):.0f}' y='{H - m + 14}' text-anchor='middle'>{100 * v:.0f} %</text>")
        out.append(f"<text x='{m - 6}' y='{sy(v) + 4:.0f}' text-anchor='end'>{100 * v:.0f} %</text>")
    out.append(f"<line x1='{m}' x2='{W - 12}' y1='{sy(0)}' y2='{sy(0)}' style='stroke:var(--line)'/>")
    out.append(f"<line x1='{m}' x2='{m}' y1='{sy(0)}' y2='24' style='stroke:var(--line)'/>")
    for R in rs:
        col = "var(--s3)" if R.marque.startswith("plus") else "var(--s2)" if R.marque.startswith("moins") else "var(--grey)"
        rr = 2.5 + min(7, R.paires ** 0.5 / 4)
        out.append(f"<circle cx='{sx(R.attendu_meme):.1f}' cy='{sy(R.part_meme):.1f}' r='{rr:.1f}' "
                   f"style='fill:{col};fill-opacity:.65'><title>{E(R.racine)} · {R.paires} paires · observé "
                   f"{_pc(R.part_meme)} · attendu {_pc(R.attendu_meme)}</title></circle>")
    out.append(f"<text x='{W / 2:.0f}' y='{H - 6}' text-anchor='middle'>part attendue selon les fréquences des formes</text>")
    out.append("</svg>")
    leg = ("<span style='color:var(--s3)'>●</span> plus de même صيغة qu'attendu · "
           "<span style='color:var(--s2)'>●</span> moins · <span style='color:var(--grey)'>●</span> pas d'écart marqué "
           "(Benjamini-Hochberg 5 %) ; la taille du point suit le nombre de paires ; sur la diagonale, observé = attendu.")
    return f"<div class='wrap'>{''.join(out)}</div><div class='small'>{leg}</div>"


def _ar(t: str, taille: int = 16) -> str:
    return f"<bdi class='ar' style='font-size:{taille}px'>{E(t)}</bdi>"


def fiche(R: EN.Racine) -> str:
    sig = "".join(f"<tr><td class='ar'>{_ar(s.affichage, 18)}</td><td class='n'>{s.occurrences}</td><td class='n'>{len(s.sourates)}</td>"
                  f"<td class='ar l'>{' · '.join(f'{_ar(f)} <span class=small>{v}</span>' for f, v in s.formes.most_common(8))}"
                  f"{' …' if len(s.formes) > 8 else ''}</td></tr>" for s in R.sigha[:N_SIGHA])
    reste = f"<p class='small'>… et {len(R.sigha) - N_SIGHA} autres صيغ (table <code>ensembles_sigha.csv</code>).</p>" \
        if len(R.sigha) > N_SIGHA else ""
    if R.couples:
        cpl = "".join(
            f"<tr><td>{'même صيغة' if c['meme'] else 'autre صيغة'}</td><td class='ar'>{' / '.join(_ar(s, 17) for s in c['sigha'])}</td>"
            f"<td class='n'>{c['paires']}</td><td class='ar l'>{' · '.join(f'{_ar(a)} / {_ar(b)} <span class=small>{k}</span>' for a, b, k in c['formes'])}</td>"
            f"<td class='refs'>{E(c['exemples'])}</td></tr>" for c in R.couples[:N_COUPLES])
        comp = (f"<p><b>Dans les متشابهات</b> : {R.paires} paires où deux formes de la racine se font face ; même صيغة "
                f"{R.paires_meme} ({_pc(R.part_meme)}), attendu {_pc(R.attendu_meme)} "
                f"{'<span class=tag>' + E(R.marque) + '</span>' if R.marque else ''} ; {R.mobilisees} <bdi>صيغ</bdi> sur {len(R.sigha)} "
                f"mobilisées.</p><div class='wrap'><table><tr><th>sorte</th><th>صيغ</th><th>paires</th><th>formes face à face</th>"
                f"<th>exemples (verset / verset)</th></tr>{cpl}</table></div>")
    else:
        comp = "<p class='small'>Aucune substitution de cette racine dans les paires.</p>"
    return f"""<details class='fiche' data-t='{E(R.racine + ' ' + ' '.join(s.affichage for s in R.sigha))}'><summary>{_ar(R.racine, 19)}
<span class='small'> — {R.occurrences} occurrences, {len(R.sourates)} sourates, {len(R.sigha)} <bdi>صيغ</bdi>, {len(R.formes)} formes ;
{R.paires} paires</span>{' <span class=tag>' + E(R.marque) + '</span>' if R.marque else ''}</summary><div class='corps'>
<p><b>L'ensemble</b> : la صيغة dominante fait {_pc(R.part_dominante)} des occurrences ; liberté {R.liberte:.2f} bits ;
{R.pour_80} <bdi>صيغ</bdi> font 80 % des occurrences.</p>
<div class='wrap'><table><tr><th>صيغة</th><th>occurrences</th><th>sourates</th><th>formes écrites (avec lettres et pronoms collés)</th></tr>
{sig}</table></div>{reste}{comp}</div></details>"""


def page_ensembles(ens: dict[str, EN.Racine], s: dict, c: dict, aya: dict | None, limites: dict) -> str:
    rs = sorted(ens.values(), key=lambda R: (-R.paires, -R.occurrences))
    g1 = barres(list(EN.TRANCHES_SIGHA), [("racines", [s["par_sigha"][t] for t in EN.TRANCHES_SIGHA], "var(--s1)")],
                "Racines selon le nombre de صيغ de leur ensemble (Coran entier)")
    am = c["attendu_meme"] or 0
    g2 = barres(["même صيغة (lettre ou pronom)", "autre صيغة"],
                [("observé dans les متشابهات", [c["paires_meme"], c["paires"] - c["paires_meme"]], "var(--s3)"),
                 ("attendu selon les fréquences", [am * c["paires"], (1 - am) * c["paires"]], "var(--grey)")],
                "Substitutions de même racine dans les paires : observé et attendu (paires)")
    testees = [R for R in rs if R.q is not None]
    g3 = nuage(testees, f"Les {len(testees)} racines d'au moins {EN.PAIRES_MIN} paires : même صيغة observée et attendue")
    top = rs[:12]
    g4 = barres([R.racine for R in top], [("même صيغة", [R.paires_meme for R in top], "var(--s3)"),
                                         ("autre صيغة", [R.paires - R.paires_meme for R in top], "var(--s1)")],
                "Les 12 racines les plus substituées : paires par sorte", hauteur=210)
    ay = (f" En versets (contrôle) : {aya['paires']:,} paires, même صيغة {_pc(aya['paires_meme'] / aya['paires'])}, "
          f"attendu {_pc(aya['attendu_meme'])}." if aya and aya["paires"] else "")
    corps = f"""
<style>.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}
.fiche .corps{{padding:2px 0 8px 18px}}.fiche p{{margin:4px 0}}td.l{{text-align:right;line-height:1.9}}#q{{font-size:18px;padding:4px 8px;width:min(100%,420px)}}</style>
<h1>Les ensembles des صيغ, par racine</h1>
<p>M-49, M-52 : le <b>second moteur</b>, séparé du premier (paires, familles, cadres), sur la même base. Une متشابهة ne
s'y lit pas en identique / différent, mais par <b>substitution</b> : un mot est remplacé par un autre membre du même
ensemble. Ce premier pas décrit l'ensemble de chaque racine sur le Coran entier, puis place dans ces ensembles les
substitutions que font les paires. Une <b>صيغة</b> est ici une base (la forme sans ses lettres ni pronoms collés, M-46),
affichée par sa forme la plus fréquente. Notions : forme, racine, base ; pas de lemme ni de schème. Description
seulement.</p>
<p><b>{s['racines']:,}</b> racines, {s['occurrences']:,} occurrences, <b>{s['sigha']:,}</b> <bdi>صيغ</bdi> et {s['formes']:,} formes
écrites. {s['racines_une_sigha']:,} racines n'ont qu'une صيغة. {s['racines_en_substitution']:,} racines ont au moins une
substitution dans les paires (elles portent {s['occurrences_racines_en_substitution']:,} occurrences) ; elles y mobilisent
{s['sigha_mobilisees']:,} de leurs {s['sigha_des_racines_en_substitution']:,} <bdi>صيغ</bdi>.</p>
{g1}
<h2>Dans les متشابهات : même صيغة ou autre صيغة ?</h2>
<p>Quand deux formes d'une même racine se font face dans une paire (segments souples, toutes portes, table
<code>tachabuh_souple.csv</code>), soit la صيغة reste la même et seule une lettre ou un pronom change, soit la صيغة change.
<b>{c['paires']:,}</b> paires : même صيغة <b>{_pc(c['paires_meme'] / c['paires'])}</b>, contre <b>{_pc(c['attendu_meme'])}</b>
attendus si l'on tirait au hasard deux occurrences de formes différentes de la racine, selon les fréquences de ses formes
dans le Coran (contrôle interne, M-52). Racine par racine (au moins {EN.PAIRES_MIN} paires, {c['racines_testees']}
racines) : {c['marques_plus']} ont plus de même صيغة qu'attendu, {c['marques_moins']} moins (marque, pas un filtre).{ay}</p>
{g2}{g3}{g4}
<h2>Ce qui compte comme une autre صيغة : votre règle, et les cas à signaler</h2>
<p class='small'>Décision de l'auteur (2026-11-30) : une صيغة qui s'écrit autrement est une autre صيغة. La base reste donc
telle quelle. Cas à signaler, où l'écriture seule sépare ce qu'on pourrait réunir : la ة devient ت devant un pronom
(<bdi class='ar'>ءَالِهَة</bdi> / <bdi class='ar'>ءَالِهَتنَا</bdi> : au moins {limites['ta']} <bdi>صيغ</bdi>) ;
<bdi class='ar'>لِلَّه</bdi> a une base à part de <bdi class='ar'>ٱللَّه</bdi> (la lettre ل et l'article se fondent dans
l'écriture). Ces cas comptent comme « autre صيغة ».</p>
<h2>Les fiches, une par racine</h2>
<p class='small'>Par nombre de paires, puis par occurrences. Une fiche : l'ensemble (chaque صيغة, ses occurrences, ses
sourates, ses formes écrites), puis ses substitutions dans les paires, avec les formes face à face et des exemples
cliquables. Tables complètes : <code>tables/ensembles_racines.csv</code>, <code>tables/ensembles_sigha.csv</code>.</p>
<p><input id='q' placeholder='chercher une racine ou une forme' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(R) for R in rs)}
<script>
(function(){{const q=document.getElementById('q'),nq=document.getElementById('nq'),fs=[...document.querySelectorAll('.fiche')];
const nu=s=>s.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'').replace(/\\u0671/g,'\\u0627');
const tx=fs.map(f=>nu(f.dataset.t));
q.oninput=()=>{{const v=nu(q.value.trim());let n=0;fs.forEach((f,i)=>{{const ok=!v||tx[i].includes(v);f.style.display=ok?'':'none';if(ok)n++}});
nq.textContent=v?n+' fiches':''}};}})();
</script>"""
    return page("Ensembles des صيغ", corps)

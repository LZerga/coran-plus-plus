"""Page « Les racines dans le Coran » (M-52, M-102, M-121), moteur 1 : chaque racine, ses bases, ses صيغ, ses places, ses
voisins, sur tout le Coran. Aucune paire ici ; les صيغ face à face : `pages_racines_paires`."""

from __future__ import annotations

from . import ensembles as EN
from .pages import E, nb, page

N_BASES, N_VOISINS = 30, 10
STYLE = """<style>.fiche{border-bottom:1px solid var(--line);padding:4px 0}.fiche summary{cursor:pointer}
.fiche .corps{padding:2px 0 8px 18px}.fiche p{margin:4px 0}td.l{text-align:right;line-height:1.9}.liste{line-height:2.1}
.pr{border-bottom:1px solid var(--line);padding:6px 0}.pl{margin:2px 0;font-size:13px}
#q{font-size:18px;padding:4px 8px;width:min(100%,420px)}</style>"""
CHERCHER = """<script>
(function(){const q=document.getElementById('q'),nq=document.getElementById('nq'),fs=[...document.querySelectorAll('.fiche')];
const nu=s=>s.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'').replace(/\\u0671/g,'\\u0627');
const tx=fs.map(f=>nu(f.dataset.t));
q.oninput=()=>{const v=nu(q.value.trim());let n=0;fs.forEach((f,i)=>{const ok=!v||tx[i].includes(v);f.style.display=ok?'':'none';if(ok)n++});
nq.textContent=v?n+' fiches':''};
function aller(){if(!location.hash)return;const x=document.getElementById(decodeURIComponent(location.hash.slice(1)));
if(x){x.open=true;x.scrollIntoView()}}window.addEventListener('hashchange',aller);aller()})();
</script>"""


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def _ar(t: str, taille: int = 16) -> str:
    return f"<bdi class='ar' style='font-size:{taille}px'>{E(t)}</bdi>"


def _voisins(titre: str, c) -> str:
    v = " · ".join(f"{_ar(w)} <span class='small'>{nb(n)}</span>" for w, n in c.most_common(N_VOISINS))
    return f"<tr><td>{titre}</td><td class='ar l'>{v or '—'}{' …' if len(c) > N_VOISINS else ''}</td></tr>"


def fiche(R: EN.Racine, dans_paires: bool) -> str:
    sig = "".join(f"<tr><td class='ar'>{_ar(s.affichage, 18)}</td><td class='n'>{nb(s.occurrences)}</td><td class='n'>{len(s.sourates)}</td>"
                  f"<td class='ar l'>{' · '.join(f'{_ar(f)} <span class=small>{v}</span>' for f, v in s.formes.most_common(8))}"
                  f"{' …' if len(s.formes) > 8 else ''}</td></tr>" for s in R.sigha[:N_BASES])
    reste = f"<p class='small'>… et {len(R.sigha) - N_BASES} autres bases (table <code>ensembles_bases.csv</code>).</p>" \
        if len(R.sigha) > N_BASES else ""
    pl = "".join(f"<p class='pl'>{_ar(f, 18)} ({nb(n)}) : {' '.join(_verset(x) for x in R.places[f])}</p>" for f, n in R.formes.most_common())
    sou = " · ".join(f"{s} ({n})" for s, n in sorted(R.par_sourate.items(), key=lambda x: (-x[1], x[0]))[:15])
    lien = f" <a href='racines_paires.html#r-{E(R.racine)}'>La racine dans les paires</a>." if dans_paires else ""
    place = ", ".join(f"{p} {nb(R.place[p])}" for p in EN.PLACES if R.place[p])
    return f"""<details class='fiche' id='r-{E(R.racine)}' data-t='{E(R.racine + ' ' + ' '.join(R.formes))}'><summary>{_ar(R.racine, 19)}
<span class='small'> — {nb(R.occurrences)} occurrences, {len(R.sourates)} sourates, {len(R.formes)} <bdi>صيغ</bdi>, {len(R.sigha)} bases</span></summary><div class='corps'>
<p>La صيغة la plus fréquente ({_ar(R.formes.most_common(1)[0][0])}) fait {_pc(R.part_sigha_dominante)} des
occurrences ; la base la plus fréquente {_pc(R.part_dominante)} ; {R.pour_80} base{'s font' if R.pour_80 > 1 else ' fait'} 80 % des occurrences.{lien}</p>
<div class='wrap'><table><tr><th>base (sa صيغة la plus fréquente)</th><th>occurrences</th><th>sourates</th><th>ses صيغ (les formes écrites)</th></tr>
{sig}</table></div>{reste}
<div class='wrap'><table><tr><th>ses voisins dans le segment</th><th>les plus fréquents</th></tr>{_voisins("le mot avant", R.avant)}{_voisins("le mot après", R.apres)}
{_voisins("la racine avant", R.racine_avant)}{_voisins("la racine après", R.racine_apres)}</table></div>
<p class='small'>Place dans le segment : {place}. Sourates : {sou}{' …' if len(R.par_sourate) > 15 else ''}.</p>
<details><summary class='small'>toutes ses places, صيغة par صيغة</summary>{pl}</details></div></details>"""


def _verset(ref: str) -> str:
    return ":".join(ref.split(":")[:2])


def page_ensembles(ens: dict[str, EN.Racine], s: dict, limites: dict, dans_paires: set[str] = frozenset()) -> str:
    rs = sorted(ens.values(), key=lambda R: (-R.occurrences, R.racine))
    tr = "".join(f"<tr><td>{t}</td><td class='n'>{nb(s['par_sigha'][t])}</td><td class='n'>{nb(s['par_bases'][t])}</td></tr>" for t in EN.TRANCHES_SIGHA)
    corps = f"""{STYLE}
<h1>Les racines dans le Coran</h1>
<p>Chaque racine prise en elle-même, <b>dans tout le Coran</b>, sans regarder les paires (M-121) : ses bases, ses
<bdi>صيغ</bdi>, ses places, ses voisins. Quelle صيغة fait face à quelle autre quand deux textes se ressemblent est une autre
question : <a href='racines_paires.html'>les racines dans les paires</a>.</p>
<p>Une <b>صيغة</b> est le mot tel qu'il est écrit. La <b>racine</b> est l'ensemble des
<bdi>صيغ</bdi> qui la portent. La <b>base (الجذع)</b> est une catégorie d'analyse : la صيغة sans ses lettres collées ni ses pronoms
collés ; elle regroupe des <bdi>صيغ</bdi> (<bdi class='ar'>رَبّكَ</bdi>, <bdi class='ar'>رَبّكُم</bdi> : deux صيغ, une base). Une racine se lit
donc en trois niveaux : la racine, ses bases, ses <bdi>صيغ</bdi> (M-102, votre décision).</p>
<p><b>{nb(s['racines'])}</b> racines, {nb(s['occurrences'])} occurrences, <b>{nb(s['sigha'])}</b> <bdi>صيغ</bdi> regroupées en
<b>{nb(s['bases'])}</b> bases. {nb(s['racines_une_sigha'])} racines n'ont qu'une صيغة, {nb(s['racines_une_base'])} qu'une base.</p>
<div class='wrap'><table><tr><th>nombre</th><th class='n'>racines qui ont ce nombre de صيغ</th><th class='n'>racines qui ont ce nombre de bases</th></tr>{tr}</table></div>
<h2>Comment lire une fiche</h2>
<ul><li><b>Le mot avant, le mot après</b> : dans le même segment ; rien ne passe par-dessus une pause.</li>
<li><b>La racine avant, la racine après</b> : la plus proche dans le segment, en sautant les mots sans racine.</li>
<li><b>Toutes ses places</b> : un clic sur une référence ouvre le verset.</li></ul>
<h2>Ce qui compte comme une autre base : votre règle, et les cas à signaler</h2>
<p class='small'>Décision de l'auteur (2026-11-30, M-52) : ce qui s'écrit autrement est autre. La base reste donc telle
quelle. Cas à signaler, où l'écriture seule sépare ce qu'on pourrait réunir : la ة devient ت devant un pronom
(<bdi class='ar'>ءَالِهَة</bdi> / <bdi class='ar'>ءَالِهَتنَا</bdi> : au moins {limites['ta']} bases) ;
<bdi class='ar'>لِلَّه</bdi> a une base à part de <bdi class='ar'>ٱللَّه</bdi> (la lettre ل et l'article se fondent dans
l'écriture).</p>
<h2>Les fiches, une par racine</h2>
<p class='small'>Par nombre d'occurrences. Tables complètes : <code>tables/ensembles_racines.csv</code>,
<code>tables/ensembles_bases.csv</code>, <code>tables/inventaire_mots.csv</code> (un mot par ligne).</p>
<p><input id='q' placeholder='chercher une racine ou une forme' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(R, R.racine in dans_paires) for R in rs)}
{CHERCHER}"""
    return page("Les racines dans le Coran", corps)

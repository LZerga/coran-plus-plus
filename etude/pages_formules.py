"""Page « Formules » (JOURNAL M-43, M-48) : une fiche par formule."""

from __future__ import annotations

from . import formules as FO
from .pages import E, NOMS, barres, page

N_FICHES, N_COURTES = 400, 120
PAIRES = ("<!-- paires -->", "<!-- /paires -->")          # M-135 : les paires d'une seule formule, écrites par `epars_problemes`

LIENS = """<p>À côté du <a href='registre_souple.html'>registre</a>, qui part de deux textes, cette page part de la suite de mots qui revient (M-146). On y lit aussi
<a href='#paires'>les paires qui ne tiennent qu'à une formule</a> et <a href='#fixes'>celles que tient une seule partie fixe de trois mots</a>, à la fin de la page.</p>"""


def _mots(c, n: int = 8) -> str:
    return " · ".join(f"<bdi class='ar' style='font-size:16px'>{E(w)}</bdi> <span class='small'>{v}</span>"
                      for w, v in c.most_common(n))


def _liste(xs: list[tuple[str, int]], n: int = 8) -> str:
    if not xs:
        return "<span class='small'>—</span>"
    reste = f" <span class='small' dir='ltr'>(+ {len(xs) - n})</span>" if len(xs) > n else ""
    return " · ".join(f"<bdi class='ar' style='font-size:16px'>{E(g)}</bdi> <span class='small'>{c}</span>"
                      for g, c in xs[:n]) + reste


def fiche(f: FO.Formule) -> str:
    pl = " · ".join(f"{p} {f.places[p]}" for p in FO.PLACES if f.places[p])
    fin = f.places["fin"] + f.places["tout le segment"]
    marque = " <span class='tag'>formule courte</span>" if f.courte else ""
    refs = " ".join(f.refs[:40]) + (f" … ({len(f.refs)} versets)" if len(f.refs) > 40 else "")
    return f"""<details class='fiche' data-t='{E(f.texte)}'><summary><bdi class='ar' style='font-size:19px'>{E(f.texte)}</bdi>{marque}
<span class='small'> — {f.occurrences} occurrences, {len(f.sourates)} sourates, {len(f.mots)} mots</span></summary>
<div class='corps'>
<p><b>Place</b> (occurrences) : {pl}. <b>Entière</b> (tout le segment) : {f.entiere} ; <b>partagée</b> : {f.partagee}.
<b>Fin de verset</b> : {f.fin_verset} des {fin} occurrences qui finissent leur segment.</p>
<p><b>Avant</b> ({FO.harris(f.avant)} sortes), le nombre après chaque mot :</p><div class='l' dir='rtl'>{_mots(f.avant)}</div>
<p><b>Après</b> ({FO.harris(f.apres)} sortes) :</p><div class='l' dir='rtl'>{_mots(f.apres)}</div>
<p><b>Plus longues qui la contiennent</b> ({len(f.plus_longues)}) :</p><div class='l' dir='rtl'>{_liste(f.plus_longues)}</div>
<p><b>Plus courtes qu'elle contient</b> ({len(f.plus_courtes)}) :</p><div class='l' dir='rtl'>{_liste(f.plus_courtes)}</div>
<p class='small'>Sourates : {', '.join(map(str, f.sourates[:60]))}{' …' if len(f.sourates) > 60 else ''}</p>
<p class='refs' style='max-width:none'>{E(refs)}</p></div></details>"""


def page_formules(fs: list[FO.Formule], decoupage: str) -> str:
    s = FO.resume(fs)
    g1 = barres(list(FO.TRANCHES_MOTS), [("formules", [s["par_mots"][t] for t in FO.TRANCHES_MOTS], "var(--s1)")],
                "Formules selon leur nombre de mots")
    g2 = barres(list(FO.TRANCHES_SOURATES), [("formules", [s["par_sourates"][t] for t in FO.TRANCHES_SOURATES], "var(--s3)")],
                "Formules de 3 mots ou plus selon le nombre de sourates qui les portent")
    g3 = barres(list(FO.PLACES), [("occurrences", [s["places"][p] for p in FO.PLACES], "var(--s2)")],
                "Place des formules (3 mots ou plus) dans leurs segments, par occurrence")
    longues = [f for f in fs if not f.courte]
    courtes = [f for f in fs if f.courte]
    fin = s["places"]["fin"] + s["places"]["tout le segment"]
    corps = f"""
<style>.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}
.fiche .corps{{padding:2px 0 8px 18px}}.fiche p{{margin:4px 0}}.fiche .l{{text-align:right;line-height:1.9;margin:0 0 4px}}#q{{font-size:18px;padding:4px 8px;width:min(100%,420px)}}</style>
<h1>Les formules — {NOMS[decoupage]}</h1>
<p>M-43, M-48. Le mot « formule » n'a plus qu'un sens : <b>une suite fixe de mots identiques qui revient</b>. C'est un
جزء fermé d'au moins 3 mots (présent dans au moins deux textes, pas toujours prolongé de la même façon), ou un segment
d'au moins 3 mots répété tel quel. Une suite de 2 mots dont l'un au moins est un mot plein (à racine, ou un nom propre) ou un mot peu fréquent
est une <b>formule courte</b>, gardée et marquée (M-48, M-135). Une formule est <b>entière</b> là où elle fait tout le segment, <b>partagée</b> là où elle
est prise dans un texte plus long. La vue de paires qui s'appelait « formule » s'appelle désormais « partage ».
Description seulement : aucun test, aucune interprétation.</p>
{LIENS if decoupage == 'souple' else ''}
<p><b>{s['formules']:,}</b> formules de 3 mots ou plus, dont {s['dans_2_sourates_ou_plus']:,} dans au moins deux sourates ;
{s['seulement_entieres']:,} ne sont jamais prises dans un texte plus long (répétitions seules), {s['seulement_partagees']:,}
ne font jamais tout un segment. <b>{s['courtes']:,}</b> formules courtes. {s['occurrences']:,} occurrences des formules de
3 mots ou plus ; sur les {fin:,} qui finissent leur segment, {s['fin_verset']:,} finissent aussi le verset.</p>
{g1}{g2}{g3}
<h2>Les fiches</h2>
<p class='small'>Les {N_FICHES} formules de 3 mots ou plus les plus répandues, puis les {N_COURTES} formules courtes les plus
répandues. Cliquez sur une formule pour ouvrir sa fiche : place, fin de verset, ce qui vient avant et après (le nombre
de sortes est la variété de M-41 : 1 = la suite continue toujours de la même façon), le dégradé (formules plus longues
et plus courtes, avec leurs occurrences), les versets (cliquables). Toutes les formules sont dans
<code>tables/formules_{decoupage}.csv</code>.</p>
<p><input id='q' placeholder='chercher (avec ou sans voyelles)' dir='rtl'> <span id='nq' class='small'></span></p>
<h2>Formules de 3 mots ou plus</h2>
{''.join(fiche(f) for f in longues[:N_FICHES])}
<h2>Formules courtes (2 mots)</h2>
{''.join(fiche(f) for f in courtes[:N_COURTES])}
{PAIRES[0] + PAIRES[1] if decoupage == 'souple' else ''}
<script>
(function(){{const q=document.getElementById('q'),nq=document.getElementById('nq'),fs=[...document.querySelectorAll('.fiche')];
const nu=s=>s.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'').replace(/\\u0671/g,'\\u0627');
const tx=fs.map(f=>nu(f.dataset.t));
q.oninput=()=>{{const v=nu(q.value.trim());let n=0;fs.forEach((f,i)=>{{const ok=!v||tx[i].includes(v);f.style.display=ok?'':'none';if(ok)n++}});
nq.textContent=v?n+' fiches':''}};}})();
</script>"""
    return page(f"Formules — {NOMS[decoupage]}", corps)


def section_accueil(s: dict, decoupage: str = "souple") -> str:
    return f"""
<h2>Les formules (M-48)</h2>
<p>{s['formules']:,} formules de 3 mots ou plus et {s['courtes']:,} formules courtes (2 mots) :
<a href='formules_{decoupage}.html'>page des formules</a>.</p>"""

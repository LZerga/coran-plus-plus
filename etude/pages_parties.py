"""Page « Les parties communes » (JOURNAL M-65 ; M-76 : on ne dit plus « groupe ») : la fiche de chaque partie commune
(même forme, même partie commune), rangée
avec ses prolongements ; recherche par mot, filtre par forme."""

from __future__ import annotations

import collections

from . import cases as CA
from . import parties as PA
from .mots import lettres
from .pages import E, NOMS, barres, page
from .pages_tableau import NOMS_FORMES, SCHEMA

COURTS = {"cadre x ▢ y": "cadre", "chaîne x ▢ y ▢ z": "chaîne", "début commun x ▢": "début commun",
          "fin commune ▢ y": "fin commune", "milieu ▢ x ▢": "milieu", "croisée": "croisée"}
ORDRE_FORMES = tuple(COURTS)
STYLE = """<style>
.fiche{border-bottom:1px solid var(--line);padding:3px 0}.fiche>summary{cursor:pointer;font-size:14px}
.fiche .corps{padding:4px 0 8px 18px}.fiche .corps p{margin:4px 0}
.arx{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:17px;unicode-bidi:isolate}
.sch{display:inline-block;min-width:54px;font-size:12px;color:var(--ink2)}
.rem{direction:rtl;text-align:right;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:16px;line-height:1.8}
.rem .k{font-family:system-ui,sans-serif;font-size:11px;color:var(--ink2)}
.vu{outline:2px solid var(--s2);outline-offset:2px}
ul.arbre{list-style:none;padding-left:18px;margin:2px 0}ul.arbre li{font-size:13px;color:var(--ink2)}
#barre{position:sticky;top:0;background:var(--bg);z-index:5;padding:6px 0;border-bottom:1px solid var(--line)}
</style>"""
SCRIPT = r"""<script>
(function(){
const q=document.getElementById('q'),ff=document.getElementById('ff'),ft=document.getElementById('ft'),nb=document.getElementById('nb');
const els=[...document.querySelectorAll('[data-l]')];
const norm=s=>s.replace(/[\p{Mn}ـ]/gu,'').replace(/ٱ/g,'ا').trim();
let minuteur=null;
function filtrer(){const v=norm(q.value),f=ff.value,t=+ft.value||0;let n=0;
 for(const e of els){const ok=(!v||e.dataset.l.includes(v))&&(!f||e.dataset.f===f)&&(+e.dataset.t>=t);
  e.style.display=ok?'':'none';n+=ok;}nb.textContent=n.toLocaleString('fr');}
q.addEventListener('input',()=>{clearTimeout(minuteur);minuteur=setTimeout(filtrer,200);});
ff.addEventListener('change',filtrer);ft.addEventListener('change',filtrer);
function ouvrir(){const id=decodeURIComponent(location.hash.slice(1));const e=id&&document.getElementById(id);if(!e)return;
 e.style.display='';if(e.tagName==='DETAILS')e.open=true;document.querySelectorAll('.vu').forEach(x=>x.classList.remove('vu'));
 e.classList.add('vu');e.scrollIntoView({block:'center'});}
window.addEventListener('hashchange',ouvrir);ouvrir();filtrer();
})();
</script>"""
TEXTES_FICHE = 3          # à partir de 3 textes, une fiche dépliable ; à 2 textes (une paire), une ligne du tableau


def _n(k: int, mot: str) -> str:
    return f"{k} {mot}{'s' if k > 1 else ''}"


def _cle(partie: str) -> str:
    return lettres(partie).replace("ٱ", "ا")


def _lien(g: str | None, par: dict[str, PA.Partie], liens: set[str] | None = None) -> str:
    if not g:
        return "<span class='small'>aucune</span>"
    p = par[g]
    a = f"<a href='#{g}'>{g}</a>" if liens is None or g in liens else f"<span class='small'>{g}</span>"
    return f"{a} <bdi class='arx'>{E(p.partie)}</bdi> <span class='small'>({p.textes} textes)</span>"


MOTS_MAX = 8              # un remplissage plus long est coupé à l'affichage (il est entier dans la table)


def _court(w: str) -> str:
    m = w.split()
    return w if len(m) <= MOTS_MAX else " ".join(m[:MOTS_MAX]) + " …"


def _remplissages(c: CA.Case, n: int = 10) -> str:
    items = [f"{E(_court(w))} <span class='k'>×{k}</span>" for w, k in c.remplissages.most_common(n)]
    reste = len(c.remplissages) - n
    return " · ".join(items) + (f" <span class='k'>… et {reste} autres</span>" if reste > 0 else "")


def _lecture(c: CA.Case) -> str:
    ar = sum(c.a_racine.values())
    pm = c.part_meme_racine
    out = f"{ar} à racine ({len(c.racines)} racines)"
    if c.autres:
        out += " ; " + ", ".join(f"{k} {v}" for k, v in c.autres.most_common())
    out += f" ; même racine : {'—' if pm is None else f'{100 * pm:.0f} %'} ; <b>{E(c.genre)}</b>"
    if c.sorte == "cadre" and c.etendu:
        out += f" ; lecture étendue (M-54) : {E(c.etendu['genre'])}"
    return out


def fiche(p: PA.Partie, par: dict[str, PA.Partie], T, liens: set[str] | None = None) -> str:
    refs = sorted({T[t].refs[0] for t in p.pos}, key=lambda s: tuple(int(z) for z in s.split(":")))
    tete = (f"<b>{p.groupe}</b> <span class='sch'>{E(SCHEMA[p.forme])}</span> <bdi class='arx'>{E(p.partie)}</bdi> "
            f"<span class='small'>— {p.textes} textes, {len(p.paires)} paires · {E(NOMS_FORMES[p.forme])}</span>")
    corps = [f"<p class='small'>Composition : {E(p.composition)}"
             + (f" ; formule de l'inventaire M-48 : {p.formule} segments dans tout le Coran" if p.formule else "") + "</p>"]
    if p.continue_ and p.forme in PA.CO.CONTINUES:
        pl = (f"plus courte : {_lien(p.parent, par, liens)}" if p.parent else "pas de partie commune plus courte du côté fixe")
        if p.enfants:
            en = "<br>".join(_lien(g, par, liens) for g in p.enfants[:12])
            pl += f"<br>plus longues ({len(p.enfants)}) :<br>{en}" + (" …" if len(p.enfants) > 12 else "")
        corps.append(f"<p class='small'><b>Prolongements</b> : {pl}</p>")
    elif p.morceaux:
        corps.append("<p class='small'><b>Ses morceaux</b> : "
                     + " ; ".join(f"<bdi class='arx'>{E(m)}</bdi> → {_lien(g, par, liens) if g else 'aucune'}"
                                  for m, g in p.morceaux) + "</p>")
    if p.cases:
        lignes = "".join(f"<tr><td class='small'>{E(PA.NOM_SORTE[c.sorte])}<br><bdi class='arx'>{E(c.fixe)}</bdi></td>"
                         f"<td class='rem'>{_remplissages(c)}</td><td class='small'>{_lecture(c)}</td></tr>"
                         for c in p.cases)
        corps.append(f"<div class='wrap'><table><tr><th>case</th><th>remplissages (un par texte)</th><th>lecture</th></tr>"
                     f"{lignes}</table></div>")
    else:
        corps.append("<p class='small'>Forme croisée : l'ordre change, pas de case.</p>")
    pl = ", ".join(f"{k} {v}" for k, v in p.places.most_common())
    clo = (f"la partie finit {_n(p.cloture_textes, 'texte')} ({_n(p.cloture_occ, 'occurrence')}, dont "
           f"{p.cloture_fin_verset} en fin de verset)" if p.cloture_textes else "la partie ne finit aucun texte")
    corps.append(f"<p class='small'><b>Place</b> : {pl} ; <b>clôture</b> : {clo}.</p>")
    corps.append(f"<div class='refs' style='max-width:none'>{E(' '.join(refs[:60]))}{' …' if len(refs) > 60 else ''}</div>")
    return (f"<details class='fiche' id='{p.groupe}' data-l='{E(_cle(p.partie))}' data-f='{ORDRE_FORMES.index(p.forme)}' "
            f"data-t='{p.textes}'><summary>{tete}</summary><div class='corps'>{''.join(corps)}</div></details>")


def ligne(p: PA.Partie, T) -> str:
    refs = " ; ".join(sorted({T[t].refs[0] for t in p.pos}, key=lambda s: tuple(int(z) for z in s.split(":"))))
    cases = "<br>".join(f"<span class='small'>{E(PA.NOM_SORTE[c.sorte])} :</span> "
                        + " / ".join(E(_court(w)) for w in c.remplissages) for c in p.cases) or "<span class='small'>croisée</span>"
    return (f"<tr id='{p.groupe}' data-l='{E(_cle(p.partie))}' data-f='{ORDRE_FORMES.index(p.forme)}' data-t='{p.textes}'>"
            f"<td class='small'>{p.groupe}</td><td class='small'>{E(SCHEMA[p.forme])}</td>"
            f"<td class='rem'>{E(p.partie)}</td><td class='refs'>{E(refs)}</td><td class='rem'>{cases}</td>"
            f"<td class='small'>{E(', '.join(p.places))}</td></tr>")


def _branche(g: str, par: dict[str, PA.Partie], liens: set[str] | None = None, niveau: int = 0) -> str:
    p = par[g]
    sous = ""
    if p.enfants and niveau < 3:
        sous = "<ul class='arbre'>" + "".join(f"<li>{_branche(e, par, liens, niveau + 1)}</li>" for e in p.enfants[:6]) + \
               ("<li>…</li>" if len(p.enfants) > 6 else "") + "</ul>"
    return f"{_lien(g, par, liens)}{sous}"


def _descendants(g: str, par: dict[str, PA.Partie]) -> int:
    return sum(1 + _descendants(e, par) for e in par[g].enfants)


def page_parties(r, ps: list[PA.Partie], s: dict) -> str:
    par = {p.groupe: p for p in ps}
    T = r.textes
    d = r.decoupage
    g1 = barres([COURTS[f] for f in ORDRE_FORMES], [("parties communes", [s["par_forme"].get(f, 0) for f in ORDRE_FORMES],
                                                     "var(--s1)")], "Les parties communes, par forme")
    tp = s["textes_par_groupe"]
    g2 = barres(list(tp), [("parties communes", list(tp.values()), "var(--s1)")], "Les parties communes, par nombre de textes")
    gen = s["genres"]
    cols = ("var(--s3)", "var(--s1)", "var(--s2)", "var(--grey)")
    g3 = barres([PA.NOM_SORTE[x] for x in PA.SORTES], [(g, [gen[x][g] for x in PA.SORTES], col)
                                                       for g, col in zip(CA.SORTES_CASE, cols)],
                "Les cases des fiches, par sorte", hauteur=220,
                notes=[f"{s['cases'][x]:,} cases" for x in PA.SORTES])
    g4 = barres(list(PA.PLACES), [("textes", [s["places"][x] for x in PA.PLACES], "var(--s3)")],
                "La place de la partie dans chaque texte (un texte compte dans chacune de ses parties communes)")
    ctl = s.get("controle", {})
    lc = s.get("lecture_cases", {})

    def _ctl(fam, nom):
        if fam not in ctl:
            return ""
        c = ctl[fam]
        return (f"<li>{nom} : deux remplissages différents à racine sont de même racine dans "
                f"<b>{100 * c['part_meme_racine']:.1f} %</b> des couples ; au hasard (les mêmes remplissages rebattus "
                f"entre les cases de même sorte, {c['tirages']} tirages, graine {c['graine']}) : "
                f"{100 * c['hasard_part_moyenne']:.1f} % en moyenne, {100 * c['hasard_part_max']:.1f} % au plus "
                f"({c['cases']:,} cases, {c['remplissages_a_racine']:,} remplissages à racine). Une marque, pas un filtre."
                f"</li>")

    clo = s["cloture"]
    racines = [p.groupe for p in ps if p.continue_ and p.forme in PA.CO.CONTINUES and p.parent is None and p.enfants]
    racines.sort(key=lambda g: (-_descendants(g, par), -par[g].textes, g))
    grands = [p for p in ps if p.textes >= TEXTES_FICHE]
    petits = [p for p in ps if p.textes < TEXTES_FICHE]
    liens = {p.groupe for p in (ps if d == "souple" else grands)}     # les groupes présents sur la page
    branches = "".join(f"<li>{_branche(g, par, liens)}</li>" for g in racines[:10])
    fiches = "".join(fiche(p, par, T, liens) for p in grands)
    # versets : les groupes de deux textes restent dans la table seulement (la page dépasserait 14 Mo)
    lignes = "".join(ligne(p, T) for p in petits) if d == "souple" else ""
    opts = "".join(f"<option value='{i}'>{E(COURTS[f])}</option>" for i, f in enumerate(ORDRE_FORMES))
    corps = f"""{STYLE}
<h1>Les parties communes — {NOMS[d]}</h1>
<p><b>M-65</b> (2026-12-01), décision de l'auteur M-60 (2) ; c'est la fiche commune de M-49, qui réunit les cadres et les
أجزاء en une seule liste (remaniement 2) et porte l'analyse du جزء : avant, après, place, clôture (remaniement 3). Une fiche
par <b>partie commune</b> : toutes les paires qui ont la même partie commune à la même place (même forme ; M-64), sans
proche en proche. {s['groupes']:,} parties communes. Chaque texte compte une fois. Description seulement.</p>
<p><b>Deux chemins (M-76).</b> Une partie commune n'est pas une <b>famille</b> (des textes reliés de proche en proche :
un même texte qui varie ; page <a href='familles_{d}.html'>Familles</a>). Une partie commune peut être dans une famille,
en traverser plusieurs, ou n'en toucher aucune. Chemin d'analyse : la partie commune → sa fiche → ses cases → les
ensembles des صيغ (<a href='cases.html'>Cases</a>, <a href='ensembles.html'>Ensembles</a>). Les parties communes sont
rangées par leur <b>forme</b> (où elles sont dans les textes), puis par leurs <b>prolongements</b> (de la plus courte à la
plus longue), et par leur nombre de textes.</p>
<ol><li><b>La partie</b> : ses mots (les morceaux séparés par « … »), sa forme, sa composition, ses textes et ses paires.</li>
<li><b>Ses prolongements</b> : pour une partie d'un seul tenant, la partie plus courte du côté fixe et les parties plus longues
qui en partent (l'arbre de M-60) ; pour une partie en plusieurs morceaux (un cadre « x … y », une chaîne…), ses morceaux,
quand ils sont eux-mêmes une partie commune.</li>
<li><b>Ce qui change autour</b> : les cases. Le trou entre deux morceaux (tout son remplissage) ; du côté ouvert, le mot
<b>avant</b> (fin commune, milieu) ou <b>après</b> (début commun, milieu) la partie ; « bord » quand la partie touche le
bord du texte. Chaque case est lue par les ensembles, comme les cases de M-53 : mots à racine, part « même racine » parmi
les couples de remplissages différents, sorte de la case (un seul ensemble, un ensemble dominant, dispersée, pas
assez).</li>
<li><b>Place et clôture</b> : où la partie se trouve dans chaque texte ; les textes qu'elle finit, et parmi leurs
occurrences, celles qui finissent un verset.</li></ol>
{g1}{g2}
<h2>Prolongements et morceaux</h2>
<p>Parties d'un seul tenant (début commun, fin commune, milieu) : {s['continues']:,} ; {s['avec_parent']:,} ont une partie
plus courte du côté fixe, {s['avec_enfants']:,} ont des parties plus longues. Parties en plusieurs morceaux : {s['en_morceaux']:,}
({s['morceaux']:,} morceaux) ; {s['morceaux_avec_groupe']:,} morceaux sont eux-mêmes une partie commune d'un seul tenant,
et {s['en_morceaux_tous_trouves']:,} parties ont tous leurs morceaux parmi les parties communes. {s['formules']:,} parties sont des
formules de l'inventaire M-48.</p>
<p class='small'>Les plus grandes branches (du plus court au plus long ; six prolongements au plus par niveau) :</p>
<ul class='arbre'>{branches}</ul>
<h2>Ce qui change autour</h2>
{g3}
<ul>{_ctl('cadre', 'Entre deux morceaux (comme les cadres de M-53)')}{_ctl('formule', 'Avant et après (comme les formules de M-53)')}</ul>
<h2>Place et clôture</h2>
{g4}
<p>La partie finit {clo['textes']:,} textes (dans leurs parties communes) ; leurs {clo['occurrences']:,} occurrences dans le Coran
finissent un verset {clo['fin_de_verset']:,} fois.{' Ici chaque texte est un verset : la clôture du texte est toujours une fin de verset.' if d == 'aya' else ''}</p>
<h2>Les fiches</h2>
<div id='barre' class='filters'>
<label>Mot <input id='q' placeholder='ex. يَٰأَيُّهَا' size='22'></label>
<label>Forme <select id='ff'><option value=''>toutes</option>{opts}</select></label>
<label>Textes <select id='ft'><option value='0'>tous</option><option>3</option><option>5</option><option>10</option>
<option>20</option></select></label>
<span class='small'><span id='nb'></span> parties communes affichées</span></div>
<p class='small'>Un remplissage de plus de {MOTS_MAX} mots est coupé à l'affichage. La recherche se fait sur les lettres
(sans les signes). À partir de {TEXTES_FICHE} textes, une fiche à
déplier ({len(grands):,} parties) ; les parties de deux textes (une paire, {len(petits):,} parties) sont dans le tableau
plus bas.</p>
{fiches}
<h3>Les parties communes de deux textes</h3>
{f"<div class='wrap'><table><tr><th>n°</th><th>forme</th><th>partie commune</th><th>textes</th><th>cases</th><th>place</th></tr>{lignes}</table></div>" if lignes else f"<p class='small'>Les {len(petits):,} parties communes de deux textes sont dans la table <code>tables/parties_{d}.csv</code> seulement : avec eux, la page dépasserait 14 Mo.</p>"}
<p class='small'>Toutes les parties communes sont dans <code>tables/parties_{d}.csv</code>. Place de la partie qui diffère d'une paire à
l'autre pour un même texte : {s['ecarts_de_place']} (la première est gardée).</p>
{SCRIPT}"""
    return page(f"Parties communes — {NOMS[d]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['groupes']:,}</td><td class='n'>{x['continues']:,}</td>"
                   f"<td class='n'>{x['en_morceaux']:,}</td><td><a href='parties_{d}.html'>fiches</a></td></tr>"
                   for d, x in res.items())
    return f"""
<h2>Les parties communes (M-64, M-65)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>parties communes</th><th>d'un seul tenant</th><th>en morceaux</th><th></th></tr>{rows}</table></div>"""

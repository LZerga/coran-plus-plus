"""Page « Les parties communes » (JOURNAL M-65 ; M-76 : on ne dit plus « groupe ») : la fiche de chaque partie commune
(même forme, même partie commune), rangée
avec ses prolongements ; recherche par mot, filtre par forme."""

from __future__ import annotations

import collections

from . import cases as CA
from . import fiches_parties as FP
from . import parties as PA
from .mots import lettres
from .pages import E, NOMS, barres, page
from .pages_tableau import NOMS_FORMES, SCHEMA

COURTS = {"cadre x ▢ y": "cadre", "chaîne x ▢ y ▢ z": "chaîne", "début commun x ▢": "début commun",
          "fin commune ▢ y": "fin commune", "milieu ▢ x ▢": "milieu", "croisée": "croisée"}
ORDRE_FORMES = tuple(COURTS)
STYLE = """<style>
.fiche{border-bottom:1px solid var(--line);padding:3px 0}.fcd>summary .partie{font-size:21px}
.fcd .fc{border:none;padding:4px 0 8px 18px;margin:0}.fiche>summary{cursor:pointer;font-size:14px}
.fiche .corps{padding:4px 0 8px 18px}.fiche .corps p{margin:4px 0}
.arx{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:17px;unicode-bidi:isolate}
.sch{display:inline-block;min-width:54px;font-size:12px;color:var(--ink2)}
.rem{direction:rtl;text-align:right;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:16px;line-height:1.8}
.rem .k{font-family:system-ui,sans-serif;font-size:11px;color:var(--ink2)}
.vu{outline:2px solid var(--s2);outline-offset:2px}
table.chiffres td{padding:2px 10px}table.chiffres td.sous{padding-left:28px;color:var(--ink2)}
div.pro details{margin:4px 0}div.pro summary{cursor:pointer}table.pro{width:auto}.pro .ind{color:var(--grey);font-size:13px}
#barre{position:sticky;top:0;background:var(--bg);z-index:5;padding:6px 0;border-bottom:1px solid var(--line)}
</style>"""
SCRIPT = r"""<script>
(function(){
const q=document.getElementById('q'),ff=document.getElementById('ff'),ft=document.getElementById('ft'),fs=document.getElementById('fs'),nb=document.getElementById('nb');
const els=[...document.querySelectorAll('[data-l]')];
const norm=s=>s.replace(/[\p{Mn}ـ]/gu,'').replace(/ٱ/g,'ا').trim();
let minuteur=null;
function filtrer(){const v=norm(q.value),f=ff.value,t=+ft.value||0,so=fs.value;let n=0;
 for(const e of els){const ok=(!v||e.dataset.l.includes(v))&&(!f||e.dataset.f===f)&&(+e.dataset.t>=t)&&(!so||e.dataset.s===so);
  e.style.display=ok?'':'none';n+=ok;}nb.textContent=n.toLocaleString('fr');}
q.addEventListener('input',()=>{clearTimeout(minuteur);minuteur=setTimeout(filtrer,200);});
ff.addEventListener('change',filtrer);ft.addEventListener('change',filtrer);fs.addEventListener('change',filtrer);
function ouvrir(){const id=decodeURIComponent(location.hash.slice(1));const e=id&&document.getElementById(id);if(!e)return;
 e.style.display='';if(e.tagName==='DETAILS')e.open=true;document.querySelectorAll('.vu').forEach(x=>x.classList.remove('vu'));
 e.classList.add('vu');e.scrollIntoView({block:'center'});}
window.addEventListener('hashchange',ouvrir);ouvrir();filtrer();
})();
</script>"""
TEXTES_FICHE = 3          # à partir de 3 textes, une fiche dépliable ; à 2 textes (une paire), une ligne du tableau


def _n(k: int, mot: str) -> str:
    return f"{k} {mot}{'s' if k > 1 else ''}"


def _sorte(p: PA.Partie) -> str:
    """M-84 : le numéro de la sorte de la partie (filtre caché par défaut : « toutes »)."""
    return str(PA.CO.SORTES.index(p.sorte)) if getattr(p, "sorte", "") in PA.CO.SORTES else ""


def _cle(partie: str) -> str:
    return lettres(partie).replace("ٱ", "ا")


def _lien(g: str | None, par: dict[str, PA.Partie], liens: set[str] | None = None) -> str:
    if not g:
        return "<span class='small'>aucune</span>"
    p = par[g]
    a = f"<a href='#{g}'>{g}</a>" if liens is None or g in liens else f"<span class='small'>{g}</span>"
    return f"{a} <bdi class='arx'>{E(p.partie)}</bdi> <span class='small'>({p.textes} textes)</span>"


CONTEXTE = 4              # avant et après la partie : le mot voisin et 3 mots autour (taille des pages, M-81)
MOTS_MAX = 8              # un remplissage plus long est coupé à l'affichage (il est entier dans la table)


def _court(w: str) -> str:
    m = w.split()
    return w if len(m) <= MOTS_MAX else " ".join(m[:MOTS_MAX]) + " …"


def fiche(p: PA.Partie, par: dict[str, PA.Partie], T, fam: dict, liens: set[str] | None = None, d: str = "souple") -> str:
    """M-81 : la fiche en tableau coloré (M-80), repliée sous une ligne de titre."""
    return (f"<details class='fiche fcd' id='{p.groupe}' data-l='{E(_cle(p.partie))}' "
            f"data-f='{ORDRE_FORMES.index(p.forme)}' data-t='{p.textes}' data-s='{_sorte(p)}'><summary>{FP.tete(p)} "
            f"<span class='small'>— {p.textes} textes, {len(p.paires)} paires</span></summary>"
            f"<div class='fc'>{FP.corps(p, par, T, fam, '', liens, d, CONTEXTE, True)}</div></details>")


def ligne(p: PA.Partie, T) -> str:
    refs = " ; ".join(sorted({T[t].refs[0] for t in p.pos}, key=lambda s: tuple(int(z) for z in s.split(":"))))
    cases = "<br>".join(f"<span class='small'>{E(PA.NOM_SORTE[c.sorte])} :</span> "
                        + " / ".join(E(_court(w)) for w in c.remplissages) for c in p.cases) or "<span class='small'>croisée</span>"
    return (f"<tr id='{p.groupe}' data-l='{E(_cle(p.partie))}' data-f='{ORDRE_FORMES.index(p.forme)}' data-t='{p.textes}' "
            f"data-s='{_sorte(p)}'>"
            f"<td class='small'>{p.groupe}</td><td class='small'>{E(SCHEMA[p.forme])}</td>"
            f"<td class='rem'>{E(p.partie)}</td><td class='refs'>{E(refs)}</td><td class='rem'>{cases}</td>"
            f"<td class='small'>{E(', '.join(p.places))}</td></tr>")


ARBRES = 10               # arbres de prolongements sur la page
ARBRES_OUVERTS = 3
PAR_NIVEAU = 6
NIVEAUX_ARBRE = 3
EN_MORCEAUX = 15          # parties en morceaux montrées sur la page


def _arbre(g: str, par: dict[str, PA.Partie], liens: set[str] | None, haut: int, niveau: int = 0,
           court: str | None = None) -> list[str]:
    """M-82 : une ligne par partie, en retrait selon le niveau ; les mots ajoutés à la partie plus courte en couleur."""
    p = par[g]
    retrait = f" style='padding-right:{8 + 28 * niveau}px'" if niveau else ""
    contenu = FP.ajoutes(court, p.partie) if court else E(p.partie)
    montres = p.enfants[:PAR_NIVEAU] if niveau < NIVEAUX_ARBRE - 1 else []
    caches = _descendants(g, par) - sum(1 + _descendants(e, par) for e in montres)
    plus = f" <span class='small'>· et {caches} plus longue{'s' if caches > 1 else ''}, non montrée{'s' if caches > 1 else ''} ici</span>" if caches else ""
    rows = [f"<tr{' class=ici' if not niveau else ''}><td class='ar'{retrait}>{'<span class=ind>◂</span> ' if niveau else ''}"
            f"{FP._vers(g, par, '', liens, contenu)}</td><td class='nb'>{FP._barre(p.textes, haut)}{plus}</td></tr>"]
    for e in montres:
        rows += _arbre(e, par, liens, haut, niveau + 1, p.partie)
    return rows


def _haut(g: str, par: dict[str, PA.Partie], niveau: int = 0) -> int:
    """Le plus grand nombre de textes dans l'arbre montré (une seule échelle pour les barres)."""
    p = par[g]
    enf = p.enfants[:PAR_NIVEAU] if niveau < NIVEAUX_ARBRE - 1 else []
    return max([p.textes] + [_haut(e, par, niveau + 1) for e in enf])


def _morceaux_ligne(p: PA.Partie, par: dict[str, PA.Partie], liens: set[str] | None) -> str:
    ms = " <span class='small'>+</span> ".join(
        (FP._vers(g, par, '', liens, f"<span class='aj'>{E(m)}</span>") + f" <span class='small'>({par[g].textes})</span>")
        if g else f"<span class='gr'>{E(m)}</span>" for m, g in p.morceaux)
    return (f"<tr><td class='ar'>{FP._vers(p.groupe, par, '', liens, E(p.partie))}</td>"
            f"<td class='small'>{E(COURTS[p.forme])}</td><td class='nb'>{p.textes}</td><td class='ar'>{ms}</td></tr>")


def section_prolongements(ps: list[PA.Partie], par: dict[str, PA.Partie], s: dict, liens: set[str] | None) -> str:
    """M-82 : « Prolongements et morceaux » réécrit : une explication avec deux exemples lus dans les données, les
    chiffres en tableau, les plus grands arbres dessinés, les parties en morceaux qui ont le plus de textes."""
    racines = [p.groupe for p in ps if p.continue_ and p.forme in PA.CO.CONTINUES and p.parent is None and p.enfants]
    racines.sort(key=lambda g: (-_descendants(g, par), -par[g].textes, g))
    ex1 = ""
    longues = [g for g in racines if len(par[g].partie.split()) >= 2]      # un exemple de plus d'un mot
    if longues:
        chaine, g = [longues[0]], longues[0]
        while par[g].enfants and len(chaine) < 3:
            g = par[g].enfants[0]
            chaine.append(g)
        ex1 = " → ".join(f"<bdi class='arx'>{FP.ajoutes(par[a].partie, par[b].partie) if a else E(par[b].partie)}</bdi>"
                         for a, b in zip([None] + chaine[:-1], chaine))
        ex1 = f" Exemple : {ex1}."
    disc = sorted((p for p in ps if not p.continue_ and p.morceaux), key=lambda p: (-p.textes, p.groupe))
    ex2 = next((p for p in disc if all(g for _, g in p.morceaux)), None)
    ex2 = (f" Exemple : <bdi class='arx'>{E(ex2.partie)}</bdi> a pour morceaux "
           + " et ".join(f"<bdi class='arx'>{E(m)}</bdi>" for m, _ in ex2.morceaux) + ", qui ont chacun leur fiche.") if ex2 else ""
    chiffres = (("Parties d'un seul tenant (début commun, fin commune, milieu)", s["continues"], False),
                ("… qui ont une partie plus courte", s["avec_parent"], True),
                ("… qui ont des parties plus longues", s["avec_enfants"], True),
                ("Parties en plusieurs morceaux (cadre, chaîne)", s["en_morceaux"], False),
                ("… leurs morceaux, en tout", s["morceaux"], True),
                ("… morceaux qui sont eux-mêmes une partie commune", s["morceaux_avec_groupe"], True),
                ("… parties dont tous les morceaux sont des parties communes", s["en_morceaux_tous_trouves"], True),
                ("Parties qui sont des formules de l'inventaire (M-48)", s["formules"], False))
    tab = "".join(f"<tr><td{' class=sous' if sous else ''}>{E(t)}</td><td class='n'>{FP._n(v)}</td></tr>"
                  for t, v, sous in chiffres)
    arbres = []
    for k, g in enumerate(racines[:ARBRES]):
        p = par[g]
        haut = _haut(g, par)
        arbres.append(f"<details{' open' if k < ARBRES_OUVERTS else ''}><summary><bdi class='arx'>{E(p.partie)}</bdi> "
                      f"<span class='small'>— {E(COURTS[p.forme])}, {p.textes} textes ; {_descendants(g, par)} parties "
                      f"plus longues en tout</span></summary><table class='pro'>{''.join(_arbre(g, par, liens, haut))}</table>"
                      f"</details>")
    morc = "".join(_morceaux_ligne(p, par, liens) for p in disc[:EN_MORCEAUX])
    return f"""

<h2>Prolongements et morceaux</h2>
<p>Une fiche décrit <b>une</b> partie commune. Deux sortes de liens la relient à d'autres fiches :</p>
<ul>
<li><b>Les prolongements</b> (parties d'un seul tenant : début commun, fin commune, milieu). Une partie <b>plus longue</b>
garde la partie et lui ajoute des mots du côté qui change : à la fin d'un début commun, au début d'une fin commune, d'un
côté ou de l'autre d'un milieu.{ex1}</li>
<li><b>Les morceaux</b> (parties en plusieurs morceaux : cadre, chaîne). Chaque morceau, pris seul, peut être lui-même
une partie commune d'un seul tenant, avec sa fiche.{ex2}</li>
</ul>
<p class='small'>Dans chaque fiche, la rubrique « Plus courte, plus longues » ou « Ses morceaux » donne ses propres
liens. Ici, la vue d'ensemble. Partout, les mots ajoutés sont <span class='pro'><span class='aj'>en couleur</span></span>
et la partie plus courte <span class='pro'><span class='gr'>en gris</span></span> ; la barre donne le nombre de textes.</p>
<div class='wrap'><table class='chiffres'>{tab}</table></div>
<h3>Les plus grands arbres de prolongements</h3>
<p class='small'>Chaque arbre part d'une partie qui n'a pas de partie plus courte ; en dessous, en retrait, les parties
plus longues qui en partent ({PAR_NIVEAU} au plus par niveau, {NIVEAUX_ARBRE} niveaux ; « non montrées ici » compte les autres, qu'on retrouve de fiche en fiche).
Les {ARBRES} arbres qui ont le plus de parties.</p>
<div class='pro'>{''.join(arbres)}</div>
<h3>Les parties en morceaux qui ont le plus de textes</h3>
<p class='small'>Un morceau en couleur est lui-même une partie commune (entre parenthèses, ses textes ; un clic ouvre sa
fiche) ; en gris, il ne l'est pas à lui seul.</p>
<div class='wrap'><table class='pro'><tr><th>partie</th><th>forme</th><th>textes</th><th>ses morceaux</th></tr>{morc}</table></div>
"""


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
    grands = [p for p in ps if p.textes >= TEXTES_FICHE]
    petits = [p for p in ps if p.textes < TEXTES_FICHE]
    liens = {p.groupe for p in (ps if d == "souple" else grands)}     # les groupes présents sur la page
    fam = FP.lire_familles(d)
    fiches = "".join(fiche(p, par, T, fam, liens, d) for p in grands)
    # versets : les groupes de deux textes restent dans la table seulement (la page dépasserait 14 Mo)
    lignes = "".join(ligne(p, T) for p in petits) if d == "souple" else ""
    opts = "".join(f"<option value='{i}'>{E(COURTS[f])}</option>" for i, f in enumerate(ORDRE_FORMES))
    sortes = "".join(f"<option value='{i}'>{E(x)}</option>" for i, x in enumerate(PA.CO.SORTES))
    corps = f"""{STYLE}{FP.STYLE}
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
<p><b>Chaque fiche</b> (M-81, M-82, sur le modèle des matrices des familles) : en titre, la partie, sa forme, ses
textes et ses paires ; dépliée, <b>un tableau</b> avec une ligne par texte : de droite à gauche ce qui précède la partie,
la partie (fond gris), le trou, ce qui suit, et la référence. Avant et après, <b>un mot par case</b>, alignés sur la
partie. Le mot voisin de la partie (en gras) a une couleur forte : un même mot, une même couleur ; plus loin, un même mot
a une même couleur pâle. Les lignes sont rangées <b>de proche en proche</b> : mot par mot en partant de la partie, si bien
que les textes qui continuent de la même façon se suivent, et qu'un texte qui s'arrête vient avant ceux qui continuent.
Puis <b>ce qui change</b> (les mêmes couleurs, et une phrase), <b>plus courte, plus longues</b> ou <b>ses morceaux</b>
(voir plus bas), et <b>ses familles</b>.</p>
{g1}{g2}
{section_prolongements(ps, par, s, liens)}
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
<label>Mots <select id='fs'><option value=''>toutes sortes</option>{sortes}</select></label>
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

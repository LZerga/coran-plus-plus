"""M-125 : les pages des mots épars rangés. Données : `epars_problemes`.

- `epars_problemes.html` : le rangement, ce qui sort des paires (liste à part), l'ordre inverse, les paires éloignées ;
- `epars_juger.html` : les équations où tout est séparé, ou qui ne tiennent qu'à une racine de plus, que l'auteur juge une à une (oui, non, incertain), enregistrées par `serveur.py` ;
- `epars_rangees.html` : les paires qu'il a acceptées, par le mot plein et par le moule (M-130) ;
- `epars_tri.html` : ce qui reste dans le registre et ce qui en est sorti (M-134, M-135) ;
- dans `formules_souple.html`, la section des paires qui ne tiennent qu'à une formule (M-135) ;
- `moules.html` : la typologie des moules en trois questions ;
- `moules_mixtes.html` : les moules sans mot plein (حروف, mots sans racine)."""

from __future__ import annotations

import collections
import re

from . import epars_problemes as EP
from . import tri_epars as TR
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc

CSS = """<style>.pr .ar{font-size:20px;line-height:1.9}.k{border-bottom:2px solid var(--ink2)}.vf{border-bottom:2px dotted var(--s1)}.iv{background:var(--soft);border-bottom:2px dotted var(--ink2);border-radius:3px;padding:0 2px}
.f{background:color-mix(in srgb,var(--s1) 16%,transparent);border-bottom:2px solid var(--s1);border-radius:3px;padding:0 2px}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}@media (max-width:900px){.deux{grid-template-columns:1fr}}
.rep{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:4px 0 0}.rep .com{flex:1;min-width:180px;font-size:14px;padding:3px}
.juge{border-bottom:1px solid var(--line);padding:8px 0}.juge.fait{border-left:4px solid var(--s1);padding-left:10px}
.barre{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);z-index:2}</style>"""
LEGENDE = ("<p class='small'>Dans les paires : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> "
           "· <span class='k'>constante</span> · <span class='iv'>mot commun, mais dans l'autre ordre</span> · <span class='vf'>mot qui commence par un ف du moule</span>.</p>")
AR = "<bdi class='ar-i'>{}</bdi>".format


def _texte(W, places: dict, autre: dict, cx, com, fa=()) -> str:
    out = []
    for i, m in enumerate(W):
        w = places.get(i)
        if i in fa:
            out.append(f"<span class='vf'>{E(m.forme)}</span>")
        elif w is None:
            out.append(f"<span class='iv'>{E(m.forme)}</span>" if EP.mot_plein(m, cx) and EP.nom_plein(m) in com else E(m.forme))
        else:
            cl = "k" if w < EP.P_RACINE else "cq" if w == EP.P_RACINE else "f" if m.forme == autre[i] else "cr"
            out.append(f"<span class='{cl}'>{E(m.forme)}</span>")
    return " ".join(out)


def _ref(W, d: str = "souple") -> str:
    s, v = W[0].ref.split(":")[:2]
    return f"<a href='registre_{d}_{int(s):03d}.html#v{v}'>{s}:{v}</a>"


def montrer(p: EP.Paire, T: dict, cx, d: str = "souple") -> str:
    A, B, com = T[p.a][0], T[p.b][0], set(p.croises)
    ta = _texte(A, {i: w for i, _, w in p.eq}, {i: B[j].forme for i, j, _ in p.eq}, cx, com, {x[1] for x in p.fa})
    tb = _texte(B, {j: w for _, j, w in p.eq}, {j: A[i].forme for i, j, _ in p.eq}, cx, com, {x[2] for x in p.fa})
    return (f"<div class='pr'><div class='ar'>{ta}</div><div class='ar'>{tb}</div><div class='small'>{_ref(A, d)} / {_ref(B, d)} · {E(p.id)}"
            f"{' · éloignée' if p.eloignee else ''}</div></div>")


def par_equation(ps: list, cle=lambda p: p.cle) -> list[tuple[tuple, list, int]]:
    """[(clé, ses paires, nombre de textes)], celles qui touchent le plus de textes d'abord."""
    g = collections.defaultdict(list)
    for p in ps:
        g[cle(p)].append(p)
    n = {k: len({t for p in v for t in (p.a, p.b)}) for k, v in g.items()}
    return [(k, v, n[k]) for k, v in sorted(g.items(), key=lambda z: (-n[z[0]], -len(z[1]), str(z[0])))]


def _s(n: int, mot: str) -> str:
    return f"{nb(n)} {mot}{'s' if n > 1 else ''}"


def fiches(ps: list, noms, T, cx, cle=lambda p: p.cle, titre=None, d: str = "souple") -> str:
    out = []
    for k, v, m in par_equation(ps, cle):
        t = titre(v[0]) if titre else EP.nom(k, noms)
        out.append(f"<details class='fiche' data-t='{E(t)}'><summary>{_ar(t, 19)} <span class='small'>— {_s(m, 'texte')}, {_s(len(v), 'paire')}</span></summary>"
                   f"<div class='corps deux'>{''.join(montrer(p, T, cx, d) for p in v)}</div></details>")
    return "".join(out)


def de(ps, *sortes) -> list:
    return [p for p in ps if p.sorte in sortes]


ACCEPTEES = "<a href='epars_rangees.html'>acceptées</a>, sauf si le lien est trop mince : <a href='epars_juger.html'>à juger</a>"
QUOI = {
    EP.BLOC: ("les mots pleins se suivent, avec des <bdi>حروف</bdi> au plus entre eux ; ou un mot plein touche un mot sans racine (<bdi class='ar-i'>ٱلَّذِين كَفَرُوا</bdi>)", "restent : formules ou parties communes"),
    EP.DEUX: ("au moins deux mots pleins différents, dans le même ordre", "restent"),
    EP.MOULE: ("un mot plein, et une constante au moins qui ne le touche pas", ACCEPTEES),
    EP.RACINE: ("un mot plein sûr ; l'autre n'est parent que par la racine", ACCEPTEES),
    EP.INVERSE: ("deux mots communs, l'un avant l'autre ici, après là", "<a href='inverses_juger.html'>jugées par couple de mots</a> (M-138, M-145)"),
    EP.SANS: ("des constantes, sans mot plein sûr", "<a href='moules_mixtes.html'>page à part</a>"),
    EP.COLLE: ("un mot plein et les <bdi>حروف</bdi> qui le touchent, rien d'autre", "<a href='formules_souple.html#paires'>Formules</a> (M-135)"),
    EP.SEUL: ("un seul mot, ou une seule constante, même répétée", "erreurs : liste à part (section 2)"),
}


def page_problemes(ps, noms, T, cx, s) -> str:
    n, c = s["paires"], s["sortes"]
    lig = "".join(f"<tr><td><b>{E(q)}</b><br><span class='small'>{QUOI[q][0]}</span></td><td class='n'>{nb(c.get(q, 0))}</td><td class='n'>{_pc(c.get(q, 0) / n)}</td>"
                  f"<td>{QUOI[q][1]}</td></tr>" for q in EP.SORTES)
    ok = sum(EP.place(p) in ("paires", "acceptée") for p in ps)
    reste = sum(p.genre in (EP.G_SEPARE, EP.G_RACINE) for p in ps)
    inv = de(ps, EP.INVERSE)
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : le rangement</h1>
<p>Les {nb(n)} paires de mots épars, rangées selon ce que les deux textes ont en commun <b>dans le même ordre</b> (M-124, corrigé
en M-125). Vos jugements sont appliqués au registre (M-135) : <a href='epars_tri.html'>ce qui reste, ce qui sort</a>.</p>
<ul><li><b>Un mot plein</b> : un mot à racine, ou un nom propre. <b>Une constante</b> : tout le reste, les <bdi>حروف</bdi>, mais aussi
{AR("ٱلَّذِين")}, {AR("مَن")}, {AR("هُم")}. La {AR("و")} seule ne compte pas.</li>
<li><b>« … »</b> : il y a autre chose entre les deux, dans l'un des textes au moins.</li></ul>
<h2>1. Le tableau</h2>
<div class='wrap'><table><tr><th>ce que la paire a en commun</th><th class='n'>paires</th><th class='n'>part</th><th>où elles vont</th></tr>{lig}</table></div>
<p>{nb(ok)} paires ({_pc(ok / n)}) restent sans question ; {nb(reste)} ont été jugées par vous. Parmi les paires à deux mots pleins, {nb(s['eloignees'])} portent la marque « éloignée » : l'équation
tient moins du quart du passage. Voir aussi <a href='moules.html'>la typologie des moules</a>.</p>
<h2>2. Les paires qui n'ont en commun qu'un mot</h2>
<p>Avec les <bdi>حروف</bdi> qui le touchent, c'est une formule courte ; seul, c'est une erreur du calcul.</p>
{LEGENDE}
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
<h3>Un seul élément commun ({nb(c.get(EP.SEUL, 0))} paires)</h3>
<p>Les erreurs, comme 2:265 / 2:279 : {AR("فَإِن لَم")} et {AR("ٱللَّه")} sont communs, mais en ordre inverse ; il ne reste qu'un mot.</p>
{fiches(de(ps, EP.SEUL), noms, T, cx)}
<h3>Un mot plein et les <bdi>حروف</bdi> qui le touchent ({nb(c.get(EP.COLLE, 0))} paires)</h3>
{fiches(de(ps, EP.COLLE), noms, T, cx)}
<h2>3. Deux mots communs, en ordre inverse ({nb(len(inv))} paires)</h2>
<p>Rangées par les mots qui échangent leur ordre. Les échanges tout proches ({AR("ٱلْأَرْض و ٱلسَّمَٰوَٰت")} /
{AR("ٱلسَّمَٰوَٰت و ٱلْأَرْض")}) sont déjà dans les petits blocs. Ici les deux mots sont plus loin l'un de l'autre.</p>
{fiches(inv, noms, T, cx, lambda p: p.croises, lambda p: EP.nom_inverse(p, noms))}
<p class='small'>Table : <code>tables/epars_equations.csv</code> (chaque paire, sa sorte, sa place, son équation, son type).</p>
{CHERCHER}"""
    return page("Mots épars : le rangement", corps)


SCRIPT_JUGER = """<script>
(function(){const CLE='%s',SRV=location.protocol.startsWith('http'),L=[...document.querySelectorAll('.juge')],info=document.getElementById('srv'),
cnt=document.getElementById('cnt'),reste=document.getElementById('reste');let etat={},pret=false;
function maj(){let n=0;for(const x of L){const r=etat[x.dataset.k]||{};const f=x.dataset.s?!!((r.x||[]).length||r.c):!!r.v;n+=f;x.classList.toggle('fait',f);const z=x.querySelector('.partie');if(z)z.style.display=r.v==='partie'?'':'none';
 x.style.display=reste.checked&&f&&!x.contains(document.activeElement)?'none':''}cnt.textContent=n+' / '+L.length+' %s'}
function garder(){try{localStorage.setItem(CLE,JSON.stringify(etat))}catch(e){}
 if(SRV&&pret)fetch('/reponses/'+CLE,{method:'POST',body:JSON.stringify({n:0,etat})}).then(r=>{info.textContent=r.ok?'enregistré dans le projet':'ÉCHEC de l’enregistrement'})
 .catch(()=>{info.textContent='ÉCHEC de l’enregistrement'})}
function remplir(){for(const x of L){const k=x.dataset.k,r=etat[k]||{};
 for(const b of x.querySelectorAll('input[type=radio]')){b.checked=r.v===b.value;b.onchange=()=>{etat[k]={...(etat[k]||{}),v:b.value,e:x.dataset.t};garder();maj()}}
 for(const [cl,ch] of [['.nva','x'],['.grp','g']]){const N=[...x.querySelectorAll(cl)];for(const b of N){b.checked=(r[ch]||[]).includes(b.value);
  b.onchange=()=>{etat[k]={...(etat[k]||{}),[ch]:N.filter(z=>z.checked).map(z=>z.value),e:x.dataset.t};garder();maj()}}}
 const c=x.querySelector('.com');c.value=r.c||'';c.onchange=()=>{etat[k]={...(etat[k]||{}),c:c.value,e:x.dataset.t};garder()}}maj()}
reste.onchange=maj;try{etat=JSON.parse(localStorage.getItem(CLE)||'{}')}catch(e){}remplir();
if(SRV)fetch('/reponses/'+CLE).then(r=>r.ok?r.json():Promise.reject()).then(s=>{const plus=Object.keys(etat).some(k=>!(k in s));etat={...etat,...s};pret=true;info.textContent='enregistrement dans le projet actif';remplir();if(plus)garder()})
 .catch(()=>{info.textContent='serveur absent : réponses gardées dans ce navigateur seulement'});
else info.textContent='réponses gardées dans ce navigateur seulement'})();
</script>"""                                            # (nom des réponses, ce qui est jugé)
SCRIPT = SCRIPT_JUGER % (EP.REPONSES, "équations jugées")


def _places(v: list, T: dict) -> tuple[dict, dict]:
    """{texte : ses places dans l'équation} (la première paire où il est) ; {n° d'élément : formes, une par texte}."""
    pl: dict = {}
    for p in v:
        for t, k in ((p.a, 0), (p.b, 1)):
            pl.setdefault(t, [(e[k], e[2]) for e in p.eq])
    fo = collections.defaultdict(collections.Counter)
    for t, x in pl.items():
        for z, (i, _) in enumerate(x):
            fo[z][T[t][0][i].forme] += 1
    return pl, fo


def _ligne(t: str, pl: dict, fo: dict, T: dict, noyau: set, signaler: bool) -> str:
    """Un texte de l'équation ; `noyau` : les mots pleins que d'autres textes du même noyau ont aussi."""
    W, places, out = T[t][0], {i: (z, w) for z, (i, w) in enumerate(pl[t])}, []
    for i, m in enumerate(W):
        z, w = places.get(i, (None, None))
        cl = ("nx" if EP.identite(m) in noyau else "") if w is None else "k" if w < EP.P_RACINE else "cq" if w == EP.P_RACINE else "f" if fo[z][m.forme] > 1 else "cr"
        out.append(f"<span class='{cl}'>{E(m.forme)}</span>" if cl else E(m.forme))
    refs = " · ".join(_ref(o) for o in T[t][:4]) + (" …" if len(T[t]) > 4 else "")
    r = ":".join(W[0].ref.split(":")[:2])
    return (f"<div class='lg'><div class='ar'>{' '.join(out)}</div><div class='small'>{refs}"
            + (f" · <label><input type='checkbox' class='nva' value='{r}'> ne va pas</label>" if signaler else "") + "</div></div>")


def _cle_ref(t: str, T: dict) -> str:
    return ":".join(T[t][0][0].ref.split(":")[:2])


def groupes(cle: tuple, v: list, T: dict, cx, forts: set) -> list[list[str]]:
    """Les textes de l'équation, rangés en groupes : ceux qui se ressemblent plus que ce qu'elle dit ; puis les textes seuls."""
    textes = sorted({t for p in v for t in (p.a, p.b)}, key=lambda t: [int(x) for x in re.findall(r"\d+", T[t][0][0].ref)])
    return EP.noyaux(textes, EP.liens_proches(textes, cle, T, forts, cx))


def montrer_groupes(N: list, v: list, T: dict, cx, signaler: bool = False) -> str:
    """Un cadre par groupe. `signaler` : une case « ne va pas » par texte (paires acceptées seulement)."""
    pl, fo = _places(v, T)
    out = []
    for n, g in enumerate(N, 1):
        c = collections.Counter(x for t in g for x in {EP.identite(m) for m in T[t][0] if EP.mot_plein(m, cx)})
        com = {x for x, k in c.items() if k > 1}
        out.append(f"<div class='noyau{'' if len(g) > 1 else ' seul'}'><div class='small'><b>Groupe {n}</b> — "
                   f"{f'{nb(len(g))} textes qui se ressemblent déjà' if len(g) > 1 else 'un texte seul'}</div>"
                   f"{''.join(_ligne(t, pl, fo, T, com, signaler) for t in g)}</div>")
    return "".join(out)


CSS_GROUPE = """<style>.lg{padding:2px 0}.lg .ar{font-size:20px;line-height:1.8}.noyau{border-right:4px solid var(--s1);padding:2px 12px 2px 0;margin:10px 0}.noyau.seul{border-right-color:var(--line)}
.reponse{border:1px solid var(--line);border-radius:6px;background:var(--soft);padding:10px 12px;margin:10px 0 4px}.reponse .partie{margin:8px 0 0}
.nx{border-bottom:2px dotted var(--s1)}.juge{padding:12px 0}</style>"""
LEGENDE_GROUPE = ("<p class='small'>Dans l'équation : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> "
                  "· <span class='k'>constante</span>. En plus, dans un groupe : <span class='nx'>autre mot plein commun</span>.</p>")


def precision(cle: tuple, cles, noms: dict) -> str:
    """Deux équations qui s'écrivent pareil : ce qui les distingue (مَا est un حرف ici, un nom là)."""
    t = EP.nom(cle, noms)
    d = [c for c in cle if any(EP.nom(k, noms) == t and k != cle and c not in k for k in cles)]
    return " ; ".join(f"{AR(E(noms[c].most_common(1)[0][0]))} {'est ici un <bdi>حرف</bdi>' if c[1] == 'harf' else 'n’est pas ici un <bdi>حرف</bdi>'}"
                      for c in d if c[1] in ("harf", "autre") and any(x[0] == c[0] and x != c for k in cles for x in k if EP.nom(k, noms) == t))


def page_juger(ps, noms, T, cx, s) -> str:
    un, deux = ([p for p in ps if p.genre == g and s["tri"][p.id] != TR.DEHORS] for g in (EP.G_SEPARE, EP.G_RACINE))      # M-138 : déjà acceptées
    gs = {k: groupes(k, q, T, cx, s.get("forts", set())) for k, q, _ in par_equation(un + deux)}
    e1, e2 = (sorted(par_equation(x), key=lambda z: len(gs[z[0]])) for x in (un, deux))      # deux groupes d'abord : une question simple
    cles = [k for k, *_ in e1 + e2]
    out = []
    for n, (cle, q, m) in enumerate(e1 + e2):
        t, pr = EP.nom(cle, noms), precision(cle, cles, noms)
        N = gs[cle]
        rep = [("oui", "oui, tous ensemble" if len(N) > 2 else "oui, ensemble"), ("non", "non, chacun à part"), ("incertain", "je ne sais pas")]
        partie = ""
        if len(N) > 2:
            rep.insert(1, ("partie", "une partie seulement"))
            cases = " ".join(f"<label><input type='checkbox' class='grp' value='{' '.join(_cle_ref(t, T) for t in g)}'> groupe {k}</label>" for k, g in enumerate(N, 1))
            partie = f"<div class='partie rep'>Ceux qui vont ensemble : {cases}</div>"
        choix = "".join(f"<label><input type='radio' name='q{n}' value='{x}'> {y}</label>" for x, y in rep)
        out.append(f"<div class='juge' data-k='{E(EP.signature(cle))}' data-t='{E(t)}'><div>{_ar(t, 22)} <span class='small'>— {_s(m, 'texte')}{' ; ' + pr if pr else ''}</span></div>"
                   f"{montrer_groupes(N, q, T, cx)}<div class='reponse'><b>Les {nb(len(N))} groupes vont-ils ensemble ?</b><div class='rep'>{choix}</div>{partie}"
                   f"<div class='rep'><input class='com' placeholder='commentaire (facultatif)'></div></div></div>")
    corps = f"""{STYLE}{CSS}{CSS_GROUPE}
<h1>Mots épars : les équations à juger</h1>
<p>Deux sortes restent à juger : celles où <b>tout est séparé</b> (le mot plein et les constantes ne se touchent pas), et celles qui n'ont que
<b>le mot plein, le mot qui le touche et une racine</b>. Les autres sont acceptées et <a href='epars_rangees.html'>rangées par mot plein et par moule</a> (votre décision, M-130).</p>
<h2>Comment répondre</h2>
<ol><li>Chaque équation est partagée en <b>groupes</b>. Dans un groupe, les textes se ressemblent déjà entre eux : <b>vous n'avez rien à dire dessus</b>.</li>
<li>Il y a <b>une seule réponse par équation</b>, dans le cadre gris en dessous : ces groupes vont-ils ensemble ?</li></ol>
<ul><li><b>oui</b> : les groupes sont liés par cette équation, leurs paires restent ;</li>
<li><b>non</b> : ils n'ont rien à voir, les paires <b>entre</b> les groupes sortiront ; chaque groupe garde les siennes ;</li>
<li><b>une partie seulement</b> (quand il y a plus de deux groupes) : cochez alors les groupes qui vont ensemble.</li></ul>
<p>Les équations à deux groupes viennent d'abord, ce sont les plus simples. Les réponses s'enregistrent seules ; vous pouvez vous arrêter quand vous voulez.</p>
{LEGENDE_GROUPE}
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les équations jugées</label> · <span id='srv' class='small'></span></div>
<h2>1. Tout est séparé : {nb(len(e1))} équations, {nb(len(un))} paires</h2>
{''.join(out[:len(e1)])}
<h2>2. Le mot plein, le mot qui le touche et une racine : {nb(len(e2))} équations, {nb(len(deux))} paires</h2>
<p>Entre crochets, la racine : les deux textes n'ont pas le même mot à cette place. {AR("[فكه] … مِمَّا يَشْتَهُون")} semble bonne ; {AR("[كون] … فِى ٱلْأَرْض")},
beaucoup moins.</p>
{''.join(out[len(e1):])}
{SCRIPT}"""
    return page("Mots épars : les équations à juger", corps)


def page_rangees(ps, noms, T, cx, s) -> str:
    """M-130 : les paires acceptées, une seule fois, rangées par mot plein ; et le chemin par le moule, qui y renvoie."""
    v = [p for p in ps if EP.place(p) == "acceptée"]
    eq = par_equation(v)
    cles = [k for k, *_ in eq]
    anc = {k: f"e{n}" for n, k in enumerate(cles)}
    mots, moules = collections.defaultdict(list), collections.defaultdict(list)
    for x in eq:
        mots[EP.mot_du_moule(x[0])].append(x)
        moules[EP.moule_de(*x[:2])].append(x)
    textes = lambda z: len({t for _, q, _ in z for p in q for t in (p.a, p.b)})                      # noqa: E731
    ordre = lambda z: (-textes(z[1]), -len(z[1]), str(z[0]))                                         # noqa: E731
    un, deux = [], []
    for n, (mot, z) in enumerate(sorted(mots.items(), key=ordre)):
        lig, par_m = [], collections.defaultdict(list)
        for x in z:
            par_m[EP.moule_de(*x[:2])].append(x)
        for cle, q, m in (x for _, y in sorted(par_m.items(), key=ordre) for x in y):
            t, pr = EP.nom(cle, noms), precision(cle, cles, noms)
            lig.append(f"<details class='eq' id='{anc[cle]}'><summary>{_ar(t, 19)} <span class='small'>— {_s(m, 'texte')}{' ; ' + pr if pr else ''}</span></summary>"
                       f"<div class='juge' data-s='1' data-k='{E(EP.signature(cle))}' data-t='{E(t)}'>{montrer_groupes(groupes(cle, q, T, cx, s.get('forts', set())), q, T, cx, True)}"
                       f"<div class='rep'><input class='com' placeholder='commentaire (facultatif)'></div></div></details>")
        nm = EP.nom((mot,), noms)
        un.append(f"<details class='fiche' id='m{n}' data-t='{E(nm)}'><summary>{_ar(nm, 21)} <span class='small'>— {_s(textes(z), 'texte')}, "
                  f"{_s(len(z), 'équation')}, {_s(len({EP.moule_de(k, q) for k, q, _ in z}), 'moule')}</span></summary><div class='corps'>{''.join(lig)}</div></details>")
    plusieurs = [x for x in sorted(moules.items(), key=ordre) if len({EP.mot_du_moule(k) for k, *_ in x[1]}) > 1]
    seuls = [x for x in sorted(moules.items(), key=ordre) if x not in plusieurs]
    cm = list(moules)

    def ligne(k, z) -> str:
        pr = precision(k, cm, noms)
        g = collections.defaultdict(list)
        for x in z:
            g[EP.mot_du_moule(x[0])].append(x)
        liens = " · ".join(f"<a href='#{anc[q[0][0]]}'>{_ar(EP.nom((w,), noms), 18)}</a>&nbsp;<span class='small'>{nb(textes(q))}</span>" for w, q in sorted(g.items(), key=ordre))
        return (f"<tr><td class='ar' style='font-size:19px'>{E(EP.nom(k, noms))}{f'<div class=small dir=ltr>{pr}</div>' if pr else ''}</td><td class='n'>{nb(len(g))}</td>"
                f"<td class='n'>{nb(textes(z))}</td><td dir='rtl'>{liens}</td></tr>")
    tete = "<tr><th>le moule</th><th class='n'>mots</th><th class='n'>textes</th><th>les mots pleins qui le remplissent (nombre de textes)</th></tr>"
    ge = collections.Counter(p.genre for p in v)
    corps = f"""{STYLE}{CSS}{CSS_GROUPE}<style>.eq{{margin:4px 0;border-top:1px solid var(--line)}}.eq>summary{{padding:6px 0;cursor:pointer}}</style>
<h1>Mots épars : les paires acceptées, rangées</h1>
<p>Vous avez accepté ces {nb(len(v))} paires ({nb(len(eq))} équations) comme <bdi>متشابهات</bdi> (M-130) : {nb(ge[EP.G_COLLE])} où {EP.G_COLLE}
({AR("لَو … مَا فَعَلُوه")}), {nb(ge[EP.G_MOULE])} avec {EP.G_MOULE} ({AR("ذَٰلِك بِأَنّهم … ٱللَّه")} ; {AR(f"مَن … {EP.FA} … نَفْسه")}).</p>
<p>Chaque équation a un seul mot plein et un seul moule. Il y a donc <b>deux chemins vers les mêmes paires</b> :</p>
<ul><li><a href='#mots'><b>par le mot plein</b></a> : tous les moules où entre {AR("ٱلْأَرْض")} ;</li>
<li><a href='#moules'><b>par le moule</b></a> : tous les mots pleins qui remplissent {AR("مَا … مِن ▢")}.</li></ul>
<p>Si un texte ne va pas avec les autres, cochez « ne va pas ». Rien d'autre à répondre ici.</p>
{LEGENDE_GROUPE}
<div class='barre'><b id='cnt'></b><input type='checkbox' id='reste' hidden> · <span id='srv' class='small'></span></div>
<h2 id='mots'>1. Par le mot plein : {nb(len(mots))} mots</h2>
<p><input id='q' placeholder='chercher un mot' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(un)}
<h2 id='moules'>2. Par le moule : {nb(len(moules))} moules</h2>
<p>{AR("▢")} est la place du mot plein ; une lettre collée avant lui s'écrit si tous les textes de l'équation l'ont, {AR("بِـ▢")} (M-152). Une racine commune qui s'ajoute n'est pas comptée dans le moule. Un clic sur un mot ouvre son équation.</p>
<h3>{nb(len(plusieurs))} moules remplis par plusieurs mots</h3>
<div class='wrap'><table>{tete}{''.join(ligne(*x) for x in plusieurs)}</table></div>
<details><summary>{nb(len(seuls))} moules avec un seul mot plein</summary><div class='corps wrap'><table>{tete}{''.join(ligne(*x) for x in seuls)}</table></div></details>
<p class='small'>Table : <code>tables/epars_equations.csv</code>, colonnes <code>genre</code>, <code>mot_plein</code>, <code>moule_sans_mot</code>.</p>
{SCRIPT_JUGER % (EP.SIGNALES, "équations signalées")}{CHERCHER.replace("x.open=true;", "for(let y=x;y;y=y.parentElement)if(y.tagName==='DETAILS')y.open=true;")}"""
    return page("Mots épars : les paires acceptées", corps)


def _lien(ty: dict | None, n: int) -> str:
    if not ty:
        return ""
    (tete, k), = list(ty["composition"].items())[:1]
    lig = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td class='n'>{nb(v)}</td></tr>" for a, b, v in ty["desaccord"][:6])
    return f"""<h2>5. Le lien avec « La typologie »</h2>
<p><a href='typologie_souple.html'>La typologie</a> décrit <b>toutes</b> les paires avec les mêmes questions. Le moule n'est donc pas une autre
typologie : c'est la même, lue plus finement là où elle voit mal, dans les mots épars.</p>
<div class='wrap'><table><tr><th>le moule</th><th>La typologie</th><th>la différence</th></tr>
<tr><td>de quoi est-il fait ?</td><td>la composition ; la sorte de la partie commune</td><td>elle compte les mots ; le moule dit quels mots</td></tr>
<tr><td>comment se tient-il ?</td><td>la composition : continue, discontinue</td><td>« discontinue » devient quatre cas</td></tr>
<tr><td>où est le vide ?</td><td>la forme (<bdi>x ▢ y</bdi>, <bdi>x ▢</bdi>, <bdi>▢ y</bdi>…)</td><td>la même question ; le moule ne compte pas la {AR("و")} seule</td></tr>
<tr><td>où est le petit vide ?</td><td>les natures : un pronom, une lettre…</td><td>le moule dit de quel côté du mot : {AR("قَبْلـ▢")}</td></tr>
<tr><td>—</td><td>la répétition</td><td>pas regardée ici</td></tr></table></div>
<p>Dans La typologie, {_pc(k / n)} de ces {nb(n)} paires tombent dans la même colonne, « {E(tete)} » : elle ne les distingue presque pas. Pour la place
du vide, les deux disent la même chose dans {nb(ty["accord"])} paires ({_pc(ty["accord"] / n)}). Les écarts les plus fréquents :</p>
<div class='wrap'><table><tr><th>La typologie</th><th>le moule</th><th class='n'>paires</th></tr>{lig}</table></div>
<p><b>Votre décision (M-127) : une seule typologie.</b> À l'analyse, le moule entrera dans La typologie, comme lecture des mots épars.</p>
<p>« <a href='segment_seul.html'>Le segment seul</a> » a la même définition de ce qui est fixe (M-152) : les mots sans racine, sauf les noms propres, et les lettres collées avant un
mot plein. Là, le moule est celui d'<b>un seul texte</b> ; ici, il est ce que <b>deux textes</b> ont en commun, avec leur mot plein commun s'ils en ont un.</p>"""


def page_moules(ps, noms, T, cx, s) -> str:
    n = len(ps)

    def exemple(v) -> str:
        k, w, _ = par_equation(v)[0]
        return f"{_ar(EP.nom(k, noms), 18)} <span class='small'>{_ref(T[w[0].a][0])} / {_ref(T[w[0].b][0])}</span>"

    def table(titres, valeur) -> str:
        g = collections.defaultdict(list)
        for p in ps:
            g[valeur(p)].append(p)
        return "".join(f"<tr><td>{E(t)}</td><td class='n'>{nb(len(g[t]))}</td><td class='n'>{_pc(len(g[t]) / n)}</td><td class='n'>{nb(len({p.cle for p in g[t]}))}</td>"
                       f"<td class='ar l'>{exemple(g[t])}</td></tr>" for t in titres if g[t])
    tete = "<tr><th>réponse</th><th class='n'>paires</th><th class='n'>part</th><th class='n'>équations</th><th>l'équation la plus répandue</th></tr>"
    cr = collections.Counter(p.type[2] for p in ps)
    vide = "".join(f"<tr><td>{m}</td>{''.join(f'<td class=n>{nb(cr[m, b])}</td>' for b in EP.BORDS)}</tr>" for m in EP.MILIEU)
    pv = collections.Counter(EP.cote(p) for p in ps)
    petit = "".join(f"<tr><td>{E(c)}</td><td class='n'>{nb(pv[c])}</td><td class='n'>{_pc(pv[c] / n)}</td></tr>" for c in EP.PETIT)
    croix = collections.Counter(p.type[:2] for p in ps)
    ligne = "".join(f"<tr><td>{E(f)}</td>{''.join(f'<td class=n>{nb(croix[f, t]) if croix[f, t] else "·"}</td>' for t in EP.TENUE)}</tr>" for f in EP.FAIT if any(croix[f, t] for t in EP.TENUE))
    g = collections.defaultdict(list)
    for p in ps:
        g[p.type[:2]].append(p)
    listes = "".join(f"<h3>{E(f)} · {E(t)} ({_s(len(v), 'paire')})</h3>{fiches_courtes(v, noms, T)}" for f in EP.FAIT for t in EP.TENUE if (v := g.get((f, t))))
    corps = f"""{STYLE}{CSS}
<h1>Les moules : une typologie en trois questions</h1>
<p>Chaque paire de mots épars a une équation : ce que ses deux textes ont en commun dans le même ordre. Cette équation est le <b>moule</b> ;
ce qui n'est pas commun est le <b>vide</b>. Le moule est fixe par définition ; ce qui remplit le vide sera regardé dans l'analyse (M-125).
Les {nb(n)} paires y sont toutes, même celles qui iront à part.</p>
<h2>1. De quoi est-il fait ?</h2><div class='wrap'><table>{tete}{table(EP.FAIT, lambda p: p.type[0])}</table></div>
<h2>2. Comment se tient-il ?</h2>
<p>Un <b>bloc</b> : deux éléments ou plus qui se touchent dans les deux textes.</p>
<div class='wrap'><table>{tete}{table(EP.TENUE, lambda p: p.type[1])}</table></div>
<h2>3. Où est le vide ?</h2>
<p>« Avant » : le moule ne commence pas l'un des deux textes. « Après » : il ne le finit pas.</p>
<div class='wrap'><table><tr><th></th>{''.join(f"<th class='n'>{b}</th>" for b in EP.BORDS)}</tr>{vide}</table></div>
<h3>Le petit vide, au bord d'un mot</h3>
<p>Un mot peut rester fixe et changer seulement à son bord : {AR("قَبْلهم")} / {AR("قَبْلكَ")} s'écrit {AR("قَبْلـ▢")} ; {AR("بِٱللَّه")} / {AR("ٱللَّه")}
s'écrit {AR("▢ٱللَّه")}. Ce n'est pas une autre question : c'est encore « où est le vide » (M-127).</p>
<div class='wrap'><table><tr><th>le petit vide</th><th class='n'>paires</th><th class='n'>part</th></tr>{petit}</table></div>
{mots_a_bord(ps, T)}
<h2>4. Les deux premières questions ensemble</h2>
<div class='wrap'><table><tr><th></th>{''.join(f"<th class='n'>{t}</th>" for t in EP.TENUE)}</tr>{ligne}</table></div>
{_lien(s.get("typologie"), n)}
{section_fa(ps, noms, T, cx)}
<h2>7. Les équations de chaque type</h2>
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{listes}
<p class='small'>Entre crochets : une racine commune, sans le même mot ; ce n'est pas une partie fixe du moule. Table :
<code>tables/epars_equations.csv</code>, colonnes <code>fait_de</code>, <code>tenue</code>, <code>vide_milieu</code>, <code>vide_bords</code>, <code>vide_mot</code>, <code>moule</code>.</p>
{CHERCHER}"""
    return page("Les moules : une typologie", corps)


def section_fa(ps, noms, T, cx) -> str:
    """M-135 : le ف du moule, مَن … فَـ▢."""
    v = [p for p in ps if p.fa]
    g = collections.defaultdict(list)
    for p in v:
        g[p.fa[0][3]].append(p)
    if not v:
        return ""
    blocs = "".join(f"<details class='fiche' data-t='{E(o)}'><summary>{_ar(f'{o} … {EP.FA}', 19)} <span class='small'>— {_s(len(x), 'paire')}</span></summary>"
                    f"<div class='corps deux'>{''.join(_moule_dit(p, noms) + montrer(p, T, cx) + '</div>' for p in x)}</div></details>" for o, x in sorted(g.items(), key=lambda z: -len(z[1])))
    return f"""<h2 id='fa'>6. Le <bdi>ف</bdi> du moule : <bdi class='ar-i'>مَن … {EP.FA}</bdi></h2>
<p>Votre remarque (M-133, M-135) : après {AR("مَن")}, {AR("إِن")}, {AR("مَا")}, {AR("إِذَا")}, {AR("لَمَّا")}, {AR("أَمَّا")}, les deux textes ont parfois, au même endroit, un mot
qui commence par un {AR("ف")} collé. Ce {AR("ف")} est une constante de plus ; le mot qu'il ouvre est le vide. {nb(len(v))} paires l'ont.
Avec le mot qui l'annonce, il fait un moule qui tient seul. Quand un mot plein commun s'y ajoute, la paire est <a href='epars_rangees.html'>acceptée</a>
(votre décision, M-136).</p>
{LEGENDE}{blocs}"""


def _moule_dit(p, noms) -> str:
    return f"<div><div>{_ar(EP.ecrire_moule(p, noms), 17)}</div>"


def mots_a_bord(ps, T) -> str:
    """M-127 : chaque mot écrit avec son petit vide, et ses paires ; les plus répandus d'abord."""
    g = collections.defaultdict(list)
    for p in ps:
        for (t, k), (i, j, _) in zip(p.petits, p.eq):
            if k:
                g[t, k].append((p, T[p.a][0][i].forme, T[p.b][0][j].forme))
    out = []
    for k, titre in ((2, "Après le mot"), (1, "Avant le mot"), (3, "Avant et après")):
        v = sorted(((t, x) for (t, c), x in g.items() if c == k), key=lambda z: (-len({p.id for p, *_ in z[1]}), z[0]))
        lig = "".join(f"<tr><td class='ar'>{E(t)}</td><td class='n'>{nb(len({p.id for p, *_ in x}))}</td><td class='ar'>"
                      f"{E(' ، '.join(f for f, _ in collections.Counter(f for _, a, b in x for f in (a, b)).most_common(6)))}</td>"
                      f"<td class='small'>{' · '.join(f'{_ref(T[p.a][0])} / {_ref(T[p.b][0])}' for p, *_ in x[:3])}</td></tr>" for t, x in v)
        out.append(f"<details><summary>{titre} : {_s(len(v), 'mot')}</summary><div class='corps wrap'><table><tr><th>le mot</th>"
                   f"<th class='n'>paires</th><th>ses formes</th><th>exemples</th></tr>{lig}</table></div></details>")
    return "".join(out)


def fiches_courtes(ps, noms, T) -> str:
    """Une équation par fiche, avec les références seules : les textes en couleur sont dans les autres pages."""
    out = []
    for k, v, m in par_equation(ps):
        t = EP.nom(k, noms)
        refs = " · ".join(f"{_ref(T[p.a][0])} / {_ref(T[p.b][0])}" for p in v)
        out.append(f"<details class='fiche' data-t='{E(t)}'><summary>{_ar(t, 18)} <span class='small'>— {_s(m, 'texte')}, {_s(len(v), 'paire')}</span></summary>"
                   f"<div class='corps small'>{refs}</div></details>")
    return "".join(out)


def page_mixtes(ps, noms, T, cx, s) -> str:
    v = de(ps, EP.SANS)
    g = collections.defaultdict(list)
    for p in v:
        g[p.type[0]].append(p)
    ordre = (EP.FAIT[2], EP.FAIT[1], EP.FAIT[0], EP.FAIT[7])
    blocs = "".join(f"<h2>{k}. {E(f[0].upper() + f[1:])} ({_s(len(g[f]), 'paire')})</h2>{fiches(g[f], noms, T, cx)}" for k, f in enumerate((f for f in ordre if g[f]), 1))
    n = sum(s["tri"][p.id] == TR.DEHORS for p in v)
    dehors = f"{nb(n)} d'entre elles restent aussi dans le registre : vous les avez fait entrer (M-138 à M-146).\n" if n else ""
    corps = f"""{STYLE}{CSS}
<h1>Moules mixtes : <bdi>حروف</bdi> et mots sans racine</h1>
<p>Les {nb(len(v))} paires dont le moule n'a aucun mot plein : {AR("مَن … أُولَٰئِك هُم")}. Votre décision : une page séparée (M-125).
{dehors}Les paires qui n'ont que des <bdi>حروف</bdi> identiques, sans rien d'autre, sont dans <a href='structures_huruf.html'>les structures de <bdi>حروف</bdi></a>.</p>
{LEGENDE}
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
{CHERCHER}"""
    return page("Moules mixtes", corps)


TRI = {TR.RESTE: "deux mots pleins ou plus, un petit bloc, ou une équation que vous avez acceptée (M-130)",
       TR.RARE: "tout est séparé, mais un des mots pleins se trouve dans peu de textes du Coran",
       TR.JUGEE: "tout est séparé, avec des mots très répandus, ou un seul mot commun : vous avez dit oui, ou coché ces groupes",
       TR.SEGMENT: "un segment de chacun des deux versets : leur paire est dans le registre des segments (M-137)",
       TR.FORMULE: "un mot plein et ce qui le touche, rien d'autre : " + AR("فِى ٱلْأَرْض"),
       TR.FORMULE_R: "la même chose, et une racine commune en plus, notée seulement : " + AR("[كون] … فِى ٱلْأَرْض"),
       TR.FORMULE_F: "deux ou trois mots de suite, et des mots dispersés : <a href='formules_souple.html#fixes'>sous leur partie fixe</a> (M-146, M-151)",
       TR.UN_SEUL: "une erreur du calcul des mots communs (M-124)",
       TR.SAIT_PAS: "tout est séparé, des mots très répandus, et vous avez répondu « je ne sais pas »",
       TR.NON: "tout est séparé, des mots très répandus, et vous avez dit non, ou pas coché ces groupes",
       TR.MIXTE: "aucun mot plein commun ; elles ont déjà <a href='moules_mixtes.html'>leur page</a> (M-125)",
       TR.SEPARE: "un seul mot plein commun, très répandu, et des constantes qui ne le touchent pas ; un « oui » dans <a href='versets_juger.html'>Versets à juger</a> la fait revenir (M-140)",
       TR.INV_OUI: "deux mots communs qui échangent leur ordre : " + AR("ٱلسَّمَٰوَٰت") + " ⇄ " + AR("ٱلْأَرْض") + " (M-138, M-145)",
       TR.INV_PROCHE: "deux des mots communs se touchent, ou n'ont qu'un mot entre eux, dans les deux textes (M-145)",
       TR.INV_DROIT: "rangées ici à tort : aucun couple de mots ne change d'ordre (M-145)",
       TR.INV_ATTEND: "d'autres couples de mots, sans réponse de vous",
       TR.INV_NON: "deux mots communs très répandus, dans l'ordre contraire, sans autre lien : " + AR("ٱللَّه") + " ⇄ " + AR("ٱلْأَرْض") + " (M-138, M-145)",
       TR.INV_SAIT_PAS: "les mots communs sont loin les uns des autres : au moins deux mots entre eux dans l'un des textes (M-145)",
       TR.DEHORS: "aucune porte ne la prenait ; vous l'avez acceptée (M-138 à M-146)",
       TR.ATTEND: "la même sorte, sans réponse de vous"}


def ecrire_section_formules(ps, T, cx, fo: dict, fichier, fixes: str = "") -> None:
    """M-135 : dans « Formules », les paires qui ne tiennent qu'à une formule, sous leur formule ; `fixes` : celles de M-146."""
    from .pages_formules import PAIRES
    g = collections.defaultdict(list)
    for p in ps:
        if p.id in fo:
            g[fo[p.id]].append(p)
    fiches_ = "".join(f"<details class='fiche' data-t='{E(f)}'><summary>{_ar(f, 19)} <span class='small'>— {_s(len({t for p in v for t in (p.a, p.b)}), 'texte')}, "
                      f"{_s(len(v), 'paire')}</span></summary><div class='corps deux'>{''.join(montrer(p, T, cx) for p in v)}</div></details>"
                      for f, v in sorted(g.items(), key=lambda z: (-len(z[1]), z[0])))
    h = fichier.read_text(encoding="utf-8")
    if h.count(PAIRES[0]) != 1 or h.count(PAIRES[1]) != 1:
        raise ValueError("pages_moules : la place des paires manque dans « Formules »")
    avant, reste = h.split(PAIRES[0])
    corps = f"""{CSS}<h2 id='paires'>Les paires qui ne tiennent qu'à une formule ({nb(len(fo))})</h2>
<p>Ces paires de segments n'ont en commun qu'une formule de deux ou trois mots, parfois avec une racine de plus. Elles sont sorties du registre (M-135) et se lisent ici, sous leur formule.</p>
{LEGENDE}{fiches_}{fixes}"""
    fichier.write_text(avant + PAIRES[0] + corps + PAIRES[1] + reste.split(PAIRES[1])[1], encoding="utf-8")


def page_tri(ps, noms, T, cx, s) -> str:
    """M-134, M-135 : ce qui reste dans le registre et ce qui en est sorti."""
    d = collections.defaultdict(list)
    for p in ps:
        d[s["tri"][p.id]].append(p)
    lig = "".join(f"<tr><td><b>{E(k)}</b><br><span class='small'>{TRI[k]}</span></td><td class='n'>{nb(len(d[k]))}</td></tr>" for k in TR.SORTS if d[k])
    restent = sum(len(d[k]) for k in TR.RESTENT)
    blocs = "".join(f"<h2 id='t{n}'>{E(k[0].upper() + k[1:])} ({_s(len(d[k]), 'paire')})</h2><p>{TRI[k][0].upper() + TRI[k][1:] if TRI[k][0] != '<' else TRI[k]}.</p>{fiches(d[k], noms, T, cx)}"
                    for n, k in enumerate(k for k in TR.SORTS if k not in (TR.RESTE, TR.MIXTE, TR.FORMULE_F, *TR.FORMULES) and d[k]))
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : ce qui reste, ce qui sort</h1>
<p>Vos réponses, appliquées aux {nb(len(ps))} paires de mots épars. Le <a href='registre_souple.html'>registre</a> les suit (M-135).
Aucune paire n'est perdue : les formules se lisent dans « <a href='formules_souple.html#paires'>Formules</a> », les moules mixtes dans <a href='moules_mixtes.html'>leur page</a>, les autres ici.</p>
<div class='wrap'><table><tr><th>où va la paire</th><th class='n'>paires</th></tr>{lig}</table></div>
<p>{nb(restent)} paires restent dans le registre, {nb(len(ps) - restent)} en sont sorties.</p>
{LEGENDE}
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
<p class='small'>Table : <code>tables/epars_equations.csv</code>, colonne <code>tri</code>. Vos réponses : <code>jugements_equations.json</code>.</p>
{CHERCHER}"""
    return page("Mots épars : ce qui reste, ce qui sort", corps)


def page_inverses(ps, noms, T, cx, s) -> str:
    """M-138, M-145 : l'ordre inverse, rangé selon les réponses de l'auteur."""
    d = collections.defaultdict(list)
    for p in ps:
        if p.sorte == EP.INVERSE and s["tri"][p.id] != TR.DEHORS:
            d[s["tri"][p.id]].append(p)
    v = [k for k in TR.SORTS if d[k]]
    lig = "".join(f"<tr><td><a href='#i{n}'>{E(k)}</a><br><span class='small'>{TRI[k]}</span></td><td class='n'>{nb(len(d[k]))}</td></tr>" for n, k in enumerate(v))
    blocs = "".join(f"<h2 id='i{n}'>{E(k[0].upper() + k[1:])} ({_s(len(d[k]), 'paire')})</h2>{fiches(d[k], noms, T, cx, lambda p: p.croises, lambda p: EP.nom_inverse(p, noms))}"
                    for n, k in enumerate(v))
    restent = sum(len(d[k]) for k in TR.RESTENT)
    corps = f"""{STYLE}{CSS}
<h1>Ordre inverse : ce qui reste, ce qui sort</h1>
<p>Les deux textes ont les mêmes mots, mais l'un avant l'autre ici, après là, sans être voisins. Vous avez jugé chaque ensemble de mots une fois (M-145).
{nb(restent)} paires restent dans <a href='registre_souple.html'>le registre</a>, {nb(sum(map(len, d.values())) - restent)} en sont sorties et se lisent ici, toutes.</p>
<div class='wrap'><table><tr><th>où va la paire</th><th class='n'>paires</th></tr>{lig}</table></div>
<p>Pour vos « je ne sais pas », la distance décide : la paire reste quand deux de ses mots communs se touchent ou n'ont qu'un mot entre eux, dans les deux textes. Cette règle a été trouvée en regardant vos réponses :
elle les résume, elle ne les prouve pas. Une paire sortie peut revenir si vous le dites.</p>
<p>Quand les deux mots sont <b>voisins</b>, l'échange se lit sur la page <a href='inversions.html'>Les inversions</a>.</p>
{LEGENDE}
<p><input id='q' placeholder='chercher un mot' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
<p class='small'>Vos réponses et vos commentaires : <code>jugements_inverses.json</code>. Table : <code>tables/epars_equations.csv</code>, colonne <code>tri</code>.</p>
{CHERCHER}"""
    return page("Ordre inverse", corps)


PAGES = {"epars_problemes.html": page_problemes, "epars_tri.html": page_tri, "epars_juger.html": page_juger, "epars_rangees.html": page_rangees, "moules.html": page_moules, "moules_mixtes.html": page_mixtes, "inverses_juger.html": page_inverses}

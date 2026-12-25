"""M-125 : les pages des mots épars rangés. Données : `epars_problemes`.

- `epars_problemes.html` : le rangement, ce qui sort des paires (liste à part), l'ordre inverse, les paires éloignées ;
- `epars_juger.html` : les équations que l'auteur juge une à une (oui, non, incertain), enregistrées par `serveur.py` ;
- `moules.html` : la typologie des moules en trois questions ;
- `moules_mixtes.html` : les moules sans mot plein (حروف, mots sans racine)."""

from __future__ import annotations

import collections

from . import epars_problemes as EP
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc

CSS = """<style>.pr .ar{font-size:20px;line-height:1.9}.k{border-bottom:2px solid var(--ink2)}.iv{background:var(--soft);border-bottom:2px dotted var(--ink2);border-radius:3px;padding:0 2px}
.f{background:color-mix(in srgb,var(--s1) 16%,transparent);border-bottom:2px solid var(--s1);border-radius:3px;padding:0 2px}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}@media (max-width:900px){.deux{grid-template-columns:1fr}}
.rep{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:4px 0 0}.rep .com{flex:1;min-width:180px;font-size:14px;padding:3px}
.juge{border-bottom:1px solid var(--line);padding:8px 0}.juge.fait{border-left:4px solid var(--s1);padding-left:10px}
.barre{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);z-index:2}</style>"""
LEGENDE = ("<p class='small'>Dans les paires : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> "
           "· <span class='k'>constante</span> · <span class='iv'>mot commun, mais dans l'autre ordre</span>.</p>")
AR = "<bdi class='ar-i'>{}</bdi>".format


def _texte(W, places: dict, autre: dict, cx, com) -> str:
    out = []
    for i, m in enumerate(W):
        w = places.get(i)
        if w is None:
            out.append(f"<span class='iv'>{E(m.forme)}</span>" if EP.mot_plein(m, cx) and EP.nom_plein(m) in com else E(m.forme))
        else:
            cl = "k" if w < EP.P_RACINE else "cq" if w == EP.P_RACINE else "f" if m.forme == autre[i] else "cr"
            out.append(f"<span class='{cl}'>{E(m.forme)}</span>")
    return " ".join(out)


def _ref(W) -> str:
    s, v = W[0].ref.split(":")[:2]
    return f"<a href='registre_souple_{int(s):03d}.html#v{v}'>{s}:{v}</a>"


def montrer(p: EP.Paire, T: dict, cx) -> str:
    A, B, com = T[p.a][0], T[p.b][0], set(p.croises)
    ta = _texte(A, {i: w for i, _, w in p.eq}, {i: B[j].forme for i, j, _ in p.eq}, cx, com)
    tb = _texte(B, {j: w for _, j, w in p.eq}, {j: A[i].forme for i, j, _ in p.eq}, cx, com)
    return (f"<div class='pr'><div class='ar'>{ta}</div><div class='ar'>{tb}</div><div class='small'>{_ref(A)} / {_ref(B)} · {E(p.id)}"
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


def fiches(ps: list, noms, T, cx, cle=lambda p: p.cle, titre=None) -> str:
    out = []
    for k, v, m in par_equation(ps, cle):
        t = titre(v[0]) if titre else EP.nom(k, noms)
        out.append(f"<details class='fiche' data-t='{E(t)}'><summary>{_ar(t, 19)} <span class='small'>— {_s(m, 'texte')}, {_s(len(v), 'paire')}</span></summary>"
                   f"<div class='corps deux'>{''.join(montrer(p, T, cx) for p in v)}</div></details>")
    return "".join(out)


def de(ps, *sortes) -> list:
    return [p for p in ps if p.sorte in sortes]


QUOI = {
    EP.BLOC: ("les mots pleins se suivent, avec des <bdi>حروف</bdi> au plus entre eux ; ou un mot plein touche un mot sans racine (<bdi class='ar-i'>ٱلَّذِين كَفَرُوا</bdi>)", "restent : formules ou parties communes"),
    EP.DEUX: ("au moins deux mots pleins différents, dans le même ordre", "restent"),
    EP.MOULE: ("un mot plein, et une constante au moins qui ne le touche pas", "<a href='epars_juger.html'>vous jugez l'équation</a>"),
    EP.RACINE: ("un mot plein sûr ; l'autre n'est parent que par la racine", "<a href='epars_juger.html'>vous jugez l'équation</a>"),
    EP.INVERSE: ("deux mots communs, l'un avant l'autre ici, après là", "à voir (section 3)"),
    EP.SANS: ("des constantes, sans mot plein sûr", "<a href='moules_mixtes.html'>page à part</a>"),
    EP.COLLE: ("un mot plein et les <bdi>حروف</bdi> qui le touchent, rien d'autre", "liste à part (section 2)"),
    EP.SEUL: ("un seul mot, ou une seule constante, même répétée", "erreurs : liste à part (section 2)"),
}


def page_problemes(ps, noms, T, cx, s) -> str:
    n, c = s["paires"], s["sortes"]
    lig = "".join(f"<tr><td><b>{E(q)}</b><br><span class='small'>{QUOI[q][0]}</span></td><td class='n'>{nb(c.get(q, 0))}</td><td class='n'>{_pc(c.get(q, 0) / n)}</td>"
                  f"<td>{QUOI[q][1]}</td></tr>" for q in EP.SORTES)
    ok = c.get(EP.BLOC, 0) + c.get(EP.DEUX, 0)
    inv = de(ps, EP.INVERSE)
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : le rangement</h1>
<p>Les {nb(n)} paires de mots épars, rangées selon ce que les deux textes ont en commun <b>dans le même ordre</b> (M-124, corrigé
en M-125). Le registre n'a pas encore changé : ce qui doit en sortir en sortira en une fois, après vos jugements.</p>
<ul><li><b>Un mot plein</b> : un mot à racine, ou un nom propre. <b>Une constante</b> : tout le reste, les <bdi>حروف</bdi>, mais aussi
{AR("ٱلَّذِين")}, {AR("مَن")}, {AR("هُم")}. La {AR("و")} seule ne compte pas.</li>
<li><b>« … »</b> : il y a autre chose entre les deux, dans l'un des textes au moins.</li></ul>
<h2>1. Le tableau</h2>
<div class='wrap'><table><tr><th>ce que la paire a en commun</th><th class='n'>paires</th><th class='n'>part</th><th>où elles vont</th></tr>{lig}</table></div>
<p>{nb(ok)} paires ({_pc(ok / n)}) restent sans question. Parmi elles, {nb(s['eloignees'])} portent la marque « éloignée » : l'équation
tient moins du quart du passage. Voir aussi <a href='moules.html'>la typologie des moules</a>.</p>
<h2>2. La liste à part</h2>
<p>Ces paires n'ont en commun qu'un mot. Elles ne sont pas de vrais <bdi>متشابهات</bdi>.</p>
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


N_VUES = 4
SCRIPT_JUGER = """<script>
(function(){const CLE='%s',SRV=location.protocol.startsWith('http'),L=[...document.querySelectorAll('.juge')],info=document.getElementById('srv'),
cnt=document.getElementById('cnt'),reste=document.getElementById('reste');let etat={},pret=false;
function maj(){let n=0;for(const x of L){const r=etat[x.dataset.k]||{};const f=!!r.v;n+=f;x.classList.toggle('fait',f);
 x.style.display=reste.checked&&f&&!x.contains(document.activeElement)?'none':''}cnt.textContent=n+' / '+L.length+' %s'}
function garder(){try{localStorage.setItem(CLE,JSON.stringify(etat))}catch(e){}
 if(SRV&&pret)fetch('/reponses/'+CLE,{method:'POST',body:JSON.stringify({n:0,etat})}).then(r=>{info.textContent=r.ok?'enregistré dans le projet':'ÉCHEC de l’enregistrement'})
 .catch(()=>{info.textContent='ÉCHEC de l’enregistrement'})}
function remplir(){for(const x of L){const k=x.dataset.k,r=etat[k]||{};
 for(const b of x.querySelectorAll('input[type=radio]')){b.checked=r.v===b.value;b.onchange=()=>{etat[k]={...(etat[k]||{}),v:b.value,e:x.dataset.t};garder();maj()}}
 const c=x.querySelector('.com');c.value=r.c||'';c.onchange=()=>{etat[k]={...(etat[k]||{}),c:c.value,e:x.dataset.t};garder()}}maj()}
reste.onchange=maj;try{etat=JSON.parse(localStorage.getItem(CLE)||'{}')}catch(e){}remplir();
if(SRV)fetch('/reponses/'+CLE).then(r=>r.ok?r.json():Promise.reject()).then(s=>{etat={...etat,...s};pret=true;info.textContent='enregistrement dans le projet actif';remplir()})
 .catch(()=>{info.textContent='serveur absent : réponses gardées dans ce navigateur seulement'});
else info.textContent='réponses gardées dans ce navigateur seulement'})();
</script>"""                                            # (nom des réponses, ce qui est jugé)
SCRIPT = SCRIPT_JUGER % (EP.REPONSES, "équations jugées")


def _juger(ps, noms, T, cx) -> str:
    out = []
    for k, (cle, v, m) in enumerate(par_equation(ps)):
        t, sig = EP.nom(cle, noms), EP.signature(cle)
        plus = f"<details><summary class='small'>les {len(v) - N_VUES} autres paires</summary><div class='deux'>{''.join(montrer(p, T, cx) for p in v[N_VUES:])}</div></details>" \
            if len(v) > N_VUES else ""
        choix = "".join(f"<label><input type='radio' name='{v[0].sorte[-6:]}{k}' value='{x}'> {x}</label>" for x in ("oui", "non", "incertain"))
        out.append(f"<div class='juge' data-k='{E(sig)}' data-t='{E(t)}'><div>{_ar(t, 22)} <span class='small'>— {_s(m, 'texte')}, {_s(len(v), 'paire')}</span></div>"
                   f"<div class='deux'>{''.join(montrer(p, T, cx) for p in v[:N_VUES])}</div>{plus}<div class='rep'>{choix}"
                   f"<input class='com' placeholder='commentaire (facultatif)'></div></div>")
    return "".join(out)


def page_juger(ps, noms, T, cx, s) -> str:
    m, r = de(ps, EP.MOULE), de(ps, EP.RACINE)
    em, er = par_equation(m), par_equation(r)
    tete = sum(len(v) for _, v, n in em if n >= 5)
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : les équations à juger</h1>
<p>Pour chaque équation, une question : <b>ses paires sont-elles de vrais <bdi>متشابهات</bdi> ?</b> Votre réponse vaut pour toutes ses
paires. « non » les fera sortir ; « incertain » les laisse. Si une seule paire fait exception, dites-le dans le commentaire.</p>
<p>Les équations qui touchent le plus de textes viennent d'abord : les {nb(sum(n >= 5 for *_, n in em))} premières des moules (5 textes ou plus)
règlent {nb(tete)} paires sur {nb(len(m))}. Les réponses s'enregistrent seules ; vous pouvez vous arrêter quand vous voulez.</p>
{LEGENDE}
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les équations jugées</label> · <span id='srv' class='small'></span></div>
<h2>1. Un mot plein dans un moule : {nb(len(em))} équations, {nb(len(m))} paires</h2>
{_juger(m, noms, T, cx)}
<h2>2. Un mot plein et un mot de même racine : {nb(len(er))} équations, {nb(len(r))} paires</h2>
<p>Entre crochets, la racine : les deux textes n'ont pas le même mot à cette place.</p>
{_juger(r, noms, T, cx)}
{SCRIPT}"""
    return page("Mots épars : les équations à juger", corps)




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
<p>« <a href='segment_seul.html'>Le segment seul</a> » emploie aussi le mot moule, pour autre chose : ce qui se répète <b>à l'intérieur d'un seul
texte</b>. Ici, le moule est ce que <b>deux textes</b> ont en commun.</p>"""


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
<h2>6. Les équations de chaque type</h2>
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{listes}
<p class='small'>Entre crochets : une racine commune, sans le même mot ; ce n'est pas une partie fixe du moule. Table :
<code>tables/epars_equations.csv</code>, colonnes <code>fait_de</code>, <code>tenue</code>, <code>vide_milieu</code>, <code>vide_bords</code>, <code>vide_mot</code>, <code>moule</code>.</p>
{CHERCHER}"""
    return page("Les moules : une typologie", corps)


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
    corps = f"""{STYLE}{CSS}
<h1>Moules mixtes : <bdi>حروف</bdi> et mots sans racine</h1>
<p>Les {nb(len(v))} paires dont le moule n'a aucun mot plein : {AR("مَن … أُولَٰئِك هُم")}. Votre décision : une page séparée (M-125).
Les paires qui n'ont que des <bdi>حروف</bdi> identiques, sans rien d'autre, sont dans <a href='structures_huruf.html'>les structures de <bdi>حروف</bdi></a>.</p>
{LEGENDE}
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
{CHERCHER}"""
    return page("Moules mixtes", corps)


PAGES = {"epars_problemes.html": page_problemes, "epars_juger.html": page_juger, "moules.html": page_moules, "moules_mixtes.html": page_mixtes}

"""Le registre des paires (M-95, décision M-93 (1)) : l'entrée « Les paires » de la description.

Une page par sourate et par découpage (`registre_<d>_<sss>.html`) et une page d'entrée (`registre_<d>.html`).
Dans la page d'une sourate, chaque segment (ou verset) dans l'ordre du texte :
- un texte à sa première place dans le Coran : le texte, toutes ses références, ses paires (fermées ; un clic les ouvre),
  chacune en couleur avec ses marques ;
- un texte déjà donné plus haut ou dans une sourate précédente : une ligne qui renvoie à sa première place.
Une paire se lit donc sous ses deux textes. Les paires sont écrites par le navigateur, à l'ouverture, depuis les données
de la page (les couleurs de `tables/description_<d>.csv`). Présentation seulement : rien n'est classé."""

from __future__ import annotations

import collections
import functools
import json

from . import couleurs as CL
from . import variations as V
from .chemins import RAW
from .pages import E, nb, page

NOMS_D = {"souple": "segments souples", "aya": "versets"}
AUTRE = {"souple": "aya", "aya": "souple"}

CSS_REG = """<style>
.e,.e0,.er{border-bottom:1px solid var(--line)}
.e>summary,.e0,.er{display:grid;grid-template-columns:8em 1fr;column-gap:16px;align-items:baseline;padding:5px 0}
.e>summary{cursor:pointer;list-style:none}.e>summary::-webkit-details-marker{display:none}
.e>summary:hover{background:color-mix(in srgb,var(--soft) 70%,transparent)}
.m{display:flex;flex-direction:column;gap:1px;font-size:12px;color:var(--ink2);line-height:1.35;unicode-bidi:isolate}
.m .rf{font-variant-numeric:tabular-nums;color:var(--ink2)}
.m .np{color:var(--s1);white-space:nowrap}.m .np::before{content:'▸ '}.e[open]>summary .np::before{content:'▾ '}
.vs{font-size:12px;color:var(--s2);padding:8px 0 2px}.vs a{color:var(--s2)}
.m .fs{display:block;font-size:11px;color:var(--s4);line-height:1.6}.m .fs a{color:var(--s4);display:inline-block}.m .fs .ar-i{font-size:14px}
.m .mo{display:block;font-size:11px;color:var(--s2);line-height:1.6}.m .mo a{color:var(--s2);display:inline-block}.m .mo .ar-i{font-size:14px}
.m .ail{color:var(--grey)}.m .a3{color:var(--s2)}
.e .ar,.e0 .ar,.er .ar{font-size:22px;line-height:1.8;unicode-bidi:isolate}
.e0 .ar{color:var(--ink2)}.e0 .m .rf{color:var(--grey)}
.er .ar{color:var(--grey);font-size:19px}.er .m a{font-size:12px}
.prs{margin:2px 0 12px 8em;padding-left:16px;border-left:2px solid var(--soft)}
.prs .tous{font-size:12px;color:var(--ink2);margin:4px 0}
.pr{border:1px solid var(--line);border-radius:8px;padding:6px 14px 6px;margin:8px 0;background:var(--bg)}
.pr.a3{border-color:color-mix(in srgb,var(--s2) 55%,var(--line))}
.pr .ar{font-size:22px;line-height:1.95}
.pr .ar+.ar{border-top:1px dashed var(--line)}
.pm{font-size:12px;color:var(--ink2);margin-top:2px}.pm .ref,.pm a{unicode-bidi:isolate}
.tag.a3{border-color:var(--s2);color:var(--s2)}
.pid{color:var(--grey)}
.outils{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0;font-size:13px}
.outils button,.outils input{font-size:13px;padding:3px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.sour{display:flex;gap:16px;flex-wrap:wrap;font-size:14px;margin:4px 0 12px}
.souras{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:8px;margin:10px 0 18px}
.so{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:8px;padding:6px 10px;text-decoration:none;color:var(--ink2);font-size:12px;line-height:1.4}
.so:hover{border-color:var(--s1);text-decoration:none;background:color-mix(in srgb,var(--s1) 5%,transparent)}
.so b{font-size:17px;color:var(--ink);font-weight:600}.so .a3{color:var(--s2)}
</style>"""

JS_REG = r"""<script>(function(){
var D=JSON.parse(document.getElementById('donnees').textContent),PRE=D.pre;
var K={b:'cb',s:'cs',w:'cw',r:'cr'};
var M={nu:"place non unique : ce mot revient dans l'un des deux textes ; sa place est celle que choisit le comparateur",
x:"ordre inverse : ce mot (ou cette suite) et son voisin échangent leur place d'un texte à l'autre"};
var RE=/^([bswr])(\d+)(?:=(\d))?(?::([^+]*))?((?:\+[a-z]+)*)$/;
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function texte(mots,codes){
 var w=mots.split(' '),c=codes.split(' '),o=[];
 for(var i=0;i<w.length;i++){
  if(c[i]==='h'){o.push("<span class='chf' title='"+esc(D.th||'')+"'>"+esc(w[i])+"</span>");continue}
  var m=RE.exec(c[i]||'.');
  if(!m){o.push(esc(w[i]));continue}
  var mq=(m[5]||'').split('+'),cls=K[m[1]],ti=[];
  if(m[1]==='r'){var cd=+m[3],r=m[4];
   if(cd===3){cls='cq';ti.push(r?'même racine '+r+' (une autre base)':'même racine (une autre base)')}
   else{var q=cd===1?'même base (une lettre, un pronom ou une terminaison change)':'même base (le pronom change)';ti.push(r?q+', racine '+r:q)}}
  if(mq.indexOf('nu')>=0){cls+=' nu';ti.push(M.nu)}
  if(mq.indexOf('x')>=0){cls+=' inv';ti.push(M.x)}
  o.push("<span class='"+cls+"' data-i='"+i+"' data-p='"+m[2]+"'"+(ti.length?" title='"+esc(ti.join(' · '))+"'":"")+">"+esc(w[i])+"</span>");
 }
 return "<span class='tx'>"+o.join(' ')+"</span>";
}
function refs(s){var V=window.VERSETS||{};return s.split(' ').map(function(r){return "<span class='ref' data-v='"+r+"' title='"+esc(V[r]||'')+"'>"+r+"</span>"}).join(' ')}
function lien(o){var s=D.t[o][2];return PRE+('00'+s).slice(-3)+'.html#t'+o}
function paire(k,x){
 var me=D.t[k],ot=D.t[x[0]];
 return "<div class='pr"+(x[4]?" a3":"")+"'><div class='ar'>"+texte(me[0],x[1])+"</div><div class='ar'>"+texte(ot[0],x[2])+
  "</div><div class='pm'>"+refs(ot[1])+" · <a href='"+lien(x[0])+"'>à sa place</a>"+
  (x[4]?" · <span class='tag a3'>"+esc(x[4])+"</span>":"")+(x[6]?" · <span class='tag'>jugée par vous</span>":"")+" · <span class='pid' title='porte "+esc(x[3])+"'>"+esc(x[5])+"</span></div></div>";
}
function remplir(d){var b=d.querySelector('.prs');if(!b||b.getAttribute('data-ok'))return;b.setAttribute('data-ok','1');
 var k=b.getAttribute('data-k'),me=D.t[k],tous=me[1].split(' ').length>1?"<div class='tous'>Ce texte, à toutes ses places : "+refs(me[1])+"</div>":"";
 b.innerHTML=tous+(D.p[k]||[]).map(function(x){return paire(k,x)}).join('')}
document.addEventListener('toggle',function(e){var d=e.target;if(d.open&&d.classList&&d.classList.contains('e'))remplir(d)},true);
function aller(){if(!location.hash)return;var x=document.getElementById(location.hash.slice(1));
 if(x&&x.tagName==='DETAILS'){x.open=true;remplir(x)}if(x)x.scrollIntoView()}
window.addEventListener('hashchange',aller);aller();
var b1=document.getElementById('tout'),b2=document.getElementById('rien');
if(b1)b1.onclick=function(){document.querySelectorAll('details.e').forEach(function(d){d.open=true;remplir(d)})};
if(b2)b2.onclick=function(){document.querySelectorAll('details.e').forEach(function(d){d.open=false})};
})();</script>"""


def occurrences(units, r) -> list[tuple[int, str]]:
    """Chaque segment (ou verset) du Coran, dans l'ordre du texte : (texte, référence s:v)."""
    idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
    out = []
    for s in V.load_segments(units, r.decoupage):
        k = idx.get(" ".join(e.form for e in s.els))
        if k is not None:
            out.append((k, s.label))
    return out


def fichier(d: str, s: int) -> str:
    return f"registre_{d}_{s:03d}.html"


def construire(occ: list[tuple[int, str]], r, rows: list[dict], structures: list[dict] | None = None,
               formules_a_part: bool = False) -> dict:
    """La première place de chaque texte, les paires de chaque texte (les deux sens), les occurrences par sourate.
    `formules_a_part` (M-115) : une paire « formule seule » n'est pas montrée ; ses textes renvoient à la formule."""
    premiere: dict[int, tuple[int, int]] = {}
    par_sourate: dict[int, list[tuple[int, str]]] = collections.defaultdict(list)
    for n, (k, ref) in enumerate(occ):
        s = int(ref.split(":")[0])
        premiere.setdefault(k, (s, n))
        par_sourate[s].append((k, ref))
    paires: dict[int, list] = collections.defaultdict(list)
    formules: dict[int, collections.Counter] = collections.defaultdict(collections.Counter)   # M-115
    textes_formule: dict[str, set] = collections.defaultdict(set)
    paires_formule: collections.Counter = collections.Counter()
    for x in rows:
        if formules_a_part and x.get("formule"):
            F = x["formule"]
            formules[x["a"]][F] += 1
            formules[x["b"]][F] += 1
            textes_formule[F].update((x["a"], x["b"]))
            paires_formule[F] += 1
            continue
        ca, cb = (z.strip() for z in x["couleurs"].split("|", 1))
        j = [1] if x.get("jugee") else []                    # M-135
        paires[x["a"]].append([x["b"], ca, cb, x["porte"], x["marque"], x["id"], *j])
        paires[x["b"]].append([x["a"], cb, ca, x["porte"], x["marque"], x["id"], *j])
    for k in paires:
        paires[k].sort(key=lambda p: premiere.get(p[0], (999, 10 ** 9))[1])
    moules: dict[int, collections.Counter] = collections.defaultdict(collections.Counter)   # M-113
    for x in structures or []:
        moules[x["a"]][x["moule"]] += 1
        moules[x["b"]][x["moule"]] += 1
    return {"premiere": premiere, "par_sourate": par_sourate, "paires": paires, "moules": moules,
            "formules": formules, "textes_formule": textes_formule, "paires_formule": paires_formule}


def ancre_formule(F: str) -> str:
    return "f-" + F.replace(" ", "_")


def renvoi_formules(d: str, fo: collections.Counter) -> str:
    """M-115 : les paires « formule seule » d'un texte : un renvoi vers chaque formule, dans « Les formules du registre »."""
    if not fo:
        return ""
    liens = " · ".join(f"<a href='formules_registre_{d}.html#{E(ancre_formule(F))}' title='ce texte ne partage que cette "
                       f"formule avec {n} texte{'s' if n > 1 else ''}'><bdi class='ar-i' dir='rtl'>{E(F)}</bdi> ({nb(n)})</a>"
                       for F, n in fo.most_common())
    return f"<span class='fs'>formule seule : {liens}</span>"


def renvoi_moules(d: str, mo: collections.Counter) -> str:
    """M-113 : les structures de حروف d'un texte : un renvoi vers chaque moule, dans l'entrée « Structures de حروف »."""
    from .structures_huruf import ancre
    if not mo:
        return ""
    liens = " · ".join(f"<a href='structures_huruf.html#{E(ancre(m, d))}' title='structures de حروف : ce texte partage ce "
                       f"moule avec {n} texte{'s' if n > 1 else ''}'><bdi class='ar-i' dir='rtl'>{E(m)}</bdi> ({nb(n)})</a>"
                       for m, n in mo.most_common())
    return f"<span class='mo'>moule de <bdi>حروف</bdi> : {liens}</span>"


def signal(xs: list | None) -> str:
    """M-117 : le verset entier est proche d'un autre (vue « variation ») sans qu'aucun de leurs segments soit en paire."""
    if not xs:
        return ""
    liens = " · ".join(f"<a href='{fichier('aya', s0)}#t{k}'>{E(autre)}</a>" for autre, k, s0 in xs)
    return f"<div class='vs'>Le verset entier fait paire avec {liens}, sans aucune paire de segments.</div>"


def meta(ref: str, refs: list[str]) -> str:
    """La colonne de gauche d'une ligne : la place (s:v), et combien d'autres places a ce texte (ouverte, non fermée)."""
    autres = len(refs) - 1
    ail = (f"<span class='ail' title='{E(' '.join(refs))}'>+ {nb(autres)} autre{'s' if autres > 1 else ''} "
           f"place{'s' if autres > 1 else ''}</span>") if autres > 0 else ""
    return f"<span class='m'><span class='rf'>{E(ref)}</span>{ail}"


ATTR, SUITE, SEUL = " title='{}'", " <bdi>{}</bdi>", "<bdi>{}</bdi>"      # au survol ; après le numéro ; dans sa case


@functools.lru_cache(maxsize=1)
def noms_sourates() -> dict[int, str]:
    """{numéro : nom}, lu à chaque calcul dans le fichier KFGQPC du projet (M-96 (5)) ; vide s'il n'y est pas."""
    p = RAW / "kfgqpc" / "hafs" / "hafsData_v18.json"
    if not p.exists():
        return {}
    return {int(x["sora"]): x["sora_name_ar"].strip() for x in json.loads(p.read_text(encoding="utf-8"))}


def nom(s: int, forme: str) -> str:
    n = noms_sourates().get(s)
    return forme.format(E(n)) if n else ""


def page_sourate(d: str, s: int, r, reg: dict, sourates: list[int]) -> tuple[str, dict]:
    T, premiere, paires = r.textes, reg["premiere"], reg["paires"]
    moules = reg.get("moules", {})
    fos = reg.get("formules", {})
    sig = reg.get("signaux") or {}
    lignes, vus, versets, donnees_t, donnees_p = [], set(), set(), {}, {}
    c = collections.Counter()

    def tx(k: int) -> None:
        if k not in donnees_t:
            donnees_t[k] = [" ".join(T[k].forms), " ".join(T[k].refs), premiere.get(k, (s, 0))[0]]
    for k, ref in reg["par_sourate"][s]:
        c["segments"] += 1
        ancre = ""
        if ref not in versets:
            versets.add(ref)
            ancre = f"<span id='v{ref.split(':')[1]}'></span>{signal(sig.get(ref))}"
        texte = E(" ".join(T[k].forms))
        if premiere[k][0] == s and k not in vus:
            vus.add(k)
            c["textes"] += 1
            ps = paires.get(k, [])
            if ps:
                c["textes_avec_paires"] += 1
                c["paires"] += len(ps)
                c["a3"] += sum(1 for p in ps if p[4])
                tx(k)
                for p in ps:
                    tx(p[0])
                donnees_p[k] = ps
                a3 = "<span class='a3'>à vérifier (A3)</span>" if any(p[4] for p in ps) else ""
                lignes.append(f"{ancre}<details class='e' id='t{k}'><summary>{meta(ref, T[k].refs)}"
                              f"<span class='np'>{nb(len(ps))} paire{'s' if len(ps) > 1 else ''}</span>{a3}"
                              f"{renvoi_moules(d, moules.get(k))}{renvoi_formules(d, fos.get(k))}</span>"
                              f"<span class='ar'>{texte}</span></summary>"
                              f"<div class='prs' data-k='{k}'></div></details>")
            else:
                lignes.append(f"{ancre}<div class='e0' id='t{k}'>{meta(ref, T[k].refs)}{renvoi_moules(d, moules.get(k))}{renvoi_formules(d, fos.get(k))}</span>"
                              f"<span class='ar'>{texte}</span></div>")
        else:
            c["renvois"] += 1
            s0 = premiere[k][0]
            ou = "plus haut" if s0 == s else f"en {s0}"
            lignes.append(f"{ancre}<div class='er'><span class='m'><span class='rf'>{E(ref)}</span>"
                          f"<a href='{fichier(d, s0)}#t{k}' title='même texte, décrit à sa première place'>déjà donné "
                          f"({ou})</a></span><span class='ar'>{texte}</span></div>")
    i = sourates.index(s)
    prec = f"<a href='{fichier(d, sourates[i - 1])}'{nom(sourates[i - 1], ATTR)}>← sourate {sourates[i - 1]}</a>" if i else ""
    suiv = f"<a href='{fichier(d, sourates[i + 1])}'{nom(sourates[i + 1], ATTR)}>sourate {sourates[i + 1]} →</a>" if i + 1 < len(sourates) else ""
    donnees = {"th": CL.TITRE_H, "pre": f"registre_{d}_", "t": {str(k): v for k, v in donnees_t.items()},
               "p": {str(k): v for k, v in donnees_p.items()}}
    js = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    corps = f"""{CSS_REG}
<h1>Les paires · sourate {s}{nom(s, SUITE)} <span class='small'>({NOMS_D[d]})</span></h1>
<div class='sour'>{prec}<a href='registre_{d}.html'>toutes les sourates</a>{suiv}
<a href='{fichier(AUTRE[d], s)}'>la même sourate en {NOMS_D[AUTRE[d]]}</a></div>
<p>{nb(c['segments'])} {'segments' if d == 'souple' else 'versets'}, dans l'ordre du texte ; {nb(c['textes_avec_paires'])}
textes ont des paires ({nb(c['paires'])} paires). Un clic sur un texte ouvre ses paires ; chaque paire se lit aussi sous
son autre texte. Un texte déjà donné plus haut renvoie à sa première place.</p>
{CL.LEGENDE}
<div class='outils'><button id='tout'>tout ouvrir</button><button id='rien'>tout fermer</button></div>
{''.join(lignes)}
<script type='application/json' id='donnees'>{js}</script>
{JS_REG}"""
    return page(f"Les paires · sourate {s}", corps), dict(c)


def page_entree(d: str, r, rows: list[dict], comptes: dict[int, dict], reg: dict) -> str:
    T = r.textes
    tot = collections.Counter()
    for x in comptes.values():
        tot.update(x)
    tuiles = "".join(
        f"<a class='so' href='{fichier(d, s)}'><b>{s}{nom(s, SUITE)}</b><span>{nb(x.get('textes_avec_paires', 0))} textes en paire</span>"
        f"<span>{nb(x.get('paires', 0))} paires</span>"
        + (f"<span class='a3'>{nb(x['a3'])} à vérifier (A3)</span>" if x.get("a3") else "") + "</a>"
        for s, x in sorted(comptes.items()))
    lignes = "".join(
        f"<tr><td class='n'><a href='{fichier(d, s)}'>{s}</a></td><td>{nom(s, SEUL)}</td><td class='n'>{nb(x.get('segments', 0))}</td>"
        f"<td class='n'>{nb(x.get('textes', 0))}</td><td class='n'>{nb(x.get('textes_avec_paires', 0))}</td>"
        f"<td class='n'>{nb(x.get('paires', 0))}</td><td class='n'>{nb(x.get('a3', 0)) if x.get('a3') else ''}</td></tr>"
        for s, x in sorted(comptes.items()))
    pf = reg.get("paires_formule") or {}
    a3 = [x for x in rows if x["marque"] and not (pf and x.get("formule"))]
    liste = "".join(
        f"<div class='pr a3'><div class='ar'>{CL.html(x['texte_a'].split(), CL.lire(x['couleurs'])[0])}</div>"
        f"<div class='ar'>{CL.html(x['texte_b'].split(), CL.lire(x['couleurs'])[1])}</div>"
        f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])} · <a href='{fichier(d, reg['premiere'][x['a']][0])}#t{x['a']}'>"
        f"à sa place</a> · <span class='pid'>{E(x['id'])}</span></div></div>" for x in a3)
    mot = "segment" if d == "souple" else "verset"
    corps = f"""{CSS_REG}
<h1>Les paires <span class='small'>({NOMS_D[d]})</span></h1>
<p>{_phrase_sorties(len(rows), reg.get("sortent"), d)}{_phrase_formules(d, pf)} Elles sont rangées par
sourate, dans l'ordre du texte : chaque {mot} du Coran est à sa place ; un texte est décrit à sa première place, avec
toutes ses paires, et chaque paire se lit sous ses deux textes. Les couleurs disent ce que le comparateur aligne.</p>
{CL.LEGENDE}
<div class='outils'><label>aller au verset <input id='va' placeholder='2:255' size='8'></label><button id='vab'>aller</button>
<span class='small'>{nb(tot['segments'])} {mot}s · {nb(len(T))} textes · {nb(tot['textes_avec_paires'])} textes en paire ·
{nb(len(rows))} paires</span></div>
<script>(function(){{function go(){{var v=(document.getElementById('va').value||'').trim().split(':');
if(v.length<2||!+v[0])return;location.href='registre_{d}_'+('00'+(+v[0])).slice(-3)+'.html#v'+(+v[1])}}
document.getElementById('vab').onclick=go;document.getElementById('va').onkeydown=function(e){{if(e.key==='Enter')go()}}}})();</script>
<h2>Les sourates</h2>
<div class='souras'>{tuiles}</div>
<details><summary class='small'>Le tableau des sourates (avec les {mot}s et les textes à leur première place)</summary>
<div class='wrap'><table><tr><th class='n'>sourate</th><th>nom</th><th class='n'>{mot}s</th><th class='n'>textes à leur première place</th>
<th class='n'>dont en paire</th><th class='n'>paires</th><th class='n'>dont « à vérifier (A3) »</th></tr>{lignes}</table></div>
</details>
<h2>Les paires « à vérifier (A3) » ({nb(len(a3))})</h2>
<p>Les paires de la seule porte 3 que vous n'avez pas tranchées (M-50, M-92) : une ouverture commune, puis un mot partagé
décalé (M-94). Elles sont décrites comme les autres, à leur place ; elles ne construisent pas les familles (M-94 (1)).</p>
{liste or "<p>Aucune.</p>"}"""
    return page(f"Les paires · registre ({NOMS_D[d]})", corps)


def _phrase_sorties(n: int, sortent: dict | None, d: str = "souple") -> str:
    """M-135 : ce que le registre ne montre plus, et où le lire."""
    if not sortent:
        return f"Toutes les paires de la porte ({nb(n)}), décrites une à une, sans classe ni seuil."
    if d == "aya":
        return (f"{nb(n)} paires, décrites une à une, sans classe ni seuil. {nb(len(sortent))} autres paires, au lien trop mince, en sont "
                f"sorties selon vos décisions (M-137, M-140) ; elles se lisent toujours dans « <a href='versets_tri.html'>Versets : ce qui sort</a> ».")
    from .registre import PAGE
    c = collections.Counter(PAGE[v] for v in sortent.values())
    noms = (("formules_souple.html#paires", "Formules"), ("moules_mixtes.html", "Moules mixtes"), ("epars_tri.html", "Ce qui reste, ce qui sort"), ("inverses_juger.html", "Ordre inverse"))
    ou = ", ".join(f"{nb(c[f.split('#')[0]])} dans « <a href='{f}'>{t}</a> »" for f, t in noms)
    return (f"{nb(n)} paires, décrites une à une, sans classe ni seuil. {nb(len(sortent))} autres paires, au lien trop mince, en sont "
            f"sorties selon vos décisions (M-135 à M-146) ; elles se lisent toujours : {ou}.")


def _phrase_formules(d: str, pf) -> str:
    if not pf:
        return ""
    return (f" Sauf {nb(sum(pf.values()))} paires qui ne partagent qu'une formule (M-115, à l'essai) : elles ne sont pas "
            f"montrées une à une ; chacun de leurs textes renvoie à sa formule, et <a href='formules_registre_{d}.html'>Les "
            f"formules du registre</a> donnent, pour chacune des {nb(len(pf))} formules, tous ses textes.")


def page_formules(d: str, r, reg: dict) -> str:
    """M-115 : chaque formule « seule », ses textes (références, texte, lien vers sa place dans le registre)."""
    T, premiere = r.textes, reg["premiere"]
    tf, pf = reg["textes_formule"], reg["paires_formule"]
    ordre = sorted(tf, key=lambda F: (-len(tf[F]), F))

    def texte(k: int, F: str) -> str:
        w, f = T[k].forms, F.split()
        n = len(f)
        i = next((i for i in range(len(w) - n + 1) if w[i:i + n] == f), None)
        if i is None:
            return E(" ".join(w))
        return (E(" ".join(w[:i])) + f" <b class='ff'>{E(' '.join(w[i:i + n]))}</b> " + E(" ".join(w[i + n:]))).strip()

    def ligne(k: int, F: str) -> str:
        s0 = premiere.get(k, (0, 0))[0]
        refs = " ".join(T[k].refs[:6]) + (" …" if len(T[k].refs) > 6 else "")
        return (f"<div class='ft'><a class='rf' href='{fichier(d, s0)}#t{k}' title='à sa place dans le registre'>{E(refs)}</a>"
                f"<span class='ar'>{texte(k, F)}</span></div>")
    det = "".join(
        f"<details class='fiche' id='{E(ancre_formule(F))}'><summary><span class='ar-i' dir='rtl'>{E(F)}</span> "
        f"<span class='small'>— {nb(len(tf[F]))} textes, {nb(pf[F])} paires</span></summary>"
        + "".join(ligne(k, F) for k in sorted(tf[F], key=lambda k: premiere.get(k, (999, 10 ** 9))[1])) + "</details>"
        for F in ordre)
    mot = "segments" if d == "souple" else "versets"
    corps = f"""{CSS_REG}
<style>.ft{{display:grid;grid-template-columns:9em 1fr;column-gap:16px;align-items:baseline;border-bottom:1px solid var(--line);padding:4px 0}}
.ft .ar{{font-size:21px;line-height:1.8;color:var(--ink2)}}.ft .ff{{color:var(--ink);font-weight:600}}.ft .rf{{font-size:12px}}
.fiche{{margin:6px 0}}</style>
<h1>Les formules du registre <span class='small'>({NOMS_D[d]})</span></h1>
<p>À l'essai (M-115, votre choix (b) de M-112) : les paires dont <b>tout le commun est une formule</b> (tout ce qui est
aligné est identique, d'un seul tenant, c'est une formule de M-48, et c'est moins de la moitié du plus long texte). Elles
restent des paires du matériau ; le registre ne les montre plus une à une. Ici, chaque formule avec tous ses textes : la
formule <b>en noir</b>, le reste du texte en gris ; la référence mène à la place du texte dans le registre.</p>
<p>{nb(sum(pf.values()))} paires, {nb(len(tf))} formules, {nb(len(set().union(*tf.values())) if tf else 0)} textes ({mot}).</p>
<div class='outils'><button onclick="document.querySelectorAll('details').forEach(x=>x.open=true)">tout ouvrir</button>
<button onclick="document.querySelectorAll('details').forEach(x=>x.open=false)">tout fermer</button></div>
{det}
<p class='small'>Table : <code>tables/description_{d}.csv</code>, colonne <code>formule</code>.</p>
<script>(function(){{var h=decodeURIComponent(location.hash.slice(1)),e=h&&document.getElementById(h);if(e){{e.open=true;e.scrollIntoView()}}}})();</script>"""
    return page(f"Les formules du registre ({NOMS_D[d]})", corps)


def ecrire(units, r, rows: list[dict], sorties, structures: list[dict] | None = None, formules_a_part: bool = False,
           signaux: dict | None = None, sortent: dict | None = None) -> dict:
    """Les pages du registre d'un découpage ; retourne les comptes par sourate. `structures` (M-113) : les structures de
    حروف, montrées par un renvoi vers leur moule. `formules_a_part` (M-115) : les paires « formule seule », montrées par un
    renvoi vers leur formule (page `formules_registre_<d>.html`)."""
    d = r.decoupage
    reg = construire(occurrences(units, r), r, rows, structures, formules_a_part)
    reg["signaux"] = signaux                                   # M-117 : {verset : [(autre verset, texte de verset)]}
    reg["sortent"] = sortent                                   # M-135 : {numéro de la paire : où elle va}
    if formules_a_part:
        (sorties / f"formules_registre_{d}.html").write_text(page_formules(d, r, reg), encoding="utf-8")
    sourates = sorted(reg["par_sourate"])
    comptes = {}
    for s in sourates:
        h, comptes[s] = page_sourate(d, s, r, reg, sourates)
        (sorties / fichier(d, s)).write_text(h, encoding="utf-8")
    (sorties / f"registre_{d}.html").write_text(page_entree(d, r, rows, comptes, reg), encoding="utf-8")
    return comptes

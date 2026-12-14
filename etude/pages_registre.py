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
import json

from . import couleurs as CL
from . import variations as V
from .pages import E, nb, page

NOMS_D = {"souple": "segments souples", "aya": "versets"}
AUTRE = {"souple": "aya", "aya": "souple"}

CSS_REG = """<style>
.e{border-bottom:1px solid var(--line);padding:3px 0}
.e summary{cursor:pointer;list-style-position:outside}
.e .ar{font-size:19px}
.e .np{font-size:12px;color:var(--s1);white-space:nowrap}
.e .ar,.e .refs,.e .np,.er a,.pm .ref{unicode-bidi:isolate}
.e0 .ar,.er .ar{color:var(--ink2)}.e0 .np{color:var(--grey)}
.er{font-size:13px}.er .ar{font-size:16px}.er a{font-size:12px}
.prs{margin:4px 0 10px;padding-right:18px;border-right:3px solid var(--soft)}
.pr{border:1px solid var(--line);border-radius:6px;padding:4px 10px;margin:6px 0}
.pr.a3{border-color:var(--s2)}
.pr .ar{font-size:19px;line-height:1.9}
.pm{font-size:12px;color:var(--ink2)}
.tag.a3{border-color:var(--s2);color:var(--s2)}
.pid{color:var(--grey)}
.outils{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0;font-size:13px}
.outils button,.outils input{font-size:13px}
.sour{display:flex;gap:14px;flex-wrap:wrap;font-size:14px;margin:6px 0 10px}
</style>"""

JS_REG = r"""<script>(function(){
var D=JSON.parse(document.getElementById('donnees').textContent),PRE=D.pre;
var K={b:'cb',s:'cs',w:'cw',r:'cr'};
var M={nu:"place non unique : ce mot revient dans l'un des deux textes ; sa place est celle que choisit le comparateur",
x:"ordre inverse : ce mot seul partagé et un autre sont dans l'ordre inverse d'un texte à l'autre (chacun n'apparaît qu'une fois dans chaque texte)"};
var RE=/^([bswr])(\d+)(?:=(\d))?(?::([^+]*))?((?:\+[a-z]+)*)$/;
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function texte(mots,codes){
 var w=mots.split(' '),c=codes.split(' '),o=[];
 for(var i=0;i<w.length;i++){
  var m=RE.exec(c[i]||'.');
  if(!m){o.push(esc(w[i]));continue}
  var mq=(m[5]||'').split('+'),cls=K[m[1]],ti=[];
  if(m[1]==='r'){var cd=+m[3],r=m[4];ti.push(cd===1||cd===2?(r?'même base, racine '+r:'même base'):(r?'même racine '+r:'même racine'))}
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
  "</div><div class='pm'>"+refs(ot[1])+" · <a href='"+lien(x[0])+"'>l'autre texte à sa place</a>"+
  (x[4]?" · <span class='tag a3'>"+esc(x[4])+"</span>":"")+" · <span class='pid' title='porte "+esc(x[3])+"'>"+esc(x[5])+"</span></div></div>";
}
function remplir(d){var b=d.querySelector('.prs');if(!b||b.getAttribute('data-ok'))return;b.setAttribute('data-ok','1');
 var k=b.getAttribute('data-k');b.innerHTML=(D.p[k]||[]).map(function(x){return paire(k,x)}).join('')}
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


def construire(occ: list[tuple[int, str]], r, rows: list[dict]) -> dict:
    """La première place de chaque texte, les paires de chaque texte (les deux sens), les occurrences par sourate."""
    premiere: dict[int, tuple[int, int]] = {}
    par_sourate: dict[int, list[tuple[int, str]]] = collections.defaultdict(list)
    for n, (k, ref) in enumerate(occ):
        s = int(ref.split(":")[0])
        premiere.setdefault(k, (s, n))
        par_sourate[s].append((k, ref))
    paires: dict[int, list] = collections.defaultdict(list)
    for x in rows:
        ca, cb = (z.strip() for z in x["couleurs"].split("|", 1))
        paires[x["a"]].append([x["b"], ca, cb, x["porte"], x["marque"], x["id"]])
        paires[x["b"]].append([x["a"], cb, ca, x["porte"], x["marque"], x["id"]])
    for k in paires:
        paires[k].sort(key=lambda p: premiere.get(p[0], (999, 10 ** 9))[1])
    return {"premiere": premiere, "par_sourate": par_sourate, "paires": paires}


def page_sourate(d: str, s: int, r, reg: dict, sourates: list[int]) -> tuple[str, dict]:
    T, premiere, paires = r.textes, reg["premiere"], reg["paires"]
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
            ancre = f"<span id='v{ref.split(':')[1]}'></span>"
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
                a3 = " · <span class='tag a3'>à vérifier (A3)</span>" if any(p[4] for p in ps) else ""
                lignes.append(f"{ancre}<details class='e' id='t{k}'><summary><span class='ar'>{texte}</span> "
                              f"<span class='refs'>{E(' '.join(T[k].refs))}</span> <span class='np'>"
                              f"{nb(len(ps))} paire{'s' if len(ps) > 1 else ''}{a3}</span></summary>"
                              f"<div class='prs' data-k='{k}'></div></details>")
            else:
                lignes.append(f"{ancre}<div class='e e0' id='t{k}'><span class='ar'>{texte}</span> "
                              f"<span class='refs'>{E(' '.join(T[k].refs))}</span> <span class='np'>aucune paire</span></div>")
        else:
            c["renvois"] += 1
            s0 = premiere[k][0]
            ou = "plus haut" if s0 == s else f"sourate {s0}"
            lignes.append(f"{ancre}<div class='e er'><span class='ar'>{texte}</span> "
                          f"<a href='{fichier(d, s0)}#t{k}'>même texte, déjà donné ({ou})</a></div>")
    i = sourates.index(s)
    prec = f"<a href='{fichier(d, sourates[i - 1])}'>← sourate {sourates[i - 1]}</a>" if i else ""
    suiv = f"<a href='{fichier(d, sourates[i + 1])}'>sourate {sourates[i + 1]} →</a>" if i + 1 < len(sourates) else ""
    donnees = {"pre": f"registre_{d}_", "t": {str(k): v for k, v in donnees_t.items()},
               "p": {str(k): v for k, v in donnees_p.items()}}
    js = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    corps = f"""{CSS_REG}
<h1>Les paires · sourate {s} <span class='small'>({NOMS_D[d]})</span></h1>
<div class='sour'>{prec}<a href='registre_{d}.html'>toutes les sourates</a>{suiv}
<a href='{fichier(AUTRE[d], s)}'>la même sourate en {NOMS_D[AUTRE[d]]}</a></div>
<p>{nb(c['segments'])} {'segments' if d == 'souple' else 'versets'} dans l'ordre du texte ; {nb(c['textes'])} textes à leur
première place, dont {nb(c['textes_avec_paires'])} avec des paires ({nb(c['paires'])} paires, lues sous ces textes ;
une paire se lit sous ses deux textes). Un clic sur un texte ouvre ses paires.</p>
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
    lignes = "".join(
        f"<tr><td class='n'><a href='{fichier(d, s)}'>{s}</a></td><td class='n'>{nb(x.get('segments', 0))}</td>"
        f"<td class='n'>{nb(x.get('textes', 0))}</td><td class='n'>{nb(x.get('textes_avec_paires', 0))}</td>"
        f"<td class='n'>{nb(x.get('paires', 0))}</td><td class='n'>{nb(x.get('a3', 0)) if x.get('a3') else ''}</td></tr>"
        for s, x in sorted(comptes.items()))
    a3 = [x for x in rows if x["marque"]]
    liste = "".join(
        f"<div class='pr a3'><div class='ar'>{CL.html(x['texte_a'].split(), CL.lire(x['couleurs'])[0])}</div>"
        f"<div class='ar'>{CL.html(x['texte_b'].split(), CL.lire(x['couleurs'])[1])}</div>"
        f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])} · <a href='{fichier(d, reg['premiere'][x['a']][0])}#t{x['a']}'>"
        f"à sa place</a> · <span class='pid'>{E(x['id'])}</span></div></div>" for x in a3)
    mot = "segment" if d == "souple" else "verset"
    corps = f"""{CSS_REG}
<h1>Les paires : le registre complet <span class='small'>({NOMS_D[d]})</span></h1>
<p>La description de chaque paire, sans classe ni seuil (M-93, M-95) : <b>toutes les paires de la porte</b>
({nb(len(rows))}), rangées par sourate, dans l'ordre du texte. Chaque {mot} du Coran est à sa place ; un texte est décrit
à sa première place (avec toutes ses références), avec toutes ses paires ; une paire se lit donc sous ses deux textes.
Les couleurs sont lues sur le seul alignement du comparateur (M-93 (2)).</p>
{CL.LEGENDE}
<p class='small'>Comment les paires sont trouvées (la porte), ce qu'est un texte, la forme des mots : <a href='materiau.html'>le
matériau</a>. Ce qui range ou classe les paires (la typologie, les vues, les familles) est dans l'analyse.</p>
<div class='outils'><label>aller au verset <input id='va' placeholder='2:255' size='8'></label><button id='vab'>aller</button>
<span class='small'>{nb(tot['segments'])} {mot}s · {nb(len(T))} textes · {nb(tot['textes_avec_paires'])} textes avec des
paires · {nb(len(rows))} paires · {nb(len(a3))} paires « à vérifier (A3) »</span></div>
<script>(function(){{function go(){{var v=(document.getElementById('va').value||'').trim().split(':');
if(v.length<2||!+v[0])return;location.href='registre_{d}_'+('00'+(+v[0])).slice(-3)+'.html#v'+(+v[1])}}
document.getElementById('vab').onclick=go;document.getElementById('va').onkeydown=function(e){{if(e.key==='Enter')go()}}}})();</script>
<h2>Les sourates</h2>
<div class='wrap'><table><tr><th>sourate</th><th>{mot}s</th><th>textes à leur première place</th><th>dont avec des paires</th>
<th>paires lues sous ces textes</th><th>dont « à vérifier (A3) »</th></tr>{lignes}</table></div>
<h2>Les paires « à vérifier (A3) » ({nb(len(a3))})</h2>
<p>La marque « à vérifier (A3) » (M-91, M-94 (1)) : les paires de la seule porte 3 que vous n'avez pas tranchées (M-50,
M-92 : 18 incertains sur 20). Elles sont décrites comme les autres, à leur place dans le registre ; elles ne construisent
pas les familles. Les voici réunies.</p>
{liste or "<p>Aucune.</p>"}"""
    return page(f"Les paires · registre ({NOMS_D[d]})", corps)


def ecrire(units, r, rows: list[dict], sorties) -> dict:
    """Les pages du registre d'un découpage ; retourne les comptes par sourate."""
    d = r.decoupage
    reg = construire(occurrences(units, r), r, rows)
    sourates = sorted(reg["par_sourate"])
    comptes = {}
    for s in sourates:
        h, comptes[s] = page_sourate(d, s, r, reg, sourates)
        (sorties / fichier(d, s)).write_text(h, encoding="utf-8")
    (sorties / f"registre_{d}.html").write_text(page_entree(d, r, rows, comptes, reg), encoding="utf-8")
    return comptes

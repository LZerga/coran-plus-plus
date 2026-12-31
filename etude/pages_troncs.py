"""Page « Troncs et branches » (M-143) : la partie commune à deux étages. Données : `troncs`."""

from __future__ import annotations

import re
import unicodedata

from . import troncs as TR
from .pages import E, nb, page
from .pages_ensembles import STYLE, _ar

REFS = 30                                               # références écrites par branche ; toutes sont dans la table
BRANCHES = 12
CSS = """<style>.br{display:flex;gap:14px;align-items:baseline;padding:4px 0;border-bottom:1px solid var(--line)}.br:last-child{border-bottom:0}
.br .ar{flex:0 0 34%;font-size:20px}.br .small{flex:1}.arbre{padding:3px 0}.arbre>summary{cursor:pointer}.arbre>div{margin:4px 0 12px 22px}
.tr{font-family:var(--ar);font-size:21px;unicode-bidi:isolate}</style>"""
SCRIPT = """<script>(function(){const q=document.getElementById('q'),m=document.getElementById('m'),s=document.getElementById('s'),n=document.getElementById('n'),
L=[...document.querySelectorAll('.arbre')];
const net=t=>t.normalize('NFKD').replace(/[\\u064B-\\u065F\\u0670\\u06D6-\\u06ED\\u0640\\[\\]]/g,'').replace(/[\\u0671\\u0622\\u0623\\u0625]/g,'\\u0627').trim();
function maj(){const w=net(q.value),k=+m.value;let c=0;for(const x of L){const v=(!w||x.dataset.q.includes(w))&&+x.dataset.n>=k&&(!s.checked||+x.dataset.b>1);x.style.display=v?'':'none';c+=v}n.textContent=c.toLocaleString('fr-FR')}
q.oninput=m.onchange=s.onchange=maj;maj()})()</script>"""


def lettres(t: str) -> str:
    """Les lettres seules, pour la recherche (comme dans la page)."""
    t = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640\[\]]", "", unicodedata.normalize("NFKD", t))
    return re.sub(r"[\u0671\u0622\u0623\u0625]", "\u0627", t).strip()


def _cle_ref(r: str) -> tuple:
    return tuple(map(int, r.split(":")))


def arbre(t: TR.Tronc, L: dict) -> str:
    br = t.branches
    lignes = []
    for e, v in br[:BRANCHES]:
        refs = sorted((L[x].refs[0] for x in v), key=_cle_ref)
        lignes.append(f"<div class='br'><div class='ar'>{E(e)}</div><div class='small'><b>{nb(len(v))}</b> · {' · '.join(refs[:REFS])}{' …' if len(refs) > REFS else ''}</div></div>")
    if len(br) > BRANCHES:
        lignes.append(f"<div class='small'>et {nb(len(br) - BRANCHES)} autres branches, dans la table</div>")
    q = lettres(" ".join([t.cle, *(e for e, _ in br)]))
    return (f"<details class='arbre' data-n='{len(t.textes)}' data-b='{len(br)}' data-q='{E(q)}'><summary><span class='tr'>{E(t.cle)}</span> "
            f"<span class='small'>— {nb(len(t.textes))} textes, {nb(len(br))} branche{'s' if len(br) > 1 else ''}</span></summary><div>{''.join(lignes)}</div></details>")


def _eloignes(L: dict) -> str:
    """Deux racines qui réunissent des mots éloignés ; les mots sont pris dans les textes, jamais écrits à la main."""
    out = []
    for racine, mots in (("أله", ("الله", "ءالهة")), ("سمو", ("السماء", "مسمى"))):
        f = [next((m.forme for t in L.values() for m in t.tous if m.racine == racine and lettres(m.forme) == lettres(x)), None) for x in mots]
        if all(f):
            out.append(f"{_ar(f'[{racine}]', 18)} réunit {_ar(f[0], 18)} et {_ar(f[1], 18)}")
    return f"<p><b>À garder en tête :</b> une racine réunit parfois des mots éloignés : {' ; '.join(out)}. Les branches les gardent séparés.</p>" if out else ""


def page_troncs(A: dict, L: dict, res: dict) -> str:
    s, a = res["souple"], res["aya"]
    v = sorted((t for t in A.values() if TR.montre(t)), key=lambda t: (-len(t.textes), t.cle))
    ex = A.get("[عذب] [ألم]")
    exemple = f"<div class='wrap'>{arbre(ex, L).replace('<details class=', '<details open class=ex data-x=', 1)}</div>" if ex else ""
    blocs = "".join(f"<h2 id='{i}'>{t}</h2><p>{p}</p>{''.join(arbre(x, L) for x in v if x.continu == c)}" for i, t, p, c in (
        ("suite", "1. Les troncs d'un seul tenant", "Les mots du tronc se suivent. Autour de lui : tous les textes qui le portent, même hors de ses paires.", True),
        ("morceaux", "2. Les troncs en plusieurs morceaux", "D'autres mots s'intercalent (…). Autour de lui : les textes de ses paires.", False)))
    lig = "".join(f"<tr><td>{n}</td>" + "".join(f"<td class='n'>{nb(x)}</td>" for x in (r["paires"], r["paires"] - r["avec_partie"], r["paires"] - r["avec_tronc"], r["troncs"], r["montres"])) + "</tr>"
                  for n, r in (("segments", s), ("versets", a)))
    corps = f"""{STYLE}{CSS}
<h1>Troncs et branches</h1>
<p>Ce que deux textes ont en commun, lu à <b>deux étages</b> (M-143). En haut, le <b>tronc</b> : chaque mot est écrit par sa racine. En dessous, les <b>branches</b> :
la même suite, telle qu'elle est écrite dans chaque texte. Deux mots écrits différemment restent donc deux branches.</p>
{exemple}
<div class='wrap'><table><tr><th></th><th class='n'>paires</th><th class='n'>sans partie commune, mots écrits pareil</th><th class='n'>sans tronc</th><th class='n'>troncs</th><th class='n'>montrés ici</th></tr>{lig}</table></div>
<p>Les paires encore sans tronc n'ont en commun que des <bdi>حروف</bdi>, des pronoms ou de petits mots : ce sont le plus souvent des <a href='moules_mixtes.html'>moules</a>.</p>
{_eloignes(L)}
<p class='small'>La page montre les segments : les troncs d'au moins deux mots, dont un à racine, et d'au moins trois textes (la <bdi>واو</bdi> seule ne fait pas le second mot). Tous sont dans
<code>tables/troncs_souple.csv</code> et <code>tables/troncs_aya.csv</code>. Un texte peut être autour de plusieurs troncs (M-139). Quand un tronc est contenu dans un autre, le lien
n'est pas encore dessiné : c'est un travail de l'analyse. Les <a href='parties_souple.html'>parties communes</a> aux mots écrits pareil gardent leur page. Une référence par texte.</p>
<div class='filters'><label>Mot ou racine <input id='q' placeholder='ex. عذب' size='18'></label>
<label>Au moins <select id='m'><option>3</option><option selected>5</option><option>10</option><option>20</option></select> textes</label>
<label><input type='checkbox' id='s'> plusieurs branches seulement</label><span class='small'><b id='n'></b> troncs affichés</span></div>
{blocs}{SCRIPT}"""
    return page("Troncs et branches", corps)

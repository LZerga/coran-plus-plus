"""M-151 : les cas limites des متشابهات. Deux textes y ont les mêmes racines, mais leurs phrases sont différentes : on ne passe pas de l'un à l'autre par
quelques changements. C'est la limite du تشابه des structures, non celle des racines (l'auteur). Ni au registre ni dans « Formules ».

Les cas viennent de `jugements_derniers.json` (`va` = « limite ») ; rien n'est calculé pour décider. La page dit de chaque cas ce qui se voit : les racines
communes et leur ordre. En bas, les questions plus faibles de la dernière recherche, non lues une à une ; l'auteur peut encore
répondre. La page est écrite par `dernieres`."""

from __future__ import annotations

import collections

from . import manquantes as MQ
from . import pages_dehors as PD
from . import portes as PO
from .pages import E, nb, page
from .pages_ensembles import STYLE, _ar
from .pages_moules import CSS, SCRIPT_JUGER

REPONSES = "validation_m151"
EXEMPLES = (("registre", "La même phrase, dite autrement", "au <a href='registre_souple.html'>registre</a>", "15:31 / 15:32"),
            ("formule", "Deux mots qui se suivent, et le reste diffère", "dans « <a href='formules_souple.html#fixes2'>Formules</a> »", "15:61 / 54:34"),
            ("limite", "Les mêmes racines, deux phrases différentes", "ici : un cas limite", "4:92 / 17:31"))
CSS_L = """<style>.lg{padding:2px 0}.lg .ar{font-size:20px;line-height:1.8}.juge{padding:12px 0}.cas{border-bottom:1px solid var(--line);padding:14px 0}.cas h3{margin:0 0 4px}
.cas .small{margin:2px 0}.trois{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}@media (max-width:900px){.trois{grid-template-columns:1fr}}</style>"""


def lien(L: list, a: int, b: int, racines, places) -> MQ.Manque:
    """Le couple et ses racines communes, une place de chacune dans chaque texte."""
    com = sorted(racines(L[a]) & racines(L[b]), key=str)
    pl = sorted(places(L[a], L[b], r) for r in com)
    return MQ.Manque(a, b, "racines", tuple(com), tuple(i for i, _ in pl), tuple(j for _, j in pl))


def voisins(x, y) -> list[tuple[str, str]]:
    """Les deux mots pleins qui se suivent dans les deux textes, de même base et dans le même ordre (la واو ne compte pas) : avec eux, la paire va à « Formules »."""
    d = [{(t.base[i], t.base[i + 1]): f"{t.mots[i].forme} {t.mots[i + 1].forme}" for i in range(len(t.mots) - 1) if t.plein[i] and t.plein[i + 1]} for t in (x, y)]
    return [(d[0][c], d[1][c]) for c in d[0] if c in d[1]]


def ce_qui_se_voit(ms: list[MQ.Manque]) -> str:
    m, = ms[:1]
    ordre = "" if len(ms) > 1 else ", dans le même ordre" if list(m.pb) == sorted(m.pb) else ", dans un autre ordre"
    return f"{len(m.cle)} racines communes{ordre}"


def cas(o: dict, racines, places) -> list[dict]:
    """[une question par ligne : ses racines, sa réponse brute, ses couples retrouvés dans les textes d'aujourd'hui]."""
    idx = {d: {t.cle: k for k, t in enumerate(x["L"])} for d, x in o.items()}
    g = collections.OrderedDict()
    for p in PO.derniers():
        g.setdefault((p["decoupage"], p["question"]), []).append(p)
    out = []
    for (d, q), ps in g.items():
        for va in ("registre", "formule", "limite"):
            v = [p for p in ps if p["va"] == va]
            if v and q.startswith(d):
                out.append({"d": d, "va": va, "reponse": v[0]["reponse"], "refs": [p["refs"] for p in v], "partage": len(v) < len(ps),
                            "ms": [lien(o[d]["L"], idx[d][p["a"]], idx[d][p["b"]], racines, places) for p in v]})
    return out


def _cas_html(x: dict, L: list) -> str:
    m = x["ms"][0]
    lu = {"oui": "votre première réponse : oui", "incertain": "votre première réponse : incertain", "": "sans réponse de vous"}[x["reponse"]]
    return (f"<div class='cas'><h3>{_ar(' · '.join(str(c[-1]) for c in m.cle), 21)}</h3>{''.join(MQ._lignes(L, x['ms']))}"
            f"<div class='small'>{ce_qui_se_voit(x['ms'])} · {'versets entiers · ' if x['d'] == 'aya' else ''}{'les autres textes de cette question sont au registre · ' if x['partage'] else ''}{lu}</div></div>")


def page_limites(o: dict, racines, places, blocs) -> str:
    tous = cas(o, racines, places)
    lim = sorted((x for x in tous if x["va"] == "limite"), key=lambda x: -len(x["ms"][0].cle))
    ex = []
    for va, t, ou, refs in EXEMPLES:
        x = next(x for x in tous if x["va"] == va and refs in x["refs"])
        ex.append(f"<div><h3>{t}</h3>{''.join(MQ._lignes(o[x['d']]['L'], x['ms'][:1]))}<p class='small'>{ou}</p></div>")
    fortes = "".join(blocs(o[d]["L"], o[d]["q"][0], d + "f") for d in o)
    faibles = "".join(blocs(o[d]["L"], o[d]["q"][1], d + "x") for d in o)
    nq, np_ = (sum(f(o[d]["q"][1]) for d in o) for f in (len, lambda q: sum(len(v) for _, v in q)))
    corps = f"""{STYLE}{CSS}{CSS_L}
<h1>Les cas limites des <bdi>متشابهات</bdi></h1>
<p>Jusqu'où va le <bdi>تشابه</bdi> ? Les textes de cette page ont <b>les mêmes racines</b>, de deux à six, mais <b>leurs phrases sont différentes</b> : on ne passe pas de l'une à l'autre
par quelques changements. Ils marquent la limite du <bdi>تشابه</bdi> <b>des structures</b>, et non celle des racines : leurs racines, elles, sont bien communes.</p>
<p>Ils ne sont ni au registre ni dans « Formules ». Ils restent ici pour que le lecteur voie où l'étude s'arrête, et pour servir peut-être à l'étude des racines (M-151).</p>
<h2>Trois sortes de liens</h2>
<div class='trois'>{''.join(ex)}</div>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span>.</p>
<h2>Les cas limites ({nb(len(lim))})</h2>
<p>Ceux qui ont le plus de racines communes viennent d'abord. La frontière a été tracée en lisant, non par un calcul : d'autres lecteurs pourraient la placer un peu autrement.</p>
{''.join(_cas_html(x, o[x['d']]['L']) for x in lim)}
<h2>Au-delà</h2>
<p>La recherche donnait encore {nb(nq)} questions ({nb(np_)} paires) où les racines communes sont presque toutes très répandues (<bdi>أله</bdi>, <bdi>علم</bdi>, <bdi>قول</bdi>…). Nous nous sommes arrêtés là : elles n'ont pas été lues une à une,
et rien n'en est entré. Si l'une d'elles vous arrête, répondez « oui » : elle sera reprise.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
{fortes}<details><summary>Les {nb(nq)} questions</summary>{faibles}</details>
{SCRIPT_JUGER % (REPONSES, "questions jugées")}
<p class='small'>Tables : <code>jugements_derniers.json</code>, <code>tables/dernieres_souple.csv</code>, <code>tables/dernieres_aya.csv</code>.</p>"""
    return page("Les cas limites", corps)

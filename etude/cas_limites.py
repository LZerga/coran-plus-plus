"""M-151 : les cas limites des متشابهات. Deux textes y ont les mêmes racines, mais leurs phrases sont différentes : on ne passe pas de l'un à l'autre par
quelques changements. C'est la limite du تشابه des structures, non celle des racines (l'auteur). Ni au registre ni dans « Formules ».

Les cas viennent de `jugements_derniers.json` (lus avec l'auteur, M-151) et de `jugements_restes.json` (M-152 : les questions qu'il n'a pas lues). `va` = « limite » ;
rien n'est calculé pour décider. Les seconds sont rangés sous leur racine commune la moins répandue. Ceux qui portent `proche` ressemblent le plus à de vraies
paires : la page demande l'avis de l'auteur. La page est écrite par `dernieres`."""

from __future__ import annotations

import collections

from . import manquantes as MQ
from . import pages_dehors as PD
from . import portes as PO
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar
from .pages_moules import CSS, SCRIPT_JUGER

REPONSES = "validation_m152"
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


def questions(o: dict, racines, places, proche: bool) -> dict[str, list]:
    """M-152 : {découpage : [(question, ses couples)]} des cas limites rangés par la règle."""
    out = {}
    for d, x in o.items():
        idx = {t.cle: k for k, t in enumerate(x["L"])}
        g = collections.defaultdict(list)
        for p in PO.restes(d):
            if p["va"] == "limite" and bool(p.get("proche")) == proche:
                g[p["question"]].append(lien(x["L"], idx[p["a"]], idx[p["b"]], racines, places))
        out[d] = list(g.items())
    return out


def _question(d: str, k: str, v: list, L: list, n: int) -> str:
    """Une question. En segments, la ligne des réponses vient avec ; `k` est la clé gardée dans le fichier."""
    m = v[0]
    t = " … ".join(L[m.a].mots[i].forme for i in m.pa)
    f = sorted({x for z in v for x, _ in voisins(L[z.a], L[z.b])}) if d == "aya" else []
    lg = MQ._lignes(L, v)
    return PD._question(k, t, f"{nb(len(lg))} {'versets' if d == 'aya' else 'segments'}{' ; deux mots se suivent : ' + _ar(', '.join(f), 17) if f else ''}", lg, f"{d}{n}")


def par_racine(o: dict, qs: dict[str, list]) -> str:
    """Une fiche par racine : chaque question va sous celle de ses racines communes que le moins de segments ont."""
    n = collections.Counter(r for t in o["souple"]["L"] for r in {r for r, p in zip(t.rac, t.plein) if p})
    g = collections.defaultdict(list)
    for d, v in qs.items():
        for k, ms in v:
            g[min(ms[0].cle, key=lambda r: (n[r], str(r)))].append((d, k, ms))
    out, i = [], 0
    for r, v in sorted(g.items(), key=lambda z: (-len(z[1]), str(z[0]))):
        corps = []
        for d, k, ms in v:
            corps.append(_question(d, k, ms, o[d]["L"], i))
            i += 1
        nom = str(r[-1])
        toutes = " ".join(str(c[-1]) for _, _, ms in v for c in ms[0].cle)
        p = sum(len(ms) for _, _, ms in v)
        out.append(f"<details class='fiche' data-t='{E(nom + ' ' + toutes)}'><summary>{_ar(nom, 21)} <span class='small'>— {nb(p)} paire{'s' if p > 1 else ''}</span></summary><div class='corps'>{''.join(corps)}</div></details>")
    return "".join(out)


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
    nouvelles = "".join(blocs(o[d]["L"], o[d]["q"][k], f"{d}{'fx'[k]}") for d in o for k in (0, 1))
    proches, autres = (questions(o, racines, places, x) for x in (True, False))
    combien = lambda qs: sum(len(ms) for v in qs.values() for _, ms in v)  # noqa: E731
    nf = sum(p["va"] == "formule" for p in PO.restes())
    pr = "".join(_question(d, k, ms, o[d]["L"], f"p{i}") for d, v in proches.items() for i, (k, ms) in enumerate(v))
    nq = sum(len(v) for v in proches.values())
    corps = f"""{STYLE}{CSS}{CSS_L}
<h1>Les cas limites des <bdi>متشابهات</bdi></h1>
<p>Jusqu'où va le <bdi>تشابه</bdi> ? Les textes de cette page ont <b>les mêmes racines</b>, de deux à six, mais <b>leurs phrases sont différentes</b> : on ne passe pas de l'une à l'autre
par quelques changements. Ils marquent la limite du <bdi>تشابه</bdi> <b>des structures</b>, et non celle des racines : leurs racines, elles, sont bien communes.</p>
<p>Ils ne sont ni au registre ni dans « Formules ». Ils restent ici pour que le lecteur voie où l'étude s'arrête, et pour servir peut-être à l'étude des racines (M-151).</p>
<h2>Trois sortes de liens</h2>
<div class='trois'>{''.join(ex)}</div>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span>.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
<h2 id='proches'>1. À la frontière : votre avis ({nb(nq)} questions, {nb(combien(proches))} paires)</h2>
<p>En lisant les questions que vous n'aviez pas vues, j'ai mis celles-ci à part : elles ressemblent le plus à de vraies paires. Ce sont des cas limites tant que vous ne dites pas « oui ».</p>
{pr}
<h2 id='lus'>2. Les cas lus avec vous ({nb(len(lim))})</h2>
<p>Ceux qui ont le plus de racines communes viennent d'abord. La frontière a été tracée en lisant, non par un calcul : d'autres lecteurs pourraient la placer un peu autrement.</p>
{''.join(_cas_html(x, o[x['d']]['L']) for x in lim)}
<h2 id='racines'>3. Les autres, racine par racine ({nb(combien(autres))} paires)</h2>
<p>Leurs racines communes sont presque toutes très répandues (<bdi>أله</bdi>, <bdi>علم</bdi>, <bdi>قول</bdi>…). Chaque cas est rangé sous sa racine commune la moins répandue. Quand deux mots pleins se suivaient dans les deux segments, c'est une formule commune :
ces {nb(nf)} paires sont dans « <a href='formules_souple.html#fixes2'>Formules</a> » (M-152). Si un cas vous arrête, répondez « oui » : il sera repris.</p>
<p><input id='q' placeholder='chercher une racine' dir='rtl'> <span id='nq' class='small'></span></p>
{par_racine(o, autres)}
{f"<h2>4. Nouvelles questions</h2>{nouvelles}" if nouvelles else ""}
{CHERCHER}
{SCRIPT_JUGER % (REPONSES, "réponses ; seule la partie 1 attend votre avis")}
<p class='small'>Tables : <code>jugements_derniers.json</code>, <code>jugements_restes.json</code>, <code>tables/dernieres_souple.csv</code>, <code>tables/dernieres_aya.csv</code>.</p>"""
    return page("Les cas limites", corps)

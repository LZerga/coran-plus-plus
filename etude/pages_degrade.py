"""Page « Le dégradé des vues » (JOURNAL M-62) : la carte continue des paires, les frontières des vues, vos jugements
placés dessus, deux traversées en exemples."""

from __future__ import annotations

import math
import random

from . import degrade as DG
from . import tableau as TB
from .pages import E, page
from .typologie_exemples import colorer

COUL_VUES = {TB.VUES[0]: "var(--v1)", TB.VUES[1]: "var(--v2)", TB.VUES[2]: "var(--v3)", TB.VUES[3]: "var(--v4)"}
COURTS_VUES = {TB.VUES[0]: "1 · variation", TB.VUES[1]: "2 · partie partagée", TB.VUES[2]: "3 · morceaux",
               TB.VUES[3]: "4 · à vérifier"}
COUL_VAL = {"M-31": "var(--s1)", "M-47": "var(--s2)", "M-48 bis": "var(--s3)", "M-50": "var(--v4)"}
COUL_COURBES = ("var(--ink)", "var(--v2)", "var(--v3)")
N_MIN = 5                     # en dessous de 5 réponses tranchées, le point est creux et la courbe ne le relie pas
STYLE = """<style>
:root{--v1:#2a78d6;--v2:#1baf7a;--v3:#eb6834;--v4:#8a5cd0}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--v1:#3987e5;--v2:#199e70;--v3:#d95926;--v4:#9d74e0}}
.panneaux{display:flex;flex-wrap:wrap;gap:12px}.panneaux svg text{font-size:10px;fill:var(--ink2)}
.panneaux svg .t{font-size:12px;fill:var(--ink)}.panneaux svg .n{font-size:9px;fill:var(--ink)}
.leg span.c{display:inline-block;width:11px;height:11px;border-radius:2px;margin:0 4px 0 12px;vertical-align:-1px}
.ex{border-left:3px solid var(--line);padding:2px 10px;margin:8px 0}.ex .t{font-size:17px}
.trav td{vertical-align:top}.trav .ar{font-size:16px}
</style>"""
W_CASE, H_CASE, GAUCHE, HAUT = 32, 28, 52, 34


def _dominante(v: dict) -> tuple[str | None, str | None, float]:
    """La vue qui domine une case (hors échelle), la deuxième si elle fait au moins 10 %, sa part."""
    tot = sum(v.values())
    if not tot:
        return None, None, 0.0
    s = sorted(v.items(), key=lambda z: -z[1])
    deux = s[1] if len(s) > 1 and s[1][1] / tot >= 0.1 else None
    return s[0][0], deux[0] if deux else None, (deux[1] / tot if deux else 0.0)


def carte(o: dict) -> str:
    cases = {(c["panneau"], c["longueur"], c["tranche"]): c for c in o["carte"]}
    nmax = max(c["paires"] for c in o["carte"])
    out = []
    for p, nom in enumerate(DG.PANNEAUX):
        W = GAUCHE + 10 * W_CASE + 4
        H = HAUT + len(DG.LONGUEURS) * H_CASE + 36
        tot = sum(c["paires"] for k, c in cases.items() if k[0] == p)
        s = [f"<svg width='{W}' height='{H}' viewBox='0 0 {W} {H}' role='img' aria-label='{E(nom)}'>",
             f"<text class='t' x='0' y='13'>{E(nom)} · {tot:,} paires</text>"]
        dom = {}
        for l in range(len(DG.LONGUEURS)):
            y = HAUT + (len(DG.LONGUEURS) - 1 - l) * H_CASE
            s.append(f"<text x='{GAUCHE - 6}' y='{y + H_CASE / 2 + 3:.0f}' text-anchor='end'>{E(DG.LONGUEURS[l])}</text>")
            for t in range(10):
                x = GAUCHE + t * W_CASE
                c = cases.get((p, l, t))
                if not c:
                    s.append(f"<rect x='{x + .5}' y='{y + .5}' width='{W_CASE - 1}' height='{H_CASE - 1}' "
                             f"style='fill:var(--soft)'/>")
                    continue
                d, d2, part2 = _dominante(c["vues_hors_echelle"])
                dom[(l, t)] = d
                op = 0.14 + 0.86 * math.log1p(c["paires"]) / math.log1p(nmax)
                fond = COUL_VUES[d] if d else "var(--grey)"          # une case faite seulement de paires de l'échelle
                vues = " ; ".join(f"{COURTS_VUES[k]} : {v}" for k, v in sorted(c["vues"].items()))
                titre = (f"{nom} · plus long bloc {DG.LONGUEURS[l]} · {DG.TRANCHES[t]} : {c['paires']} paires ({vues})"
                         + (f" ; dont {c['echelle']} de l'échelle (vue 1)" if c["echelle"] else ""))
                s.append(f"<g><title>{E(titre)}</title><rect x='{x + .5}' y='{y + .5}' width='{W_CASE - 1}' "
                         f"height='{H_CASE - 1}' style='fill:{fond};fill-opacity:{op:.2f}'/>")
                if d2:
                    k = 6 + 10 * part2
                    s.append(f"<path d='M{x + W_CASE - .5 - k:.1f},{y + .5} L{x + W_CASE - .5},{y + .5} "
                             f"L{x + W_CASE - .5},{y + .5 + k:.1f} Z' style='fill:{COUL_VUES[d2]}'/>")
                s.append(f"<text class='n' x='{x + W_CASE / 2}' y='{y + H_CASE / 2 + 3:.0f}' text-anchor='middle'>"
                         f"{c['paires']}</text></g>")
        # frontières : entre deux cases voisines dont la vue dominante diffère
        for (l, t), d in dom.items():
            x = GAUCHE + t * W_CASE
            y = HAUT + (len(DG.LONGUEURS) - 1 - l) * H_CASE
            if d and dom.get((l, t + 1)) and dom[(l, t + 1)] != d:
                s.append(f"<line x1='{x + W_CASE}' x2='{x + W_CASE}' y1='{y}' y2='{y + H_CASE}' "
                         f"style='stroke:var(--ink);stroke-width:2.2'/>")
            if d and dom.get((l + 1, t)) and dom[(l + 1, t)] != d:
                s.append(f"<line x1='{x}' x2='{x + W_CASE}' y1='{y}' y2='{y}' style='stroke:var(--ink);stroke-width:2.2'/>")
        base = HAUT + len(DG.LONGUEURS) * H_CASE
        for t in range(0, 10, 1):
            s.append(f"<text x='{GAUCHE + t * W_CASE + W_CASE / 2}' y='{base + 12}' text-anchor='middle'>{10 * t}</text>")
        s.append(f"<text x='{GAUCHE + 5 * W_CASE}' y='{base + 28}' text-anchor='middle'>part des mots identiques (%, "
                 f"début de la tranche)</text>")
        s.append(f"<text x='4' y='{HAUT - 6}'>bloc</text>")
        s.append("</svg>")
        out.append("".join(s))
    leg = "".join(f"<span class='c' style='background:{COUL_VUES[v]}'></span>{E(COURTS_VUES[v])}" for v in TB.VUES)
    return (f"<div class='wrap'><div class='panneaux'>{''.join(out)}</div></div>"
            f"<div class='small leg'>Couleur : la vue proposée qui domine la case ; plus la teinte est forte, plus il y a "
            f"de paires (échelle logarithmique) ; un coin d'une autre couleur : une deuxième vue fait au moins 10 % de la "
            f"case ; trait noir : frontière entre deux vues ; gris : une case faite seulement de paires de l'échelle (vue 1). "
            f"Axe vertical : longueur du plus long bloc commun, en mots.{leg}</div>")


def empilees(o: dict) -> str:
    """Les paires par pas de 5 % de mots identiques, empilées par vue."""
    ks = list(o["pas_5"])
    W, H, top, bottom, left = 1000, 240, 40, 40, 46
    tot = [sum(o["pas_5"][k].values()) for k in ks]
    vmax = max(tot) or 1
    bw = (W - left) / len(ks)
    s = [f"<svg class='chart' width='{W}' height='{H}' viewBox='0 0 {W} {H}' role='img' "
         f"aria-label='paires par pas de 5 %'><text class='t' x='0' y='14'>Les paires par pas de 5 % de mots identiques, "
         f"par vue proposée</text>"]
    base = H - bottom
    for g in range(0, vmax + 1, 2000):
        y = base - (base - top) * g / vmax
        s.append(f"<line x1='{left}' x2='{W}' y1='{y:.1f}' y2='{y:.1f}' style='stroke:var(--line)'/>"
                 f"<text x='{left - 4}' y='{y + 3:.1f}' text-anchor='end'>{g:,}</text>")
    for i, k in enumerate(ks):
        y = base
        x = left + i * bw
        for v in TB.VUES:
            n = o["pas_5"][k].get(v, 0)
            h = (base - top) * n / vmax
            if n:
                s.append(f"<rect x='{x + 2:.1f}' y='{y - h:.1f}' width='{bw - 4:.1f}' height='{h:.1f}' "
                         f"style='fill:{COUL_VUES[v]}'><title>{E(k)} · {E(COURTS_VUES[v])} : {n:,}</title></rect>")
            y -= h
        s.append(f"<text x='{x + bw / 2:.1f}' y='{y - 4:.1f}' text-anchor='middle'>{tot[i]:,}</text>")
        s.append(f"<text x='{x + bw / 2:.1f}' y='{base + 13}' text-anchor='middle'>{k.split('–')[0]}</text>")
    xm = left + 10 * bw
    s.append(f"<line x1='{xm:.1f}' x2='{xm:.1f}' y1='{top - 18}' y2='{base}' style='stroke:var(--ink);stroke-dasharray:4 3'/>"
             f"<text x='{xm - 4:.1f}' y='{top - 8}' text-anchor='end'>la moitié</text>")
    s.append(f"<text x='{left + (W - left) / 2:.0f}' y='{base + 30}' text-anchor='middle'>part des mots identiques "
             f"(%, début du pas)</text></svg>")
    leg = "".join(f"<span class='c' style='background:{COUL_VUES[v]}'></span>{E(COURTS_VUES[v])}" for v in TB.VUES)
    return f"<div class='wrap'>{''.join(s)}</div><div class='small leg'>{leg}</div>"


def nuage(o: dict) -> str:
    """Vos jugements, un point par paire : même plan que la carte (part exacte, plus long bloc)."""
    rng = random.Random(DG.GRAINE)
    pts = o["jugements"]["points"]
    out = []
    for p, nom in enumerate(DG.PANNEAUX):
        W, H, top, left, bottom = 360, 300, 24, 52, 40
        larg, haut = W - left - 8, H - top - bottom
        X = lambda q: left + larg * q  # noqa: E731
        nl = len(DG.LONGUEURS)
        Y = lambda c: top + haut - haut * (c + 0.5) / nl  # noqa: E731   (c : classe du plus long bloc, comme la carte)
        sel = [x for x in pts if x["blocs"] and DG.panneau(x["blocs"]) == p]
        s = [f"<svg width='{W}' height='{H}' viewBox='0 0 {W} {H}' role='img' aria-label='{E(nom)}'>",
             f"<text class='t' x='0' y='13'>{E(nom)} · {len(sel)} jugements</text>",
             f"<rect x='{left}' y='{top}' width='{larg}' height='{haut}' style='fill:none;stroke:var(--line)'/>"]
        # zones des vues
        s.append(f"<rect x='{X(.5):.1f}' y='{top}' width='{X(1) - X(.5):.1f}' height='{haut}' "
                 f"style='fill:var(--v1);fill-opacity:.08'/>")
        if p == 0:
            s.append(f"<rect x='{left}' y='{top}' width='{X(.5) - left:.1f}' height='{haut}' "
                     f"style='fill:var(--v2);fill-opacity:.08'/>")
        else:
            s.append(f"<rect x='{left}' y='{top}' width='{X(.5) - left:.1f}' height='{Y(1.5) - top:.1f}' "
                     f"style='fill:var(--v2);fill-opacity:.08'/>"
                     f"<rect x='{left}' y='{Y(1.5):.1f}' width='{X(.5) - left:.1f}' height='{top + haut - Y(1.5):.1f}' "
                     f"style='fill:var(--v3);fill-opacity:.10'/>"
                     f"<line x1='{left}' x2='{X(.5):.1f}' y1='{Y(1.5):.1f}' y2='{Y(1.5):.1f}' "
                     f"style='stroke:var(--ink);stroke-width:1.5'/>")
        s.append(f"<line x1='{X(.5):.1f}' x2='{X(.5):.1f}' y1='{top}' y2='{top + haut}' style='stroke:var(--ink);"
                 f"stroke-width:1.5'/>")
        for c, nom_l in enumerate(DG.LONGUEURS):
            s.append(f"<text x='{left - 4}' y='{Y(c) + 3:.1f}' text-anchor='end'>{E(nom_l)}</text>")
        for q in (0, .25, .5, .75, 1):
            s.append(f"<text x='{X(q):.1f}' y='{top + haut + 13}' text-anchor='middle'>{100 * q:.0f}</text>")
        s.append(f"<text x='{left + larg / 2:.0f}' y='{top + haut + 28}' text-anchor='middle'>part des mots identiques "
                 f"(%)</text>")
        for x in sel:
            cx = X(x["q"]) + rng.uniform(-3, 3)
            cy = Y(DG.classe_longueur(x["plus_long"])) + rng.uniform(-9, 9)
            col = COUL_VAL[x["validation"]]
            t = (f"{x['validation']} : {x['reponse'] or 'sans réponse'} · {100 * x['q']:.0f} % · plus long bloc "
                 f"{x['plus_long']} · {COURTS_VUES[x['vue']]}")
            if x["reponse"] == "oui":
                m = f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='3.4' style='fill:{col}'/>"
            elif x["reponse"] == "non":
                m = (f"<path d='M{cx - 3.5:.1f},{cy - 3.5:.1f} L{cx + 3.5:.1f},{cy + 3.5:.1f} M{cx - 3.5:.1f},"
                     f"{cy + 3.5:.1f} L{cx + 3.5:.1f},{cy - 3.5:.1f}' style='stroke:{col};stroke-width:2'/>")
            else:
                m = (f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='3.4' style='fill:var(--bg);stroke:{col};"
                     f"stroke-width:1.6'/>")
            s.append(f"<g><title>{E(t)}</title>{m}</g>")
        s.append("</svg>")
        out.append("".join(s))
    leg = ("".join(f"<span class='c' style='background:{c}'></span>{E(v)}" for v, c in COUL_VAL.items())
           + " · ● oui · ○ incertain · ✕ non")
    return (f"<div class='wrap'><div class='panneaux'>{''.join(out)}</div></div>"
            f"<div class='small leg'>Fond : bleu, vue 1 (au moins la moitié) ; vert, vue 2 ; orange, vue 3 (la zone « à "
            f"vérifier » est dans le panneau « 1 bloc », plus long bloc 2, à droite de la moitié). Les points sont "
            f"légèrement écartés pour ne pas se cacher. Couleur : la validation.{leg}</div>")


def courbes(o: dict, cle: str = "courbes") -> str:
    """La part de oui par tranche de mots identiques, trois courbes, avec la marge de Wilson."""
    W, H, top, bottom, left = 620, 260, 26, 44, 40
    larg, haut = W - left - 20, H - top - bottom
    n = len(DG.BANDES_JUG)
    X = lambda i: left + larg * (i + .5) / n  # noqa: E731
    Y = lambda v: top + haut * (1 - v)  # noqa: E731
    s = [f"<svg class='chart' width='{W}' height='{H}' viewBox='0 0 {W} {H}' role='img' aria-label='part de oui'>",
         "<text class='t' x='0' y='14'>Part de vos « oui » parmi les réponses tranchées, par tranche de mots identiques"
         "</text>"]
    for v in (0, .25, .5, .75, 1):
        s.append(f"<line x1='{left}' x2='{left + larg}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' style='stroke:var(--line)'/>"
                 f"<text x='{left - 4}' y='{Y(v) + 3:.1f}' text-anchor='end'>{100 * v:.0f} %</text>")
    s.append(f"<line x1='{(X(2) + X(3)) / 2:.1f}' x2='{(X(2) + X(3)) / 2:.1f}' y1='{top}' y2='{top + haut}' "
             f"style='stroke:var(--ink);stroke-dasharray:4 3'/>")
    for i, b in enumerate(DG.BANDES_JUG):
        s.append(f"<text x='{X(i):.1f}' y='{top + haut + 14}' text-anchor='middle'>{E(b)}</text>")
    for c, (nom, vals) in enumerate(o["jugements"][cle].items()):
        col = COUL_COURBES[c]
        dx = (c - 1) * 6
        pts = []
        for i, t in enumerate(vals):
            if t["part_oui"] is None:
                continue
            x, y = X(i) + dx, Y(t["part_oui"])
            lo, hi = t["wilson"]
            s.append(f"<line x1='{x:.1f}' x2='{x:.1f}' y1='{Y(lo):.1f}' y2='{Y(hi):.1f}' style='stroke:{col};"
                     f"stroke-opacity:.35;stroke-width:3'/>")
            k = t["oui"] + t["non"]
            rempli = f"fill:{col}" if k >= N_MIN else f"fill:var(--bg);stroke:{col};stroke-width:1.5"
            s.append(f"<g><title>{E(nom)} · {E(DG.BANDES_JUG[i])} : {t['oui']} oui, {t['non']} non, {t['incertain']} "
                     f"incertains</title><circle cx='{x:.1f}' cy='{y:.1f}' r='4' style='{rempli}'/></g>")
            pts.append((x, y, k))
        relies = [(x, y) for x, y, k in pts if k >= N_MIN]
        if len(relies) > 1:
            s.append(f"<polyline points='{' '.join(f'{x:.1f},{y:.1f}' for x, y in relies)}' "
                     f"style='fill:none;stroke:{col};stroke-width:2'/>")
        for x, y, k in pts:
            s.append(f"<text x='{x + 6:.1f}' y='{y - 5:.1f}' style='fill:{col}'>{k}</text>")
    s.append("</svg>")
    leg = "".join(f"<span class='c' style='background:{COUL_COURBES[c]}'></span>{E(nom)}"
                  for c, nom in enumerate(o["jugements"][cle]))
    return (f"<div class='wrap'>{''.join(s)}</div><div class='small leg'>Le petit nombre à côté de chaque point : les "
            f"réponses tranchées (oui + non) ; point creux, non relié : moins de {N_MIN} réponses tranchées ; trait pâle : marge "
            f"de Wilson ; pointillé : la moitié.{leg}</div>")


def _pc(t: dict) -> str:
    if not t["paires"]:
        return "<td class='small'>—</td>"
    p = "—" if t["part_oui"] is None else f"{100 * t['part_oui']:.0f} %"
    return (f"<td class='n'>{p}<div class='small'>{t['oui']} oui · {t['non']} non · {t['incertain']} inc.</div></td>")


def evolution(o: dict) -> str:
    vv, tot = o["jugements"]["validation_vue"], o["jugements"]["validation"]
    tete = "".join(f"<th>{E(COURTS_VUES[v])}</th>" for v in TB.VUES)
    rows = ""
    for v in DG.VALIDATIONS:
        t = tot[v]
        rep = t["oui"] + t["non"] + t["incertain"]
        inc = f"{100 * t['incertain'] / rep:.0f} %" if rep else "—"
        rows += f"<tr><th>{E(v)}</th>{''.join(_pc(vv[v][w]) for w in TB.VUES)}{_pc(t)}<td class='n'>{inc}</td></tr>"
    return (f"<div class='wrap'><table><tr><th>validation</th>{tete}<th>toutes</th><th>part d'incertains</th></tr>"
            f"{rows}</table></div>")


def _paire(x: dict | None) -> str:
    if not x:
        return "<span class='small'>aucune paire</span>"
    ta, tb = colorer(x)
    return (f"<div class='ar'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div><div class='ar'>{tb}</div>"
            f"<div class='refs'>{E(x['refs_b'])}</div><div class='small'>{100 * float(x['quantite']):.0f} % · "
            f"{x['blocs']} blocs, plus long {x['plus_long']} · {E(COURTS_VUES[x['vue']])}</div>")


def traversees(o: dict) -> str:
    h = "".join(f"<tr><td class='small'>{E(z['tranche'])}<br>{z['paires']:,} paires</td><td>{_paire(z['exemple'])}</td></tr>"
                for z in o["traversee_horizontale"])
    v = "".join(f"<tr><td class='small'>plus long bloc : {E(z['longueur'])}<br>{z['paires']:,} paires</td>"
                f"<td>{_paire(z['exemple'])}</td></tr>" for z in o["traversee_verticale"])
    return f"""
<h3>(a) De gauche à droite : plusieurs blocs, le plus long de 2 mots, une paire par tranche</h3>
<div class='wrap'><table class='trav'>{h}</table></div>
<h3>(b) De bas en haut : plusieurs blocs, 40–49 % de mots identiques, une paire par longueur du plus long bloc</h3>
<div class='wrap'><table class='trav'>{v}</table></div>"""


def page_degrade(o: dict) -> str:
    j = o["jugements"]
    cb = j["courbes"]
    eparses = cb[DG.COURBES[2]]
    un = cb[DG.COURBES[0]]

    def pc(t):
        return "—" if t["part_oui"] is None else f"{100 * t['part_oui']:.0f} %"

    fo = cb[DG.COURBES[1]]
    fs_oui, fs_n = sum(t["oui"] for t in fo[:3]), sum(t["oui"] + t["non"] for t in fo[:3])
    fa_oui, fa_n = sum(t["oui"] for t in fo[3:]), sum(t["oui"] + t["non"] for t in fo[3:])
    moitie = o["sur_la_moitie"]
    pas = o["pas_5"]
    avant = sum(pas["45–49 %"].values())
    avant2 = sum(pas["40–44 %"].values())
    apres = sum(pas["50–54 %"].values())
    vv = j["validation_vue"]
    corps = f"""{STYLE}
<h1>Le dégradé des vues</h1>
<p><b>M-62, exploratoire</b> (2026-12-01). Votre question : « est-ce qu'on peut voir la continuité des vues, s'ils
partagent des mots ou des blocs (en dégradé) ? ». Chaque paire (segments souples, {o['paires']:,} paires ;
{o['sans_partie_commune']} sans partie commune laissées de côté) est placée selon trois mesures, prises telles quelles :</p>
<ol><li>la <b>part des mots identiques</b> (sur le plus long texte) : axe horizontal ;</li>
<li>la <b>longueur du plus long bloc commun</b>, en mots (1 : un mot ; 2 : un جزء court ; 3 et plus : une formule) : axe
vertical ;</li>
<li>le <b>nombre de blocs communs</b> : un panneau pour 1 bloc (continue), 2 blocs, 3 blocs ou plus.</li></ol>
<p><b>La carte et les courbes de cette page sont retirées</b> (M-118) ; il reste ce qu'elles mesuraient, en mots et en
tableaux.</p>
<p>Les quatre vues proposées en M-59 étaient tracées sur la carte. Rien ne change dans le calcul. Les paires de l'échelle
(portes « bases », « racines », « courte » : {o['echelle']:,}) sont dans la vue 1 où qu'elles tombent ; la couleur des cases
les laisse de côté.</p>

<h2>1. La carte</h2>
{carte(o)}
<p>Lecture : à gauche de la moitié, le panneau « 1 bloc » est tout entier dans la vue 2 ; dans les panneaux à plusieurs
blocs, la vue 2 (une formule, 3 mots ou plus) est au-dessus de la vue 3 (blocs de 1 ou 2 mots). À droite de la moitié,
tout est vue 1, sauf la zone « à vérifier » (1 bloc de 2 mots, un trou de plusieurs mots), mêlée à la vue 1 dans les
mêmes cases.</p>

<h2>2. Continu ou coupure ?</h2>
{empilees(o)}
<ul>
<li><b>Pas de vide aux frontières.</b> Le creux juste avant la moitié ({avant:,} paires entre 45 et 49 %, contre
{avant2:,} entre 40 et 44 % et {apres:,} entre 50 et 54 %) vient du calcul, pas des paires : la part est un rapport de petits
nombres, et aucune fraction dont le dénominateur fait 10 ou moins ne tombe entre 45 et 49 % (4/9 fait 44 %, 1/2 fait
50 %). Une paire dont le plus long texte a 10 mots ou moins (10 240 paires) ne peut pas y tomber. Par tranches de 10 % (la
carte), les paires se suivent sans creux. Sur l'axe vertical aussi : les longueurs 2 et 3 sont toutes deux très peuplées.
Les vues sont des <b>zones d'un même continu</b>, pas des groupes séparés.</li>
<li><b>La moitié tombe sur la valeur la plus fréquente</b> : {moitie['paires']:,} paires ont exactement la moitié de leurs
mots identiques (2 sur 4, 3 sur 6…), toutes dans la vue 1 ou la vue 4. La part des mots identiques est un rapport de
petits nombres : elle s'accumule sur quelques valeurs (1/2, 1/3, 1/4, 3/5…). Une frontière posée là décide du sort d'une
paire sur huit.</li>
</ul>

<h2>3. Deux traversées en exemples</h2>
<p class='small'>Une paire tirée au sort par case (graine {DG.GRAINE}). Les mots qui ne sont pas dans les blocs communs
sont surlignés.</p>
{traversees(o)}

<h2>4. Vos jugements sur la carte</h2>
<p>Les {j['retrouves']} paires jugées à l'aveugle (M-31, M-47, M-48 bis, M-50), chacune un point. Ces échantillons ont été
tirés par groupes, pour d'autres questions : ils décrivent vos jugements, pas le Coran.</p>
{nuage(o)}
{courbes(o)}
<ul>
<li><b>Un seul bloc</b> : vos « oui » restent hauts à toutes les parts ({', '.join(pc(t) for t in un)}) ; le creux à 50–59 %
vient des incertains de la zone « à vérifier ». Quand la partie commune est d'un seul tenant, la part des mots
identiques ne change presque rien.</li>
<li><b>Plusieurs blocs courts</b> (mots, جزء courts) : vos « oui » montent <b>en pente</b> : {', '.join(pc(t) for t in eparses)}
(de moins de 30 % à 70 % et plus). Pas de marche à la moitié : la pente passe par 50 % vers 30–39 % de mots identiques
et dépasse 90 % à partir de la moitié.</li>
<li><b>Plusieurs blocs dont une formule</b> : peu de jugements sous la moitié ({fs_oui} oui sur {fs_n} réponses
tranchées) ; à partir de la moitié, {fa_oui} oui sur {fa_n}.</li>
</ul>
<details><summary class='small'>Les mêmes courbes sans les paires de l'échelle</summary>{courbes(o, 'courbes_hors_echelle')}</details>

<h2>5. Un premier regard sur l'évolution de vos jugements</h2>
<p>La part de « oui » de chaque validation, dans chaque vue proposée. <b>Attention</b> : chaque validation a tiré ses
paires dans d'autres groupes, pour une autre question ; les colonnes ne se comparent pas directement. C'est M-63 (vous
redonner, à l'aveugle, des paires déjà jugées) qui mesurera l'évolution.</p>
{evolution(o)}
<ul>
<li>Vue 1 : M-31 a {vv['M-31'][TB.VUES[0]]['incertain']} incertains sur {vv['M-31'][TB.VUES[0]]['paires']} paires ; M-47
{vv['M-47'][TB.VUES[0]]['incertain']} sur {vv['M-47'][TB.VUES[0]]['paires']} ; M-50 {vv['M-50'][TB.VUES[0]]['incertain']} sur
{vv['M-50'][TB.VUES[0]]['paires']}.</li>
<li>Vue 3 : la part de « oui » passe de {pc(vv['M-31'][TB.VUES[2]])} (M-31) à {pc(vv['M-47'][TB.VUES[2]])} (M-47) et
{pc(vv['M-48 bis'][TB.VUES[2]])} (M-48 bis).</li>
<li>Ces écarts vont dans le sens de votre remarque (des jugements plus tranchés, et plus de « oui » pour les morceaux
partagés), mais ils peuvent venir aussi de la façon dont chaque échantillon a été tiré.</li>
</ul>

<h2>6. Ce que la carte dit pour M-59 (1)</h2>
<ul>
<li>Les vues sont des <b>coupes dans un continu</b>. Elles restent utiles pour ranger et lire, mais aucune n'a de bord
naturel : chaque frontière est une convention.</li>
<li><b>La moitié compte surtout pour les paires en plusieurs morceaux courts</b>. Pour une partie d'un seul tenant, vos
« oui » sont hauts des deux côtés ; pour plusieurs blocs dont une formule, il y a trop peu de jugements sous la moitié
pour le dire ; pour des morceaux courts, ils montent en pente, et la moitié est à peu près l'endroit où ils deviennent
presque sûrs.</li>
<li>Une possibilité : garder les quatre vues pour ranger, et donner à chaque paire sa <b>place sur la carte</b> (part des
mots identiques, plus long bloc, nombre de blocs), pour que la lecture garde le dégradé.</li>
</ul>
<p class='small'>Calcul : <code>python -m etude.degrade</code> ; mesures dans <code>tables/degrade.json</code>. Forme recalculée
pour toutes les paires : {o['formes_differentes_de_la_table']} écart avec la table.</p>"""
    return page("Le dégradé des vues", corps)

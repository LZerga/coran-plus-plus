"""Page « Les mots épars » (M-123) : les groupes de mots communs, chaque texte écrit dans l'équation de son groupe, les
variantes de chaque unité. Données : `mots_epars`."""

from __future__ import annotations

import collections

from . import mots_epars as ME
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc

N_BORD, N_TROU = 4, 8
JUGE = ("oui", "non", "incertain")
CSS = """<style>.eq{direction:rtl;border-collapse:collapse;margin:4px 0 14px}.eq td,.eq th{padding:3px 8px;border-bottom:1px solid var(--line);
vertical-align:baseline;text-align:right;font-size:18px;line-height:1.8}.eq td.u{font-weight:600;white-space:nowrap;background:color-mix(in srgb,var(--s1) 8%,transparent)}
.eq td.t{color:var(--ink2);font-size:16px}.eq td.b{color:var(--grey);font-size:15px}.eq td.r{direction:ltr;font-size:12px;white-space:nowrap;text-align:left}
.or{margin:10px 0 2px}</style>"""


def _coupe(ws: list[str], n: int) -> str:
    if len(ws) <= n:
        return E(" ".join(ws))
    d = n // 2 - 1
    return f"<span title='{E(' '.join(ws))}'>{E(' '.join(ws[:d]))} … {E(' '.join(ws[-d:]))}</span>"


def _ref(occ: list) -> str:
    s, v = occ[0][0].ref.split(":")[:2]
    plus = f" <span title='{E(' '.join(o[0].ref.rsplit(':', 1)[0] for o in occ))}'>+ {len(occ) - 1}</span>" if len(occ) > 1 else ""
    return f"<a href='registre_souple_{int(s):03d}.html#v{v}'>{s}:{v}</a>{plus}"


def ligne(t: str, L: ME.Lecture, T, modele: dict) -> str:
    """Un texte, dans les colonnes de son équation ; une صيغة autre que la plus fréquente du groupe est en couleur."""
    ws = [m.forme for m in T[t][0]]
    c = [f"<td class='r'>{_ref(T[t])}</td>"]
    av = ws[:L.places[0]]
    c.append(f"<td class='b'>{'… ' if len(av) > N_BORD else ''}{E(' '.join(av[-N_BORD:]))}</td>")
    for n, (u, f, b, k) in enumerate(zip(L.ordre, L.formes, L.bases, L.places)):
        mf, mb = modele[u]
        cl = "" if f == mf else " class='cr'" if b == mb else " class='cq'"
        c.append(f"<td class='u'><span{cl}>{E(f)}</span></td>")
        if n + 1 < len(L.places):
            c.append(f"<td class='t'>{_coupe(ws[k + 1:L.places[n + 1]], N_TROU)}</td>")
    ap = ws[L.places[-1] + 1:]
    c.append(f"<td class='b'>{E(' '.join(ap[:N_BORD]))}{' …' if len(ap) > N_BORD else ''}</td>")
    return f"<tr>{''.join(c)}</tr>"


def ancre(G: ME.Groupe) -> str:
    return "g-" + "_".join(sorted(u[0] for u in G.cle))


def modele_de(G: ME.Groupe) -> dict:
    """Chaque unité -> (sa صيغة la plus fréquente dans le groupe, la base de cette صيغة)."""
    base = {(u, f): b for L in G.textes.values() for u, f, b in zip(L.ordre, L.formes, L.bases)}
    return {u: (c.most_common(1)[0][0], base[(u, c.most_common(1)[0][0])]) for u, c in G.variantes().items()}


def nom(G: ME.Groupe, modele: dict) -> str:
    """Les unités dans l'ordre le plus fréquent du groupe."""
    o = collections.Counter(L.ordre for L in G.textes.values()).most_common(1)[0][0]
    return " + ".join(modele[u][0] for u in o)


def fiche(G: ME.Groupe, T, ail: int, liens: str) -> str:
    mo, va = modele_de(G), G.variantes()
    par = collections.defaultdict(list)
    for t, L in G.textes.items():
        par[L.ordre].append((t, L))
    bl = []
    for o, xs in sorted(par.items(), key=lambda z: (-len(z[1]), str(z[0]))):
        eq = collections.Counter(L.equation for _, L in xs)
        xs.sort(key=lambda z: (-eq[z[1].equation], str(z[1].equation), _cle(T, z[0])))
        bl.append(f"<p class='or'>{_ar(' … '.join(mo[u][0] for u in o), 19)} <span class='small'>— {nb(len(xs))} texte{'s' if len(xs) > 1 else ''}</span></p>"
                  f"<div class='wrap'><table class='eq'>{''.join(ligne(t, L, T, mo) for t, L in xs)}</table></div>")
    vs = " ; ".join(" · ".join(f"{_ar(f)} <span class='small'>{n}</span>" for f, n in c.most_common()) for u, c in va.items() if len(c) > 1)
    n = nom(G, mo)
    dt = " ".join([n] + [f for c in va.values() for f in c] + [u[0] for u in G.cle])
    return f"""<details class='fiche' id='{E(ancre(G))}' data-t='{E(dt)}'><summary>{_ar(n, 19)} <span class='small'> — {nb(len(G.textes))} textes,
{nb(len(G.paires))} paires, {len(par)} ordre{'s' if len(par) > 1 else ''}</span></summary><div class='corps'>
{f"<p>Les صيغ qui varient : {vs}.</p>" if vs else "<p>Aucune صيغة ne varie.</p>"}
<p class='small'>Les mêmes mots sont aussi communs dans {nb(ail)} paires des deux autres sortes.{liens}</p>{''.join(bl)}</div></details>"""


def _cle(T, t: str) -> tuple:
    return tuple(int(x) for x in T[t][0][0].ref.split(":")[:2])


def _liens(G: ME.Groupe, rev: list) -> str:
    out = ""
    for titre, xs in (("Groupes plus grands", [H for H in rev if G.cle < H.cle]), ("Groupes plus petits", [H for H in rev if H.cle < G.cle])):
        if xs:
            out += f" {titre} : " + " · ".join(f"<a href='#{E(ancre(H))}'>{_ar(nom(H, modele_de(H)))}</a>" for H in xs[:6]) \
                + (f" … ({nb(len(xs))})" if len(xs) > 6 else "") + "."
    return out


def _t(tetes, lignes) -> str:
    return ("<div class='wrap'><table><tr>" + "".join(f"<th{' class=n' if i else ''}>{t}</th>" for i, t in enumerate(tetes)) + "</tr>"
            + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{v}</td>" for i, v in enumerate(x)) + "</tr>" for x in lignes)
            + "</table></div>")


def page_epars(gr: dict, ail: dict, T, s: dict) -> str:
    c, m = collections.Counter(s["compte"]), s["paires_multi"] or 1
    multi = [G for k, G in gr.items() if len(k) >= 2]
    rev = sorted((G for G in multi if G.revient), key=lambda G: (-len(G.textes), -len(G.paires), ancre(G)))
    un = sorted((G for k, G in gr.items() if len(k) == 1), key=lambda G: (-len(G.paires), ancre(G)))
    qs = ("même équation", "même ordre, autres intervalles", "autre ordre")
    tj = [(q, *(nb(s["jugements"].get(q, {}).get(j, 0)) for j in JUGE)) for q in (*qs, "serrée", "non serrée", "une seule unité, ou aucune")]
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : les groupes de mots</h1>
<p>Les {nb(s['paires'])} paires de segments qui ont des mots communs, mais pas de suite identique de trois mots, et moins de la
moitié du texte (M-123). Elles ne construisent pas les familles ; un mot ou deux qui se suivent chez les deux textes peut être leur partie commune. Rien n'est interprété : un groupe est un
ensemble de mots, pas un thème. Un groupe ne regarde pas l'ordre des mots : les textes qui en sortent, et les autres cas à régler,
sont dans <a href='epars_problemes.html'>Le rangement</a> (M-124, M-125).</p>
<ul><li><b>L'unité</b> est un mot plein commun aux deux textes : le même mot, la même base ou la même racine. Les
<bdi>حروف</bdi> ne sont pas des unités, mais ils sont écrits dans l'équation.</li>
<li><b>Le groupe</b> : toutes les unités d'une paire. Chaque paire est dans un seul groupe.</li>
<li><b>L'équation</b> : les unités dans l'ordre du texte, et ce qu'il y a entre elles.</li>
<li><b>Les racines</b> sont les variantes d'une unité (votre remarque) : <bdi class='ar-i'>مَن</bdi> et <bdi class='ar-i'>لِمَن</bdi>
devant <bdi class='ar-i'>يَشَاء</bdi>, ou deux <bdi>صيغ</bdi> d'une même racine, sont dans le même groupe. Une racine large peut réunir des mots
éloignés (<bdi class='ar-i'>يَشَاء</bdi> et <bdi class='ar-i'>شَىْء</bdi>) : la couleur et l'ordre les distinguent.</li></ul>
<h2>1. Combien de mots en commun</h2>
{_t(("unités communes", "groupes", "paires"), [(("5 et plus" if k == "5" else k), nb(s['groupes_par_taille'][k]), nb(v)) for k, v in s['paires_par_taille'].items()])}
<p>{nb(s['paires_par_taille'].get('1', 0))} paires n'ont qu'<b>un seul mot plein</b> en commun, avec ses <bdi>حروف</bdi> : la porte les a prises parce
qu'elle compte aussi ces <bdi>حروف</bdi>. Elles sont à la fin de la page.</p>
<h2>2. Les groupes qui reviennent</h2>
<p>Un groupe <b>revient</b> quand il réunit {ME.REVIENT} textes ou plus. {nb(s['reviennent'])} groupes de deux unités ou plus reviennent, et
tiennent {nb(s['paires_reviennent'])} des {nb(m)} paires ({_pc(s['paires_reviennent'] / m)}). Parmi les autres paires,
{nb(s['paires_contiennent'])} ont un groupe qui revient, plus un ou plusieurs mots. {nb(s['aussi_ailleurs'])} de ces {nb(s['reviennent'])} groupes
sont aussi communs dans des paires des deux autres sortes.</p>
<h2>3. L'équation</h2>
{_t(("les deux textes ont", "paires", "part", "dont serrées"), [(q, nb(c[q]), _pc(c[q] / m), nb(c.get('serrée | ' + q, 0))) for q in qs])}
<p><b>Serrée</b> : dans les deux textes, les unités se touchent, ou n'ont que des <bdi>حروف</bdi> entre elles
(<bdi class='ar-i'>عَذَاب أَلِيم</bdi>). C'est le cas de {nb(c['serrée'])} paires ({_pc(c['serrée'] / m)}) : leurs mots ne sont pas épars ;
ils forment un petit bloc, trop court pour une partie commune, ou qui change de صيغة au milieu.</p>
<h2>4. Les racines, variantes du groupe</h2>
<p>{nb(c['avec une variante'])} paires ({_pc(c['avec une variante'] / m)}) ont au moins une unité dont la صيغة change d'un texte à l'autre ;
{nb(c['même équation et variante'])} d'entre elles gardent pourtant la même équation. Sans les racines, {nb(c['entrée par les racines'])}
paires n'auraient qu'un seul mot commun, ou aucun, et ne seraient dans aucun de ces groupes. Dans {nb(c['groupes avec une unité qui varie'])} des
{nb(s['reviennent'])} groupes qui reviennent, au moins une unité a plusieurs <bdi>صيغ</bdi>.</p>
<h2>5. Vos jugements</h2>
<p>Les paires de cette sorte que vous avez déjà jugées. Elles sont peu nombreuses : c'est pour voir, pas pour conclure.</p>
{_t(("la paire a", *JUGE), tj)}
<h2>6. Les fiches, un groupe chacune</h2>
<p>Les {nb(len(rev))} groupes de deux unités ou plus qui reviennent, par nombre de textes. Dans une fiche, chaque ordre a son tableau ;
les unités (sur fond bleu) sont l'une sous l'autre, et on lit entre elles ce qui change. Une صيغة qui n'est pas la plus fréquente du
groupe est en <span class='cr'>orange</span> (même base) ou en <span class='cq'>violet</span> (même racine, autre base). Un texte
long est coupé (…) ; la référence mène à sa place dans le registre. Une unité répétée dans un texte est lue dans le plus petit
passage qui contient tout le groupe.</p>
<p><input id='q' placeholder='chercher un mot ou une racine' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(G, T, ail.get(G.cle, 0), _liens(G, rev)) for G in rev)}
<h2>7. Un seul mot plein en commun</h2>
{_t(("le mot (sa racine, ou sa base)", "صيغ", "textes", "paires"), [(_ar(next(iter(G.cle))[0], 18), ' · '.join(_ar(f) for f, _ in next(iter(G.variantes().values())).most_common(6)), nb(len(G.textes)), nb(len(G.paires))) for G in un])}
<p class='small'>Tables : <code>tables/epars_groupes.csv</code> (tous les groupes, même ceux d'une seule paire),
<code>tables/epars_textes.csv</code> (chaque texte et son équation), <code>tables/epars.json</code>.</p>
{CHERCHER}"""
    return page("Mots épars : les groupes de mots", corps)

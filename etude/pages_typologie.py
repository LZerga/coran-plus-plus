"""La page de la typologie des متشابهات (JOURNAL M-58 ; M-74 : une seule page, qui réunit l'ancienne page « Typologie »,
le « Tableau général » (M-59) et la « Typologie en exemples » (M-55)). Lue dans `tables/typologie_*.csv` : présentation
seulement, aucun chiffre nouveau. (python -m etude.pages_typologie)"""

from __future__ import annotations

import collections
import csv
import random
import statistics

from . import entiers as EN
from . import formes as FM
from . import repetition as RP
from . import tableau as TB
from . import typologie as TY
from .chemins import SORTIES
from .pages import E, NOMS, barres, page
from .pages_tableau import DEFINITIONS_VUES, NOMS_FORMES, SCHEMA
from .typologie_exemples import GRAINE, LEGENDE, SCHEMAS, colorer

N_EX = 2                 # paires tirées au sort par case
CASE_MIN = 20            # une case a ses exemples à partir de 20 paires
DEF_COMPOSITION = {
    "formule": "son plus long bloc commun a 3 mots ou plus",
    "جزء court": "son plus long bloc commun a 2 mots",
    "mot": "ses blocs communs n'ont qu'un mot chacun"}
DEF_TROUS = {
    "vide d'un côté": "un texte a des mots là où l'autre n'a rien : un ajout ou un retrait",
    "un mot pour un mot": "un mot d'un côté, un mot de l'autre : un remplacement",
    "plusieurs mots": "plusieurs mots d'un côté ou des deux : un remplacement plus large",
    "déplacement seulement": "les mêmes mots, dans un autre ordre"}
DEF_GROUPES = {
    "تشابه": "les deux mots se ressemblent : même base ou même racine",
    "اختلاف": "les deux mots n'ont pas la même racine",
    "ajout ou retrait": "un ou plusieurs mots d'un côté seulement",
    "remplacement de plusieurs mots": "un mot contre plusieurs, ou plusieurs contre plusieurs",
    "déplacement": "un mot ou un جزء change de place"}


def _n(v) -> str:
    return f"{v:,}".replace(",", "\u00a0")


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def _ancre(f: str, c: str) -> str:
    return f"c{FM.FORMES.index(f)}-{(list(FM.COMPOSITIONS) + ['—']).index(c)}"


def lire(d: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"typologie_{d}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def natures(x: dict) -> list[str]:
    return [n for n in x["natures"].split(" | ") if n]


def trous(x: dict) -> list[str]:
    return [s for s in FM.TROU_SORTES if s in x["trous"].split(" + ")]


def jugements(rows: list[dict]) -> dict[tuple[str, str], dict]:
    """Vos réponses par case (forme, composition) : les validations M-31, M-47, M-48 bis et M-50, comme l'ancien tableau."""
    par = {}
    for x in rows:
        par[(x["texte_a"], x["texte_b"])] = par[(x["texte_b"], x["texte_a"])] = x
    rs = collections.defaultdict(list)
    for _, cle_p, rep_p in TB.VALIDATIONS:
        if not (cle_p.exists() and rep_p.exists()):
            continue
        rep = {int(z["num"]): z["reponse"].strip() for z in TB._lire(rep_p)}
        for c in TB._lire(cle_p):
            x = par.get((c["texte_a"], c["texte_b"]))
            if x:
                rs[(x["forme"], x["composition"])].append(rep.get(int(c["num"]), ""))
    out = {}
    for k, v in rs.items():
        oui, non, inc = v.count("oui"), v.count("non"), v.count("incertain")
        out[k] = {"oui": oui, "non": non, "incertain": inc}
    return out


def _oui(j: dict | None) -> str:
    if not j or not j["oui"] + j["non"]:
        return ""
    inc = f" · {j['incertain']} inc." if j["incertain"] else ""
    return f"vos oui : {j['oui']}/{j['oui'] + j['non']}{inc}"


def exemple(x: dict, avec_type: bool = True) -> str:
    ta, tb = colorer(x)
    pc = (f"partie commune : <bdi class='ar' style='font-size:15px'>{E(x['partie_commune'])}</bdi> · "
          if x.get("partie_commune") else "")
    ty = f"{E(x['type'])} · " if avec_type else ""
    info = (f"{pc}{ty}trous : {E(x['trous'] or '—')} · natures : {E(x['natures'] or '—')} · "
            f"{100 * float(x['quantite'] or 0):.0f} % de mots identiques")
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div><div class='small'>{info}</div></div>")


def tirer(xs: list[dict], n: int, rng: random.Random) -> list[dict]:
    xs = sorted(xs, key=lambda x: (x["texte_a"], x["texte_b"]))
    return rng.sample(xs, min(n, len(xs)))


def chaleur(m: dict[str, dict[str, int]], cols: list[str], titre: str, noms_lignes=None, noms_cols=None) -> str:
    """Tableau croisé ; chaque case teintée selon sa part dans la ligne."""
    tete = "".join(f"<th>{E((noms_cols or {}).get(c, c))}</th>" for c in cols)
    lignes = []
    for l, row in m.items():
        tot = sum(row.get(c, 0) for c in cols)
        if not tot:
            continue
        cases = "".join(
            f"<td class='n' style='background:color-mix(in srgb,var(--s1) {min(85, 100 * v / tot):.0f}%,transparent)'>"
            f"{_n(v)}</td>" if v else "<td class='n small'>·</td>" for v in (row.get(c, 0) for c in cols))
        lignes.append(f"<tr><th>{E((noms_lignes or {}).get(l, l))}</th>{cases}<td class='n'><b>{_n(tot)}</b></td></tr>")
    return (f"<p class='small'><b>{E(titre)}</b> (la teinte suit la part de chaque case dans sa ligne)</p>"
            f"<div class='wrap'><table><tr><th></th>{tete}<th>total</th></tr>{''.join(lignes)}</table></div>")


def grille(cases: dict, jug: dict, total: int) -> str:
    """Le tableau général : une ligne par forme, une colonne par composition ; chaque case mène à sa fiche."""
    vmax = max(len(v) for v in cases.values())
    tete = "".join(f"<th>{E(c)}</th>" for c in FM.COMPOSITIONS)
    lignes = []
    for f in FM.FORMES:
        tot = sum(len(v) for (ff, _), v in cases.items() if ff == f)
        tf = f"<th class='f'><a href='#forme{FM.FORMES.index(f)}'><span class='sch'>{E(SCHEMA[f])}</span><br>{E(NOMS_FORMES[f])}</a></th>"
        if f == "sans partie commune":
            jt = _oui(jug.get((f, "—")))
            lignes.append(f"<tr>{tf}<td colspan='{len(FM.COMPOSITIONS)}' class='m'><a href='#{_ancre(f, '—')}'>{_n(tot)} "
                          f"paires, aucune composition (trouvées par bases ou par racines)</a>{' · ' + jt if jt else ''}</td>"
                          f"<td class='tot'>{_n(tot)}</td></tr>")
            continue
        tds = []
        for c in FM.COMPOSITIONS:
            xs = cases.get((f, c))
            if not xs:
                tds.append("<td class='vide'>·</td>")
                continue
            m = sum(float(x["quantite"]) >= .5 for x in xs) / len(xs)
            jt = _oui(jug.get((f, c)))
            fond = f"color-mix(in srgb,var(--s1) {8 + 60 * (len(xs) / vmax) ** .5:.0f}%,transparent)"
            tds.append(f"<td style='background:{fond}'><a href='#{_ancre(f, c)}'><div class='n'>{_n(len(xs))}</div></a>"
                       f"<div class='m'>≥ ½ : {_pc(m)}</div>{'<div class=j>' + jt + '</div>' if jt else ''}</td>")
        lignes.append(f"<tr>{tf}{''.join(tds)}<td class='tot'>{_n(tot)}</td></tr>")
    tot_c = "".join(f"<td class='tot'>{_n(sum(len(v) for (_, c2), v in cases.items() if c2 == c))}</td>"
                    for c in FM.COMPOSITIONS)
    return (f"<div class='wrap'><table class='grille'><tr><th>forme \\ composition</th>{tete}<th>total</th></tr>"
            f"{''.join(lignes)}<tr><th>total</th>{tot_c}<td class='tot'>{_n(total)}</td></tr></table></div>")


def fiche_case(f: str, c: str, xs: list[dict], jug: dict, rng: random.Random) -> str:
    tr = collections.Counter(x["trous"] or "—" for x in xs).most_common(3)
    na = collections.Counter(n for x in xs for n in set(natures(x))).most_common(4)
    m = sum(float(x["quantite"]) >= .5 for x in xs) / len(xs)
    med = statistics.median(float(x["quantite"]) for x in xs)
    jt = _oui(jug.get((f, c)))
    ex = "".join(exemple(x, avec_type=False) for x in tirer(xs, N_EX, rng)) if len(xs) >= CASE_MIN else \
        "<p class='small'>Moins de 20 paires : pas d'exemple tiré.</p>"
    nom = "aucune composition" if c == "—" else c
    return (f"<details class='fiche' id='{_ancre(f, c)}'><summary><span class='sch'>{E(SCHEMA[f])}</span> · <b>{E(nom)}</b> <span class='small'>— {_n(len(xs))} paires ; "
            f"au moins la moitié de mots identiques : {_pc(m)} (médiane {100 * med:.0f} %){' ; ' + jt if jt else ''}"
            f"</span></summary><div class='corps'><p class='small'>Trous les plus fréquents : "
            f"{' ; '.join(f'<bdi>{E(t)}</bdi> {_n(n)}' for t, n in tr)}<br>Natures les plus fréquentes : "
            f"{' ; '.join(f'<bdi>{E(t)}</bdi> {_n(n)}' for t, n in na) or '—'}</p>{ex}</div></details>")


def lecture(x: dict) -> str:
    if not x:
        return ""
    return f"""
{exemple(x, avec_type=False)}
<ol class='lect'>
<li><b>La forme : où est la partie commune ?</b> Les deux textes ont le même début, la suite change : forme
<span class='sch'>x ▢</span>, « {E(NOMS_FORMES[x['forme']])} ». C'est la <b>ligne</b> du tableau général.</li>
<li><b>La composition : de quoi est-elle faite ?</b> {E(x['composition'])} : une seule partie commune (continue), de 3 mots
ou plus (formule). C'est la <b>colonne</b>. Le <b>type</b> de la paire est la case : « {E(x['type'])} ».</li>
<li><b>Les trous et leurs natures : que se passe-t-il là où les textes diffèrent ?</b> Trous : {E(x['trous'] or '—')} ;
natures : {E(x['natures'] or '—')}.</li>
<li><b>La répétition : qu'est-ce qui se répète dans chaque texte, et comment les deux textes se répondent ?</b>
{_repetition_ligne(x)} (M-89, § 7).</li>
<li><b>L'un est-il tout entier dans l'autre ?</b> « {E(x.get('entier') or 'non calculé')} » (M-140, § 8).</li></ol>
<p>Une paire s'écrit donc en une ligne : <b>forme · composition | trous et natures | répétition | un texte dans l'autre</b>. La part des mots identiques
({100 * float(x['quantite']):.0f} % ici) n'est qu'une mesure, rangée à part (§ 11).</p>"""


def _variables(e: str) -> str:
    """Une écriture à variables : les lettres X, Y… mises en évidence."""
    import re
    return " ".join(f"<b class='var'>{E(w)}</b>" if re.fullmatch(r"X\d*|[XYZUVWPQRST]", w) else E(w) for w in e.split())


def _repetition_ligne(x: dict) -> str:
    r = x.get("repetition") or ""
    if not r:
        return "non calculée"
    if r == RP.SANS:
        return "rien ne se répète dans un texte : « sans répétition »"
    return (f"« {E(r)} » : <bdi class='ar'>{_variables(x['repetition_a'])}</bdi> / "
            f"<bdi class='ar'>{_variables(x['repetition_b'])}</bdi>, <bdi class='ar'>{E(x['repetition_legende'])}</bdi>")


def _repetition_bloc(x: dict) -> str:
    """L'écriture à variables d'une paire, un texte par ligne (de droite à gauche), sous la paire."""
    return (f"<div class='ex' style='margin-top:-6px'><div class='small'>« {E(x['repetition'])} » ; "
            f"<bdi class='ar'>{E(x['repetition_legende'])}</bdi></div>"
            f"<div class='ar t'>{_variables(x['repetition_a'])}</div><div class='ar t'>{_variables(x['repetition_b'])}</div></div>")


DEF_REPETITION = {
    RP.SANS: "aucun mot ni aucune suite ne revient deux fois dans un même texte",
    RP.RELATIONS[0]: "une unité revient une fois d'un côté, deux fois ou plus de l'autre",
    RP.RELATIONS[1]: "une unité est répétée des deux côtés, pas le même nombre de fois",
    RP.RELATIONS[2]: "une unité est répétée dans un texte et absente de l'autre",
    RP.RELATIONS[3]: "toutes les unités sont répétées des deux côtés, autant de fois",
}


def section_repetition(rows: list[dict], d: str, rng: random.Random) -> str:
    if not rows or "repetition" not in rows[0]:
        return "<p class='small'>Pas encore calculée (<code>python -m etude.repetition</code>).</p>"
    par = collections.Counter(x["repetition"] for x in rows)
    courts = {RP.SANS: "sans", RP.RELATIONS[0]: "une fois / répétée", RP.RELATIONS[1]: "pas autant",
              RP.RELATIONS[2]: "absente de l'autre", RP.RELATIONS[3]: "même structure"}
    g = barres([courts[c] for c in RP.ORDRE], [("paires", [par[c] for c in RP.ORDRE], "var(--s1)")],
               f"Les paires par répétition ({NOMS[d]})", fmt=lambda v: _n(round(v)))
    fr = {c: collections.Counter() for c in RP.ORDRE}
    for x in rows:
        fr[x["repetition"]][x["forme"]] += 1
    t = chaleur({c: dict(fr[c]) for c in RP.ORDRE}, list(FM.FORMES), "Répétition × forme (paires)",
                noms_cols={f: SCHEMA[f] for f in FM.FORMES})
    defs = "".join(f"<dt>{E(c)} <span class='small'>— {_n(par[c])} paires</span></dt><dd>{E(DEF_REPETITION[c])}.</dd>"
                   for c in RP.ORDRE)
    ex = ""
    for c in RP.RELATIONS:
        xs = [x for x in rows if x["repetition"] == c]
        items = "".join(f"{exemple(x, avec_type=False)}{_repetition_bloc(x)}" for x in tirer(xs, 2, rng))
        ex += (f"<details class='fiche'><summary><b>{E(c)}</b> <span class='small'>— {_n(len(xs))} paires ; deux "
               f"exemples</span></summary><div class='corps'>{items}</div></details>")
    return f"""<p>La quatrième question (M-75 (1), M-89) : <b>ce qui se répète</b> dans chaque texte, puis comment les deux
textes se répondent. Une <b>unité</b> est une suite de deux mots ou plus, ou un mot seul (la واو seule exceptée), qui
revient au moins deux fois dans un texte (variante (c), M-72 (1)). On cherche d'abord les unités répétées dans un texte
et présentes dans l'autre, les plus longues d'abord, puis celles d'un seul texte (lecture par paire, M-79). Chaque
unité reçoit une lettre, la même dans les deux textes : la paire s'écrit alors avec des variables (X, Y…). La paire
prend la relation la plus marquée de ses unités. Votre exemple, 6:12 / 64:1 : <bdi class='ar'>{_variables('قُل لِمَن X ٱلسَّمَٰوَٰت و ٱلْأَرْض')}</bdi>
/ <bdi class='ar'>{_variables('يُسَبِّح لِلَّه X ٱلسَّمَٰوَٰت و X ٱلْأَرْض')}</bdi>, X = <bdi class='ar'>مَا فِى</bdi> : « une fois / répétée ».</p>
<dl class='defs'>{defs}</dl>
{g}
{t}
<p class='small'>Deux exemples de chaque relation (cliquez) : la paire en couleur, puis son écriture à variables.</p>
{ex}
<p class='small'>L'essai (trois variantes, lecture texte par texte et par paire, vos jugements par relation) :
<a href='variables_souple.html'>page d'essai de la répétition</a>, aux archives. Colonnes <code>repetition</code>,
<code>repetition_a</code>, <code>repetition_b</code>, <code>repetition_legende</code> de <code>tables/typologie_{d}.csv</code>.</p>"""


DEF_ENTIER = {
    EN.NON: "chaque texte a des mots que l'autre n'a pas, ou les mots communs ne se suivent pas",
    EN.MOTS: "tous les mots du court se suivent dans le long, écrits pareil",
    EN.BASES: "la même chose, mais un mot au moins change d'un pronom, d'une lettre collée ou d'une terminaison",
    EN.MEME: "les deux textes ont les mêmes mots, du début à la fin ; seul un pronom, une lettre collée, une terminaison ou une واو seule change"}


def section_entier(rows: list[dict], d: str, rng: random.Random) -> str:
    if not rows or "entier" not in rows[0]:
        return "<p class='small'>Pas encore calculé (<code>python -m etude.entiers</code>).</p>"
    fr = {c: collections.Counter(x["forme"] for x in rows if x["entier"] == c) for c in EN.ORDRE}
    t = chaleur({c: dict(fr[c]) for c in EN.ORDRE}, list(FM.FORMES), "Un texte dans l'autre × forme (paires)", noms_cols={f: SCHEMA[f] for f in FM.FORMES})
    defs = "".join(f"<dt>{E(c)} <span class='small'>— {_n(sum(fr[c].values()))} paires</span></dt><dd>{E(DEF_ENTIER[c])}.</dd>" for c in EN.ORDRE)
    ex = "".join(f"<details class='fiche'><summary><b>{E(c)}</b> <span class='small'>— trois exemples</span></summary><div class='corps'>"
                 f"{''.join(exemple(x, avec_type=False) for x in tirer([x for x in rows if x['entier'] == c], 3, rng))}</div></details>"
                 for c in EN.ORDRE[1:] if fr[c])
    return f"""<p>Votre demande (M-140) : dire quand <b>un texte est tout entier dans l'autre</b>, comme <bdi class='ar'>و حُور عِين</bdi> (56:22) dans
<bdi class='ar'>كَذَٰلِك و زَوَّجْنَٰهم بِحُور عِين</bdi> (44:54). La واو seule ne compte pas. Quand les mots communs ne diffèrent que par une lettre, un pronom ou une terminaison, la
forme (§ 3) ne le voit pas : elle ne lit que les mots écrits pareil. Dans l'analyse, un tel texte est le <b>tronc</b> d'une famille en arbre (M-139).</p>
<dl class='defs'>{defs}</dl>
{t}
{ex}
<p class='small'>Colonne <code>entier</code> de <code>tables/typologie_{d}.csv</code>.</p>"""


def section_vues(o: dict | None) -> str:
    if not o:
        return "<p>Cette section n'est faite qu'en segments souples.</p>"
    v = o["vues"]
    lignes = "".join(
        f"<tr><th>{E(k)}</th><td>{E(DEFINITIONS_VUES[k])}</td><td class='n'>{_n(v[k]['paires'])}</td>"
        f"<td class='n'>{v[k]['jugements']['oui']}/{v[k]['jugements']['oui'] + v[k]['jugements']['non']}"
        f" ({_pc(v[k]['jugements']['part_oui'])})</td><td class='n'>{v[k]['jugements']['incertain']}</td></tr>"
        for k in TB.VUES)
    fam = o["familles"]
    return f"""
<div class='avis'>
<p>La typologie dit la <b>forme</b> d'une paire. Une <b>vue</b> dit la <b>relation</b> entre ses deux textes : un même
texte qui varie, un passage partagé par des textes différents, un partage faible. Proposition M-59 : des vues définies
dans les termes du tableau (part des mots identiques et composition), et dans chaque vue les paires rangées par forme.
Les quatre vues retrouvent presque les anciennes lettres (vue 1 ≈ A, vue 2 ≈ B, vue 3 ≈ C et D) : les anciennes lettres
étaient des vues, pas des types.</p>
<div class='wrap'><table><tr><th>vue proposée</th><th>définition</th><th>paires</th><th>vos oui</th><th>incertains</th></tr>{lignes}</table></div>
<p>Les familles de proche en proche (A relié à B, B à C : A, B, C ensemble) ne se construisent que sur la vue 1 : sur
toutes les paires continues, elles feraient une seule famille de {_n(fam['toutes les paires continues']['plus_grande'])}
textes. La carte continue des paires, où les vues sont tracées : <a href='typologie_degrade.html'>le dégradé des
vues</a> (M-62).</p>
<p><b>Décidé (M-77, 2026-12-12)</b> : les quatre vues restent pour ranger, la moitié comme frontière de la vue 1, et
chaque paire aura sa place sur la carte (M-59 (1)) ; la zone incertaine reste dans la vue 1 (M-59 (3)) ; les noms des
formes restent, « le milieu commun » remplaçant « un جزء commun au milieu » (M-59 (5)). Appliqué à l'étape 4.
<b>Encore ouverte</b> : M-59 (2), les familles sur la vue 1 seulement.</p></div>"""


def section_parties(rows: list[dict], d: str) -> str:
    g = {}
    for x in rows:
        if x["groupe"]:
            g[x["groupe"]] = (int(x["groupe_paires"] or 0), int(x["groupe_textes"] or 0), x["forme"], x["partie_commune"])
    avec = sum(bool(x["groupe"]) for x in rows)
    g2 = [v for v in g.values() if v[0] >= 2]
    gp = "".join(f"<tr><td class='small'><a href='parties_{d}.html#{E(k)}'>{E(k)}</a></td><td class='small'>{E(f)}</td>"
                 f"<td class='ar' style='font-size:16px'>{E(c)}</td><td class='n'>{_n(t)}</td><td class='n'>{_n(n)}</td></tr>"
                 for k, (n, t, f, c) in sorted(g.items())[:15])
    return f"""
<p>Chaque paire est rangée sous sa <b>partie commune</b> (M-60 (1), M-64) : ses blocs communs mot pour mot, tels
qu'écrits, séparés par « … ». Toutes les paires qui ont la même partie commune, à la même place (même forme), sont
réunies sous elle, sans proche en proche : {_n(len(g))} parties communes pour {_n(avec)} paires ; {_n(len(g2))} sont
partagées par au moins 2 paires et en rassemblent {_n(sum(v[0] for v in g2))} ; la plus partagée est dans
{_n(max((v[1] for v in g.values()), default=0))} textes. À ne pas confondre avec une <b>famille</b> (des textes reliés de
proche en proche : un même texte qui varie) : une partie commune peut être dans une famille, en traverser plusieurs, ou
n'en toucher aucune (M-75). Chaque partie commune a sa fiche : <a href='parties_{d}.html'>les parties communes</a>
(M-65), qui mène à ses cases et aux ensembles des صيغ.</p>
<details><summary class='small'>Les 15 premières parties communes</summary>
<div class='wrap'><table><tr><th>n°</th><th>forme</th><th>partie commune</th><th>textes</th><th>paires</th></tr>{gp}</table></div>
</details>"""


CSS = """<style>
.grille td,.grille th{text-align:center;vertical-align:middle;padding:6px 8px;border:1px solid var(--line)}
.grille .n{font-size:17px;font-weight:700}.grille .m,.grille .j{font-size:11.5px;color:var(--ink2)}.grille .j{color:var(--s3)}
.grille .vide{color:var(--line)}.grille th.f{text-align:left;white-space:nowrap}.grille .tot{font-weight:700}
.grille a{color:inherit;text-decoration:none}.grille td a:hover .n{text-decoration:underline}
.sch{font-family:monospace;font-size:15px}.ex{border-left:3px solid var(--s1);padding:4px 10px;margin:8px 0}
.ex .t{font-size:19px;line-height:1.9}mark{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}
.fiche{border-bottom:1px solid var(--line);padding:4px 0}.fiche summary{cursor:pointer}.fiche .corps{padding:2px 0 8px 18px}
.forme{border-top:1px solid var(--line);margin-top:18px}.lect li{margin:6px 0}
.avis{border:1px solid var(--line);border-radius:8px;padding:4px 16px 10px;background:var(--soft);margin:14px 0}
.sommaire{border:1px solid var(--line);border-radius:8px;padding:6px 16px;margin:12px 0}.sommaire ol{margin:4px 0;columns:2}
td.n{white-space:nowrap}.var{color:var(--s2)}dl.defs dt{font-weight:700;margin-top:6px}dl.defs dd{margin:0 0 0 18px}
</style>
<script>
// une case du tableau mène à sa fiche : la fiche s'ouvre
function ouvrir(){var e=document.getElementById(decodeURIComponent(location.hash.slice(1)));
if(e&&e.tagName==='DETAILS'){e.open=true;e.scrollIntoView();}}
addEventListener('hashchange',ouvrir);addEventListener('DOMContentLoaded',ouvrir);
</script>"""


def page_typologie_unique(rows: list[dict], d: str, o: dict | None = None) -> str:
    rng = random.Random(GRAINE)
    jug = jugements(rows)
    cases = collections.defaultdict(list)
    for x in rows:
        cases[(x["forme"], x["composition"] if x["forme"] != "sans partie commune" else "—")].append(x)
    par_forme = collections.Counter(x["forme"] for x in rows)

    # 1. lecture d'une paire
    xs0 = cases.get(("début commun x ▢", "continue · formule"), [])
    x0 = tirer(xs0, 1, random.Random(GRAINE))[0] if xs0 else None

    # 3. les formes
    g_formes = barres([SCHEMA[f] for f in FM.FORMES], [("paires", [par_forme[f] for f in FM.FORMES], "var(--s1)")],
                      "Les paires par forme", fmt=lambda v: _n(round(v)))
    formes = []
    for i, f in enumerate(FM.FORMES):
        comps = [c for c in list(FM.COMPOSITIONS) + ["—"] if cases.get((f, c))]
        fiches = "".join(fiche_case(f, c, cases[(f, c)], jug, rng) for c in comps)
        formes.append(f"<section class='forme' id='forme{i}'><h3><span class='sch'>{E(SCHEMA[f])}</span> "
                      f"{E(NOMS_FORMES[f])} <span class='small'>({E(f)}) — {_n(par_forme[f])} paires</span></h3>"
                      f"<p>{E(SCHEMAS[f])}. Ses compositions (cliquez pour ouvrir) :</p>{fiches}</section>")

    # 4. composition
    xy = collections.Counter(x["xy"] for x in rows if x["xy"])
    ks = [k for k in ("mot … mot", "mot … جزء", "جزء … mot", "جزء … جزء") if k in xy]
    g_xy = barres(ks, [("cadres et chaînes", [xy[k] for k in ks], "var(--s3)")],
                  "Cadres et chaînes : le bord x et le bord y, mot ou جزء", fmt=lambda v: _n(round(v))) if ks else ""
    tot_c = {c: sum(len(v) for (_, c2), v in cases.items() if c2 == c) for c in FM.COMPOSITIONS}
    g_comp = barres([c.replace("continue", "cont.").replace("discontinue", "disc.") for c in FM.COMPOSITIONS],
                    [("paires", [tot_c[c] for c in FM.COMPOSITIONS], "var(--s1)")], "Les paires par composition",
                    fmt=lambda v: _n(round(v)))

    # 5. trous
    ft = {f: collections.Counter() for f in FM.FORMES}
    for x in rows:
        ft[x["forme"]].update(trous(x))
    t_trous = chaleur({f: dict(ft[f]) for f in FM.FORMES}, list(FM.TROU_SORTES),
                      "Forme × sorte des trous (paires qui ont au moins un trou de chaque sorte)", NOMS_FORMES)
    ex_trous = ""
    for s_ in FM.TROU_SORTES:
        xs = [x for x in rows if x["trous"] == s_]
        if xs:
            ex_trous += (f"<details class='fiche'><summary><b>{E(s_)}</b> <span class='small'>— {_n(len(xs))} paires dont "
                         f"tous les trous sont de cette sorte</span></summary><div class='corps'>"
                         f"{''.join(exemple(x) for x in tirer(xs, 1, rng))}</div></details>")

    # 6. natures
    nat = collections.Counter(n for x in rows for n in set(natures(x)))
    fn = {n: {f: 0 for f in FM.FORMES} for n in FM.NATURES}
    for x in rows:
        for n in set(natures(x)):
            if n in fn:
                fn[n][x["forme"]] += 1
    blocs = ""
    for g, ns in FM.GROUPES_NATURES:
        items = ""
        for n in ns:
            xs = [x for x in rows if x["natures"] == n]
            ex = "".join(exemple(x) for x in tirer(xs, 1, rng)) if xs else "<p class='small'>Aucune paire n'a ce seul changement.</p>"
            items += (f"<details class='fiche'><summary><bdi>{E(n)}</bdi> <span class='small'>— {_n(nat[n])} paires "
                      f"({_n(len(xs))} n'ont que ce changement)</span></summary><div class='corps'>{ex}</div></details>")
        blocs += f"<h3>{E(g)} <span class='small'>— {E(DEF_GROUPES[g])}</span></h3>{items}"
    t_nat = chaleur(fn, list(FM.FORMES), "Natures × formes (paires qui ont au moins un changement de chaque nature)",
                    noms_cols={f: SCHEMA[f] for f in FM.FORMES})

    # 9. mesures annexes
    fq = {f: collections.Counter() for f in FM.FORMES}
    for x in rows:
        fq[x["forme"]][FM.bande(float(x["quantite"]))] += 1
    t_q = chaleur({f: dict(fq[f]) for f in FM.FORMES}, list(FM.BANDES), "Forme × part des mots identiques", NOMS_FORMES)
    af = {t: collections.Counter() for t in TY.TYPES}
    for x in rows:
        if x["type_ancien"] in af:
            af[x["type_ancien"]][x["forme"]] += 1
    t_anc = chaleur({t: dict(af[t]) for t in TY.TYPES}, list(FM.FORMES), "Ancien type × forme (paires)", TY.NOMS_TYPES,
                    {f: SCHEMA[f] for f in FM.FORMES})

    def_formes = "".join(f"<dt><span class='sch'>{E(SCHEMA[f])}</span> {E(NOMS_FORMES[f])}</dt><dd>{E(SCHEMAS[f])}.</dd>"
                         for f in FM.FORMES)
    def_comp = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}.</dd>" for k, v in DEF_COMPOSITION.items())
    def_trous = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}.</dd>" for k, v in DEF_TROUS.items())
    corps = f"""
{CSS}
<h1>La typologie des متشابهات — {NOMS[d]}</h1>
<p>Toute paire de متشابهات (deux textes qui se ressemblent) est décrite par <b>trois questions</b>, du plus large au plus
fin : <b>où</b> est ce que les deux textes ont en commun (la forme), <b>de quoi</b> c'est fait (la composition), et
<b>ce qui change</b> ailleurs (les trous et leurs natures) ; puis une <b>quatrième question</b> (M-89) : <b>ce qui se
répète</b> dans chaque texte, et comment les deux textes se répondent (la répétition) ; et une <b>cinquième</b> (M-140) : <b>l'un est-il tout
entier dans l'autre</b> ? Décision de l'auteur M-58 (2026-11-30). {_n(len(rows))}
paires : toutes celles des portes, y compris celles qui se lisent maintenant ailleurs que dans le registre (<a href='epars_tri.html'>ce qui sort</a>). Cette page réunit les trois anciennes entrées « Typologie », « Tableau général » et « Typologie en exemples »
(M-74).</p>
<div class='sommaire'><b>Sommaire</b><ol>
<li><a href='#lire'>Lire une paire en cinq questions</a></li><li><a href='#tableau'>Le tableau général</a></li>
<li><a href='#formes'>Les sept formes, avec des exemples</a></li><li><a href='#composition'>La composition</a></li>
<li><a href='#trous'>Les trous</a></li><li><a href='#natures'>Les natures</a></li>
<li><a href='#repetition'>La répétition</a></li>
<li><a href='#entier'>Un texte dans l'autre</a></li>
<li><a href='#parties'>Les parties communes</a></li><li><a href='#vues'>Les vues</a></li>
<li><a href='#mesures'>Mesures annexes</a></li><li><a href='#limites'>Limites connues</a></li></ol></div>

<h2 id='lire'>1. Lire une paire en cinq questions</h2>
<p>Les mots communs sont en couleur ; les références ouvrent le verset. Exemple tiré au sort dans la plus grande
case :</p>
{LEGENDE}
{lecture(x0)}

<h2 id='tableau'>2. Le tableau général</h2>
{LEGENDE}
<p>Chaque paire est une case : sa <b>ligne</b> est sa forme, sa <b>colonne</b> sa composition. Dans chaque case : le
nombre de paires (cliquez pour ouvrir la fiche de la case et ses exemples), « ≥ ½ » la part des paires dont la partie
commune fait au moins la moitié du plus long texte, et vos réponses à l'aveugle dans cette case (vos « oui » sur vos
réponses tranchées, validations M-31 à M-50).</p>
{grille(cases, jug, len(rows))}

<h2 id='formes'>3. Les sept formes, avec des exemples</h2>
{LEGENDE}
<p>La forme dit <b>où</b> se trouve la partie commune. « x », « y », « z » : des parties communes ; « ▢ » : un trou (là où
les deux textes diffèrent). Un petit mot isolé (<bdi class='ar'>و</bdi>, <bdi class='ar'>مَا</bdi>…) ne compte comme
partie commune que s'il tient un bord.</p>
<dl class='defs'>{def_formes}</dl>
{g_formes}
<p>Chaque forme ci-dessous, avec ses compositions. Dans chaque composition : ses trous et natures les plus fréquents, vos
« oui », et {N_EX} paires tirées au sort (graine {GRAINE}).</p>
{''.join(formes)}

<h2 id='composition'>4. La composition</h2>
<p>La composition dit <b>de quoi</b> est faite la partie commune. Deux choses : <b>continue</b> (une seule partie
commune, d'un seul tenant) ou <b>discontinue</b> (plusieurs morceaux) ; et la taille de son plus long bloc :</p>
<dl class='defs'>{def_comp}</dl>
{g_comp}
<p>Pour un cadre ou une chaîne, chaque bord (x et y) est un mot ou un جزء :</p>
{g_xy}

<h2 id='trous'>5. Les trous</h2>
<p>Un trou est un endroit où les deux textes diffèrent ; il est lu des deux côtés à la fois :</p>
<dl class='defs'>{def_trous}</dl>
{t_trous}
<p class='small'>Un exemple de chaque sorte (cliquez) :</p>
{ex_trous}

<h2 id='natures'>6. Les natures</h2>
<p>La nature dit <b>ce qui change</b> dans un trou, mot par mot, avec les seules notions du document (forme, base,
racine). Cinq catégories, treize natures. Pour deux mots face à face (تشابه, اختلاف), la nature est la relation de leurs
bases, comme dans la <a href='typologie_mots.html'>typologie des mots</a> (M-103, M-105) ; ce qui change avant et après la
base (une lettre collée, un pronom, une terminaison) est détaillé là-bas, case par case. Sous chaque nature, une paire qui n'a que ce
changement (cliquez).</p>
{blocs}
{t_nat}

<h2 id='repetition'>7. La répétition</h2>
{section_repetition(rows, d, rng)}

<h2 id='entier'>8. Un texte tout entier dans l'autre</h2>
{section_entier(rows, d, rng)}

<h2 id='parties'>9. Les parties communes</h2>
{section_parties(rows, d)}

<h2 id='vues'>10. Les vues : ce qui est décidé, ce qui attend</h2>
{section_vues(o)}

<h2 id='mesures'>11. Mesures annexes</h2>
<details><summary>La part des mots identiques (une mesure, plus une frontière entre types)</summary>{t_q}</details>
<details><summary>D'où viennent les formes : l'ancien classement (A1 à A6, B, C, D ; colonne <code>type_ancien</code>)</summary>
{t_anc}</details>

<h2 id='limites'>12. Limites connues</h2>
<ul>
<li>Pour une paire croisée, les trous ne se lisent pas : ses natures viennent des opérations du comparateur, qui compte un
remplacement de plusieurs mots en ajouts et retraits.</li>
<li>Un mot sans racine (particule, pronom, nom propre) n'a pas de racine dans l'annotation : son remplacement est
« autre racine » ou « deux mots sans racine ».</li>
<li>La base coupe parfois en deux ce qui se lit comme un même mot (ة / ت devant un pronom ; <bdi class='ar'>لِلَّه</bdi>, M-52) : ces cas
comptent comme « autre base ».</li>
<li>La vue « variation » de la porte 3 garde son critère par anciens sous-types (A4, A5 ; M-50).</li>
</ul>
<p class='small'>Toutes les paires, leur type, leur partie commune et leur ancien type : <code>tables/typologie_{d}.csv</code>.
Description, pas d'interprétation.</p>"""
    return page(f"Typologie — {NOMS[d]}", corps)


def ecrire(d: str, sorties=SORTIES) -> None:
    rows = lire(d)
    o = TB.calculer()[0] if d == "souple" else None
    (sorties / f"typologie_{d}.html").write_text(page_typologie_unique(rows, d, o), encoding="utf-8")


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td>" + "".join(f"<td class='n'>{x['formes'][f]:,}</td>" for f in FM.FORMES) +
                   f"<td><a href='typologie_{d}.html'>typologie</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Typologie des متشابهات, par la forme (M-58)</h2>
<div class='wrap'><table><tr><th>découpage</th>{''.join(f'<th>{E(f)}</th>' for f in FM.FORMES)}<th></th></tr>{rows}</table></div>"""


def main() -> None:
    import sys
    from . import pages
    sys.stdout.reconfigure(encoding="utf-8")
    for d in ("souple", "aya"):
        if (SORTIES / "tables" / f"typologie_{d}.csv").exists():
            ecrire(d)
            print(f"typologie_{d}.html")
    pages.refaire_nav(SORTIES)


if __name__ == "__main__":
    main()

"""Page « Ce qui reste dehors » (M-128) : les textes qu'aucune porte ne prend, et leur lien le plus fort. Données : `dehors`."""

from __future__ import annotations

import collections
import csv
import json

from . import dehors as D
from . import portes as PO
from .chemins import SORTIES
from .pages import E, nb, page
from .pages_ensembles import STYLE, _ar, _pc
from .pages_moules import CSS, SCRIPT_JUGER

SENS = ("il est déjà dans la page <a href='repetitions.html'>Répétitions</a>", "tous ses mots, à la suite, dans un texte plus long",
        "deux mots pleins ou plus à la suite, les mêmes, et la moitié du texte au moins", "les mêmes constantes aux mêmes places ; les mots pleins changent",
        "comme la ligne 3, mais des mots sont seulement de même racine", "la suite commune tient moins de la moitié du texte, ou n'a que des mots très fréquents",
        "au moins deux mots pleins communs, loin l'un de l'autre ou en ordre inverse", "un mot plein commun, avec ou sans ses <bdi>حروف</bdi>",
        "aucun mot plein en commun avec un autre texte")
REPONSES = "validation_m129"                            # les réponses de l'auteur (`serveur.py`)
N_VUES = 6
LARGE = 5                                               # mots montrés autour du lien, quand le texte d'en face est long


def ref(r: str) -> str:
    s, v = r.split(":")
    return f"<a href='registre_souple_{int(s):03d}.html#v{v}'>{r}</a>"


def _colorer(t: D.Texte, places: tuple, vis: dict, couper: bool) -> str:
    """Le texte, ses mots du lien en couleur : même mot, même base, même racine, constante."""
    rang = {m.ref: i for i, m in enumerate(t.mots)}
    mots, tenus = [], []
    for n, m in enumerate(t.tous):
        i = rang.get(m.ref)
        if i is None or i not in vis:
            mots.append(E(m.forme))
            continue
        tenus.append(n)
        f, b = vis[i]
        cl = "k" if not t.plein[i] else "f" if f == m.forme else "cr" if b == t.base[i] else "cq"
        mots.append(f"<span class='{cl}'>{E(m.forme)}</span>")
    if couper and tenus and len(mots) > 24:
        a, b = max(0, min(tenus) - LARGE), min(len(mots), max(tenus) + LARGE + 1)
        return ("… " if a else "") + " ".join(mots[a:b]) + (" …" if b < len(mots) else "")
    return " ".join(mots)


def montrer(t: D.Texte, l: D.Lien, T: dict) -> str:
    o = T[l.autre]
    if len(l.a) == len(l.b):
        va = {i: (o.mots[j].forme, o.base[j]) for i, j in zip(l.a, l.b)}
        vb = {j: (t.mots[i].forme, t.base[i]) for i, j in zip(l.a, l.b)}
    else:
        va, vb = {i: ("", None) for i in l.a}, {j: ("", None) for j in l.b}
    return (f"<div class='pr'><div class='ar'>{_colorer(t, l.a, va, True)}</div><div class='ar'>{_colorer(o, l.b, vb, True)}</div>"
            f"<div class='small'>{ref(t.refs[0])} / {ref(o.refs[0])}</div></div>")


def couples(x: dict, T: dict, classe: int) -> list[tuple[D.Texte, D.Lien]]:
    """Les textes d'une classe, un couple une seule fois ; les liens qui tiennent les deux textes d'abord."""
    vu, out = set(), []
    for k in x["dehors"]:
        l, t = x["liens"][k], x["L"][k]
        c = frozenset((t.cle, l.autre))
        if l.classe == classe and c not in vu:
            vu.add(c)
            out.append((t, l))
    return sorted(out, key=lambda z: (not z[1].deux_cotes, -len(z[1].a), -min(z[1].part, z[1].part_autre)))


def _liste(x, T, classe) -> str:
    v = couples(x, T, classe)
    a, b = [z for z in v if z[1].deux_cotes], [z for z in v if not z[1].deux_cotes]
    out = f"<div class='deux'>{''.join(montrer(t, l, T) for t, l in a)}</div>"
    if b:
        out += (f"<details><summary>{nb(len(b))} autres : le lien tient la moitié du texte du dehors, mais pas de celui d'en face</summary>"
                f"<div class='deux'>{''.join(montrer(t, l, T) for t, l in b)}</div></details>")
    return out


def _simple(x, T, classe) -> str:
    return "".join(f"<div class='pr'><div class='ar'>{E(x['L'][k].cle if len(x['L'][k].tous) <= 30 else ' '.join(m.forme for m in x['L'][k].tous[:30]) + ' …')}</div>"
                   f"<div class='small'>{ref(x['L'][k].refs[0])}"
                   + (f" · au plus près : {_ar(' '.join(x['L'][k].mots[i].forme for i in x['liens'][k].a), 16)} ({ref(T[x['liens'][k].autre].refs[0])})" if x['liens'][k].a else "")
                   + "</div></div>" for k in x["dehors"] if x["liens"][k].classe == classe)


def page_dehors(o: dict) -> str:
    s, a = o["d"]["souple"], o["d"]["aya"]
    rs, ra, T = s["resume"], a["resume"], o["T"]["souple"]
    vs = o["versets"]
    cv = collections.Counter(c for c, _, _ in vs.values())
    nv = o["n_versets"]
    pv = sum(cv[i] for i in D.POSSIBLES)
    lig = "".join(f"<tr><td>{i + 1}</td><td>{'<b>' if i in D.POSSIBLES else ''}{E(c)}{'</b>' if i in D.POSSIBLES else ''}<br><span class='small'>{SENS[i]}</span></td>"
                  f"<td class='n'>{nb(rs['classes'][c])}</td><td class='n'>{_pc(rs['classes'][c] / rs['dehors'])}</td>"
                  f"<td class='n'>{nb(cv[i])}</td><td class='n'>{_pc(cv[i] / len(vs))}</td></tr>" for i, c in enumerate(D.CLASSES))
    dc = rs["deux_cotes"]
    listes = "".join(f"<h3>Classe {i + 1} · {E(D.CLASSES[i])} ({nb(rs['classes'][D.CLASSES[i]])} segments"
                     f"{'' if i == 3 else f', dont {nb(dc[D.CLASSES[i]])} où le lien tient la moitié des deux textes'})</h3>{_liste(s, T, i)}" for i in (3, 1, 2, 4))
    par_classe = "".join(
        f"<details><summary>{E(c)} : {nb(cv[i])} versets</summary><p class='liste'>{' · '.join(ref(v) for v, z in vs.items() if z[0] == i)}</p></details>"
        for i, c in enumerate(D.CLASSES) if cv[i])
    reste = "".join(f"<details><summary>{E(D.CLASSES[i])} : {nb(rs['classes'][D.CLASSES[i]])} segments</summary>{_simple(s, T, i)}</details>" for i in (5, 6, 7, 8))
    corps = f"""{STYLE}{CSS}
<h1>Ce qui reste dehors</h1>
<p>Les segments et les versets qui ne sont dans <b>aucune paire</b> : combien sont-ils, et ont-ils quand même un <bdi>تشابه</bdi> ? Chacun est
comparé à <b>tous</b> les autres textes du Coran, et rangé à son lien le plus fort. Rien n'entre dans le registre : c'est une description (M-128).</p>
<h2>1. Combien ?</h2>
<div class='wrap'><table><tr><th></th><th class='n'>en tout</th><th class='n'>dehors</th><th class='n'>part</th><th class='n'>part des mots du Coran</th></tr>
<tr><td>segments (textes différents)</td><td class='n'>{nb(rs['textes'])}</td><td class='n'>{nb(rs['dehors'])}</td><td class='n'>{_pc(rs['dehors'] / rs['textes'])}</td><td class='n'>{_pc(rs['mots_dehors'] / rs['mots'])}</td></tr>
<tr><td>versets pris entiers (textes différents)</td><td class='n'>{nb(ra['textes'])}</td><td class='n'>{nb(ra['dehors'])}</td><td class='n'>{_pc(ra['dehors'] / ra['textes'])}</td><td class='n'>{_pc(ra['mots_dehors'] / ra['mots'])}</td></tr>
<tr><td><b>versets entièrement dehors</b> : ni le verset, ni un de ses segments</td><td class='n'>{nb(nv)}</td><td class='n'><b>{nb(len(vs))}</b></td><td class='n'>{_pc(len(vs) / nv)}</td><td class='n'>—</td></tr></table></div>
<p>Beaucoup sont courts : {nb(rs['courts'])} des {nb(rs['dehors'])} segments ({_pc(rs['courts'] / rs['dehors'])}) ont moins de 4 mots.</p>
<h2>2. Ont-ils un <bdi>تشابه</bdi> ?</h2>
<p>Neuf classes, du lien le plus fort au plus faible ; chaque texte est dans une seule. En gras : à regarder comme un <bdi>تشابه</bdi> possible.
Pour un verset, on prend le meilleur lien, le sien ou celui d'un de ses segments.</p>
<div class='wrap'><table><tr><th></th><th>son lien le plus fort</th><th class='n'>segments</th><th class='n'>part</th><th class='n'>versets entièrement dehors</th><th class='n'>part</th></tr>{lig}</table></div>
<p><b>{nb(rs['possibles'])} segments</b> ({_pc(rs['possibles'] / rs['dehors'])}) et <b>{nb(pv)} versets entièrement dehors</b> ({_pc(pv / len(vs))}) ont un <bdi>تشابه</bdi> possible.
« Possible » n'est pas un jugement : c'est à vous de dire lesquels sont vrais.</p>
<h2>3. Pourquoi les portes les laissent</h2>
<p>Une porte demande en général 4 mots communs comptés, ou la moitié du plus long texte. Ici le lien est réel mais <b>petit</b> : deux ou trois mots, souvent
face à un texte bien plus long. Le moule (classe 4) leur échappe pour une autre raison : ce qu'il a de commun, ce sont des <bdi>حروف</bdi> et des mots
sans racine, que les portes ne comptent presque pas. Quelques-uns (35:20 / 35:21) sont sortis des paires par votre décision sur les
<a href='structures_huruf.html'>structures de <bdi>حروف</bdi></a> (M-113).</p>
<h2>4. Les <bdi>تشابه</bdi> possibles, un par un</h2>
<p class='small'>Dans les paires : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> · <span class='k'>constante</span>.
Chaque texte est montré avec un seul autre, son plus proche ; un texte long est coupé autour du lien.</p>
<p><a href='dehors_juger.html'><b>Juger les moules et les segments tout entiers ailleurs</b></a> (classes 4 et 2).</p>
{listes}
<h2>5. Les autres segments du dehors</h2>
{reste}
<h2>6. Les {nb(len(vs))} versets entièrement dehors</h2>
{par_classe}
<p class='small'>Ce que cette page ne regarde pas : la rime et le <bdi>وزن</bdi> (l'étude ne travaille que sur la forme et la racine). Tables :
<code>tables/dehors_souple.csv</code>, <code>tables/dehors_aya.csv</code>, <code>tables/dehors_versets.csv</code>.</p>"""
    return page("Ce qui reste dehors", corps)


def _question(sig: str, titre: str, combien: str, lignes: list[str], nom: str) -> str:
    plus = f"<details><summary class='small'>{'un autre texte' if len(lignes) == N_VUES + 1 else f'les {len(lignes) - N_VUES} autres textes'}</summary>{''.join(lignes[N_VUES:])}</details>" if len(lignes) > N_VUES else ""
    choix = "".join(f"<label><input type='radio' name='{nom}' value='{v}'> {v}</label>" for v in ("oui", "non", "incertain"))
    return (f"<div class='juge' data-k='{E(sig)}' data-t='{E(titre)}'><div>{_ar(titre, 22)} <span class='small'>— {combien}</span></div>"
            f"{''.join(lignes[:N_VUES])}{plus}<div class='rep'><b>Votre réponse, pour tous ces textes :</b> {choix}<input class='com' placeholder='commentaire (facultatif)'></div></div>")


def _ligne(t: D.Texte, places, vis: dict, dehors: bool) -> str:
    return (f"<div class='lg'><div class='ar'>{_colorer(t, tuple(places), vis, True)}</div>"
            f"<div class='small'>{' · '.join(ref(r) for r in t.refs[:4])}{' …' if len(t.refs) > 4 else ''}{' · dehors' if dehors else ''}</div></div>")


def vis_a_vis(t: D.Texte, places: dict, autres: list[tuple]) -> dict:
    """Ce que chaque place du texte a en face : la même forme si un des autres l'a, sinon une autre forme de même base."""
    out = {}
    for i, z in places.items():
        face = [a.mots[p[z]].forme for a, p in autres if a.base[p[z]] == t.base[i]]
        if face:
            out[i] = (t.mots[i].forme if t.mots[i].forme in face else face[0], t.base[i])
        elif not t.plein[i]:
            out[i] = ("", t.base[i])
    return out


def signature(c: tuple) -> str:
    """Le moule ou le segment comme clé stable, pour garder les réponses d'un calcul à l'autre."""
    return " ".join("▢" if m == "▢" else ":".join("".join(z) if isinstance(z, tuple) else str(z) for z in m) for m in c)


def page_juger(o: dict) -> str:
    x = o["d"]["souple"]
    L, li = x["L"], x["liens"]
    moules, entiers = D.a_juger(x)
    q1, q2 = [], []
    for n, (m, ks) in enumerate(moules):
        t0 = L[ks[0]]
        titre = " ".join("▢" if p else w.forme for w, p in zip(t0.mots, t0.plein))
        lg = []
        for k in ks:
            t, r = L[k], {i: i for i in range(len(L[k].mots))}
            vis = vis_a_vis(t, r, [(L[j], r) for j in ks if j != k])      # un mot plein : en couleur si un autre texte du moule l'a à cette place
            lg.append(_ligne(t, vis, vis, k in li))
        q1.append(_question("moule " + signature(m), titre, f"{nb(len(ks))} textes, dont {nb(sum(k in li for k in ks))} dehors", lg, f"m{n}"))
    for n, (b, ks, ou) in enumerate(entiers):
        t0 = L[ks[0]]
        r = {z: z for z in range(len(b))}
        tous = [(k, 0) for k in ks] + ou                                  # (texte, place où le segment y commence)
        lg = []
        for n_, (k, d) in enumerate(tous):
            face = [(L[j], {z: e + z for z in r}) for j, e in (tous[1:] if n_ == 0 else tous[:1])]
            vis = vis_a_vis(L[k], {d + z: z for z in r}, face)
            lg.append(_ligne(L[k], vis, vis, k in li))
        q2.append(_question("entier " + signature(b), t0.cle, f"dans {nb(len(ou))} autre{'s' if len(ou) > 1 else ''} texte{'s' if len(ou) > 1 else ''}"
                            if ou else f"{nb(len(ks))} textes de mêmes mots", lg, f"e{n}"))
    corps = f"""{STYLE}{CSS}<style>.lg{{padding:2px 0}}.lg .ar{{font-size:20px;line-height:1.8}}.juge{{padding:12px 0}}</style>
<h1>Ce qui reste dehors : à juger</h1>
<p>Pour chaque question : <b>ces textes sont-ils de vrais <bdi>متشابهات</bdi> ?</b> « oui » fera entrer dans le registre les textes marqués « dehors », avec
ceux qui sont montrés sous la même question ; « non » et « incertain » les laissent dehors. Si un seul texte ne va pas, dites-le dans le commentaire.</p>
<p>Les réponses s'enregistrent seules ; vous pouvez vous arrêter quand vous voulez. Rien n'entre avant que vous me le disiez.</p>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='k'>constante</span>. « dehors » : ce texte n'est dans aucune paire.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
<h2>1. Le même moule : {nb(len(q1))} questions</h2>
<p>Les constantes sont les mêmes, aux mêmes places ; {_ar("▢")} est la place d'un mot plein. Les moules les plus répandus d'abord.</p>
{''.join(q1)}
<h2>2. Un segment tout entier dans un autre texte : {nb(len(q2))} questions</h2>
<p>Tous les mots du segment, à la suite, sont dans un texte plus long, à un pronom ou une lettre près. Les plus longs d'abord.</p>
{''.join(q2)}
{SCRIPT_JUGER % (REPONSES, "questions jugées")}"""
    return page("Ce qui reste dehors : à juger", corps)


AUTRES = "validation_m139"
FORT = 0.5                                              # la suite tient la moitié des mots pleins, des deux côtés
SECTIONS = (("moule", "Le même moule", "Les mêmes constantes aux mêmes places. Deux de ces moules ont déjà reçu un « non », à cause d'un texte du dehors, qui n'est plus montré : "
             "la question ne porte que sur les textes déjà au registre."),
            ("suite", "La même suite de mots", "Un segment qui n'est dans aucune paire, et ceux qui ont la même suite de mots, à un pronom ou une lettre près."),
            ("racines", "La même suite, par les racines", "La même chose, mais un mot au moins n'a en commun que sa racine."),
            ("entier", "Un segment tout entier dans un autre", "Les deux textes sont déjà au registre, chacun dans d'autres paires, mais jamais l'un en face de l'autre. "
             "Quand il n'y a qu'un mot plein et ses <bdi>حروف</bdi>, c'est une formule : elle n'est pas demandée."))


def places_vues(L: list, q: D.Question, n: int) -> dict:
    """Les mots de la suite dans le n-ième texte montré, chacun face au même élément du premier texte (ou du second, pour le premier)."""
    k, pl = q.textes[n]
    j, pj = q.textes[1 if n == 0 else 0]
    return {i: (L[j].mots[pj[z]].forme, L[j].base[pj[z]]) for z, i in pl.items() if not L[k].plein[i] or L[k].rac[i] == L[j].rac[pj[z]]}


def questions(o: dict) -> list[D.Question]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / "fiches_souple.csv", encoding="utf-8-sig", newline="") as f:
        paires = {frozenset((x["texte_a"], x["texte_b"])) for x in csv.DictReader(f)}
    juges = {x["question"]: x["v"] for x in json.loads(PO.JUGEMENTS.read_text(encoding="utf-8"))}
    faites = {x["question"] for x in json.loads(PO.AUTRES.read_text(encoding="utf-8"))}            # M-140 : déjà jugées, déjà appliquées
    return [q for q in D.autres(o["d"]["souple"], paires, juges, signature) if f"{q.sorte} {signature(q.cle)}" not in faites]


def page_autres(o: dict, qs: list[D.Question]) -> str:
    x = o["d"]["souple"]
    L, hors = x["L"], set(x["dehors"])
    blocs, n = [], 0
    for s, titre, phrase in SECTIONS:
        fort, faible = [], []
        for q in (q for q in qs if q.sorte == s):
            k0, p0 = q.textes[0]
            t = " ".join("▢" if s == "moule" and L[k0].plein[i] else L[k0].mots[i].forme for i in sorted(p0.values()))
            lg = [_ligne(L[k], (), places_vues(L, q, m), k in hors) for m, (k, _) in enumerate(q.textes)]
            (fort if q.part >= FORT else faible).append(_question(f"{s} {signature(q.cle)}", t, f"{nb(len(q.textes))} textes", lg, f"a{n}"))
            n += 1
        if not fort and not faible:
            continue
        reste = (f"<details><summary>{nb(len(faible))} questions plus faibles : la partie commune tient moins de la moitié d'un des deux textes</summary>{''.join(faible)}</details>"
                 if faible else "")
        blocs.append(f"<h2 id='{s}'>{len(blocs) + 1}. {titre} : {nb(len(fort) + len(faible))} questions</h2><p>{phrase}</p>{''.join(fort)}{reste}")
    forts = sum(q.part >= FORT for q in qs)
    faites = json.loads(PO.AUTRES.read_text(encoding="utf-8"))
    bilan = (f"<p><b>Vos {nb(len(faites))} réponses sont appliquées (M-140)</b> : {nb(sum(len(x['paires']) for x in faites))} paires sont entrées dans le registre. "
             f"Il ne reste que les questions les plus faibles : vous pouvez les laisser.</p>" if faites and not forts else "")
    corps = f"""{STYLE}{CSS}<style>.lg{{padding:2px 0}}.lg .ar{{font-size:20px;line-height:1.8}}.juge{{padding:12px 0}}</style>
<h1>D'autres <bdi>متشابهات</bdi> : à juger</h1>
<p>Ce qui se ressemble encore, sans être en paire (M-139). Pour chaque question : <b>ces textes sont-ils de vrais <bdi>متشابهات</bdi> ?</b></p>
<ul><li><b>oui</b> : le premier texte (et tous ceux qui sont marqués « dehors ») entre dans le registre, en face de chacun des autres ;</li><li><b>non</b>, <b>incertain</b> ou pas de réponse : rien n'entre.</li></ul>
{bilan}
<p>{nb(len(qs))} questions, les plus ressemblantes d'abord dans chaque partie. {f'{nb(forts)} sont montrées ; les' if forts else 'Les'} plus faibles sont repliées à la fin de chaque partie.
Rien n'entre avant que vous me le disiez.</p>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> · <span class='k'>constante</span>. « dehors » : ce texte n'est dans aucune paire.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
{''.join(blocs)}
{SCRIPT_JUGER % (AUTRES, "questions jugées")}"""
    return page("D'autres متشابهات : à juger", corps)


def main() -> None:
    o = D.calculer()
    for d, x in o["d"].items():
        with open(SORTIES / "tables" / f"dehors_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
            w = csv.writer(g)
            w.writerow(["refs", "texte", "classe", "lien", "part_tenue", "part_tenue_autre", "mots_tres_frequents", "mots_tenus", "refs_autre", "autre"])
            for k in x["dehors"]:
                t, l = x["L"][k], x["liens"][k]
                w.writerow([" ".join(t.refs), t.cle, D.CLASSES[l.classe], D.LIENS[l.niveau], round(l.part, 3), round(l.part_autre, 3), l.frequents,
                            " ".join(t.mots[i].forme for i in l.a), " ".join(o["T"][d][l.autre].refs) if l.autre else "", l.autre])
    with open(SORTIES / "tables" / "dehors_versets.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["verset", "classe", "lu_en"])
        w.writerows([v, D.CLASSES[c], "verset" if d == "aya" else "segment"] for v, (c, d, _) in o["versets"].items())
    res = {**{d: x["resume"] for d, x in o["d"].items()}, "versets_entierement_dehors": len(o["versets"]), "versets": o["n_versets"],
           "classes_versets": dict(collections.Counter(D.CLASSES[c] for c, _, _ in o["versets"].values()))}
    (SORTIES / "tables" / "dehors.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "dehors.html").write_text(page_dehors(o), encoding="utf-8")
    (SORTIES / "dehors_juger.html").write_text(page_juger(o), encoding="utf-8")
    qs = questions(o)
    (SORTIES / "dehors_autres.html").write_text(page_autres(o, qs), encoding="utf-8")
    print("autres :", dict(collections.Counter((q.sorte, q.part >= FORT) for q in qs)))
    print(json.dumps(res, ensure_ascii=False))

"""Page de l'étape 6 : les remplacements de mots et leurs classes, en تكرارات sur le Coran entier (JOURNAL M-30, M-40)."""

from __future__ import annotations

import collections

from . import classes as CL
from .pages import E, NOMS, barres, page
from .recensement import Recensement

LECTURES = ("une fois", "une seule sourate", "se remplacent")


def page_classes(r: Recensement, t: CL.Etage6, params: dict) -> str:
    s = CL.resume(t)
    pr = params["regles"]
    st = collections.Counter(c.statut for c in t.couples)
    g1 = barres(list(LECTURES), [("couples de mots", [st[x] for x in LECTURES], "var(--s1)"),
                                 ("dont au-delà du hasard", [sum(c.marque_hasard for c in t.couples if c.statut == x) for x in LECTURES], "var(--grey)")],
                "Couples de mots qui se remplacent (tout le Coran)")
    tailles = collections.Counter(min(len(c), 10) for c in t.classes)
    g2 = barres(["2", "3", "4", "5", "6–9", "10 +"],
                [("classes", [tailles[2], tailles[3], tailles[4], tailles[5], sum(tailles[k] for k in range(6, 10)), tailles[10]], "var(--s3)")],
                "Taille des classes")
    forts = sorted([c for c in t.couples if c.statut == "se remplacent"], key=lambda c: (-c.s_a, -c.sourates, c.a))
    par_mot = collections.defaultdict(list)
    for c in forts:
        par_mot[c.a].append(c)
        par_mot[c.b].append(c)
    blocs = ""
    for k, cl in enumerate(t.classes, 1):
        cs = sorted({id(c): c for w in cl for c in par_mot[w]}.values(), key=lambda c: -c.s_a)
        detail = " ; ".join(f"{c.a} / {c.b} ({c.s_a})" for c in cs[:8]) + (" …" if len(cs) > 8 else "")
        blocs += (f"<tr><td class='n'>{k}</td><td class='n'>{len(cl)}</td><td class='ar' style='font-size:17px'>{E(' · '.join(cl))}</td>"
                  f"<td class='ar' style='font-size:15px'>{E(detail)}</td></tr>")
    rows = "".join(
        f"<tr><td class='ar' style='font-size:17px'>{E(c.a)} / {E(c.b)}</td><td class='n'>{c.s_a}</td><td class='n'>{c.sourates}</td>"
        f"<td class='n'>{100 * c.part_a:.0f} % · {100 * c.part_b:.0f} %</td>"
        f"<td class='small'>{'au-delà du hasard' if c.marque_hasard else ''}</td><td class='small'>{E(' ; '.join(c.exemples))}</td></tr>"
        for c in forts[:600])
    corps = f"""
<h1>Remplacements de mots et classes — {NOMS[r.decoupage]}</h1>
<p>Étape 6, comptée sur le Coran entier (M-30 bis, M-40). Un <b>remplacement</b> est une paire de textes presque
identiques dont la seule différence est un mot remplacé par un autre ; chaque paire de textes compte une fois. Pour
chaque couple de mots : le nombre de paires de textes où ils se remplacent, dans combien de sourates, et la part que ce
couple représente parmi tous les remplacements de chacun des deux mots. Lecture : « se remplacent » à partir de
{pr['classes_paires_min']} paires de textes dans au moins {pr['classes_sourates_min']} sourates ; sinon « une fois » ou « une
seule sourate ». Une <b>classe</b> réunit les mots reliés de proche en proche par des couples qui se remplacent. Le hasard
(mots rebattus, chaque mot gardant son nombre de remplacements) n'est qu'une marque. Les classes viennent du texte seul :
aucune étiquette de grammaire n'y entre ; elles ne disent pas ce que les mots signifient.</p>
<p>{s['remplacements']:,} remplacements ; {s['couples']:,} couples de mots : {st['se remplacent']} « se remplacent »,
{st['une seule sourate']} dans une seule sourate, {st['une fois']:,} une seule fois ; {s['marque_hasard']} portent la marque du
hasard. <b>{s['classes']}</b> classes ({s['mots_dans_les_classes']} mots ; la plus grande en a {s['plus_grande_classe']}) ; avec les
seuls couples marqués : {s['classes_marque_hasard']} classes ({s['mots_dans_les_classes_marque_hasard']} mots).</p>
{g1}{g2}
<h2>Les classes</h2>
<div class='wrap'><table><tr><th>n°</th><th>mots</th><th>classe</th><th>couples (paires de textes)</th></tr>{blocs}</table></div>
<h2>Les couples qui se remplacent</h2>
<div class='wrap'><table><tr><th>couple</th><th>paires de textes</th><th>sourates</th><th>part parmi les remplacements de chaque mot</th>
<th>marque</th><th>exemples (références des deux textes)</th></tr>{rows}</table></div>
<p class='small'>Tous les couples sont dans <code>tables/classes_{r.decoupage}.csv</code>.</p>"""
    return page(f"Classes — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['remplacements']:,}</td><td class='n'>{x['statuts'].get('se remplacent', 0)}</td>"
                   f"<td class='n'>{x['classes']}</td><td class='n'>{x['plus_grande_classe']}</td>"
                   f"<td><a href='classes_{d}.html'>classes</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Étape 6 : remplacements de mots et classes (M-30, en تكرارات M-40)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>remplacements</th><th>couples qui se remplacent</th><th>classes</th>
<th>la plus grande</th><th></th></tr>{rows}</table></div>"""

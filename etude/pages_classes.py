"""Page de l'étape 6 : les classes de substitution (JOURNAL M-30)."""

from __future__ import annotations

import collections

from . import classes as CL
from .pages import E, NOMS, barres, page
from .recensement import Recensement

STATUTS = ("pas assez de cas", "observé", "au-dessus du hasard", "confirmé")


def page_classes(r: Recensement, t: CL.Etage6) -> str:
    s = CL.resume(t)
    st = collections.Counter(c.statut for c in t.couples)
    g1 = barres(list(STATUTS), [("couples de mots", [st[x] for x in STATUTS], "var(--s1)")], "Couples de mots qui se remplacent : statut")
    tailles = collections.Counter(min(len(c), 10) for c in t.classes)
    blocs_a = "".join(f"<tr><td class='n'>{len(cl)}</td><td class='ar' style='font-size:17px'>{E(' · '.join(cl))}</td></tr>"
                      for cl in t.classes_a)
    g2 = barres(["2", "3", "4", "5", "6–9", "10 +"],
                [("classes", [tailles[2], tailles[3], tailles[4], tailles[5], sum(tailles[k] for k in range(6, 10)), tailles[10]], "var(--s3)")],
                "Taille des classes (couples confirmés)")
    conf = [c for c in t.couples if c.statut == "confirmé"]
    ex = collections.defaultdict(list)
    for c in conf:
        ex[c.a].append(c)
        ex[c.b].append(c)
    blocs = ""
    for k, cl in enumerate(t.classes, 1):
        refs = []
        for w in cl:
            for c in ex[w]:
                refs += [f"{c.a} / {c.b} : {x}" for x in c.exemples[:2]]
        exemples = "<br>".join(E(x) for x in list(dict.fromkeys(refs))[:4])
        blocs += (f"<tr><td class='n'>{k}</td><td class='n'>{len(cl)}</td><td class='ar' style='font-size:17px'>{E(' · '.join(cl))}</td>"
                  f"<td class='small'><bdi class='ar'>{exemples}</bdi></td></tr>")
    corps = f"""
<h1>Classes de substitution — {NOMS[r.decoupage]}</h1>
<p>Étape 6 (M-30 bis). Un <b>remplacement</b> est une paire de textes presque identiques dont la seule différence est un
mot remplacé par un autre. Deux mots se remplacent si le nombre de paires de textes où ils se remplacent dépasse ce que
donnent les mêmes mots rebattus au hasard (chaque mot gardant son nombre de remplacements). Chaque remplacement compte une
seule fois. On cherche sur la moitié A des sourates, on confirme sur la moitié B sans réutiliser une paire de textes de
A. (Un premier calcul, par cases de cadres, comptait le même remplacement plusieurs fois : il est remplacé, M-30.) Une classe est un ensemble de mots reliés de proche en proche par des couples
confirmés. Les classes viennent du texte seul : aucune étiquette de grammaire n'y entre. Elles ne disent pas ce que les
mots signifient.</p>
<p>{s['remplacements_A']:,} remplacements dans la moitié A, {s['remplacements_B']:,} nouveaux dans la moitié B ; {s['couples']:,} couples de mots :
{st['confirmé']} confirmés, {st['au-dessus du hasard']} au-dessus du hasard sans confirmation, {st['observé']:,} observés,
{st['pas assez de cas']:,} sans assez de cas. <b>{s['classes']}</b> classes ({s['mots_dans_les_classes']} mots ; la plus grande en a
{s['plus_grande_classe']}) ; sans la confirmation sur B : {s['classes_A']} classes ({s['mots_dans_les_classes_A']} mots).</p>
{g1}{g2}
<h2>Les classes</h2>
<div class='wrap'><table><tr><th>n°</th><th>mots</th><th>classe</th><th>exemples (mots, références des deux textes)</th></tr>{blocs}</table></div>
<h2>Classes sans la confirmation sur B (couples au-dessus du hasard sur A)</h2>
<div class='wrap'><table><tr><th>mots</th><th>classe</th></tr>{blocs_a}</table></div>
<p class='small'>Tous les couples sont dans <code>tables/classes_{r.decoupage}.csv</code>.</p>"""
    return page(f"Classes — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['statuts'].get('confirmé', 0)}</td><td class='n'>{x['classes']}</td>"
                   f"<td class='n'>{x['plus_grande_classe']}</td><td><a href='classes_{d}.html'>classes</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Étape 6 : classes de substitution (M-30)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>couples confirmés</th><th>classes</th><th>la plus grande</th><th></th></tr>{rows}</table></div>"""

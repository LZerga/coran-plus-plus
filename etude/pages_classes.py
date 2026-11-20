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
        places = []
        for w in cl:
            for c in ex[w]:
                places += c.places
        places = list(dict.fromkeys(places))[:4]
        exemples = "<br>".join(E(p.split(" | ", 1)[1]) for p in places)
        blocs += (f"<tr><td class='n'>{k}</td><td class='n'>{len(cl)}</td><td class='ar' style='font-size:17px'>{E(' · '.join(cl))}</td>"
                  f"<td class='small'><bdi class='ar'>{exemples}</bdi></td></tr>")
    corps = f"""
<h1>Classes de substitution — {NOMS[r.decoupage]}</h1>
<p style='color:var(--s2)'><b>Premier calcul, artefact (journal M-30)</b> : un même remplacement est compté dans plusieurs places
quand des cadres se chevauchent ; les comptes ci-dessous sont gonflés et la grande classe en vient. À refaire (M-30 bis).</p>
<p>Étape 6 (M-30). Deux mots se remplacent s'ils occupent les mêmes places (une place est une case d'un cadre des lots 3
et 4) plus souvent que leurs fréquences ne le prévoient. Les places sont faites sur la moitié A des sourates pour
chercher, sur la moitié B pour confirmer. Une classe est un ensemble de mots reliés de proche en proche par des couples
confirmés. Les classes viennent du texte seul : aucune étiquette de grammaire n'y entre. Elles ne disent pas ce que les
mots signifient.</p>
<p>{s['places_A']:,} places et {s['mots_A']:,} mots dans la moitié A ; {s['couples']:,} couples de mots qui partagent au moins une place :
{st['confirmé']} confirmés, {st['au-dessus du hasard']} au-dessus du hasard sans confirmation, {st['observé']:,} observés,
{st['pas assez de cas']:,} sans assez de cas. <b>{s['classes']}</b> classes ({s['mots_dans_les_classes']} mots ; la plus grande en a
{s['plus_grande_classe']}).</p>
{g1}{g2}
<h2>Les classes</h2>
<div class='wrap'><table><tr><th>n°</th><th>mots</th><th>classe</th><th>exemples de places partagées (cadre | case)</th></tr>{blocs}</table></div>
<p class='small'>Tous les couples sont dans <code>tables/classes_{r.decoupage}.csv</code>.</p>"""
    return page(f"Classes — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict) -> str:
    rows = "".join(f"<tr><td>{NOMS[d]}</td><td class='n'>{x['statuts'].get('confirmé', 0)}</td><td class='n'>{x['classes']}</td>"
                   f"<td class='n'>{x['plus_grande_classe']}</td><td><a href='classes_{d}.html'>classes</a></td></tr>" for d, x in res.items())
    return f"""
<h2>Étape 6 : classes de substitution (M-30)</h2>
<div class='wrap'><table><tr><th>découpage</th><th>couples confirmés</th><th>classes</th><th>la plus grande</th><th></th></tr>{rows}</table></div>"""

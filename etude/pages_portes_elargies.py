"""Page de M-45 : relation entre les portes par formes, bases, racines ; M-03 revue."""

from __future__ import annotations

from .pages import E, barres, page as _page
from .pages_couverture import _exemples

RELS = ["déjà reliés de proche en proche", "réunit deux ensembles", "ajoute un texte sans paire"]


def page(out: dict) -> str:
    rel, co, inc = out["relation"], out["courts"], out["inclusion"]
    g1 = barres(["par bases", "par racines"],
                [(r, [rel[p].get(r, 0) for p in ("bases", "racines")], col)
                 for r, col in zip(RELS, ("var(--grey)", "var(--s1)", "var(--s3)"))],
                "Ce que font les paires des portes élargies au réseau des variations par formes")
    crit = list(co["reel"])
    g2 = barres([c.split(") ")[0] + ")" for c in crit],
                [("texte réel", [co["reel"][c] for c in crit], "var(--s1)"),
                 ("texte mélangé (moyenne de 3)", [co["hasard"][c] for c in crit], "var(--grey)")],
                "Paires de textes courts (2 ou 3 cases) à une seule zone : réel et hasard",
                notes=["tous", "1 mot rare identique", "2 mots à la suite"])
    lig = "".join(f"<tr><td>{E(c)}</td><td class='n'>{co['reel'][c]}</td><td class='n'>{co['hasard'][c]:.1f}</td>"
                  f"<td class='n'>{100 * co['hasard'][c] / co['reel'][c]:.0f} %</td></tr>" for c in crit)
    rl = "".join(f"<tr><td>par {E(p)}</td><td class='n'>{rel[p]['paires']}</td>"
                 + "".join(f"<td class='n'>{rel[p].get(r, 0)}</td>" for r in RELS)
                 + f"<td class='n'>{rel[p]['textes_nouveaux']}</td></tr>" for p in ("bases", "racines"))
    corps = f"""
<h1>Portes élargies et textes courts (M-45)</h1>
<p>Deux questions de l'auteur. (1) Si l'on ouvre des portes « par bases » et « par racines », comment leurs paires se
rattachent-elles aux paires par formes ? (2) Faut-il revoir M-03, qui tient hors des paires les textes de 3 cases et
moins ? Segments souples, Coran entier ; description, le hasard en marque. Code {E(out['code'])}, {E(out['date'])}.</p>
<h2>1. Les paires par bases et par racines dans le réseau</h2>
<p>Les paires qui n'atteignent la moitié des mots alignés que grâce aux mots de même base (une lettre ou un pronom),
puis seulement grâce aux mots de même racine. Pour chacune : ses deux textes étaient-ils déjà reliés par les variations
par formes (directement ou de proche en proche), la paire réunit-elle deux ensembles jusque-là séparés, ou ajoute-t-elle
un texte qui n'avait aucune paire ? (Les racines sont ajoutées après les bases, comme une échelle.)</p>
{g1}
<div class='wrap'><table><tr><th>porte</th><th>paires</th><th>déjà reliés</th><th>réunit deux ensembles</th>
<th>ajoute un texte sans paire</th><th>textes nouveaux</th></tr>{rl}</table></div>
<details><summary class='small'>Exemples : par bases</summary>{_exemples(out['exemples_relation']['bases'], '')}</details>
<details><summary class='small'>Exemples : par racines</summary>{_exemples(out['exemples_relation']['racines'], '')}</details>
<h2>2. M-03 revue : les textes courts face au hasard</h2>
<p>M-03 avait montré qu'à 2 ou 3 cases, un texte aux mots mélangés donne autant de « variations » que le texte réel.
C'est encore vrai si l'on prend toutes les paires (critère a). Mais si l'on demande qu'un mot identique soit un mot
non surveillé (b), ou que deux mots identiques se suivent avec un mot non surveillé (c), le hasard n'en fait presque
plus :</p>
{g2}
<div class='wrap'><table><tr><th>critère</th><th>texte réel</th><th>hasard (moyenne)</th><th>hasard / réel</th></tr>{lig}</table></div>
<p>Exemples du critère (b), les plus répétés :</p>
{_exemples(co['exemples_b'], '')}
<p>Inclusion : {inc['textes']} textes de 3 cases (avec un mot non surveillé) sont contenus tels quels dans un texte plus
long ({inc['paires']} couples) ; ils relèvent de la formule (M-43), pas des paires de variation.</p>
<p class='small'>Données : <code>tables/portes_elargies.json</code> (calcul : <code>python -m etude.calcul_portes_elargies</code>).</p>"""
    return _page("Portes élargies", corps)

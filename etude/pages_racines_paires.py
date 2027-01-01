"""Page « Les racines dans les paires » (M-121), moteur 2 : les صيغ face à face. Aucun chiffre du moteur 1."""

from __future__ import annotations

from . import couleurs as CL
from . import racines_paires as RP
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc


def _ecartes(s: dict) -> str:
    """M-122 : le comparateur ne les dit plus « même base » ; la phrase ne revient que si un cas nouveau apparaît."""
    if not s["ecartes"]:
        return ""
    return (f"\n{nb(len(s['ecartes']))} autres sont écartés : la base s'écrit pareil, mais un seul des deux mots porte la racine ("
            + " ; ".join(f"{_ar(a)} / {_ar(b)}" for a, b in sorted({(x[0], x[1]) for x in s["ecartes"]})) + ").")


def fiche(R: RP.RacineP) -> str:
    lig = "".join(
        f"<tr><td>{RP.SORTES[f.sorte]}</td><td class='ar'>{_ar(f.a, 18)} / {_ar(f.b, 18)}</td><td class='n'>{nb(len(f.endroits))}</td>"
        f"<td class='n'>{nb(len(f.paires))}</td><td class='refs'>{E(' · '.join(f'{a} / {b}' for a, b in f.exemples))}</td></tr>"
        for f in R.faces[:RP.N_FACES])
    reste = (f"<p class='small'>… et {nb(len(R.faces) - RP.N_FACES)} autres face-à-face (table <code>racines_paires.csv</code>).</p>"
             if len(R.faces) > RP.N_FACES else "")
    ex = ""
    for f in R.faces[:RP.N_COULEUR]:
        ca, cb = CL.lire(f.vue["couleurs"])
        ex += (f"<div class='pr'><div class='ar'>{CL.html(f.vue['texte_a'].split(), ca)}</div><div class='ar'>"
               f"{CL.html(f.vue['texte_b'].split(), cb)}</div><div class='small'>{E(f.vue['refs_a'].split()[0])} / "
               f"{E(f.vue['refs_b'].split()[0])}</div></div>")
    return f"""<details class='fiche' id='r-{E(R.racine)}' data-t='{E(R.racine + ' ' + ' '.join(x for f in R.faces for x in (f.a, f.b)))}'><summary>{_ar(R.racine, 19)}
<span class='small'> — {nb(len(R.faces))} face-à-face, {nb(len(R.endroits))} endroits, {nb(len(R.paires))} paires</span></summary><div class='corps'>
<p>Dans les segments en paire, la racine est à {nb(R.presente)} endroits ; à {nb(len(R.endroits))} d'entre eux, une autre de ses
<bdi>صيغ</bdi> lui fait face au moins une fois. <a href='ensembles.html#r-{E(R.racine)}'>La racine dans tout le Coran</a>.</p>
<div class='wrap'><table><tr><th>sorte</th><th>صيغ face à face</th><th class='n'>endroits</th><th class='n'>paires</th><th>exemples</th></tr>{lig}</table></div>
{reste}{ex}</div></details>"""


def page_racines_paires(rs: dict[str, RP.RacineP], s: dict) -> str:
    ordre = sorted(rs.values(), key=lambda R: (-len(R.endroits), R.racine))
    lig = "".join(f"<tr><td>{RP.SORTES[k]}</td><td class='n'>{nb(v['faces'])}</td><td class='n'>{nb(v['endroits'])}</td>"
                  f"<td class='n'>{nb(v['paires'])}</td></tr>" for k, v in s["par_sorte"].items())
    pas = " · ".join(f"{_ar(r)} <span class='small'>{nb(v)}</span>" for r, v in s["pas_vues_varier"])
    corps = f"""{STYLE}
<h1>Les racines dans les paires : quelle صيغة en face de quelle autre</h1>
<p>Cette page ne regarde que les paires (segments souples). Quand deux textes se ressemblent, un mot peut avoir en face de lui
une autre <bdi>صيغة</bdi> de sa racine : c'est un <b>face-à-face</b>. Il est lu sur les couleurs du registre : orange, la même
base (une lettre, un pronom ou une terminaison change) ; violet, une autre base de la même racine. Pour une racine prise en elle-même, dans
tout le Coran : <a href='ensembles.html'>les racines dans le Coran</a>.</p>
<p><b>Deux comptes.</b> Les <b>paires</b> disent combien de fois on rencontre le face-à-face ; un passage qui revient souvent y
pèse beaucoup. Les <b>endroits</b> disent combien de mots différents du Coran s'y trouvent. Les dix racines aux paires les plus
nombreuses font {_pc(s['dix_part_paires'])} des paires, et {_pc(s['dix_part_endroits'])} des endroits. Les fiches sont rangées par endroits.</p>
<p><b>{nb(s['racines_en_substitution'])}</b> racines ont au moins un face-à-face, sur {nb(s['racines_presentes'])} racines présentes dans
les segments en paire.</p>
<div class='wrap'><table><tr><th>sorte</th><th class='n'>face-à-face différents</th><th class='n'>endroits</th><th class='n'>paires</th></tr>{lig}</table></div>
<p class='small'>« Paires » additionne les paires de chaque face-à-face. {nb(s['sans_racine'])} couples de même base sans racine
(<bdi class='ar-i'>عَلَيكُم</bdi> / <bdi class='ar-i'>عَلَيهم</bdi>) ne sont pas ici : ils n'ont pas de racine.{_ecartes(s)}</p>
<h2>Les fiches, une par racine</h2>
{CL.LEGENDE}
<p><input id='q' placeholder='chercher une racine ou une forme' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(R) for R in ordre)}
<h2>Pas vues varier dans les paires</h2>
<p>{nb(len(s['pas_vues_varier']))} racines sont dans des segments en paire sans qu'une autre de leurs <bdi>صيغ</bdi> leur fasse face.
{nb(len(s['hors_des_paires']))} autres ne sont dans aucun segment en paire. <b>Cela ne dit pas qu'elles ne varient pas</b> : les
paires ne l'ont pas montré.</p>
<details><summary>Les {nb(len(s['pas_vues_varier']))} racines présentes sans face-à-face (et leurs endroits dans les paires)</summary><p dir='rtl' class='liste'>{pas}</p></details>
<details><summary>Les {nb(len(s['hors_des_paires']))} racines hors de toute paire</summary><p dir='rtl' class='liste'>{' · '.join(_ar(r) for r in s['hors_des_paires'])}</p></details>
<p class='small'>Table : <code>tables/racines_paires.csv</code>.</p>
{CHERCHER}"""
    return page("Les racines dans les paires", corps)

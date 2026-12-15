"""Essai M-98 (mesure ; la règle « proche » est appliquée par défaut à la description, votre avis attendu) : le choix
des mots seuls dans l'alignement de la description.

Avant (`ordre_a`) : le comparateur lit les mots de A de gauche à droite, chacun prend son partenaire au passage.
Après (`proche`) : niveau par niveau (identique, même base, même racine), entre deux couples alignés, le plus grand
nombre de couples dans l'ordre ; à nombre égal, les plus près de la partie commune ; puis les couples qui croisent.

Pour chaque paire de la description (`tables/description_<d>.csv`, la liste des paires seulement), les couleurs sont
refaites des deux façons et comparées ; et, pour la porte, le nombre de zones avec chacun des deux alignements
(seulement une indication : la porte garde l'ancien).

`python -m etude.essai_m98` : `tables/essai_m98.json` et la page `essai_m98.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import couleurs as CL
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 98
N_EX = 6
SORTES = {   # ce qui change dans une paire
    "r": "un couple de même base ou de même racine",
    "s": "un mot seul partagé",
    "w": "une واو seule",
    "b": "une suite de mots identiques",
    "x": "la marque ⇄",
}
EXEMPLE_AUTEUR = ("2:62", "3:114")


def _sortes(ca: list[str]) -> dict[str, set]:
    """Les couples d'un texte, par sorte : (place, vis-à-vis[, code]) ; et les mots marqués ⇄."""
    out = {k: set() for k in SORTES}
    for i, t in enumerate(ca):
        k, j, code, _, marques = CL.analyser(t)
        if k is None or k == ".":
            continue
        out[k].add((i, j, code) if k == "r" else (i, j))
        if "x" in marques:
            out["x"].add(i)
    return out


def comparer(A, B, ordre: str) -> dict:
    """Les deux alignements d'une paire : couleurs avant et après, ce qui change, les zones de la porte."""
    from . import portes as PO
    ra, rp = P.compare(A, B, choix="ordre_a"), P.compare(A, B, choix="proche")
    avant, apres = CL.codes(A, B, res=ra, ordre=ordre), CL.codes(A, B, res=rp, ordre=ordre)
    change = set()
    for cote in (0, 1):
        sa, sp = _sortes(avant[cote]), _sortes(apres[cote])
        change |= {k for k in SORTES if sa[k] != sp[k]}
    nr = (sum(1 for _, c in ra.matches.values() if c in (1, 2, 3)), sum(1 for _, c in rp.matches.values() if c in (1, 2, 3)))
    nm = (len(ra.matches), len(rp.matches))
    return {"avant": avant, "apres": apres, "change": change, "nr": nr, "nm": nm,
            "zones": (len(PO.zones(ra)), len(PO.zones(rp)))}


def mesurer(d: str, r, ordre: str) -> tuple[dict, dict]:
    csv.field_size_limit(10 ** 9)
    idx = {" ".join(t.forms): t for t in r.textes}
    c = collections.Counter()
    exemples = collections.defaultdict(list)
    with open(SORTIES / "tables" / f"description_{d}.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
            m = comparer(A, B, ordre)
            c["paires"] += 1
            ex = {"id": x["id"], "texte_a": x["texte_a"], "refs_a": x["refs_a"], "texte_b": x["texte_b"],
                  "refs_b": x["refs_b"], "avant": CL.ecrire(*m["avant"]), "apres": CL.ecrire(*m["apres"])}
            if m["change"]:
                c["paires_changees"] += 1
            for k in m["change"]:
                c[f"change_{k}"] += 1
                exemples[k].append(ex)
            if "r" in m["change"]:
                c["r_gagne" if m["nr"][1] > m["nr"][0] else "r_perdu" if m["nr"][1] < m["nr"][0] else "r_deplace"] += 1
            c["couples_r_avant"] += m["nr"][0]
            c["couples_r_apres"] += m["nr"][1]
            c["alignes_avant"] += m["nm"][0]
            c["alignes_apres"] += m["nm"][1]
            za, zp = m["zones"]
            c["zones_moins" if zp < za else "zones_plus" if zp > za else "zones_egales"] += 1
            ra, rb = x["refs_a"].split(), x["refs_b"].split()
            if ra and rb and all(x == e or x.startswith(e + ":") for x, e in zip((ra[0], rb[0]), EXEMPLE_AUTEUR)):
                exemples["auteur"].append(ex)
    rnd = random.Random(GRAINE)
    tires = {k: (v if k == "auteur" else rnd.sample(v, min(N_EX, len(v)))) for k, v in sorted(exemples.items())}
    return dict(c), tires


def _paire(ex: dict, cle: str) -> str:
    ca, cb = CL.lire(ex[cle])
    a, b = ex["texte_a"].split(), ex["texte_b"].split()
    return f"<div class='ar'>{CL.html(a, ca)}</div><div class='ar'>{CL.html(b, cb)}</div>"


def _avant_apres(ex: dict) -> str:
    return (f"<div class='pr'><div class='aa'><div><div class='lab'>avant</div>{_paire(ex, 'avant')}</div>"
            f"<div><div class='lab'>après</div>{_paire(ex, 'apres')}</div></div>"
            f"<div class='pm'>{E(ex['refs_a'])} / {E(ex['refs_b'])} · <span class='pid'>{E(ex['id'])}</span></div></div>")


def page_essai(m: dict, ex: dict) -> str:
    s, v = m["souple"], m["aya"]

    def pc(x, n):
        return f"{100 * x / n:.1f} %" if n else "–"
    lignes = "".join(f"<tr><td>{E(nom)}</td><td class='n'>{nb(s.get('change_' + k, 0))}</td>"
                     f"<td class='n'>{nb(v.get('change_' + k, 0))}</td></tr>" for k, nom in SORTES.items())
    g1 = barres(["couple base/racine", "mot seul", "واو seule", "suite", "⇄"],
                [("segments souples", [s.get("change_" + k, 0) for k in SORTES], "var(--s1)"),
                 ("versets", [v.get("change_" + k, 0) for k in SORTES], "var(--grey)")],
                "Paires où quelque chose change, selon ce qui change")
    g2 = barres(["déplacé", "gagné", "perdu"],
                [("segments souples", [s.get(k, 0) for k in ("r_deplace", "r_gagne", "r_perdu")], "var(--s4)"),
                 ("versets", [v.get(k, 0) for k in ("r_deplace", "r_gagne", "r_perdu")], "var(--grey)")],
                "Les couples de même base ou de même racine : paires où ils changent")
    g3 = barres(["moins de zones", "autant", "plus de zones"],
                [("segments souples", [s.get(k, 0) for k in ("zones_moins", "zones_egales", "zones_plus")], "var(--s1)"),
                 ("versets", [v.get(k, 0) for k in ("zones_moins", "zones_egales", "zones_plus")], "var(--grey)")],
                "La porte, si elle prenait le nouvel alignement : zones des paires d'aujourd'hui")
    es = ex["souple"]
    aut = ex["souple"].get("auteur", []) + ex["aya"].get("auteur", [])

    def bloc(cle: str) -> str:
        return "".join(_avant_apres(x) for x in es.get(cle, [])) or "<p class='small'>Aucune.</p>"
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:10px 0}}
.aa{{display:grid;grid-template-columns:1fr 1fr;gap:4px 22px}}@media (max-width:1000px){{.aa{{grid-template-columns:1fr}}}}
.pr .ar{{font-size:21px;line-height:1.95}}.pr .ar+.ar{{border-top:1px dashed var(--line)}}
.lab{{font-size:12px;color:var(--grey)}}.pm{{font-size:12px;color:var(--ink2)}}.pid{{color:var(--grey)}}</style>
<h1>Essai M-98 : le mot pris loin de la partie commune</h1>
<p>Votre remarque sur 2:62 / 3:114 : <span class='ar-i'>ءَامَنُوا</span> était en couleur avec
<span class='ar-i'>يُؤْمِنُون</span>, alors que <span class='ar-i'>ءَامَن</span>, de la même racine, touche la partie commune
<span class='ar-i'>بِٱللَّه و ٱلْيَوْم ٱلْـَٔاخِر</span>. La cause : le comparateur lisait les mots de A de gauche à droite, et
chaque mot prenait son partenaire au passage. Désormais, niveau par niveau (identique, même base, même racine), entre deux
parties déjà alignées, il garde <b>le plus grand nombre de couples dans l'ordre</b> ; à nombre égal, ceux qui sont <b>le plus
près de la partie commune</b> (le moins de mots entre eux, dans A et dans B). Les couples qui restent (ils croisent) sont
placés ensuite, le mieux placé d'abord. Les suites de mots identiques passent toujours en premier ; le nombre de mots alignés
ne change dans aucune paire. La nouvelle règle est appliquée par défaut au
registre ; votre avis décide (A_TRANCHER, M-98).</p>
{CL.LEGENDE}
<h2>1. Votre exemple</h2>
{''.join(_avant_apres(x) for x in aut) or "<p class='small'>Non trouvé dans les paires.</p>"}

<h2>2. Ce qui change, sur toutes les paires</h2>
<p>En segments, {nb(s.get('paires_changees', 0))} paires sur {nb(s['paires'])} changent
({pc(s.get('paires_changees', 0), s['paires'])}) ; en versets, {nb(v.get('paires_changees', 0))} sur {nb(v['paires'])}
({pc(v.get('paires_changees', 0), v['paires'])}). Une paire peut changer de plusieurs façons.</p>
<div class='wrap'><table><tr><th>ce qui change</th><th class='n'>segments souples</th><th class='n'>versets</th></tr>{lignes}
<tr><td>au moins une chose</td><td class='n'>{nb(s.get('paires_changees', 0))}</td><td class='n'>{nb(v.get('paires_changees', 0))}</td></tr></table></div>
{g1}
<p>Mots alignés en tout (segments) : {nb(s.get('alignes_avant', 0))} avant, {nb(s.get('alignes_apres', 0))} après ; couples de
même base ou de même racine : {nb(s.get('couples_r_avant', 0))} avant, {nb(s.get('couples_r_apres', 0))} après. En versets :
{nb(v.get('alignes_avant', 0))} et {nb(v.get('alignes_apres', 0))} ; {nb(v.get('couples_r_avant', 0))} et
{nb(v.get('couples_r_apres', 0))}.</p>
{g2}

<h2>3. Exemples, avant et après</h2>
{''.join(f"<h3>{E(nom[0].upper() + nom[1:])} change</h3>{bloc(k)}" for k, nom in SORTES.items())}

<h2>4. La porte</h2>
<p>La porte (le choix des paires) garde l'ancien alignement : le matériau ne change pas. Si elle prenait le nouveau, le
nombre de zones des paires d'aujourd'hui changerait ainsi (les paires qui entreraient ne sont pas cherchées) :</p>
{g3}
<p class='small'>Exemples tirés au sort (graine {GRAINE}), en segments souples. Table : <code>tables/essai_m98.json</code>.</p>"""
    return page("Essai M-98 : le mot pris loin de la partie commune", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    from .description import ordre_inverse
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    tout, ex = {}, {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        tout[d], ex[d] = mesurer(d, r, ordre_inverse(params))
        print(d, json.dumps(tout[d], ensure_ascii=False), round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "essai_m98.json").write_text(json.dumps({"mesures": tout, "exemples": ex}, ensure_ascii=False,
                                                                  indent=1), encoding="utf-8")
    (SORTIES / "essai_m98.html").write_text(page_essai(tout, ex), encoding="utf-8")
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

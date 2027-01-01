"""M-137 : le tri des mots épars, appliqué aux paires de versets. Mêmes sortes et mêmes seuils que pour les segments (`epars_problemes`,
`tri_epars`). Deux différences :

- **la protection** : une paire de versets reste si un segment de l'un et un segment de l'autre font une paire du registre des segments ;
- **les réponses de l'auteur** se donnent paire par paire (page « Versets à juger ») ; sans « oui », la paire sort (M-140).

`python -m etude.versets_tri` : `tables/epars_versets.csv`, pages `versets_tri.html` et `versets_juger.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys

from . import epars_problemes as EP
from . import inventaire as IN
from . import mots_epars as ME
from . import pages_moules as PM
from . import revue_portes as RV
from . import tri_epars as TR
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE

REPONSES = "validation_m137"
JUGEMENTS = ETUDE_DIR / "jugements_versets.json"         # les réponses gardées ; celles de la page passent avant


def _table(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verset(ref: str) -> str:
    return ":".join(ref.split(":")[:2])


def calculer() -> tuple[dict, dict]:
    """(les groupes de mots épars des versets, {texte de verset : ses occurrences})."""
    inv = IN.lire(SORTIES)
    T = ME.textes_de(inv.assign(segment=inv["ref"].map(verset)))
    sorte = {x["id"]: RV.sorte(x) for x in _table("fiches_aya")}
    return ME.grouper([x for x in _table("description_aya") if sorte[x["id"]] == RV.SORTES[2]], T), T


def couples_de_versets(segments: list[dict], tri: dict[str, str]) -> set[frozenset]:
    """Les couples de versets dont deux segments font une paire restée dans le registre des segments."""
    return {frozenset((verset(a), verset(b))) for x in segments if tri.get(x["id"], TR.RESTE) in TR.RESTENT
            for a in x["refs_a"].split() for b in x["refs_b"].split()}


def cle(p: EP.Paire, T: dict) -> str:
    """La paire comme clé des réponses : les premiers versets de ses deux textes."""
    return f"{verset(T[p.a][0][0].ref)}/{verset(T[p.b][0][0].ref)}"


def trier(ps: list, T: dict, par: dict, couples: set, rep: dict, anciens: dict | None = None) -> dict[str, str]:
    out = TR.trier(ps, T, par, anciens, "aya")
    for p in ps:
        if out[p.id] == TR.ATTEND:
            out[p.id] = TR.SELON.get(rep.get(cle(p, T), ""), TR.SEPARE)
        if out[p.id] not in TR.RESTENT and any(
                frozenset((verset(o[0].ref), verset(q[0].ref))) in couples for o in T[p.a] for q in T[p.b]):
            out[p.id] = TR.SEGMENT
    return out


def page_tri(ps, noms, T, cx, tri) -> str:
    d = collections.defaultdict(list)
    for p in ps:
        d[tri[p.id]].append(p)
    lig = "".join(f"<tr><td><b>{E(k)}</b><br><span class='small'>{PM.TRI[k]}</span></td><td class='n'>{nb(len(d[k]))}</td></tr>" for k in TR.SORTS if d[k])
    restent = sum(len(d[k]) for k in TR.RESTENT)
    blocs = "".join(f"<h2>{E(k[0].upper() + k[1:])} ({PM._s(len(d[k]), 'paire')})</h2>{PM.fiches(d[k], noms, T, cx, d='aya')}"
                    for k in TR.SORTS if k not in TR.RESTENT and d[k])
    corps = f"""{STYLE}{PM.CSS}
<h1>Versets : ce qui sort du registre</h1>
<p>Le même tri que pour les segments (votre décision, M-137), sur les {nb(len(ps))} paires de versets qui n'ont que des mots communs épars.
{nb(restent)} restent dans le <a href='registre_aya.html'>registre des versets</a>, {nb(len(ps) - restent)} en sortent et se lisent ici, toutes.</p>
<div class='wrap'><table><tr><th>où va la paire</th><th class='n'>paires</th></tr>{lig}</table></div>
{PM.LEGENDE}
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
<p class='small'>Table : <code>tables/epars_versets.csv</code>, colonne <code>tri</code>.</p>
{CHERCHER}"""
    return page("Versets : ce qui sort", corps)


def part_commune(p) -> float:
    """La part du plus long des deux versets que tient l'équation."""
    return len(p.eq) / max(len(p.a.split()), len(p.b.split()))


def page_juger(ps, noms, T, cx, tri, rep) -> str:
    """Les paires où tout est séparé, sorties sans réponse ou déjà jugées ici ; la plus grande part commune d'abord."""
    v = sorted((p for p in ps if tri[p.id] == TR.SEPARE or cle(p, T) in rep), key=lambda p: (-part_commune(p), str(p.cle), p.id))
    out = []
    for n, p in enumerate(v):
        t = EP.nom(p.cle, noms)
        choix = "".join(f"<label><input type='radio' name='q{n}' value='{x}'> {y}</label>" for x, y in (("oui", "oui"), ("non", "non"), ("incertain", "je ne sais pas")))
        out.append(f"<div class='juge' data-k='{E(cle(p, T))}' data-t='{E(t)}'><div>{PM._ar(t, 20)}</div>{PM.montrer(p, T, cx, 'aya')}"
                   f"<div class='rep'><b>Ces deux versets vont-ils ensemble ?</b> {choix}<input class='com' placeholder='commentaire (facultatif)'></div></div>")
    corps = f"""{STYLE}{PM.CSS}
<h1>Versets à juger</h1>
<p>{nb(len(v))} paires de versets où <b>tout est séparé</b> : un seul mot plein commun, très répandu, et des constantes qui ne le touchent pas.
Votre décision : sans « oui », elles sortent du registre (M-140) et se lisent dans « <a href='versets_tri.html'>Versets : ce qui sort</a> ».
Un « oui » fait revenir la paire.</p>
<p>Une réponse par paire. Celles qui partagent la plus grande part de leur texte viennent d'abord : vous pouvez vous arrêter quand vous voulez.</p>
{PM.LEGENDE}
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les paires jugées</label> · <span id='srv' class='small'></span></div>
{''.join(out)}
{PM.SCRIPT_JUGER % (REPONSES, "paires jugées")}"""
    return page("Versets à juger", corps)


def main() -> None:
    import yaml
    sys.stdout.reconfigure(encoding="utf-8")
    par = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))["epars"]
    gr, T = calculer()
    cx = EP.Contexte.lire()
    ps, noms = EP.ranger(gr, T, cx, par)
    EP.controler(ps, gr, T, cx)
    f = SORTIES / "tables" / f"{REPONSES}_reponses.json"
    rep = {x["versets"]: x["v"] for x in json.loads(JUGEMENTS.read_text(encoding="utf-8"))}
    rep |= {k: v["v"] for k, v in json.loads(f.read_text(encoding="utf-8")).items() if v and v.get("v")} if f.exists() else {}
    tri = trier(ps, T, par, couples_de_versets(_table("description_souple"), TR.lire()), rep, RV.jugements())
    with open(SORTIES / "tables" / "epars_versets.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["id", "sorte", "genre", "equation", "tri", "refs_a", "refs_b", "texte_a", "texte_b"])
        for p in sorted(ps, key=lambda p: p.id):
            w.writerow([p.id, p.sorte, p.genre, EP.nom(p.cle, noms), tri[p.id], *(" ".join(verset(o[0].ref) for o in T[t]) for t in (p.a, p.b)), p.a, p.b])
    (SORTIES / "versets_tri.html").write_text(page_tri(ps, noms, T, cx, tri), encoding="utf-8")
    (SORTIES / "versets_juger.html").write_text(page_juger(ps, noms, T, cx, tri, rep), encoding="utf-8")
    print(json.dumps({"paires": len(ps), "tri": dict(collections.Counter(tri.values()))}, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""M-117 : revue critique de la porte (mesures seulement ; rien ne change). `python -m etude.revue_portes` :
`tables/revue_portes.json`, page `revue_portes.html`.

1. le chevauchement des portes (ancienne lecture) ; 2. trois sortes de paires sous un même nom, et vos jugements ;
3. la porte 1 compte des mots, pas une part ; 4. les seuils ; 5. les jugements ne disent rien du dehors."""

from __future__ import annotations

import collections
import copy
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

VALIDATIONS = ("m47", "m48", "m50", "m63", "m67", "m92")        # oui / non / incertain sur une paire (M-31 : résultats seuls)
SEUILS = ((3, 0.02), (4, 0.02), (5, 0.02), (6, 0.02), (4, 0.01), (4, 0.04))
SORTES = ("un même texte qui varie", "une partie commune", "des mots communs")
BANDES = ("< 20 %", "20–30 %", "30–40 %", "40–50 %", "≥ 50 %")


def _lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sorte(x: dict) -> str:
    """La moitié du plus long texte identique (ou l'échelle, ou un texte court) ; sinon une suite identique de 3 mots ou
    plus ; sinon des mots communs sans suite de 3 mots."""
    if float(x["degre"]) >= 0.5 or x["porte"] in ("bases", "racines") or x.get("court") == "True":
        return SORTES[0]
    return SORTES[1] if max((int(n) for n in x["suites"].split()), default=0) >= 3 else SORTES[2]


def bande(d: float) -> str:
    return BANDES[0] if d < 0.2 else BANDES[min(int(d * 10 + 1e-9) - 1, 4)]


def jugements() -> dict[frozenset, str]:
    out = {}
    for v in VALIDATIONS:
        rep = {x["num"]: x["reponse"] for x in _lire(f"validation_{v}_reponses.csv")}
        for c in _lire(f"validation_{v}_cle.csv"):
            if rep.get(c["num"]) in ("oui", "non", "incertain"):
                out[frozenset((c["texte_a"], c["texte_b"]))] = rep[c["num"]]
    return out


def _mesure(a) -> tuple:
    """Dans un processus à part : la porte 1 avec d'autres seuils (`a` : (mots, fréquence)), ou le chevauchement (None)."""
    import yaml

    from . import corpus as C
    from . import portes as PO
    from . import recensement as R
    params = copy.deepcopy(yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8")))
    if a:
        params["porte"]["mots_comptes_min"], params["porte"]["frequent"] = a
    r = R.recenser(C.load(), "souple", params)
    El = [t.seg.els for t in r.textes]
    F = [[e.form for e in x] for x in El]
    Q = PO.surveilles(r.textes, params)
    if a:
        return a, len(Q), len(PO.porte1(F, Q, params))
    S = {"1": set(PO.porte1(F, Q, params)), "2": set(PO.porte2(F, El, params)) | set(PO.porte_courte(El, F, Q, params, PO.pleins_de_la_porte(El, params))),
         "3": set(PO.porte3(F, El, params))}
    return None, {n: len(v) for n, v in S.items()}, dict(collections.Counter(
        " + ".join(n for n in S if k in S[n]) for k in set().union(*S.values())))


def mesurer() -> dict:
    m: dict = {}
    J = jugements()
    structs = {frozenset((x["texte_a"], x["texte_b"])) for x in _lire("structures_souple.csv")}
    for d in ("souple", "aya"):
        xs = _lire(f"fiches_{d}.csv")
        p1 = [x for x in xs if x["porte"] == "1"]
        m[d] = {"paires": len(xs), "sortes": {s: sum(sorte(x) == s for x in xs) for s in SORTES},
                "porte1": len(p1), "porte1_bandes": {b: sum(bande(float(x["degre"])) == b for x in p1) for b in BANDES},
                "porte1_au_seuil": sum(x["mots_comptes"] == "4" for x in p1),
                "inclusions": sum(x["inclusion"] == "True" for x in xs)}
        if d == "souple":
            fi = {frozenset((x["texte_a"], x["texte_b"])): x for x in xs}
            js, jb = {s: collections.Counter() for s in SORTES}, {b: collections.Counter() for b in BANDES}
            jp, hors = collections.defaultdict(collections.Counter), collections.Counter()
            for k, v in J.items():
                if k in fi:
                    js[sorte(fi[k])][v] += 1
                    jp[fi[k]["porte"]][v] += 1
                    if fi[k]["porte"] == "1":
                        jb[bande(float(fi[k]["degre"]))][v] += 1
                else:
                    hors["structure " + v if k in structs else "hors " + v] += 1
            m["jugees"] = {"total": len(J), "sortes": js, "porte1_bandes": jb, "portes": jp, "hors": hors}
    m["court_long"] = len(_lire("court_long_souple.csv")) if (SORTIES / "tables" / "court_long_souple.csv").exists() else None
    with ProcessPoolExecutor(3) as pool:
        res = list(pool.map(_mesure, [None, *SEUILS]))
    m["chevauchement"] = {"portes": res[0][1], "ensembles": res[0][2]}
    m["seuils"] = [{"mots": a[0], "frequence": a[1], "surveilles": q, "paires": n} for a, q, n in res[1:]]
    return m


def _tj(titre: str, lignes: dict) -> str:
    return (f"<div class='wrap'><table><tr><th>{E(titre)}</th><th class='n'>oui</th><th class='n'>incertain</th>"
            "<th class='n'>non</th></tr>" + "".join(
                f"<tr><td>{E(k)}</td>" + "".join(f"<td class='n'>{nb(c.get(v, 0))}</td>" for v in ("oui", "incertain", "non"))
                + "</tr>" for k, c in lignes.items()) + "</table></div>")


def page_revue(m: dict) -> str:
    s, a, j, ch = m["souple"], m["aya"], m["jugees"], m["chevauchement"]
    en = ch["ensembles"]
    ordre = [k for k in ("1", "2", "3", "1 + 2", "1 + 3", "2 + 3", "1 + 2 + 3") if k in en]
    plusieurs = sum(v for k, v in en.items() if "+" in k)
    mots = [x for x in m["seuils"] if x["frequence"] == 0.02]
    freq = sorted((x for x in m["seuils"] if x["mots"] == 4), key=lambda x: x["frequence"])
    g1 = barres(ordre, [("paires", [en[k] for k in ordre], "var(--s1)")], "Les portes 1, 2, 3 : qui passe par où (segments)", fmt=nb)
    g2 = barres(list(SORTES), [("segments", [round(100 * s["sortes"][k] / s["paires"]) for k in SORTES], "var(--s1)"),
                               ("versets", [round(100 * a["sortes"][k] / a["paires"]) for k in SORTES], "var(--grey)")],
                "Trois sortes de paires sous un même nom (%)")
    g3 = barres(list(BANDES), [("segments", [s["porte1_bandes"][b] for b in BANDES], "var(--s1)"),
                               ("versets", [a["porte1_bandes"][b] for b in BANDES], "var(--grey)")],
                "Porte 1 seule : part identique du plus long texte (paires)", fmt=nb)
    g4 = barres([f"{x['mots']} mots" for x in mots], [("paires", [x["paires"] for x in mots], "var(--s1)")],
                "Porte 1 : paires selon le nombre de mots demandé", fmt=nb)
    st = {v: j["hors"].get("structure " + v, 0) for v in ("oui", "incertain", "non")}
    corps = f"""
<h1>Revue critique de la porte (M-117)</h1>
<p>Code {E(m.get('code', ''))}, {E(m.get('date', ''))}. Mesures seulement : rien n'est changé. Vos jugements viennent de six
validations ({nb(j['total'])} paires) ; elles n'ont pas été tirées également dans toutes les paires, donc elles montrent
<b>où</b> sont les « non », pas leur part exacte.</p>
<h2>1. Les portes se chevauchent</h2>
{g1}
<p>{nb(plusieurs)} paires sur {nb(sum(en.values()))} passent par plusieurs des portes 1, 2 et 3 (ancienne lecture). La fiche ne
garde qu'un nom : une paire des portes 1 et 3 est notée « 1 ». L'échelle, elle, ne prend que ce qui reste.</p>
<h2>2. « Paire » réunit trois choses différentes</h2>
<ul><li><b>un même texte qui varie</b> : la moitié du plus long texte est identique (ou l'échelle, ou un texte court) ;</li>
<li><b>une partie commune</b> : moins de la moitié, mais une suite identique de 3 mots ou plus ;</li>
<li><b>des mots communs</b> : moins de la moitié, et aucune suite de 3 mots.</li></ul>
{g2}
<div class='wrap'><table><tr><th>sorte</th><th class='n'>segments</th><th class='n'>versets</th></tr>{''.join(
        f"<tr><td>{E(k)}</td><td class='n'>{nb(s['sortes'][k])}</td><td class='n'>{nb(a['sortes'][k])}</td></tr>" for k in SORTES)}</table></div>
{_tj("vos jugements (segments)", j["sortes"])}
<h2>3. La porte 1 compte des mots, pas une part</h2>
<p>Quatre mots communs suffisent, que le texte ait 6 mots ou 60. Des {nb(s['porte1'])} paires de la seule porte 1 (segments),
{nb(s['porte1_au_seuil'])} ont exactement 4 mots comptés.</p>
{g3}
{_tj("porte 1 seule, part identique", j["porte1_bandes"])}
<h2>4. Les seuils : l'un est fragile, l'autre non</h2>
{g4}
<p>Un mot de plus ou de moins change tout. La limite des mots fréquents, elle, compte peu : {' ; '.join(
        f"{100 * x['frequence']:.0f} % → {nb(x['paires'])} paires" for x in freq)}.</p>
<h2>5. Ce que l'on ne sait pas</h2>
<p>Les paires jugées ici avaient toutes passé une porte : elles disent ce que les portes prennent à tort. Ce qu'elles <b>manquent</b> a été cherché ensuite, sans les portes :
<a href='dehors.html'>ce qui reste dehors</a> (M-128), <a href='manquantes.html'>la même suite de mots</a> (M-141), <a href='cas_limites.html'>les mêmes racines</a> (M-148, M-151). Et parmi les paires jugées, {nb(sum(st.values()))} sont aujourd'hui des structures de حروف, sorties des
paires (M-113) : {st['oui']} « oui », {st['incertain']} « incertain », {st['non']} « non ».</p>
{_tj("vos jugements par porte", dict(sorted(j["portes"].items())))}
<p class='small'>Table : <code>tables/revue_portes.json</code>.</p>"""
    return page("Revue critique de la porte", corps)


def main() -> None:
    from . import trace
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    m = mesurer()
    m["code"], m["date"] = trace.code(), time.strftime("%Y-%m-%d")
    (SORTIES / "tables" / "revue_portes.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "revue_portes.html").write_text(page_revue(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()

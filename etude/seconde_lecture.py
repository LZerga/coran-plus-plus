"""M-83 (protocole de M-68 (3)) : une seconde lecture de la forme, où un couple aligné de même racine (تشابه) compte
comme une place de la forme, écrite par sa racine entre crochets (`و مَا [نفق] مِن … فَإِنّ ٱللَّه`). La première lecture
(mots identiques seulement) reste la référence. Même alignement, mêmes paires (celles de la porte).

`python -m etude.seconde_lecture` : calcule les deux découpages, écrit `tables/seconde_lecture_*.csv`,
`tables/seconde_lecture.json`, `seconde_lecture_souple.html`, et la page à l'aveugle `validation_m83.html` avec sa clé."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import contenus as CO
from . import formes as FM
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES

GRAINE = 83
TIRAGES = 200
JUGER = 40
SEP = CO.SEP


def ecriture(A: list[P.El], res: P.PairResult, f: FM.Forme) -> str:
    """La partie commune ; une place de racine s'écrit [racine]. Forme croisée : le plus petit des deux ordres (M-64)."""
    if not f.blocs:
        return ""
    mot = lambda k: f"[{A[k].root}]" if res.matches[k][1] != 0 else A[k].form  # noqa: E731
    blocs = [" ".join(mot(k) for k in range(i, i + n)) for i, _, n in f.blocs]
    if f.parallele:
        return SEP.join(blocs)
    ordre_b = [s for _, s in sorted(zip((j for _, j, _ in f.blocs), blocs))]
    return min(SEP.join(blocs), SEP.join(ordre_b))


def etages(A: list[P.El], B: list[P.El], res: P.PairResult, f: FM.Forme) -> tuple[str, str, str]:
    """M-143 : (le tronc, la suite écrite dans A, la suite écrite dans B). Dans le tronc, tout mot à racine est écrit par sa racine. Forme croisée :
    le plus petit des deux ordres du tronc, le même pour les trois."""
    if not f.blocs:
        return "", "", ""
    v = [(" ".join(f"[{A[k].root}]" if A[k].root else A[k].form for k in range(i, i + n)), j,
          " ".join(A[k].form for k in range(i, i + n)), " ".join(B[res.matches[k][0]].form for k in range(i, i + n))) for i, j, n in f.blocs]
    ordre_b = sorted(v, key=lambda x: x[1])
    if not f.parallele and SEP.join(x[0] for x in ordre_b) < SEP.join(x[0] for x in v):
        v = ordre_b
    return SEP.join(x[0] for x in v), SEP.join(x[2] for x in v), SEP.join(x[3] for x in v)


def formes_des_places(A: list[P.El], B: list[P.El], res: P.PairResult, f: FM.Forme) -> list[tuple[str, str, str]]:
    """M-88 : la racine et les deux formes de chaque place de racine, dans l'ordre où `ecriture` écrit les crochets."""
    if not f.blocs:
        return []
    mot = lambda k: f"[{A[k].root}]" if res.matches[k][1] != 0 else A[k].form  # noqa: E731
    blocs = [(" ".join(mot(k) for k in range(i, i + n)),
              [(A[k].root, A[k].form, B[res.matches[k][0]].form) for k in range(i, i + n) if res.matches[k][1] != 0])
             for i, _, n in f.blocs]
    choix = blocs
    if not f.parallele:
        ordre_b = [b for _, b in sorted(zip((j for _, j, _ in f.blocs), blocs), key=lambda z: z[0])]
        if SEP.join(b for b, _ in ordre_b) < SEP.join(b for b, _ in blocs):
            choix = ordre_b
    return [p for _, ps in choix for p in ps]


def lire_paire(A: list[P.El], B: list[P.El], Q: set[str]) -> dict:
    """Les deux lectures d'une paire, et les couples de même racine (entrés dans la forme) ou de même base sans racine
    (restés dans le trou)."""
    res = P.aligner(A, B)
    f1 = FM.forme(A, B, Q, res, sans_isoles=True)
    # un couple تشابه est dans un même trou (M-58) ; un mot de même racine aligné hors de son trou est un déplacement
    dans_trou = {(i, j) for t in f1.trous_lus for i, j, nat in t.couples if nat in FM.TACHABUH}
    f2 = FM.forme(A, B, Q, res, sans_isoles=True, racines=dans_trou)
    dans = {k for i, _, n in f2.blocs for k in range(i, i + n)}
    places = [A[i].root for i in sorted(dans) if res.matches[i][1] != 0]
    sans_racine = sum(1 for i, j in dans_trou if A[i].root is None)
    hors_trou = sum(1 for i, (j, c) in res.matches.items() if FM.meme_racine(A, B, i, j, c) and (i, j) not in dans_trou)
    return {"forme_1": f1.forme, "composition_1": f1.composition, "partie_1": CO.contenu(A, f1),
            "forme_2": f2.forme, "composition_2": f2.composition, "partie_2": ecriture(A, res, f2),
            "places": places, "meme_base_sans_racine": sans_racine, "hors_trou": hors_trou,
            "formes_places": formes_des_places(A, B, res, f2), "etages": etages(A, B, res, f2)}


def numeroter(lignes: list[dict], k: str) -> dict[tuple[str, str], set]:
    """Les parties communes d'une lecture : (forme, partie) -> textes (M-64)."""
    g: dict[tuple[str, str], set] = collections.defaultdict(set)
    for x in lignes:
        if x[f"partie_{k}"]:
            g[(x[f"forme_{k}"], x[f"partie_{k}"])].update((x["a"], x["b"]))
    return g


def _grandes_avec_racine(lignes: list[dict], parties: list[str]) -> int:
    g: dict[tuple[str, str], set] = collections.defaultdict(set)
    for x, p in zip(lignes, parties):
        if p:
            g[(x["forme_2"], p)].update((x["a"], x["b"]))
    return sum(1 for (_, p), t in g.items() if "[" in p and len(t) >= 3)


def controle(lignes: list[dict], graine: int = GRAINE, tirages: int = TIRAGES) -> dict:
    """M-83 (5) : les parties communes d'au moins 3 textes qui ont une place de racine, contre le même nombre quand les
    racines sont rebattues entre les places de racine des paires de même forme. Une marque, pas un filtre."""
    import re
    rx = re.compile(r"\[[^\]]*\]")
    obs = _grandes_avec_racine(lignes, [x["partie_2"] for x in lignes])
    par_forme: dict[str, list[str]] = collections.defaultdict(list)
    for x in lignes:
        par_forme[x["forme_2"]] += rx.findall(x["partie_2"])
    rng = random.Random(graine)
    h = []
    for _ in range(tirages):
        sac = {f: rng.sample(v, len(v)) for f, v in par_forme.items()}
        pos = collections.Counter()
        parties = []
        for x in lignes:
            f = x["forme_2"]

            def rempl(_m, f=f):
                pos[f] += 1
                return sac[f][pos[f] - 1]
            parties.append(rx.sub(rempl, x["partie_2"]))
        h.append(_grandes_avec_racine(lignes, parties))
    return {"observe": obs, "hasard_moyenne": sum(h) / len(h), "hasard_max": max(h), "hasard_min": min(h),
            "p": (1 + sum(v >= obs for v in h)) / (1 + len(h)), "tirages": tirages, "graine": graine}


def formes_par_partie(lignes: list[dict]) -> dict[tuple[str, str], list[collections.Counter]]:
    """M-88 : pour chaque partie commune de la seconde lecture, à chaque place de racine, les formes qui s'y trouvent et
    le nombre de textes de chacune."""
    g: dict[tuple[str, str], list[dict]] = {}
    for x in lignes:
        if not x["formes_places"]:
            continue
        places = g.setdefault((x["forme_2"], x["partie_2"]), [collections.defaultdict(set) for _ in x["formes_places"]])
        for k, (_, fa, fb) in enumerate(x["formes_places"][:len(places)]):
            places[k][fa].add(x["a"])
            places[k][fb].add(x["b"])
    return {c: [collections.Counter({f: len(t) for f, t in p.items()}) for p in ps] for c, ps in g.items()}


def _formes(fp: dict, cle: tuple[str, str]) -> list[list]:
    return [c.most_common(12) for c in fp.get(cle, [])]


def resumer(lignes: list[dict], T) -> dict:
    n = len(lignes)
    fp = formes_par_partie(lignes)
    formes_racine: dict[str, dict[str, set]] = collections.defaultdict(lambda: collections.defaultdict(set))
    for x in lignes:
        for r, fa, fb in x["formes_places"]:
            formes_racine[r][fa].add(x["a"])
            formes_racine[r][fb].add(x["b"])
    g1, g2 = numeroter(lignes, "1"), numeroter(lignes, "2")
    trans = collections.Counter((x["forme_1"], x["forme_2"]) for x in lignes)
    racines = collections.Counter(r for x in lignes for r in x["places"])
    exemples: dict[str, list[str]] = collections.defaultdict(list)
    for x in lignes:
        for r in dict.fromkeys(x["places"]):
            if len(exemples[r]) < 3:
                exemples[r].append(f"{T[x['a']].refs[0]} / {T[x['b']].refs[0]}")
    rejoint = []
    for x in lignes:
        if x["partie_2"] != x["partie_1"] and x["partie_2"]:
            t1 = len(g1.get((x["forme_1"], x["partie_1"]), ())) if x["partie_1"] else 0
            t2 = len(g2[(x["forme_2"], x["partie_2"])])
            if t2 > t1:
                rejoint.append((x, t1, t2))
    grandes = sorted(((f, p, len(t)) for (f, p), t in g2.items() if "[" in p and len(t) >= 3), key=lambda z: (-z[2], z[1]))
    return {
        "paires": n,
        "avec_place_de_racine": sum(1 for x in lignes if x["places"]),
        "places": sum(len(x["places"]) for x in lignes),
        "meme_base_sans_racine": sum(x["meme_base_sans_racine"] for x in lignes),
        "hors_trou": sum(x.get("hors_trou", 0) for x in lignes),
        "forme_change": sum(1 for x in lignes if x["forme_1"] != x["forme_2"]),
        "composition_change": sum(1 for x in lignes if x["composition_1"] != x["composition_2"]),
        "partie_change": sum(1 for x in lignes if x["partie_1"] != x["partie_2"]),
        "transitions": {f"{a} → {b}": v for (a, b), v in trans.most_common() if a != b},
        "parties_1": len(g1), "parties_2": len(g2),
        "parties_2_avec_racine": sum(1 for (_, p) in g2 if "[" in p),
        "grandes_avec_racine": [(f, p, t, _formes(fp, (f, p))) for f, p, t in grandes[:40]],
        "rejoignent_plus_grande": len(rejoint),
        "exemples_rejoint": [{"refs": f"{T[x['a']].refs[0]} / {T[x['b']].refs[0]}", "partie_1": x["partie_1"],
                              "textes_1": t1, "partie_2": x["partie_2"], "textes_2": t2,
                              "formes": _formes(fp, (x["forme_2"], x["partie_2"]))}
                             for x, t1, t2 in sorted(rejoint, key=lambda z: (-z[2], z[0]["partie_2"]))[:20]],
        "racines": [(r, v, exemples[r]) for r, v in racines.most_common(25)],
        "formes_racine": {r: collections.Counter({f: len(t) for f, t in formes_racine[r].items()}).most_common(15)
                          for r, _ in racines.most_common(25)},
    }


def tirer(lignes: list[dict], T, graine: int = GRAINE, n: int = JUGER) -> list[dict]:
    """M-83 (6) : n paires dont la forme ou la partie change, en proportion des passages d'une forme à l'autre ; les deux
    écritures dans un ordre tiré au hasard."""
    rng = random.Random(graine)
    ch = [x for x in lignes if x["partie_1"] != x["partie_2"]]
    strates: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for x in ch:
        strates[(x["forme_1"], x["forme_2"])].append(x)
    cles = sorted(strates, key=lambda k: (-len(strates[k]), k))
    parts = {k: n * len(strates[k]) / len(ch) for k in cles}
    nb = {k: int(parts[k]) for k in cles}
    for k in sorted(cles, key=lambda k: (-(parts[k] - nb[k]), k))[:n - sum(nb.values())]:   # plus forts restes
        nb[k] += 1
    choix = []
    for k in cles:
        choix += rng.sample(strates[k], min(nb[k], len(strates[k])))
    rng.shuffle(choix)
    out = []
    for i, x in enumerate(choix, 1):
        premiere_en_a = rng.random() < .5
        e1, e2 = x["partie_1"] or "(rien de commun)", x["partie_2"]
        out.append({"num": i, "texte_a": " ".join(T[x["a"]].forms), "refs_a": ", ".join(T[x["a"]].refs),
                    "texte_b": " ".join(T[x["b"]].forms), "refs_b": ", ".join(T[x["b"]].refs),
                    "ecriture_A": e1 if premiere_en_a else e2, "ecriture_B": e2 if premiere_en_a else e1,
                    "A_est": "première lecture" if premiere_en_a else "seconde lecture",
                    "forme_1": x["forme_1"], "forme_2": x["forme_2"]})
    return out


QUESTION = ("Pour chaque paire, deux écritures, <b>A</b> et <b>B</b>, de ce que les deux textes ont en commun (une "
            "racine entre crochets, <code>[نفق]</code>, tient la place de deux mots de même racine). Une seule question : "
            "<b>laquelle dit le mieux ce que les deux textes ont en commun ?</b> Répondez A, B ou « pareil » ; un "
            "commentaire est possible. La page ne dit pas d'où vient chaque écriture.")


def calculer(r, rows: list[dict], Q: set[str]) -> list[dict]:
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    out, ecarts = [], 0
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        y = lire_paire(T[a].seg.els, T[b].seg.els, Q)
        ecarts += y["forme_1"] != x["forme"]
        y.update(a=a, b=b)
        out.append(y)
    if ecarts:
        print(f"attention : {ecarts} formes de la première lecture diffèrent de la table", flush=True)
    return out


def ecrire_table(lignes: list[dict], T, chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["refs_a", "refs_b", "forme_1", "composition_1", "partie_1", "forme_2", "composition_2", "partie_2",
                    "places_de_racine", "meme_base_sans_racine", "texte_a", "texte_b", "tronc", "ecrit_a", "ecrit_b"])
        for x in lignes:
            w.writerow([", ".join(T[x["a"]].refs), ", ".join(T[x["b"]].refs), x["forme_1"], x["composition_1"],
                        x["partie_1"], x["forme_2"], x["composition_2"], x["partie_2"], " ".join(x["places"]),
                        x["meme_base_sans_racine"], " ".join(T[x["a"]].forms), " ".join(T[x["b"]].forms), *x["etages"]])


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_seconde_lecture as PSL
    from . import portes as PO
    from . import recensement as R
    from . import validation as VA
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    res, tirage = {}, None
    for d in params["decoupages"]:
        print(f"seconde lecture : {d} …", flush=True)
        r = R.recenser(units, d, params)
        Q = PO.surveilles(r.textes, params)
        with open(SORTIES / "tables" / f"typologie_{d}.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        lignes = calculer(r, rows, Q)
        ecrire_table(lignes, r.textes, SORTIES / "tables" / f"seconde_lecture_{d}.csv")
        s = resumer(lignes, r.textes)
        s["controle"] = controle(lignes)
        res[d] = s
        print(json.dumps({k: v for k, v in s.items() if not isinstance(v, (list, dict))}, ensure_ascii=False), flush=True)
        if d == "souple":
            tirage = tirer(lignes, r.textes)
    (SORTIES / "tables" / "seconde_lecture.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "seconde_lecture_souple.html").write_text(PSL.page(res), encoding="utf-8")
    cle = SORTIES / "tables" / "validation_m83_cle.csv"
    if cle.exists():
        print("clé M-83 déjà écrite : le tirage n'est pas refait", flush=True)
    else:
        with open(cle, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(tirage[0]))
            w.writeheader()
            w.writerows(tirage)
        (SORTIES / "validation_m83.html").write_text(
            VA.page(tirage, f"Validation à l'aveugle — {len(tirage)} paires (M-83)", "validation_m83",
                    "validation_m83_reponses.csv", "validation_m83_cle.csv", "", QUESTION, ("A", "B", "pareil")),
            encoding="utf-8")
    VA.ecrire_validations()
    pages.refaire_nav(SORTIES)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

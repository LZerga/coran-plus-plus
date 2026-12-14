"""M-87 (protocole de la proposition (d), M-84 (5)) : la forme lue sans mot seul au milieu (règle (c), « structure »),
mesurée à côté des règles (a) (mots surveillés, actuelle) et (b) (sans racine, M-84) ; chaque mot seul partagé gardé
dans la description de la paire, avec sa place (bord ou milieu). Rien n'est appliqué : les tables restent inchangées.

`python -m etude.structure` : écrit `tables/structure_*.csv`, `tables/structure.json`, `structure_souple.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import contenus as CO
from . import formes as FM
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES

REGLES = {"a": "surveilles", "b": "sans_racine", "c": "structure"}
NOMS_REGLES = {"a": "(a) actuelle : mot surveillé", "b": "(b) sans racine", "c": "(c) aucun mot seul au milieu"}
EXEMPLES = 30


def mots_seuls(A: list[P.El], B: list[P.El], res: P.PairResult) -> list[tuple[int, int, str]]:
    """Description (M-87, 2) : chaque bloc d'un seul mot identique de l'alignement, avec sa place (« bord » s'il ouvre
    les deux textes ou les ferme, sinon « milieu »). Rien n'est retiré."""
    la, lb = len(A), len(B)
    out = []
    for i, j, n in FM._blocs(res):
        if n != 1:
            continue
        bord = (i == 0 and j == 0) or (i + 1 == la and j + 1 == lb)
        out.append((i, j, "bord" if bord else "milieu"))
    return out


def lire_paire(A: list[P.El], B: list[P.El], Q: set[str]) -> dict:
    res = P.compare(A, B)
    y: dict = {}
    for k, regle in REGLES.items():
        f = FM.forme(A, B, Q, res, sans_isoles=True, regle=regle)
        y[f"forme_{k}"], y[f"partie_{k}"] = f.forme, CO.contenu(A, f)
        y[f"blocs_{k}"] = {(i, j) for i, j, n in f.blocs if n == 1}
    seuls = mots_seuls(A, B, res)
    y["seuls"] = [(A[i].form, place) for i, _, place in seuls]
    y["retires_c"] = [A[i].form for i, j in sorted(y["blocs_a"] - y["blocs_c"])]
    for k in REGLES:
        del y[f"blocs_{k}"]
    return y


def calculer(r, rows: list[dict], Q: set[str]) -> list[dict]:
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    out, ecarts = [], 0
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        y = lire_paire(T[a].seg.els, T[b].seg.els, Q)
        ecarts += y["forme_a"] != x["forme"] or y["partie_a"] != x["partie_commune"]
        y.update(a=a, b=b)
        out.append(y)
    if ecarts:
        raise SystemExit(f"arrêt : {ecarts} paires dont la première lecture diffère de la table")
    return out


def _parties(lignes: list[dict], k: str) -> tuple[int, int]:
    g: dict[tuple[str, str], set] = collections.defaultdict(set)
    for x in lignes:
        if x[f"partie_{k}"]:
            g[(x[f"forme_{k}"], x[f"partie_{k}"])].update((x["a"], x["b"]))
    return len(g), sum(1 for t in g.values() if len(t) >= 3)


def resumer(lignes: list[dict], T) -> dict:
    n = len(lignes)
    out: dict = {"paires": n, "regles": {}}
    for k in REGLES:
        pc, pc3 = _parties(lignes, k)
        formes = collections.Counter(x[f"forme_{k}"] for x in lignes)
        out["regles"][k] = {"parties": pc, "parties_3_textes": pc3, "croisees": formes.get("croisée", 0),
                            "sans_partie": formes.get("sans partie commune", 0), "formes": dict(formes),
                            "forme_change": sum(1 for x in lignes if x[f"forme_{k}"] != x["forme_a"])}
    change = [x for x in lignes if x["forme_c"] != x["forme_a"]]
    out["transitions_c"] = dict(collections.Counter(f"{x['forme_a']} → {x['forme_c']}" for x in change).most_common(12))
    out["retires_c"] = collections.Counter(w for x in lignes for w in x["retires_c"]).most_common(20)
    out["paires_retires_c"] = sum(1 for x in lignes if x["retires_c"])
    seuls = collections.Counter((w, p) for x in lignes for w, p in x["seuls"])
    out["seuls_bord"] = [(w, v) for (w, p), v in seuls.most_common() if p == "bord"][:15]
    out["seuls_milieu"] = [(w, v) for (w, p), v in seuls.most_common() if p == "milieu"][:15]
    out["seuls_total"] = {p: sum(v for (_, q), v in seuls.items() if q == p) for p in ("bord", "milieu")}
    out["paires_avec_seul_milieu"] = sum(1 for x in lignes if any(p == "milieu" for _, p in x["seuls"]))
    ex = sorted(change, key=lambda x: (T[x["a"]].refs[0], T[x["b"]].refs[0]))
    out["exemples"] = [{"refs": f"{T[x['a']].refs[0]} / {T[x['b']].refs[0]}",
                        "texte_a": " ".join(T[x["a"]].forms), "texte_b": " ".join(T[x["b"]].forms),
                        "forme_a": x["forme_a"], "partie_a": x["partie_a"], "forme_c": x["forme_c"],
                        "partie_c": x["partie_c"], "retires": x["retires_c"]}
                       for x in ex[:: max(1, len(ex) // EXEMPLES)][:EXEMPLES]]
    return out


def ecrire_table(lignes: list[dict], T, chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["refs_a", "refs_b", "forme", "partie_commune", "forme_regle_c", "partie_regle_c",
                    "mots_seuls_partages", "mots_seuls_retires_par_c"])
        for x in lignes:
            w.writerow([", ".join(T[x["a"]].refs), ", ".join(T[x["b"]].refs), x["forme_a"], x["partie_a"], x["forme_c"],
                        x["partie_c"], " | ".join(f"{m} ({p})" for m, p in x["seuls"]), " ".join(x["retires_c"])])


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_structure as PS
    from . import portes as PO
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    res = {}
    csv.field_size_limit(10 ** 9)
    for d in params["decoupages"]:
        print(f"structure : {d} …", flush=True)
        r = R.recenser(units, d, params)
        Q = PO.surveilles(r.textes, params)
        with open(SORTIES / "tables" / f"typologie_{d}.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        lignes = calculer(r, rows, Q)
        ecrire_table(lignes, r.textes, SORTIES / "tables" / f"structure_{d}.csv")
        res[d] = resumer(lignes, r.textes)
        print(json.dumps(res[d]["regles"], ensure_ascii=False), flush=True)
    (SORTIES / "tables" / "structure.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "structure_souple.html").write_text(PS.page(res), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

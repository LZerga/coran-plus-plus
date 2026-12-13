"""M-84 (protocole de M-68 (4)) : la sorte de la partie commune (sans racine seulement, à racine seulement, mêlée ;
racine lue dans l'annotation), et la règle des mots surveillés sortie de la description de la forme (un mot seul ne
compte qu'au bord s'il est **sans racine**), mesurée à côté de la règle actuelle avant d'être appliquée.

`python -m etude.sortes` : écrit la colonne `sorte` dans `tables/typologie_*.csv` (les autres colonnes inchangées,
vérifié), `tables/sortes_*.csv`, `tables/sortes.json`, `sortes_souple.html`."""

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

GRAINE = 84
TIRAGES_JUGEMENTS = 1000
TIRAGES_ISOLES = 200
SEUIL_MONTRER = 0.05          # au-delà, on montre les exemples avant d'appliquer (M-84 (5))


def _isoles(f: FM.Forme) -> set[tuple[int, int]]:
    return {(i, j) for i, j, n in f.blocs if n == 1}


def lire_paire(A: list[P.El], B: list[P.El], Q: set[str]) -> dict:
    res = P.compare(A, B)
    f1 = FM.forme(A, B, Q, res, sans_isoles=True)
    f3 = FM.forme(A, B, Q, res, sans_isoles=True, regle="sans_racine")
    ecarts = [(A[i + k].form, A[i + k].root or "", B[j + k].root or "") for i, j, n in f1.blocs for k in range(n)
              if (A[i + k].root is None) != (B[j + k].root is None)]
    s1, s3 = _isoles(f1), _isoles(f3)
    return {"forme_1": f1.forme, "composition_1": f1.composition, "partie_1": CO.contenu(A, f1), "sorte": CO.sorte(A, f1),
            "forme_3": f3.forme, "composition_3": f3.composition, "partie_3": CO.contenu(A, f3),
            "ajoutes": [A[i].form for i, _ in sorted(s3 - s1)], "retires": [A[i].form for i, _ in sorted(s1 - s3)],
            "mots": [A[k].form for i, _, n in f1.blocs for k in range(i, i + n)], "ecarts_racine": ecarts}


def calculer(r, rows: list[dict], Q: set[str]) -> list[dict]:
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    out, ecarts = [], 0
    for x in rows:
        a, b = idx[x["texte_a"]], idx[x["texte_b"]]
        y = lire_paire(T[a].seg.els, T[b].seg.els, Q)
        ecarts += y["forme_1"] != x["forme"] or y["partie_1"] != x["partie_commune"]
        y.update(a=a, b=b)
        out.append(y)
    if ecarts:
        raise SystemExit(f"arrêt : {ecarts} paires dont la première lecture diffère de la table")
    return out


def racine_des_mots(T) -> dict[str, collections.Counter]:
    """Pour chaque forme : combien d'occurrences ont une racine dans l'annotation, combien n'en ont pas."""
    c: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for t in T:
        for e in t.seg.els:
            c[e.form]["à racine" if e.root is not None else "sans racine"] += 1
    return c


def croiser(lignes: list[dict], cle: str) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for x in lignes:
        if x["sorte"]:
            out.setdefault(x[cle], collections.Counter())[x["sorte"]] += 1
    return {k: dict(v) for k, v in out.items()}


def jugements_par_sorte(lignes: list[dict], T, graine: int = GRAINE, tirages: int = TIRAGES_JUGEMENTS) -> dict:
    """M-84 (3) : la part de « oui » de vos jugements, par sorte ; au hasard, les sortes rebattues entre les paires jugées
    de la même validation. Une marque, pas un filtre."""
    from . import variables as VR
    par_textes = {frozenset((" ".join(T[x["a"]].forms), " ".join(T[x["b"]].forms))): k for k, x in enumerate(lignes)}
    jug = [j for j in VR.jugements(par_textes) if lignes[j["paire"]]["sorte"]]
    if not jug:
        return {}
    periodes = collections.defaultdict(list)
    for k, j in enumerate(jug):
        periodes[j["periode"]].append(k)
    sortes = [lignes[j["paire"]]["sorte"] for j in jug]
    oui = [j["reponse"] == "oui" for j in jug]

    def parts(ss):
        n, o = collections.Counter(ss), collections.Counter(s for s, v in zip(ss, oui) if v)
        return {s: o[s] / n[s] for s in n}
    obs = parts(sortes)
    rng = random.Random(graine)
    h = collections.defaultdict(list)
    for _ in range(tirages):
        ss = list(sortes)
        for ks in periodes.values():
            v = [ss[k] for k in ks]
            rng.shuffle(v)
            for k, s in zip(ks, v):
                ss[k] = s
        for s, p in parts(ss).items():
            h[s].append(p)
    out = {}
    for s in CO.SORTES:
        if s not in obs:
            continue
        hs = sorted(h[s])
        out[s] = {"jugements": sortes.count(s), "oui": sum(1 for x, v in zip(sortes, oui) if x == s and v),
                  "part_oui": obs[s], "hasard_moyenne": sum(hs) / len(hs), "hasard_bas": hs[int(.025 * len(hs))],
                  "hasard_haut": hs[int(.975 * len(hs)) - 1],
                  "p_haut": (1 + sum(v >= obs[s] for v in hs)) / (1 + len(hs)),
                  "p_bas": (1 + sum(v <= obs[s] for v in hs)) / (1 + len(hs))}
    out["_"] = {"tirages": tirages, "graine": graine, "jugements": len(jug),
                "periodes": {p: len(k) for p, k in periodes.items()}}
    return out


def _seul_au_milieu(A, B, Q, w) -> bool:
    """Le mot w est un bloc d'un seul mot, hors des bords, avec la règle « sans racine »."""
    f = FM.forme(A, B, Q, sans_isoles=True, regle="sans_racine")
    la, lb = len(A), len(B)
    return any(n == 1 and A[i].form == w and not (i == 0 and j == 0) and not (i + 1 == la and j + 1 == lb)
               for i, j, n in f.blocs)


def controle_isoles(lignes: list[dict], T, Q: set[str], graine: int = GRAINE, tirages: int = TIRAGES_ISOLES) -> dict:
    """M-84 (5) : un mot à racine fréquent (surveillé) seul au milieu est-il un appariement de hasard (constat de M-39) ?
    Paires où un tel mot est dans les deux textes hors des blocs de plusieurs mots : la part où il devient un bloc d'un
    seul mot au milieu, contre la même part quand le second texte est remplacé par un texte tiré de même longueur qui
    contient ce mot."""
    racine = racine_des_mots(T)
    frequents = {w for w in Q if racine[w]["à racine"] > 0}
    par_long: dict[tuple[int, str], list[int]] = collections.defaultdict(list)
    for k, t in enumerate(T):
        for w in set(t.forms) & frequents:
            par_long[(len(t.forms), w)].append(k)
    pop = []
    for x in lignes:
        A, B = T[x["a"]].seg.els, T[x["b"]].seg.els
        res = P.compare(A, B)
        f1 = FM.forme(A, B, Q, res, sans_isoles=True)
        dans = {k for i, _, n in f1.blocs if n > 1 for k in range(i, i + n)}
        ws = sorted({A[i].form for i in range(len(A)) if i not in dans and A[i].form in frequents}
                    & {e.form for e in B})
        for w in ws:                      # le premier mot qui a des textes de même longueur pour le hasard
            cands = [c for c in par_long.get((len(B), w), []) if c not in (x["a"], x["b"])]
            if cands:
                pop.append((x, w, cands))
                break
    obs = sum(_seul_au_milieu(T[x["a"]].seg.els, T[x["b"]].seg.els, Q, w) for x, w, _ in pop)
    rng = random.Random(graine)
    h = []
    for _ in range(tirages):
        v = 0
        for x, w, cands in pop:
            b2 = rng.choice(cands)
            v += _seul_au_milieu(T[x["a"]].seg.els, T[b2].seg.els, Q, w)
        h.append(v)
    n = len(pop)
    return {"paires": n, "observe": obs, "part": obs / n if n else 0, "hasard_moyenne": sum(h) / len(h) / max(n, 1),
            "hasard_max": max(h) / max(n, 1), "p": (1 + sum(v >= obs for v in h)) / (1 + len(h)),
            "tirages": tirages, "graine": graine, "mots_frequents_a_racine": len(frequents)}


def resumer(lignes: list[dict], T) -> dict:
    n = len(lignes)
    racine = racine_des_mots(T)
    mots = collections.Counter(w for x in lignes for w in x["mots"])
    groupes: dict[tuple[str, str], tuple[set, str]] = {}
    for x in lignes:
        if x["partie_1"]:
            g = groupes.setdefault((x["forme_1"], x["partie_1"]), (set(), x["sorte"]))
            g[0].update((x["a"], x["b"]))
    ecarts = collections.Counter(e for x in lignes for e in x["ecarts_racine"])
    change = [x for x in lignes if x["forme_1"] != x["forme_3"]]
    causes_aj = collections.Counter(w for x in lignes if x["partie_1"] != x["partie_3"] for w in x["ajoutes"])
    causes_re = collections.Counter(w for x in lignes if x["partie_1"] != x["partie_3"] for w in x["retires"])
    trans = collections.Counter(f"{x['forme_1']} → {x['forme_3']}" for x in change)
    exemples = []
    for x in sorted(change, key=lambda x: (T[x["a"]].refs[0], T[x["b"]].refs[0]))[:: max(1, len(change) // 30)][:30]:
        exemples.append({"refs": f"{T[x['a']].refs[0]} / {T[x['b']].refs[0]}", "forme_1": x["forme_1"],
                         "partie_1": x["partie_1"], "forme_3": x["forme_3"], "partie_3": x["partie_3"],
                         "ajoutes": x["ajoutes"], "retires": x["retires"]})
    return {
        "paires": n, "par_sorte": dict(collections.Counter(x["sorte"] or "sans partie commune" for x in lignes)),
        "sorte_par_forme": croiser(lignes, "forme_1"), "sorte_par_composition": croiser(lignes, "composition_1"),
        "parties_par_sorte": dict(collections.Counter(s for _, s in groupes.values())),
        "parties_par_sorte_3_textes": dict(collections.Counter(s for t, s in groupes.values() if len(t) >= 3)),
        "mots_frequents": [(w, v, dict(racine[w])) for w, v in mots.most_common(20)],
        "ecarts_racine": [(list(e), v) for e, v in ecarts.most_common(15)], "ecarts_racine_total": sum(ecarts.values()),
        "regle_forme_change": len(change), "regle_part": len(change) / n if n else 0,
        "regle_composition_change": sum(1 for x in lignes if x["composition_1"] != x["composition_3"]),
        "regle_partie_change": sum(1 for x in lignes if x["partie_1"] != x["partie_3"]),
        "regle_transitions": dict(trans.most_common(12)),
        "regle_causes_ajoutes": causes_aj.most_common(15), "regle_causes_retires": causes_re.most_common(15),
        "regle_exemples": exemples, "regle_a_montrer": len(change) / n > SEUIL_MONTRER if n else False,
    }


def ecrire_colonne(chemin, lignes: list[dict]) -> None:
    """Ajoute (ou remplace) la colonne `sorte` de la table de typologie ; les autres colonnes ne changent pas."""
    csv.field_size_limit(10 ** 9)
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        champs, rows = list(rd.fieldnames), list(rd)
    assert len(rows) == len(lignes)
    if "sorte" not in champs:
        champs.append("sorte")
    for x, y in zip(rows, lignes):
        x["sorte"] = y["sorte"]
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)


def ecrire_table(lignes: list[dict], T, chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["refs_a", "refs_b", "forme", "partie_commune", "sorte", "forme_regle_sans_racine",
                    "partie_regle_sans_racine", "mots_seuls_ajoutes", "mots_seuls_retires", "ecarts_racine"])
        for x in lignes:
            w.writerow([", ".join(T[x["a"]].refs), ", ".join(T[x["b"]].refs), x["forme_1"], x["partie_1"], x["sorte"],
                        x["forme_3"], x["partie_3"], " ".join(x["ajoutes"]), " ".join(x["retires"]),
                        " | ".join(f"{a} ({b or '—'} / {c or '—'})" for a, b, c in x["ecarts_racine"])])


def main() -> None:
    import yaml

    from . import corpus as C
    from . import pages
    from . import pages_sortes as PS
    from . import portes as PO
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    res = {}
    for d in params["decoupages"]:
        print(f"sortes : {d} …", flush=True)
        r = R.recenser(units, d, params)
        Q = PO.surveilles(r.textes, params)
        p = SORTIES / "tables" / f"typologie_{d}.csv"
        csv.field_size_limit(10 ** 9)
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        lignes = calculer(r, rows, Q)
        ecrire_colonne(p, lignes)
        ecrire_table(lignes, r.textes, SORTIES / "tables" / f"sortes_{d}.csv")
        s = resumer(lignes, r.textes)
        if d == "souple":
            s["jugements"] = jugements_par_sorte(lignes, r.textes)
            s["isoles"] = controle_isoles(lignes, r.textes, Q)
        res[d] = s
        print(json.dumps({k: v for k, v in s.items() if not isinstance(v, list)}, ensure_ascii=False)[:3000], flush=True)
    (SORTIES / "tables" / "sortes.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "sortes_souple.html").write_text(PS.page(res), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

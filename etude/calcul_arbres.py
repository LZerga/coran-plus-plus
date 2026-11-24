"""Calcul de M-39 : les arbres (python -m etude.calcul_arbres). Écrit sorties/arbres_souple.html et
sorties/tables/arbres_*.csv / arbres.json. Exploratoire : n'entre pas dans le calcul principal."""

from __future__ import annotations

import collections
import csv
import json
import statistics
import subprocess
import sys
import time

import yaml

from . import ajza as AJ
from . import arbres as AR
from . import corpus as C
from . import pairs as P
from . import portes as PO
from . import recensement as R
from . import variations as V
from .chemins import ETUDE_DIR, SORTIES


def textes_de(units, d, params):
    segs = V.load_segments(units, d)
    types, occ = V.segment_types(segs)
    return [R.Texte(k, s, occ[k], R.niveau(len(s.els), params["niveaux"])) for k, s in enumerate(types)]


def ancre(mots, surv) -> bool:
    return any(m not in surv for m in mots)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    code = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
    units = C.load()
    out = {"code": code, "date": time.strftime("%Y-%m-%d"), "decoupages": {}}
    dessins = {}
    for d in params["decoupages"]:
        print(f"{d} : textes …", flush=True)
        T = textes_de(units, d, params)
        F = [t.forms for t in T]
        S = {t.k: t.suras for t in T}
        ref = {t.k: t.refs[0] for t in T}
        surv = PO.surveilles(T, params)
        aj = AJ.ajza(F)
        res = {"textes": len(F)}
        # 4. couverture par les débuts et les fins
        pre, suf = AR.prefixe_commun(F), AR.prefixe_commun(F, inverse=True)
        res["debut_commun"] = {k: sum(x >= k for x in pre) for k in (1, 2, 3, 4)}
        res["fin_commune"] = {k: sum(x >= k for x in suf) for k in (1, 2, 3, 4)}
        res["debut_ou_fin_2"] = sum(a >= 2 or b >= 2 for a, b in zip(pre, suf))
        res["debut_ancre_2"] = sum(x >= 2 and ancre(f[:2], surv) for x, f in zip(pre, F))
        res["fin_ancree_2"] = sum(x >= 2 and ancre(f[-2:], surv) for x, f in zip(suf, F))
        res["positions_ajza"] = dict(AR.positions_ajza(F, aj))
        # 5. les أجزاء fermés comme nœuds
        res["divisions"] = AR.divisions(F, aj)
        apt = AR.arbres_par_texte(F, aj)
        apt_anc = [0] * len(F)
        for g, ts in aj.items():
            if len(g) >= 2 and ancre(g, surv):
                for k in ts:
                    apt_anc[k] += 1
        res["arbres_par_texte"] = {"median": statistics.median(apt), "max": max(apt), "aucun": sum(x == 0 for x in apt),
                                   "median_ancres": statistics.median(apt_anc), "aucun_ancre": sum(x == 0 for x in apt_anc)}
        out["decoupages"][d] = res
        if d != "souple":
            continue

        # 2. les troncs des dessins, choisis par une règle
        el = {}
        for t in T:
            for e in t.seg.els:
                el.setdefault(e.form, e)
        debuts = collections.Counter(tuple(f[:2]) for f in F if len(f) >= 3 and ancre(f[:2], surv))
        fins = collections.Counter(tuple(f[-2:]) for f in F if len(f) >= 3 and ancre(f[-2:], surv))
        ta, tb = debuts.most_common(1)[0][0], fins.most_common(1)[0][0]
        tc = max((g for g in aj if len(g) >= 4), key=lambda g: (len(aj[g]), g))
        with open(SORTIES / "tables" / "cadres_xy_souple.csv", encoding="utf-8-sig", newline="") as f:
            cx = [r for r in csv.DictReader(f)]
        cand = [r for r in cx if int(r["textes"]) >= 20 and ancre(r["x"].split(), surv) and ancre(r["y"].split(), surv)]
        rd = max(cand, key=lambda r: (int(r["remplissages"]), int(r["textes"])))
        tdx, tdy = tuple(rd["x"].split()), tuple(rd["y"].split())
        # un arbre droit, au début des segments seulement (le tronc ouvre le texte)
        a = AR.compresser(AR.construire([(k, tuple(f[2:])) for k, f in enumerate(F) if tuple(f[:2]) == ta], ta))
        b = AR.compresser(AR.construire([(k, tuple(f[:-2][::-1])) for k, f in enumerate(F) if tuple(f[-2:]) == tb],
                                        tuple(reversed(tb))))
        c_ap, c_av = AR.arbre_droit(F, tc), AR.arbre_inverse(F, tc)
        rempl = AR.fuseau(F, tdx, tdy, params["ajza"]["trou_max"])
        dessins = {
            "a": (AR.svg_arbre(AR.elaguer(a, 3), None, S, ref, "arbre droit"), a, ta),
            "b": (AR.svg_arbre(None, AR.elaguer(b, 3), S, ref, "arbre inversé"), b, tb),
            "c": (AR.svg_arbre(AR.elaguer(c_ap, 2, max_enfants=7), AR.elaguer(c_av, 2, max_enfants=7), S, ref, "deux faces"), c_ap, tc),
            "d": (AR.svg_fuseau(F, tdx, tdy, rempl, S, ref), rempl, (tdx, tdy)),
        }
        res["dessins"] = {"a": " ".join(ta), "b": " ".join(tb), "c": " ".join(tc), "d": f"{rd['x']} … {rd['y']}",
                          "a_textes": a.n, "b_textes": b.n, "c_textes": len(aj[tc]), "d_textes": len(rempl),
                          "d_textes_table": int(rd["textes"]), "d_remplissages": len(set(rempl.values()))}

        # 3. les types sont-ils des arbres ?
        print("formes des paires …", flush=True)
        idx = {" ".join(f): k for k, f in enumerate(F)}
        E = [t.seg.els for t in T]
        mat = collections.defaultdict(collections.Counter)
        mat2 = collections.defaultdict(collections.Counter)
        lignes = []
        with open(SORTIES / "tables" / "typologie_souple.csv", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                ka, kb = idx[r["texte_a"]], idx[r["texte_b"]]
                fo, mots = AR.forme(E[ka], E[kb])
                mat[r["type"]][fo] += 1
                fo2, _ = AR.forme(E[ka], E[kb], surv)
                mat2[r["type"]][fo2] += 1
                lignes.append({"type": r["type"], "forme": fo, "forme_sans_mots_surveilles_isoles": fo2, "mots_dans_les_troncs": mots, "texte_a": r["texte_a"],
                               "refs_a": r["refs_a"], "texte_b": r["texte_b"], "refs_b": r["refs_b"]})
        res["formes"] = {t: dict(v) for t, v in mat.items()}
        res["formes_ancrees"] = {t: dict(v) for t, v in mat2.items()}
        with open(SORTIES / "tables" / "arbres_formes_souple.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)

        # 6. problèmes
        print("problèmes …", flush=True)
        suite = collections.defaultdict(set)              # mot -> mots qui le suivent (bord compris)
        txt = collections.defaultdict(set)
        for k, f in enumerate(F):
            for i, m in enumerate(f):
                suite[m].add(f[i + 1] if i + 1 < len(f) else AR.FIN)
                txt[m].add(k)
        deg_s = [len(suite[m]) for m in suite if len(txt[m]) >= 2 and m in surv]
        deg_a = [len(suite[m]) for m in suite if len(txt[m]) >= 2 and m not in surv]
        top_s = sorted((m for m in txt if m in surv), key=lambda m: -len(txt[m]))[:3]
        tailles_s = {m: AR.taille(AR.arbre_droit(F, (m,))) for m in top_s}
        top_a = sorted((m for m in txt if m not in surv), key=lambda m: -len(txt[m]))[:3]
        tailles_a = {m: AR.taille(AR.arbre_droit(F, (m,))) for m in top_a}
        res["explosion"] = {"degre_median_surveilles": statistics.median(deg_s), "degre_median_ancres": statistics.median(deg_a),
                            "mots_surveilles": len(deg_s), "mots_ancres": len(deg_a),
                            "taille_surveilles": {m: (len(txt[m]), v) for m, v in tailles_s.items()},
                            "taille_ancres": {m: (len(txt[m]), v) for m, v in tailles_a.items()}}
        # fuseaux : branches d'un seul texte, x suivi de y, y précédé de x (cadres ancrés d'au moins 10 textes)
        prs = []
        tx = lambda mots: {k for k, _ in AR.occurrences(F, tuple(mots))}
        for r in cx:
            if r["mots_frequents"] == "True" or int(r["textes"]) < 10:
                continue
            x, y = tuple(r["x"].split()), tuple(r["y"].split())
            rm = AR.fuseau(F, x, y, params["ajza"]["trou_max"])
            if not rm:
                continue
            cnt = collections.Counter(rm.values())
            nx, ny = len(tx(x)), len(tx(y))
            prs.append({"cadre": f"{r['x']} … {r['y']}", "textes": len(rm), "x_textes": nx, "y_textes": ny,
                        "x_suivi_de_y": round(len(rm) / nx, 3), "y_precede_de_x": round(len(rm) / ny, 3),
                        "branches": len(cnt), "branches_seules": sum(v == 1 for v in cnt.values()),
                        "textes_seuls": round(sum(v for v in cnt.values() if v == 1) / len(rm), 3)})
        with open(SORTIES / "tables" / "arbres_fuseaux_souple.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(prs[0]))
            w.writeheader()
            w.writerows(prs)
        res["fuseaux"] = {"cadres": len(prs),
                          "textes_seuls_median": statistics.median(p["textes_seuls"] for p in prs),
                          "x_suivi_de_y_median": statistics.median(p["x_suivi_de_y"] for p in prs),
                          "y_precede_de_x_median": statistics.median(p["y_precede_de_x"] for p in prs),
                          "un_cote_fort": sum(max(p["x_suivi_de_y"], p["y_precede_de_x"]) >= 0.5 for p in prs),
                          "deux_faibles": sum(max(p["x_suivi_de_y"], p["y_precede_de_x"]) < 0.1 for p in prs)}
        # branches sœurs qui ne diffèrent que par une lettre ou un pronom (même base), ou par la racine seule
        sœurs = collections.Counter()
        exemples = collections.defaultdict(list)
        for g, ts in aj.items():
            if len(g) < 2:
                continue
            for cote in ("après", "avant"):
                mots = set()
                for k in ts:
                    for _, i in AR._occ_dans(F, g, k):
                        j = i + len(g) if cote == "après" else i - 1
                        if 0 <= j < len(F[k]):
                            mots.add(F[k][j])
                mots = sorted(mots)
                for u in range(len(mots)):
                    for v in range(u + 1, len(mots)):
                        c = P.code(el[mots[u]], el[mots[v]])
                        nom = {1: "une lettre", 2: "un pronom", 3: "même racine"}.get(c, "autre")
                        sœurs[nom] += 1
                        if nom != "autre" and len(exemples[nom]) < 6:
                            exemples[nom].append(f"{' '.join(g)} : {mots[u]} / {mots[v]}")
        res["soeurs"] = dict(sœurs)
        res["soeurs_exemples"] = dict(exemples)
    out["secondes"] = round(time.time() - t0, 1)
    (SORTIES / "tables" / "arbres.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    from . import pages_arbres as PA
    (SORTIES / "arbres_souple.html").write_text(PA.page(out, dessins), encoding="utf-8")
    print("FIN", out["secondes"], flush=True)


if __name__ == "__main__":
    main()

"""Calcul de M-41 : essai de lecture de trois arbres (python -m etude.calcul_lecture). Écrit
sorties/lecture_arbres_souple.html et sorties/tables/lecture_arbres.json. Exploratoire."""

from __future__ import annotations

import collections
import csv
import json
import subprocess
import sys
import time
from types import SimpleNamespace

import yaml

from . import ajza as AJ
from . import arbres as AR
from . import corpus as C
from . import lecture as LE
from . import pairs as P
from . import portes as PO
from . import regles as RG
from . import variations as V
from .calcul_arbres import ancre, textes_de
from .chemins import ETUDE_DIR, SORTIES


def _csv(nom):
    with open(SORTIES / "tables" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- les trois troncs (règles du protocole M-41)

def tronc_cloture(units, T) -> tuple[tuple[str, ...], dict]:
    """Le premier couple « se remplacent » des classes dont les deux mots sont des mots de fin de verset (au moins la
    moitié de leurs occurrences finissent le verset) ; le tronc est celui des deux qui a le plus de textes."""
    occ, fin = collections.Counter(), collections.Counter()
    for s in V.load_segments(units, "aya"):
        for e in s.els:
            occ[e.form] += 1
        if s.els:
            fin[s.els[-1].form] += 1
    est_fin = lambda w: occ[w] and fin[w] / occ[w] >= 0.5          # noqa: E731
    rows = sorted((r for r in _csv("classes_souple.csv") if r["lecture"] == "se remplacent"),
                  key=lambda r: -int(r["paires_de_textes"]))
    r = next(r for r in rows if est_fin(r["mot_a"]) and est_fin(r["mot_b"]))
    nt = collections.Counter(w for t in T for w in set(t.forms))
    w = max((r["mot_a"], r["mot_b"]), key=lambda m: (nt[m], m))
    return (w,), {"couple": f"{r['mot_a']} / {r['mot_b']}", "paires": int(r["paires_de_textes"]),
                  "part_fin": {m: round(fin[m] / occ[m], 3) for m in (r["mot_a"], r["mot_b"])}}


def tronc_lettre(T, F, surv) -> tuple[tuple[str, ...], dict]:
    """La lettre collée qui sépare le plus souvent deux branches sœurs après un جزء fermé ancré d'au moins 2 mots, et
    le جزء qui porte le plus de ces sœurs (à égalité, le plus de textes)."""
    el = {}
    for t in T:
        for e in t.seg.els:
            el.setdefault(e.form, e)
    aj = AJ.ajza(F)
    pref, poids = collections.Counter(), collections.Counter()
    for g, ts in aj.items():
        if len(g) < 2 or not ancre(g, surv):
            continue
        mots = collections.Counter()
        for k in ts:
            for _, i in AR._occ_dans(F, g, k):
                j = i + len(g)
                if j < len(F[k]):
                    mots[F[k][j]] += 1
        for a in mots:
            for b in mots:
                if a != b and b.endswith(a) and P.code(el[a], el[b]) == 1:
                    p = b[: len(b) - len(a)]
                    pref[p] += 1
                    poids[(g, p)] += min(mots[a], mots[b])
    lettre = pref.most_common(1)[0][0]
    g = max((g for (g, p) in poids if p == lettre), key=lambda g: (poids[(g, lettre)], len(aj[g]), g))
    return g, {"lettre": lettre, "fois": pref[lettre], "lettres": dict(pref.most_common(6)), "soeurs_du_jaz": poids[(g, lettre)]}


def tronc_fuseau() -> tuple[tuple[str, ...], tuple[str, ...], dict]:
    """L'exemple du problème 3 : le cadre « x … y » de la table où y est précédé de x dans 61 % de ses textes et x
    suivi de y dans 1,1 %."""
    rows = [r for r in _csv("arbres_fuseaux_souple.csv")
            if abs(float(r["y_precede_de_x"]) - 0.607) < 0.0006 and abs(float(r["x_suivi_de_y"]) - 0.011) < 0.0006]
    assert len(rows) == 1, rows
    r = rows[0]
    x, y = r["cadre"].split(" … ")
    return tuple(y.split()), tuple(x.split()), {k: r[k] for k in ("cadre", "textes", "x_textes", "y_textes", "x_suivi_de_y", "y_precede_de_x")}


# ---------------------------------------------------------------- lecture d'un arbre

def lire(tronc, F, T, el, occ, rime, groupes, catalogue, pr) -> dict:
    L = LE.lignes(F, tronc)
    ref = {t.k: t.refs[0] for t in T}
    n = len(L)
    textes = {x.k for x in L}
    refs = [r for k in textes for r, _ in occ.get(k, [])]
    place = collections.Counter("tout le segment" if x.avant == AR.FIN and x.apres == AR.FIN else
                                "début" if x.avant == AR.FIN else "fin" if x.apres == AR.FIN else "milieu" for x in L)
    fins = [f for k in textes for _, f in occ.get(k, [])]
    out = {"tronc": " ".join(tronc), "lignes": n, "textes": len(textes), "occurrences": len(refs),
           "sourates": len({int(r.split(':')[0]) for r in refs}), "place": dict(place),
           "fin_de_verset": sum(fins) / len(fins) if fins else 0}
    faces = {}
    for cote in ("avant", "après"):
        br = LE.branches(L, cote)
        rows = []
        for w, ls in br.items():
            ks = {L[i].k for i in ls}
            o = [(r, f) for k in ks for r, f in occ.get(k, [])]
            rm = collections.Counter(rime.get(r, "") for r, _ in o)
            rows.append({"mot": w, "lignes": len(ls), "part": len(ls) / n,
                         "sourates": len({int(r.split(':')[0]) for r, _ in o}),
                         "fin_de_verset": sum(f for _, f in o) / len(o) if o else 0,
                         "rime": rm.most_common(1)[0][0] if rm else "", "rime_part": rm.most_common(1)[0][1] / len(o) if o else 0})
        faces[cote] = {"branches": rows, "nombre": len(br), "liberte": LE.liberte_noeud(br),
                       "liberte_bases": LE.liberte_noeud(br, el), "jumelles": LE.jumelles(br, el),
                       "harris": LE.harris(F, tronc, cote)}
    out["faces"] = faces
    out["chemins"] = LE.chemins(L, pr["lignes_min"], pr["souvent_min"])
    out["absences"] = LE.absences(L, 3)
    out["croise"] = [{"avant": a, "apres": b, "lignes": v} for (a, b), v in LE.croise(L).items()]
    out["concordance"] = LE.concordance(F, L, ref)
    # ajoutés après la première lecture (hors protocole) : formes jumelles du tronc, tronc prolongé jusqu'à la jointure
    out["jumeaux"] = LE.troncs_jumeaux(F, tronc, el)
    et = LE.etendre(F, tronc)
    out["etendu"] = None
    if et != tuple(tronc):
        Le = LE.lignes(F, et)
        out["etendu"] = {"tronc": " ".join(et), "lignes": len(Le),
                         "avant": [{"mot": w, "lignes": len(v)} for w, v in LE.branches(Le, "avant").items()],
                         "apres": [{"mot": w, "lignes": len(v)} for w, v in LE.branches(Le, "après").items()],
                         "chemins": LE.chemins(Le, pr["lignes_min"], pr["souvent_min"]),
                         "absences": LE.absences(Le, 3),
                         "croise": [{"avant": a, "apres": b, "lignes": v} for (a, b), v in LE.croise(Le).items()]}
    # face aux autres vues
    gs = collections.Counter()
    hors = 0
    for k in textes:
        g = groupes.get(" ".join(F[k]))
        if g:
            gs.update(g)
        else:
            hors += 1
    t = " ".join(tronc)
    fiches = {r["cadre"] for r in catalogue if f" {t} " in f" {r['cadre']} "}
    out["autres_vues"] = {"familles": len(gs), "textes_hors_familles": hors,
                          "plus_grande_famille": gs.most_common(1)[0][1] if gs else 0,
                          "fiches_du_catalogue": len(fiches), "fiches": sorted(fiches)[:12]}
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    code = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
    units = C.load()
    T = textes_de(units, "souple", params)
    F = [t.forms for t in T]
    S = {t.k: t.suras for t in T}
    ref = {t.k: t.refs[0] for t in T}
    surv = PO.surveilles(T, params)
    el = {}
    for t in T:
        for e in t.seg.els:
            el.setdefault(e.form, e)
    occ = RG.occurrences(units, SimpleNamespace(textes=T, decoupage="souple"))
    rime = RG.rimes(units)
    groupes = collections.defaultdict(set)
    for r in _csv("noyaux_souple.csv"):
        groupes[r["texte"]].add(r["groupe"])
    catalogue = _csv("catalogue_souple.csv")
    pr = params["regles"]

    t1, i1 = tronc_cloture(units, T)
    t2, i2 = tronc_lettre(T, F, surv)
    t3, x3, i3 = tronc_fuseau()
    print("troncs :", t1, t2, t3, flush=True)
    out = {"code": code, "date": time.strftime("%Y-%m-%d"), "arbres": []}
    dessins = []
    for nom, tr, info in (("la clôture", t1, i1), ("l'ajout d'une lettre", t2, i2), ("le fuseau inégal", t3, i3)):
        lec = lire(tr, F, T, el, occ, rime, groupes, catalogue, pr)
        lec["nom"], lec["choix"] = nom, info
        out["arbres"].append(lec)
        ap, av = AR.arbre_droit(F, tr), AR.arbre_inverse(F, tr)
        d = AR.svg_arbre(AR.elaguer(ap, 2, max_enfants=7), AR.elaguer(av, 2, max_enfants=7), S, ref, nom)
        if nom == "le fuseau inégal":
            d += AR.svg_fuseau(F, x3, t3, AR.fuseau(F, x3, t3, params["ajza"]["trou_max"]), S, ref)
        dessins.append(d)
    out["secondes"] = round(time.time() - t0, 1)
    (SORTIES / "tables" / "lecture_arbres.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import pages_lecture as PL
    (SORTIES / "lecture_arbres_souple.html").write_text(PL.page(out, dessins), encoding="utf-8")
    print("FIN", out["secondes"], flush=True)


if __name__ == "__main__":
    main()

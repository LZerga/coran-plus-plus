"""Tout recalculer et écrire les pages :  ../.venv/Scripts/python.exe -m etude [--ouvrir]"""

from __future__ import annotations

import datetime
import hashlib
import json
import subprocess
import sys
import time
import webbrowser

import yaml

from . import corpus as C
from . import groupes as G
from . import pages
from . import pages_groupes as PG
from . import pages_portes as PP
from . import portes as PO
from . import pages_reseau as PR
from . import reseau as RS
from . import regles as RG
from . import pages_regles as PRG
from . import catalogue as CT
from . import pages_catalogue as PCT
from . import surgeneration as SG
from . import pages_surgeneration as PSG
from . import classes as CL
from . import pages_classes as PCL
from . import ajza as AJ
from . import pages_ajza as PAJ
from . import typologie as TY
from . import pages_typologie as PTY
from . import mots as MO
from . import formules as FO
from . import pages_formules as PFO
from . import pages_mots as PMO
from . import calcul_parties as CPA
from . import pages_parties as PPA
from . import variations as V
from . import recensement as R
from .chemins import ETUDE_DIR, SORTIES


def version_du_code() -> str:
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
        sale = subprocess.run(["git", "status", "--porcelain", "etude", "parametres.yaml"], cwd=ETUDE_DIR,
                              capture_output=True, text=True).stdout.strip()
        return h + (" (modifié)" if sale else "")
    except OSError:
        return "inconnue"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")       # la console Windows ne sait pas écrire « → » quand la sortie est redirigée
    t0 = time.time()
    texte_params = (ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8")
    params = yaml.safe_load(texte_params)
    units = C.load()
    rec, res, has, e2, res2 = {}, {}, {}, {}, {}
    por, has_p, res_p, crit = {}, {}, {}, {}
    rese, res_r, t3, res3, t4, res4 = {}, {}, {}, {}, {}, {}
    cat, res5, t7, res7, t6, res6 = {}, {}, {}, {}, {}, {}
    aj, cxy, res_aj = {}, {}, {}
    typ, res_ty = {}, {}
    mo, res_mo = {}, {}
    fo, res_fo = {}, {}
    pa, res_pa = {}, {}
    versets = [[e.form for e in x.els] for x in V.load_segments(units, "aya")]
    for d in params["decoupages"]:
        print(f"recensement : {d} …", flush=True)
        rec[d] = R.recenser(units, d, params)
        res[d] = R.resume(rec[d])
        print(f"contrôle au hasard : {d} …", flush=True)
        has[d] = R.hasard(rec[d], params)
        print(f"porte et fiches : {d} …", flush=True)
        por[d] = PO.ouvrir(rec[d], params)
        has_p[d] = PO.hasard(rec[d], por[d], params)
        t, ok = PO.critere_deux_zones(has_p[d], params)
        crit[d] = {"hasard_deux_zones": round(t, 4), "gardees": ok}
        PO.noter_hasard(por[d], has_p[d])
        res_p[d] = PO.resume(por[d], has_p[d], params)
        print(f"groupes et cadres : {d} …", flush=True)
        vue_var = PO.vue_familles(por[d].fiches, params)                        # M-46 : sans les ponts « bases », « racines »
        e2[d] = G.etage2(rec[d], params, aretes=[(f.a, f.b) for f in vue_var])      # lot 2 bis (M-18)
        print(f"réseau : {d} …", flush=True)
        rese[d] = RS.construire(rec[d], vue_var, e2[d].groupes, versets)
        res_r[d] = RS.resume(rese[d])
        print(f"règles : {d} …", flush=True)
        # lot 3 : M-40, Coran entier (vues « variation » et « à vérifier » de la porte, mots surveillés du Coran entier)
        vue_av = PO.vue_a_part(por[d].fiches, params)
        t3[d] = RG.etage3(units, rec[d], e2[d], params, vue_var, vue_av)
        print(f"cadres courts : {d} …", flush=True)
        t4[d] = RG.etage4(units, rec[d], e2[d], params)                         # lot 4 (M-26), en تكرارات (M-40)
        res4[d] = RG.resume4(t4[d], params)
        cat[d] = CT.construire({"3": t3[d], "4": t4[d].analyse}, params)            # lot 5 (M-28, M-40)
        res5[d] = CT.resume(cat[d])
        # étape 7 (M-29) : seule exception de M-40, elle garde ses règles apprises sur la moitié A (porte de travail
        # et mots fréquents de la moitié A, M-23, M-24), car deviner un texte demande une partie cachée
        print(f"surgénération : {d} …", flush=True)
        moitie_a, _ = RG.moities(params)
        por_a = PO.ouvrir(rec[d], params, moitie_a)
        var_a, av_a = PO.vue_familles(por_a.fiches, params), PO.vue_a_part(por_a.fiches, params)
        e2_a = G.etage2(rec[d], params, aretes=[(f.a, f.b) for f in var_a])
        t3_test = RG.etage3(units, rec[d], e2_a, params, var_a, av_a, mode="test")
        t4_test = RG.analyser(units, rec[d], [(c.cadre, c.textes, "variation") for c in t4[d].cadres], params, mode="test")
        t7[d] = SG.etage7({"3": t3_test, "4": t4_test}, params)
        res7[d] = SG.resume(t7[d])
        t6[d] = CL.etage6(rec[d], vue_var, params)                                  # étape 6, en تكرارات (M-40)
        res6[d] = CL.resume(t6[d])
        F_d = [t.forms for t in rec[d].textes]                                       # أجزاء, cadres x … y (M-34)
        aj[d] = AJ.ajza(F_d)
        cxy[d] = AJ.cadres_xy(F_d, por[d].surveilles, trou_min=params["ajza"]["trou_min"], trou_max=params["ajza"]["trou_max"])
        res_aj[d] = AJ.resume(aj[d], cxy[d], F_d)
        occ_d = RG.occurrences(units, rec[d])
        fo[d] = FO.formules(rec[d], aj[d], por[d].surveilles, occ_d,                           # M-48
                            params.get("formules", {}).get("mots_min", 3),
                            FO.waw_detachee(units) if params.get("formules", {}).get("couper_waw_finale") else None)
        res_fo[d] = FO.resume(fo[d])
        typ[d] = TY.classer(rec[d], por[d].fiches, cxy[d], params, por[d].surveilles)   # typologie (M-35 ; M-58 : par la forme)
        res_ty[d] = TY.resume(typ[d])
        pa[d], res_pa[d] = CPA.calculer(units, rec[d], typ[d], occ_d, {f.texte: f.occurrences for f in fo[d]})  # M-65
        mo[d] = MO.remplacements(rec[d], typ[d], por[d].surveilles)                # typologie des mots (M-37, M-61)
        res_mo[d] = MO.resume(mo[d])
        res3[d] = RG.resume(t3[d], params)
        res2[d] = G.resume(e2[d], rec[d], params["groupes"]["ecart_max"])
    recouv = R.recouvrement(rec["souple"], rec["aya"])
    journal = {
        "date": datetime.date.today().isoformat(), "code": version_du_code(),
        "parametres": params, "parametres_empreinte": hashlib.sha256(texte_params.encode()).hexdigest()[:10],
        "tirages": params["hasard"]["tirages"], "sources": units.attrs.get("sources", {}),
        "resultats": res, "hasard": has, "lot1bis": res_p, "lot1bis_hasard": has_p, "deux_zones": crit, "lot2": res2, "reseau": res_r, "regles": res3, "cadres_courts": res4, "catalogue": res5, "surgeneration": res7, "classes": res6, "ajza": res_aj, "typologie": res_ty, "parties": res_pa, "mots": res_mo, "formules": res_fo, "recouvrement": recouv, "secondes": round(time.time() - t0, 1),
    }
    tables = SORTIES / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    for d, r in rec.items():
        R.table_paires(r).to_csv(tables / f"paires_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_paires(r, r.paires_c).to_csv(tables / f"paires_niveau_C_{d}.csv", index=False, encoding="utf-8-sig")
        R.table_repetitions(r).to_csv(tables / f"repetitions_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"paires_{d}.html").write_text(pages.page_paires(r), encoding="utf-8")
        G.table_noyaux(e2[d], r).to_csv(tables / f"noyaux_{d}.csv", index=False, encoding="utf-8-sig")
        G.table_cadres(e2[d], r).to_csv(tables / f"cadres_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"groupes_{d}.html").write_text(PG.page_groupes(r, e2[d]), encoding="utf-8")
        (SORTIES / f"cadres_{d}.html").write_text(PG.page_cadres(r, e2[d]), encoding="utf-8")
        PO.table_fiches(r, por[d]).to_csv(tables / f"fiches_{d}.csv", index=False, encoding="utf-8-sig")
        PO.table_tachabuh(r, por[d]).to_csv(tables / f"tachabuh_{d}.csv", index=False, encoding="utf-8-sig")   # M-46
        (SORTIES / f"portes_{d}.html").write_text(PP.page_portes(r, por[d], has_p[d], params, (crit[d]["hasard_deux_zones"], crit[d]["gardees"])), encoding="utf-8")
        for v in PO.VUES:
            if v != "formule":
                (SORTIES / f"vue_{v}_{d}.html").write_text(PP.page_vue(r, por[d], v, params), encoding="utf-8")
        (SORTIES / f"vue_formule_{d}.html").write_text(PP.page_partage(r, por[d], params), encoding="utf-8")   # M-48 bis
        for v in PP.SOUS_PARTAGE:
            (SORTIES / f"vue_{v}_{d}.html").write_text(PP.page_vue(r, por[d], v, params), encoding="utf-8")
        RS.table_carres(r, rese[d]).to_csv(tables / f"carres_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"reseau_{d}.html").write_text(PR.page_reseau(r, rese[d]), encoding="utf-8")
        RG.table_cases(t3[d]).to_csv(tables / f"cases_{d}.csv", index=False, encoding="utf-8-sig")
        RG.table_regles(t3[d]).to_csv(tables / f"regles_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"regles_{d}.html").write_text(PRG.page_regles(r, t3[d], params), encoding="utf-8")
        RG.table_cases(t4[d].analyse).to_csv(tables / f"cases_courts_{d}.csv", index=False, encoding="utf-8-sig")
        RG.table_regles(t4[d].analyse).to_csv(tables / f"regles_courts_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"cadres_courts_{d}.html").write_text(PRG.page_cadres_courts(r, t4[d], params), encoding="utf-8")
        CT.table(cat[d]).to_csv(tables / f"catalogue_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"catalogue_{d}.html").write_text(PCT.page_catalogue(r, cat[d], params), encoding="utf-8")
        SG.table_cadres(t7[d]).to_csv(tables / f"surgeneration_cadres_{d}.csv", index=False, encoding="utf-8-sig")
        SG.table_predictions(t7[d]).to_csv(tables / f"predictions_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"surgeneration_{d}.html").write_text(PSG.page_surgeneration(r, t7[d]), encoding="utf-8")
        CL.table(t6[d]).to_csv(tables / f"classes_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"classes_{d}.html").write_text(PCL.page_classes(r, t6[d], params), encoding="utf-8")
        AJ.table_ajza(aj[d], r).to_csv(tables / f"ajza_{d}.csv", index=False, encoding="utf-8-sig")
        AJ.table_cadres(cxy[d], r, [t.forms for t in r.textes]).to_csv(tables / f"cadres_xy_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"ajza_{d}.html").write_text(PAJ.page_ajza(r, aj[d], cxy[d]), encoding="utf-8")
        FO.table(fo[d]).to_csv(tables / f"formules_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"formules_{d}.html").write_text(PFO.page_formules(fo[d], d), encoding="utf-8")
        TY.table(typ[d], r).to_csv(tables / f"typologie_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"typologie_{d}.html").write_text(PTY.page_typologie(r, typ[d]), encoding="utf-8")
        CPA.ecrire(d, r, pa[d], res_pa[d])                                       # M-65 : les fiches des parties communes
        MO.table(mo[d], r).to_csv(tables / f"mots_{d}.csv", index=False, encoding="utf-8-sig")
        (SORTIES / f"mots_{d}.html").write_text(PMO.page_mots(r, mo[d]), encoding="utf-8")
    (SORTIES / "repetitions.html").write_text(pages.page_repetitions(rec["souple"]), encoding="utf-8")
    from . import calcul_ensembles as CEN
    journal["ensembles"] = CEN.calculer(units)                 # M-52 : second moteur, ensembles des صيغ
    from . import typologie_exemples as TEX                    # M-55 : la typologie en exemples
    journal["typologie_exemples"] = TEX.ecrire()
    from . import calcul_cases as CCA                          # M-53 : les cases et leurs ensembles
    journal["cases"] = CCA.calculer(units, rec["souple"], cxy["souple"], fo["souple"], por["souple"].surveilles)
    pages.ecrire_versets(units, SORTIES)                      # M-42 : les références s'ouvrent sur le verset
    pages.refaire_nav(SORTIES)                                # les pages faites hors du calcul gardent la même navigation
    from . import validation as VA
    VA.ecrire_validations()
    (SORTIES / "chiffres.html").write_text(pages.page_accueil(res, has, recouv, journal, PP.section_accueil(res_p, has_p, crit) + PR.section_accueil(res_r) + PRG.section_accueil(res3) + PRG.section_accueil4(res4) + PCT.section_accueil(res5) + PSG.section_accueil(res7) + PCL.section_accueil(res6) + PAJ.section_accueil(res_aj) + PFO.section_accueil(res_fo["souple"]) + PTY.section_accueil(res_ty) + PPA.section_accueil(res_pa) + PMO.section_accueil(res_mo) + PG.section_accueil(res2, e2, rec)), encoding="utf-8")
    (SORTIES / "journal_calcul.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    from . import plan as PL
    PL.ecrire(SORTIES)                                         # M-51 : accueil en carte, archives
    print(f"fait en {journal['secondes']} s → {SORTIES / 'index.html'}")
    if "--ouvrir" in sys.argv:
        webbrowser.open((SORTIES / "index.html").as_uri())


if __name__ == "__main__":
    main()

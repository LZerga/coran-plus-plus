"""Le calcul entier (M-95) : une seule commande refait toute l'étude, dans l'ordre, depuis un code enregistré.

    ../.venv/Scripts/python.exe -m etude.tout [--essai] [--reprendre] [--ouvrir]

- refuse de partir si le code de l'étude (`etude/`, `parametres.yaml`) n'est pas enregistré dans git, sauf `--essai`
  (le calcul est alors marqué « essai » et ne peut pas servir à arrêter la description) ;
- lance chaque étape dans un processus à part, dans l'ordre ci-dessous, et s'arrête à la première erreur ;
- écrit `tables/calcul_entier.json` : le code, la date, chaque étape avec son code, sa durée et son code de retour ;
- `--reprendre` (M-138) : après un arrêt, garde les étapes réussies et repart de celle qui a échoué. À n'employer que si la
  correction ne touche pas les étapes gardées ; le code de chacune reste écrit.

Ne sont pas refaits : les pages d'archives (essais rangés) et les résultats des anciennes validations (comptes rendus
datés ; leurs clés et vos réponses ne changent pas). Les tirages à l'aveugle ne sont jamais refaits."""

from __future__ import annotations

import datetime
import json
import subprocess
import sys
import time
import webbrowser
from concurrent.futures import ThreadPoolExecutor

from . import trace
from .chemins import ETUDE_DIR, SORTIES

ETAPES = [   # (nom, arguments de python)
    ("calcul principal : recensement, porte, description, registre, analyse", ["-m", "etude"]),
    ("sorte des mots de la partie commune (M-84)", ["-m", "etude.sortes"]),
    ("répétition (M-89)", ["-m", "etude.repetition"]),
    ("un texte tout entier dans l'autre (M-140)", ["-m", "etude.entiers"]),
    ("seconde lecture (M-83)", ["-m", "etude.seconde_lecture"]),
    ("mot seul au milieu (M-87)", ["-m", "etude.structure"]),
    ("squelettes (M-66)", ["-m", "etude.squelettes"]),
    ("tableau général de la typologie (M-59)", ["-m", "etude.tableau"]),
    ("pages de la typologie (M-74)", ["-m", "etude.pages_typologie"]),
    ("typologie des mots (M-103)", ["-m", "etude.typologie_mots"]),
    ("dégradé des vues (M-62)", ["-m", "etude.degrade"]),
    ("couverture (M-42)", ["-m", "etude.calcul_couverture"]),
    ("ce qui reste hors des portes (M-128)", ["-m", "etude.dehors"]),
    ("composition des mots (M-99)", ["-m", "etude.composition"]),
    ("essai M-96 : base et racine, ordre inverse", ["-m", "etude.essai_m96"]),
    ("essai M-98 : le mot pris loin de la partie commune", ["-m", "etude.essai_m98"]),
    ("essai M-104 : les حروف ancrés", ["-m", "etude.essai_m104"]),
    ("listes M-106 : les paires et les حروف", ["-m", "etude.listes_m106"]),
    ("structures de حروف (M-107)", ["-m", "etude.structures_huruf"]),
    ("familles avant / après les حروف (M-111)", ["-m", "etude.familles_huruf"]),
    ("le segment seul (M-111)", ["-m", "etude.segment_seul"]),
    ("les mots épars (M-123)", ["-m", "etude.mots_epars"]),
    ("les mots épars : le rangement, les moules (M-124, M-125)", ["-m", "etude.epars_problemes"]),
    ("les paires de versets triées (M-137)", ["-m", "etude.versets_tri"]),
    ("les registres, une fois les mots épars triés (M-135, M-137)", ["-m", "etude.registre"]),
    ("ce que les portes manquent (M-141)", ["-m", "etude.manquantes"]),
    ("la dernière recherche (M-148)", ["-m", "etude.dernieres"]),
    ("les inversions (M-145)", ["-m", "etude.inversions"]),
    ("les troncs à deux étages (M-143)", ["-m", "etude.troncs"]),
    ("les حروف dans le Coran (M-122)", ["-m", "etude.huruf_coran"]),
    ("les حروف dans les paires (M-108, M-122)", ["-m", "etude.vue_huruf"]),
    ("essai M-108 : la porte relue", ["-m", "etude.essai_m108"]),
    ("mots épars, pause, portée (M-119)", ["-m", "etude.essai_m119"]),
    ("revue critique de la porte (M-117)", ["-m", "etude.revue_portes"]),
    ("résultats de M-83", ["-m", "etude.validation", "lire83"]),
    ("résultats de M-92", ["-m", "etude.validation", "lire92"]),
    ("revue de la description (M-93, M-95)", ["-m", "etude.audit"]),
    ("pages de la revue", ["-m", "etude.pages_audit"]),
]


# M-117 : ces étapes lisent les tables du calcul principal et n'écrivent que leurs propres fichiers ; elles vont trois à la fois
ENSEMBLE = {"etude.calcul_couverture", "etude.dehors", "etude.composition", "etude.essai_m96", "etude.essai_m98", "etude.essai_m104",
            "etude.listes_m106", "etude.structures_huruf", "etude.familles_huruf", "etude.segment_seul", "etude.huruf_coran", "etude.vue_huruf",
            "etude.essai_m108", "etude.essai_m119", "etude.mots_epars", "etude.manquantes", "etude.dernieres", "etude.troncs", "etude.inversions"}      # epars_problemes à part : il relit et réécrit les tables de mots_epars ; registre lit son tri


# M-142 : les deux plus longues ne lisent que les tables du calcul principal ; elles partent dès qu'il est fini, à côté des étapes qui se suivent
EN_FOND = {"etude.calcul_couverture", "etude.essai_m108"}


def _groupes(etapes) -> list[list]:
    """Les étapes dans l'ordre ; les voisines de `ENSEMBLE` forment un seul groupe."""
    out: list[list] = []
    for e in etapes:
        ens = e[1][-1] in ENSEMBLE
        if ens and out and out[-1][0][1][-1] in ENSEMBLE:
            out[-1].append(e)
        else:
            out.append([e])
    return out


def _etape(e) -> dict:
    nom, args = e
    t = time.time()
    print(f"— {nom} …", flush=True)
    p = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ETUDE_DIR)
    return {"nom": nom, "commande": "python " + " ".join(args), "secondes": round(time.time() - t, 1),
            "code_retour": p.returncode, "code": trace.code()}


def reussies(ancien: dict) -> list[dict]:
    """Les premières étapes réussies d'un calcul arrêté, dans l'ordre de `ETAPES`."""
    if ancien.get("fini"):
        raise SystemExit("arrêt : le dernier calcul est fini, rien à reprendre")
    out = []
    for e, x in zip(ETAPES, ancien["etapes"]):
        if x["nom"] != e[0] or x["code_retour"]:
            break
        out.append({**x, "code": x.get("code") or ancien["code"]})
    return out


def code_enregistre() -> bool:
    sale = subprocess.run(["git", "status", "--porcelain", "--", "etude", "parametres.yaml"], cwd=ETUDE_DIR,
                          capture_output=True, text=True).stdout.strip()
    return not sale


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    essai = "--essai" in sys.argv
    if not code_enregistre() and not essai:
        raise SystemExit("arrêt : le code de l'étude n'est pas enregistré (git status etude parametres.yaml) ; "
                         "enregistrez-le, ou lancez avec --essai")
    t0 = time.time()
    journal = {"code": trace.code(), "date": datetime.date.today().isoformat(), "essai": essai, "etapes": []}
    fichier = SORTIES / "tables" / "calcul_entier.json"
    fichier.parent.mkdir(parents=True, exist_ok=True)
    faits = 0
    if "--reprendre" in sys.argv:
        gardees = reussies(json.loads(fichier.read_text(encoding="utf-8")))
        journal["etapes"], faits = gardees, len(gardees)
        print(f"reprise : {faits} étapes gardées", flush=True)
    fond, partis = ThreadPoolExecutor(2), {}
    for groupe in _groupes(ETAPES[faits:]):
        if groupe[0][0] != ETAPES[0][0] and not partis:
            partis = {e[0]: fond.submit(_etape, e) for e in ETAPES[faits:] if e[1][-1] in EN_FOND}
        with ThreadPoolExecutor(3) as pool:
            faites = list(pool.map(lambda e: partis[e[0]].result() if e[0] in partis else _etape(e), groupe))
        journal["etapes"].extend(faites)
        fichier.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
        for x in faites:
            if x["code_retour"]:
                raise SystemExit(f"arrêt : l'étape « {x['nom']} » a échoué (code {x['code_retour']})")
    from . import pages, plan
    pages.refaire_nav(SORTIES)
    plan.ecrire(SORTIES)
    journal["secondes"] = round(time.time() - t0, 1)
    journal["fini"] = True
    fichier.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"calcul entier fait en {journal['secondes']} s, code {journal['code']}"
          + (" (essai)" if essai else ""), flush=True)
    if "--ouvrir" in sys.argv:
        webbrowser.open((SORTIES / "index.html").as_uri())


if __name__ == "__main__":
    main()

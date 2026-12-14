"""M-93 : contrôles de cohérence de la description (revue systématique demandée par l'auteur, M-91).

`python -m etude.audit` : relit le corpus et les tables, vérifie que les données de la description se tiennent, écrit
`tables/audit.json`. Ne change rien : ni le texte, ni les tables. Chaque contrôle dit ce qu'il vérifie, ce qu'il trouve,
et donne des exemples."""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
import time

from .chemins import ETUDE_DIR, SORTIES

TABLES = SORTIES / "tables"
EXEMPLES = 5


def _lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    p = TABLES / nom
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _n(v: int) -> str:
    return f"{v:,}".replace(",", "\u202f")


def _cle(a: str, b: str) -> frozenset:
    return frozenset((a, b))


def controle(nom: str, objet: str, ok: bool, trouve: str, exemples: list | None = None) -> dict:
    return {"nom": nom, "objet": objet, "ok": bool(ok), "trouve": trouve, "exemples": (exemples or [])[:EXEMPLES]}


def verifier(d: str, r, nb_versets: dict[int, int]) -> list[dict]:
    """Les contrôles d'un découpage. `r` : le recensement ; `nb_versets` : sourate -> nombre de versets."""
    out = []
    T = r.textes
    textes = {" ".join(t.forms): t for t in T}
    typo = _lire(f"typologie_{d}.csv")
    fiches = _lire(f"fiches_{d}.csv")

    # 1. les textes : chacun une seule fois, avec toutes ses références
    doublons = len(T) - len(textes)
    out.append(controle("textes uniques", "un même texte (mêmes formes) n'est qu'un texte, avec toutes ses références",
                        doublons == 0, f"{_n(len(T))} textes, {doublons} en double"))

    # 2. les références : sourate:verset existants
    mauvaises = []
    for t in T:
        for ref in t.refs:
            m = re.fullmatch(r"(\d+):(\d+)", ref)
            if not m or not (1 <= int(m[1]) <= 114) or not (1 <= int(m[2]) <= nb_versets.get(int(m[1]), 0)):
                mauvaises.append(ref)
    out.append(controle("références valides", "chaque référence est un verset qui existe (sourate:verset)",
                        not mauvaises, f"{len(mauvaises)} référence(s) invalide(s)", mauvaises))

    # 3. les paires : la même liste dans la porte (fiches) et dans la typologie
    kt = [_cle(x["texte_a"], x["texte_b"]) for x in typo]
    kf = [_cle(x["texte_a"], x["texte_b"]) for x in fiches]
    st, sf = set(kt), set(kf)
    out.append(controle("mêmes paires partout", "les paires de la porte (fiches) sont celles de la typologie",
                        st == sf and len(kt) == len(st) and len(kf) == len(sf),
                        f"typologie {_n(len(kt))}, porte {_n(len(kf))} ; en double : {len(kt) - len(st)} / {len(kf) - len(sf)} ; "
                        f"seulement dans l'une : {len(st - sf)} / {len(sf - st)}",
                        [" / ".join(sorted(k)) for k in list(st ^ sf)]))
    soi = [x["texte_a"] for x in typo if x["texte_a"] == x["texte_b"]]
    out.append(controle("pas de paire d'un texte avec lui-même", "les deux textes d'une paire sont différents",
                        not soi, f"{len(soi)} paire(s)", soi))
    absents = [x["texte_a"] for x in typo if x["texte_a"] not in textes] + [x["texte_b"] for x in typo if x["texte_b"] not in textes]
    out.append(controle("textes des paires connus", "chaque texte d'une paire est un texte du découpage, mot pour mot",
                        not absents, f"{len(absents)} texte(s) inconnu(s)", absents))

    # 4. l'ordre des deux textes d'une paire
    def premiere(t):
        s, a = t.refs[0].split(":")
        return int(s), int(a)
    desordre = [x for x in typo if x["texte_a"] in textes and x["texte_b"] in textes
                and premiere(textes[x["texte_a"]]) > premiere(textes[x["texte_b"]])]
    out.append(controle("ordre des textes", "le texte A vient avant le texte B dans le Coran (première référence)",
                        not desordre, f"{_n(len(desordre))} paire(s) où A vient après B",
                        [f"{x['refs_a']} / {x['refs_b']}" for x in desordre]))

    # 5. les couleurs (M-88) : une par mot, pour chaque paire
    sans, faux = 0, []
    for x in typo:
        c = x.get("couleurs") or ""
        if "|" not in c:
            sans += 1
            continue
        a, b = c.split("|", 1)
        if len(a.split()) != len(x["texte_a"].split()) or len(b.split()) != len(x["texte_b"].split()):
            faux.append(f"{x['refs_a']} / {x['refs_b']}")
    out.append(controle("couleurs complètes", "chaque mot de chaque paire a sa couleur (colonne `couleurs`)",
                        sans == 0 and not faux, f"{sans} paire(s) sans couleurs, {len(faux)} de longueur fausse", faux))

    # 6. ce que les couleurs disent, comparé à la partie commune
    vides = [x for x in typo if x["forme"] == "sans partie commune"]
    incoh = [x for x in typo if (x["forme"] == "sans partie commune") != (not x["partie_commune"])]
    out.append(controle("forme et partie commune", "« sans partie commune » si et seulement si la partie commune est vide",
                        not incoh, f"{len(incoh)} paire(s) ; {len(vides)} paires sans partie commune",
                        [f"{x['refs_a']} / {x['refs_b']}" for x in incoh]))
    bleu_vide = [x for x in vides if "b" in (x.get("couleurs") or "").split()]
    out.append(controle("paires sans partie commune", "une paire sans partie commune n'a pas de suite identique (bleu)",
                        not bleu_vide, f"{len(bleu_vide)} paire(s) sans partie commune ont pourtant une suite identique",
                        [f"{x['refs_a']} / {x['refs_b']} : {x['texte_a']} / {x['texte_b']}" for x in bleu_vide]))

    # 7. la répétition (M-89)
    sans_rep = sum(1 for x in typo if not x.get("repetition"))
    out.append(controle("répétition complète", "chaque paire a sa répétition (colonne `repetition`)", sans_rep == 0,
                        f"{sans_rep} paire(s) sans répétition calculée"))

    # 8. les jugements : les paires jugées sont-elles encore des paires ?
    perdues = []
    for nom in sorted(p.name for p in TABLES.glob("validation*_cle.csv")):
        for c in _lire(nom):
            if d == "souple" and _cle(c["texte_a"], c["texte_b"]) not in st:
                perdues.append(f"{nom} n° {c['num']} : {c.get('refs_a', '')} / {c.get('refs_b', '')}")
    if d == "souple":
        out.append(controle("paires jugées toujours présentes", "chaque paire d'une validation est une paire d'aujourd'hui",
                            not perdues, f"{len(perdues)} paire(s) jugée(s) absente(s) des paires actuelles", perdues))
    return out


def _code() -> str:
    """La version du code : le commit, et « (modifié) » si l'arbre de travail a des changements."""
    import subprocess
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True, text=True).stdout.strip()
        m = subprocess.run(["git", "status", "--porcelain", "--", "etude", "parametres.yaml"], cwd=ETUDE_DIR,
                           capture_output=True, text=True).stdout.strip()
        return h + (" (modifié)" if m else "")
    except OSError:
        return "inconnu"


# ---------------------------------------------------------------- mesures (ce que la description montre, et comment)

VUES_PAGES = ("variation", "a_verifier", "formule_partagee", "partage_faible")
PAGES_DESCRIPTION = ("typologie_souple", "vue_variation_souple", "vue_formule_souple", "vue_formule_partagee_souple",
                     "vue_partage_faible_souple", "vue_a_verifier_souple", "mots_souple", "seconde_lecture_souple",
                     "structure_souple", "sortes_souple", "typologie_degrade", "portes_souple", "couverture",
                     "parties_souple", "formules_souple", "ajza_souple", "squelettes_souple", "repetitions",
                     "familles_souple", "ensembles")
PERIMES = {   # textes dépassés par une décision : (fichier, motif, ce qu'il contredit)
    "plan.py (navigation)": ("etude/plan.py", "trois questions", "M-89 : quatre questions"),
    "état de l'étude (méthode)": ("sorties/etat.html", "décrite par sa forme", "M-91 : la forme est dans l'analyse"),
    "état de l'étude (hasard)": ("sorties/etat.html", "Tout est comparé au hasard", "M-85 : le hasard est une marque"),
    "état de l'étude (à venir)": ("sorties/etat.html", "À venir (M-68)", "M-83, M-84 : faits"),
    "vue « à vérifier » (raison)": ("sorties/vue_a_verifier_souple.html", "le hasard en produit presque autant",
                                    "M-85, M-91 : « à vérifier » est une marque de votre jugement"),
    "vue « à vérifier » (lot 3)": ("sorties/vue_a_verifier_souple.html", "Les résultats du lot 3 seront donnés",
                                   "le lot 3 est fait depuis M-25"),
    "README (méthode)": ("README.md", "On les range selon les", "M-58, M-73, M-86 : la méthode a changé"),
    "README (groupes)": ("README.md", "en groupes", "M-76 : le mot « groupe » n'est plus employé"),
    "accueil (validations)": ("sorties/index.html", "six validations faites", "M-83 jugée"),
}


def montrees(d: str) -> dict:
    """Combien de paires une page de la description montre (les listes des vues)."""
    out = {}
    for v in VUES_PAGES:
        p = SORTIES / f"vue_{v}_{d}.html"
        out[v] = p.read_text(encoding="utf-8").count("<tr data-n") if p.exists() else 0
    return out


def mots_seuls(typo: list[dict]) -> dict:
    """Les mots seuls partagés (couleur `s`) : combien, combien de واو, combien dont la place n'est pas unique (le mot
    revient dans un des deux textes : sa place est celle que choisit le comparateur)."""
    c = collections.Counter()
    ex = []
    for x in typo:
        a, b = x["texte_a"].split(), x["texte_b"].split()
        ca = (x.get("couleurs") or "|").split("|")[0].split()
        for w, k in zip(a, ca):
            if k != "s":
                continue
            c["tous"] += 1
            c["waw"] += w == "و"
            if a.count(w) > 1 or b.count(w) > 1:
                c["place_non_unique"] += 1
                c["place_non_unique_sans_waw"] += w != "و"
                if w != "و" and len(ex) < EXEMPLES:
                    ex.append(f"{x['refs_a']} / {x['refs_b']} : {w}")
    return {**dict(c), "exemples": ex}


def tashabuh(d: str, r, Q: set[str], typo: list[dict]) -> dict:
    """Les couples alignés de même base ou de même racine (codes 1 à 3 du comparateur) : colorés aujourd'hui seulement
    s'ils sont dans un même trou de la forme (règle (a)), c'est-à-dire selon une règle de l'analyse."""
    from . import formes as FM
    from . import pairs as P
    T = r.textes
    idx = {" ".join(t.forms): k for k, t in enumerate(T)}
    c = collections.Counter()
    ex = []
    for x in typo:
        A, B = T[idx[x["texte_a"]]].seg.els, T[idx[x["texte_b"]]].seg.els
        res = P.compare(A, B)
        f = FM.forme(A, B, Q, res, sans_isoles=True)
        trou = {(i, j) for t in f.trous_lus for i, j, nat in t.couples if nat in FM.NATURES[:4]}
        for i, (j, k) in res.matches.items():
            if k in (1, 2, 3):
                c["alignes"] += 1
                if (i, j) in trou:
                    c["colores"] += 1
                else:
                    c["sans_couleur"] += 1
                    if len(ex) < EXEMPLES:
                        ex.append(f"{x['refs_a']} / {x['refs_b']} : {A[i].form} / {B[j].form}")
    return {**dict(c), "exemples": ex}


def pages_et_textes() -> dict:
    tailles, virgules = {}, {}
    for p in PAGES_DESCRIPTION:
        f = SORTIES / f"{p}.html"
        if not f.exists():
            continue
        h = f.read_text(encoding="utf-8")
        tailles[p] = round(f.stat().st_size / 1e6, 2)
        t = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S)
        virgules[p] = len(re.findall(r"(?<![\d:.,])\d{1,3},\d{3}(?!\d)", t))
    perimes = []
    for nom, (fichier, motif, raison) in PERIMES.items():
        f = ETUDE_DIR / fichier
        if f.exists() and motif in f.read_text(encoding="utf-8"):
            perimes.append({"ou": nom, "fichier": fichier, "texte": motif, "contredit": raison})
    return {"tailles_mo": tailles, "nombres_a_virgule": virgules, "perimes": perimes}


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    nb = units.groupby("sura")["aya"].max().to_dict() if "sura" in units else {}
    res = {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        from . import portes as PO
        Q = PO.surveilles(r.textes, params)
        typo = _lire(f"typologie_{d}.csv")
        res[d] = {"controles": verifier(d, r, {int(k): int(v) for k, v in nb.items()}),
                  "paires": len(typo), "montrees": montrees(d), "mots_seuls": mots_seuls(typo),
                  "tashabuh": tashabuh(d, r, Q, typo)}
        for c in res[d]["controles"]:
            print(d, "OK " if c["ok"] else "NON", c["nom"], "—", c["trouve"], flush=True)
        print(d, {k: v for k, v in res[d].items() if k != "controles"}, flush=True)
    from . import tableau as TB
    o = TB.calculer()[0]
    res["vues_tableau"] = {k: o["vues"][k]["paires"] for k in TB.VUES}     # M-59 (1), segments
    res["pages"] = pages_et_textes()
    res["date"] = time.strftime("%Y-%m-%d")
    res["code"] = _code()
    print(res["pages"]["perimes"], flush=True)
    (TABLES / "audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

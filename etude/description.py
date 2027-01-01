"""La description des paires (M-95, décisions M-93 et M-94) : chaque paire de la porte, ses deux textes en couleur (lus
sur le seul alignement du comparateur, `couleurs.codes`), ses marques ; sans classe ni seuil.

Table `tables/description_<découpage>.csv` : une ligne par paire de la porte (mêmes paires, même ordre, mêmes
numéros que `fiches_<découpage>.csv`) : `id`, `porte`, les deux textes et leurs références, `couleurs`, `marque`.
`python -m etude.description` : la table et le registre des versets, depuis les tables de la porte (sans refaire la porte)."""

from __future__ import annotations

import collections
import csv
import sys
import time
from types import SimpleNamespace

from . import couleurs as CL
from . import pairs as P
from . import portes as PO
from .chemins import ETUDE_DIR, SORTIES

MARQUE_A3 = "à vérifier (A3)"
COLONNES = ["id", "porte", "texte_a", "refs_a", "texte_b", "refs_b", "couleurs", "marque", "formule"]


def ordre_inverse(params: dict) -> str:
    """La règle de la marque « ordre inverse » (M-96 (2)) : `voisins` par défaut, `places_uniques` (M-95)."""
    return (params.get("description") or {}).get("ordre_inverse", "voisins")


def alignement(params: dict) -> str:
    """Le choix des mots seuls dans l'alignement de la description (M-148) : `colle` (M-148), `proche` (M-98), `ordre_a` (avant)."""
    return (params.get("description") or {}).get("alignement", P.LECTURE)


def huruf(params: dict) -> str | None:
    """M-108 : la règle des حروف (`B`, décision de l'auteur ; `A` ; `aucun` : l'ancienne lecture, tous les حروف comptés)."""
    v = (params.get("description") or {}).get("huruf", "aucun")
    return v if v in ("A", "B") else None


def ligne(n: int, prefixe: str, r, f, params: dict) -> dict:
    ta, tb = r.textes[f.a], r.textes[f.b]
    ca, cb = CL.codes(ta.seg.els, tb.seg.els, ordre=ordre_inverse(params),
                      alignement=alignement(params), huruf=huruf(params))
    return {"id": f"{prefixe}{n:05d}", "porte": f.porte, "texte_a": " ".join(ta.forms), "refs_a": " ".join(ta.refs),
            "texte_b": " ".join(tb.forms), "refs_b": " ".join(tb.refs), "couleurs": CL.ecrire(ca, cb),
            "marque": MARQUE_A3 if PO.nom_vue(f, params) == "a_verifier" else "", "a": f.a, "b": f.b}


def formule_seule(A, B, formules: set[str], params: dict) -> str:
    """M-115 : la formule, si tout ce que la paire partage est cette formule, sinon "". Tout l'aligné est identique, d'un
    seul tenant dans les deux textes, c'est une formule de `formules_<d>.csv` (M-48), et il fait moins de la moitié du plus
    long des deux textes (définition de la mesure M-112, sur l'alignement de la description)."""
    m = P.compare(A, B, choix=alignement(params)).matches
    if not m or any(c != 0 for _, c in m.values()):
        return ""
    ia = sorted(m)
    jb = [m[i][0] for i in ia]
    if ia != list(range(ia[0], ia[-1] + 1)) or jb != list(range(jb[0], jb[-1] + 1)):
        return ""
    if 2 * len(ia) >= max(len(A), len(B)):
        return ""
    bloc = " ".join(A[i].form for i in ia)
    return bloc if bloc in formules else ""


def moule(A, B, params: dict) -> str:
    """M-113 : le moule d'une structure de حروف : les mots identiques alignés, dans l'ordre du premier texte."""
    m = P.compare(A, B, choix=alignement(params)).matches
    return " … ".join(A[i].form for i in sorted(m) if m[i][1] == 0)


def structures(r, fiches, params: dict) -> list[dict]:
    """M-113 : une ligne par structure de حروف (numéros SH…, VH…), avec son moule."""
    prefixe = "SH" if r.decoupage == "souple" else "VH"
    out = []
    for n, f in enumerate(fiches, 1):
        x = ligne(n, prefixe, r, f, params)
        x["moule"] = moule(r.textes[f.a].seg.els, r.textes[f.b].seg.els, params)
        out.append(x)
    return out


def ecrire_structures(rows: list[dict], chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES + ["moule"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def lire_paires(d: str, avec_structures: bool = True) -> list[dict]:
    """Les lignes de `description_<d>.csv` ; avec `avec_structures`, aussi celles de `structures_<d>.csv` (M-113)."""
    csv.field_size_limit(10 ** 9)
    out = []
    for nom in (f"description_{d}.csv",) + ((f"structures_{d}.csv",) if avec_structures else ()):
        p = SORTIES / "tables" / nom
        if p.exists():
            with open(p, encoding="utf-8-sig", newline="") as f:
                out.extend(csv.DictReader(f))
    return out


def lignes(r, fiches, params: dict, formules: set[str] | None = None) -> list[dict]:
    """Une ligne par paire de la porte, dans l'ordre de la porte (les numéros de `fiches_<d>.csv`). `formules` (M-115) :
    les formules de M-48 ; la colonne `formule` dit si la paire ne partage qu'une formule."""
    prefixe = "S" if r.decoupage == "souple" else "V"
    out = []
    for n, f in enumerate(fiches, 1):
        x = ligne(n, prefixe, r, f, params)
        x["formule"] = formule_seule(r.textes[f.a].seg.els, r.textes[f.b].seg.els, formules, params) if formules else ""
        out.append(x)
    return out


def fiches_de_la_table(r, rows: list[dict]) -> list[SimpleNamespace]:
    """Les paires de `fiches_<d>.csv`, avec ce qu'il faut pour les décrire (sans refaire la porte)."""
    idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
    return [SimpleNamespace(a=idx[x["texte_a"]], b=idx[x["texte_b"]], porte=x["porte"], zones=int(x["zones"]),
                            degre=float(x["degre"]), contenu=[z for z in x["contenu"].split(" | ") if z],
                            lecture=x.get("lecture", ""), relue=x.get("relue", "True") != "False",
                            court=x.get("court") == "True", court_long=x.get("court_long") == "True")
            for x in rows]


def ecrire_table(rows: list[dict], chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    CL.oublier()


def resume(rows: list[dict]) -> dict:
    """Ce que montrent les couleurs, compté sur toutes les paires (les deux textes ; côté A à part, pour comparer avec la
    revue M-93)."""
    c = collections.Counter()
    for x in rows:
        ca, cb = CL.lire(x["couleurs"])
        c["paires"] += 1
        c["paires_a3"] += bool(x["marque"])
        c["paires_formule"] += bool(x.get("formule"))
        marques_paire = set()
        for cote, toks, mots in (("a", ca, x["texte_a"].split()), ("b", cb, x["texte_b"].split())):
            for t, w in zip(toks, mots):
                k, _, code, _, mq = CL.analyser(t)
                c[f"mots_{k}"] += 1
                c["mots_h"] += t == "h"
                if cote == "a":
                    c[f"a_mots_{k}"] += 1
                    if k in "sw":
                        c["a_mots_seuls"] += 1
                        c["a_place_non_unique"] += "nu" in mq
                    if k == "r":
                        c["a_couples_r"] += 1
                        c["a_couples_base" if code in (1, 2) else "a_couples_racine"] += 1
                    c["a_ordre_inverse"] += "x" in mq
                marques_paire |= mq
        c["paires_ordre_inverse"] += "x" in marques_paire
        c["paires_place_non_unique"] += "nu" in marques_paire
        c["paires_sans_mot_commun"] += all(CL.sorte(t) == "." for t in ca)
    return dict(c)


def main() -> None:
    import json

    import yaml

    from . import corpus as C
    from . import pages_registre as PRE
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    csv.field_size_limit(10 ** 9)
    res = {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        with open(SORTIES / "tables" / f"fiches_{d}.csv", encoding="utf-8-sig", newline="") as f:
            fiches = fiches_de_la_table(r, list(csv.DictReader(f)))
        rows = lignes(r, fiches, params)
        ecrire_table(rows, SORTIES / "tables" / f"description_{d}.csv")
        res[d] = resume(rows)
        if d == "aya":                                       # M-135 : celui des segments vient de `python -m etude.registre`
            PRE.ecrire(units, r, rows, SORTIES)
        print(d, len(rows), round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "description.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

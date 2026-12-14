"""M-88 (demande de l'auteur, M-84 et M-85) : dans la description d'une paire, les mots communs prennent une couleur.
Lu sur l'alignement du comparateur, sans nouvelle notion :
- `b` : mot identique dans une suite de deux mots identiques ou plus ;
- `s` : mot seul partagé (un bloc d'un seul mot identique, au bord ou au milieu : M-87) ;
- `r:<racine>` (ou `r`) : couple d'un même trou de même racine ou de même base (تشابه, M-58) ;
- `.` : le reste (les mots qui diffèrent), sans couleur.

`python -m etude.couleurs` : ajoute (ou remplace) la colonne `couleurs` de `tables/typologie_*.csv` ; les autres colonnes
ne changent pas. Format : les codes des mots du texte A, `|`, ceux du texte B, séparés par des espaces."""

from __future__ import annotations

import csv
import sys
import time

from . import formes as FM
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES

NOMS = {"b": "mots identiques en suite", "s": "mot seul partagé", "r": "même racine ou même base, à la même place (تشابه)"}


def codes(A: list[P.El], B: list[P.El], Q: set[str], res: P.PairResult | None = None) -> tuple[list[str], list[str]]:
    res = res or P.compare(A, B)
    ca, cb = ["."] * len(A), ["."] * len(B)
    for i, j, n in FM._blocs(res):
        k = "b" if n >= 2 else "s"
        for t in range(n):
            ca[i + t], cb[j + t] = k, k
    f = FM.forme(A, B, Q, res, sans_isoles=True)
    for t in f.trous_lus:
        for i, j, nat in t.couples:
            if nat in FM.NATURES[:4]:
                r = A[i].root or B[j].root
                ca[i] = cb[j] = f"r:{r}" if r else "r"
    return ca, cb


def html(mots: list[str], cs: list[str]) -> str:
    """Un texte, ses mots communs en couleur (classes `cb`, `cs`, `cr` de pages.CSS)."""
    from .pages import E

    def mot(w: str, k: str) -> str:
        if k == ".":
            return E(w)
        if k.startswith("r"):
            r = k[2:]
            return f"<span class='cr' title='{E(r) if r else 'même base'}'>{E(w)}</span>"
        return f"<span class='c{k}'>{E(w)}</span>"
    return " ".join(mot(w, k) for w, k in zip(mots, cs))


LEGENDE = ("<p class='legende small'>Dans chaque paire (M-88) : <span class='cb'>mots identiques en suite</span> · "
           "<span class='cs'>mot seul partagé</span> · <span class='cr'>même racine ou même base, à la même place "
           "(تشابه ; la racine au survol)</span> · sans couleur : ce qui diffère.</p>")


_TABLES: dict[str, dict] = {}


def paire_html(texte_a: str, texte_b: str, d: str = "souple") -> tuple[str, str]:
    """Les deux textes d'une paire de la typologie, en couleur (lus dans la colonne `couleurs`) ; une paire absente de la
    table est rendue sans couleur."""
    from .pages import E
    if d not in _TABLES:
        csv.field_size_limit(10 ** 9)
        p = SORTIES / "tables" / f"typologie_{d}.csv"
        t = {}
        if p.exists():
            with open(p, encoding="utf-8-sig", newline="") as f:
                for x in csv.DictReader(f):
                    t[(x["texte_a"], x["texte_b"])] = x.get("couleurs", "")
        _TABLES[d] = t
    t = _TABLES[d]
    c = lire(t.get((texte_a, texte_b), ""))
    if c:
        return html(texte_a.split(), c[0]), html(texte_b.split(), c[1])
    c = lire(t.get((texte_b, texte_a), ""))
    if c:
        return html(texte_a.split(), c[1]), html(texte_b.split(), c[0])
    return E(texte_a), E(texte_b)


def ecrire(ca: list[str], cb: list[str]) -> str:
    return " ".join(ca) + " | " + " ".join(cb)


def lire(s: str) -> tuple[list[str], list[str]] | None:
    if not s or "|" not in s:
        return None
    a, b = s.split("|", 1)
    return a.split(), b.split()


def ecrire_colonne(chemin, valeurs: list[str]) -> None:
    csv.field_size_limit(10 ** 9)
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        champs, rows = list(rd.fieldnames), list(rd)
    assert len(rows) == len(valeurs)
    if "couleurs" not in champs:
        champs.append("couleurs")
    for x, v in zip(rows, valeurs):
        x["couleurs"] = v
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import portes as PO
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    csv.field_size_limit(10 ** 9)
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        Q = PO.surveilles(r.textes, params)
        T = r.textes
        idx = {" ".join(t.forms): k for k, t in enumerate(T)}
        p = SORTIES / "tables" / f"typologie_{d}.csv"
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        vals = []
        for x in rows:
            A, B = T[idx[x["texte_a"]]].seg.els, T[idx[x["texte_b"]]].seg.els
            ca, cb = codes(A, B, Q)
            assert len(ca) == len(x["texte_a"].split()) and len(cb) == len(x["texte_b"].split())
            vals.append(ecrire(ca, cb))
        ecrire_colonne(p, vals)
        print(d, len(vals), flush=True)
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

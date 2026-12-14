"""Les mots communs d'une paire, en couleur : la description d'une paire (M-88 ; règle de M-95, décisions M-93 (2), (3)).

Lu sur le seul alignement du comparateur (`pairs.compare`), sans forme, sans trou, sans seuil :
- `b` : mot identique aligné dans une suite d'au moins deux mots identiques alignés qui se suivent des deux côtés ;
- `s` : mot identique aligné seul (« mot seul partagé ») ; `w` : la même chose pour la واو ;
- `r` : couple aligné de même base ou de même racine (codes 1, 2, 3 du comparateur), où qu'il soit ;
- `.` : le reste (sans couleur).

Chaque mot coloré porte la place de son vis-à-vis dans l'autre texte, et des marques :
- `+nu` « place non unique » : mot seul partagé dont la forme revient dans l'un des deux textes ;
- `+x` « ordre inverse » (M-87 : « deux mots seuls en ordre inverse ») : deux mots seuls partagés, chacun à une place
  unique (sa forme n'apparaît qu'une fois dans chaque texte), dont l'ordre s'inverse d'un texte à l'autre ; les deux
  sont marqués. La place étant unique, l'inversion est un fait du texte, pas un choix du comparateur (M-95).

Écriture d'un mot : `.` ou `<sorte><vis-à-vis>[=<code>][:<racine>][+nu][+x]`, par exemple `b3`, `s0+nu`, `r2=3:قول`.
Les mots d'un texte sont séparés par des espaces ; ceux de A, puis `|`, puis ceux de B.
La table : `tables/description_<découpage>.csv` (`etude.description`)."""

from __future__ import annotations

import csv
import re

from . import formes as FM
from . import pairs as P
from .chemins import SORTIES

SORTES = {"b": "mots identiques en suite", "s": "mot seul partagé", "w": "واو seule partagée",
          "r": "même base ou même racine (تشابه)"}
CLASSES = {"b": "cb", "s": "cs", "w": "cw", "r": "cr"}
NOMS = SORTES                                       # ancien nom (M-88)
MARQUES = {"nu": "place non unique : ce mot revient dans l'un des deux textes ; sa place est celle que choisit le "
                 "comparateur",
           "x": "ordre inverse : ce mot seul partagé et un autre sont dans l'ordre inverse d'un texte à l'autre (chacun "
                "n'apparaît qu'une fois dans chaque texte)"}
WAW = "و"
_JETON = re.compile(r"^([bswr])(\d+)(?:=(\d))?(?::([^+]*))?((?:\+[a-z]+)*)$")


def codes(A: list[P.El], B: list[P.El], Q: set[str] | None = None,
          res: P.PairResult | None = None) -> tuple[list[str], list[str]]:
    """Les jetons des mots de A et de B (`Q` n'est plus lu : la règle ne dépend d'aucune liste de mots)."""
    res = res or P.compare(A, B)
    sorte: dict[int, str] = {}
    for i, _, n in FM._blocs(res):                  # mots identiques alignés, en suites des deux côtés
        for t in range(n):
            sorte[i + t] = "b" if n >= 2 else ("w" if A[i + t].form == WAW else "s")
    couples = sorted((i, j, c) for i, (j, c) in res.matches.items())
    fa, fb = [e.form for e in A], [e.form for e in B]
    uniques = [(i, j) for i, j, c in couples if c == 0 and sorte[i] in "sw" and fa.count(fa[i]) == 1 and fb.count(fb[j]) == 1]
    croises = croisements(uniques)
    ca, cb = ["."] * len(A), ["."] * len(B)
    for i, j, c in couples:
        if c == 0:
            k = sorte[i]
            ta, tb = f"{k}{j}", f"{k}{i}"
            if k in "sw" and (fa.count(fa[i]) > 1 or fb.count(fb[j]) > 1):
                ta, tb = ta + "+nu", tb + "+nu"
        elif c in (1, 2, 3):
            r = A[i].root or B[j].root or ""
            ta, tb = f"r{j}={c}:{r}", f"r{i}={c}:{r}"
        else:
            continue
        if (i, j) in croises:
            ta, tb = ta + "+x", tb + "+x"
        ca[i], cb[j] = ta, tb
    return ca, cb


def croisements(couples: list[tuple[int, int]]) -> set[tuple[int, int]]:
    """Les couples (i, j), rangés par i, qui en croisent au moins un autre : un couple avant lui dans A a son vis-à-vis
    après lui dans B, ou l'inverse."""
    n = len(couples)
    avant, apres = [-1] * n, [10 ** 9] * n
    for k in range(1, n):
        avant[k] = max(avant[k - 1], couples[k - 1][1])
    for k in range(n - 2, -1, -1):
        apres[k] = min(apres[k + 1], couples[k + 1][1])
    return {(i, j) for k, (i, j) in enumerate(couples) if avant[k] > j or apres[k] < j}


def analyser(tok: str) -> tuple[str, int | None, int | None, str | None, set[str]]:
    """(sorte, place du vis-à-vis, code du comparateur, racine, marques) ; sorte `.` pour un mot sans couleur."""
    m = _JETON.match(tok)
    if not m:
        return ".", None, None, None, set()
    k, j, c, r, mq = m.groups()
    return k, int(j), (int(c) if c else None), r, {x for x in mq.split("+") if x}


def sorte(tok: str) -> str:
    return tok[:1] if tok[:1] in CLASSES else "."


def titre_r(c: int | None, r: str | None) -> str:
    if c in (1, 2):
        return f"même base, racine {r}" if r else "même base"
    return f"même racine {r}" if r else "même racine"


def html(mots: list[str], toks: list[str]) -> str:
    """Un texte, ses mots communs en couleur (classes `cb`, `cs`, `cw`, `cr`, marques `nu`, `inv` de pages.CSS) ; chaque
    mot coloré porte sa place (`data-i`) et celle de son vis-à-vis (`data-p`), pour l'éclairer au survol."""
    from .pages import E
    out = []
    for i, (w, t) in enumerate(zip(mots, toks)):
        k, j, c, r, mq = analyser(t)
        if k == ".":
            out.append(E(w))
            continue
        cls = CLASSES[k] + (" nu" if "nu" in mq else "") + (" inv" if "x" in mq else "")
        ti = ([titre_r(c, r)] if k == "r" else []) + [MARQUES[m] for m in ("nu", "x") if m in mq]
        tt = f" title='{E(' · '.join(ti))}'" if ti else ""
        out.append(f"<span class='{cls}' data-i='{i}' data-p='{j}'{tt}>{E(w)}</span>")
    return "<span class='tx'>" + " ".join(out) + "</span>"


LEGENDE = ("<p class='legende small'>Dans chaque paire (M-95) : <span class='cb'>mots identiques en suite</span> · "
           "<span class='cs'>mot seul partagé</span> · <span class='cw'>و</span> la واو seule partagée (soulignée) · "
           "<span class='cr'>même base ou même racine</span> (تشابه, où qu'il soit ; la racine au survol) · sans couleur : "
           "ce qui diffère. Marques : <span class='cs nu'>place non unique</span> (le mot revient dans l'un des textes) · "
           "<span class='cs inv'>ordre inverse</span> (deux mots seuls partagés, chacun à une place unique, dans l'ordre inverse "
           "d'un texte à l'autre). Au survol d'un mot coloré, "
           "son vis-à-vis s'éclaire dans l'autre texte.</p>")


_TABLES: dict[str, dict] = {}


def table(d: str = "souple") -> dict[tuple[str, str], dict]:
    """La table de la description (`tables/description_<d>.csv`), par (texte A, texte B) ; lue une fois."""
    if d not in _TABLES:
        csv.field_size_limit(10 ** 9)
        p = SORTIES / "tables" / f"description_{d}.csv"
        t = {}
        if p.exists():
            with open(p, encoding="utf-8-sig", newline="") as f:
                for x in csv.DictReader(f):
                    t[(x["texte_a"], x["texte_b"])] = x
        _TABLES[d] = t
    return _TABLES[d]


def oublier() -> None:
    _TABLES.clear()


def couleurs_de(texte_a: str, texte_b: str, d: str = "souple") -> tuple[list[str], list[str]] | None:
    """Les jetons d'une paire, dans l'ordre (A, B) demandé (une paire écrite dans l'autre sens est retournée)."""
    t = table(d)
    x = t.get((texte_a, texte_b))
    if x:
        return lire(x["couleurs"])
    x = t.get((texte_b, texte_a))
    if x:
        c = lire(x["couleurs"])
        return (c[1], c[0]) if c else None
    return None


def paire_html(texte_a: str, texte_b: str, d: str = "souple") -> tuple[str, str]:
    """Les deux textes d'une paire en couleur (lus dans la table de la description) ; une paire absente de la table est
    rendue sans couleur."""
    from .pages import E
    c = couleurs_de(texte_a, texte_b, d)
    a, b = texte_a.split(), texte_b.split()
    if c and len(c[0]) == len(a) and len(c[1]) == len(b):
        return html(a, c[0]), html(b, c[1])
    return E(texte_a), E(texte_b)


def ecrire(ca: list[str], cb: list[str]) -> str:
    return " ".join(ca) + " | " + " ".join(cb)


def lire(s: str) -> tuple[list[str], list[str]] | None:
    if not s or "|" not in s:
        return None
    a, b = s.split("|", 1)
    return a.split(), b.split()

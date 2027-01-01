"""Les mots communs d'une paire, en couleur : la description d'une paire (M-88 ; règle de M-95, décisions M-93 (2), (3) ;
M-96 : même base et même racine distinguées, l'ordre inverse lu entre voisins).

Lu sur le seul alignement du comparateur (`pairs.compare`, le mot collé à la partie commune d'abord, M-148, puis « au plus proche », M-98), sans forme, sans
trou, sans seuil :
- `b` : mot identique aligné dans une suite d'au moins deux mots identiques alignés qui se suivent des deux côtés ;
- `s` : mot identique aligné seul (« mot seul partagé ») ; `w` : la même chose pour la واو ;
- `r` : couple aligné de même base (codes 1, 2 du comparateur : une lettre, un pronom ou une terminaison change) ou de même racine
  (code 3 : une autre base), où qu'il soit ; deux couleurs (M-96 (1)) ;
- `.` : le reste (sans couleur) ;
- `h` (M-108, règle des حروف, paramètre `description.huruf`) : un حرف qui n'est pas commun (non ancré : en plus,
  remplacé, ou partagé sans se répéter avec un mot commun) ; il appartient à la vue des حروف ; dans la vue des mots il
  n'est ni commun ni une différence, et garde un repère (gris, pointillé).

Chaque mot coloré porte la place de son vis-à-vis dans l'autre texte, et des marques :
- `+nu` « place non unique » (visible au survol seulement, M-96 (4)) : mot seul partagé dont la forme revient dans l'un des deux textes ;
- `+x` « ordre inverse » (M-96 (2), règle `voisins`) : deux unités voisines (deux mots, un mot et une suite, deux suites,
  un couple de même base ou racine ; rien entre elles, ou une seule واو) qui échangent leur place d'un texte à l'autre,
  et jamais dans l'ordre de l'un dans l'autre ; la واو seule n'est pas une unité (elle relie), une suite est lue sans
  ses واو de bord ; la plus courte des deux est marquée (les deux si elles ont la même longueur). L'ancienne règle de
  M-95 (deux mots seuls, chacun à une place unique, en ordre inverse où qu'ils soient) reste possible :
  `places_uniques`.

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
CLASSE_RACINE = "cq"                                # M-96 (1) : un couple de même racine (code 3), autre couleur
NOMS = SORTES                                       # ancien nom (M-88)
MARQUES = {"nu": "place non unique : ce mot revient dans l'un des deux textes ; sa place est celle que choisit le "
                 "comparateur",
           "x": "ordre inverse : ce mot (ou cette suite) et son voisin échangent leur place d'un texte à l'autre"}
REGLES_ORDRE = ("voisins", "places_uniques")         # M-96 (2) ; M-95
WAW = "و"
_JETON = re.compile(r"^([bswr])(\d+)(?:=(\d))?(?::([^+]*))?((?:\+[a-z]+)*)$")


def codes(A: list[P.El], B: list[P.El], Q: set[str] | None = None,
          res: P.PairResult | None = None, ordre: str = "voisins",
          alignement: str = P.LECTURE, huruf: str | None = None) -> tuple[list[str], list[str]]:
    """Les jetons des mots de A et de B (`Q` n'est plus lu : la règle ne dépend d'aucune liste de mots) ; `ordre` : la
    règle de la marque « ordre inverse » (`voisins`, M-96 (2) ; `places_uniques`, M-95) ; `alignement` : le choix des mots
    seuls (`colle`, M-148 ; `proche`, M-98 ; `ordre_a`, l'ancienne lecture de gauche à droite)."""
    res = res or P.compare(A, B, choix=alignement)
    sorte: dict[int, str] = {}
    blocs = FM._blocs(res)
    for i, _, n in blocs:                            # mots identiques alignés, en suites des deux côtés
        for t in range(n):
            sorte[i + t] = "b" if n >= 2 else ("w" if A[i + t].form == WAW else "s")
    couples = sorted((i, j, c) for i, (j, c) in res.matches.items())
    fa, fb = [e.form for e in A], [e.form for e in B]
    if ordre == "places_uniques":
        uniques = [(i, j) for i, j, c in couples
                   if c == 0 and sorte[i] in "sw" and fa.count(fa[i]) == 1 and fb.count(fb[j]) == 1]
        croises = croisements(uniques)
        inv_a, inv_b = {i for i, _ in croises}, {j for _, j in croises}
    else:
        inv_a, inv_b = echanges(A, B, blocs, couples, sorte)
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
        if i in inv_a:
            ta += "+x"
        if j in inv_b:
            tb += "+x"
        ca[i], cb[j] = ta, tb
    if huruf in ("A", "B"):                          # M-108 : les حروف non ancrés vont à la vue des حروف
        from . import huruf as HU
        ha, hb = HU.drapeaux(A), HU.drapeaux(B)
        anc_a, anc_b = HU.ancres(A, B, res, ha, hb, huruf)
        for i, (j, _) in res.matches.items():
            if (ha[i] and i not in anc_a) or (hb[j] and j not in anc_b):
                ca[i] = "h" if ha[i] else "."
                cb[j] = "h" if hb[j] else "."
        for i in range(len(A)):
            if ha[i] and i not in anc_a:
                ca[i] = "h"
        for j in range(len(B)):
            if hb[j] and j not in anc_b:
                cb[j] = "h"
    return ca, cb


def _coeur(xs: list[int], f: list[str]) -> list[int]:
    """Des places, sans leurs واو de bord."""
    xs = list(xs)
    while xs and f[xs[0]] == WAW:
        xs.pop(0)
    while xs and f[xs[-1]] == WAW:
        xs.pop()
    return xs


def _voisins(x: list[int], y: list[int], f: list[str]) -> bool:
    """y suit x : rien entre eux, ou une seule واو."""
    return bool(x and y) and (y[0] == x[-1] + 1 or (y[0] == x[-1] + 2 and f[x[-1] + 1] == WAW))


def _a_la_place(els: list[P.El], p: int, cle: tuple[str, str]) -> bool:
    k, v = cle
    e = els[p]
    return (e.form if k == "f" else e.base if k == "b" else e.root) == v


def _existe(els: list[P.El], m1: list, m2: list) -> bool:
    """Le motif m1 suivi du motif m2 (rien entre eux, ou une seule واو) existe-t-il dans ce texte ?"""
    n, n1, n2 = len(els), len(m1), len(m2)
    for p in range(n - n1 - n2 + 1):
        if not all(_a_la_place(els, p + t, m1[t]) for t in range(n1)):
            continue
        for q in (p + n1, p + n1 + 1):
            if q > p + n1 and els[p + n1].form != WAW:
                continue
            if q + n2 <= n and all(_a_la_place(els, q + t, m2[t]) for t in range(n2)):
                return True
    return False


def unites_echangees(A: list[P.El], B: list[P.El], blocs, couples, sorte: dict[int, str]) -> list[tuple]:
    """La règle `voisins` (M-96 (2)) : [(unité, sa voisine)], dans l'ordre de A ; une unité : (ses places dans A, ses places dans B, son motif).

    Les unités : chaque suite de mots identiques (sans ses واو de bord), chaque mot seul partagé (sauf la واو), chaque
    couple de même base ou de même racine. Deux unités voisines dans A (rien entre elles, ou une seule واو), voisines
    dans l'ordre inverse dans B, et jamais dans l'ordre de l'un dans l'autre (le motif est lu par forme, par base pour un
    couple de même base, par racine pour un couple de même racine)."""
    fa, fb = [e.form for e in A], [e.form for e in B]
    us = []                                          # (places dans A, places dans B, motif)
    for i, j, n in blocs:
        if n < 2:
            continue
        xa = _coeur(range(i, i + n), fa)
        if xa:
            us.append((xa, [j + (x - i) for x in xa], [("f", fa[x]) for x in xa]))
    for i, j, c in couples:
        if c == 0 and sorte.get(i) == "s":
            us.append(([i], [j], [("f", fa[i])]))
        elif c in (1, 2):
            us.append(([i], [j], [("b", A[i].base)]))
        elif c == 3:
            us.append(([i], [j], [("r", A[i].root)]))
    us.sort(key=lambda u: u[0][0])
    out = []
    for p, u in enumerate(us):
        for q, v in enumerate(us):
            if p == q or not _voisins(u[0], v[0], fa) or not _voisins(v[1], u[1], fb):
                continue
            if _existe(A, v[2], u[2]) or _existe(B, u[2], v[2]):
                continue
            out.append((u, v))
    return out


def echanges(A: list[P.El], B: list[P.El], blocs, couples, sorte: dict[int, str]) -> tuple[set[int], set[int]]:
    """Les places de A et de B marquées « ordre inverse » : la plus courte des deux unités, les deux si elles ont la même longueur."""
    inv_a: set[int] = set()
    inv_b: set[int] = set()
    for u, v in unites_echangees(A, B, blocs, couples, sorte):
        for w in ([u] if len(u[0]) < len(v[0]) else [v] if len(v[0]) < len(u[0]) else [u, v]):
            inv_a.update(w[0])
            inv_b.update(w[1])
    return inv_a, inv_b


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
        quoi = "même base (une lettre, un pronom ou une terminaison change)" if c == 1 else "même base (le pronom change)"
        return f"{quoi}, racine {r}" if r else quoi
    return f"même racine {r} (une autre base)" if r else "même racine (une autre base)"


def html(mots: list[str], toks: list[str]) -> str:
    """Un texte, ses mots communs en couleur (classes `cb`, `cs`, `cw`, `cr`, marques `nu`, `inv` de pages.CSS) ; chaque
    mot coloré porte sa place (`data-i`) et celle de son vis-à-vis (`data-p`), pour l'éclairer au survol."""
    from .pages import E
    out = []
    for i, (w, t) in enumerate(zip(mots, toks)):
        k, j, c, r, mq = analyser(t)
        if t == "h":
            out.append(f"<span class='chf' title='{E(TITRE_H)}'>{E(w)}</span>")
            continue
        if k == ".":
            out.append(E(w))
            continue
        cls = (CLASSE_RACINE if k == "r" and c == 3 else CLASSES[k]) + (" nu" if "nu" in mq else "") + \
            (" inv" if "x" in mq else "")
        ti = ([titre_r(c, r)] if k == "r" else []) + [MARQUES[m] for m in ("nu", "x") if m in mq]
        tt = f" title='{E(' · '.join(ti))}'" if ti else ""
        out.append(f"<span class='{cls}' data-i='{i}' data-p='{j}'{tt}>{E(w)}</span>")
    return "<span class='tx'>" + " ".join(out) + "</span>"


TITRE_H = "حرف de la vue des حروف : il ne se répète pas avec un mot commun (M-108)"
LEGENDE = ("<div class='legende'><span class='cb'>identiques, en suite</span><span class='cs'>mot seul partagé</span>"
           "<span><span class='cw'>و</span> la واو seule</span><span class='cr'>même base (الجذع)</span>"
           "<span class='cq'>même racine</span><span><span class='chf'>حرف</span> vue des حروف</span><span class='sep'></span>"
           "<span><span class='cs inv'>ordre inverse</span></span>"
           "<span class='aide'>au survol : le vis-à-vis, la racine, « place non unique »</span></div>")
LEGENDE_LONGUE = ("<p class='small'>Les couleurs (M-95, M-96) : <b>bleu</b>, des mots identiques qui se suivent dans les "
                  "deux textes ; <b>vert</b>, un mot identique seul (la واو seule est seulement soulignée) ; <b>orange</b>, la "
                  "même base, الجذع (une lettre, un pronom ou une terminaison change : <span class='ar-i'>رَبّكَ / رَبّكُم</span>, <span class='ar-i'>كَافِر / كَٰفِرِين</span>) ; <b>violet</b>, la "
                  "même racine (une autre base : <span class='ar-i'>ٱلسَّمَاء / ٱلسَّمَٰوَٰت</span>) ; sans couleur, ce qui "
                  "diffère ; en <b>gris pointillé</b>, un حرف qui ne se répète pas avec un mot commun : il appartient à la vue des حروف "
                  "(M-108). ⇄ <b>ordre inverse</b> : deux voisins (mots ou suites, rien entre eux ou une و) qui échangent "
                  "leur place d'un texte à l'autre. Au survol seulement, un trait pointillé : <b>place non unique</b> (le mot revient dans l'un "
                  "des textes ; sa place est le choix du comparateur). Au survol d'un mot coloré, son vis-à-vis s'éclaire "
                  "dans l'autre texte.</p>")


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

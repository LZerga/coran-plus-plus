"""Les متشابهات vus comme des arbres (JOURNAL M-39, idée de l'auteur).

- **Arbre droit** : un tronc (suite de formes identiques) et, pour chacune de ses occurrences, ce qui le suit jusqu'au
  bord du segment ; **arbre inversé** : ce qui le précède, lu à l'envers. Les nœuds sont des formes telles qu'écrites ;
  chaque nœud porte ses textes ; une chaîne qui ne se divise pas est écrite en un seul nœud.
- **Fuseau** : un cadre « x … y » ; les remplissages sont les branches qui partent de x et se rejoignent en y.
- **Forme d'une paire** : les troncs sont les suites de mots identiques côte à côte dans les deux textes, dans
  l'alignement du comparateur ; un seul tronc (au début, à la fin, ailleurs), deux (un fuseau), trois ou plus (une
  chaîne de fuseaux), ou « croisé » quand l'ordre change.
Description seulement : des تكرارات et des pourcentages, aucun test (M-39), aucune interprétation (règle 5).
"""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass, field

from . import pairs as P

FIN = "∎"            # le bord du segment

FORMES = ("arbre droit", "arbre inversé", "deux faces", "inclus", "fuseau", "chaîne de fuseaux", "croisé")


@dataclass
class Noeud:
    mots: tuple[str, ...]
    textes: frozenset[int]
    enfants: list["Noeud"] = field(default_factory=list)
    seuls: frozenset[int] = frozenset()      # textes des branches d'un seul texte, réunies
    coupe: frozenset[int] = frozenset()      # textes des branches non dessinées (limite d'affichage)

    @property
    def n(self) -> int:
        return len(self.textes)


# ---------------------------------------------------------------- construire un arbre

def occurrences(F: list[list[str]], tronc: tuple[str, ...]) -> list[tuple[int, int]]:
    """(texte, position) de chaque occurrence du tronc."""
    L, out = len(tronc), []
    for k, f in enumerate(F):
        for i in range(len(f) - L + 1):
            if f[i] == tronc[0] and tuple(f[i:i + L]) == tronc:
                out.append((k, i))
    return out


def construire(suites: list[tuple[int, tuple[str, ...]]], mots: tuple[str, ...] = ()) -> Noeud:
    """L'arbre (trie) des suites ; une suite vide finit au bord du segment (nœud ∎)."""
    n = Noeud(mots, frozenset(k for k, _ in suites))
    g = collections.defaultdict(list)
    for k, s in suites:
        g[s[0] if s else FIN].append((k, s[1:] if s else ()))
    for w, sub in g.items():
        n.enfants.append(Noeud((FIN,), frozenset(k for k, _ in sub)) if w == FIN else construire(sub, (w,)))
    n.enfants.sort(key=lambda c: (-c.n, c.mots))
    return n


def compresser(n: Noeud) -> Noeud:
    """Une chaîne qui ne se divise pas (un seul enfant, mêmes textes) devient un seul nœud."""
    while len(n.enfants) == 1 and n.enfants[0].mots != (FIN,) and n.enfants[0].textes == n.textes:
        c = n.enfants[0]
        n.mots, n.enfants = n.mots + c.mots, c.enfants
    n.enfants = [compresser(c) for c in n.enfants]
    return n


def arbre_droit(F, tronc: tuple[str, ...]) -> Noeud:
    return compresser(construire([(k, tuple(F[k][i + len(tronc):])) for k, i in occurrences(F, tronc)], tronc))


def arbre_inverse(F, tronc: tuple[str, ...]) -> Noeud:
    """Ce qui précède le tronc, lu du tronc vers le début du segment : tous les mots de l'arbre, tronc compris, sont
    rangés du bord du tronc vers le début (le dessin les remet à l'endroit)."""
    return compresser(construire([(k, tuple(F[k][:i][::-1])) for k, i in occurrences(F, tronc)], tuple(reversed(tronc))))


def elaguer(n: Noeud, profondeur: int, min_textes: int = 2, max_enfants: int = 8) -> Noeud:
    """Pour le dessin : les branches d'un seul texte sont réunies, au plus `max_enfants` branches, `profondeur` niveaux."""
    seuls, garde = set(), []
    for c in n.enfants:
        (seuls.update(c.textes) if c.n < min_textes else garde.append(c))
    coupe = set()
    for c in garde[max_enfants:]:
        coupe.update(c.textes)
    garde = garde[:max_enfants]
    if profondeur <= 0:
        for c in garde:
            coupe.update(c.textes)
        garde = []
    n.seuls, n.coupe = frozenset(seuls), frozenset(coupe)
    n.enfants = [elaguer(c, profondeur - 1, min_textes, max_enfants) for c in garde]
    return n


def taille(n: Noeud, min_textes: int = 2) -> int:
    """Nombre de nœuds qui portent au moins `min_textes` textes (après compression)."""
    return (n.n >= min_textes) + sum(taille(c, min_textes) for c in n.enfants)


def fuseau(F, x: tuple[str, ...], y: tuple[str, ...], trou_max: int = 3) -> dict[int, str]:
    """Pour chaque texte qui porte x puis y avec au plus `trou_max` mots entre eux : son remplissage (première
    occurrence)."""
    out = {}
    for k, i in occurrences(F, x):
        if k in out:
            continue
        f, a = F[k], i + len(x)
        for g in range(0, trou_max + 1):
            if tuple(f[a + g:a + g + len(y)]) == y:
                out[k] = " ".join(f[a:a + g]) or "Ø"
                break
    return out


# ---------------------------------------------------------------- forme d'une paire

def troncs(res: P.PairResult) -> tuple[list[list[int]], bool]:
    """Les suites de mots identiques côte à côte dans les deux textes (i, j, longueur), et si l'ordre est gardé."""
    ij = sorted((i, j) for i, (j, c) in res.matches.items() if c == 0)
    ordre = all(b[1] > a[1] for a, b in zip(ij, ij[1:]))
    runs: list[list[int]] = []
    for i, j in ij:
        if runs and runs[-1][0] + runs[-1][2] == i and runs[-1][1] + runs[-1][2] == j:
            runs[-1][2] += 1
        else:
            runs.append([i, j, 1])
    return runs, ordre


def forme(A: list[P.El], B: list[P.El], ignorer: set[str] | None = None) -> tuple[str, int]:
    """La forme d'arbre de la paire, et le nombre de mots dans les troncs. `ignorer` : un mot identique isolé (tronc
    d'un seul mot) qui appartient à cet ensemble ne compte pas comme tronc (variante : les mots surveillés)."""
    runs, ordre = troncs(P.compare(A, B, None))
    if ignorer:
        runs = [r for r in runs if not (r[2] == 1 and A[r[0]].form in ignorer)]
        ordre = all(b[1] > a[1] for a, b in zip(runs, runs[1:]))
    mots = sum(r[2] for r in runs)
    if not runs:
        return "croisé", 0
    if not ordre:
        return "croisé", mots
    if len(runs) >= 3:
        return "chaîne de fuseaux", mots
    if len(runs) == 2:
        return "fuseau", mots
    i, j, L = runs[0]
    if L == len(A) or L == len(B):
        return "inclus", mots
    debut, fin = i == 0 and j == 0, i + L == len(A) and j + L == len(B)
    return ("arbre droit" if debut else "arbre inversé" if fin else "deux faces"), mots


# ---------------------------------------------------------------- couverture

def prefixe_commun(F: list[list[str]], inverse: bool = False) -> list[int]:
    """Pour chaque texte, la longueur du plus long début (ou de la plus longue fin) qu'il partage avec un autre texte."""
    seqs = [tuple(f[::-1]) if inverse else tuple(f) for f in F]
    ordre = sorted(range(len(seqs)), key=lambda k: seqs[k])
    lcp = lambda a, b: next((t for t, (u, v) in enumerate(zip(a, b)) if u != v), min(len(a), len(b)))
    out = [0] * len(seqs)
    for p, q in zip(ordre, ordre[1:]):
        L = lcp(seqs[p], seqs[q])
        out[p], out[q] = max(out[p], L), max(out[q], L)
    return out


def positions_ajza(F, aj: dict[tuple[str, ...], frozenset[int]]) -> collections.Counter:
    """Place des أجزاء fermés d'au moins 2 mots : toujours au début du segment, toujours à la fin, tout le texte
    partout, ou ailleurs (mélange)."""
    c = collections.Counter()
    for g, ts in aj.items():
        if len(g) < 2:
            continue
        deb = fin = True
        for k in ts:
            for kk, i in _occ_dans(F, g, k):
                deb &= i == 0
                fin &= i + len(g) == len(F[kk])
        c["tout le texte" if deb and fin else "toujours au début" if deb else "toujours à la fin" if fin else "ailleurs"] += 1
    return c


def _occ_dans(F, g: tuple[str, ...], k: int):
    f, L = F[k], len(g)
    return [(k, i) for i in range(len(f) - L + 1) if tuple(f[i:i + L]) == g]


def divisions(F, aj) -> dict:
    """Chaque جزء fermé d'au moins 2 mots se divise-t-il à droite (mots qui suivent, bord compris) et à gauche ?"""
    deux = droite = gauche = 0
    for g, ts in aj.items():
        if len(g) < 2:
            continue
        apres, avant = set(), set()
        for k in ts:
            for _, i in _occ_dans(F, g, k):
                j = i + len(g)
                apres.add(F[k][j] if j < len(F[k]) else FIN)
                avant.add(F[k][i - 1] if i > 0 else FIN)
        droite += len(apres) >= 2
        gauche += len(avant) >= 2
        deux += len(apres) >= 2 and len(avant) >= 2
    n = sum(len(g) >= 2 for g in aj)
    return {"ajza": n, "deux_cotes": deux, "droite": droite, "gauche": gauche}


def arbres_par_texte(F, aj) -> list[int]:
    """Nombre de أجزاء fermés d'au moins 2 mots (autant d'arbres possibles) qui passent par chaque texte."""
    c = [0] * len(F)
    for g, ts in aj.items():
        if len(g) >= 2:
            for k in ts:
                c[k] += 1
    return c


# ---------------------------------------------------------------- dessin (de droite à gauche)

_LH = 36


def _label(n: Noeud, inverse: bool = False, max_mots: int = 5) -> str:
    """Les mots du nœud dans l'ordre du texte ; dans un arbre inversé ils sont rangés du tronc vers le début du
    segment, on les remet à l'endroit. Coupé du côté le plus loin du tronc."""
    m = list(n.mots)
    if inverse:
        return ("… " if len(m) > max_mots else "") + " ".join(reversed(m[:max_mots]))
    return " ".join(m[:max_mots]) + (" …" if len(m) > max_mots else "")


def _w(txt: str) -> float:
    return 22 + 7.2 * len(txt)


def _lignes(n: Noeud) -> int:
    return max(1, sum(_lignes(c) for c in n.enfants) + bool(n.seuls or n.coupe))


def _placer(n: Noeud, d: int, y0: float, out: list, parent=None):
    """Place les nœuds sur des lignes ; rend le y du nœud."""
    ys, y = [], y0
    for c in n.enfants:
        h = _lignes(c)
        ys.append(_placer(c, d + 1, y, out, n))
        y += h * _LH
    extra = None
    if n.seuls or n.coupe:
        extra = y
        ys.append(y)
    yn = (min(ys) + max(ys)) / 2 if ys else y0
    out.append((n, d, yn, parent, extra))
    return yn


def _svg_cote(racine: Noeud, x0: float, sens: int, yc: float, S: dict[int, list[int]], ref: dict[int, str],
              n_ref: int, inverse: bool) -> tuple[list[str], tuple[float, float, float, float]]:
    """Les éléments SVG d'un côté de l'arbre. `sens` = -1 : vers la gauche (ce qui suit), +1 : vers la droite."""
    items: list = []
    _placer(racine, 0, 0, items)
    yr = next(y for n, d, y, p, e in items if n is racine)
    dy = yc - yr
    largeur = collections.defaultdict(float)
    for n, d, y, p, e in items:
        largeur[d] = 0.0 if d == 0 else max(largeur[d], _w(_label(n, inverse)))  # la racine est le tronc, dessiné à part
    xs, x = {}, x0
    for d in sorted(largeur):
        xs[d] = x
        x += sens * (largeur[d] + (46 if d > 0 else 30))
    pos = {id(n): (xs[d], y + dy, d) for n, d, y, p, e in items}
    el = []
    for n, d, y, p, e in items:
        xn, yn, _ = pos[id(n)]
        w = largeur[d]
        cx = xn + sens * w / 2
        if p is not None:
            xp, yp, dp = pos[id(p)]
            xa = xp + sens * largeur[dp]
            sw = 1 + 7 * math.sqrt(n.n / n_ref)
            el.append(f"<path d='M{xa:.0f},{yp:.0f} C{(xa + xn) / 2:.0f},{yp:.0f} {(xa + xn) / 2:.0f},{yn:.0f} {xn:.0f},{yn:.0f}' "
                      f"style='fill:none;stroke:var(--s1);stroke-opacity:.45;stroke-width:{sw:.1f}'/>")
        if p is not None:
            suras = len({s for k in n.textes for s in S[k]})
            tip = " ".join(ref[k] for k in sorted(n.textes)[:12]) + (" …" if n.n > 12 else "")
            fin = n.mots == (FIN,)
            mots = " ".join(reversed(n.mots) if inverse else n.mots)
            fond = "var(--hl)" if p is None else "var(--soft)"
            el.append(f"<g><title>{_esc(mots)} — {n.n} textes, {suras} sourates : {tip}</title>"
                      f"<rect x='{min(xn, xn + sens * w):.0f}' y='{yn - 15:.0f}' width='{w:.0f}' height='30' rx='6' "
                      f"style='fill:{fond};stroke:var(--line)'/>"
                      f"<text x='{cx:.0f}' y='{yn + 2:.0f}' text-anchor='middle' class='{'fin' if fin else 'mot'}'>"
                      f"{_esc('bord du segment' if fin else _label(n, inverse))}</text>"
                      f"<text x='{cx:.0f}' y='{yn + 13:.0f}' text-anchor='middle' class='nb'>{n.n} t · {suras} s</text></g>")
        if e is not None:
            xe = xn + sens * (w + 46)
            parts = []
            if n.seuls:
                parts.append(f"+ {len(n.seuls)} textes seuls")
            if n.coupe:
                parts.append(f"+ {len(n.coupe)} plus loin")
            el.append(f"<text x='{xe:.0f}' y='{e + dy + 4:.0f}' text-anchor='{'end' if sens < 0 else 'start'}' class='nb'>"
                      f"{_esc(' · '.join(parts))}</text>")
            el.append(f"<line x1='{xn + sens * w:.0f}' y1='{yn:.0f}' x2='{xe:.0f}' y2='{e + dy:.0f}' "
                      f"style='stroke:var(--grey);stroke-dasharray:3 3'/>")
    xmin = min(min(x, x + sens * largeur[d]) for x, _, d in pos.values()) - 160 * (sens < 0)
    xmax = max(max(x, x + sens * largeur[d]) for x, _, d in pos.values()) + 160 * (sens > 0)
    return el, (xmin, xmax, min(y for _, y, _ in pos.values()), max(y for _, y, _ in pos.values()))


def _esc(s: str) -> str:
    import html
    return html.escape(s)


_STYLE = ("<style>.arb .mot{font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:15px;fill:var(--ink);"
          "direction:rtl;unicode-bidi:plaintext}.arb .fin{font-size:11px;fill:var(--ink2)}"
          ".arb .nb{font-size:10px;fill:var(--ink2)}</style>")


def svg_arbre(apres: Noeud | None, avant: Noeud | None, S, ref, titre: str) -> str:
    """Un arbre droit (`apres`, dessiné à gauche du tronc), inversé (`avant`, à droite), ou les deux (deux faces).
    Le tronc dessiné est la racine après compression (il peut être plus long que le tronc de départ)."""
    n_ref = max((a.n for a in (apres, avant) if a), default=1)
    rac = apres or avant
    tronc = apres.mots if apres else tuple(reversed(avant.mots))
    w = _w(" ".join(tronc))
    el = []
    yc = (max(_lignes(apres) if apres else 1, _lignes(avant) if avant else 1)) * _LH / 2 + 10
    boites = []
    if apres:
        e, b = _svg_cote(apres, 0, -1, yc, S, ref, n_ref, False)
        el += e
        boites.append(b)
    if avant:
        e, b = _svg_cote(avant, w, +1, yc, S, ref, n_ref, True)
        el += e
        boites.append(b)
    suras = len({s for k in rac.textes for s in S[k]})
    el.append(f"<g><title>{_esc(' '.join(tronc))} — {rac.n} textes, {suras} sourates</title>"
              f"<rect x='0' y='{yc - 15:.0f}' width='{w:.0f}' height='30' rx='6' style='fill:var(--hl);stroke:var(--s2)'/>"
              f"<text x='{w / 2:.0f}' y='{yc + 2:.0f}' text-anchor='middle' class='mot'>{_esc(' '.join(tronc))}</text>"
              f"<text x='{w / 2:.0f}' y='{yc + 13:.0f}' text-anchor='middle' class='nb'>{rac.n} t · {suras} s</text></g>")
    # le tronc est dessiné à x ∈ [0, w] : le côté « après » part de 0 vers la gauche, « avant » de w vers la droite
    xmin = min([0] + [b[0] for b in boites]) - 10
    xmax = max([w] + [b[1] for b in boites]) + 10
    ymax = max([yc + 20] + [b[3] + 20 for b in boites])
    ymin = min([yc - 20] + [b[2] - 20 for b in boites])
    W, H = xmax - xmin, ymax - ymin
    return (f"<div class='wrap'>{_STYLE}<svg class='arb' width='{W:.0f}' height='{H:.0f}' viewBox='{xmin:.0f} {ymin:.0f} {W:.0f} {H:.0f}' "
            f"role='img' aria-label='{_esc(titre)}'>{''.join(el)}</svg></div>")


def svg_fuseau(F, x: tuple[str, ...], y: tuple[str, ...], rempl: dict[int, str], S, ref, max_branches: int = 14) -> str:
    """x à droite, y à gauche, les remplissages entre les deux (une branche par remplissage d'au moins 2 textes)."""
    par = collections.defaultdict(set)
    for k, r in rempl.items():
        par[r].add(k)
    br = sorted(par.items(), key=lambda z: (-len(z[1]), z[0]))
    gardes = [b for b in br if len(b[1]) >= 2][:max_branches]
    seuls = sum(len(t) for r, t in br if len(t) < 2)
    loin = sum(len(t) for r, t in br if len(t) >= 2) - sum(len(t) for _, t in gardes)
    n = len(rempl)
    wy, wx = _w(" ".join(y)), _w(" ".join(x))
    wm = max([_w(r) for r, _ in gardes] + [140])
    gap = 70
    X_y, X_m, X_x = 0, wy + gap, wy + gap + wm + gap
    rows = len(gardes) + 1
    H = rows * _LH + 20
    yc = H / 2
    el = []
    for t, (r, ts) in enumerate(gardes):
        yy = 20 + t * _LH + _LH / 2
        sw = 1 + 7 * math.sqrt(len(ts) / n)
        for xa, xb, ya, yb in ((X_x, X_m + wm, yc, yy), (X_m, X_y + wy, yy, yc)):
            el.append(f"<path d='M{xa:.0f},{ya:.0f} C{(xa + xb) / 2:.0f},{ya:.0f} {(xa + xb) / 2:.0f},{yb:.0f} {xb:.0f},{yb:.0f}' "
                      f"style='fill:none;stroke:var(--s1);stroke-opacity:.45;stroke-width:{sw:.1f}'/>")
        suras = len({s for k in ts for s in S[k]})
        tip = " ".join(ref[k] for k in sorted(ts)[:12])
        el.append(f"<g><title>{_esc(r)} — {len(ts)} textes, {suras} sourates : {tip}</title>"
                  f"<rect x='{X_m:.0f}' y='{yy - 15:.0f}' width='{wm:.0f}' height='30' rx='6' style='fill:var(--soft);stroke:var(--line)'/>"
                  f"<text x='{X_m + wm / 2:.0f}' y='{yy + 2:.0f}' text-anchor='middle' class='mot'>{_esc(r if r != 'Ø' else '(rien)')}</text>"
                  f"<text x='{X_m + wm / 2:.0f}' y='{yy + 13:.0f}' text-anchor='middle' class='nb'>{len(ts)} t · {suras} s</text></g>")
    yy = 20 + len(gardes) * _LH + _LH / 2
    el.append(f"<text x='{X_m + wm / 2:.0f}' y='{yy:.0f}' text-anchor='middle' class='nb'>+ {seuls} textes seuls"
              + (f" · + {loin} autres" if loin else "") + "</text>")
    for xx, ww, mots in ((X_x, wx, x), (X_y, wy, y)):
        el.append(f"<rect x='{xx:.0f}' y='{yc - 15:.0f}' width='{ww:.0f}' height='30' rx='6' style='fill:var(--hl);stroke:var(--s2)'/>"
                  f"<text x='{xx + ww / 2:.0f}' y='{yc + 5:.0f}' text-anchor='middle' class='mot'>{_esc(' '.join(mots))}</text>")
    W = X_x + wx + 10
    return (f"<div class='wrap'>{_STYLE}<svg class='arb' width='{W:.0f}' height='{H:.0f}' viewBox='-10 0 {W + 10:.0f} {H:.0f}' role='img' "
            f"aria-label='fuseau'>{''.join(el)}</svg></div>")

"""Level 3: one alignment matrix per family, column behaviours, and constraints.

Rows are aligned to a centre row (the member most similar to the others), each through
its own direct comparison with the centre (the pairs decide, SPEC §2.5-2). Column
behaviours (decision v2, from the author's manual reading of يقدر, Q43):
- fixe            the same form in every row;
- quasi-fixe      the same form in ≥ 75 % of the rows (D-09);
- alternance      filled in ≥ 75 % of the rows by a small closed set (2 or 3 forms);
- facultatif      filled in < 75 % of the rows, nearly always by the same form;
- libre           filled by forms that vary from row to row (a free slot).
Constraints between optional elements: equivalence, implication, exclusion, each with
its support and an exact probability under random placement (hypergeometric).
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

from . import pairs as P
from .families import Occ, PairTable

REL = 0.75


@dataclass
class Column:
    cells: dict[int, int] = field(default_factory=dict)   # row -> unit index in that row
    centre: int | None = None                              # position in the centre row
    pivot: bool = False
    moved: bool = False
    offsets: list[int] = field(default_factory=list)  # inserted cells: distance to the next anchor

    def forms(self, rows) -> list[str]:
        return [rows[r].els[k].form for r, k in self.cells.items()]


@dataclass
class Matrix:
    rows: list[Occ]
    cols: list[Column]
    centre: int
    kinds: list[str] = field(default_factory=list)

    def cell(self, r: int, c: int) -> str:
        k = self.cols[c].cells.get(r)
        return "Ø" if k is None else self.rows[r].els[k].form


def build(tab: PairTable, members: list[int]) -> Matrix:
    rows = [tab.occ[i] for i in members]
    n = len(rows)
    score = [sum(tab.sim[members[a], members[b]] for b in range(n) if b != a) for a in range(n)]
    c = max(range(n), key=lambda a: (score[a], -len(rows[a].els)))
    centre = rows[c]
    # slots: centre columns, and inserted columns attached to a gap (left centre index)
    cols: list[Column] = [Column({c: k}, centre=k, pivot=(k == centre.pivot)) for k in range(len(centre.els))]
    inserted: dict[int, list[Column]] = {}  # gap (after centre position g, g = -1 .. len-1) -> columns
    for r in range(n):
        if r == c:
            continue
        row = rows[r]
        res = P.compare(row.els, centre.els, (row.pivot, centre.pivot))
        pairs = [(i, j) for i, (j, _) in res.matches.items()]
        keep = P._lis_keep(pairs)
        # matches that cross the pivot are not columns (Q30-2)
        keep = {(i, j) for (i, j) in keep
                if (i - row.pivot) * (j - centre.pivot) > 0 or (i == row.pivot and j == centre.pivot)}
        for i, j in keep:
            cols[j].cells[r] = i
        anchors = sorted(keep)
        bounds = [(-1, -1)] + anchors + [(len(row.els), len(centre.els))]
        for (i0, j0), (i1, j1) in zip(bounds, bounds[1:]):
            free = [i for i in range(i0 + 1, i1)]
            empty = [j for j in range(j0 + 1, j1) if r not in cols[j].cells]
            left_of_pivot = j1 <= centre.pivot
            # replacement first, from the pivot side (Q30-3)
            fr = list(reversed(free)) if left_of_pivot else list(free)
            em = list(reversed(empty)) if left_of_pivot else list(empty)
            while fr and em:
                cols[em.pop(0)].cells[r] = fr.pop(0)
            rest = sorted(fr)
            gap = j0  # inserted after centre position j0
            slot = inserted.setdefault(gap, [])
            for i in rest:
                form = row.els[i].form
                target = next((col for col in slot if r not in col.cells and form in col.forms(rows)), None)
                if target is None:
                    target = Column()
                    slot.append(target)
                target.cells[r] = i
                target.offsets.append(i - i1)
        # units matched out of order (O3) or across the pivot: their own column, marked
        placed = {k for col in cols for rr, k in col.cells.items() if rr == r}
        placed |= {k for sl in inserted.values() for col in sl for rr, k in col.cells.items() if rr == r}
        for i in range(len(row.els)):
            if i not in placed:
                col = Column({r: i}, moved=True)
                inserted.setdefault(-2, []).append(col)
    for sl in inserted.values():
        sl.sort(key=lambda col: sum(col.offsets) / len(col.offsets) if col.offsets else 0)
    ordered: list[Column] = []
    ordered.extend(inserted.get(-1, []))
    for k in range(len(centre.els)):
        ordered.append(cols[k])
        ordered.extend(inserted.get(k, []))
    ordered.extend(inserted.get(-2, []))
    m = Matrix(rows, ordered, c)
    m.kinds = [kind(m, x) for x in range(len(ordered))]
    return m


def kind(m: Matrix, c: int) -> str:
    col = m.cols[c]
    if col.pivot:
        return "pivot"
    n = len(m.rows)
    forms = col.forms(m.rows)
    fill = len(forms) / n
    cnt = Counter(forms)
    top = cnt.most_common(1)[0][1] if cnt else 0
    if fill == 1 and len(cnt) == 1:
        return "fixe"
    if top / n >= REL:
        return "quasi-fixe"
    if n >= 3 and fill >= REL and 2 <= len(cnt) <= 3:
        return "alternance"
    if fill < REL and top >= 2 and top / max(len(forms), 1) >= REL:
        return "facultatif"
    return "libre"


def template(m: Matrix, min_fill: float = 0.0) -> str:
    """Compact writing: fixe → form; quasi-fixe → form*; alternance → {a|b}; facultatif
    groups with the same rows → [a b]; consecutive free slots → […]."""
    out, k = [], 0
    cols = m.cols
    # optional elements present in fewer than min_fill of the rows are read as free slots
    kinds = [("libre" if t == "facultatif" and len(c.cells) / len(m.rows) < min_fill else t)
             for c, t in zip(m.cols, m.kinds)]
    while k < len(cols):
        t = kinds[k]
        col = cols[k]
        forms = col.forms(m.rows)
        if t in ("fixe", "pivot"):
            out.append(forms[0] if t == "fixe" else m.rows[m.centre].els[col.cells[m.centre]].form)
        elif t == "quasi-fixe":
            out.append(Counter(forms).most_common(1)[0][0] + "*")
        elif t == "alternance":
            out.append("{" + "|".join(f for f, _ in Counter(forms).most_common()) + "}")
        elif t == "facultatif":
            rows = set(col.cells)
            group = [Counter(forms).most_common(1)[0][0]]
            while k + 1 < len(cols) and kinds[k + 1] == "facultatif" and set(cols[k + 1].cells) == rows:
                k += 1
                group.append(Counter(cols[k].forms(m.rows)).most_common(1)[0][0])
            out.append("[" + " ".join(group) + "]")
        else:
            while k + 1 < len(cols) and kinds[k + 1] == "libre":
                k += 1
            if not out or out[-1] != "[…]":
                out.append("[…]")
        k += 1
    return " ".join(out)


@dataclass
class Constraint:
    kind: str        # équivalence | implication | exclusion
    a: str
    b: str
    support: int
    rows: list[str]
    p: float
    status: str = "ملاحظ"


def _hyper_sf(k: int, N: int, K: int, n: int) -> float:
    """P(X ≥ k), X hypergeometric (population N, K successes, n draws)."""
    tot = math.comb(N, n)
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / tot


def _hyper_cdf(k: int, N: int, K: int, n: int) -> float:
    tot = math.comb(N, n)
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(max(0, n - (N - K)), k + 1)) / tot


def constraints(m: Matrix, min_support: int = 2, alpha: float = 0.05) -> list[Constraint]:
    """Between optional elements that keep the same form (facultatif / quasi-fixe columns),
    grouped by identical sets of rows. Status مثبت only with support ≥ 3 and p (BH) < α."""
    n = len(m.rows)
    groups: dict[frozenset, list[str]] = {}
    for col, t in zip(m.cols, m.kinds):
        if t not in ("facultatif", "quasi-fixe") or len(col.cells) == n:
            continue
        rows = frozenset(r for r, k in col.cells.items()
                         if m.rows[r].els[k].form == Counter(col.forms(m.rows)).most_common(1)[0][0])
        if 0 < len(rows) < n:
            groups.setdefault(rows, []).append(Counter(col.forms(m.rows)).most_common(1)[0][0])
    items = [(rows, " ".join(f)) for rows, f in groups.items()]
    out = []
    for x in range(len(items)):
        for y in range(len(items)):
            if x == y:
                continue
            A, a = items[x]
            B, b = items[y]
            inter = A & B
            if A == B and x < y:
                out.append(Constraint("équivalence", a, b, len(A), _labels(m, A), _hyper_sf(len(A), n, len(B), len(A))))
            elif A < B and len(A) >= min_support:
                out.append(Constraint("implication", a, b, len(A), _labels(m, A), _hyper_sf(len(A), n, len(B), len(A))))
            elif not inter and x < y and len(A) >= min_support and len(B) >= min_support:
                out.append(Constraint("exclusion", a, b, len(A) + len(B), _labels(m, A | B), _hyper_cdf(0, n, len(B), len(A))))
    # Benjamini-Hochberg inside the matrix
    ps = sorted(range(len(out)), key=lambda i: out[i].p)
    m_tests = len(out)
    for rank, i in enumerate(ps, 1):
        q = out[i].p * m_tests / rank
        if out[i].support >= 3 and q < alpha:
            out[i].status = "مثبت"
    return out


def _labels(m: Matrix, rows) -> list[str]:
    return [m.rows[r].label for r in sorted(rows)]


def render_text(m: Matrix) -> str:
    lines = []
    head = " | ".join(f"{k[:5]}" for k in m.kinds)
    lines.append(head)
    for r in range(len(m.rows)):
        lines.append(f"{m.rows[r].label:>7} " + " | ".join(m.cell(r, c) for c in range(len(m.cols))))
    return "\n".join(lines)

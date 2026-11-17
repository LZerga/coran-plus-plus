"""Level 1: direct comparison of two segments (SPEC §2.2, §2.3), rewritten.

An element is a unit (case). Codes between two elements:
E0 same form · E1 same base, letter or pronoun added/removed · E2 same base, pronoun
changed · E3 same root, other base · E4 otherwise (only used for replacements).

Alignment (in this order): the pivot (if any) · E0 blocks of ≥ 2 units, longest first,
wherever they are · single elements by decreasing proximity E0, E1, E2, E3, preferring
the partner that keeps the word order · E4 replacement when exactly one unit is left on
each side between the same two anchors (Q29).
"""

from __future__ import annotations

from dataclasses import dataclass, field

CODE_W = {0: 1.0, 1: 0.75, 2: 0.75, 3: 0.5}


@dataclass(frozen=True)
class El:
    form: str
    base: str
    root: str | None
    kind: str          # root | name | harf
    has_pron: bool
    has_prefix: bool
    ref: str = ""

    @property
    def content(self) -> bool:
        return self.kind != "harf"


def els_from(df) -> list[El]:
    return [El(r.form, r.base, r.root if isinstance(r.root, str) else None, r.kind,
               bool(r.has_pron), bool(r.has_prefix), r.ref) for r in df.itertuples(index=False)]


def code(a: El, b: El) -> int:
    if a.form == b.form:
        return 0
    if a.base == b.base:
        if a.has_pron and b.has_pron:
            return 2
        return 1
    if a.root and a.root == b.root:
        return 3
    return 4


@dataclass
class Op:
    kind: str            # O1 O2 O3 O5
    code: int | None     # E-code for O2
    a: tuple[int, ...]   # positions in A
    b: tuple[int, ...]   # positions in B
    dist: int            # distance to the pivot in units (0 = pivot, 1 = neighbour); -1 without pivot


@dataclass
class PairResult:
    matches: dict[int, tuple[int, int]]   # i in A -> (j in B, code)
    blocks: list[tuple[int, int, int]]    # (i, j, length) E0 runs of ≥ 2
    ops: list[Op] = field(default_factory=list)
    inversions: int = 0
    total: bool = False

    @property
    def common(self) -> int:
        return len(self.matches)

    def in_block(self) -> set[int]:
        s = set()
        for i, _, n in self.blocks:
            s.update(range(i, i + n))
        return s

    @property
    def nonblock_common(self) -> int:
        return len(set(self.matches) - self.in_block())

    @property
    def types(self) -> list[str]:
        t = []
        if self.total or self.blocks:
            t.append("R1")
        if self.nonblock_common >= 2:
            t.append("R2")
        return t or ["R3"]


def _maximal_blocks(A, B, used_a, used_b, pivot):
    """All E0 runs between free positions, longest first (greedy, non-overlapping)."""
    found = []
    na, nb = len(A), len(B)
    # dynamic programming table of common suffix lengths on forms
    L = [[0] * (nb + 1) for _ in range(na + 1)]
    for i in range(na - 1, -1, -1):
        for j in range(nb - 1, -1, -1):
            if A[i].form == B[j].form and i not in used_a and j not in used_b:
                L[i][j] = L[i + 1][j + 1] + 1
    cands = []
    for i in range(na):
        for j in range(nb):
            n = L[i][j]
            if n >= 2 and (i == 0 or j == 0 or L[i - 1][j - 1] == 0):
                cands.append((n, i, j))
    cands.sort(key=lambda x: (-x[0], abs(x[1] / max(na, 1) - x[2] / max(nb, 1))))
    for n, i, j in cands:
        # keep the longest free sub-run
        run = [k for k in range(n) if i + k not in used_a and j + k not in used_b]
        if len(run) < 2 or run != list(range(run[0], run[0] + len(run))):
            continue
        # only the free sub-run is kept (JOURNAL M-17: the whole run used to be kept, so a position
        # already taken by a longer block could be matched twice)
        i, j, n = i + run[0], j + run[0], len(run)
        if pivot:
            pa, pb = pivot
            ina, inb = i <= pa < i + n, j <= pb < j + n
            if ina != inb or (ina and pa - i != pb - j):
                continue
        for k in range(n):
            used_a.add(i + k)
            used_b.add(j + k)
        found.append((i, j, n))
    return found


def _lis_keep(pairs: list[tuple[int, int]]) -> set[tuple[int, int]]:
    """Longest increasing subsequence of B positions taken in A order."""
    pairs = sorted(pairs)
    import bisect
    tails, idx, prev = [], [], [-1] * len(pairs)
    for k, (_, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails):
            tails.append(j)
            idx.append(k)
        else:
            tails[p] = j
            idx[p] = k
        prev[k] = idx[p - 1] if p else -1
    keep, k = set(), idx[-1] if idx else -1
    while k != -1:
        keep.add(pairs[k])
        k = prev[k]
    return keep


def compare(A: list[El], B: list[El], pivot: tuple[int, int] | None = None) -> PairResult:
    used_a, used_b = set(), set()
    matches: dict[int, tuple[int, int]] = {}
    if pivot:
        pa, pb = pivot
        matches[pa] = (pb, code(A[pa], B[pb]))
        # the pivot may sit in a block only facing the other pivot (Q29)
    blocks_raw = _maximal_blocks(A, B, set(), set(), pivot) if True else []
    for i, j, n in blocks_raw:
        for k in range(n):
            matches[i + k] = (j + k, 0)
            used_a.add(i + k)
            used_b.add(j + k)
    if pivot:
        used_a.add(pivot[0])
        used_b.add(pivot[1])
    # single elements by decreasing proximity
    for target in (0, 1, 2, 3):
        for i in range(len(A)):
            if i in used_a:
                continue
            best, best_key = None, None
            for j in range(len(B)):
                if j in used_b or code(A[i], B[j]) != target:
                    continue
                # order: B images of the nearest matched neighbours of i
                left = max((matches[k][0] for k in matches if k < i), default=-1)
                right = min((matches[k][0] for k in matches if k > i), default=len(B))
                inside = 0 if left < j < right else 1
                key = (inside, abs(i / max(len(A), 1) - j / max(len(B), 1)))
                if best_key is None or key < best_key:
                    best, best_key = j, key
            if best is not None:
                matches[i] = (best, target)
                used_a.add(i)
                used_b.add(best)
    res = PairResult(matches=matches, blocks=[])
    # blocks recomputed on the final matching: consecutive E0 pairs
    for i in sorted(matches):
        j, c = matches[i]
        if c != 0:
            continue
        if i - 1 in matches and matches[i - 1] == (j - 1, 0) and res.blocks and res.blocks[-1][0] + res.blocks[-1][2] == i:
            bi, bj, n = res.blocks[-1]
            res.blocks[-1] = (bi, bj, n + 1)
        else:
            res.blocks.append((i, j, 1))
    res.blocks = [b for b in res.blocks if b[2] >= 2]
    res.total = len(A) == len(B) and all(a.form == b.form for a, b in zip(A, B))
    _operations(A, B, res, pivot)
    return res


def _dist(pos: tuple[int, ...], piv: int | None) -> int:
    if piv is None or not pos:
        return -1
    return min(abs(p - piv) for p in pos)


def _runs(xs: list[int]) -> list[tuple[int, ...]]:
    runs, cur = [], []
    for x in sorted(xs):
        if cur and x != cur[-1] + 1:
            runs.append(tuple(cur))
            cur = []
        cur.append(x)
    if cur:
        runs.append(tuple(cur))
    return runs


def _operations(A, B, res: PairResult, pivot) -> None:
    pa = pivot[0] if pivot else None
    pb = pivot[1] if pivot else None
    pairs = [(i, j) for i, (j, _) in res.matches.items()]
    keep = _lis_keep(pairs) if pairs else set()
    # units for order: blocks count as one unit
    unit_of = {}
    for k, (i, j, n) in enumerate(res.blocks):
        for t in range(n):
            unit_of[i + t] = ("b", k)
    moved = [(i, j) for (i, j) in pairs if (i, j) not in keep]
    if moved:
        units = {}
        for i, j in pairs:
            u = unit_of.get(i, ("s", i))
            units.setdefault(u, (i, j))
        seq = sorted(units.values())
        inv = 0
        for x in range(len(seq)):
            for y in range(x + 1, len(seq)):
                if seq[x][1] > seq[y][1]:
                    inv += 1
        res.inversions = inv
        res.ops.append(Op("O3", None, tuple(i for i, _ in moved), tuple(j for _, j in moved),
                          _dist(tuple(i for i, _ in moved), pa)))
    # gaps between monotone anchors
    anchors = sorted(keep)
    free_a = [i for i in range(len(A)) if i not in res.matches]
    free_b = [j for j in range(len(B)) if j not in {j for j, _ in res.matches.values()}]
    bounds = [(-1, -1)] + anchors + [(len(A), len(B))]
    repl_a, repl_b = set(), set()
    for (i0, j0), (i1, j1) in zip(bounds, bounds[1:]):
        ga = [i for i in free_a if i0 < i < i1]
        gb = [j for j in free_b if j0 < j < j1]
        if len(ga) == 1 and len(gb) == 1:
            res.ops.append(Op("O2", 4, (ga[0],), (gb[0],), _dist((ga[0],), pa)))
            repl_a.add(ga[0])
            repl_b.add(gb[0])
    for i, (j, c) in sorted(res.matches.items()):
        if c in (1, 2, 3) and i != pa:
            res.ops.append(Op("O2", c, (i,), (j,), _dist((i,), pa)))
    for run in _runs([i for i in free_a if i not in repl_a]):
        res.ops.append(Op("O1", None, run, (), _dist(run, pa)))
    for run in _runs([j for j in free_b if j not in repl_b]):
        res.ops.append(Op("O1", None, (), run, _dist(run, pb)))
    if pivot:
        def place(p, n):
            return "first" if p == 0 else ("last" if p == n - 1 else "middle")
        if place(pa, len(A)) != place(pb, len(B)):
            res.ops.append(Op("O5", None, (pa,), (pb,), 0))


def similarity(A: list[El], B: list[El], res: PairResult, pivot=None) -> float:
    """Dice similarity on content units (no حروف, Q36), pivot excluded. Seconde to the typology."""
    pa = pivot[0] if pivot else None
    pb = pivot[1] if pivot else None
    na = sum(1 for k, e in enumerate(A) if e.content and k != pa)
    nb = sum(1 for k, e in enumerate(B) if e.content and k != pb)
    if na + nb == 0:
        return 0.0
    m = sum(CODE_W[c] for i, (j, c) in res.matches.items() if i != pa and A[i].content and B[j].content)
    return 2 * m / (na + nb)


def describe(A: list[El], B: list[El], res: PairResult) -> str:
    names = {0: "E0", 1: "E1", 2: "E2", 3: "E3", 4: "E4"}
    parts = ["+".join(res.types)]
    for i, j, n in res.blocks:
        parts.append("بلوك:" + " ".join(a.form for a in A[i:i + n]))
    for op in res.ops:
        if op.kind == "O1":
            side = A if op.a else B
            pos = op.a or op.b
            parts.append(f"O1({'−' if op.a else '+'}{' '.join(side[p].form for p in pos)})")
        elif op.kind == "O2":
            parts.append(f"O2-{names[op.code]}({A[op.a[0]].form}→{B[op.b[0]].form})")
        elif op.kind == "O3":
            parts.append(f"O3({res.inversions})")
        else:
            parts.append("O5")
    return " ; ".join(parts)

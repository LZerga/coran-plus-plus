"""Minimal variations on free windows (Q48).

The segment scan (variations.py) compares whole segments, cut at the pause marks. The
متشابه tradition compares *passages*: the stretch that differs with its shared context,
wherever the pauses fall (Q45). Here the unit is the verse pair, aligned locally:

  1. anchors = maximal runs of ≥ 2 identical forms shared by the two verses;
  2. the anchors are chained in order (heaviest monotone chain);
  3. between two consecutive anchors, the gap (≤ 4 units on each side) is measured with
     the operations of SPEC §2.11 (pairs.compare); a larger gap breaks the chain; the
     start and the end of the verse count as shared context;
  4. a window variation = shared context, then at most two operations, then shared
     context; windows are maximal (the context runs up to the next difference).

Only forms are used (E0 on the written form, E1–E4 inside the gaps); nothing is cut or
merged in the text.
"""

from __future__ import annotations

import collections
from dataclasses import dataclass

MAX_GAP = 4      # units on each side of a gap
# the two sets of section 6 of the report (same lists as run_all.py, frame « … كل شيء X »)
KULL_A = {"قَدِير", "شَهِيد", "وَكِيل", "حَفِيظ", "شَهِيدا", "حَسِيبا", "قَدِيرا", "وَكِيلا", "حَفِيظا", "رَقِيبا", "مُقِيتا"}
KULL_B = {"عَلِيم", "بَصِير", "خَبِير", "مُحِيط", "عَلِيما", "بَصِيرا", "خَبِيرا", "مُحِيطا"}
MAX_OPS = 2
MIN_COMMON = 3   # shared units in the window


def anchors(A: list[str], B: list[str], min_len: int = 2) -> list[tuple[int, int, int]]:
    """Maximal runs of identical forms (i in A, j in B, length)."""
    pos = collections.defaultdict(list)
    for j, b in enumerate(B):
        pos[b].append(j)
    out, prev = [], {}
    for i, a in enumerate(A):
        cur = {j: prev.get(j - 1, 0) + 1 for j in pos.get(a, ())}
        for j, n in prev.items():
            if j + 1 not in cur and n >= min_len:
                out.append((i - n, j - n + 1, n))
        prev = cur
    for j, n in prev.items():
        if n >= min_len:
            out.append((len(A) - n, j - n + 1, n))
    return sorted(out)


def chain(anc: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    """Heaviest chain of anchors increasing in both verses, without overlap."""
    if not anc:
        return []
    best = [n for _, _, n in anc]
    back = [-1] * len(anc)
    for k, (i, j, n) in enumerate(anc):
        for p in range(k):
            pi, pj, pn = anc[p]
            if pi + pn <= i and pj + pn <= j and best[p] + n > best[k]:
                best[k], back[k] = best[p] + n, p
    k = max(range(len(anc)), key=best.__getitem__)
    out = []
    while k != -1:
        out.append(anc[k])
        k = back[k]
    return out[::-1]


@dataclass
class Gap:
    a: tuple[int, int]      # [start, end) in A
    b: tuple[int, int]
    ops: list               # pairs.Op, positions relative to the gap
    edge: str = ""          # "start" | "end" when the gap touches the verse boundary


@dataclass
class WindowVar:
    va: tuple[int, int]
    vb: tuple[int, int]
    a: tuple[int, int]      # window [start, end) in A
    b: tuple[int, int]
    gaps: list[Gap]
    common: int
    left: int = 0           # shared units before the change (context on the left)

    @property
    def n_ops(self) -> int:
        return sum(len(g.ops) for g in self.gaps)


def _gap(A, B, ia, ja, P, edge="") -> Gap | None:
    (a0, a1), (b0, b1) = ia, ja
    if a1 - a0 > MAX_GAP or b1 - b0 > MAX_GAP:
        return None
    if a1 == a0 and b1 == b0:
        return Gap(ia, ja, [], edge)
    ops = P.compare(A[a0:a1], B[b0:b1], None).ops if a1 > a0 and b1 > b0 else [_insertion(a1 - a0, b1 - b0)]
    return Gap(ia, ja, ops, edge)


def _insertion(na: int, nb: int):
    from .pairs import Op
    return Op("O1", None, tuple(range(na)), tuple(range(nb)), -1)


def windows(A, B, va, vb, P) -> list[WindowVar]:
    """Window variations between two verses (A, B: lists of pairs.El): one window per
    difference (a gap with 1 or 2 operations), its shared context running up to the
    neighbouring difference or to the verse boundary."""
    fa, fb = [e.form for e in A], [e.form for e in B]
    ch = chain(anchors(fa, fb))
    if not ch:
        return []
    # gaps[m] sits before anchor m; gaps[len(ch)] after the last anchor
    gaps: list[Gap | None] = [_gap(A, B, (0, ch[0][0]), (0, ch[0][1]), P, "start")]
    for (i1, j1, n1), (i2, j2, _) in zip(ch, ch[1:]):
        gaps.append(_gap(A, B, (i1 + n1, i2), (j1 + n1, j2), P))
    il, jl, nl = ch[-1]
    gaps.append(_gap(A, B, (il + nl, len(A)), (jl + nl, len(B)), P, "end"))

    def quiet(g):
        return g is not None and not g.ops

    def context(k, use_left, use_right):
        """Anchors of the shared context around gap k, up to the neighbouring differences."""
        lo = k
        while use_left and lo - 1 >= 1 and quiet(gaps[lo - 1]):
            lo -= 1
        hi = k
        while use_right and hi + 1 <= len(ch) - 1 and quiet(gaps[hi + 1]):
            hi += 1
        left = list(range(lo - 1, k)) if use_left and k > 0 else []
        right = list(range(k, hi + 1)) if use_right and k < len(ch) else []
        return left, right

    def emit(g, left, right, a0, b0, a1, b1):
        common = sum(ch[m][2] for m in left + right)
        if common >= MIN_COMMON and common >= 0.6 * max(a1 - a0, b1 - b0):
            out.append(WindowVar(va, vb, (a0, a1), (b0, b1), [g], common, sum(ch[m][2] for m in left)))

    out: list[WindowVar] = []
    for k, g in enumerate(gaps):
        if g is not None and g.ops and len(g.ops) <= MAX_OPS:
            left, right = context(k, True, True)
            a0, b0 = (ch[left[0]][0], ch[left[0]][1]) if left else (0, 0)
            a1, b1 = (ch[right[-1]][0] + ch[right[-1]][2], ch[right[-1]][1] + ch[right[-1]][2]) if right else (len(A), len(B))
            emit(g, left, right, a0, b0, a1, b1)
        elif g is None:
            # the parallel stops here; it is a variation only if the frontier unit is a
            # variant of the same word (same base or same root: E1–E3), on one side
            if k > 0:
                i, j = ch[k - 1][0] + ch[k - 1][2], ch[k - 1][1] + ch[k - 1][2]
                if i < len(A) and j < len(B) and 1 <= P.code(A[i], B[j]) <= 3:
                    left, _ = context(k, True, False)
                    op = P.Op("O2", P.code(A[i], B[j]), (0,), (0,), -1)
                    emit(Gap((i, i + 1), (j, j + 1), [op], "ouvert"), left, [], ch[left[0]][0], ch[left[0]][1], i + 1, j + 1)
            if k < len(ch):
                i, j = ch[k][0] - 1, ch[k][1] - 1
                if i >= 0 and j >= 0 and 1 <= P.code(A[i], B[j]) <= 3:
                    _, right = context(k, False, True)
                    op = P.Op("O2", P.code(A[i], B[j]), (0,), (0,), -1)
                    emit(Gap((i, i + 1), (j, j + 1), [op], "ouvert"), [], right, i, j,
                         ch[right[-1]][0] + ch[right[-1]][2], ch[right[-1]][1] + ch[right[-1]][2])
    return out


# --- scan of the whole Quran -----------------------------------------------------------

def candidate_pairs(vf: dict, n: int = 3) -> list[tuple]:
    """Verse pairs sharing a run of n identical forms (no cap: 61 751 pairs in Hafs)."""
    idx = collections.defaultdict(set)
    for v, f in vf.items():
        for i in range(len(f) - n + 1):
            idx[tuple(f[i:i + n])].add(v)
    pairs = set()
    for vs in idx.values():
        vs = sorted(vs)
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                pairs.add((vs[i], vs[j]))
    return sorted(pairs)


def opname(o) -> str:
    return o.kind if o.code is None else f"{o.kind}-E{o.code}"


def changed(w: WindowVar, side: str) -> tuple[int, int]:
    """Positions [start, end) of the changed units on one side; an insertion point
    (empty range) when nothing is written on that side."""
    g = w.gaps[0]
    return g.a if side == "a" else g.b


def category(w: WindowVar, A, B) -> str:
    """Same labels as tradition.variation_category, read on the gap."""
    g = w.gaps[0]
    ga, gb = A[g.a[0]:g.a[1]], B[g.b[0]:g.b[1]]
    if ga and gb and all(o.kind == "O1" for o in g.ops):
        return "remplacement d'un groupe"     # nothing in common inside the gap
    cats = []
    for o in g.ops:
        if o.kind == "O1":
            side = [ga[p] for p in o.a if p < len(ga)] if o.a and ga else [gb[p] for p in o.b if p < len(gb)]
            cats.append("ajout d'un حرف" if side and all(e.kind == "harf" for e in side) else "ajout d'un mot plein")
        elif o.kind == "O2":
            if o.code in (1, 2):
                cats.append("lettre collée ou pronom")
            elif o.code == 3:
                cats.append("même racine, autre forme")
            else:
                a, b = ga[o.a[0]], gb[o.b[0]]
                cats.append("حرف contre حرف" if a.kind == "harf" and b.kind == "harf" else "autre mot")
        elif o.kind == "O3":
            cats.append("inversion")
    cats = sorted(set(cats))
    return cats[0] if len(cats) == 1 else "deux opérations différentes"


def scan(units, P) -> tuple[list[WindowVar], dict]:
    u = units[~units.basmala]
    ve = {(s, a): P.els_from(g) for (s, a), g in u.groupby(["sura", "aya"], sort=False)}
    vf = {v: [e.form for e in els] for v, els in ve.items()}
    out = []
    for va, vb in candidate_pairs(vf):
        out.extend(windows(ve[va], ve[vb], va, vb, P))
    return out, ve


def _wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return c - h, c + h


def analyse(units, types, occ, mini, trad_rows, cited_pairs, P, rng) -> dict:
    """Window variations over the whole Quran, compared with the segment scan and with
    the tradition (rows of tradition.analyse; cited_pairs = verse pairs cited together)."""
    import re as _re
    from . import tradition as TR

    wins, ve = scan(units, P)
    u = units[~units.basmala]
    # segment of each unit, and whether it closes its segment / its verse
    seg = {}
    for (s, a), g in u.groupby(["sura", "aya"], sort=False):
        ids = list(g.seg_souple)
        seg[(s, a)] = ids
    tk = {}
    for t, s in enumerate(types):
        tk[tuple(e.form for e in s.els)] = t
    minimal = {(min(m.a, m.b), max(m.a, m.b)) for m in mini}
    seg_text = {}
    for (s, a), g in u.groupby(["sura", "aya"], sort=False):
        for sid, gg in g.groupby("seg_souple", sort=False):
            seg_text[sid] = tuple(gg.form)

    def word(el):
        return int(_re.match(r"\d+", el.ref.split(":")[2]).group())

    rows = []
    for w in wins:
        A, B = ve[w.va], ve[w.vb]
        g = w.gaps[0]
        sa, sb = seg[w.va], seg[w.vb]
        # segments holding the change (insertion: the unit before the insertion point)
        ia = g.a[0] if g.a[1] > g.a[0] else max(g.a[0] - 1, 0)
        ib = g.b[0] if g.b[1] > g.b[0] else max(g.b[0] - 1, 0)
        ta, tb = tk.get(seg_text[sa[ia]]), tk.get(seg_text[sb[ib]])
        if ta == tb:
            seen = "segments identiques"
        elif ta is not None and tb is not None and (min(ta, tb), max(ta, tb)) in minimal:
            seen = "déjà vue (segments)"
        else:
            seen = "nouvelle"
        cross = len(set(sa[w.a[0]:w.a[1]])) > 1 or len(set(sb[w.b[0]:w.b[1]])) > 1
        last_a = g.a[1] - 1 if g.a[1] > g.a[0] else None
        last_b = g.b[1] - 1 if g.b[1] > g.b[0] else None

        def closes(ids, i):
            return i is not None and (i == len(ids) - 1 or ids[i + 1] != ids[i])

        def opens(ids, i):
            return i is not None and (i == 0 or ids[i - 1] != ids[i])

        first_a = g.a[0] if g.a[1] > g.a[0] else None
        first_b = g.b[0] if g.b[1] > g.b[0] else None
        rows.append({
            "a": f"{w.va[0]}:{w.va[1]}", "b": f"{w.vb[0]}:{w.vb[1]}",
            "text_a": " ".join(e.form for e in A[w.a[0]:w.a[1]]), "text_b": " ".join(e.form for e in B[w.b[0]:w.b[1]]),
            "change_a": " ".join(e.form for e in A[g.a[0]:g.a[1]]), "change_b": " ".join(e.form for e in B[g.b[0]:g.b[1]]),
            "ops": " ".join(opname(o) for o in g.ops), "n_ops": len(g.ops), "edge": g.edge,
            "category": category(w, A, B), "seen": seen, "cross_pause": cross, "common": w.common,
            "left_ctx": w.left,
            "closes_segment": closes(sa, last_a) or closes(sb, last_b),
            "closes_aya": (last_a is not None and last_a == len(A) - 1) or (last_b is not None and last_b == len(B) - 1),
            "opens_segment": opens(sa, first_a) or opens(sb, first_b),
            "words_a": [word(e) for e in A[w.a[0]:w.a[1]]], "words_b": [word(e) for e in B[w.b[0]:w.b[1]]],
            "same_sura": w.va[0] == w.vb[0],
        })

    # base rates: share of units closing / opening a segment, in the verses that hold windows
    vs = {v for w in wins for v in (w.va, w.vb)}
    n_units = sum(len(seg[v]) for v in vs)
    n_close = sum(sum(1 for i in range(len(seg[v])) if i == len(seg[v]) - 1 or seg[v][i + 1] != seg[v][i]) for v in vs)
    n_open = sum(sum(1 for i in range(len(seg[v])) if i == 0 or seg[v][i - 1] != seg[v][i]) for v in vs)
    n_aya = len(vs)
    real = [r for r in rows if r["change_a"] and r["change_b"]]   # both sides written: two chances to touch the edge
    base_close = 1 - (1 - n_close / n_units) ** 2
    base_open = 1 - (1 - n_open / n_units) ** 2
    base_aya = 1 - (1 - n_aya / n_units) ** 2

    # recall of the tradition's pairs
    by_pair = collections.defaultdict(list)
    for r in rows:
        by_pair[(r["a"], r["b"])].append(r)
    rec = []
    for t in trad_rows:
        ws = by_pair.get((t["a"], t["b"]), [])
        hit_any = bool(ws)
        wa, wb = set(t.get("words_a", [])), set(t.get("words_b", []))
        hit_cited = any((wa & set(r["words_a"])) or (wb & set(r["words_b"])) for r in ws)
        seg_found = t["status"] in ("répétition exacte", "variation minimale retrouvée")
        rec.append({"a": t["a"], "b": t["b"], "status": t["status"], "seg_found": seg_found,
                    "window": hit_any, "window_cited": hit_cited, "books": t["books"]})
    n = len(rec)
    recall = {
        "segments": sum(r["seg_found"] for r in rec) / n,
        "windows_cited": sum(r["window_cited"] for r in rec) / n,
        "windows_any": sum(r["window"] for r in rec) / n,
        "union_cited": sum(r["seg_found"] or r["window_cited"] for r in rec) / n,
        "by_status": {st: (sum(r["window_cited"] for r in rec if r["status"] == st),
                           sum(1 for r in rec if r["status"] == st)) for st in {r["status"] for r in rec}},
    }

    # reverse: which window variations does the tradition treat (verse pair cited together)?
    for r in rows:
        r["treated"] = (r["a"], r["b"]) in cited_pairs
        r["position"] = position(r["opens_segment"], r["closes_segment"]) if r["change_a"] and r["change_b"] else ""

    def rates(key, sub=None):
        sub = rows if sub is None else sub
        labels = [str(r[key]) for r in sub]
        y = [r["treated"] for r in sub]
        g2, p = TR.permutation_p(labels, y, rng, k=1000)
        out = []
        for lab, k in collections.Counter(labels).most_common():
            kk = sum(1 for l, t in zip(labels, y) if l == lab and t)
            lo, hi = _wilson(kk, k)
            out.append({"label": lab, "n": k, "k": kk, "rate": kk / k, "lo": lo, "hi": hi})
        return {"rows": out, "g2": g2, "p": p}

    distinct = {(r["text_a"], r["text_b"]) for r in rows}
    sub = collections.Counter()
    for r in rows:
        if r["ops"] in ("O2-E4", "O2-E3") and len(r["change_a"].split()) == 1:
            sub[tuple(sorted((r["change_a"], r["change_b"])))] += 1
    return {
        "candidates": len(candidate_pairs({v: [e.form for e in els] for v, els in ve.items()})),
        "windows": len(rows), "distinct": len(distinct),
        "verse_pairs": len(by_pair),
        "seen": dict(collections.Counter(r["seen"] for r in rows)),
        "cross_pause": sum(r["cross_pause"] for r in rows), "open": sum(r["edge"] == "ouvert" for r in rows),
        "by_category": dict(collections.Counter(r["category"] for r in rows)),
        "by_nops": dict(collections.Counter(r["n_ops"] for r in rows)),
        "position": {"n": len(real),
                     "closes_segment": sum(r["closes_segment"] for r in real) / len(real), "base_close": base_close,
                     "opens_segment": sum(r["opens_segment"] for r in real) / len(real), "base_open": base_open,
                     "closes_aya": sum(r["closes_aya"] for r in real) / len(real), "base_aya": base_aya},
        "positions": _positions(rows, seg, rng),
        "treat_by_position": rates("position", [r for r in rows if r["position"]]),
        "strict": _strict(rows, rec, base_close, base_aya),
        "by_left": _by_left(rows, base_close, base_aya),
        "recall": recall, "recall_rows": rec,
        "treated": sum(r["treated"] for r in rows),
        "treat_by_category": rates("category"), "treat_by_close": rates("closes_segment"),
        "treat_by_seen": rates("seen"), "treat_by_cross": rates("same_sura"),
        "substitutions": sub.most_common(40),
        "kull_sets": {"within_a": sum(n for (a, b), n in sub.items() if a in KULL_A and b in KULL_A),
                      "within_b": sum(n for (a, b), n in sub.items() if a in KULL_B and b in KULL_B),
                      "cross": [(a, b, n) for (a, b), n in sub.items()
                                if (a in KULL_A and b in KULL_B) or (a in KULL_B and b in KULL_A)]},
        "rows": rows,
    }


def _strict(rows, rec, base_close, base_aya, min_common: int = 5) -> dict:
    """The same measures on windows with a longer shared context (≥ 5 units)."""
    keep = [r for r in rows if r["common"] >= min_common]
    real = [r for r in keep if r["change_a"] and r["change_b"]]
    pairs = collections.defaultdict(list)
    for r in keep:
        pairs[(r["a"], r["b"])].append(r)
    hit = 0
    for t in rec:
        ws = pairs.get((t["a"], t["b"]), [])
        if t["seg_found"] or ws:
            hit += 1
    return {"min_common": min_common, "windows": len(keep),
            "closes_segment": sum(r["closes_segment"] for r in real) / len(real), "base_close": base_close,
            "closes_aya": sum(r["closes_aya"] for r in real) / len(real), "base_aya": base_aya,
            "union_any": hit / len(rec)}


LEFT_BINS = [(0, 0, "0"), (1, 3, "1–3"), (4, 6, "4–6"), (7, 10, "7–10"), (11, 10**6, "11 et plus")]


def _by_left(rows, base_close, base_aya) -> list[dict]:
    """Where the change falls, and how often the tradition treats it, by the length of
    the shared context on its left (the same measure for a change in the middle of a
    verse and for a change at its end)."""
    out = []
    for lo, hi, lab in LEFT_BINS:
        sub = [r for r in rows if lo <= r["left_ctx"] <= hi]
        real = [r for r in sub if r["change_a"] and r["change_b"]]
        if not real:
            continue
        k = sum(r["closes_segment"] for r in real)
        ka = sum(r["closes_aya"] for r in real)
        kt = sum(r["treated"] for r in sub)
        out.append({"label": lab, "n": len(sub), "n_real": len(real),
                    "closes_segment": k / len(real), "cs_ci": _wilson(k, len(real)),
                    "closes_aya": ka / len(real), "ca_ci": _wilson(ka, len(real)),
                    "treated": kt / len(sub), "tr_ci": _wilson(kt, len(sub)),
                    "base_close": base_close, "base_aya": base_aya})
    return out


POSITIONS = ["clôture", "ouverture", "milieu", "les deux"]


def position(opens: bool, closes: bool) -> str:
    """Place of a change in its segment (on either verse)."""
    return "les deux" if opens and closes else "ouverture" if opens else "clôture" if closes else "milieu"


def _positions(rows, seg, rng, k: int = 20) -> list[dict]:
    """Observed place of the changes against chance: for every observed window, k random
    units are drawn in each of its two verses and classified the same way."""
    real = [r for r in rows if r["position"]]
    obs = collections.Counter(r["position"] for r in real)
    null = collections.Counter()
    for r in real:
        va = tuple(int(x) for x in r["a"].split(":"))
        vb = tuple(int(x) for x in r["b"].split(":"))
        ia, ib = seg[va], seg[vb]
        for _ in range(k):
            i, j = int(rng.integers(len(ia))), int(rng.integers(len(ib)))
            o = (i == 0 or ia[i - 1] != ia[i]) or (j == 0 or ib[j - 1] != ib[j])
            c = (i == len(ia) - 1 or ia[i + 1] != ia[i]) or (j == len(ib) - 1 or ib[j + 1] != ib[j])
            null[position(o, c)] += 1
    n, m = len(real), sum(null.values())
    return [{"label": p, "obs": obs[p] / n, "null": null[p] / m, "k": obs[p], "n": n} for p in POSITIONS]


# --- negative control: the Quran cut at arbitrary places ---------------------------------

def _place_counts(units: list[list], P, cap: int = 150) -> dict:
    """Where the changes fall in the unit (both sides written). A run of 3 forms found in more
    than `cap` units is left out."""
    fr = [[e.form for e in u] for u in units]
    idx = collections.defaultdict(set)
    for i, f in enumerate(fr):
        for j in range(len(f) - 2):
            idx[tuple(f[j:j + 3])].add(i)
    pairs = set()
    for vs in idx.values():
        if len(vs) > cap:
            continue
        vs = sorted(vs)
        for a in range(len(vs)):
            for b in range(a + 1, len(vs)):
                pairs.add((vs[a], vs[b]))
    obs = collections.Counter()
    types = {}

    def place(i, j, la, lb):
        o, c = i == 0 or j == 0, i == la - 1 or j == lb - 1
        return "les deux" if o and c else "ouverture" if o else "clôture" if c else "milieu"

    for a, b in sorted(pairs):
        A, B = units[a], units[b]
        for w in windows(A, B, a, b, P):
            g = w.gaps[0]
            if g.a[1] > g.a[0] and g.b[1] > g.b[0]:
                la, lb = len(A), len(B)
                pl = place(g.a[1] - 1, g.b[1] - 1, la, lb) if g.a[1] == la or g.b[1] == lb else place(g.a[0], g.b[0], la, lb)
                obs[pl] += 1
                ta, tb = " ".join(fr[a][g.a[0]:g.a[1]]), " ".join(fr[b][g.b[0]:g.b[1]])
                types[(min(ta, tb), max(ta, tb), pl)] = pl
    n, t = sum(obs.values()), collections.Counter(types.values())
    nt = sum(t.values())
    return {"n": n, "close": obs["clôture"] / max(n, 1), "open": obs["ouverture"] / max(n, 1), "mid": obs["milieu"] / max(n, 1),
            "n_types": nt, "type_close": t["clôture"] / max(nt, 1), "type_open": t["ouverture"] / max(nt, 1)}


def chunks_control(units, P, size: int = 14) -> dict:
    """A verse boundary against an arbitrary boundary. A boundary counts as shared context, which
    favours the changes that touch it, whatever the text; so a word drawn at random is too low a
    reference. The same Quran cut every `size` units (about one mean verse) shows what the method
    alone gives. Distinct verses against distinct chunks."""
    u = units[~units.basmala]
    seen, verses_ = set(), []
    stream = []
    for _, g in u.groupby(["sura", "aya"], sort=False):
        els = P.els_from(g)
        stream += els
        key = tuple(e.form for e in els)
        if key not in seen:
            seen.add(key)
            verses_.append(els)
    chunks = [stream[i:i + size] for i in range(0, len(stream) - size + 1, size)]
    real, cut = _place_counts(verses_, P), _place_counts(chunks, P)
    return {"verses": real, "chunks": cut, "size": size, "d_close": real["close"] - cut["close"], "d_open": real["open"] - cut["open"],
            "d_close_type": real["type_close"] - cut["type_close"], "d_open_type": real["type_open"] - cut["type_open"]}

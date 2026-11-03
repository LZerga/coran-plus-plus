"""Parallel passages (récits) and the rhyme of the closings.

1. Blocks. Two verse pairs (a, b) and (a', b') belong to the same parallel passage when
   a' follows a (1 or 2 verses later, same sura), b' follows b likewise, and both pairs
   share a run of at least 3 forms (windows.candidate_pairs). A block of ≥ 2 verse pairs is
   a parallel passage; its two sides are aligned in one piece (windows.windows on the
   concatenated verses), so a variation can now straddle two verses.

2. Rhyme. The rhyme of a verse is read on the written form of its last word: its last
   letter and the kind of letter before it (و or ي, ا, other). The rhyme of a sura is its
   most frequent verse rhyme. For a variation that closes a verse on both sides, in two
   different suras, with two different rhymes, each form either matches the rhyme of its own
   sura or the rhyme of the other one; under chance both are equally likely (sign test).

Only written forms are used; the rhyme key is a property of the written form (QUESTIONS.md,
Q49).
"""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass

import numpy as np

from . import text as T
from . import windows as W


# --- rhyme ----------------------------------------------------------------------------

def rhyme(word: str) -> str:
    """Rhyme key of a written word: class of the letter before the last + last letter."""
    s = [c for c in T.skeleton(word) if "ء" <= c <= "ي"]
    if not s:
        return ""
    last = s[-1]
    prev = s[-2] if len(s) >= 2 else ""
    cls = "ي/و" if prev in "وي" else "ا" if prev in "اأإآ" else "·"
    return f"{cls}+{last}"


def verse_rhymes(units) -> dict[tuple[int, int], str]:
    """Rhyme of each verse (its last written word)."""
    u = units[~units.basmala]
    last = u.groupby(["sura", "aya"], sort=False).raw.agg(lambda r: r.iloc[-1])
    return {v: rhyme(w) for v, w in last.items()}


def sura_rhymes(vr: dict) -> dict[int, collections.Counter]:
    out = collections.defaultdict(collections.Counter)
    for (s, _), k in vr.items():
        out[s][k] += 1
    return out


def dominant(counts: collections.Counter, leave_out: str | None = None) -> str:
    """Most frequent rhyme of a sura, seen from a verse of rhyme `leave_out`. A verse whose rhyme
    leads, ties included, stays on it if at least one other verse shares it: otherwise, taking the
    verse out would make the other rhyme lead each time, and in a sura with two tied rhymes every
    verse would be « off rhyme ». A rhyme found on this verse alone never counts."""
    if leave_out is not None:
        if counts[leave_out] >= 2 and counts[leave_out] == max(counts.values()):
            return leave_out
        c = counts.copy()
        c[leave_out] -= 1
        return c.most_common(1)[0][0] if c else ""
    return counts.most_common(1)[0][0] if counts else ""


def same_rhyme_share(counts: collections.Counter, own: str) -> float:
    """Part of the OTHER verses of the sura that have the rhyme of this verse. No dominant rhyme is
    needed: the measure used to check the results that rest on one."""
    n = sum(counts.values())
    return (counts[own] - 1) / (n - 1) if n > 1 else 0.0


def _sign_p(k: int, n: int) -> float:
    """Two-sided exact binomial test, p = 1/2."""
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    tail = sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2))
               for i in range(lo + 1))
    return min(1.0, 2 * tail)


# --- blocks -----------------------------------------------------------------------------

@dataclass
class Block:
    pairs: list[tuple[tuple[int, int], tuple[int, int]]]

    @property
    def a(self) -> tuple[int, int, int]:          # sura, first aya, last aya
        ays = [p[0][1] for p in self.pairs]
        return self.pairs[0][0][0], min(ays), max(ays)

    @property
    def b(self) -> tuple[int, int, int]:
        ays = [p[1][1] for p in self.pairs]
        return self.pairs[0][1][0], min(ays), max(ays)


def blocks(cands: list[tuple]) -> list[Block]:
    """Chains of consecutive parallel verse pairs (union of steps of 1 or 2 verses)."""
    cset = set(cands)
    parent = {p: p for p in cands}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for (a, b) in cands:
        for da in (1, 2):
            for db in (1, 2):
                nxt = ((a[0], a[1] + da), (b[0], b[1] + db))
                if nxt in cset:
                    parent[find((a, b))] = find(nxt)
    groups = collections.defaultdict(list)
    for p in cands:
        groups[find(p)].append(p)
    out = []
    for g in groups.values():
        if len(g) < 2:
            continue
        blk = Block(sorted(g))
        (sa, a0, a1), (sb, b0, b1) = blk.a, blk.b
        if len({p[0][0] for p in g}) > 1 or len({p[1][0] for p in g}) > 1:
            continue
        if sa == sb and not (a1 < b0 or b1 < a0):    # the two sides overlap: a refrain inside one passage
            continue
        out.append(blk)
    return out


def _concat(ve, sura, first, last):
    els, owner = [], []
    for aya in range(first, last + 1):
        for e in ve.get((sura, aya), []):
            els.append(e)
            owner.append(aya)
    return els, owner


MIN_COVER = 0.4   # shared units / shorter side: known narratives 0.39–0.84, formula blocks < 0.3


def analyse(units, wrows, cited_pairs, P, rng=None) -> dict:
    """Parallel passages, variations inside them, and the rhyme of closing variations
    (wrows: rows of windows.analyse)."""
    u = units[~units.basmala]
    ve = {(s, a): P.els_from(g) for (s, a), g in u.groupby(["sura", "aya"], sort=False)}
    vf = {v: [e.form for e in els] for v, els in ve.items()}
    cands = W.candidate_pairs(vf)
    blks = blocks(cands)

    rows, var_rows = [], []
    for n, blk in enumerate(blks):
        (sa, a0, a1), (sb, b0, b1) = blk.a, blk.b
        A, oa = _concat(ve, sa, a0, a1)
        B, ob = _concat(ve, sb, b0, b1)
        ws = W.windows(A, B, (sa, a0), (sb, b0), P)
        ch = W.chain(W.anchors([e.form for e in A], [e.form for e in B]))
        shared = sum(x[2] for x in ch)
        straddle = 0
        for w in ws:
            g = w.gaps[0]
            ga = set(oa[g.a[0]:g.a[1]]) if g.a[1] > g.a[0] else set(oa[max(g.a[0] - 1, 0):g.a[0] + 1])
            gb = set(ob[g.b[0]:g.b[1]]) if g.b[1] > g.b[0] else set(ob[max(g.b[0] - 1, 0):g.b[0] + 1])
            cross = len(ga) > 1 or len(gb) > 1      # the change itself touches two verses
            straddle += cross
            var_rows.append({"block": n, "a": f"{sa}:{a0}-{a1}", "b": f"{sb}:{b0}-{b1}",
                             "change_a": " ".join(e.form for e in A[g.a[0]:g.a[1]]),
                             "change_b": " ".join(e.form for e in B[g.b[0]:g.b[1]]),
                             "ops": " ".join(W.opname(o) for o in g.ops), "category": W.category(w, A, B),
                             "straddles": cross})
        treated = any((f"{p[0][0]}:{p[0][1]}", f"{p[1][0]}:{p[1][1]}") in cited_pairs for p in blk.pairs)
        rows.append({"block": n, "a": f"{sa}:{a0}-{a1}", "b": f"{sb}:{b0}-{b1}", "pairs": len(blk.pairs),
                     "len_a": len(A), "len_b": len(B), "shared": shared, "cover": shared / max(min(len(A), len(B)), 1),
                     "variations": len(ws),
                     "straddling": straddle, "density": len(ws) / max(shared, 1) * 100,
                     "same_sura": sa == sb, "treated": treated})

    # tradition coverage by block size
    def size_class(k):
        return "2 paires" if k == 2 else "3 ou 4" if k <= 4 else "5 et plus"
    cov = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        c = cov[size_class(r["pairs"])]
        c[0] += r["treated"]
        c[1] += 1

    # rhyme of closing variations (from the verse-level windows)
    vr = verse_rhymes(units)
    sr = sura_rhymes(vr)
    last_word = {v: els[-1].form for v, els in ve.items()}
    types = {}
    for r in wrows:
        if not (r["closes_aya"] and r["change_a"] and r["change_b"]) or r["same_sura"]:
            continue
        va = tuple(int(x) for x in r["a"].split(":"))
        vb = tuple(int(x) for x in r["b"].split(":"))
        wa, wb = r["change_a"].split()[-1], r["change_b"].split()[-1]
        if wa != last_word[va] or wb != last_word[vb]:      # the change must be the last unit of both verses
            continue
        ka, kb = rhyme(wa), rhyme(wb)
        da, db = dominant(sr[va[0]], vr[va]), dominant(sr[vb[0]], vr[vb])
        # one count per couple of forms and couple of suras (formulas repeat)
        types.setdefault((wa, wb, va[0], vb[0]), (ka, kb, da, db, r["a"], r["b"]))
    test = {"own": 0, "swap": 0, "tie": 0, "n": 0}
    ex, contrast = [], {"same": [0, 0], "diff": [0, 0]}
    labels, ys = [], []
    for (wa, wb, sa_, sb_), (ka, kb, da, db, ra, rb) in types.items():
        if not ka or not kb:
            continue
        lab = "same" if da == db else "diff"
        contrast[lab][0] += ka != kb
        contrast[lab][1] += 1
        labels.append(lab)
        ys.append(ka != kb)
        if ka == kb or da == db:
            continue
        own = (ka == da) + (kb == db)
        swap = (ka == db) + (kb == da)
        test["n"] += 1
        if own > swap:
            test["own"] += 1
            if len(ex) < 60:
                ex.append((ra, rb, wa, wb, da, db))
        elif swap > own:
            test["swap"] += 1
        else:
            test["tie"] += 1
    test["p"] = _sign_p(test["own"], test["own"] + test["swap"])
    test["examples"] = ex
    if rng is not None and labels:
        from .tradition import permutation_p
        test["contrast_g2"], test["contrast_p"] = permutation_p(labels, ys, rng, k=2000)
    test["contrast"] = contrast
    recits = [r for r in rows if r["cover"] >= MIN_COVER]
    sens = {c: sum(r["cover"] >= c for r in rows) for c in (0.3, 0.4, 0.5)}
    cover_bins = []
    for lo, hi, lab in ((0, .2, "< 20 %"), (.2, .3, "20–30 %"), (.3, .4, "30–40 %"), (.4, .5, "40–50 %"),
                        (.5, .7, "50–70 %"), (.7, 1.01, "70 % et plus")):
        sub = [r for r in rows if lo <= r["cover"] < hi]
        cover_bins.append({"label": lab, "n": len(sub), "treated": sum(r["treated"] for r in sub) / max(len(sub), 1)})
    rv = [v for v in var_rows if rows[v["block"]]["cover"] >= MIN_COVER]

    big = sorted(recits, key=lambda r: -r["shared"])
    return {"blocks": len(rows), "recits": len(recits), "min_cover": MIN_COVER, "sensitivity": sens,
            "cover_bins": cover_bins, "recit_variations": len(rv),
            "recit_straddling": sum(v["straddles"] for v in rv),
            "recit_categories": dict(collections.Counter(v["category"] for v in rv)),
            "recit_treated": sum(r["treated"] for r in recits),
            "recit_density": sorted(r["variations"] / max(r["shared"], 1) * 100 for r in recits)[len(recits) // 2] if recits else 0,
            "pairs_in_blocks": sum(r["pairs"] for r in rows),
            "variations": len(var_rows), "straddling": sum(r["straddling"] for r in rows),
            "by_size": {k: {"treated": v[0], "n": v[1]} for k, v in cov.items()},
            "density_median": sorted(r["density"] for r in rows)[len(rows) // 2] if rows else 0,
            "top": big[:25], "rows": rows, "var_rows": var_rows,
            "categories": dict(collections.Counter(v["category"] for v in var_rows)),
            "straddle_categories": dict(collections.Counter(v["category"] for v in var_rows if v["straddles"])),
            "rhyme": test, "frame_end": frame_end(cands, vf, vr, sr, rng),
            "sura_rhyme_share": sorted(c.most_common(1)[0][1] / sum(c.values()) for c in sr.values())[len(sr) // 2]}


def frame_end(cands, vf, vr, sr, rng=None) -> dict:
    """Two verses of different suras sharing their frame up to the last word: is the last
    word kept or changed? Compared between suras of the same rhyme and of different rhymes
    (rhyme of each sura without the tested verse). Changed = one last word replaced on each
    side after a shared run of ≥ 2 units; kept = the shared run reaches both verse ends."""
    out = {"same": [0, 0], "diff": [0, 0]}
    labels, ys, ex = [], [], []
    for va, vb in cands:
        if va[0] == vb[0]:
            continue
        A, B = vf[va], vf[vb]
        ch = W.chain(W.anchors(A, B))
        if not ch:
            continue
        i, j, n = ch[-1]
        ra, rb = len(A) - (i + n), len(B) - (j + n)
        if ra == 0 and rb == 0:
            changed = False
        elif ra == 1 and rb == 1 and n >= 2:
            changed = True
        else:
            continue
        lab = "same" if dominant(sr[va[0]], vr[va]) == dominant(sr[vb[0]], vr[vb]) else "diff"
        out[lab][0] += changed
        out[lab][1] += 1
        labels.append(lab)
        ys.append(changed)
        if changed and lab == "diff" and len(ex) < 30:
            ex.append((f"{va[0]}:{va[1]}", f"{vb[0]}:{vb[1]}", A[-1], B[-1]))
    res = {"counts": out, "examples": ex}
    if rng is not None and labels:
        from .tradition import permutation_p
        res["g2"], res["p"] = permutation_p(labels, ys, rng, k=2000)
        res["by_sura_pair"] = _by_sura_pair(cands, vf, vr, sr, rng)
    return res


def _by_sura_pair(cands, vf, vr, sr, rng, k: int = 2000) -> dict:
    """The same test with one value per couple of suras (share of changed endings), so that
    a formula repeated between two suras counts once; p by permuting the sura labels."""
    acc = collections.defaultdict(lambda: [0, 0])
    lab = {}
    for va, vb in cands:
        if va[0] == vb[0]:
            continue
        A, B = vf[va], vf[vb]
        ch = W.chain(W.anchors(A, B))
        if not ch:
            continue
        i, j, n = ch[-1]
        ra, rb = len(A) - (i + n), len(B) - (j + n)
        if not ((ra == 0 and rb == 0) or (ra == 1 and rb == 1 and n >= 2)):
            continue
        key = (va[0], vb[0])
        acc[key][0] += ra == 1
        acc[key][1] += 1
        lab[key] = dominant(sr[va[0]]) == dominant(sr[vb[0]])
    keys = list(acc)
    rate = [acc[x][0] / acc[x][1] for x in keys]
    same = [lab[x] for x in keys]

    def gap(sm):
        a = [r for r, s in zip(rate, sm) if not s]
        b = [r for r, s in zip(rate, sm) if s]
        return sum(a) / max(len(a), 1) - sum(b) / max(len(b), 1)

    obs = gap(same)
    perm = list(same)
    ge = 0
    for _ in range(k):
        rng.shuffle(perm)
        ge += gap(perm) >= obs
    return {"pairs": len(keys), "diff_mean": sum(r for r, s in zip(rate, same) if not s) / max(same.count(False), 1),
            "same_mean": sum(r for r, s in zip(rate, same) if s) / max(same.count(True), 1),
            "n_diff": same.count(False), "n_same": same.count(True), "p": (ge + 1) / (k + 1)}


def rhyme_dose(window_rows, units, rng) -> dict:
    """Do the most rhymed suras have the most dominant closing? Each window variation gets the
    mean rhyme share of its two suras (share of the verses of a sura on its most frequent rhyme);
    three equal groups. Permutation of the labels."""
    from .tradition import permutation_p
    sr = sura_rhymes(verse_rhymes(units))
    share = {s_: c.most_common(1)[0][1] / sum(c.values()) for s_, c in sr.items()}
    rows = [r for r in window_rows if r.get("position") in ("clôture", "ouverture", "milieu")]
    x = np.array([(share[int(r["a"].split(":")[0])] + share[int(r["b"].split(":")[0])]) / 2 for r in rows])
    cuts = np.quantile(x, [1 / 3, 2 / 3])
    labels = ["faible" if v <= cuts[0] else "moyenne" if v <= cuts[1] else "forte" for v in x]
    out = []
    for lab in ("faible", "moyenne", "forte"):
        ids = [i for i, l in enumerate(labels) if l == lab]
        c = collections.Counter(rows[i]["position"] for i in ids)
        out.append({"label": lab, "n": len(ids), "close": c["clôture"] / len(ids), "open": c["ouverture"] / len(ids), "mid": c["milieu"] / len(ids),
                    "low": float(x[ids].min()), "high": float(x[ids].max())})
    g, p_ = permutation_p(labels, [r["position"] == "clôture" for r in rows], rng, k=1000)
    return {"groups": out, "g2": g, "p": p_}

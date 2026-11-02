"""Laws of order and exclusions (document: « في أي ترتيب؟ », نظرية القيود : « الإرتباطات التي
لا يمكن أن تكون إلا هكذا »).

Order. In the distinct segment texts where two content roots both stand exactly once,
which comes first? A pair is *rigid* when one order dominates; shuffling the units of a
segment gives each order probability 1/2, so the binomial test is the random control. A
pair's order may only reflect the usual place of each root; it is compared with the place
of the two roots in the segments where they do not meet.

Exclusions. Two roots that never meet in a segment although their frequencies predict that
they should, sura by sura (a root confined to some suras cannot exclude a root of other
suras). Expected meetings: Σ over the segments of a sura of P(x in s)·P(y in s), with the
frequencies of that sura. Tokens shuffled inside each sura give the false-discovery control.
"""

from __future__ import annotations

import collections
import math

import numpy as np


def segment_keys(units) -> list[dict]:
    """Distinct segment texts: ordered content keys (root, or form of a name), with the
    verses of all occurrences."""
    u = units[~units.basmala]
    out: dict[tuple, dict] = {}
    for sid, g in u.groupby("seg_souple", sort=True):
        forms = tuple(g.form)
        v = (int(g.sura.iat[0]), int(g.aya.iat[0]))
        if forms in out:
            out[forms]["verses"].append(v)
            continue
        c = g[g.kind != "harf"]
        keys = [r if isinstance(r, str) else "اسم:" + f for r, f in zip(c.root, c.form)]
        pos = list(c.index)
        first = g.index[0]
        n = len(g)
        rel = [(list(g.index).index(p)) / max(n - 1, 1) for p in pos]
        out[forms] = {"keys": keys, "rel": rel, "verses": [v], "sura": v[0], "text": " ".join(forms)}
    return list(out.values())


def _binom_p(k: int, n: int) -> float:
    lo = min(k, n - k)
    tail = sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2))
               for i in range(lo + 1))
    return min(1.0, 2 * tail)


def _bh(ps: list[float]) -> list[float]:
    n = len(ps)
    order = sorted(range(n), key=ps.__getitem__)
    q = [0.0] * n
    best = 1.0
    for rank, i in zip(range(n, 0, -1), reversed(order)):
        best = min(best, ps[i] * n / rank)
        q[i] = best
    return q


def order_table(segs: list[dict], min_n: int = 5) -> list[dict]:
    """Pairs of roots meeting in ≥ min_n distinct segments, each once."""
    before = collections.Counter()
    where = collections.defaultdict(list)
    for k, s in enumerate(segs):
        cnt = collections.Counter(s["keys"])
        once = [(x, i) for i, x in enumerate(s["keys"]) if cnt[x] == 1]
        for a in range(len(once)):
            for b in range(a + 1, len(once)):
                x, y = once[a][0], once[b][0]
                before[(x, y)] += 1
                where[(x, y)].append(k)
    # usual place of each root: mean relative position, per segment type
    rows, seen = [], set()
    for (x, y), nxy in before.items():
        if (x, y) in seen:
            continue
        seen.update({(x, y), (y, x)})
        nyx = before.get((y, x), 0)
        n = nxy + nyx
        if n < min_n:
            continue
        a, b, ka = (x, y, nxy) if nxy >= nyx else (y, x, nyx)
        rows.append({"first": a, "second": b, "n": n, "k": ka, "share": ka / n, "p": _binom_p(ka, n),
                     "reg": where[(a, b)], "exc": where.get((b, a), [])})
    for r, q in zip(rows, _bh([r["p"] for r in rows])):
        r["q"] = q
    return rows


def place_of_roots(segs: list[dict]) -> dict[str, dict]:
    pos = collections.defaultdict(list)
    for k, s in enumerate(segs):
        for x, r in zip(s["keys"], s["rel"]):
            pos[x].append((k, r))
    return pos


def add_place(rows, segs) -> None:
    """Does the usual place of the two roots, measured in the segments where they do not
    meet, already give the order of the pair?"""
    pos = place_of_roots(segs)
    for r in rows:
        meet = set(r["reg"]) | set(r["exc"])
        pa = [v for k, v in pos[r["first"]] if k not in meet]
        pb = [v for k, v in pos[r["second"]] if k not in meet]
        r["place_first"] = sum(pa) / len(pa) if pa else None
        r["place_second"] = sum(pb) / len(pb) if pb else None
        r["place_agrees"] = None if not pa or not pb else r["place_first"] < r["place_second"]


def transitivity(rows, rng, n_perm: int = 500) -> dict:
    """Cyclic triads among the directed pairs (q < 0.05), against random orientations of
    the same graph; agreement with the best linear order (roots sorted by net wins)."""
    edges = [(r["first"], r["second"]) for r in rows if r["q"] < 0.05]

    def score(ed):
        out = collections.defaultdict(set)
        for a, b in ed:
            out[a].add(b)
        nodes = {x for e in ed for x in e}
        trans = cyc = 0
        und = collections.defaultdict(set)
        for a, b in ed:
            und[a].add(b)
            und[b].add(a)
        for a, b in ed:
            for c in und[a] & und[b]:
                # each triangle is seen three times; count per edge a→b and third node c
                if c in out[b] and a in out[c]:
                    cyc += 1
                else:
                    trans += 1
        wins = collections.Counter()
        for a, b in ed:
            wins[a] += 1
            wins[b] -= 1
        rank = {x: -wins[x] for x in nodes}
        agree = sum(rank[a] < rank[b] for a, b in ed) + 0.5 * sum(rank[a] == rank[b] for a, b in ed)
        return cyc / 3, trans / 3, agree / max(len(ed), 1), wins

    cyc, trans, agree, wins = score(edges)
    n_c, n_a = [], []
    for _ in range(n_perm):
        ed = [(a, b) if rng.random() < 0.5 else (b, a) for a, b in edges]
        c, t, ag, _ = score(ed)
        n_c.append(c / max(c + t, 1))
        n_a.append(ag)
    tot = cyc + trans
    return {"edges": len(edges), "triads": int(tot), "cyclic": int(cyc), "cyclic_share": cyc / max(tot, 1),
            "null_cyclic_share": float(np.mean(n_c)), "p_cyclic": (sum(x <= cyc / max(tot, 1) for x in n_c) + 1) / (n_perm + 1),
            "agree": agree, "null_agree": float(np.mean(n_a)), "p_agree": (sum(x >= agree for x in n_a) + 1) / (n_perm + 1),
            "early": [k for k, _ in wins.most_common(12)], "late": [k for k, _ in wins.most_common()[:-13:-1]]}


def exceptions_and_tradition(rows, segs, cited_verses: set, rng, min_n: int = 8, min_share: float = 0.85, n_perm: int = 2000) -> dict:
    """Are the verses breaking a rigid order more often cited by the tradition than the
    verses keeping it? Permutation of the labels inside each pair."""
    strata = []
    ex = []
    for r in rows:
        if r["n"] < min_n or r["share"] < min_share or not r["exc"]:
            continue
        lab, val = [], []
        for k, is_exc in [(k, False) for k in r["reg"]] + [(k, True) for k in r["exc"]]:
            lab.append(is_exc)
            val.append(any(v in cited_verses for v in segs[k]["verses"]))
        strata.append((lab, val))
        for k in r["exc"]:
            ex.append({"first": r["first"], "second": r["second"], "n": r["n"], "share": r["share"],
                       "text": segs[k]["text"], "verses": segs[k]["verses"][:3],
                       "cited": any(v in cited_verses for v in segs[k]["verses"])})

    def stat(st):
        ke = ne = kr = nr = 0
        for lab, val in st:
            for l, v in zip(lab, val):
                if l:
                    ne += 1
                    ke += v
                else:
                    nr += 1
                    kr += v
        return ke, ne, kr, nr

    ke, ne, kr, nr = stat(strata)
    obs = ke / max(ne, 1) - kr / max(nr, 1)
    ge = 0
    for _ in range(n_perm):
        st = []
        for lab, val in strata:
            l2 = list(lab)
            rng.shuffle(l2)
            st.append((l2, val))
        a, b, c, d = stat(st)
        ge += (a / max(b, 1) - c / max(d, 1)) >= obs - 1e-12
    return {"pairs": len(strata), "exc_cited": ke, "exc_n": ne, "reg_cited": kr, "reg_n": nr,
            "p": (ge + 1) / (n_perm + 1), "examples": ex}


def beyond_place(rows, segs, rng, draws: int = 400) -> None:
    """Order predicted by place alone: draw a relative position for each root among its
    positions in the segments where the two do not meet. Adds `pred` (predicted share of
    `first` before `second`), `p_place` and `q_place` (binomial test of the observed count
    against this prediction). A pair with q_place < 0.05 has an order of its own."""
    pos = place_of_roots(segs)
    ps = []
    for r in rows:
        meet = set(r["reg"]) | set(r["exc"])
        pa = np.array([v for k, v in pos[r["first"]] if k not in meet])
        pb = np.array([v for k, v in pos[r["second"]] if k not in meet])
        if len(pa) < 5 or len(pb) < 5:
            r["pred"] = None
            ps.append(1.0)
            continue
        a = rng.choice(pa, draws)
        b = rng.choice(pb, draws)
        pred = float((a < b).mean() + 0.5 * (a == b).mean())
        pred = min(max(pred, 1 / draws), 1 - 1 / draws)
        r["pred"] = pred
        n, k = r["n"], r["k"]
        # two-sided: sum of the probabilities not larger than that of k
        lp = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(pred) + (n - i) * math.log(1 - pred)
              for i in range(n + 1)]
        ps.append(min(1.0, sum(math.exp(x) for x in lp if x <= lp[k] + 1e-9)))
    for r, p, q in zip(rows, ps, _bh(ps)):
        r["p_place"], r["q_place"] = p, q


def exceptions_compared(rows, segs, cited_pairs: set, rng, min_n: int = 8, min_share: float = 0.85, n_perm: int = 2000) -> dict:
    """Does the tradition set a verse that breaks a rigid order against a verse that keeps
    it, more than it sets two regular verses against each other? Verse pairs inside each
    rigid pair of roots; permutation of the exception label among the segments of the pair."""
    def key(a, b):
        a, b = sorted((a, b))
        return (f"{a[0]}:{a[1]}", f"{b[0]}:{b[1]}")

    strata = []
    for r in rows:
        if r["n"] < min_n or r["share"] < min_share or not r["exc"]:
            continue
        ks = r["reg"] + r["exc"]
        vs = [segs[k]["verses"] for k in ks]
        strata.append((len(r["reg"]), vs))

    def stat(lab_vs):
        hit_x = n_x = hit_r = n_r = 0
        for reg, exc in lab_vs:
            for x in exc:
                for y in reg:
                    for a in x[:3]:
                        for b in y[:3]:
                            if a != b:
                                n_x += 1
                                hit_x += key(a, b) in cited_pairs
            for i in range(len(reg)):
                for j in range(i + 1, len(reg)):
                    for a in reg[i][:3]:
                        for b in reg[j][:3]:
                            if a != b:
                                n_r += 1
                                hit_r += key(a, b) in cited_pairs
        return hit_x, n_x, hit_r, n_r

    obs_groups = [(vs[:nr], vs[nr:]) for nr, vs in strata if len(vs) <= 60]
    hx, nx, hr, nr = stat(obs_groups)
    obs = hx / max(nx, 1) - hr / max(nr, 1)
    ge = 0
    perms = 300
    for _ in range(perms):
        g = []
        for reg, exc in obs_groups:
            allv = reg + exc
            order = rng.permutation(len(allv))
            allv = [allv[i] for i in order]
            g.append((allv[:len(reg)], allv[len(reg):]))
        a, b, c, d = stat(g)
        ge += (a / max(b, 1) - c / max(d, 1)) >= obs - 1e-12
    return {"exc_hits": hx, "exc_n": nx, "reg_hits": hr, "reg_n": nr, "p": (ge + 1) / (perms + 1), "groups": len(obs_groups)}


# --- order in coordination: « X و Y » -------------------------------------------------

def coordinated(units, cited_pairs: set, min_n: int = 4) -> dict:
    """Two content units joined by the conjunction و inside a segment: « X و Y ». Grammar
    allows both orders, so a dominant order does not come from grammar. Counted on distinct
    segment texts, by couple of keys (root, or form of a name)."""
    u = units[~units.basmala]
    seen = set()
    cnt = collections.Counter()
    where = collections.defaultdict(list)
    for sid, g in u.groupby("seg_souple", sort=True):
        forms = tuple(g.form)
        if forms in seen:
            continue
        seen.add(forms)
        rows = list(g.itertuples(index=False))
        for i in range(1, len(rows) - 1):
            if rows[i].form != "و" or rows[i - 1].kind == "harf" or rows[i + 1].kind == "harf":
                continue
            x = rows[i - 1].root if isinstance(rows[i - 1].root, str) else "اسم:" + rows[i - 1].form
            y = rows[i + 1].root if isinstance(rows[i + 1].root, str) else "اسم:" + rows[i + 1].form
            if x == y:
                continue
            cnt[(x, y)] += 1
            where[(x, y)].append((rows[i - 1].form, rows[i + 1].form, int(rows[i].sura), int(rows[i].aya)))
    out, done = [], set()
    for (x, y), n1 in cnt.items():
        if (x, y) in done:
            continue
        done.update({(x, y), (y, x)})
        n2 = cnt.get((y, x), 0)
        n = n1 + n2
        if n < min_n:
            continue
        a, b, k = (x, y, n1) if n1 >= n2 else (y, x, n2)
        out.append({"first": a, "second": b, "n": n, "k": k, "share": k / n, "p": _binom_p(k, n),
                    "exc": where.get((b, a), []), "reg": where[(a, b)]})
    for r, q in zip(out, _bh([r["p"] for r in out])):
        r["q"] = q
    out.sort(key=lambda r: -r["n"])
    # expected share of strictly fixed orders if each order had probability 1/2
    fixed = sum(r["k"] == r["n"] for r in out)
    exp_fixed = sum(2 * 0.5 ** r["n"] for r in out)
    # distribution of the majority share, observed and if each order had probability 1/2
    edges = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0001]
    h_obs, h_null = [0.0] * 5, [0.0] * 5
    for r in out:
        n = r["n"]
        for b in range(5):
            if edges[b] <= r["share"] < edges[b + 1]:
                h_obs[b] += 1
        for k in range(n + 1):
            sh = max(k, n - k) / n
            pr = math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) - n * math.log(2))
            for b in range(5):
                if edges[b] <= sh < edges[b + 1]:
                    h_null[b] += pr
    return {"pairs": out, "n": len(out), "tokens": sum(r["n"] for r in out), "fixed": fixed, "expected_fixed": exp_fixed,
            "hist": [(f"{int(edges[b] * 100)}–{int(min(edges[b + 1], 1) * 100)} %", h_obs[b] / max(len(out), 1), h_null[b] / max(len(out), 1)) for b in range(5)],
            "sig": sum(r["q"] < 0.05 for r in out), "mean_share": sum(r["share"] for r in out) / max(len(out), 1),
            "mean_share_null": sum(_expected_major(r["n"]) for r in out) / max(len(out), 1)}


def what_decides(coord: dict, units) -> dict:
    """On the coordinated pairs with a clear order (share ≥ 0.75): does the first element
    tend to be the more frequent one, the shorter one (letters of the written form)?
    Sign tests: under chance, each is 1/2."""
    from . import text as T
    u = units[~units.basmala]
    keys = np.where(u.root.notna(), u.root.astype(str), "اسم:" + u.form)
    freq = collections.Counter(keys[u.kind != "harf"])

    def letters(f):
        return len([c for c in T.skeleton(f) if "ء" <= c <= "ي"])

    fm = sh = n_f = n_s = 0
    for r in coord["pairs"]:
        if r["share"] < 0.75:
            continue
        a, b = freq[r["first"]], freq[r["second"]]
        if a != b:
            n_f += 1
            fm += a > b
        la = np.mean([letters(x) for x, _, _, _ in r["reg"]])
        lb = np.mean([letters(y) for _, y, _, _ in r["reg"]])
        if la != lb:
            n_s += 1
            sh += la < lb
    return {"more_frequent_first": fm, "n_freq": n_f, "p_freq": _binom_p(fm, n_f),
            "shorter_first": sh, "n_len": n_s, "p_len": _binom_p(sh, n_s)}


def exceptions_and_rhyme(coord: dict, units, min_share: float = 0.75) -> dict:
    """An order that breaks a clear coordinated order: does it close the verse more often
    than the regular order, and does its last word then match the rhyme of the sura while
    the regular order would not? (rhyme of the sura without the tested verse)"""
    from . import recits as RC
    u = units[~units.basmala]
    vr = RC.verse_rhymes(u.assign(basmala=False))
    sr = RC.sura_rhymes(vr)
    last = {v: list(g.form)[-1] for v, g in u.groupby(["sura", "aya"], sort=False)}
    nx = fx = nr = fr = 0
    served, listed = 0, []
    for r in coord["pairs"]:
        if r["share"] < min_share:
            continue
        for x, y, s, a in r["reg"]:
            nr += 1
            fr += last[(s, a)] == y
        for x, y, s, a in r["exc"]:
            nx += 1
            final = last[(s, a)] == y
            fx += final
            dom = RC.dominant(sr[s], vr[(s, a)])
            fits = final and RC.rhyme(y) == dom
            would = RC.rhyme(x) == dom
            serves = bool(fits and not would)
            served += serves
            listed.append({"first": r["first"], "second": r["second"], "x": x, "y": y, "ref": f"{s}:{a}", "final": final,
                           "serves": serves, "share": r["share"], "n": r["n"]})
    return {"exc": nx, "exc_final": fx, "reg": nr, "reg_final": fr, "served": served, "list": listed}


def _expected_major(n: int) -> float:
    """Expected share of the majority order when both orders have probability 1/2."""
    tot = 0.0
    for k in range(n + 1):
        tot += math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) - n * math.log(2)) * max(k, n - k) / n
    return tot


# --- exclusions ----------------------------------------------------------------------

def _expected(segs: list[dict], roots: list[str]):
    """Expected number of meetings (roots × roots), stratified by sura."""
    idx = {r: i for i, r in enumerate(roots)}
    E = np.zeros((len(roots), len(roots)))
    by_sura = collections.defaultdict(list)
    for s in segs:
        if s["keys"]:
            by_sura[s["sura"]].append(s["keys"])
    for ss in by_sura.values():
        cnt = collections.Counter(k for s in ss for k in s)
        tot = sum(cnt.values())
        present = [r for r in cnt if r in idx]
        if len(present) < 2:
            return_idx = None
            continue
        lens = np.array([len(s) for s in ss], dtype=float)
        f = np.array([cnt[r] / tot for r in present])
        P = 1 - np.power(1 - f[:, None], lens[None, :])    # roots × segments
        M = P @ P.T
        ii = np.array([idx[r] for r in present])
        E[np.ix_(ii, ii)] += M
    np.fill_diagonal(E, 0)
    return E


def _observed(segs, roots):
    idx = {r: i for i, r in enumerate(roots)}
    O = np.zeros((len(roots), len(roots)), dtype=int)
    for s in segs:
        ks = sorted({idx[k] for k in s["keys"] if k in idx})
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                O[ks[a], ks[b]] += 1
                O[ks[b], ks[a]] += 1
    return O


def exclusions(segs: list[dict], rng, min_occ: int = 30, min_expected: float = 5.0, alpha: float = 0.05) -> dict:
    occ = collections.Counter(k for s in segs for k in set(s["keys"]))
    roots = sorted(r for r, n in occ.items() if n >= min_occ)

    def scan(ss):
        E, O = _expected(ss, roots), _observed(ss, roots)
        iu = np.triu_indices(len(roots), 1)
        e, o = E[iu], O[iu]
        keep = e >= 1.0
        # Poisson lower tail
        ps = []
        for ei, oi in zip(e[keep], o[keep]):
            s_ = sum(math.exp(-ei + j * math.log(ei) - math.lgamma(j + 1)) for j in range(int(oi) + 1))
            ps.append(min(1.0, s_))
        q = _bh(ps) if ps else []
        a, b = iu[0][keep], iu[1][keep]
        return [(roots[x], roots[y], float(ei), int(oi), qi) for x, y, ei, oi, qi in zip(a, b, e[keep], o[keep], q)]

    res = scan(segs)
    excl = sorted([r for r in res if r[4] < alpha and r[3] == 0 and r[2] >= min_expected], key=lambda r: -r[2])
    under = [r for r in res if r[4] < alpha]
    # control: tokens shuffled inside each sura
    by = collections.defaultdict(list)
    for s in segs:
        by[s["sura"]].append(s)
    shuffled = []
    for ss in by.values():
        toks = [k for s in ss for k in s["keys"]]
        rng.shuffle(toks)
        i = 0
        for s in ss:
            n = len(s["keys"])
            shuffled.append({"keys": toks[i:i + n], "sura": s["sura"]})
            i += n
    rs = scan(shuffled)
    false_excl = [r for r in rs if r[4] < alpha and r[3] == 0 and r[2] >= min_expected]
    false_under = [r for r in rs if r[4] < alpha]
    return {"roots": len(roots), "tested": len(res), "under": len(under), "exclusions": excl,
            "false_exclusions": len(false_excl), "false_under": len(false_under), "occ": {r: occ[r] for r in roots}}


def analyse(units, cited_pairs: set, rng) -> dict:
    segs = segment_keys(units)
    rows = order_table(segs)
    add_place(rows, segs)
    beyond_place(rows, segs, rng)
    cited_verses = {tuple(int(x) for x in v.split(":")) for p in cited_pairs for v in p}
    coord = coordinated(units, cited_pairs)
    tr = transitivity(rows, rng)
    ex = exceptions_and_tradition(rows, segs, cited_verses, rng)
    ex.pop("examples", None)
    cmp_ = exceptions_compared(rows, segs, cited_pairs, rng)
    own = sorted((r for r in rows if r["q_place"] < 0.05 and r.get("pred") is not None), key=lambda r: -r["n"])
    slim = lambda r: {k: r[k] for k in ("first", "second", "n", "k", "share", "q", "pred", "q_place")}  # noqa: E731
    xc = exclusions(segs, rng)
    xc["in_verses"] = exclusions_in_verses(units, [(a, b) for a, b, *_ in xc["exclusions"]])
    return {"segments": len(segs), "pairs": len(rows), "sig": sum(r["q"] < 0.05 for r in rows),
            "own_order": len(own), "against_place": sum(r["pred"] < 0.5 for r in own), "own_top": [slim(r) for r in own[:30]],
            "transitivity": tr, "exc_cited": ex, "exc_compared": cmp_,
            "coordinated": coord, "what_decides": what_decides(coord, units), "exc_rhyme": exceptions_and_rhyme(coord, units),
            "exclusions": xc}


def exclusions_in_verses(units, pairs: list[tuple]) -> list[dict]:
    """The excluded couples never meet inside a segment. Do they meet in the verse, across a pause?
    Expected from the verses holding each root, sura by sura."""
    u = units[~units.basmala]
    verse = collections.defaultdict(list)
    for _, g in u.groupby("seg_souple", sort=True):
        verse[(int(g.sura.iat[0]), int(g.aya.iat[0]))].append(set(g.root.dropna()))
    out = []
    for a, b in pairs:
        same, adj, refs, exp = 0, 0, [], 0.0
        by = collections.defaultdict(lambda: [0, 0, 0])
        for v, ss in verse.items():
            ia = [i for i, x in enumerate(ss) if a in x]
            ib = [i for i, x in enumerate(ss) if b in x]
            c = by[v[0]]
            c[0] += 1
            c[1] += bool(ia)
            c[2] += bool(ib)
            if ia and ib:
                same += 1
                adj += min(abs(x - y) for x in ia for y in ib) == 1
                refs.append(f"{v[0]}:{v[1]}")
        for n, na, nb in by.values():
            exp += na * nb / n
        out.append({"a": a, "b": b, "same_verse": same, "expected": exp, "adjacent": adj, "refs": refs[:5]})
    return out


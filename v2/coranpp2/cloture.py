"""What decides the last word of a verse? (the machine of the document: « ستختار … »).

The closing is the place where the text transforms itself (report, sections 5, 13, 14). Three
candidates for what decides it, measured in bits:

  rhyme   the rhyme of the sura (without the tested verse);
  frame   the unit just before the closing;
  body    the content roots of the rest of the verse (a long-distance correlation: the document
          compares the idea to predicting a word « ليس فقط الكلمة بعد مباشرة بل ما يرتبط بها
          في المقطع »).

Naive Bayes on distinct verses closing on a word seen ≥ `min_closing` times. Learning on some
suras, testing on the others (groups of suras): what is learned travels from sura to sura. The
weights of the sources are chosen on the training suras. The score is the mean of
log2 P(true closing), compared with the frequencies alone.

Control for the body: inside each test sura the bodies are exchanged between verses; a real
long-distance correlation disappears, what the sura already gives stays.

Echo: the root of the closing also stands in the body of the verse. Control: closings are
exchanged between verses of the same sura.
"""

from __future__ import annotations

import collections
import math

import numpy as np


def verses(units) -> list[dict]:
    from . import recits as RC
    u = units[~units.basmala]
    vr = RC.verse_rhymes(units)
    seen = set()
    out = []
    for (s, a), g in u.groupby(["sura", "aya"], sort=False):
        forms = list(g.form)
        if len(forms) < 3 or tuple(forms) in seen:
            continue
        seen.add(tuple(forms))
        rows = list(g.itertuples(index=False))
        body = {(r.root if isinstance(r.root, str) else "اسم:" + r.form) for r in rows[:-2] if r.kind != "harf"}
        last = rows[-1]
        out.append({"v": (s, a), "sura": s, "close": last.form, "close_root": last.root if isinstance(last.root, str) else None,
                    "prev": rows[-2].form, "body": body, "rhyme": vr[(s, a)], "forms": forms})
    return out


def _dominant(sr, s, own):
    from . import recits as RC
    return RC.dominant(sr[s], own)


class Model:
    """Three sources of evidence for each closing class, as log tables computed once. The
    rhyme is one question that travels between suras: does the class follow the rhyme of the
    sura? The weights of the sources are chosen on other suras (`evaluate`)."""

    def __init__(self, rows, classes, sr, class_rhyme, alpha: float = 0.5):
        from . import recits as RC
        self.classes = classes
        self.sr = sr
        self.class_rhyme = np.array(class_rhyme)
        C_ = {c: i for i, c in enumerate(classes)}
        n = np.zeros(len(classes))
        pv, bd = collections.Counter(), collections.Counter()
        for r in rows:
            c = C_[r["cls"]]
            n[c] += 1
            pv[(r["prev"], c)] += 1
            for k in r["body"]:
                bd[(k, c)] += 1
        tot = n.sum()
        self.log_prior = np.log((n + alpha) / (tot + alpha * len(classes)))
        self.pv_i = {k: i for i, k in enumerate(sorted({x for x, _ in pv}))}
        self.bd_i = {k: i for i, k in enumerate(sorted({x for x, _ in bd}))}

        def table(cnt, index):
            M = np.zeros((len(index), len(classes)))
            for (x, c), v in cnt.items():
                M[index[x], c] = v
            return M

        P_, B = table(pv, self.pv_i), table(bd, self.bd_i)
        self.log_pv = np.log((P_ + alpha) / (n + alpha * (len(self.pv_i) + 1)))
        self.log_pv_unk = np.log(alpha / (n + alpha * (len(self.pv_i) + 1)))
        # presence only: lift of the body word for the class
        self.llr = np.log((B + alpha) / (n + 2 * alpha)) - np.log((B.sum(axis=1, keepdims=True) + alpha) / (tot + 2 * alpha))

    def parts(self, r, body=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        d = _dominant(self.sr, r["sura"], r["rhyme"])
        rhyme = (self.class_rhyme == d).astype(float)
        i = self.pv_i.get(r["prev"])
        frame = self.log_pv[i] if i is not None else self.log_pv_unk
        ix = [self.bd_i[k] for k in (r["body"] if body is None else body) if k in self.bd_i]
        bod = self.llr[ix].sum(axis=0) if ix else np.zeros(len(self.classes))
        return rhyme, frame, bod


WEIGHTS = {"rhyme": (0.0, 0.5, 1.0, 2.0, 3.0, 4.0), "frame": (0.0, 0.25, 0.5, 0.75, 1.0), "body": (0.0, 0.03, 0.06, 0.1, 0.15, 0.2, 0.3)}


def _score(prior, parts, w) -> np.ndarray:
    """log2 P(class) for each class of each verse (verses × classes)."""
    x = prior + w[0] * parts[0] + w[1] * parts[1] + w[2] * parts[2]
    x = x - x.max(axis=1, keepdims=True)
    return (x - np.log(np.exp(x).sum(axis=1, keepdims=True))) / math.log(2)


def _arrays(m, rows, bodies=None):
    R, F_, B = [], [], []
    for i, r in enumerate(rows):
        a, b, c = m.parts(r, None if bodies is None else bodies[i])
        R.append(a)
        F_.append(b)
        B.append(c)
    return np.array(R), np.array(F_), np.array(B)


def _best_weights(prior, parts, y, feats) -> tuple[float, float, float]:
    """Grid search one source at a time (two passes)."""
    w = [0.0, 0.0, 0.0]
    names = ["rhyme", "frame", "body"]
    ix = np.arange(len(y))
    for _ in range(2):
        for j, nm in enumerate(names):
            if nm not in feats:
                continue
            best, bv = -1e18, w[j]
            for v in WEIGHTS[nm]:
                t = list(w)
                t[j] = v
                sc = _score(prior, parts, t)[ix, y].mean()
                if sc > best:
                    best, bv = sc, v
            w[j] = bv
    return tuple(w)


def _folds(suras, k, rng):
    order = list(suras)
    rng.shuffle(order)
    return [set(order[i::k]) for i in range(k)]


def evaluate(rows, sr, classes, class_rhyme, feats_list, rng, k: int = 6, shuffles: int = 40) -> dict:
    idx = {c: i for i, c in enumerate(classes)}
    suras = sorted({r["sura"] for r in rows})
    folds = _folds(suras, k, rng)
    per = {tuple(sorted(f)): {} for f in feats_list}
    top1 = {tuple(sorted(f)): [] for f in feats_list}
    full = tuple(sorted({"rhyme", "frame", "body"}))
    null_runs = np.zeros(shuffles)
    n_test = 0
    weights = collections.defaultdict(list)
    for test in folds:
        tr = [r for r in rows if r["sura"] not in test]
        te = [r for r in rows if r["sura"] in test]
        # weights chosen on the training suras only (half of them predicts the other half)
        tr_s = sorted({r["sura"] for r in tr})
        rng.shuffle(tr_s)
        h = set(tr_s[: len(tr_s) // 2])
        ma = Model([r for r in tr if r["sura"] not in h], classes, sr, class_rhyme)
        val = [r for r in tr if r["sura"] in h]
        pv = _arrays(ma, val)
        yv = np.array([idx[r["cls"]] for r in val])
        m = Model(tr, classes, sr, class_rhyme)
        pt = _arrays(m, te)
        yt = np.array([idx[r["cls"]] for r in te])
        for f in feats_list:
            key = tuple(sorted(f))
            w = _best_weights(ma.log_prior, pv, yv, set(f))
            weights[key].append(w)
            sc = _score(m.log_prior, pt, w)
            for r, v in zip(te, sc[np.arange(len(yt)), yt]):
                per[key].setdefault(r["sura"], []).append(float(v))
            top1[key].extend((sc.argmax(axis=1) == yt).tolist())
        # control: the bodies are exchanged inside each sura; rhyme and frame stay true
        w = weights[full][-1]
        by = collections.defaultdict(list)
        for i, r in enumerate(te):
            by[r["sura"]].append(i)
        for sh in range(shuffles):
            bodies = [None] * len(te)
            for ids in by.values():
                perm = rng.permutation(len(ids))
                for a_, b_ in zip(ids, perm):
                    bodies[a_] = te[ids[int(b_)]]["body"]
            B = np.array([np.zeros(len(classes)) if not bo else
                          (lambda ix: m.llr[ix].sum(axis=0) if ix else np.zeros(len(classes)))([m.bd_i[k_] for k_ in bo if k_ in m.bd_i])
                          for bo in bodies])
            sc = _score(m.log_prior, (pt[0], pt[1], B), w)
            null_runs[sh] += float(sc[np.arange(len(yt)), yt].sum())
        n_test += len(te)
    null_runs /= n_test

    def mean(key):
        return float(np.mean([v for x in per[key].values() for v in x]))

    bits = {key: mean(key) for key in per}
    base = bits[()]
    # gain of each model over the frequencies alone, with a bootstrap on the suras
    out_ci = {}
    for key in per:
        boot = []
        for _ in range(500):
            ss = rng.choice(suras, len(suras))
            a, b = [], []
            for s_ in ss:
                if s_ in per[key]:
                    a += per[key][s_]
                    b += per[()][s_]
            boot.append(np.mean(a) - np.mean(b))
        out_ci[key] = (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))
    obs_full = bits[full]
    return {"bits": bits, "top1": {k_: float(np.mean(v)) for k_, v in top1.items()}, "ci": out_ci,
            "null_body": float(null_runs.mean()), "null_body_max": float(null_runs.max()),
            "p_body": float((np.sum(null_runs >= obs_full) + 1) / (shuffles + 1)),
            "weights": {k_: np.mean(v, axis=0).round(2).tolist() for k_, v in weights.items()}, "base": base}


def echo(rows, rng, n_perm: int = 500) -> dict:
    """Root of the closing also in the body of the verse: against closings exchanged inside
    each sura."""
    rs = [r for r in rows if r["close_root"]]
    obs = sum(r["close_root"] in r["body"] for r in rs) / len(rs)
    by = collections.defaultdict(list)
    for r in rs:
        by[r["sura"]].append(r)
    null = []
    for _ in range(n_perm):
        hit = 0
        for g in by.values():
            cl = [r["close_root"] for r in g]
            rng.shuffle(cl)
            hit += sum(c in r["body"] for c, r in zip(cl, g))
        null.append(hit / len(rs))
    return {"n": len(rs), "obs": obs, "null": float(np.mean(null)), "p": (sum(x >= obs for x in null) + 1) / (n_perm + 1)}


def signatures(rows, classes, sr, min_n: int = 15, top: int = 8) -> list[dict]:
    """Body roots that distinguish a closing inside the suras where it occurs: observed
    verses against those expected from the sura alone (Poisson, Benjamini-Hochberg)."""
    from .ordre import _bh
    by_sura = collections.defaultdict(list)
    for r in rows:
        by_sura[r["sura"]].append(r)
    tests = []
    for c in classes:
        cl = [r for r in rows if r["cls"] == c]
        if len(cl) < min_n:
            continue
        obs = collections.Counter(k for r in cl for k in r["body"])
        ns = collections.Counter(r["sura"] for r in cl)
        expected = collections.Counter()
        for s, m in ns.items():
            vs = by_sura[s]
            cnt = collections.Counter(k for r in vs for k in r["body"])
            for k, v in cnt.items():
                expected[k] += m * v / len(vs)
        for k, o in obs.items():
            e = expected[k]
            if o < 3 or o <= e:
                continue
            p = 1 - sum(math.exp(-e + j * math.log(e) - math.lgamma(j + 1)) for j in range(o)) if e > 0 else 0.0
            tests.append((c, k, o, e, max(p, 1e-300), len(cl)))
    qs = _bh([t[4] for t in tests])
    out = collections.defaultdict(list)
    for t, q in zip(tests, qs):
        if q < 0.05:
            out[t[0]].append({"root": t[1], "obs": t[2], "expected": round(t[3], 1), "q": q})
    res = []
    for c, l in out.items():
        l.sort(key=lambda x: x["obs"] / max(x["expected"], .1), reverse=True)
        res.append({"closing": c, "n": sum(1 for r in rows if r["cls"] == c), "roots": l[:top], "n_sig": len(l)})
    res.sort(key=lambda r: -r["n"])
    return res


def analyse(units, rng, min_closing: int = 8) -> dict:
    from . import recits as RC
    rows = verses(units)
    vr = RC.verse_rhymes(units)
    sr = RC.sura_rhymes(vr)
    cnt = collections.Counter(r["close"] for r in rows)
    classes = sorted(c for c, n in cnt.items() if n >= min_closing)
    for r in rows:
        r["cls"] = r["close"] if cnt[r["close"]] >= min_closing else "·"
    kept = [r for r in rows if r["cls"] != "·"]
    class_rhyme = [RC.rhyme(c) for c in classes]
    feats = [set(), {"rhyme"}, {"frame"}, {"body"}, {"rhyme", "frame"}, {"rhyme", "body"}, {"frame", "body"}, {"rhyme", "frame", "body"}]
    ev = evaluate(kept, sr, classes, class_rhyme, feats, rng)
    return {"verses": len(rows), "classes": len(classes), "in_classes": len(kept),
            "eval": ev, "echo": echo(rows, rng), "signatures": signatures(kept, classes, sr)}


# --- what remains of the closing, inside the Quran only --------------------------------

LAMBDAS = (0.25, 0.5, 1.0, 2.0, 5.0)


def _chain_scores(rows, levels, classes, alpha: float = 0.5) -> dict:
    """Leave-one-verse-out probability of the true closing, level by level. Each level backs off
    on the previous one: P(w | ctx) = (c(ctx, w) + λ P_previous(w)) / (c(ctx) + λ), the tested
    verse being taken out of the counts; λ is the best of LAMBDAS for each level."""
    n = collections.Counter(r["cls"] for r in rows)
    N, V = len(rows), len(classes)
    p = np.array([(n[r["cls"]] - 1 + alpha) / (N - 1 + alpha * V) for r in rows])
    out = {"fréquences": p.copy()}
    for name, ctx in levels:
        keys = [ctx(r) for r in rows]
        c = collections.Counter(keys)
        cw = collections.Counter(zip(keys, (r["cls"] for r in rows)))
        cnt = np.array([c[k] - 1 for k in keys], dtype=float)
        same = np.array([cw[(k, r["cls"])] - 1 for k, r in zip(keys, rows)], dtype=float)
        best, bp = -1e18, p
        for lam in LAMBDAS:
            q = (same + lam * p) / (cnt + lam)
            sc = np.log2(q).mean()
            if sc > best:
                best, bp = sc, q
        p = bp
        out[name] = p.copy()
    return out


def decompose(units, rng, min_closing: int = 8, shuffles: int = 20) -> dict:
    """How far can the closing be told from the Quran itself? Sura, then the 1, 2, 3 units before
    it. Control: closings exchanged inside each sura, which leaves the sura level and removes the
    link with the units before."""
    rows = verses(units)
    cnt = collections.Counter(r["close"] for r in rows)
    rows = [dict(r, cls=r["close"]) for r in rows if cnt[r["close"]] >= min_closing]
    classes = sorted({r["cls"] for r in rows})
    levels = [("sourate", lambda r: r["sura"]), ("1 unité avant", lambda r: tuple(r["forms"][-2:-1])),
              ("2 unités avant", lambda r: tuple(r["forms"][-3:-1])), ("3 unités avant", lambda r: tuple(r["forms"][-4:-1]))]
    sc = _chain_scores(rows, levels, classes)
    bits = {k: float(np.log2(v).mean()) for k, v in sc.items()}
    last = sc["3 unités avant"]
    by = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by[r["sura"]].append(i)
    null = collections.defaultdict(list)
    for _ in range(shuffles):
        sh = [dict(r) for r in rows]
        for ids in by.values():
            perm = rng.permutation(len(ids))
            for a, b in zip(ids, perm):
                sh[a]["cls"] = rows[ids[int(b)]]["cls"]
        z = _chain_scores(sh, levels, classes)
        for k, v in z.items():
            null[k].append(float(np.log2(v).mean()))
    return {"verses": len(rows), "classes": len(classes), "bits": bits,
            "null": {k: float(np.mean(v)) for k, v in null.items()},
            "determined": float((last >= 0.5).mean()), "open": float((last < 0.02).mean()),
            "median_p": float(np.median(last))}


def _entropy(c: collections.Counter) -> float:
    t = sum(c.values())
    return -sum(v / t * math.log2(v / t) for v in c.values())


def thin_parallels(rows, rng, run: int = 5) -> list[dict]:
    """One verse per cluster of parallel verses (linked by a shared run of `run` forms, chains
    included): what is left cannot repeat a formula of that length."""
    idx = collections.defaultdict(list)
    for i, r in enumerate(rows):
        f = r["forms"]
        for j in range(len(f) - run + 1):
            idx[tuple(f[j:j + run])].append(i)
    par = list(range(len(rows)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for vs in idx.values():
        for b in vs[1:]:
            par[find(vs[0])] = find(b)
    groups = collections.defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(i)
    return [rows[g[int(rng.integers(len(g)))]] for g in groups.values()]


def root_laws(units, rng, min_verses: int = 15, draws: int = 500, rows: list | None = None) -> dict:
    """The closing law of each root (قواعد انتظام الجذر): do the verses holding a root in their body
    close on fewer different words than verses drawn at random in the same suras? All distinct
    verses of the sura count (closings with their own forms). p by these draws, corrected."""
    from .ordre import _bh
    rows = verses(units) if rows is None else rows
    by_sura = collections.defaultdict(list)
    for r in rows:
        by_sura[r["sura"]].append(r["close"])
    roots = collections.defaultdict(list)
    for r in rows:
        for k in sorted(r["body"]):      # sorted: the order of the draws must not depend on the session
            roots[k].append(r)
    out = []
    for k, vs in roots.items():
        if len(vs) < min_verses or k.startswith("اسم:"):
            continue
        obs = _entropy(collections.Counter(r["close"] for r in vs))
        ns = collections.Counter(r["sura"] for r in vs)
        null = np.zeros(draws)
        for d in range(draws):
            c = collections.Counter()
            for s_, m in ns.items():
                pool = by_sura[s_]
                for i in rng.integers(len(pool), size=m):
                    c[pool[int(i)]] += 1
            null[d] = _entropy(c)
        top = collections.Counter(r["close"] for r in vs).most_common(3)
        out.append({"root": k, "verses": len(vs), "entropy": obs, "null": float(null.mean()),
                    "gain": float(null.mean() - obs), "p": float((np.sum(null <= obs) + 1) / (draws + 1)),
                    "p_high": float((np.sum(null >= obs) + 1) / (draws + 1)),
                    "top": [(w, n) for w, n in top], "top_share": top[0][1] / len(vs)})
    for r, q, qh in zip(out, _bh([r["p"] for r in out]), _bh([r["p_high"] for r in out])):
        r["q"], r["q_high"] = q, qh
    out.sort(key=lambda r: -r["gain"])
    return {"roots": len(out), "tighter": sum(r["q"] < 0.05 for r in out), "looser": sum(r["q_high"] < 0.05 for r in out),
            "median_gain": float(np.median([r["gain"] for r in out])), "table": out}


def laws_without_formulas(units, rng, runs=(6, 5, 4), draws: int = 300) -> list[dict]:
    """The root laws again, with one verse per cluster of parallels, for shorter and shorter
    shared runs: what remains of them when formulas cannot repeat?"""
    rows = verses(units)
    out = []
    for run in runs:
        sub = thin_parallels(rows, rng, run=run)
        r = root_laws(units, rng, draws=draws, rows=sub)
        out.append({"run": run, "verses": len(sub), "roots": r["roots"], "tighter": r["tighter"], "looser": r["looser"], "median_gain": r["median_gain"],
                    "top": [{"root": x["root"], "verses": x["verses"], "gain": x["gain"], "q": x["q"], "top": x["top"]} for x in r["table"] if x["q"] < 0.05][:10]})
    return out


def sura_map(units, rng, min_closing: int = 8, min_verses: int = 20, n_perm: int = 2000) -> dict:
    """Where is the closing a recurrent word? For each sura: share of distinct verses closing on a
    word seen at least `min_closing` times, and mean length of its verses."""
    rows = verses(units)
    cnt = collections.Counter(r["close"] for r in rows)
    by = collections.defaultdict(list)
    for r in rows:
        by[r["sura"]].append(r)
    tab = [{"sura": s_, "verses": len(v), "recurrent": sum(cnt[r["close"]] >= min_closing for r in v) / len(v),
            "length": float(np.mean([len(r["forms"]) for r in v]))} for s_, v in by.items()]
    big = [t for t in tab if t["verses"] >= min_verses]

    def rank(x):
        o = np.argsort(x)
        r_ = np.empty(len(x))
        r_[o] = np.arange(len(x))
        return r_

    a, b = rank(np.array([t["recurrent"] for t in big])), rank(np.array([t["length"] for t in big]))
    rho = float(np.corrcoef(a, b)[0, 1])
    null = [float(np.corrcoef(rng.permutation(a), b)[0, 1]) for _ in range(n_perm)]
    return {"suras": big, "rho": rho, "p": (sum(abs(x) >= abs(rho) for x in null) + 1) / (n_perm + 1)}


def _wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    q = k / n
    d = 1 + z * z / n
    c = (q + z * z / (2 * n)) / d
    h = z * math.sqrt(q * (1 - q) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def open_closings(units, rng, min_closing: int = 8, n_perm: int = 1000) -> dict:
    """The verses whose closing stays hard to tell (P < 0.02 from all the other verses) against
    those where it is told (P ≥ 0.5). What do they have in common, and do they gather in the text?
    Differences tested by permuting the two labels; gathering by shuffling inside each sura."""
    from . import recits as RC
    from .ordre import _bh
    rows = verses(units)
    cnt = collections.Counter(r["close"] for r in rows)
    vr = RC.verse_rhymes(units)
    sr = RC.sura_rhymes(vr)
    prev_n = collections.Counter(r["forms"][-2] for r in rows)
    kept = [dict(r, cls=r["close"]) for r in rows if cnt[r["close"]] >= min_closing]
    classes = sorted({r["cls"] for r in kept})
    levels = [("1", lambda r: tuple(r["forms"][-2:-1])), ("2", lambda r: tuple(r["forms"][-3:-1])), ("3", lambda r: tuple(r["forms"][-4:-1]))]
    p = _chain_scores(kept, levels, classes)["3"]
    grams = collections.Counter()
    for r in rows:
        f = r["forms"]
        for g in {tuple(f[i:i + 4]) for i in range(len(f) - 3)}:
            grams[g] += 1

    def features(r):
        f = r["forms"]
        dom = RC.dominant(sr[r["sura"]], vr[r["v"]])
        return {"length": float(len(f)), "closing_freq": float(cnt[r["close"]]), "prev_freq": float(prev_n[f[-2]]),
                "on_rhyme": float(vr[r["v"]] == dom), "echo": float(r["close_root"] in r["body"]) if r["close_root"] else 0.0,
                "parallel": float(any(grams[tuple(f[i:i + 4])] > 1 for i in range(len(f) - 3)))}

    F = [features(r) for r in kept]
    names = list(F[0])
    told = p >= 0.5
    free = p < 0.02
    res = []
    for nm in names:
        x = np.array([q[nm] for q in F])
        a, b = x[free], x[told]
        obs = float(a.mean() - b.mean())
        pool = np.concatenate([a, b])
        ge = 0
        for _ in range(n_perm):
            rng.shuffle(pool)
            ge += abs(pool[: len(a)].mean() - pool[len(a):].mean()) >= abs(obs)
        res.append({"feature": nm, "free": float(a.mean()), "told": float(b.mean()), "p": (ge + 1) / (n_perm + 1)})
    for r_, q in zip(res, _bh([x["p"] for x in res])):
        r_["q"] = q
    # do they gather? consecutive kept verses of a sura
    by = collections.defaultdict(list)
    for i, r in enumerate(kept):
        by[r["sura"]].append((r["v"][1], i))
    seqs = [[i for _, i in sorted(v)] for v in by.values() if len(v) >= 10]

    def same(lbl):
        n_ = m = 0
        for s_ in seqs:
            ll = lbl[s_]
            n_ += int((ll[1:] & ll[:-1]).sum())
            m += int(ll[:-1].sum())
        return n_ / max(m, 1)

    obs = same(free)
    null = []
    for _ in range(n_perm):
        lbl = free.copy()
        for s_ in seqs:
            lbl[s_] = rng.permutation(lbl[s_])
        null.append(same(lbl))
    su = collections.defaultdict(lambda: [0, 0, 0])
    for r, q in zip(kept, p):
        c = su[r["sura"]]
        c[0] += 1
        c[1] += q < 0.02
        c[2] += q >= 0.5
    table = [{"sura": s_, "verses": c[0], "free": c[1] / c[0], "told": c[2] / c[0]} for s_, c in su.items() if c[0] >= 15]
    closings = collections.Counter(r["close"] for r, q in zip(kept, p) if q < 0.02)
    ex = sorted(zip(p.tolist(), range(len(kept))))[:12]
    return {"verses": len(kept), "n_free": int(free.sum()), "n_told": int(told.sum()), "features": res,
            "after_free": float(obs), "after_free_null": float(np.mean(null)), "p_gather": (sum(x >= obs for x in null) + 1) / (n_perm + 1),
            "base_free": float(free.mean()), "suras": sorted(table, key=lambda x: -x["free"]),
            "closings_free": closings.most_common(15), "shares_free": {w: closings[w] / cnt[w] for w in closings if cnt[w] >= 15},
            "examples": [{"ref": f"{kept[i]['v'][0]}:{kept[i]['v'][1]}", "prev": kept[i]["forms"][-2], "close": kept[i]["close"], "p": q} for q, i in ex]}


def two_ways(units, rng, min_closing: int = 8, n_perm: int = 2000) -> dict:
    """Is the closing settled in two complementary ways, by the formula or by the rhyme? Inside
    each sura (so that a sura with more rhyme and fewer formulas proves nothing): do the verses whose
    closing is told by the units before follow the rhyme less, and do rare closings follow it more?
    Statistic: difference of the rates, sura by sura, weighted; labels permuted inside each sura."""
    from . import recits as RC
    rows = verses(units)
    vr = RC.verse_rhymes(units)
    sr = RC.sura_rhymes(vr)
    cnt = collections.Counter(r["close"] for r in rows)
    for r in rows:
        r["on_rhyme"] = vr[r["v"]] == RC.dominant(sr[r["sura"]], vr[r["v"]])
        r["same_share"] = RC.same_rhyme_share(sr[r["sura"]], vr[r["v"]])

    def stratified(items, label):
        """items: (sura, on_rhyme), label: bool array. Mean difference on_rhyme(label) - on_rhyme(not)."""
        by = collections.defaultdict(list)
        for i, (s_, _) in enumerate(items):
            by[s_].append(i)
        y = np.array([x[1] for x in items], dtype=float)
        groups = [np.array(v) for v in by.values()]

        def stat(lab):
            tot = w_ = 0.0
            for g in groups:
                a, n_ = lab[g].sum(), len(g)
                if 0 < a < n_:
                    wt = a * (n_ - a) / n_
                    tot += wt * (y[g][lab[g]].mean() - y[g][~lab[g]].mean())
                    w_ += wt
            return tot / w_ if w_ else float("nan")

        obs = stat(label)
        ge = 0
        lab = label.copy()
        for _ in range(n_perm):
            for g in groups:
                lab[g] = rng.permutation(lab[g])
            ge += abs(stat(lab)) >= abs(obs)
        return obs, (ge + 1) / (n_perm + 1), float(y[label].mean()), float(y[~label].mean())

    # 1. told by the formula against not told (verses closing on a recurrent word)
    kept = [dict(r, cls=r["close"]) for r in rows if cnt[r["close"]] >= min_closing]
    classes = sorted({r["cls"] for r in kept})
    levels = [("1", lambda r: tuple(r["forms"][-2:-1])), ("2", lambda r: tuple(r["forms"][-3:-1])), ("3", lambda r: tuple(r["forms"][-4:-1]))]
    p_ = _chain_scores(kept, levels, classes)["3"]
    d1, p1, r1, r0 = stratified([(r["sura"], r["on_rhyme"]) for r in kept], p_ >= 0.5)
    ds, ps, s1, s0 = stratified([(r["sura"], r["same_share"]) for r in kept], p_ >= 0.5)
    # 2. rare closings against frequent closings, on all the verses
    allv = [(r["sura"], r["on_rhyme"]) for r in rows]
    rare = np.array([cnt[r["close"]] <= 3 for r in rows])
    d2, p2, q1, q0 = stratified(allv, rare)
    # 3. rate by frequency of the closing word
    bins = [(1, 1, "une seule fois"), (2, 3, "2 ou 3 fois"), (4, 7, "4 à 7"), (8, 20, "8 à 20"), (21, 10**6, "21 et plus")]
    freq = []
    for lo, hi, lab in bins:
        sub = [r for r in rows if lo <= cnt[r["close"]] <= hi]
        k = sum(r["on_rhyme"] for r in sub)
        a, b = _wilson(k, len(sub))
        freq.append({"label": lab, "n": len(sub), "rate": k / max(len(sub), 1), "lo": a, "hi": b})
    # 4. map of the suras
    by = collections.defaultdict(list)
    for r in rows:
        by[r["sura"]].append(r)
    kept_by = collections.defaultdict(list)
    for r, t in zip(kept, (p_ >= 0.5).tolist()):
        kept_by[r["sura"]].append(t)
    suras = [{"sura": s_, "verses": len(v), "rhyme": sum(r["on_rhyme"] for r in v) / len(v), "told": sum(kept_by[s_]) / len(v)} for s_, v in by.items() if len(v) >= 20]

    def rank(x):
        o = np.argsort(x)
        q = np.empty(len(x))
        q[o] = np.arange(len(x))
        return q

    a_, b_ = rank(np.array([x["rhyme"] for x in suras])), rank(np.array([x["told"] for x in suras]))
    rho = float(np.corrcoef(a_, b_)[0, 1])
    null = [float(np.corrcoef(rng.permutation(a_), b_)[0, 1]) for _ in range(n_perm)]
    cov = sum(1 for x in rows if x["on_rhyme"]) / len(rows)
    both = {"told_rhyme": 0, "told_only": 0, "rhyme_only": 0, "neither": 0}
    kv = {r["v"]: t for r, t in zip(kept, (p_ >= 0.5).tolist())}
    for r in rows:
        t = kv.get(r["v"], False)
        both["told_rhyme" if t and r["on_rhyme"] else "told_only" if t else "rhyme_only" if r["on_rhyme"] else "neither"] += 1
    return {"verses": len(rows), "told_vs_not": {"diff": d1, "p": p1, "told": r1, "not_told": r0, "n": len(kept)},
            "told_vs_not_share": {"diff": ds, "p": ps, "told": s1, "not_told": s0},
            "rare_vs_common": {"diff": d2, "p": p2, "rare": q1, "common": q0, "n": len(rows)},
            "by_frequency": freq, "suras": suras, "rho": rho, "p_rho": (sum(abs(x) >= abs(rho) for x in null) + 1) / (n_perm + 1),
            "on_rhyme": cov, "both": {k: v / len(rows) for k, v in both.items()}}


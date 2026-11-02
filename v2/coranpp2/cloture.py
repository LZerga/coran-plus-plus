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
                    "prev": rows[-2].form, "body": body, "rhyme": vr[(s, a)]})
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

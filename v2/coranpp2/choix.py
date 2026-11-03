"""The choices of the machine (document: « هذه الصيغ فقط مضارعة … هذه الكلمة بالضرورة في المفرد وتلك في
الجمع »). Level 0 of the method: the forms a root realises among those it could take.

Does a root have obligations and prohibitions? For each root and each dimension of the form (aspect,
voice, person, number, verbal form, definiteness, kind of noun, verb or noun), the observed count of each
value is compared with what the same parts of speech do in the same suras:

    expected = Σ over the suras of (occurrences of the root in the sura) × (rate of the value there),

the root itself left out of the rates. A prohibition is a value expected at least `min_expected` times
and never seen; an obligation is a value holding at least 90 % of the occurrences of the root while its
usual rate is under 70 %. Tail probabilities by the Poisson-binomial mean and variance; correction for
multiple tests. Control: root labels shuffled inside each sura and part of speech.

Categories come from the corpus annotation, as allowed at level 0 only (CLAUDE.md, rule 4).
"""

from __future__ import annotations

import collections
import math

import numpy as np

from . import corpus as C


# Marks of a word closed to number and to ال: proper names, adverbs of place and time, interrogatives…
# (آدم, عند, فوق, حيث, كيف). Saying they never take ال would only repeat what they are.
CLOSED = {"PN", "LOC", "T", "INTG", "COND", "NV", "REL", "SUB"}


def closed_lemmas(units) -> set:
    """Lemmas marked closed at least once: the annotation does not mark every occurrence (من عند)."""
    return {lem for lem, f in zip(units.ann_lem, units.ann_feats) if CLOSED & set(C.stem_feats(f))}


def dims(feats: str, tag: str, closed: bool = False) -> dict[str, str]:
    """The dimensions of one unit, read in the annotation; `closed`: see CLOSED."""
    fs = C.stem_feats(feats)
    fset = set(fs)
    out = {"nature": "verbe" if tag == "V" else "nom"}
    if tag == "V":
        out["temps"] = next((x for x in ("PERF", "IMPF", "IMPV") if x in fset), "")
        out["voix"] = "passif" if "PASS" in fset else "actif"
        out["wazn"] = next((x for x in fs if x.startswith("VF:")), "VF:1")
        pn = next((x for x in fs if x[:1] in "123" and len(x) <= 3), "")
        if pn:
            out["personne"] = pn[0]
            if pn[-1] in "SDP":
                out["nombre"] = pn[-1]
    else:
        out["type"] = next((x for x in ("ACT_PCPL", "PASS_PCPL", "VN", "ADJ") if x in fset), "NOM")
        if not closed:
            out["défini"] = "défini" if "DET" in feats.split("|") else "sans ال"
            out["nombre"] = C.noun_number(feats)
    return {k: v for k, v in out.items() if v}


def tokens(units, verses_keep: set | None = None) -> list[tuple]:
    """(root, sura, part of speech, dimensions) of each root unit in the distinct segment texts: an
    identical segment repeated counts once."""
    u = units[(~units.basmala)]
    closed = closed_lemmas(u)
    seen = set()
    out = []
    for _, g in u.groupby("seg_souple", sort=True):
        t = tuple(g.form)
        if t in seen:
            continue
        seen.add(t)
        v = (int(g.sura.iat[0]), int(g.aya.iat[0]))
        if verses_keep is not None and v not in verses_keep:
            continue
        for r in g[g.kind == "root"].itertuples(index=False):
            tag = "V" if r.ann_tag == "V" else "N"
            out.append((r.root, v[0], tag, dims(r.ann_feats, r.ann_tag, r.ann_lem in closed)))
    return out


def _bh(ps):
    n = len(ps)
    order = sorted(range(n), key=ps.__getitem__)
    q = [0.0] * n
    best = 1.0
    for rank, i in zip(range(n, 0, -1), reversed(order)):
        best = min(best, ps[i] * n / rank)
        q[i] = best
    return q


def _erfc_tail(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def scan(toks: list[tuple], min_occ: int = 15, min_expected: float = 5.0, alpha: float = 0.05) -> dict:
    # counts by (sura, part of speech, dimension): value -> n; total
    val = collections.Counter()
    tot = collections.Counter()
    root_val = collections.Counter()
    root_tot = collections.Counter()
    root_sura = collections.Counter()
    root_val_sura = collections.Counter()
    occ = collections.Counter(t[0] for t in toks)
    for r, s, tag, d in toks:
        for k, v in d.items():
            sc = (s, "*" if k == "nature" else tag, k)
            val[sc + (v,)] += 1
            tot[sc] += 1
            root_val[(r, tag if k != "nature" else "*", k, v)] += 1
            root_tot[(r, tag if k != "nature" else "*", k)] += 1
            root_sura[(r, s, tag if k != "nature" else "*", k)] += 1
            root_val_sura[(r, s, tag if k != "nature" else "*", k, v)] += 1
    values = collections.defaultdict(set)
    for (_, pos, k, v) in [(a, b, c, e) for (a, b, c, e) in ((x[0], x[1], x[2], x[3]) for x in val)]:
        values[(pos, k)].add(v)
    by_root = collections.defaultdict(list)
    for (r, s, pos, k), n in root_sura.items():
        by_root[(r, pos, k)].append((s, n))
    rows = []
    for (r, pos, k), lst in by_root.items():
        n_tot = root_tot[(r, pos, k)]
        if n_tot < min_occ or occ[r] < min_occ:
            continue
        for v in values[(pos, k)]:
            e = var = 0.0
            logp0 = 0.0
            for s, n in lst:
                t_ = tot[(s, pos, k)] - n
                c_ = val[(s, pos, k, v)] - root_val_sura[(r, s, pos, k, v)]
                p = (c_ + 0.5) / (t_ + 1) if t_ >= 0 else 0.0
                e += n * p
                var += n * p * (1 - p)
                logp0 += n * math.log(max(1 - p, 1e-12))
            o = root_val[(r, pos, k, v)]
            if o == 0:
                pv = math.exp(logp0)
            else:
                z = (o - e) / math.sqrt(var + 1e-9)
                pv = 2 * _erfc_tail(abs(z))
            rows.append({"root": r, "pos": pos, "dim": k, "value": v, "n": n_tot, "obs": o, "exp": e, "share": o / n_tot,
                         "usual": e / n_tot, "p": min(pv, 1.0)})
    for x, q in zip(rows, _bh([x["p"] for x in rows])):
        x["q"] = q
    forbid = [x for x in rows if x["obs"] == 0 and x["exp"] >= min_expected and x["q"] < alpha]
    oblig = [x for x in rows if x["share"] >= 0.9 and x["usual"] < 0.7 and x["q"] < alpha]
    forbid.sort(key=lambda x: -x["exp"])
    oblig.sort(key=lambda x: -x["n"])
    return {"tests": len(rows), "roots": len({x["root"] for x in rows}), "sig": sum(x["q"] < alpha for x in rows),
            "forbidden": forbid, "obliged": oblig, "rows": rows}


def shuffled(toks: list[tuple], rng) -> list[tuple]:
    """Control: the roots dealt out again inside each sura and part of speech."""
    groups = collections.defaultdict(list)
    for i, t in enumerate(toks):
        groups[(t[1], t[2])].append(i)
    out = list(toks)
    for ids in groups.values():
        rs = [toks[i][0] for i in ids]
        rng.shuffle(rs)
        for i, r in zip(ids, rs):
            out[i] = (r, toks[i][1], toks[i][2], toks[i][3])
    return out


# Dimensions open to any verb or noun. « Verb or noun » and the verbal form are mostly a matter of
# lexicon (الله is never a verb), and shuffling inside a part of speech cannot test the first.
OPEN = {"temps", "voix", "personne", "nombre", "défini"}


def only_open(toks: list[tuple]) -> list[tuple]:
    return [(r, s, p, {k: v for k, v in d.items() if k in OPEN}) for r, s, p, d in toks]


def split_half(toks: list[tuple], rng, min_each: int = 15, splits: int = 20, n_perm: int = 500) -> list[dict]:
    """Is the preference of a root stable? The suras are cut at random in two groups; for each root and
    each value, gap to the usual rate in each group. Correlation between the two groups, over the
    roots; against the root labels permuted in one group. A choice that belongs to the root repeats."""
    suras = sorted({t[1] for t in toks})
    out = []
    for dim in sorted(OPEN):
        xs, ys, nulls = [], [], []
        for _ in range(splits):
            half = set(rng.choice(suras, len(suras) // 2, replace=False).tolist())
            cnt = {0: collections.Counter(), 1: collections.Counter()}
            tot = {0: collections.Counter(), 1: collections.Counter()}
            val = {0: collections.Counter(), 1: collections.Counter()}
            al = {0: 0, 1: 0}
            for r, s_, p_, d in toks:
                if dim not in d:
                    continue
                g = int(s_ in half)
                cnt[g][(r, d[dim])] += 1
                tot[g][r] += 1
                val[g][d[dim]] += 1
                al[g] += 1
            a, b = [], []
            for r in tot[0]:
                if tot[0][r] < min_each or tot[1][r] < min_each:
                    continue
                for v in val[0]:
                    a.append(cnt[0][(r, v)] / tot[0][r] - val[0][v] / al[0])
                    b.append(cnt[1][(r, v)] / tot[1][r] - val[1][v] / al[1])
            if len(a) >= 10:
                xs.append(float(np.corrcoef(a, b)[0, 1]))
                a2 = np.array(a).reshape(-1, len(val[0]))
                nulls.append(float(np.corrcoef(a2[rng.permutation(len(a2))].ravel(), b)[0, 1]))
        out.append({"dim": dim, "r": float(np.mean(xs)) if xs else 0.0, "null": float(np.mean(nulls)) if nulls else 0.0,
                    "null_hi": float(np.max(nulls)) if nulls else 0.0})
    return out


def analyse(units, rng, shuffles: int = 5) -> dict:
    from . import cloture as K
    from . import identite as I
    from . import roots as R
    toks = only_open(tokens(units))
    r = scan(toks)
    ctrl = []
    for _ in range(shuffles):
        n = scan(shuffled(toks, rng))
        ctrl.append({"sig": n["sig"], "forbidden": len(n["forbidden"]), "obliged": len(n["obliged"]), "tests": n["tests"]})
    verses_ = K.verses(units)
    key = lambda x: (x["root"], x["dim"], x["value"])  # noqa: E731
    fa, oa = {key(x) for x in r["forbidden"]}, {key(x) for x in r["obliged"]}
    thin = []
    for run in (5, 4):
        keep = {x["v"] for x in K.thin_parallels(verses_, rng, run=run)}
        a = scan(only_open(tokens(units, keep)))
        thin.append({"run": run, "verses": len(keep), "tests": a["tests"], "sig": a["sig"], "forbidden": len(a["forbidden"]), "obliged": len(a["obliged"]),
                     "forbidden_kept": len(fa & {key(x) for x in a["forbidden"]}), "obliged_kept": len(oa & {key(x) for x in a["obliged"]})})
    # companions and tenses: do roots with the same companions take the same tenses?
    vb = collections.defaultdict(collections.Counter)
    for rr, _, p, d in toks:
        if p == "V" and "temps" in d:
            vb[rr][d["temps"]] += 1
    comp = collections.defaultdict(collections.Counter)
    for s_ in R.segment_sets(units):
        us = set(s_)
        for a in us:
            comp[a].update(us - {a})
    keys = sorted(k for k, c in vb.items() if sum(c.values()) >= 25)
    Cm = I._cos_matrix(I._ppmi(I._matrix([comp[k] for k in keys])))
    Tn = np.array([[vb[k]["PERF"], vb[k]["IMPF"], vb[k]["IMPV"]] for k in keys], dtype=float)
    Tn = Tn / Tn.sum(1, keepdims=True)
    Sim = 1 - 0.5 * np.abs(Tn[:, None, :] - Tn[None, :, :]).sum(axis=2)
    mantel = I.mantel(Sim, Cm, rng)
    slim = lambda x: {k: x[k] for k in ("root", "pos", "dim", "value", "n", "obs", "exp", "share", "usual", "q")}  # noqa: E731
    return {"tests": r["tests"], "roots": r["roots"], "sig": r["sig"], "forbidden": [slim(x) for x in r["forbidden"]], "obliged": [slim(x) for x in r["obliged"]],
            "control": ctrl, "thin": thin, "stable": split_half(toks, rng), "tense_companions": {**mantel, "verbs": len(keys)},
            "by_value": {"forbidden": dict(collections.Counter(x["dim"] + "=" + x["value"] for x in r["forbidden"])),
                         "obliged": dict(collections.Counter(x["dim"] + "=" + x["value"] for x in r["obliged"]))},
            "sample_tenses": {k: dict(vb[k]) for k in ("جيأ", "أتي", "وذر", "حزن")}}


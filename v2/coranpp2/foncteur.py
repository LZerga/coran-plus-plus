"""The last idea of the document (p. 25):

    تحويل ( صيغة مرجعية 1 → صيغة مرجعية 2 )  →  تحويل ( منطق إرتباط 1 → منطق إرتباط 2 )
    زيادة / نقصان

Is a transformation of the form an *operator* on the association logic? For a directed
transformation T (past → present, singular → plural, …) and a root with both forms, the
displacement is d = P(companions | g) − P(companions | f). Then:

  regularity   mean cosine between the displacements of different roots; T is an operator
               if different roots move the same way. Control: the direction of each root is
               flipped at random (sign-flip permutation).
  prediction   does T, learned on the other roots, bring P(· | f) closer to P(· | g)?
               Compared with no transformation at all, root by root (sign test).
  signature    the companions T brings and removes across roots.
  composition  is the operator of a double change the sum of the two simple operators?
  زيادة/نقصان  do added letters widen or narrow the field of companions (same number of
               segments for both forms)?

Transformations are labelled with the corpus annotation (analysis layer, cited source).
Companions are counted on distinct segment texts, content units and حروف kept apart: what
حروف do is close to grammar, what content roots do is not.
"""

from __future__ import annotations

import collections
import math

import numpy as np

from . import text as T


def profiles(units, min_seg: int = 4) -> dict:
    """(root, form) -> distinct segments, each with its content companions and its حروف."""
    u = units[~units.basmala]
    seg = {}
    seen_text = {}
    for sid, g in u.groupby("seg_souple", sort=True):
        forms = tuple(g.form)
        if forms in seen_text:
            seg[sid] = None
            continue
        seen_text[forms] = sid
        keys = [r if isinstance(r, str) else ("اسم:" + f) for r, f, k in zip(g.root, g.form, g.kind) if k != "harf"]
        harf = [f for f, k in zip(g.form, g.kind) if k == "harf"]
        seg[sid] = (keys, harf)
    out = {}
    rows = u[u.kind == "root"]
    for (root, form), g in rows.groupby(["root", "form"]):
        ctx = []
        for sid in sorted(set(g.seg_souple)):
            if seg[sid] is None:
                continue
            keys, harf = seg[sid]
            ctx.append((collections.Counter(k for k in keys if k != root), collections.Counter(harf)))
        if len(ctx) < min_seg:
            continue
        a = g.iloc[0]
        out[(root, form)] = {"root": root, "form": form, "n": len(ctx), "ctx": ctx,
                             "feats": collections.Counter(g.ann_feats).most_common(1)[0][0],
                             "tag": a.ann_tag, "base": a.base, "has_pron": bool(a.has_pron)}
    return out


def _d(p) -> dict:
    fs = set(p["feats"].split("|"))
    d = {"pos": p["tag"]}
    if p["tag"] == "V":
        d["aspect"] = next((x for x in ("PERF", "IMPF", "IMPV") if x in fs), "")
        d["vf"] = next((x for x in fs if x.startswith("VF:")), "VF:1")
        d["voice"] = "PASS" if "PASS" in fs else "ACT"
        d["pn"] = next((x for x in p["feats"].split("|") if x[:1] in "123" and len(x) <= 3), "")
    else:
        d["ntype"] = next((x for x in ("ACT_PCPL", "PASS_PCPL", "VN") if x in fs), "N")
        d["vf"] = next((x for x in fs if x.startswith("VF:")), "")
        num = next((x for x in p["feats"].split("|") if x in ("MS", "FS", "MD", "FD", "MP", "FP", "M", "F", "D", "P", "S")), "")
        d["number"] = "P" if "P" in num else ("D" if "D" in num else "S")
        d["det"] = "DET" in fs
    return d


def operator_of(pf, pg) -> str | None:
    """Label of the directed transformation f → g, None if f → g is not one of them."""
    a, b = _d(pf), _d(pg)
    if a["pos"] == "V" and b["pos"] == "V":
        if a["vf"] != b["vf"] or a["voice"] != b["voice"]:
            if a["vf"] == "VF:1" and b["vf"] != "VF:1" and a["aspect"] == b["aspect"] and a["voice"] == b["voice"]:
                return "وزن مجرد → مزيد"
            return None
        if a["aspect"] == "PERF" and b["aspect"] == "IMPF" and a["pn"] == b["pn"]:
            return "ماض → مضارع"
        if a["aspect"] != b["aspect"]:
            return None
        pa, pb = a["pn"], b["pn"]
        if len(pa) >= 3 and len(pb) >= 3 and pa[1:] == pb[1:]:
            if pa[0] == "3" and pb[0] == "2":
                return "غائب → مخاطب"
        if len(pa) >= 3 and len(pb) >= 3 and pa[0] == pb[0] and pa[1] == pb[1] and pa[2] == "S" and pb[2] == "P":
            return "مفرد → جمع (فعل)"
        return None
    if a["pos"] == "V" and b["pos"] != "V":
        if b["ntype"] == "ACT_PCPL":
            return "فعل → اسم فاعل"
        if b["ntype"] == "VN":
            return "فعل → مصدر"
        return None
    if a["pos"] != "V" and b["pos"] != "V":
        if a["ntype"] != b["ntype"]:
            return None
        if a["number"] == "S" and b["number"] == "P" and a["det"] == b["det"]:
            return "مفرد → جمع (اسم)"
        if not a["det"] and b["det"] and a["number"] == b["number"]:
            return "نكرة → معرفة"
    return None


def _vec(p, which: int, vocab: dict) -> np.ndarray:
    v = np.zeros(len(vocab))
    for c in p["ctx"]:
        for k, n in c[which].items():
            v[vocab[k]] += n
    return v / p["n"]


def _cos(a, b) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(a @ b / (na * nb)) if na and nb else 0.0


def collect(prof: dict) -> dict:
    by_root = collections.defaultdict(list)
    for k, p in prof.items():
        by_root[k[0]].append(p)
    ops = collections.defaultdict(list)
    for root, ps in by_root.items():
        for f in ps:
            for g in ps:
                if f is g:
                    continue
                t = operator_of(f, g)
                if t:
                    ops[t].append((f, g))
    return ops


def _regularity(D: np.ndarray, rng, n_perm: int = 1000) -> tuple[float, float]:
    """Mean cosine between the displacements of different roots (one row per root), and its
    sign-flip p."""
    norm = np.linalg.norm(D, axis=1)
    U = D[norm > 0] / norm[norm > 0, None]
    S = U @ U.T
    np.fill_diagonal(S, 0)
    m = len(U) * (len(U) - 1)
    obs = float(S.sum() / m)
    ge = 0
    for _ in range(n_perm):
        s = rng.choice([-1.0, 1.0], len(U))
        ge += float(s @ S @ s / m) >= obs
    return obs, (ge + 1) / (n_perm + 1)


def _gain(F: np.ndarray, G: np.ndarray, sign: np.ndarray | None = None) -> np.ndarray:
    """cos(F + T learned on the other roots, G) - cos(F, G), root by root. With `sign`, the
    displacements are flipped before learning: a transformation without direction."""
    D = G - F
    if sign is not None:
        D = D * sign[:, None]
    total = D.sum(axis=0)
    out = []
    for i in range(len(F)):
        T_ = (total - D[i]) / (len(F) - 1)
        out.append(_cos(np.clip(F[i] + T_, 0, None), G[i]) - _cos(F[i], G[i]))
    return np.array(out)


def _sign_p(k: int, n: int) -> float:
    lo = min(k, n - k)
    return min(1.0, 2 * sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2))
                            for i in range(lo + 1))) if n else 1.0


def analyse_ops(prof: dict, rng, min_roots: int = 12, n_null: int = 200) -> list[dict]:
    """One row per root in every computation: a root with many forms counts once."""
    ops = collect(prof)
    voc_c, voc_h = {}, {}
    for p in prof.values():
        for c, h in p["ctx"]:
            for k in c:
                voc_c.setdefault(k, len(voc_c))
            for k in h:
                voc_h.setdefault(k, len(voc_h))
    inv_c, inv_h = {v: k for k, v in voc_c.items()}, {v: k for k, v in voc_h.items()}
    out = []
    for t, pairs in ops.items():
        by = collections.defaultdict(list)
        for f, g in pairs:
            by[f["root"]].append((f, g))
        if len(by) < min_roots:
            continue
        row = {"op": t, "pairs": len(pairs), "roots": len(by)}
        for which, voc, inv, name in ((0, voc_c, inv_c, "content"), (1, voc_h, inv_h, "harf")):
            F = np.array([np.mean([_vec(f, which, voc) for f, _ in ps], axis=0) for ps in by.values()])
            G = np.array([np.mean([_vec(g, which, voc) for _, g in ps], axis=0) for ps in by.values()])
            D = G - F
            r, p = _regularity(D, rng)
            gain = _gain(F, G)
            null = [float(_gain(F, G, rng.choice([-1.0, 1.0], len(F))).mean()) for _ in range(n_null)]
            mean = D.mean(axis=0)
            present = (D != 0).sum(axis=0)
            se = D.std(axis=0, ddof=1) / math.sqrt(len(D)) + 1e-9
            z = mean / se
            z[present < 5] = 0
            order = np.argsort(z)
            row[name] = {"regularity": r, "p": p, "gain": float(gain.mean()), "gain_null": float(np.mean(null)),
                         "p_gain": (sum(x >= gain.mean() for x in null) + 1) / (n_null + 1),
                         "better": int((gain > 0).sum()), "n": len(gain),
                         "brings": [(inv[i], round(float(z[i]), 1), round(float(mean[i]), 3)) for i in order[::-1][:10] if z[i] > 3],
                         "removes": [(inv[i], round(float(z[i]), 1), round(float(mean[i]), 3)) for i in order[:10] if z[i] < -3]}
        out.append(row)
    out.sort(key=lambda r: -r["roots"])
    return out


def composition(prof: dict, rng, n_boot: int = 500) -> dict:
    """Past -> present and singular -> plural on verbs: is the operator of the double change
    (3MS past -> 3MP present) the sum of the two simple operators? On the same roots this is
    an algebraic identity, so the simple operators are learned on OTHER roots. Control: the
    sums of other couples of operators, learned on those other roots too."""
    ops = collect(prof)
    voc = {}
    for p in prof.values():
        for c, h in p["ctx"]:
            for k in list(c) + list(h):
                voc.setdefault(k, len(voc))

    cache = {}

    def V(p):
        key = (p["root"], p["form"])
        if key not in cache:
            v = np.zeros(len(voc))
            for c, h in p["ctx"]:
                for k, n in c.items():
                    v[voc[k]] += n
                for k, n in h.items():
                    v[voc[k]] += n
            cache[key] = v / p["n"]
        return cache[key]

    by_root = collections.defaultdict(list)
    for k, p in prof.items():
        by_root[k[0]].append(p)
    dbl = collections.defaultdict(list)
    for root, ps in by_root.items():
        for f in ps:
            for g in ps:
                a, b = _d(f), _d(g)
                if a["pos"] == b["pos"] == "V" and a["aspect"] == "PERF" and b["aspect"] == "IMPF" and a["vf"] == b["vf"] \
                        and a["voice"] == b["voice"] and a["pn"] == "3MS" and b["pn"] == "3MP":
                    dbl[root].append(V(g) - V(f))
    roots = list(dbl)
    if len(roots) < 5:
        return {"n": len(roots)}
    per_root = np.array([np.mean(dbl[r], axis=0) for r in roots])
    target = per_root.mean(axis=0)
    held = set(roots)

    def op_mean(t):
        by = collections.defaultdict(list)
        for f, g in ops[t]:
            if f["root"] not in held:
                by[f["root"]].append(V(g) - V(f))
        return (np.mean([np.mean(x, axis=0) for x in by.values()], axis=0) if len(by) >= 5 else None), len(by)

    means = {t: op_mean(t) for t in ops}
    means = {t: m for t, m in means.items() if m[0] is not None}
    A, B = "ماض → مضارع", "مفرد → جمع (فعل)"
    if A not in means or B not in means:
        return {"n": len(roots), "missing": True, "have": list(means)}
    summed = means[A][0] + means[B][0]
    obs = _cos(summed, target)
    others = [k for k in means if k not in (A, B)]
    null = {f"{a} + {b}": _cos(means[a][0] + means[b][0], target) for i, a in enumerate(others) for b in others[i + 1:]}
    boots = []
    for _ in range(n_boot):
        boots.append(_cos(summed, per_root[rng.integers(len(roots), size=len(roots))].mean(axis=0)))
    return {"n": len(roots), "learned_on": (means[A][1], means[B][1]), "cos_sum": obs,
            "cos_a": _cos(means[A][0], target), "cos_b": _cos(means[B][0], target),
            "null_max": max(null.values()) if null else None, "null_mean": float(np.mean(list(null.values()))) if null else None,
            "null": null, "ci": (float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)))}


def own_vs_common(prof: dict, rng, min_roots: int = 12, splits: int = 40, which: int = 1, world_of_rule: bool = False, ops: dict | None = None) -> list[dict]:
    """Is the displacement of a root its own, or noise around a common operator? The segments
    of f and of g are split at random in two halves, which gives two independent estimates
    of the displacement of each root. Then:
      within   cos(half 1 of root r, half 2 of root r)  : how well a root repeats itself;
      between  cos(half 1 of root r, half 2 of root s)  : how much two roots move alike.
    Both are measured with the same noise. within > between means that the transformation has
    a part proper to the root. Sign test, one vote per root. between / within estimates the
    share of the reproducible displacement that is common to all roots.

    `which`: 1 = حروف (closed class, the same dimensions for every root: the fair comparison);
    0 = content companions (different roots have different companions, so within > between is
    almost automatic).
    `world_of_rule`: control. On each side of the transformation, the segments are dealt out
    again among the roots: the transformation is kept, the identity of the root is removed.
    In that world the transformation is a pure general rule."""
    ops = collect(prof) if ops is None else ops
    voc = {}
    for p_ in prof.values():
        for c in p_["ctx"]:
            for k in c[which]:
                voc.setdefault(k, len(voc))

    def half(p_, idx):
        v = np.zeros(len(voc))
        for i in idx:
            for k, n in p_["ctx"][i][which].items():
                v[voc[k]] += n
        return v / max(len(idx), 1)

    out = []
    for t, pairs in ops.items():
        by = collections.defaultdict(list)
        for f, g in pairs:
            by[f["root"]].append((f, g))
        if len(by) < min_roots:
            continue
        roots = list(by)
        if world_of_rule:
            side_f = [c for r in roots for f, _ in by[r] for c in f["ctx"]]
            side_g = [c for r in roots for _, g in by[r] for c in g["ctx"]]
            rng.shuffle(side_f)
            rng.shuffle(side_g)
            i_f = i_g = 0
            dealt = {}
            for r in roots:
                dealt[r] = []
                for f, g in by[r]:
                    nf = dict(f, ctx=side_f[i_f:i_f + f["n"]])
                    ng = dict(g, ctx=side_g[i_g:i_g + g["n"]])
                    i_f += f["n"]
                    i_g += g["n"]
                    dealt[r].append((nf, ng))
            by = dealt
        within = np.zeros((splits, len(roots)))
        between = np.zeros((splits, len(roots)))
        for sp in range(splits):
            D1, D2 = [], []
            for r in roots:
                a1, a2 = [], []
                for f, g in by[r]:
                    pf, pg = rng.permutation(f["n"]), rng.permutation(g["n"])
                    a1.append(half(g, pg[: g["n"] // 2]) - half(f, pf[: f["n"] // 2]))
                    a2.append(half(g, pg[g["n"] // 2:]) - half(f, pf[f["n"] // 2:]))
                D1.append(np.mean(a1, axis=0))
                D2.append(np.mean(a2, axis=0))
            D1, D2 = np.array(D1), np.array(D2)
            U1 = D1 / (np.linalg.norm(D1, axis=1, keepdims=True) + 1e-12)
            U2 = D2 / (np.linalg.norm(D2, axis=1, keepdims=True) + 1e-12)
            S = U1 @ U2.T
            within[sp] = np.diag(S)
            np.fill_diagonal(S, np.nan)
            between[sp] = np.nanmean(S, axis=1)
        w, b = within.mean(axis=0), between.mean(axis=0)
        k = int((w > b).sum())
        out.append({"op": t, "roots": len(roots), "within": float(w.mean()), "between": float(b.mean()),
                    "common": float(b.mean() / w.mean()) if w.mean() > 0 else 0.0,
                    "wins": k, "p": _sign_p(k, len(roots)),
                    "by_root": sorted(((r, float(x)) for r, x in zip(roots, w)), key=lambda kv: -kv[1])[:8]})
    out.sort(key=lambda r: -r["roots"])
    return out


def ziyada(prof: dict, rng, draws: int = 60) -> dict:
    """زيادة/نقصان: f and g of the same root, g with more letters. Fields compared at the same
    number of segments (rarefaction). Sign test on the number of distinct content companions.
    Same base (a letter or a pronoun attached) and different base are kept apart."""
    def letters(form):
        return len([c for c in T.skeleton(form) if "ء" <= c <= "ي"])

    by_root = collections.defaultdict(list)
    for k, p in prof.items():
        by_root[k[0]].append(p)

    def breadth(p, m):
        tot = 0
        for _ in range(draws):
            ix = rng.choice(p["n"], m, replace=False)
            s = set()
            for i in ix:
                s |= set(p["ctx"][int(i)][0])
            tot += len(s)
        return tot / draws

    res = {}
    rows = []
    for ps in by_root.values():
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                f, g = ps[i], ps[j]
                lf, lg = letters(f["form"]), letters(g["form"])
                if lf == lg:
                    continue
                if lf > lg:
                    f, g, lf, lg = g, f, lg, lf
                m = min(f["n"], g["n"])
                bf, bg = breadth(f, m), breadth(g, m)
                rows.append({"root": f["root"], "short": f["form"], "long": g["form"], "add": lg - lf, "m": m,
                             "b_short": bf, "b_long": bg, "same_base": f["base"] == g["base"]})
    for name, sub in (("même base", [r for r in rows if r["same_base"]]), ("autre base", [r for r in rows if not r["same_base"]]),
                      ("tout", rows)):
        # one vote per root: the mean difference of its pairs
        acc = collections.defaultdict(list)
        for r in sub:
            acc[r["root"]].append(r["b_long"] - r["b_short"])
        wider = sum(np.mean(v) > 0 for v in acc.values())
        narrower = sum(np.mean(v) < 0 for v in acc.values())
        res[name] = {"pairs": len(sub), "roots": len(acc), "wider": int(wider), "narrower": int(narrower),
                     "p": _sign_p(int(wider), int(wider + narrower)),
                     "mean_ratio": float(np.mean([r["b_long"] / r["b_short"] for r in sub if r["b_short"] > 0])) if sub else 0}
    by_add = []
    for a in (1, 2, 3, 4):
        sub = [r for r in rows if (r["add"] == a if a < 4 else r["add"] >= 4)]
        if sub:
            by_add.append({"add": a, "n": len(sub), "ratio": float(np.mean([r["b_long"] / r["b_short"] for r in sub if r["b_short"] > 0]))})
    res["by_add"] = by_add
    return res


OPS_FR = {"ماض → مضارع": "passé → présent", "مفرد → جمع (فعل)": "singulier → pluriel (verbe)",
          "غائب → مخاطب": "3e → 2e personne", "فعل → اسم فاعل": "verbe → participe actif",
          "فعل → مصدر": "verbe → nom d'action", "وزن مجرد → مزيد": "forme simple → forme augmentée",
          "مفرد → جمع (اسم)": "singulier → pluriel (nom)", "نكرة → معرفة": "indéfini → défini"}


def analyse(units, rng) -> dict:
    prof = profiles(units)
    own = own_vs_common(prof, rng, which=1, splits=20)
    # the control is noisy (few segments per root once dealt out): several deals are averaged
    deals = [own_vs_common(prof, rng, which=1, splits=6, world_of_rule=True) for _ in range(8)]
    rule = {}
    for r in deals[0]:
        same = [next(x for x in d if x["op"] == r["op"]) for d in deals]
        w, b = np.mean([x["within"] for x in same]), np.mean([x["between"] for x in same])
        rule[r["op"]] = {"op": r["op"], "within": float(w), "between": float(b), "common": float(b / w) if w > 0 else 0.0}
    return {"forms": len(prof), "ops": analyse_ops(prof, rng), "own": own, "rule": rule,
            "composition": composition(prof, rng), "ziyada": ziyada(prof, rng)}

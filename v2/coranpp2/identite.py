"""Formal identity and narrative identity of a root (document: « الصيغ المتحققة داخل الصيغ
الممكنة » and « هويته السردية العامة »).

Do two roots with similar realised forms also have similar companions? Each root gets:

  formal profile     shares of its occurrences by form type: aspect, verbal form, voice,
                     participle, verbal noun, number, person, determination, attached pronoun
                     (corpus annotation: level 0 of the SPEC, analysis layer);
  narrative profile  distinct content companions in distinct segments, its own root left out.

Mantel test: rank correlation between the two distance matrices, against permutations of the
root labels. Verbs and nouns have different profiles and may have different companions, so the
test is repeated inside the mostly verbal and the mostly nominal roots. Controls: partial
correlation with the difference in frequency; the same test with حروف as profile is reported
apart, since grammar links forms and حروف directly.

Letters: do roots that share letters share companions? Pairs of roots by relation: same three
letters in another order (الاشتقاق الكبير), two letters in the same positions, none in common.
Mean similarity by relation against the same permutations.
"""

from __future__ import annotations

import collections
import itertools

import numpy as np

_FEATS = ["PERF", "IMPF", "IMPV", "PASS", "ACT_PCPL", "PASS_PCPL", "VN", "DET", "ADJ"]


def formal_vector(feats: str, tag: str, has_pron: bool) -> list[str]:
    fs = feats.split("|")
    out = [f for f in _FEATS if f in fs]
    out.append("V" if tag == "V" else "N")
    if tag == "V":
        out.append(next((x for x in fs if x.startswith("VF:")), "VF:1"))
    for x in fs:
        if x[:1] in "123" and len(x) <= 3:
            out.append("p" + x[0])
            if x[-1] in "SDP":
                out.append("n" + x[-1])
            break
    else:
        num = next((x for x in fs if x in ("MS", "FS", "MD", "FD", "MP", "FP", "M", "F", "D", "P", "S")), "")
        if num:
            out.append("n" + ("P" if "P" in num else "D" if "D" in num else "S"))
    if has_pron:
        out.append("PRON")
    return out


def build(units, min_seg: int = 30) -> dict:
    u = units[~units.basmala]
    seen = {}
    comp = collections.defaultdict(collections.Counter)
    harf = collections.defaultdict(collections.Counter)
    occ = collections.Counter()
    formal = collections.defaultdict(collections.Counter)
    n_forms = collections.defaultdict(set)
    tot = collections.Counter()
    for r in u[u.kind == "root"].itertuples(index=False):
        for f in formal_vector(r.ann_feats, r.ann_tag, bool(r.has_pron)):
            formal[r.root][f] += 1
        tot[r.root] += 1
        n_forms[r.root].add(r.form)
    for sid, g in u.groupby("seg_souple", sort=True):
        t = tuple(g.form)
        if t in seen:
            continue
        seen[t] = 1
        keys = {(a if isinstance(a, str) else "اسم:" + f) for a, f, k in zip(g.root, g.form, g.kind) if k != "harf"}
        hs = [f for f, k in zip(g.form, g.kind) if k == "harf"]
        for r in {a for a, k in zip(g.root, g.kind) if k == "root"}:
            occ[r] += 1
            for k in keys - {r}:
                comp[r][k] += 1
            harf[r].update(hs)
    roots = sorted(r for r, n in occ.items() if n >= min_seg)
    return {"roots": roots, "comp": comp, "harf": harf, "formal": formal, "tot": tot, "occ": occ, "n_forms": n_forms}


def _matrix(rows: list[collections.Counter], normalise=None) -> np.ndarray:
    voc = {}
    for c in rows:
        for k in c:
            voc.setdefault(k, len(voc))
    M = np.zeros((len(rows), len(voc)))
    for i, c in enumerate(rows):
        for k, v in c.items():
            M[i, voc[k]] = v
    if normalise is not None:
        M = M / normalise[:, None]
    return M


def _ppmi(M: np.ndarray) -> np.ndarray:
    """Positive pointwise mutual information: frequent companions (الله، قول) stop dominating."""
    tot = M.sum()
    pr = M.sum(axis=1, keepdims=True) / tot
    pc = M.sum(axis=0, keepdims=True) / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((M / tot) / (pr @ pc))
    pmi[~np.isfinite(pmi)] = 0
    return np.clip(pmi, 0, None)


def _cos_matrix(M: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(M, axis=1, keepdims=True)
    U = M / np.where(n > 0, n, 1)
    return U @ U.T


def _ranks(x: np.ndarray) -> np.ndarray:
    order = x.argsort()
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    return r


def _corr(a, b) -> float:
    a, b = a - a.mean(), b - b.mean()
    return float(a @ b / np.sqrt((a @ a) * (b @ b)))


def mantel(A: np.ndarray, B: np.ndarray, rng, n_perm: int = 999, Z: np.ndarray | None = None) -> dict:
    """Spearman correlation between the upper triangles of A and B (similarities); with Z,
    its effect is removed first from both (partial correlation on ranks)."""
    iu = np.triu_indices(len(A), 1)
    ra, rb = _ranks(A[iu]), _ranks(B[iu])
    if Z is not None:
        rz = _ranks(Z[iu])
        rz = (rz - rz.mean()) / rz.std()

        def resid(x):
            x = x - x.mean()
            return x - (x @ rz) / (rz @ rz) * rz
    else:
        def resid(x):
            return x
    obs = _corr(resid(ra), resid(rb))
    ge = 0
    for _ in range(n_perm):
        p = rng.permutation(len(A))
        ge += _corr(resid(_ranks(A[np.ix_(p, p)][iu])), resid(rb)) >= obs
    return {"r": obs, "p": (ge + 1) / (n_perm + 1), "n": len(A)}


def letters(root: str) -> list[str]:
    return list(root)


def letter_relations(roots: list[str]) -> dict[str, list[tuple[int, int]]]:
    rel = collections.defaultdict(list)
    tri = [i for i, r in enumerate(roots) if len(r) == 3]
    for a, b in itertools.combinations(tri, 2):
        x, y = roots[a], roots[b]
        same_pos = sum(p == q for p, q in zip(x, y))
        if sorted(x) == sorted(y):
            rel["mêmes lettres, autre ordre"].append((a, b))
        elif same_pos == 2:
            rel["deux lettres à la même place"].append((a, b))
        elif not set(x) & set(y):
            rel["aucune lettre commune"].append((a, b))
    return rel


def analyse(units, rng, min_seg: int = 30) -> dict:
    d = build(units, min_seg)
    roots = d["roots"]
    tot = np.array([d["tot"][r] for r in roots], dtype=float)
    F = _cos_matrix(_matrix([d["formal"][r] for r in roots], tot))
    C = _cos_matrix(_ppmi(_matrix([d["comp"][r] for r in roots])))
    H = _cos_matrix(_ppmi(_matrix([d["harf"][r] for r in roots])))
    lf = np.log(tot)
    Z = -np.abs(lf[:, None] - lf[None, :])     # closeness in frequency
    verbal = np.array([d["formal"][r]["V"] / d["tot"][r] for r in roots])
    res = {"roots": len(roots)}
    res["all"] = mantel(F, C, rng)
    res["all_partial"] = mantel(F, C, rng, Z=Z)
    res["harf"] = mantel(F, H, rng)
    for name, mask in (("verbal", verbal >= 0.6), ("nominal", verbal <= 0.2)):
        ix = np.where(mask)[0]
        res[name] = mantel(F[np.ix_(ix, ix)], C[np.ix_(ix, ix)], rng, Z=Z[np.ix_(ix, ix)])
    # closest pairs on both sides: examples, without comment
    iu = np.triu_indices(len(roots), 1)
    rf, rc = _ranks(F[iu]), _ranks(C[iu])
    both = np.argsort(-(rf + rc))[:15]
    res["both_close"] = [(roots[iu[0][k]], roots[iu[1][k]], round(float(F[iu][k]), 2), round(float(C[iu][k]), 2)) for k in both]
    far = np.argsort(-(rf - rc))[:10]
    res["form_only"] = [(roots[iu[0][k]], roots[iu[1][k]], round(float(F[iu][k]), 2), round(float(C[iu][k]), 2)) for k in far]
    # number of realised forms and breadth, frequency removed
    occ = np.array([d["occ"][r] for r in roots], dtype=float)
    nf = np.array([len(d["n_forms"][r]) for r in roots], dtype=float)
    br = np.array([len(d["comp"][r]) for r in roots], dtype=float)

    def res_on(x, z):
        x, z = _ranks(x), _ranks(z)
        x, z = x - x.mean(), z - z.mean()
        return x - (x @ z) / (z @ z) * z

    a, b = res_on(nf, occ), res_on(br, occ)
    r = _corr(a, b)
    null = [_corr(rng.permutation(a), b) for _ in range(2000)]
    res["forms_breadth"] = {"r": r, "p": (sum(abs(x) >= abs(r) for x in null) + 1) / 2001}
    # letters
    rel = letter_relations(roots)
    tri = [i for i, x in enumerate(roots) if len(x) == 3]
    out = []
    for name, pairs in rel.items():
        if len(pairs) < 5:
            continue
        ia = np.array([p[0] for p in pairs])
        ib = np.array([p[1] for p in pairs])
        obs = float(C[ia, ib].mean())
        null = []
        tri_arr = np.array(tri)
        for _ in range(2000):
            perm = np.arange(len(roots))
            perm[tri_arr] = rng.permutation(tri_arr)
            null.append(float(C[perm[ia], perm[ib]].mean()))
        null = np.array(null)
        out.append({"relation": name, "pairs": len(pairs), "similarity": obs, "null": float(null.mean()),
                    "p": float((np.sum(null >= obs) + 1) / (len(null) + 1)),
                    "examples": [(roots[a_], roots[b_], round(float(C[a_, b_]), 2)) for a_, b_ in sorted(pairs, key=lambda q: -C[q[0], q[1]])[:6]]})
    res["letters"] = out
    return res

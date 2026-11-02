"""Coran++ v2 — recompute every result from the raw files, then write the report.

    .venv/Scripts/python.exe v2/run_all.py            # everything (≈ 6 minutes)

Outputs in v2/sorties/: rapport.html, tables (CSV), resultats.pkl, journal.json.
"""

from __future__ import annotations

import collections
import hashlib
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coranpp2 import close_roots as CR  # noqa: E402
from coranpp2 import corpus as C  # noqa: E402
from coranpp2 import families as F  # noqa: E402
from coranpp2 import huruf as H  # noqa: E402
from coranpp2 import matrix as M  # noqa: E402
from coranpp2 import morphctx as MC  # noqa: E402
from coranpp2 import polarity as PZ  # noqa: E402
from coranpp2 import roots as R  # noqa: E402
from coranpp2 import variations as V  # noqa: E402

OUT = Path(__file__).resolve().parent / "sorties"
SEED = 20261027


def step(name, log):
    t = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] {name} …", flush=True)

    def done(**info):
        log.append({"step": name, "seconds": round(time.time() - t, 1), **info})
    return done


def mann_whitney(a, b) -> tuple[float, float]:
    """U test, normal approximation with tie correction. Returns (AUC = P(a > b), two-sided p)."""
    a, b = np.asarray(a), np.asarray(b)
    allv = np.concatenate([a, b])
    ranks = pd.Series(allv).rank().to_numpy()
    ra = ranks[: len(a)].sum()
    u = ra - len(a) * (len(a) + 1) / 2
    n1, n2 = len(a), len(b)
    _, counts = np.unique(allv, return_counts=True)
    tie = (counts ** 3 - counts).sum() / ((n1 + n2) * (n1 + n2 - 1))
    sd = math.sqrt(n1 * n2 / 12 * ((n1 + n2 + 1) - tie))
    z = (u - n1 * n2 / 2) / sd
    return u / (n1 * n2), math.erfc(abs(z) / math.sqrt(2))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log, res = [], {}

    done = step("corpus", log)
    u = C.load()
    old = None
    try:
        import sqlite3
        con = sqlite3.connect(C.ROOT_DIR / "data" / "processed" / "quran.db")
        old = pd.read_sql("select ref, form from units", con)
    except Exception:  # the old base is optional
        pass
    check = {"units": len(u), "words": int((u.part != 1).sum()), "detached_waw": int((u.part == 1).sum()),
             "forms": int(u[~u.basmala].form.nunique()),
             "segments": {s: int(u[~u.basmala][f"seg_{s}"].nunique()) for s in C.SCHEMES},
             "joined_in_corpus": u.attrs["notes"]}
    if old is not None:
        mm = u.merge(old, on="ref", suffixes=("", "_old"))
        diff = mm[(mm.form != mm.form_old) & (mm.part != 1)]
        kept = diff.form.str.endswith(("كَ", "كِ", "تَ", "تُ", "تِ")).sum()
        check["old_base"] = {"same_refs": len(mm) == len(u) == len(old), "form_diffs": int(len(diff)),
                             "diff_person_vowel": int(kept), "diff_other": int(len(diff) - kept)}
    y = u[u.form == "يَقْدِر"]
    check["yaqdir_verses"] = sorted({f"{s}:{a}" for s, a in zip(y.sura, y.aya)}, key=lambda x: tuple(map(int, x.split(":"))))
    res["check"] = check
    done(**{k: v for k, v in check.items() if k != "yaqdir_verses"})

    # --- the author's method, repaired: يقدر ------------------------------------
    done = step("يقدر : paires, familles, matrices", log)
    yq = {}
    for scheme in C.SCHEMES:
        occ = F.occurrences(u, "يَقْدِر", scheme)
        tab = F.compare_all(occ)
        F.null_thresholds(tab, u, scheme, seed=SEED)
        fams, iso = F.families(tab)
        fb, ib = F.families_by_components(tab)
        entry = {"labels": [o.label for o in occ],
                 "families": [[occ[i].label for i in f.members] for f in fams],
                 "isolated": [occ[i].label for i in iso],
                 "old_rule": [[occ[i].label for i in f.members] for f in fb], "old_isolated": [occ[i].label for i in ib]}
        if scheme == "souple":
            mats = []
            for f in fams:
                m = M.build(tab, f.members)
                mats.append({"rows": [o.label for o in m.rows], "kinds": m.kinds,
                             "cells": [[m.cell(r, c) for c in range(len(m.cols))] for r in range(len(m.rows))],
                             "template": M.template(m),
                             "constraints": [c.__dict__ for c in M.constraints(m)]})
            entry["matrices"] = mats
            entry["sim"] = tab.sim.tolist()
            entry["thr"] = tab.thr.tolist()
            entry["types"] = collections.Counter("+".join(r.types) for r in tab.res.values())
        yq[scheme] = entry
    res["yaqdir"] = yq
    done()

    # --- level 5: usage types of whole roots --------------------------------------
    done = step("types d'usage des racines قدر, قلب", log)
    rootres = {}
    for root in ("قدر", "قلب"):
        forms = set(u[(u.root == root) & (~u.basmala)].form)
        occ = F.occurrences(u, forms)
        tab = F.compare_all(occ)
        F.null_thresholds(tab, u, k=200, seed=SEED)
        fams, iso = F.families(tab)
        fb, ib = F.families_by_components(tab)
        fl = []
        for f in fams:
            m = M.build(tab, f.members)
            fl.append({"size": len(f.members), "cohesion": f.cohesion,
                       "forms": collections.Counter(occ[i].els[occ[i].pivot].form for i in f.members).most_common(),
                       "refs": [occ[i].label for i in f.members], "template": M.template(m, min_fill=0.25)})
        rootres[root] = {"occurrences": len(occ), "families": fl, "isolated": [occ[i].label for i in iso],
                         "isolated_forms": collections.Counter(occ[i].els[occ[i].pivot].form for i in iso).most_common(),
                         "old_rule_sizes": [len(f.members) for f in fb]}
    res["roots_usage"] = rootres
    done()

    # --- transformations: minimal variations over the whole Quran -----------------
    done = step("variations minimales (tout le Coran)", log)
    segs = V.load_segments(u)
    types, occ_t = V.segment_types(segs)
    _, mini = V.scan(types)
    ops = V.describe_ops(types, mini)
    sub = V.substitution_table(ops)
    sig = sub[(sub.q < 0.05) & (sub.n >= 2)]
    par = V.paradigms(sig, min_n=2)
    lens = [len(t.els) for t in types]
    bins = np.linspace(0, 1, 6)
    o = ops[ops.op != "O3"]
    h_obs, _ = np.histogram(o.relpos, bins)
    rp = np.concatenate([np.arange(n) / max(n - 1, 1) for n in lens])
    h_base, _ = np.histogram(rp, bins)
    combos = collections.Counter(tuple(sorted(op.kind + (f"-E{op.code}" if op.code is not None else "") for op in v.ops))
                                 for v in mini if len(v.ops) == 2)
    repeated = sorted(((len(v), " ".join(e.form for e in types[k].els), v) for k, v in occ_t.items() if len(v) > 1),
                      key=lambda x: -x[0])
    examples = []
    for v in mini:
        if len(v.ops) == 1 and v.ops[0].kind == "O2":
            examples.append((types[v.a].label, " ".join(e.form for e in types[v.a].els),
                             types[v.b].label, " ".join(e.form for e in types[v.b].els)))
    res["variations"] = {
        "segments": len(segs), "types": len(types), "repeated_types": sum(1 for x in repeated),
        "repeated_occ": sum(x[0] for x in repeated), "top_repeated": [(n, t, r[:5]) for n, t, r in repeated[:12]],
        "minimal_pairs": len(mini), "by_nops": collections.Counter(len(v.ops) for v in mini),
        "ops": ops.op.value_counts().to_dict(), "pos_obs": h_obs.tolist(), "pos_base": h_base.tolist(),
        "last_share": float(o.at_end.mean()), "last_base": len(lens) / sum(lens),
        "combos": combos.most_common(10), "substitutions": sub.head(60).to_dict("records"),
        "n_sub_pairs": len(sub), "n_sig": len(sig), "paradigms": par[:20], "examples": examples[:400],
    }
    sub.to_csv(OUT / "substitutions.csv", index=False, encoding="utf-8-sig")
    ops.to_csv(OUT / "operations.csv", index=False, encoding="utf-8-sig")
    # frame « … كل شيء X »: the preceding letter and the root after
    uu = u[~u.basmala].reset_index(drop=True)
    f_, r_ = list(uu.form), list(uu.root)
    frame = collections.defaultdict(collections.Counter)
    for i in range(1, len(f_) - 2):
        if f_[i] in ("كُلّ", "بِكُلّ") and f_[i + 1] == "شَىْء":
            p = "بِ" if f_[i] == "بِكُلّ" else f_[i - 1]
            frame[p][r_[i + 2] if isinstance(r_[i + 2], str) else f_[i + 2]] += 1
    A = {"قَدِير", "شَهِيد", "وَكِيل", "حَفِيظ", "شَهِيدا", "حَسِيبا", "قَدِيرا", "وَكِيلا", "حَفِيظا", "رَقِيبا", "مُقِيتا"}
    B = {"عَلِيم", "بَصِير", "خَبِير", "مُحِيط", "عَلِيما", "بَصِيرا", "خَبِيرا", "مُحِيطا"}
    within_a = int(sum(n for (a, b), n in zip(sub.key, sub.n) if a in A and b in A and a != b))
    within_b = int(sum(n for (a, b), n in zip(sub.key, sub.n) if a in B and b in B and a != b))
    cross = [(a, b, int(n)) for (a, b), n in zip(sub.key, sub.n) if (a in A and b in B) or (a in B and b in A)]
    res["frame_kull_shay"] = {"frame": {k: dict(v) for k, v in frame.items() if sum(v.values()) >= 5},
                              "within_a": within_a, "within_b": within_b, "cross": cross}
    # آية / آيات and the closing of « لقوم … »
    ay = collections.Counter()
    for i in range(len(f_) - 2):
        f0 = f_[i]
        if f0.startswith("لَ") and ("ايَة" in f0 or "ايَٰت" in f0) and r_[i] == "أيي":
            num = "آية" if "ايَة" in f0 else "آيات"
            nxt = f_[i + 2] if f_[i + 1] == "لِقَوْم" else f_[i + 1] + (" " + f_[i + 2] if f_[i + 1].startswith("لِ") else "")
            ay[(num, nxt)] += 1
    res["ayat_frame"] = [(a, b, n) for (a, b), n in sorted(ay.items(), key=lambda kv: (kv[0][0], -kv[1]))]
    done(minimal=len(mini), sig=len(sig))

    # --- correlations: association fields of roots ---------------------------------
    done = step("champs d'association des racines", log)
    sets = R.segment_sets(u)
    fe = R.fields_exact(sets)
    seen, keep = set(), []
    for sid, g in uu.groupby("seg_souple"):
        k = tuple(g.form)
        if k not in seen:
            seen.add(k)
            keep.append(sid)
    fe2 = R.fields_exact(R.segment_sets(uu[uu.seg_souple.isin(set(keep))]))
    mm = fe.merge(fe2, on="root", suffixes=("", "_dedup"))
    att = R.attraction(sets)
    res["fields"] = {"table": fe.to_dict("records"), "n": len(fe), "share_narrow": float((fe.z < -3).mean()),
                     "share_broad": float((fe.z > 3).mean()), "ratio_mean": float(fe.ratio.mean()),
                     "dedup_corr": float(mm.ratio.corr(mm.ratio_dedup)), "dedup_share_narrow": float((fe2.z < -3).mean())}
    s = att[(att.q < 0.01) & (att.joint >= 8)].copy()
    s["absasym"] = s.asym.abs()
    res["attraction"] = s.sort_values("absasym", ascending=False).head(30).to_dict("records")
    fe.to_csv(OUT / "champs_racines.csv", index=False, encoding="utf-8-sig")
    att[att.q < 0.05].to_csv(OUT / "attraction_racines.csv", index=False, encoding="utf-8-sig")
    done(roots=len(fe))

    # --- morphological transformation ↔ context -------------------------------------
    done = step("transformation morphologique ↔ contexte", log)
    pr = MC.form_profiles(u)
    mc = MC.all_pairs(pr, seed=SEED)
    g = mc.groupby("type").agg(pairs=("cos", "size"), median=("continuity", "median"),
                               q1=("continuity", lambda x: x.quantile(0.25)), q3=("continuity", lambda x: x.quantile(0.75)),
                               changed=("p_lower", lambda x: (x < 0.05).mean())).sort_values("median", ascending=False)
    infl = {"إسناد آخر (شخص، عدد)", "حرف أو ضمير مضاف (E1)", "ضمير متغير (E2)", "ماض ↔ مضارع ↔ أمر"}
    a_ = mc[mc.type.isin(infl)].continuity.dropna()
    b_ = mc[~mc.type.isin(infl)].continuity.dropna()
    auc, p = mann_whitney(a_, b_)
    res["morphctx"] = {"forms": len(pr), "pairs": len(mc), "by_type": g.reset_index().to_dict("records"),
                       "inflection_median": float(a_.median()), "derivation_median": float(b_.median()),
                       "auc": auc, "p": p}
    mc.to_csv(OUT / "transformations_formes.csv", index=False, encoding="utf-8-sig")
    done(pairs=len(mc))

    # --- negation (grammar as a cited source, analysis layer only) -------------------
    done = step("négation", log)
    v = PZ.verb_table(u)
    bg = PZ.by_group(v)
    br = PZ.by_root(v)
    asp = v.groupby("aspect").neg.mean().to_dict()
    qd = v[v.root == "قدر"]
    res["polarity"] = {"verbs": len(v), "rate": float(v.neg.mean()), "aspect": asp,
                       "by_group": bg.reset_index().to_dict("records"),
                       "p0": br.attrs["p0"], "roots": len(br), "sig_high": br[(br.q < 0.05) & (br.rate > br.attrs["p0"])].reset_index().to_dict("records"),
                       "sig_low": br[(br.q < 0.05) & (br.rate < br.attrs["p0"])].reset_index().sort_values("verbs", ascending=False).to_dict("records"),
                       "qdr": qd.groupby(["group", "neg"]).size().unstack(fill_value=0).reset_index().to_dict("records"),
                       "qdr_neg": qd[qd.neg][["ref", "form", "person"]].to_dict("records")}
    br.to_csv(OUT / "negation_racines.csv", encoding="utf-8-sig")
    done()

    # --- حروف: data typology vs received typology ------------------------------------
    done = step("typologie des حروف", log)
    forms, prof, rec, n = H.profiles(u)
    maj = {f: rec[f].most_common(1)[0][0] for f in forms}
    k = len(set(maj.values()))
    cl, S, _ = H.cluster(forms, prof, 12)
    lab = {forms[i]: ci for ci, c in enumerate(cl) for i in c}
    res["huruf"] = {"forms": len(forms), "received_classes": k,
                    "ari": {kk: H.ari([lab2[f] for f in forms], [maj[f] for f in forms])
                            for kk, lab2 in ((kk, {forms[i]: ci for ci, c in enumerate(H.cluster(forms, prof, kk)[0]) for i in c})
                                             for kk in (8, 12, 16))},
                    "clusters": [[(forms[i], maj[forms[i]], n[forms[i]]) for i in sorted(c, key=lambda i: -n[forms[i]])]
                                 for c in sorted(cl, key=len, reverse=True)],
                    "ambiguous": [(f, n[f], rec[f].most_common(5)) for f in sorted(forms, key=lambda f: -n[f])
                                  if rec[f].most_common(1)[0][1] / n[f] < 0.8]}
    done()

    # --- roots of close meaning -----------------------------------------------------
    done = step("قلب / فؤاد / صدر", log)
    cr = CR.compare(sets, ["قلب", "فأد", "صدر"])
    res["close"] = {"occ": cr.attrs["occ"], "table": cr.to_dict("records")}
    done()

    # --- confrontation with the متشابه tradition (Q45) ------------------------------
    done = step("confrontation avec الإسكافي، الكرماني، ابن الزبير", log)
    import run_tradition as RT
    res["tradition"] = RT.compute(u, segs, types, occ_t, mini)
    RT.write_tables(res["tradition"])
    done(pairs=len(res["tradition"]["pairs"]), treated=res["tradition"]["treated"])

    # --- minimal variations on free windows (Q48) ------------------------------------
    done = step("variations à fenêtre libre", log)
    import run_windows as RW
    res["windows"] = RW.compute(res["tradition"], u, types, occ_t, mini)
    RW.write_tables(res["windows"])
    done(windows=res["windows"]["windows"])

    # --- parallel passages and the rhyme of the closings (Q49) ------------------------
    done = step("récits parallèles et rime", log)
    import run_recits as RR
    res["recits"] = RR.compute(res["windows"], res["tradition"], u)
    RR.write_tables(res["recits"])
    done(recits=res["recits"]["recits"])

    # --- order, operators, closing, identity (Q50–Q53) --------------------------------
    done = step("ordre, opérateurs, clôture, identité", log)
    import run_explorations as RX
    ex = RX.compute(res["tradition"], res["windows"], u)
    res.update(ex)
    RX.write_tables(ex)
    done()

    # --- journal -------------------------------------------------------------------
    code_hash = hashlib.sha256(b"".join(p.read_bytes() for p in sorted((Path(__file__).parent / "coranpp2").glob("*.py")))).hexdigest()[:12]
    res["journal"] = {"date": time.strftime("%Y-%m-%d %H:%M"), "seed": SEED, "code": code_hash,
                      "sources": u.attrs["sources"], "steps": log}
    (OUT / "resultats.pkl").write_bytes(pickle.dumps(res))
    (OUT / "journal.json").write_text(json.dumps(res["journal"], ensure_ascii=False, indent=2), encoding="utf-8")
    from coranpp2 import report
    report.build(res, OUT / "rapport.html")
    print("rapport :", OUT / "rapport.html")


if __name__ == "__main__":
    main()

"""Quran or language? (Q44; document: « ال يوجد تفريق واضح بين لغة العرب ولغة القرآن »)

Every control so far compared the Quran with itself shuffled. Here it is compared with other old
Arabic texts: pre-Islamic poetry, Umayyad poetry, narrative prose, hadith, literary prose (OpenITI,
data/raw/openiti_controle).

Those texts have neither vowels nor root annotation, so the Quran is brought down to the same
level: Tanzil text without signs, written words, one function for all. Nothing here uses the
corpus annotation, except the closed list of حروف taken from it, the same for every text. The
numbers therefore differ from those of the previous sections: they are to be read from one column
to the other.

Units: verse (aya), line (بيت), sentence. Distinct units only; a unit of another text sharing a
run of 5 words with the Quran is removed (quotation). Every measure is made on random samples of
the same number of words.
"""

from __future__ import annotations

import collections
import json
import math
import re
from pathlib import Path

import numpy as np

from . import pairs as P
from . import windows as W

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
CTRL = RAW / "openiti_controle"
TANZIL_PLAIN = RAW / "tanzil" / "quran-simple-clean.txt"

GROUPS = {
    "jahili": ("Poésie antéislamique", lambda f: f.startswith(("0001", "0005", "0007", "0011"))),
    "omeyyade": ("Poésie omeyyade", lambda f: f.startswith(("0090", "0110"))),
    "recit": ("Récit (سيرة)", lambda f: f.startswith("0151")),
    "hadith": ("Hadith (موطأ)", lambda f: f.startswith("0179")),
    "adab": ("Prose littéraire", lambda f: f.startswith("0139")),
    "saj": ("Prose rimée (مقامات)", lambda f: f.startswith(("0398", "0516", "0538"))),
}
SAMPLE_WORDS = 50_000

_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")
_UNIFY = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "ء", "ئ": "ء"})
_WORD = re.compile("[ء-ي]+")


def norm(text: str) -> list[str]:
    return _WORD.findall(_MARKS.sub("", text).translate(_UNIFY))


def strip_al(w: str) -> str:
    return w[2:] if w.startswith("ال") and len(w) > 4 else w


# --- reading ------------------------------------------------------------------------------

def _body(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8")
    lines = raw.split("#META#Header#End#", 1)[-1].splitlines()
    return lines


_CLEAN = re.compile(r"PageV\d+P\d+|\bms\d+\b|\[[^\]]*\]|&[lg]t;|\d+")


def read_poetry(path: Path) -> list[list[str]]:
    """One unit per line of verse (lines holding the % marks of OpenITI)."""
    out = []
    for ln in _body(path):
        if "%" not in ln:
            continue
        t = norm(_CLEAN.sub(" ", ln))
        if len(t) >= 4:
            out.append(t)
    return out


def _paragraphs(lines: list[str]) -> list[str]:
    out = []
    for ln in lines:
        ln = ln.rstrip()
        if not ln or ln.startswith("###"):
            continue
        if ln.startswith("~~") and out:
            out[-1] += " " + ln[2:]
        elif ln.startswith("#"):
            out.append(ln.lstrip("# ").lstrip("~"))
    return out


def read_prose(path: Path, start: str | None = None, stop: str | None = None, cut: str = r"[.،؛:؟!]") -> list[list[str]]:
    """One unit per sentence (cut at . ، ؛ : ؟ ! by default); a piece under 4 words joins the
    next; lines of verse inside the prose (marked by …) are left out."""
    lines = _body(path)
    if start:
        i = next(k for k, x in enumerate(lines) if start in x)
        lines = lines[i:]
    if stop:
        j = next((k for k, x in enumerate(lines) if stop in x), len(lines))
        lines = lines[:j]
    out = []
    for para in _paragraphs(lines):
        if "..." in para or ". . ." in para or "%" in para:
            continue
        buf: list[str] = []
        for piece in re.split(cut, _CLEAN.sub(" ", para)):
            buf += norm(piece)
            if len(buf) >= 4:
                out.append(buf)
                buf = []
    return out


def read_quran() -> list[list[str]]:
    out = []
    basmala = norm("بسم الله الرحمن الرحيم")
    for ln in TANZIL_PLAIN.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        s, a, t = ln.split("|", 2)
        w = norm(t)
        if a == "1" and s not in ("1", "9") and w[:4] == basmala:
            w = w[4:]
        if w:
            out.append(w)
    return out


def read_all(cut: str = r"[.،؛:؟!]") -> dict[str, list[list[str]]]:
    res = {"coran": read_quran()}
    files = sorted(p for p in CTRL.iterdir() if not p.name.endswith(".yml"))
    for key, (_, test) in GROUPS.items():
        units = []
        for p in files:
            if not test(p.name):
                continue
            if key in ("jahili", "omeyyade"):
                units += read_poetry(p)
            elif key == "hadith":
                units += read_prose(p, start="2 - وقوت الصلاة", stop="[التذكرة:", cut=cut)
            else:
                units += read_prose(p, cut=cut)
        res[key] = units
    return res


def split_conjunction(units: list[list[str]]) -> list[list[str]]:
    """A written word beginning with و is cut when what remains is itself a word of this text.
    Without annotation some radical و are cut too (وجد when جد exists); the same rule for all."""
    vocab = collections.Counter(w for u in units for w in u)
    out = []
    for u in units:
        v = []
        for w in u:
            if len(w) >= 3 and w[0] == "و" and vocab.get(w[1:], 0) >= 2:
                v += ["و", w[1:]]
            else:
                v.append(w)
        out.append(v)
    return out


def remove_quotations(units, quran, n: int = 5) -> tuple[list, int]:
    grams = {tuple(q[i:i + n]) for q in quran for i in range(len(q) - n + 1)}
    keep, dropped = [], 0
    for u in units:
        if any(tuple(u[i:i + n]) in grams for i in range(len(u) - n + 1)):
            dropped += 1
        else:
            keep.append(u)
    return keep, dropped


def distinct(units):
    seen, out = set(), []
    for u in units:
        t = tuple(u)
        if t not in seen:
            seen.add(t)
            out.append(u)
    return out


def sample(units, rng, words: int = SAMPLE_WORDS):
    order = rng.permutation(len(units))
    out, n = [], 0
    for i in order:
        out.append(units[int(i)])
        n += len(units[int(i)])
        if n >= words:
            break
    return out


def harf_list(units_df) -> set[str]:
    u = units_df[(units_df.kind == "harf") & (~units_df.basmala)]
    out = set()
    for f in u.form.unique():
        out.update(norm(f))
    out.update({"و", "ف", "ب", "ل"})
    return out


# --- measures -----------------------------------------------------------------------------

def _binom_tail(n, k):
    lo = min(k, n - k)
    return min(1.0, 2 * sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2)) for i in range(lo + 1)))


def coord_counts(units, func) -> collections.Counter:
    c = collections.Counter()
    for u in units:
        for i in range(1, len(u) - 1):
            if u[i] == "و" and u[i - 1] not in func and u[i + 1] not in func:
                x, y = strip_al(u[i - 1]), strip_al(u[i + 1])
                if x != y and len(x) > 2 and len(y) > 2:
                    c[(x, y)] += 1
    return c


def coordination(units, func, min_n: int = 3) -> dict:
    c = coord_counts(units, func)
    pairs, done = [], set()
    for (x, y), a in c.items():
        if (x, y) in done:
            continue
        done.update({(x, y), (y, x)})
        b = c.get((y, x), 0)
        if a + b >= min_n:
            pairs.append((x, y, a, b))
    if not pairs:
        return {"pairs": 0, "tokens": 0, "share": 0.0, "null": 0.0, "fixed": 0.0, "null_fixed": 0.0, "excess": 0.0}
    sh, nl, fx, nf, tok = [], [], 0, 0.0, 0
    for x, y, a, b in pairs:
        n = a + b
        tok += n
        sh.append(max(a, b) / n)
        nl.append(sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) - n * math.log(2)) * max(k, n - k) / n
                      for k in range(n + 1)))
        fx += a == 0 or b == 0
        nf += 2 * 0.5 ** n
    return {"pairs": len(pairs), "tokens": tok, "share": float(np.mean(sh)), "null": float(np.mean(nl)),
            "fixed": fx / len(pairs), "null_fixed": nf / len(pairs), "excess": float(np.mean(sh) - np.mean(nl))}


def agreement(a: collections.Counter, b: collections.Counter, min_each: int = 2) -> dict:
    """Couples seen in two texts: do they have the same majority order?"""
    same = diff = 0
    ex = []
    done = set()
    for (x, y) in a:
        if (x, y) in done:
            continue
        done.update({(x, y), (y, x)})
        ax, ay = a.get((x, y), 0), a.get((y, x), 0)
        bx, by = b.get((x, y), 0), b.get((y, x), 0)
        if ax + ay < min_each or bx + by < min_each or ax == ay or bx == by:
            continue
        if (ax > ay) == (bx > by):
            same += 1
            ex.append((x, y) if ax > ay else (y, x))
        else:
            diff += 1
    return {"same": same, "diff": diff, "p": _binom_tail(same + diff, same) if same + diff else 1.0, "examples": ex[:12]}


def fields(units, func, min_seg: int = 15) -> dict:
    from .roots import fields_exact
    sets = [[strip_al(w) for w in u if w not in func and len(w) > 2] for u in units]
    t = fields_exact(sets, min_segments=min_seg)
    if not len(t):
        return {"n": 0, "narrow": 0.0, "broad": 0.0, "ratio": 0.0}
    return {"n": len(t), "narrow": float((t.z < -3).mean()), "broad": float((t.z > 3).mean()), "ratio": float(t.ratio.median())}


def _els(u, func):
    return [P.El(w, strip_al(w), None, "harf" if w in func else "root", False, False, "") for w in u]


def variations(units, func, rng, cap: int = 150, k: int = 10) -> dict:
    """Free-window variations (windows.py) between units sharing a run of 3 words; a run found
    in more than `cap` units is left out, in every text. Place of the change in the unit against
    a word drawn at random in the same two units."""
    idx = collections.defaultdict(set)
    for i, u in enumerate(units):
        for j in range(len(u) - 2):
            idx[tuple(u[j:j + 3])].add(i)
    pairs = set()
    for vs in idx.values():
        if len(vs) > cap:
            continue
        vs = sorted(vs)
        for a in range(len(vs)):
            for b in range(a + 1, len(vs)):
                pairs.add((vs[a], vs[b]))
    els = {}
    cnt = collections.Counter()
    obs = collections.Counter()
    null = collections.Counter()
    touched = set()
    types = {}
    n_win = 0
    ops = collections.Counter()

    def place(i, j, la, lb):
        o = i == 0 or j == 0
        c = i == la - 1 or j == lb - 1
        return "les deux" if o and c else "ouverture" if o else "clôture" if c else "milieu"

    for a, b in sorted(pairs):
        ea = els.setdefault(a, _els(units[a], func))
        eb = els.setdefault(b, _els(units[b], func))
        for w in W.windows(ea, eb, a, b, P):
            g = w.gaps[0]
            n_win += 1
            touched.update({a, b})
            for o in g.ops:
                ops[W.opname(o)] += 1
            if g.a[1] > g.a[0] and g.b[1] > g.b[0]:
                la, lb = len(ea), len(eb)
                pl = place(g.a[1] - 1, g.b[1] - 1, la, lb) if g.a[1] == la or g.b[1] == lb else place(g.a[0], g.b[0], la, lb)
                obs[pl] += 1
                ta = " ".join(units[a][g.a[0]:g.a[1]])
                tb = " ".join(units[b][g.b[0]:g.b[1]])
                types[(min(ta, tb), max(ta, tb), pl)] = pl
                for _ in range(k):
                    null[place(int(rng.integers(la)), int(rng.integers(lb)), la, lb)] += 1
    tot, tn = sum(obs.values()), sum(null.values())
    words = sum(len(u) for u in units)
    res = {"units": len(units), "pairs": len(pairs), "windows": n_win, "per_1000": 1000 * n_win / max(words, 1),
           "touched": len(touched) / max(len(units), 1), "n_place": tot}
    for p_ in ("clôture", "ouverture", "milieu"):
        res[p_] = obs[p_] / max(tot, 1)
        res["null_" + p_] = null[p_] / max(tn, 1)
    res["close_open"] = obs["clôture"] / max(obs["ouverture"], 1)
    # one count per distinct couple of changed texts: a repeated formula weighs once
    tt = collections.Counter(types.values())
    n_t = sum(tt.values())
    res["n_types"] = n_t
    res["t_close"] = tt["clôture"]
    res["t_open"] = tt["ouverture"]
    res["type_clôture"] = tt["clôture"] / max(n_t, 1)
    res["type_ouverture"] = tt["ouverture"] / max(n_t, 1)
    res["type_milieu"] = tt["milieu"] / max(n_t, 1)
    res["type_close_open"] = tt["clôture"] / max(tt["ouverture"], 1)
    return res


def hierarchy(units, func, rng) -> dict:
    from . import ordre as O
    segs = []
    for u in units:
        keys = [strip_al(w) for w in u if w not in func and len(w) > 2]
        segs.append({"keys": keys, "rel": [i / max(len(keys) - 1, 1) for i in range(len(keys))], "verses": [], "sura": 0, "text": ""})
    rows = O.order_table(segs, min_n=5)
    if not rows:
        return {"pairs": 0, "edges": 0, "triads": 0, "cyclic": 0.0, "null": 0.0}
    tr = O.transitivity(rows, rng, n_perm=100)
    return {"pairs": len(rows), "sig_share": tr["edges"] / len(rows), "edges": tr["edges"], "triads": tr["triads"],
            "cyclic": tr["cyclic_share"], "null": tr["null_cyclic_share"], "agree": tr["agree"], "null_agree": tr["null_agree"]}


def closing(units, func, rng, min_n: int = 5, folds: int = 5, alpha: float = 0.5) -> dict:
    """How much does the word before the last one tell about the last one? Bits against the
    frequencies, on held-out units."""
    last = [u[-1] for u in units if len(u) >= 3]
    prev = [u[-2] for u in units if len(u) >= 3]
    cnt = collections.Counter(last)
    keep = [i for i, w in enumerate(last) if cnt[w] >= min_n]
    if len(keep) < 50:
        return {"verses": len(keep), "classes": 0, "entropy": 0.0, "gain": 0.0, "top1": 0.0, "top1_base": 0.0, "share": 0.0}
    order = rng.permutation(keep)
    base_s, cond_s, t1, t0 = [], [], [], []
    for f in range(folds):
        te = order[f::folds]
        tr = [i for i in keep if i not in set(te.tolist())]
        n = collections.Counter(last[i] for i in tr)
        joint = collections.defaultdict(collections.Counter)
        for i in tr:
            joint[prev[i]][last[i]] += 1
        V = len(cnt)
        tot = sum(n.values())
        top0 = n.most_common(1)[0][0] if n else ""
        for i in te:
            i = int(i)
            pb = (n[last[i]] + alpha) / (tot + alpha * V)
            jc = joint.get(prev[i])
            if jc:
                # interpolation with the frequencies
                m = sum(jc.values())
                pc = (jc[last[i]] + pb * 5) / (m + 5)
                guess = jc.most_common(1)[0][0]
            else:
                pc, guess = pb, top0
            base_s.append(math.log2(pb))
            cond_s.append(math.log2(pc))
            t0.append(top0 == last[i])
            t1.append(guess == last[i])
    return {"verses": len(keep), "classes": len({last[i] for i in keep}), "entropy": -float(np.mean(base_s)),
            "gain": float(np.mean(cond_s) - np.mean(base_s)), "share": float((np.mean(cond_s) - np.mean(base_s)) / -np.mean(base_s)),
            "top1": float(np.mean(t1)), "top1_base": float(np.mean(t0))}


def rhyme_key(w: str) -> str:
    """Rhyme of a written word without signs: its last letter and the kind of letter before."""
    if len(w) < 2:
        return w
    prev = w[-2]
    return ("ي/و" if prev in "وي" else "ا" if prev == "ا" else "·") + "+" + w[-1]


def rhyme_continuity(units, rng, shuffles: int = 20) -> dict:
    """Does a unit end like the unit before it? In text order, against the units shuffled."""
    keys = [rhyme_key(u[-1]) for u in units if u]

    def share(k):
        return sum(a == b for a, b in zip(k, k[1:])) / max(len(k) - 1, 1)

    obs = share(keys)
    null = []
    for _ in range(shuffles):
        k = list(keys)
        rng.shuffle(k)
        null.append(share(k))
    return {"obs": obs, "null": float(np.mean(null)), "excess": obs - float(np.mean(null))}


def without_isnad(units):
    """Units without a chain of transmission: no حدثنا… and fewer than two عن."""
    marks = {"حدثنا", "حدثني", "اخبرنا", "اخبرني", "نا"}
    return [u for u in units if not (marks & set(u)) and u.count("عن") < 2]


def rechunk(units, size: int = 14):
    """Negative control: the text cut every `size` words, whatever its units."""
    words = [w for u in units for w in u]
    return [words[i:i + size] for i in range(0, len(words) - size + 1, size)]


def written_operators(units, func, rng, min_seg: int = 4, splits: int = 6) -> dict:
    """The transformation test of section 16 without annotation: written operators only
    (X → الX, X → Xهم, X → Xه). The same control, a world of pure rule."""
    from . import foncteur as Fo
    ctx = collections.defaultdict(list)
    for u in units:
        keys = collections.Counter(strip_al(w) for w in u if w not in func and len(w) > 2)
        hs = collections.Counter(w for w in u if w in func)
        for w in set(u):
            if w in func or len(w) <= 2:
                continue
            c = keys.copy()
            c.pop(strip_al(w), None)
            ctx[w].append((c, hs))
    prof = {}
    for w, c in ctx.items():
        if len(c) >= min_seg:
            prof[(w, w)] = {"root": w, "form": w, "n": len(c), "ctx": c}
    ops = collections.defaultdict(list)
    for (w, _), p in prof.items():
        if len(w) < 3:
            continue
        for name, g_ in (("X → الX", "ال" + w), ("X → Xهم", w + "هم"), ("X → Xه", w + "ه")):
            q = prof.get((g_, g_))
            if q is not None:
                ops[name].append((p, q))
    real = Fo.own_vs_common(prof, rng, which=1, splits=splits, ops=ops)
    rule = {}
    deals = [Fo.own_vs_common(prof, rng, which=1, splits=3, ops=ops, world_of_rule=True) for _ in range(4)]
    for r in deals[0] if deals else []:
        s = [next(x for x in d if x["op"] == r["op"]) for d in deals]
        w_, b_ = np.mean([x["within"] for x in s]), np.mean([x["between"] for x in s])
        rule[r["op"]] = float(b_ / w_) if w_ > 0 else 0.0
    return {r["op"]: {"roots": r["roots"], "within": r["within"], "between": r["between"], "common": r["common"], "rule": rule.get(r["op"], 0.0)} for r in real}


# --- all ----------------------------------------------------------------------------------

def _mean_draws(ds: list[dict]) -> dict:
    out = {}
    for k in ds[0]:
        v = [d[k] for d in ds]
        if isinstance(v[0], (int, float, np.floating)):
            out[k] = float(np.mean(v))
            out[k + "_lo"], out[k + "_hi"] = float(np.min(v)), float(np.max(v))
    return out


def analyse(units_df, rng, draws: int = 5) -> dict:
    func = harf_list(units_df)
    raw = read_all()
    quran = raw["coran"]
    data, info = {}, {}
    for key, u in raw.items():
        n_raw = len(u)
        dropped = 0
        if key != "coran":
            u, dropped = remove_quotations(u, quran)
        d = distinct(u)
        s = split_conjunction(d)
        data[key] = s
        info[key] = {"name": "Coran" if key == "coran" else GROUPS[key][0], "units_raw": n_raw, "quotes": dropped, "units": len(s),
                     "words": sum(len(x) for x in s), "repeat": 1 - len(d) / max(n_raw - dropped, 1),
                     "mean_len": float(np.mean([len(x) for x in s]))}
    res = {"info": info, "sample_words": SAMPLE_WORDS, "measures": {}}
    res["rhyme"] = {k: rhyme_continuity(u, rng) for k, u in raw.items()}
    for key, u in data.items():
        co, fi, va, hi, cl, wo = [], [], [], [], [], []
        for d_ in range(draws):
            sm = sample(u, rng)
            co.append(coordination(sm, func))
            fi.append(fields(sm, func))
            hi.append(hierarchy(sm, func, rng))
            cl.append(closing(sm, func, rng))
            va.append(variations(sm, func, rng))
        wo = written_operators(sample(u, rng), func, rng)
        res["measures"][key] = {"coordination": _mean_draws(co), "fields": _mean_draws(fi), "variations": _mean_draws(va),
                                "hierarchy": _mean_draws(hi), "closing": _mean_draws(cl), "operators": wo}
    # robustness of the place of the change: no isnad, longer sentences, arbitrary chunks
    long_raw = read_all(cut=r"[.؛؟!]")
    variants = {}

    def run(name, base, us):
        vs = []
        cl_ = []
        for _ in range(5):
            sm = sample(us, rng)
            vs.append(variations(sm, func, rng))
            cl_.append(closing(sm, func, rng))
        variants[name] = {"base": base, "variations": _mean_draws(vs), "closing": _mean_draws(cl_),
                          "words": sum(len(u) for u in us)}

    for k in ("recit", "hadith"):
        run(k + "_sans_isnad", k, without_isnad(data[k]))
    for k in ("recit", "hadith", "adab"):
        u_, _ = remove_quotations(long_raw[k], quran)
        run(k + "_phrases_longues", k, split_conjunction(distinct(u_)))
    for k in data:
        run(k + "_troncons", k, rechunk(data[k]))
    res["variants"] = variants
    # a real unit boundary against the same text cut at arbitrary places
    res["against_chunks"] = {}
    for k in data:
        v, c = res["measures"][k]["variations"], variants[k + "_troncons"]["variations"]
        res["against_chunks"][k] = {
            "close": v["clôture"], "open": v["ouverture"], "chunk_close": c["clôture"], "chunk_open": c["ouverture"],
            "d_close": v["clôture"] - c["clôture"], "d_open": v["ouverture"] - c["ouverture"],
            "d_close_type": v["type_clôture"] - c["type_clôture"], "d_open_type": v["type_ouverture"] - c["type_ouverture"],
            # the extreme differences between draws give a range
            "d_close_lo": v["clôture_lo"] - c["clôture_hi"], "d_close_hi": v["clôture_hi"] - c["clôture_lo"],
            "d_open_lo": v["ouverture_lo"] - c["ouverture_hi"], "d_open_hi": v["ouverture_hi"] - c["ouverture_lo"],
            "n": v["n_place"], "n_types": v["n_types"]}
    # the order of couples: inherited from the language?
    cq = coord_counts(data["coran"], func)
    res["agreement"] = {k: agreement(cq, coord_counts(data[k], func)) for k in GROUPS}
    fixed_q = {}
    for (x, y), a in cq.items():
        if a >= 4 and cq.get((y, x), 0) == 0:
            fixed_q[(x, y)] = a
    table = []
    cs = {k: coord_counts(data[k], func) for k in GROUPS}
    for (x, y), a in sorted(fixed_q.items(), key=lambda kv: -kv[1])[:20]:
        table.append({"x": x, "y": y, "n": a, "others": {k: (cs[k].get((x, y), 0), cs[k].get((y, x), 0)) for k in GROUPS}})
    res["fixed_elsewhere"] = table
    return res


def rhyme_dose(window_rows, units, rng) -> dict:
    """Inside the Quran: do the most rhymed suras have the most dominant closing? Each window
    variation gets the mean rhyme share of its two suras (share of the verses of a sura on its
    most frequent rhyme); three equal groups. Permutation of the labels."""
    from . import recits as RC
    from .tradition import permutation_p
    vr = RC.verse_rhymes(units)
    sr = RC.sura_rhymes(vr)
    share = {s_: c.most_common(1)[0][1] / sum(c.values()) for s_, c in sr.items()}
    rows = [r for r in window_rows if r.get("position") in ("clôture", "ouverture", "milieu")]
    x = np.array([(share[int(r["a"].split(":")[0])] + share[int(r["b"].split(":")[0])]) / 2 for r in rows])
    cuts = np.quantile(x, [1 / 3, 2 / 3])
    labels = ["faible" if v <= cuts[0] else "moyenne" if v <= cuts[1] else "forte" for v in x]
    out = []
    for lab in ("faible", "moyenne", "forte"):
        sub = [r for r, l in zip(rows, labels) if l == lab]
        c = collections.Counter(r["position"] for r in sub)
        out.append({"label": lab, "n": len(sub), "close": c["clôture"] / len(sub), "open": c["ouverture"] / len(sub), "mid": c["milieu"] / len(sub),
                    "low": float(x[[i for i, l in enumerate(labels) if l == lab]].min()), "high": float(x[[i for i, l in enumerate(labels) if l == lab]].max())})
    g, p_ = permutation_p(labels, [r["position"] == "clôture" for r in rows], rng, k=1000)
    return {"groups": out, "g2": g, "p": p_}

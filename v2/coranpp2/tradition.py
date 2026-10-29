"""Confrontation with the متشابه اللفظي tradition (Q45).

Three works from OpenITI 2025.1.9 (data/raw/openiti, read only):
  الإسكافي درة التنزيل (d. 420), الكرماني أسرار التكرار / البرهان (d. 505),
  ابن الزبير الغرناطي ملاك التأويل (d. 708).

Pipeline (each step is a plain function, nothing is guessed from memory):
  1. read the OpenITI file, join continuation lines, drop page and manuscript markers;
  2. cut it into entries (a sura header, a numbered item, «الآية …» or «مسألة …» opens one);
  3. take the quotations (each book has its own quotation mark), split them at ellipses;
  4. locate each fragment in the Uthmani text with a consonant key (alif and hamza
     carriers dropped, ى = ي, ة = ه) at word boundaries; a fragment found in several
     verses is kept only if the suras named in its entry leave a single verse;
  5. two verses located in the same entry are «rapprochés» when their texts resemble
     each other (a common run of units, see `resemble`), otherwise the second verse is
     an argument, not a parallel.

The comparison with the minimal variations is in `compare_with_variations`.
"""

from __future__ import annotations

import collections
import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import corpus as C
from . import text as T

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
OPENITI = RAW / "openiti"
KFGQPC_HAFS = RAW / "kfgqpc" / "hafs" / "hafsData_v18.json"

BOOKS = {
    "iskafi": dict(file="0420IbnCabdAllahKhatibIskafi.DurratTanzil.Shamela0001340-ara1",
                   author="الخطيب الإسكافي", title="درة التنزيل وغرة التأويل", died=420,
                   quote=re.compile(r"\(([^()]+)\)")),
    "kirmani": dict(file="0505IbnHamzaTajQurraKirmani.AsrarTikrar.Shamela0003580-ara1",
                    author="الكرماني", title="أسرار التكرار في القرآن (البرهان في توجيه متشابه القرآن)",
                    died=505, quote=re.compile(r"\{([^{}]+)\}")),
    "zubayr": dict(file="0708IbnIbrahimAbuJacfarGharnati.MalakTawilQatic.Shamela0001419-ara1",
                   author="ابن الزبير الغرناطي", title="ملاك التأويل القاطع بذوي الإلحاد والتعطيل",
                   died=708, quote=re.compile(r'"([^"]+)"')),
}

# --- consonant key ------------------------------------------------------------------

_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـࣰ-ࣿ]")
_DROP = str.maketrans("", "", "اأإآٱءؤئ")
_UNIFY = str.maketrans({"ى": "ي", "ة": "ه"})
_NONLETTER = re.compile(r"[^ء-ي]")


def key(word: str, loose: bool = False) -> str:
    """Consonant key shared by the Uthmani spelling and the common (إملائي) spelling of
    the quotations: marks removed, alif and hamza carriers removed, ى → ي, ة → ه, the
    article's lam written once before a lam (ٱلَّيْل / الليل).
    The loose key also drops و and ي (السموٰت / السماوات, النبيّـۧن / النبيين) and reads
    ة as ت (نعمت / نعمة). Used only to locate quotations, never to compare forms."""
    w = _MARKS.sub("", word)
    if loose:
        w = w.replace("ة", "ت").replace("و", "").replace("ي", "").replace("ى", "")
    w = _NONLETTER.sub("", w.translate(_UNIFY).translate(_DROP))
    return w[1:] if w.startswith("لل") else w


# --- sura names (read from the KFGQPC Hafs file) --------------------------------------

# Older names used by the three authors for some suras (not in the KFGQPC file).
OLD_NAMES = {"براءة": 9, "بني إسرائيل": 17, "سبحان": 17, "الملائكة": 35, "المؤمن": 40,
             "حم السجدة": 41, "السجدة حم": 41, "حم عسق": 42, "القتال": 47, "اقتربت": 54,
             "الدهر": 76, "هل أتى": 76, "أم القرآن": 1, "الحمد": 1, "تبارك": 67, "ن": 68,
             "عم": 78, "الطلاق": 65, "التحريم": 66}


def _plain(s: str) -> str:
    return _MARKS.sub("", s).replace("ٱ", "ا").strip()


def sura_names() -> dict[str, int]:
    rows = json.loads(KFGQPC_HAFS.read_text(encoding="utf-8"))
    names: dict[str, int] = {}
    for r in rows:
        n = _plain(r["sora_name_ar"])
        names[n] = r["sora"]
        names[n.replace("أ", "ا").replace("إ", "ا")] = r["sora"]
    for k, v in OLD_NAMES.items():
        names[k] = v
    return names


# --- OpenITI reading ----------------------------------------------------------------

_PAGE = re.compile(r"^#\s*PageV\d+P\d+\s*$")
_MS = re.compile(r"\bms\d+\b")
_FOLIO = re.compile(r"\d+/[أب]")


def paragraphs(book: str) -> list[str]:
    """Paragraphs of the book (continuation lines «~~» joined), header lines kept with
    their «###» mark, page and manuscript markers removed."""
    raw = (OPENITI / BOOKS[book]["file"]).read_text(encoding="utf-8")
    body = raw.split("#META#Header#End#", 1)[-1]
    out: list[str] = []
    for line in body.splitlines():
        line = line.rstrip()
        if not line or _PAGE.match(line) or line.startswith("######OpenITI"):
            continue
        line = _FOLIO.sub("", _MS.sub("", line))
        if line.startswith("~~") and out:
            out[-1] += " " + line[2:].strip()
        elif line.startswith("#"):
            out.append(line)
    return out


_ENTRY = re.compile(r"^(?:###\s*\|\s*|#\s*)(?:\d+\s*-|\d+\s+الآية|الآية\s|المسألة\s|مسألة|سورة\s|قوله\s+تعالى)")
_SURA_HEAD = re.compile(r"^(?:###\s*\|\s*|#\s*)سورة\s+([^\d:،.]+)")


@dataclass
class Entry:
    book: str
    n: int
    sura: int | None             # sura of the section the entry belongs to
    text: str
    named: set[int] = field(default_factory=set)   # suras named inside the entry


def entries(book: str, names: dict[str, int]) -> list[Entry]:
    out: list[Entry] = []
    cur_sura = None
    buf: list[str] = []

    def flush():
        if buf:
            txt = " ".join(re.sub(r"^#+\s*\|?\s*", "", p) for p in buf)
            out.append(Entry(book, len(out), cur_sura, txt, named_suras(txt, names)))
            buf.clear()

    for p in paragraphs(book):
        m = _SURA_HEAD.match(p)
        if m:
            s = _lookup_sura(m.group(1), names)
            if s is not None:
                flush()
                cur_sura = s
                continue
        if p.startswith("###") or _ENTRY.match(p):
            flush()
        buf.append(p)
    flush()
    return out


def _lookup_sura(s: str, names: dict[str, int]) -> int | None:
    s = re.sub(r"(عليه|عليها|عليهم)\s+السلام.*", "", s).strip(" .،:")
    for cand in (s, " ".join(s.split()[:2]), s.split()[0] if s.split() else s):
        if cand in names:
            return names[cand]
        c2 = cand.replace("أ", "ا").replace("إ", "ا")
        if c2 in names:
            return names[c2]
    return None


def named_suras(txt: str, names: dict[str, int]) -> set[int]:
    """Suras named in the text: «سورة X», «في X», «وفي X» followed by a sura name."""
    found: set[int] = set()
    for m in re.finditer(r"(?:سورة|سوره|في|فى|وفي|وفى)\s+((?:\S+\s+){0,1}\S+)", txt):
        words = m.group(1).strip(" .،:()").split()
        for k in (2, 1):
            cand = " ".join(words[:k]).strip(" .،:()0123456789")
            s = names.get(cand) or names.get(cand.replace("أ", "ا").replace("إ", "ا"))
            if s and not (k == 1 and cand in ("ن",)):
                found.add(s)
                break
    return found


# --- Quran index ------------------------------------------------------------------

@dataclass
class Stream:
    text: str                         # concatenated keys of all words
    start_word: dict[int, int]        # char offset -> word index (word start, or after و/ف)
    end_word: dict[int, int]          # char offset just after a word -> word index


@dataclass
class QIndex:
    strict: Stream
    loose: Stream
    words: list[tuple[int, int, int]]  # (sura, aya, pos)


def _stream(ws, loose: bool) -> Stream:
    parts, start, end = [], {}, {}
    off = 0
    for i, w in enumerate(ws):
        k = key(w.raw, loose)
        start[off] = i
        if len(k) > 2 and k[0] in "وف":   # quotation leaving out an attached و / ف
            start[off + 1] = i
        off += len(k)
        end[off] = i
        parts.append(k)
    return Stream("".join(parts), start, end)


def quran_index() -> QIndex:
    ws = [w for w in C.read_tanzil() if w.aya > 0]
    return QIndex(_stream(ws, False), _stream(ws, True), [(w.sura, w.aya, w.pos) for w in ws])


def _find(st: Stream, k: str) -> list[tuple[int, int]]:
    hits = []
    i = st.text.find(k)
    while i >= 0:
        j = i + len(k)
        if i in st.start_word and j in st.end_word:
            hits.append((st.start_word[i], st.end_word[j]))
        i = st.text.find(k, i + 1)
    return hits


def find(q: QIndex, words: list[str]) -> tuple[list[tuple[int, int]], bool]:
    """Word spans (first, last word index) where the fragment occurs at word bounds;
    strict key first, loose key when the strict one finds nothing. Returns (hits, loose)."""
    hits = _find(q.strict, "".join(key(w) for w in words))
    if hits:
        return hits, False
    k = "".join(key(w, True) for w in words)
    return (_find(q.loose, k), True) if len(k) >= 3 else ([], True)


# --- quotations ---------------------------------------------------------------------

_SPLIT = re.compile(r"\.{2,}|…|\*|\s-\s")
_CLEAN = re.compile(r"[\d٠-٩.,،؛:!؟?«»\"'\[\]{}()\-–_/]")


@dataclass
class Fragment:
    entry: int
    text: str
    hits: list[tuple[int, int]]
    verse: tuple[int, int] | None = None     # located verse
    span: tuple[int, int] | None = None      # word span in the index
    status: str = ""                         # unique | context | multiple | parallel | ambiguous | absent | short
    loose: bool = False                      # located with the loose key
    multi: list = field(default_factory=list)  # «multiple»: [(verse, span)] of a phrase quoted once for 2–3 verses

    def places(self) -> list:
        return [(self.verse, self.span)] if self.verse else self.multi


def fragments(book: str, e: Entry, q: QIndex, names: dict[str, int], min_letters: int = 3) -> list[Fragment]:
    out = []
    for m in BOOKS[book]["quote"].finditer(e.text):
        for piece in _SPLIT.split(m.group(1)):
            t = " ".join(_CLEAN.sub(" ", piece).split())
            if not t or t in names or t in ("الآية", "الآيات", "الآيتين", "إلى آخر الآية"):
                continue
            if len("".join(key(w) for w in t.split())) < min_letters:
                out.append(Fragment(e.n, t, [], status="short"))
                continue
            hits, loose = find(q, t.split())
            f = Fragment(e.n, t, hits, loose=loose)
            verses = {q.words[h[0]][:2] for h in hits}
            if not hits:
                f.status = "absent"
            elif len(verses) == 1:
                f.status = "unique"
            else:
                ctx = ({e.sura} if e.sura else set()) | e.named
                inside = [h for h in hits if q.words[h[0]][0] in ctx]
                vin = {q.words[h[0]][:2] for h in inside}
                if len(vin) == 1:
                    f.status, hits = "context", inside
                elif 2 <= len(vin) <= 3 and len(t.split()) >= 2:
                    # the same phrase stands in 2–3 verses of the suras named: it points at all of them
                    f.status = "multiple"
                    first = {}
                    for h in inside:
                        first.setdefault(q.words[h[0]][:2], h)
                    f.multi = sorted(first.items())
                else:
                    f.status = "ambiguous"
            if f.status in ("unique", "context"):
                f.span = hits[0]
                f.verse = q.words[hits[0][0]][:2]
            out.append(f)
    return out


def extract(book: str, q: QIndex | None = None, names: dict[str, int] | None = None, vf=None):
    """Entries and fragments of a book. With `vf` (verse -> forms), an ambiguous fragment
    is settled when exactly one of its verses is a parallel (`resemble`) of a verse
    already located in the same entry (status «parallel»)."""
    names = names or sura_names()
    q = q or quran_index()
    ents = entries(book, names)
    frs = [f for e in ents for f in fragments(book, e, q, names)]
    if vf is not None:
        located = collections.defaultdict(set)
        for f in frs:
            for v, _ in f.places():
                located[f.entry].add(v)
        for f in frs:
            if f.status != "ambiguous":
                continue
            e = ents[f.entry]
            ctx = ({e.sura} if e.sura else set()) | e.named
            hv = {q.words[h[0]][:2]: h for h in f.hits}
            inside = {v: h for v, h in hv.items() if v[0] in ctx} or hv
            ok = [v for v in inside if any(v != w and resemble(vf[v], vf[w]) for w in located[f.entry])]
            if len(ok) == 1:
                f.status, f.verse, f.span = "parallel", ok[0], inside[ok[0]]
    return ents, frs


# --- cited pairs ----------------------------------------------------------------------

Verse = tuple[int, int]


@dataclass
class CitedPair:
    book: str
    entry: int
    a: Verse
    b: Verse
    frags_a: list    # [(text, word span in `QIndex.words`)] quoted for each verse in the entry
    frags_b: list


def cited_pairs(book: str, frs: list[Fragment]) -> list[CitedPair]:
    """Every pair of distinct verses located in the same entry (before the resemblance
    filter), with all the fragments quoted for each of them."""
    by_entry: dict[int, dict[Verse, list]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in frs:
        for v, span in f.places():
            by_entry[f.entry][v].append((f.text, span))
    out = []
    for n, vs in by_entry.items():
        keys = sorted(vs)
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                out.append(CitedPair(book, n, keys[i], keys[j], vs[keys[i]], vs[keys[j]]))
    return out


def verse_forms(units) -> dict[Verse, list[str]]:
    u = units[~units.basmala]
    return {(s, a): list(g.form) for (s, a), g in u.groupby(["sura", "aya"], sort=False)}


def longest_run(x: list[str], y: list[str]) -> int:
    """Longest common run of consecutive units (forms)."""
    best = 0
    prev = [0] * (len(y) + 1)
    for i in range(1, len(x) + 1):
        cur = [0] * (len(y) + 1)
        xi = x[i - 1]
        for j in range(1, len(y) + 1):
            if xi == y[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best


def resemble(x: list[str], y: list[str], min_run: int = 3) -> bool:
    """Two verses are parallels (متشابهان) when they share a run of at least `min_run`
    consecutive units. The threshold is checked against random verse pairs
    (see `run_null`)."""
    return longest_run(x, y) >= min_run


def run_null(vf: dict[Verse, list[str]], pairs: list[tuple[Verse, Verse]], rng, k: int = 20000) -> dict[int, float]:
    """Share of random verse pairs reaching each run length; the random pairs keep the
    two suras of a cited pair (same lengths and vocabulary on average)."""
    by_sura = collections.defaultdict(list)
    for v in vf:
        by_sura[v[0]].append(v)
    runs = collections.Counter()
    for _ in range(k):
        a, b = pairs[rng.integers(len(pairs))]
        va = by_sura[a[0]][rng.integers(len(by_sura[a[0]]))]
        vb = by_sura[b[0]][rng.integers(len(by_sura[b[0]]))]
        if va == vb:
            continue
        runs[min(longest_run(vf[va], vf[vb]), 10)] += 1
    tot = sum(runs.values())
    return {r: sum(c for rr, c in runs.items() if rr >= r) / tot for r in range(1, 11)}


# --- comparison with the minimal variations -------------------------------------------

@dataclass
class Match:
    pair: tuple[Verse, Verse]
    books: set[str]
    status: str          # repetition | minimal | near | distant
    best_ops: int        # fewest operations between a segment of a and a segment of b
    best_share: float
    ops: str             # operation codes of the best segment pair


def opname(o) -> str:
    return o.kind if o.code is None else f"{o.kind}-E{o.code}"


def segment_index(segs, types_key: dict[tuple, int]):
    """verse -> list of (segment, type id, words (s, a, w) of the segment)."""
    out = collections.defaultdict(list)
    for s in segs:
        v = tuple(int(x) for x in s.label.split(":"))
        words = {tuple(int(re.match(r"\d+", x).group()) for x in e.ref.split(":")[:3]) for e in s.els}
        out[v].append((s, types_key[tuple(e.form for e in s.els)], words))
    return out


def classify(pair, books, seg_by_verse, minimal: dict[tuple[int, int], object], P, max_len_diff: int = 40,
             words_a: set | None = None, words_b: set | None = None) -> Match:
    """Compare the segments of the two verses; when the quoted words are known, only the
    segments holding them (the passage the author compares)."""
    a, b = pair

    def keep(lst, words):
        sel = [x for x in lst if words and x[2] & words]
        return sel or lst

    best = (99, 0.0, "")
    status = "distant"
    # a minimal variation between the passages comes first, an identical segment next (the
    # authors often quote a common segment to point at the place of the difference)
    best_min, repeated = None, False
    for sa, ta, _ in keep(seg_by_verse.get(a, []), words_a):
        for sb, tb, _ in keep(seg_by_verse.get(b, []), words_b):
            if ta == tb:
                repeated = True
                continue
            k = (min(ta, tb), max(ta, tb))
            if k in minimal:
                ops = minimal[k].ops
                if best_min is None or len(ops) < best_min[0]:
                    best_min = (len(ops), minimal[k].res.common / max(len(sa.els), len(sb.els)),
                                " ".join(opname(o) for o in ops))
                continue
            if abs(len(sa.els) - len(sb.els)) > max_len_diff:
                continue
            res = P.compare(sa.els, sb.els, None)
            n = len(res.ops)
            share = res.common / max(len(sa.els), len(sb.els))
            if res.common >= 2 and (n, -share) < (best[0], -best[1]):
                best = (n, share, " ".join(opname(o) for o in res.ops))
    if best_min is not None:
        return Match(pair, books, "minimal", *best_min)
    if repeated:   # best_ops: the closest non-identical segments, 0 when every segment is repeated
        return Match(pair, books, "repetition", 0 if best[0] == 99 else best[0], 1.0, best[2])
    if best[0] <= 4:
        status = "near"
    return Match(pair, books, status, best[0], best[1], best[2])


# --- full analysis --------------------------------------------------------------------

def _wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return c - h, c + h


def _g2_table(labels: list[str], y: list[bool]) -> float:
    n, tot1 = len(y), sum(y)
    k = collections.Counter(l for l, t in zip(labels, y) if t)
    g = 0.0
    for lab, n_l in collections.Counter(labels).items():
        for obs, exp in ((k[lab], n_l * tot1 / n), (n_l - k[lab], n_l * (n - tot1) / n)):
            if obs > 0:
                g += 2 * obs * math.log(obs / exp)
    return g


def permutation_p(labels: list[str], y: list[bool], rng, k: int = 2000) -> tuple[float, float]:
    """G² of the label × treated table and its p-value against k random relabellings."""
    g = _g2_table(labels, y)
    yy = list(y)
    ge = 0
    for _ in range(k):
        rng.shuffle(yy)
        if _g2_table(labels, yy) >= g - 1e-9:
            ge += 1
    return g, (ge + 1) / (k + 1)


def variation_category(var, A, B) -> str:
    """One label per minimal variation, from its operations (codes of SPEC §2.11)."""
    cats = []
    for o in var.ops:
        if o.kind == "O1":
            side, pos = (A, o.a) if o.a else (B, o.b)
            cats.append("ajout d'un حرف" if all(side[p].kind == "harf" for p in pos) else "ajout d'un mot plein")
        elif o.kind == "O2":
            if o.code in (1, 2):
                cats.append("lettre collée ou pronom")
            elif o.code == 3:
                cats.append("même racine, autre forme")
            else:
                a, b = A[o.a[0]], B[o.b[0]]
                cats.append("حرف contre حرف" if a.kind == "harf" and b.kind == "harf" else "autre mot")
        elif o.kind == "O3":
            cats.append("inversion")
        else:
            cats.append("autre")
    cats = sorted(set(cats))
    return cats[0] if len(cats) == 1 else "deux opérations différentes"


def _verse(ref: str) -> Verse:
    s, a = ref.split(":")[:2]
    return int(s), int(a)


def analyse(units, segs, types, occ, mini, rng, P, books=None) -> dict:
    books = books or list(BOOKS)
    names, q, vf = sura_names(), quran_index(), verse_forms(units)
    u = units[~units.basmala]
    vels = {(s, a): P.els_from(g) for (s, a), g in u.groupby(["sura", "aya"], sort=False)}

    per_book, cited = {}, []
    for b in books:
        ents, frs = extract(b, q, names, vf)
        st = collections.Counter(f.status for f in frs)
        cp = cited_pairs(b, frs)
        cited += cp
        per_book[b] = {"entries": len(ents), "fragments": len(frs), "status": dict(st),
                       "located": sum(st[k] for k in ("unique", "context", "parallel", "multiple")),
                       "cited_pairs": len(cp)}
    null = run_null(vf, [(c.a, c.b) for c in cited], rng)
    obs = collections.Counter(min(longest_run(vf[c.a], vf[c.b]), 10) for c in cited)
    tot = sum(obs.values())
    calib = [(r, sum(v for k, v in obs.items() if k >= r) / tot, null[r]) for r in range(1, 9)]

    # units of each Tanzil word, to compare the quoted passages themselves
    all_els = P.els_from(u)
    word_els = collections.defaultdict(list)
    for (s, a, w), el in zip(zip(u.sura, u.aya, u.word), all_els):
        word_els[(s, a, w)].append(el)

    def span_els(span):
        return [el for i in range(span[0], span[1] + 1) for el in word_els[q.words[i]]]

    par: dict[tuple[Verse, Verse], set[str]] = collections.defaultdict(set)
    frag_of: dict[tuple[Verse, Verse], tuple] = {}
    cited_set: dict[tuple[Verse, Verse], set[str]] = collections.defaultdict(set)
    for c in cited:
        cited_set[(c.a, c.b)].add(c.book)
        if not resemble(vf[c.a], vf[c.b]):
            continue
        par[(c.a, c.b)].add(c.book)
        # the closest pair of quoted passages that differ (comparable: ≥ 60 % shared, as in the
        # scan); an identical pair (0) only when no comparable pair differs — authors quote the
        # common words to point at the place, then the words that differ
        rank = lambda fo: (fo is None, fo == 0, fo or 0)  # noqa: E731
        for ta, spa in c.frags_a:
            for tb, spb in c.frags_b:
                ea, eb = span_els(spa), span_els(spb)
                fo = None
                if len(ea) >= 2 and len(eb) >= 2:
                    res = P.compare(ea, eb, None)
                    if res.common >= max(2, 0.6 * max(len(ea), len(eb))):
                        fo = len(res.ops)
                cur = frag_of.get((c.a, c.b))
                if cur is None or rank(fo) < rank(cur[2]) \
                        or (fo is None and cur[2] is None and len(ta) + len(tb) > len(cur[0]) + len(cur[1])):
                    frag_of[(c.a, c.b)] = (ta, tb, fo, spa, spb)
    for b in books:
        per_book[b]["parallels"] = sum(b in v for v in par.values())

    tk = {tuple(e.form for e in s.els): i for i, s in enumerate(types)}
    minimal = {(min(m.a, m.b), max(m.a, m.b)): m for m in mini}
    sbv = segment_index(segs, tk)
    rows = []
    for p, bk in par.items():
        fa, fb, fo, spa, spb = frag_of[p]
        m = classify(p, bk, sbv, minimal, P, words_a={q.words[i] for i in range(spa[0], spa[1] + 1)},
                     words_b={q.words[i] for i in range(spb[0], spb[1] + 1)})
        vops = len(P.compare(vels[p[0]], vels[p[1]], None).ops)
        if m.status == "minimal":
            status = "variation minimale retrouvée"
        elif fo is not None and 1 <= fo <= 2:
            status = "minimale dans le passage cité"
        elif m.status == "repetition" or fo == 0:
            status = "répétition exacte"
        elif m.best_ops <= 2:
            status = "insertion longue"
        else:
            status = "plus de deux opérations"
        rows.append({"a": f"{p[0][0]}:{p[0][1]}", "b": f"{p[1][0]}:{p[1][1]}", "books": " ".join(sorted(bk)),
                     "n_books": len(bk), "status": status, "run": longest_run(vf[p[0]], vf[p[1]]),
                     "frag_ops": fo, "seg_ops": m.best_ops,
                     "share": round(m.best_share, 2), "ops": m.ops, "verse_ops": vops,
                     "same_sura": p[0][0] == p[1][0], "frag_a": fa, "frag_b": fb,
                     "text_a": " ".join(e.form for e in span_els(spa)), "text_b": " ".join(e.form for e in span_els(spb)),
                     "words_a": [q.words[i][2] for i in range(spa[0], spa[1] + 1) if q.words[i][:2] == p[0]],
                     "words_b": [q.words[i][2] for i in range(spb[0], spb[1] + 1) if q.words[i][:2] == p[1]]})

    # reverse direction: which minimal variations does the tradition treat?
    vrows = []
    for (a, b), m in minimal.items():
        va, vb = [_verse(r) for r in occ[a]], [_verse(r) for r in occ[b]]
        vp = {(min(x, y), max(x, y)) for x in va for y in vb if x != y}
        treated = sorted({bk for p in vp for bk in cited_set.get(p, ())})
        A, B = types[a].els, types[b].els
        at_end = any((max(o.a) == len(A) - 1 if o.a else False) or (max(o.b) == len(B) - 1 if o.b else False)
                     for o in m.ops)
        rep = len(vp)
        vrows.append({"a": " ".join(e.form for e in A), "b": " ".join(e.form for e in B),
                      "refs_a": " ".join(occ[a][:4]), "refs_b": " ".join(occ[b][:4]),
                      "category": variation_category(m, A, B), "at_end": at_end,
                      "cross_sura": any(x[0] != y[0] for x, y in vp),
                      "repeats": rep, "rep_class": "1 paire de versets" if rep == 1 else ("2 à 4" if rep <= 4 else "5 et plus"),
                      "len": max(len(A), len(B)), "treated": bool(treated), "books": " ".join(treated)})

    def rates(key):
        labels = [str(r[key]) for r in vrows]
        y = [r["treated"] for r in vrows]
        g, p = permutation_p(labels, y, rng)
        out = []
        for lab, n in collections.Counter(labels).most_common():
            k = sum(1 for l, t in zip(labels, y) if l == lab and t)
            lo, hi = _wilson(k, n)
            out.append({"label": lab, "n": n, "k": k, "rate": k / n, "lo": lo, "hi": hi})
        return {"rows": out, "g2": g, "p": p}

    curve = [(k, sum(r["frag_ops"] is not None and r["frag_ops"] <= k for r in rows) / len(rows),
              sum(r["seg_ops"] <= k for r in rows) / len(rows), sum(r["verse_ops"] <= k for r in rows) / len(rows))
             for k in range(0, 9)]
    return {"books": {b: {**per_book[b], "author": BOOKS[b]["author"], "title": BOOKS[b]["title"],
                          "died": BOOKS[b]["died"], "file": BOOKS[b]["file"],
                          "sha256": hashlib.sha256((OPENITI / BOOKS[b]["file"]).read_bytes()).hexdigest()} for b in books},
            "calibration": calib, "min_run": 3, "n_cited": len(cited_set),
            "cited": sorted((f"{a[0]}:{a[1]}", f"{b[0]}:{b[1]}") for a, b in cited_set),
            "false_parallels": (len(cited_set) - len(par)) * null[3],
            "pairs": rows, "status": dict(collections.Counter(r["status"] for r in rows)),
            "status_by_book": {b: dict(collections.Counter(r["status"] for r in rows if b in r["books"].split()))
                               for b in books},
            "curve": curve, "overlap": dict(collections.Counter(r["books"] for r in rows)),
            "variations": vrows, "treated": sum(r["treated"] for r in vrows), "n_variations": len(vrows),
            "by_category": rates("category"), "by_end": rates("at_end"),
            "by_cross": rates("cross_sura"), "by_repeats": rates("rep_class")}

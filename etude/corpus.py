"""The corpus, rebuilt from the raw files (Tanzil Uthmani 1.1 + Quranic Arabic Corpus
morphology 0.4, Arabic-script fork by mustafa0x). Nothing in data/raw is changed.

Output: one table of *units* (cases). A unit is a written word, except that a detached
waw (D-02, Q20: the six waw tags) is a unit of its own. Every unit carries:
- what the method may use (levels 1-5): text, form, base, skeleton, root, kind;
- what only the analysis layer may use, as a cited source (`ann_*`): corpus tags.
"""

from __future__ import annotations

import collections
import hashlib
import pickle
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from . import text as T

from .chemins import CACHE, RAW  # noqa: E402

TANZIL = RAW / "tanzil" / "quran-uthmani.txt"
MORPH = RAW / "quran-morphology-mustafa0x" / "quran-morphology.txt"

WAW_TAGS = {"CONJ", "REM", "CIRC", "SUP", "P", "COM"}  # Q20, decided by the author
SCHEMES = {
    "souple": {"lazim", "qala", "jaiz", "sala"},   # default since 2026-10-24
    "strict": {"lazim", "qala"},
    "aya": set(),
}


@dataclass
class MorphSeg:
    text: str
    tag: str
    feats: list[str]

    @property
    def is_prefix(self) -> bool:
        return "PREF" in self.feats

    @property
    def is_suffix(self) -> bool:
        return "SUFF" in self.feats

    @property
    def root(self) -> str | None:
        for f in self.feats:
            if f.startswith("ROOT:"):
                return f[5:]
        return None

    @property
    def pos(self) -> str:
        f = self.feats[0] if self.feats else ""
        return self.tag if (not f or ":" in f) else f


@dataclass
class Word:
    sura: int
    aya: int  # 0 = basmala written before aya 1
    pos: int
    raw: str
    pause: str | None = None
    segs: list[MorphSeg] = field(default_factory=list)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_tanzil() -> list[Word]:
    words: list[Word] = []
    for line in TANZIL.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        s, a, t = line.split("|", 2)
        s, a = int(s), int(a)
        toks = t.split(" ")
        verse: list[Word] = []
        for tok in toks:
            if tok in T.PAUSE_MARKS:
                verse[-1].pause = T.PAUSE_MARKS[tok]
                continue
            verse.append(Word(s, a, 0, tok))
        if a == 1 and s not in (1, 9):
            bas, verse = verse[:4], verse[4:]
            for i, w in enumerate(bas, 1):
                w.aya, w.pos = 0, i
            words.extend(bas)
        for i, w in enumerate(verse, 1):
            w.pos = i
        words.extend(verse)
    return words


def read_morph() -> dict[tuple[int, int, int], list[MorphSeg]]:
    m: dict[tuple[int, int, int], list[MorphSeg]] = collections.defaultdict(list)
    for line in MORPH.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        loc, form, tag, feats = line.split("\t")
        s, a, w, _ = map(int, loc.split(":"))
        m[(s, a, w)].append(MorphSeg(form, tag, feats.split("|")))
    return m


def _letters(text: str) -> int:
    """Letters on the line; a tatweel carrying a hamza counts as one letter (ـٔ = ء)."""
    n = 0
    for i, c in enumerate(text):
        if c in T.LETTERS or (c == T.TATWEEL and i + 1 < len(text) and text[i + 1] == T.HAMZA_ABOVE):
            n += 1
    return n


def _cut(raw: str, sizes: list[int]) -> list[str]:
    """Cut a raw Tanzil word into pieces of `sizes` letters; marks follow their letter."""
    pieces, cur, count, k = [], "", 0, 0
    for i, c in enumerate(raw):
        is_letter = c in T.LETTERS or (c == T.TATWEEL and i + 1 < len(raw) and raw[i + 1] == T.HAMZA_ABOVE)
        if is_letter and k < len(sizes) - 1 and count == sizes[k]:
            pieces.append(cur)
            cur, count, k = "", 0, k + 1
        cur += c
        if is_letter:
            count += 1
    pieces.append(cur)
    return pieces


def attach_morph(words: list[Word], morph) -> list[str]:
    """Give each Tanzil word its morphology segments. Returns notes on special cases."""
    notes = []
    by_verse = collections.defaultdict(list)
    for w in words:
        if w.aya > 0:
            by_verse[(w.sura, w.aya)].append(w)
    n_morph = collections.Counter((s, a) for (s, a, _) in morph)
    for (s, a), ws in by_verse.items():
        if len(ws) == n_morph[(s, a)]:
            for w in ws:
                w.segs = morph[(s, a, w.pos)]
            continue
        # the corpus joins two written words (بَعْدَمَا, إِلْ يَاسِينَ): split its segments by letters
        mi = 1
        i = 0
        while i < len(ws):
            segs = morph[(s, a, mi)]
            joined = "".join(g.text for g in segs)
            if _letters(joined.replace(" ", "")) == _letters(ws[i].raw):
                ws[i].segs = segs
                i += 1
                mi += 1
                continue
            need = _letters(ws[i].raw)
            first, rest, acc = [], [], 0
            for g in segs:
                (first if acc < need else rest).append(g)
                acc += _letters(g.text.replace(" ", ""))
            if not rest:  # one segment for two written words (إِلْ يَاسِينَ): each word keeps its text
                g = first[0]
                first = [MorphSeg(ws[i].raw, g.tag, g.feats)]
                rest = [MorphSeg(ws[i + 1].raw, g.tag, g.feats)]
            ws[i].segs, ws[i + 1].segs = first, rest
            notes.append(f"{s}:{a}:{ws[i].pos}-{ws[i + 1].pos} joined in corpus as {joined}")
            i += 2
            mi += 1
    return notes


# --- units ------------------------------------------------------------------------

MISFITS: list[str] = []  # words whose segments do not have the letters of the text


def _fit_sizes(sizes: list[int], total: int, segs: list[MorphSeg]) -> list[int]:
    """The corpus sometimes spells a small alif as a letter (صَىٰحِبَ for صَٰحِبَ). The
    difference is given to the stem, so prefixes and suffixes keep their exact letters."""
    stems = [i for i, g in enumerate(segs) if not g.is_prefix and not g.is_suffix] or [0]
    sizes = list(sizes)
    sizes[stems[0]] += total - sum(sizes)
    return sizes

SUBJ_IMPF = {"ون", "وا", "و", "ا", "ان", "ين", "ي", "ن"}  # subject endings of an imperfect verb
KEEP_VOWEL_PRON = {"ت", "ك"}  # the vowel tells the person or gender (خَلَقْتَ / خَلَقْتُ, رَبُّكَ / رَبُّكِ)


def _form_of(pieces: list[tuple[str, MorphSeg]]) -> tuple[str, str]:
    """Form of a unit from its pieces (raw text, morphology segment). Returns (form, removed).

    Removed (D-04, Q27, Q42): the final marks of the unit; the case vowel of a noun or
    particle before an attached pronoun; the mood vowel of an imperfect verb before an
    object pronoun; the vowel after the ه of an attached pronoun. Kept: the vowel of a
    verb before its subject ending (كَفَرُوا, جَعَلْنَا), the vowel of تَ / تُ / تِ and كَ / كِ.
    """
    out, removed = [], ""
    last = len(pieces) - 1
    for i, (raw, seg) in enumerate(pieces):
        t = T.level1(raw)
        # attached pronoun: a suffix, or a pronoun after a preposition (لَهُ, بِهِم); not the
        # independent pronoun after a conjunction (فَهُمْ, وَهُوَ, لَهُوَ), whose vowel is its own
        pron = seg.pos == "PRON" and (seg.is_suffix or (i > 0 and pieces[i - 1][1].pos == "P"))
        stem = not seg.is_prefix and not seg.is_suffix and not pron
        nxt = pieces[i + 1][1] if i < last else None
        if stem and nxt is not None and nxt.pos == "PRON":
            if seg.tag in ("N", "P"):
                t, r = T.strip_final(t)
                removed += r
            elif "IMPF" in seg.feats and T.skeleton(pieces[i + 1][0]) not in SUBJ_IMPF:
                t, r = T.strip_final(t)
                removed += r
        if pron:
            t = T.harmonic_he(t)
        if i == last and not (pron and T.skeleton(t) in KEEP_VOWEL_PRON):
            t, r = T.strip_final(t)
            removed += r
        out.append(t)
    return T.drop_liaison("".join(out)), removed


def particule(pieces: list[tuple[str, MorphSeg]]) -> int | None:
    """M-152 : la place de la préposition qui porte un pronom : لَهم = لَ + هم, بِه = بِ + ه, coupés comme عَلَيهم = عَلَي + هم. L'annotation
    y met la lettre en préfixe et le pronom en base ; ici la lettre est la base. Le pronom indépendant reste une base (فَهُم, لَهُو)."""
    return next((i - 1 for i in range(1, len(pieces)) if pieces[i][1].pos == "PRON" and not pieces[i][1].is_suffix and pieces[i - 1][1].pos == "P"), None)


HARF_POS = {"P", "CONJ", "REM", "CIRC", "SUP", "COM", "DET", "NEG", "PRO", "INTG", "COND", "EMPH", "SUB",
            "RES", "CERT", "VOC", "FUT", "PREV", "EXP", "RET", "ANS", "INC", "SUR", "AMD", "EXL", "EXH",
            "CAUS", "AVR", "INT", "EQ", "IMPN", "RSLT", "SUP", "ACC", "PRP", "LOC", "T", "DEM", "REL",
            "PRON", "ATT", "NV", "INL", "ADDR", "DIST", "IMPV"}


def build_units(words: list[Word]) -> pd.DataFrame:
    rows = []
    for w in words:
        segs = w.segs
        base_ref = f"{w.sura}:{w.aya}:{w.pos}"
        if not segs:  # basmala before aya 1: no annotation in the corpus; same text as 1:1
            rows.append(_unit_row(w, base_ref, 0, w.raw, [], basmala=True))
            continue
        sizes = [_letters(g.text.replace(" ", "")) for g in segs]
        if sum(sizes) != _letters(w.raw):
            sizes = _fit_sizes(sizes, _letters(w.raw), segs)
            MISFITS.append(base_ref)
        pieces = list(zip(_cut(w.raw, sizes), segs))
        first = segs[0]
        lem = next((f[4:] for f in first.feats if f.startswith("LEM:")), "")
        if len(pieces) > 1 and first.is_prefix and lem == "و" and first.pos in WAW_TAGS:
            rows.append(_unit_row(w, base_ref + "a", 1, pieces[0][0], pieces[:1]))
            rows.append(_unit_row(w, base_ref + "b", 2, "".join(p for p, _ in pieces[1:]), pieces[1:]))
        else:
            rows.append(_unit_row(w, base_ref, 0, w.raw, pieces))
    df = pd.DataFrame(rows)
    df.insert(0, "uid", range(len(df)))
    return df


def _unit_row(w: Word, ref: str, part: int, raw: str, pieces, basmala: bool = False) -> dict:
    if pieces:
        form, removed = _form_of(pieces)
    else:
        form, removed = T.strip_final(T.drop_liaison(T.level1(raw)))
    k = particule(pieces)
    stems = [(r, g) for r, g in pieces if not g.is_prefix and not g.is_suffix] if k is None else [pieces[k]]
    root = next((g.root for _, g in stems if g.root), None)
    stem_raw = "".join(r for r, _ in stems) or raw
    stem_pos = stems[0][1].pos if stems else (pieces[0][1].pos if pieces else "")
    stem_tag = stems[0][1].tag if stems else (pieces[0][1].tag if pieces else "")
    is_pn = any("PN" in g.feats for _, g in stems)
    if root:
        kind = "root"
    elif is_pn:
        kind = "name"
    else:
        kind = "harf"  # particles, pronouns, demonstratives, relatives… (حروف وضمائر)
    feats = [f for _, g in pieces for f in g.feats]
    pron_suffixes = [g.feats[-1] for i, (_, g) in enumerate(pieces) if g.pos == "PRON" and (g.is_suffix or i - 1 == k)]
    return {
        "ref": ref, "sura": w.sura, "aya": w.aya, "word": w.pos, "part": part,
        "raw": raw, "form": form, "removed": removed,
        "base": T.base_key(stem_raw), "skel": T.skeleton(raw),
        "root": root, "kind": kind, "basmala": basmala,
        "pause": w.pause if part != 1 else None,
        "has_prefix": any(g.is_prefix for i, (_, g) in enumerate(pieces) if i != k) if part != 1 else False,
        "has_pron": bool(pron_suffixes),
        # analysis layer only (cited source: Quranic Arabic Corpus annotation)
        "ann_tag": stem_tag, "ann_pos": stem_pos, "ann_feats": "|".join(feats),
        "ann_lem": next((f[4:] for _, g in stems for f in g.feats if f.startswith("LEM:")), ""),
        "ann_pron": "|".join(pron_suffixes),
    }


def stem_feats(feats: str) -> list[str]:
    """The features of the stem alone. `ann_feats` joins prefix, stem and suffixes: in « P|PREF|LEM:ل|…|M|GEN »
    the first P is the preposition, not a plural, and in « …|PRON|SUFF|3MP » the 3MP is the pronoun's."""
    fs = feats.split("|")
    fs = fs[max((i + 1 for i, f in enumerate(fs) if f == "PREF"), default=0):]
    return fs[:fs.index("SUFF") - 1] if "SUFF" in fs else fs


def noun_number(feats: str) -> str:
    """S, D or P for a noun, "" when its stem does not say."""
    num = next((x for x in stem_feats(feats) if x in ("MS", "FS", "MD", "FD", "MP", "FP", "M", "F", "D", "P", "S")), "")
    return ("P" if "P" in num else "D" if "D" in num else "S") if num else ""


def add_segments(units: pd.DataFrame) -> pd.DataFrame:
    """One column per scheme: segment number. A segment closes at the end of an aya and
    after a word carrying a pause mark of the scheme. The basmala is a segment of its own."""
    for name, marks in SCHEMES.items():
        seg, ids = 0, []
        prev_key = None
        prev_close = True
        for row in units.itertuples(index=False):
            key = (row.sura, row.aya)
            if key != prev_key or prev_close:
                seg += 1
            ids.append(seg)
            prev_key = key
            prev_close = row.pause in marks and row.part != 1
        units[f"seg_{name}"] = ids
    return units


def load(rebuild: bool = False) -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    key = (_sha(TANZIL)[:12] + _sha(MORPH)[:12] + _sha(Path(__file__))[:8]
           + _sha(Path(T.__file__))[:8])
    path = CACHE / f"units_{key}.pkl"
    if path.exists() and not rebuild:
        return pickle.loads(path.read_bytes())
    words = read_tanzil()
    notes = attach_morph(words, read_morph())
    units = add_segments(build_units(words))
    units.attrs["notes"] = notes
    units.attrs["sources"] = {"tanzil": _sha(TANZIL), "morphology": _sha(MORPH)}
    path.write_bytes(pickle.dumps(units))
    return units


def segments(units: pd.DataFrame, scheme: str = "souple", basmala: bool = False) -> dict[int, pd.DataFrame]:
    col = f"seg_{scheme}"
    u = units if basmala else units[~units.basmala]
    return {k: g for k, g in u.groupby(col, sort=True)}

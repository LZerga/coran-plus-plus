"""Level 1: direct comparison of two segments (SPEC §2.2, §2.3), rewritten.

An element is a unit (case). Codes between two elements:
E0 same form · E1 same base, letter or pronoun added/removed · E2 same base, pronoun
changed · E3 same root, other base · E4 otherwise (only used for replacements).

Alignment (in this order): the pivot (if any) · E0 blocks of ≥ 2 units, longest first,
wherever they are · with "colle" (M-148) the couple glued to a common part, same form, base or root · single elements by decreasing proximity E0, E1, E2, E3, preferring
the partner that keeps the word order · E4 replacement when exactly one unit is left on
each side between the same two anchors (Q29).
"""

from __future__ import annotations

import dataclasses
import functools
import json
import re
from dataclasses import dataclass, field

from . import text as T
from .chemins import ETUDE_DIR

TERMINAISONS = ETUDE_DIR / "terminaisons.json"          # M-148 : écrit par `terminaisons`

CODE_W = {0: 1.0, 1: 0.75, 2: 0.75, 3: 0.5}


@dataclass(frozen=True)
class El:
    form: str
    base: str
    root: str | None
    kind: str          # root | name | harf
    has_pron: bool
    has_prefix: bool
    ref: str = ""
    ecrite: str = dataclasses.field(default="", compare=False)    # M-126 : la base telle qu'annotée, si la commune en diffère

    @property
    def content(self) -> bool:
        return self.kind != "harf"


LLAH = "\u0644\u0651\u064e\u0647"                                       # لَّه, dans l'ordre du corpus : la شدّة avant la فتحة

# M-134 : les mots dont l'écriture ne suit aucune règle générale, un par un. (base annotée, racine) : base commune
def _ordre(x):
    """Les mots écrits ici, dans l'ordre du corpus : la شدّة avant la voyelle (l'erreur de M-125)."""
    if isinstance(x, str):
        return re.sub("([\u064b-\u0650\u0670]+)\u0651", "\u0651\\1", x)
    return {_ordre(k): _ordre(v) for k, v in x.items()} if isinstance(x, dict) else type(x)(_ordre(y) for y in x)


UN_PAR_UN = _ordre({
    ("هُدَا", "هدي"): "هُدَي", ("مَثْوَا", "ثوي"): "مَثْوَي", ("عَصَا", "عصي"): "عَصَي", ("سِيمَا", "سوم"): "سِيمَي", ("تَوَلَّا", "ولي"): "تَوَلَّي",
    ("ٱجْتَبَا", "جبي"): "ٱجْتَبَي", ("عُقْبَا", "عقب"): "عُقْبَي", ("طَغَا", "طغي"): "طَغَي", ("لَدَا", ""): "لَدَي", ("أَحْيَا", "حيي"): "أَحْيَي",
    ("رَأَي", "رأي"): "رَءَا", ("أَرَاك", "رأي"): "أَرَي", ("أَان", ""): "ءَان", ("أَالِهَت", "أله"): "ءَالِهَت", ("أَاذْبَح", "ذبح"): "أَذْبَح",
    ("شَايْء", "شيأ"): "شَيْء", ("إِين", ""): "إِن", ("إِۦلَاف", "ألف"): "إِيلَاف", ("أَييّ", "أيي"): "أَيّ", ("اعْجَمِيّ", "عجم"): "أَعْجَمِيّ",
    ("نُـۨجِي", "نجو"): "نُنجِي", ("ثَمُودَا", ""): "ثَمُود", ("رَسُولَا", "رسل"): "رَسُول", ("سَبِيلَا", "سبل"): "سَبِيل", ("ظُنُونَا", "ظنن"): "ظُنُون",
    ("سَلَاسِلَا", "سلسل"): "سَلَاسِل", ("قَوَارِيرَا", "قرر"): "قَوَارِير",
})
# le pronom ى de « moi » double la dernière lettre : مِنّى = مِن + ى, إِلَىّ = إِلَى + ى
DOUBLES = _ordre({"مِنّ", "عَنّ", "لَدُنّ", "إِلَيّ", "عَلَيّ", "لَدَيّ", "يَدَيّ", "وَالِدَيّ", "بَنِيّ", "ٱبْنَتَيّ"})
# écrits avec ou sans petit alif, ce sont deux mots : تَعَٰلَى (Il est au-dessus) et تَعَالَوْا (venez)
PETIT_ALIF_A_PART = _ordre({"تَعَٰلَي", "تَرَٰض", "تُمَٰر"})
# avec un ت, ces noms seraient confondus avec un verbe : صَدَقَة et صَدَقَت
NOMS_COMME_UN_VERBE = _ordre({("صَدَقَة", "صدق"), ("مَرَّة", "مرر"), ("وَجِلَة", "وجل"), ("كَفَرَة", "كفر")})


@functools.lru_cache(maxsize=None)
def base_ecrite(form: str, base: str, root: str | None) -> str:
    """M-126, complétée par M-134 : la base sans ce qui ne tient qu'à l'écriture ou à la découpe.
    - La hamza change de chaise selon ce qui suit (أَوْلِيَاء, أَوْلِيَاؤهم, شُرَكَٰؤُا) ou ce qui précède (ءَايَٰت, بِـَٔايَٰت ; إِذَا, أَءِذَا).
    - ى s'écrit ي devant une terminaison (وَلِىّ, وَلِيّا) ; ۧ est un ي ; le petit alif est un alif (كِتَٰب, كِتَاب ; صَلَوٰة, صَلَاتهم).
    - Le ٱ qui n'est pas écrit après une lettre collée est rendu (لِلَّه, لِلَّذِين, بِسْم, فَأْتُوا, أَصْطَفَى) ; le ل de ٱلَّيْل aussi.
    - ة s'écrit ت devant un pronom, et parfois sans lui (رَحْمَة, رَحْمَته, رَحْمَت) : la même base, écrite avec ت.
    - Le ا muet après و tombe (يَدْعُوا, يَدْعُوه).
    - La dernière lettre de la racine, fondue dans le pronom, est rendue : ءَامَنَّا = ءَامَن + نا ; كُنَّا = كُن + نا ; مِتُّم = مِت + تم.
    Restent différents : les terminaisons أَبُو, أَبَا, les mots raccourcis (يَكُن, يَك) et ذَٰلِك, هَٰذَا."""
    r = root or ""
    if r == "أله" and form.endswith(LLAH):
        return "\u0671\u0644" + LLAH
    b = re.sub("\u0640?\u06e7", "ي", base)
    b = re.sub("ى(?=.)", "ي", b)                                      # ىّ, ىْء ; le ى final (هُدَى) ne bouge pas
    b = re.sub("\u0640(\u0652\u0654|\u0654\u0652)", "\u0623\u0652", b)                # يَسْتَـْٔخِر / يَسْتَأْخِر
    if len(r) == 3 and r[-1] in "نت":                                   # M-134 : la lettre fondue dans le pronom
        m = re.search(re.escape(base) + "([\u064e\u064f\u0650]?)" + r[-1] + "\u0651", form)
        if m and (T.skeleton(b)[-1:] != r[-1] or (r[1] == r[2] and "\u0651" not in b)):
            b += m.group(1) + r[-1]
    if not r and re.match("ل\u064e[ذت]", b) and re.search("\u0644\u0651", form):
        b = "\u0671\u0644\u0651" + b[1:]                                 # لِلَّذِين = لِ + ٱلَّذِين
    if r == "ليل" and b.startswith("يْل"):
        b = "لَ" + b
    elif b[1:2] == "\u0652":
        b = "\u0671" + ("ئ" + b[1:] if b[0] == "أ" else b)
    if form.startswith(_ordre(("أَتَّخَذ", "أَطَّلَع"))) and b in ("تَخَذ", "طَلَع"):
        b = "\u0671" + b[0] + "\u0651" + b[1:]
    if not b.startswith(("ذَٰ", "أُولَٰ")) and b not in PETIT_ALIF_A_PART:
        b = re.sub("\u064e?[وي]\u0670", "\u064eا", b)                    # صَلَوٰة, تَوْرَىٰة
        b = b.replace("\u064e\u0670", "\u064eا").replace("\u064eاا", "\u064eا")
    b = re.sub("(ؤ\u064f|ؤ\u064c)ا$|(?<=.)إ\u0650ي$", "ء", b)
    b = re.sub("^(\u0640\u0654|ئ|ؤ)", "ء", b)
    b = re.sub("^ء(?=\u0650)", "إ", b)                                # أَءِلَٰه, أَئِنّ : après la lettre أَ
    b = re.sub("^ء(?=\u064f|\u064e(?!ا))", "أ", b)                     # أَءُنزِل
    b = re.sub("(ؤ|ئ|إ|\u0640\u0654)$", "ء", b)
    b = re.sub("(?<=\u064e)ء(?=$|\u064e[يى])", "أ", b)                 # نَبَأ / نَبَإ ; رَءَا / رَأَى
    b = re.sub("(?<=\u064fو)\u064e?ا$", "", b)
    if b in DOUBLES:
        b = b[:-1]
    if r == "حيي" and re.fullmatch("[ينأت]\u064fح\u0652ي", b):
        b = b[:-1] + "ي\u0650ي"
    if (b, r) not in NOMS_COMME_UN_VERBE:
        b = re.sub("ة$", "ت", b)
    if b == "إِذ" and form.endswith("إِذا"):
        b = "إِذا"                                                      # إِذًا n'est pas إِذ
    return UN_PAR_UN.get((b, r), b)


@functools.lru_cache(maxsize=1)
def _terminaisons() -> dict[tuple[str, str], tuple[str, str]]:
    """{(base, racine) : (la base sans sa terminaison, la terminaison)} (M-148)."""
    if not TERMINAISONS.exists():
        return {}
    return {(x["base"], x["racine"]): (x["reste"], x["fin"]) for x in json.loads(TERMINAISONS.read_text(encoding="utf-8"))}


@functools.lru_cache(maxsize=None)
def base_commune(form: str, base: str, root: str | None) -> str:
    """La base du mot : sans ce qui ne tient qu'à l'écriture (`base_ecrite`, M-126, M-134), ni la terminaison du pluriel en ون / ين ou du duel (M-148)."""
    b = base_ecrite(form, base, root)
    return _terminaisons().get((b, root or ""), (b, ""))[0]


def terminaison(form: str, base: str, root: str | None) -> str:
    """ون, ين, ان… si le mot en porte une (M-148), sinon rien."""
    return _terminaisons().get((base_ecrite(form, base, root), root or ""), ("", ""))[1]


def els_from(df) -> list[El]:
    out = []
    for r in df.itertuples(index=False):
        root = r.root if isinstance(r.root, str) else None
        b = base_commune(r.form, r.base, root)
        out.append(El(r.form, b, root, r.kind, bool(r.has_pron), bool(r.has_prefix), r.ref, "" if b == r.base else r.base))
    return out


def fin(e: El) -> str:
    """La terminaison du mot (M-148) : كَٰفِرِين → ين ; rien s'il n'en a pas."""
    return terminaison(e.form, e.ecrite or e.base, e.root)


def annotes(els: list[El]) -> list[El] | None:
    """M-126 : le même texte avec les bases telles qu'annotées ; None si la base commune n'y change rien."""
    if not any(e.ecrite for e in els):
        return None
    return [dataclasses.replace(e, base=e.ecrite, ecrite="") if e.ecrite else e for e in els]


def meme_base(a: El, b: El) -> bool:
    """La même base et la même racine (M-122 : كُنَّا / لَكَ s'écrivent sur la même base, sans la même racine)."""
    return a.base == b.base and (a.root or None) == (b.root or None)


def code(a: El, b: El) -> int:
    if a.form == b.form:
        return 0
    if meme_base(a, b):
        if a.has_pron and b.has_pron:
            return 2
        return 1
    if a.root and a.root == b.root:
        return 3
    return 4


@dataclass
class Op:
    kind: str            # O1 O2 O3 O5
    code: int | None     # E-code for O2
    a: tuple[int, ...]   # positions in A
    b: tuple[int, ...]   # positions in B
    dist: int            # distance to the pivot in units (0 = pivot, 1 = neighbour); -1 without pivot


@dataclass
class PairResult:
    matches: dict[int, tuple[int, int]]   # i in A -> (j in B, code)
    blocks: list[tuple[int, int, int]]    # (i, j, length) E0 runs of ≥ 2
    ops: list[Op] = field(default_factory=list)
    inversions: int = 0
    total: bool = False

    @property
    def common(self) -> int:
        return len(self.matches)

    def in_block(self) -> set[int]:
        s = set()
        for i, _, n in self.blocks:
            s.update(range(i, i + n))
        return s

    @property
    def nonblock_common(self) -> int:
        return len(set(self.matches) - self.in_block())

    @property
    def types(self) -> list[str]:
        t = []
        if self.total or self.blocks:
            t.append("R1")
        if self.nonblock_common >= 2:
            t.append("R2")
        return t or ["R3"]


def _maximal_blocks(A, B, used_a, used_b, pivot):
    """All E0 runs between free positions, longest first (greedy, non-overlapping)."""
    found = []
    na, nb = len(A), len(B)
    # dynamic programming table of common suffix lengths on forms
    L = [[0] * (nb + 1) for _ in range(na + 1)]
    for i in range(na - 1, -1, -1):
        for j in range(nb - 1, -1, -1):
            if A[i].form == B[j].form and i not in used_a and j not in used_b:
                L[i][j] = L[i + 1][j + 1] + 1
    cands = []
    for i in range(na):
        for j in range(nb):
            n = L[i][j]
            if n >= 2 and (i == 0 or j == 0 or L[i - 1][j - 1] == 0):
                cands.append((n, i, j))
    cands.sort(key=lambda x: (-x[0], abs(x[1] / max(na, 1) - x[2] / max(nb, 1))))
    for n, i, j in cands:
        # keep the longest free sub-run
        run = [k for k in range(n) if i + k not in used_a and j + k not in used_b]
        if len(run) < 2 or run != list(range(run[0], run[0] + len(run))):
            continue
        # only the free sub-run is kept (JOURNAL M-17: the whole run used to be kept, so a position
        # already taken by a longer block could be matched twice)
        i, j, n = i + run[0], j + run[0], len(run)
        if pivot:
            pa, pb = pivot
            ina, inb = i <= pa < i + n, j <= pb < j + n
            if ina != inb or (ina and pa - i != pb - j):
                continue
        for k in range(n):
            used_a.add(i + k)
            used_b.add(j + k)
        found.append((i, j, n))
    return found


def _lis_keep(pairs: list[tuple[int, int]]) -> set[tuple[int, int]]:
    """Longest increasing subsequence of B positions taken in A order."""
    pairs = sorted(pairs)
    import bisect
    tails, idx, prev = [], [], [-1] * len(pairs)
    for k, (_, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails):
            tails.append(j)
            idx.append(k)
        else:
            tails[p] = j
            idx[p] = k
        prev[k] = idx[p - 1] if p else -1
    keep, k = set(), idx[-1] if idx else -1
    while k != -1:
        keep.add(pairs[k])
        k = prev[k]
    return keep


CHOIX = ("ordre_a", "proche", "colle")      # M-98, M-148
LECTURE = "colle"                  # M-148 : la règle unique de la description et de l'analyse ; les portes gardent « ordre_a »


def _in_order(pairs: list[tuple[int, int]], cost) -> list[tuple[int, int]]:
    """The most couples that keep the order (both positions increasing); among those, the smallest total cost."""
    ia = sorted({i for i, _ in pairs})
    jb = sorted({j for _, j in pairs})
    ok = set(pairs)
    n, m = len(ia), len(jb)
    dp = [[(0, 0.0)] * (m + 1) for _ in range(n + 1)]
    for x in range(1, n + 1):
        for y in range(1, m + 1):
            best = max(dp[x - 1][y], dp[x][y - 1])
            if (ia[x - 1], jb[y - 1]) in ok:
                c, k = dp[x - 1][y - 1]
                best = max(best, (c + 1, k - cost(ia[x - 1], jb[y - 1])))
            dp[x][y] = best
    out, x, y = [], n, m
    while x and y:
        if dp[x][y] == dp[x - 1][y]:
            x -= 1
        elif dp[x][y] == dp[x][y - 1]:
            y -= 1
        else:
            out.append((ia[x - 1], jb[y - 1]))
            x, y = x - 1, y - 1
    return out[::-1]


def _singles_proche(A, B, matches, used_a, used_b) -> None:
    """M-98: single elements level by level (E0, E1, E2, E3). Between two aligned couples that keep the order (the
    longest increasing run of the couples already aligned), the most couples of the level that keep the order; among
    those, the ones nearest to an aligned neighbour (the fewest words between them, in A and in B; the start and the
    end of the texts are not neighbours; with no neighbour at all, the most similar relative place). What is left of the level (couples that cross) is then placed one by one, the best placed
    first: it keeps the order between its neighbours, the fewest words to an aligned couple, the most similar place."""
    import bisect
    na, nb = len(A), len(B)
    for target in (0, 1, 2, 3):
        cand = [(i, j) for i in range(na) if i not in used_a for j in range(nb)
                if j not in used_b and code(A[i], B[j]) == target]
        if not cand:
            continue
        anc = [(-1, -1)] + sorted(_lis_keep([(i, j) for i, (j, _) in matches.items()])) + [(na, nb)]
        for (a0, b0), (a1, b1) in zip(anc, anc[1:]):
            dans = [(i, j) for i, j in cand if a0 < i < a1 and b0 < j < b1]
            if not dans:
                continue
            def cost(i, j, a0=a0, b0=b0, a1=a1, b1=b1):
                d = []
                if a0 >= 0:
                    d.append(i - a0 - 1 + j - b0 - 1)
                if a1 < na:
                    d.append(a1 - i - 1 + b1 - j - 1)
                return min(d) if d else abs(i / max(na, 1) - j / max(nb, 1))
            for i, j in _in_order(dans, cost):
                matches[i] = (j, target)
                used_a.add(i)
                used_b.add(j)
        cand = [(i, j) for i, j in cand if i not in used_a and j not in used_b]
        while cand:
            anc = sorted(_lis_keep([(i, j) for i, (j, _) in matches.items()]))
            ka = [k for k, _ in anc]
            best, best_key = None, None
            for i, j in cand:
                p = bisect.bisect_left(ka, i)
                lft, rgt = (anc[p - 1] if p else None), (anc[p] if p < len(anc) else None)
                inside = 0 if (lft is None or lft[1] < j) and (rgt is None or j < rgt[1]) else 1
                gaps = [na + nb]
                if lft and lft[1] < j:
                    gaps.append(i - lft[0] - 1 + j - lft[1] - 1)
                if rgt and j < rgt[1]:
                    gaps.append(rgt[0] - i - 1 + rgt[1] - j - 1)
                key = (inside, min(gaps), abs(i / max(na, 1) - j / max(nb, 1)), i, j)
                if best_key is None or key < best_key:
                    best, best_key = (i, j), key
            i, j = best
            matches[i] = (j, target)
            used_a.add(i)
            used_b.add(j)
            cand = [(a, b) for a, b in cand if a != i and b != j]


def _suites(matches: dict) -> list[tuple[int, int, int]]:
    """Les couples alignés qui se suivent dans les deux textes : (i, j, longueur)."""
    out: list[tuple[int, int, int]] = []
    for i in sorted(matches):
        j = matches[i][0]
        if out and out[-1][0] + out[-1][2] == i and out[-1][1] + out[-1][2] == j:
            out[-1] = (out[-1][0], out[-1][1], out[-1][2] + 1)
        else:
            out.append((i, j, 1))
    return out


def _colle(A, B, matches, used_a, used_b) -> None:
    """M-148 (la structure avant l'élément, décision de l'auteur). Le bord du texte d'abord : le même mot plein qui ouvre les deux textes, ou qui les
    ferme, reste en face de lui-même (`قَال إِنّكَ` / `قَال أَلَم أَقُل إِنّكَ`). Puis le couple collé à une partie commune (le mot juste avant, ou juste après, dans
    les deux textes) est pris avant tout mot seul, même identique, qui est ailleurs, s'il est identique, de même base ou de même racine. La partie
    commune a au moins un mot plein. Le plus proche d'abord (E0, E1, E2, E3), puis la partie la plus longue ; et de proche en proche."""
    for i, j in ((0, 0), (len(A) - 1, len(B) - 1)):
        if i not in used_a and j not in used_b and A[i].content and A[i].form == B[j].form:
            matches[i] = (j, 0)
            used_a.add(i)
            used_b.add(j)
    bl = [b for b in _suites(matches) if any(A[k].content for k in range(b[0], b[0] + b[2]))]
    bl.sort(key=lambda b: (-b[2], b[0], b[1]))
    bord = {}
    for k, (i, j, n) in enumerate(bl):
        bord[(k, -1)], bord[(k, 1)] = (i - 1, j - 1), (i + n, j + n)
    while True:
        cand = []
        for (k, s), (i, j) in bord.items():
            if 0 <= i < len(A) and 0 <= j < len(B) and i not in used_a and j not in used_b:
                c = code(A[i], B[j])
                if c < 4:
                    cand.append((c, -bl[k][2], k, s))
        if not cand:
            return
        c, _, k, s = min(cand)
        i, j = bord[(k, s)]
        matches[i] = (j, c)
        used_a.add(i)
        used_b.add(j)
        bord[(k, s)] = (i + s, j + s)


def aligner(A: list[El], B: list[El]) -> PairResult:
    """L'alignement de la description et de toute l'analyse (M-148)."""
    return compare(A, B, choix=LECTURE)


def compare(A: list[El], B: list[El], pivot: tuple[int, int] | None = None, choix: str = "ordre_a") -> PairResult:
    used_a, used_b = set(), set()
    matches: dict[int, tuple[int, int]] = {}
    if pivot:
        pa, pb = pivot
        matches[pa] = (pb, code(A[pa], B[pb]))
        # the pivot may sit in a block only facing the other pivot (Q29)
    blocks_raw = _maximal_blocks(A, B, set(), set(), pivot) if True else []
    for i, j, n in blocks_raw:
        for k in range(n):
            matches[i + k] = (j + k, 0)
            used_a.add(i + k)
            used_b.add(j + k)
    if pivot:
        used_a.add(pivot[0])
        used_b.add(pivot[1])
    if choix == "colle":
        _colle(A, B, matches, used_a, used_b)
    if choix != "ordre_a":
        _singles_proche(A, B, matches, used_a, used_b)
    # single elements by decreasing proximity (A read left to right: "ordre_a")
    for target in ((0, 1, 2, 3) if choix == "ordre_a" else ()):
        for i in range(len(A)):
            if i in used_a:
                continue
            best, best_key = None, None
            for j in range(len(B)):
                if j in used_b or code(A[i], B[j]) != target:
                    continue
                # order: B images of the nearest matched neighbours of i
                left = max((matches[k][0] for k in matches if k < i), default=-1)
                right = min((matches[k][0] for k in matches if k > i), default=len(B))
                inside = 0 if left < j < right else 1
                key = (inside, abs(i / max(len(A), 1) - j / max(len(B), 1)))
                if best_key is None or key < best_key:
                    best, best_key = j, key
            if best is not None:
                matches[i] = (best, target)
                used_a.add(i)
                used_b.add(best)
    res = PairResult(matches=matches, blocks=[])
    # blocks recomputed on the final matching: consecutive E0 pairs
    for i in sorted(matches):
        j, c = matches[i]
        if c != 0:
            continue
        if i - 1 in matches and matches[i - 1] == (j - 1, 0) and res.blocks and res.blocks[-1][0] + res.blocks[-1][2] == i:
            bi, bj, n = res.blocks[-1]
            res.blocks[-1] = (bi, bj, n + 1)
        else:
            res.blocks.append((i, j, 1))
    res.blocks = [b for b in res.blocks if b[2] >= 2]
    res.total = len(A) == len(B) and all(a.form == b.form for a, b in zip(A, B))
    _operations(A, B, res, pivot)
    return res


def _dist(pos: tuple[int, ...], piv: int | None) -> int:
    if piv is None or not pos:
        return -1
    return min(abs(p - piv) for p in pos)


def _runs(xs: list[int]) -> list[tuple[int, ...]]:
    runs, cur = [], []
    for x in sorted(xs):
        if cur and x != cur[-1] + 1:
            runs.append(tuple(cur))
            cur = []
        cur.append(x)
    if cur:
        runs.append(tuple(cur))
    return runs


def _operations(A, B, res: PairResult, pivot) -> None:
    pa = pivot[0] if pivot else None
    pb = pivot[1] if pivot else None
    pairs = [(i, j) for i, (j, _) in res.matches.items()]
    keep = _lis_keep(pairs) if pairs else set()
    # units for order: blocks count as one unit
    unit_of = {}
    for k, (i, j, n) in enumerate(res.blocks):
        for t in range(n):
            unit_of[i + t] = ("b", k)
    moved = [(i, j) for (i, j) in pairs if (i, j) not in keep]
    if moved:
        units = {}
        for i, j in pairs:
            u = unit_of.get(i, ("s", i))
            units.setdefault(u, (i, j))
        seq = sorted(units.values())
        inv = 0
        for x in range(len(seq)):
            for y in range(x + 1, len(seq)):
                if seq[x][1] > seq[y][1]:
                    inv += 1
        res.inversions = inv
        res.ops.append(Op("O3", None, tuple(i for i, _ in moved), tuple(j for _, j in moved),
                          _dist(tuple(i for i, _ in moved), pa)))
    # gaps between monotone anchors
    anchors = sorted(keep)
    free_a = [i for i in range(len(A)) if i not in res.matches]
    free_b = [j for j in range(len(B)) if j not in {j for j, _ in res.matches.values()}]
    bounds = [(-1, -1)] + anchors + [(len(A), len(B))]
    repl_a, repl_b = set(), set()
    for (i0, j0), (i1, j1) in zip(bounds, bounds[1:]):
        ga = [i for i in free_a if i0 < i < i1]
        gb = [j for j in free_b if j0 < j < j1]
        if len(ga) == 1 and len(gb) == 1:
            res.ops.append(Op("O2", 4, (ga[0],), (gb[0],), _dist((ga[0],), pa)))
            repl_a.add(ga[0])
            repl_b.add(gb[0])
    for i, (j, c) in sorted(res.matches.items()):
        if c in (1, 2, 3) and i != pa:
            res.ops.append(Op("O2", c, (i,), (j,), _dist((i,), pa)))
    for run in _runs([i for i in free_a if i not in repl_a]):
        res.ops.append(Op("O1", None, run, (), _dist(run, pa)))
    for run in _runs([j for j in free_b if j not in repl_b]):
        res.ops.append(Op("O1", None, (), run, _dist(run, pb)))
    if pivot:
        def place(p, n):
            return "first" if p == 0 else ("last" if p == n - 1 else "middle")
        if place(pa, len(A)) != place(pb, len(B)):
            res.ops.append(Op("O5", None, (pa,), (pb,), 0))


def similarity(A: list[El], B: list[El], res: PairResult, pivot=None) -> float:
    """Dice similarity on content units (no حروف, Q36), pivot excluded. Seconde to the typology."""
    pa = pivot[0] if pivot else None
    pb = pivot[1] if pivot else None
    na = sum(1 for k, e in enumerate(A) if e.content and k != pa)
    nb = sum(1 for k, e in enumerate(B) if e.content and k != pb)
    if na + nb == 0:
        return 0.0
    m = sum(CODE_W[c] for i, (j, c) in res.matches.items() if i != pa and A[i].content and B[j].content)
    return 2 * m / (na + nb)


def describe(A: list[El], B: list[El], res: PairResult) -> str:
    names = {0: "E0", 1: "E1", 2: "E2", 3: "E3", 4: "E4"}
    parts = ["+".join(res.types)]
    for i, j, n in res.blocks:
        parts.append("بلوك:" + " ".join(a.form for a in A[i:i + n]))
    for op in res.ops:
        if op.kind == "O1":
            side = A if op.a else B
            pos = op.a or op.b
            parts.append(f"O1({'−' if op.a else '+'}{' '.join(side[p].form for p in pos)})")
        elif op.kind == "O2":
            parts.append(f"O2-{names[op.code]}({A[op.a[0]].form}→{B[op.b[0]].form})")
        elif op.kind == "O3":
            parts.append(f"O3({res.inversions})")
        else:
            parts.append("O5")
    return " ; ".join(parts)

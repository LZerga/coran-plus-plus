"""Arabic text levels for the Uthmani text (independent rewrite of the rules of
docs/NORMALISATION.md and QUESTIONS.md Q21, Q27, Q42).

Every function only deletes code points. No letter is ever replaced by another one,
except in `base_key`, which is a comparison key and is never displayed as a form.
"""

from __future__ import annotations

LETTERS = frozenset(chr(c) for c in range(0x0621, 0x064B) if c not in range(0x063B, 0x0641)) | {"ٱ"}
TATWEEL = "ـ"
HAMZA_ABOVE = "ٔ"
SHADDA = "ّ"
SUKUN = "ْ"
TANWEEN_FATH = "ً"
SUPERSCRIPT_ALEF = "ٰ"
PAUSE_MARKS = {
    "ۘ": "lazim",   # م : pause obligatoire
    "ۗ": "qala",    # قلى : pause préférable
    "ۚ": "jaiz",    # ج : pause permise
    "ۖ": "sala",    # صلى : liaison préférable
    "ۛ": "muanaqa", # ∴ : l'une des deux
    "ۙ": "la",      # لا : ne pas s'arrêter
    "ۜ": "sakt",    # س : petite pause sans respiration
}
RECITATION_MARKS = frozenset("ٓۖۗۘۙۚۛۜ۞ۣ۟۠ۢ۩۪ۭ۫۬")
VOWEL_MARKS = frozenset("ًٌٍَُِّْٰۥۦۧۨ")
FINAL_MARKS = frozenset("ًٌٍَُِْۥۦ")  # what the last letter carries and the form leaves out (D-04)
KNOWN = LETTERS | RECITATION_MARKS | VOWEL_MARKS | {TATWEEL, HAMZA_ABOVE}


def unknown(text: str) -> set[str]:
    return set(text) - KNOWN


def level1(text: str) -> str:
    """Without recitation marks (madda, pause marks, small signs). Vowels kept."""
    return "".join(c for c in text if c not in RECITATION_MARKS)


def skeleton(text: str) -> str:
    """Letters on the line and hamza only."""
    out = "".join(c for c in text if c not in RECITATION_MARKS and c not in VOWEL_MARKS)
    # a tatweel left without the small letter it carried is dropped (إِبْرَٰهِـۧمَ → إبرهم)
    res = []
    for i, c in enumerate(out):
        if c == TATWEEL and not (i + 1 < len(out) and out[i + 1] == HAMZA_ABOVE):
            continue
        res.append(c)
    return "".join(res)


def strip_final(text: str) -> tuple[str, str]:
    """(text without the marks of its last letter, removed marks). Tanween fath written
    before its alif (رِزْقًا) is removed too; the alif, a letter, stays (D-04, Q27)."""
    end = len(text)
    while end and text[end - 1] in FINAL_MARKS:
        end -= 1
    kept, removed = text[:end], text[end:]
    if len(kept) >= 2 and kept[-1] in "اى" and kept[-2] == TANWEEN_FATH:
        kept, removed = kept[:-2] + kept[-1], TANWEEN_FATH + removed
    return kept, removed


def drop_liaison(text: str) -> str:
    """Q21: the first-letter shadda of assimilation (لَّا → لَا) and the superscript alef
    of a final ى (عَلَىٰ / عَلَى) depend on the neighbouring word: they leave the form."""
    if len(text) > 1 and text[1] == SHADDA and text[0] in LETTERS:
        text = text[0] + text[2:]
    if text.endswith("ى" + SUPERSCRIPT_ALEF):
        text = text[:-1]
    return text


def harmonic_he(text: str) -> str:
    """Q42: in an attached pronoun starting with ه, the vowel after ه (ُ or ِ) and the
    small waw / yeh follow the preceding case vowel: they leave the form."""
    if not text.startswith("ه"):
        return text
    i = 1
    while i < len(text) and text[i] in "ُِۥۦ":
        i += 1
    return "ه" + text[i:]


def base_key(text: str) -> str:
    """Comparison key of a base (codes E1, E2): letters and inner vowels, without the
    assimilation shadda of the first letter, without final marks, without a tanween alif,
    with a final ى / ي unified (عَلَى / عَلَيْ). Never displayed."""
    t = drop_liaison(level1(text))
    t, _ = strip_final(t)
    if t.endswith("ا") and len(t) >= 2 and text and TANWEEN_FATH in text[-4:]:
        t = t[:-1]
    t = t.replace(SHADDA + SUPERSCRIPT_ALEF, SHADDA)
    if t.endswith("ى"):
        t = t[:-1] + "ي"
    # the article's sun-letter shadda falls on the first letter of the stem
    if len(t) > 1 and t[1] == SHADDA:
        t = t[0] + t[2:]
    return t

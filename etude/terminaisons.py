"""M-148 : la terminaison du pluriel en ون / ين et du duel n'est pas dans la base. `كَافِر`, `كَٰفِرُون`, `كَٰفِرِين` ont la même base, comme `قَال` et `قَالُوا`.

L'auteur l'a décidé (M-134 (3), M-148) après vérification dans les livres de langue : سيبويه (deux ajouts, زائدتان), النحو الوافي (la صيغة du singulier reste intacte),
الدرر السنية (on enlève ون / ين et on retrouve le singulier).

L'annotation donne le mot au pluriel sans couper la terminaison. Une fin n'est enlevée que si l'annotation dit le mot pluriel masculin ou duel **et** que ce qui reste est
son singulier (le lemme, qui ne sert qu'à ce contrôle). `شَيَٰطِين`, `مَسَٰكِين`, `قُرُون`, `سِنِين` ne sont donc pas touchés. Devant un complément, le ن tombe (`مُهْلِكُو`, `يَدَا`) : la fin est و, ي ou ا.
Un singulier en ـِى perd son ي devant ون / ين (`مُهْتَدُون`) ; il est rendu, et au singulier aussi
quand le تنوين l'a fait tomber (`مُهْتَدٍ`). `بَنُون`, `بَنِين`, `بَنِى` se réunissent entre eux sous `بَنُون`, sans `ٱبْن` (les livres les mettent à part).

Le féminin en ات n'est pas touché : question à part.

`python -m etude.terminaisons` : écrit `terminaisons.json` (suivi par git, lu par `pairs.base_commune`)."""

from __future__ import annotations

import collections
import json
import re
import sys

from . import corpus as C
from . import pairs as P

LETTRES = "\u0621-\u063a\u0641-\u064a\u0671"           # sans le trait ـ
FINS = {"MP": ("ون", "ين", "و", "ي"), "MD": ("ان", "ين", "ا", "ي"), "FD": ("ان", "ين", "ا", "ي")}
# كِلَا, كِلْتَا : pas le duel d'un mot ; كَفَّيْه, صَدَفَيْن : le singulier n'est pas dans le Coran, et ce qui reste serait confondu avec un verbe (كَفَّ, صَدَفَ)
SANS_SINGULIER = {"كلا", "كلتا", "كفي", "صدفين"}
# la fin du singulier change, ou l'annotation donne pour singulier le pluriel : un par un. {(lettres, racine) : ce qui reste}
UN_PAR_UN = P._ordre({
    ("ابوان", "أبو"): "أَب", ("ابوين", "أبو"): "أَب", ("ابوي", "أبو"): "أَب", ("ابوا", "أبو"): "أَب", ("اخوي", "أخو"): "أَخ", ("اخوين", "أخو"): "أَخ",
    ("مصطفين", "صفو"): "مُصْطَفَي", ("مرجون", "رجو"): "مُرْجَي",
    ("ربانيون", "ربب"): "رَبَّانِيّ", ("ربانيين", "ربب"): "رَبَّانِيّ", ("ذاقون", "ذوق"): "ذَائِق", ("ذاقوا", "ذوق"): "ذَائِق", ("ذاقو", "ذوق"): "ذَائِق",
    ("اعلون", "علو"): "أَعْلَي", ("ملاقو", "لقي"): "مُلَاقِي", ("منجو", "نجو"): "مُنَجِّي", ("موفو", "وفي"): "مُوَفِّي", ("صالو", "صلي"): "صَالِي",
    ("بنون", "بني"): "بَنُون", ("بنين", "بني"): "بَنُون", ("بنو", "بني"): "بَنُون", ("بني", "بني"): "بَنُون",       # sans la fin : le verbe بَنَوْا
    ("عمون", "عمي"): "عَمُون", ("عمين", "عمي"): "عَمُون",                                                       # sans la fin : le verbe عَمُوا
    ("مواقعو", "وقع"): "مُوَاقِع", ("ناسكو", "نسك"): "نَاسِك", ("ناكسو", "نكس"): "نَاكِس",
})
# le lemme de l'annotation garde le ي du complément ; ce sont bien des pluriels (`حَاضِرِى ٱلْمَسْجِد`)
CONSTRUITS = {"حاضري", "عابري", "ظالمي", "محلي", "مقنعي", "مهلكي"}


def squelette(w: str) -> str:
    """Les lettres, sans voyelle ni hamza : pour comparer au lemme, écrit autrement que le texte."""
    w = re.sub("\u064e?\u0670", "ا", w).replace("\u06e5", "و")
    w = re.sub(f"[^{LETTRES}]", "", w)
    w = re.sub("[أإآٱ]", "ا", w)
    return re.sub("ا+", "ا", re.sub("[ؤئء]", "", w)).replace("ى", "ي")


def couper(base: str, lemme: str, sorte: str, racine: str = "") -> tuple[str, str] | None:
    """(ce qui reste, la fin), ou None."""
    s, lem = squelette(base), squelette(lemme)
    if (s, racine) in UN_PAR_UN:
        return UN_PAR_UN[(s, racine)], next(f for f in FINS[sorte] if s.endswith(f))
    if lem in SANS_SINGULIER or (s == lem and sorte == "MP" and s not in CONSTRUITS):
        return None
    duel = sorte != "MP" and lem[-2:] in ("ان", "ين")      # ٱثْنَيْن, كَعْبَيْن : l'annotation ne donne pas de singulier
    for f in FINS[sorte]:
        r = s[:-len(f)]
        if not s.endswith(f) or not ((duel and r == lem[:-2]) or r == lem or r == re.sub("[يا]$", "", lem) or r == re.sub("ة$", "ت", lem)):
            continue
        places = [k for k, c in enumerate(base) if re.match(f"[{LETTRES}\u06e5]", c)]
        reste = re.sub("[\u064b-\u0650\u0652]+$", "", base[:places[-len(f)]])
        if sorte == "MP" and len(f) == 2 and r != lem and lem.endswith("ي"):
            reste += "\u0650ي"                          # مُهْتَدُون : مُهْتَدِى
        return reste, f
    return None


def construire() -> list[dict]:
    words = C.read_tanzil()
    C.attach_morph(words, C.read_morph())
    unites = {r.ref: r for r in C.load().itertuples(index=False)}
    vu: dict = {}
    sans_ya: dict = {}                                  # مُهْتَدٍ : le ي du singulier tombe aussi devant le تنوين
    n = collections.Counter()
    for w in words:
        ref = f"{w.sura}:{w.aya}:{w.pos}"
        e = unites.get(ref) or unites.get(ref + "b")
        g = [g for g in w.segs or [] if not g.is_prefix and not g.is_suffix and g.tag == "N"]
        sorte = next((x for x in FINS if g and x in g[0].feats), None)
        if e is None or not g or not isinstance(e.root, str):
            continue
        if not sorte:
            b = P.base_ecrite(e.form, e.base, e.root)
            sans_ya[(b, e.root)] = sans_ya.get((b, e.root), 0) + 1
            continue
        b = P.base_ecrite(e.form, e.base, e.root)
        lemme = next(x[4:] for x in g[0].feats if x.startswith("LEM:"))
        c = couper(b, lemme, sorte, e.root)
        if c:
            k = (b, e.root)
            nom = re.sub("ت$", "ة", c[0])                # مَرَّتَيْن : مَرَّة, et non le verbe مَرَّت
            x = {"base": b, "racine": e.root, "reste": nom if (nom, e.root) in P.NOMS_COMME_UN_VERBE else P.base_ecrite(c[0], c[0], e.root), "fin": c[1], "lemme": lemme, "sorte": sorte}
            if k in vu and vu[k]["reste"] != x["reste"]:
                raise ValueError(f"terminaisons : {k} se coupe de deux façons")
            vu.setdefault(k, x)
            n[k] += 1
    restes = {(x["reste"], x["racine"]) for x in vu.values()}
    for (b, r), c in sans_ya.items():
        if (b + "\u0650ي", r) in restes:
            vu[(b, r)] = {"base": b, "racine": r, "reste": b + "\u0650ي", "fin": "", "lemme": "", "sorte": "ي"}
            n[(b, r)] = c
    return [vu[k] | {"mots": n[k]} for k in sorted(vu, key=lambda k: (-n[k], k))]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t = construire()
    P.TERMINAISONS.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in t) + "\n]\n", encoding="utf-8", newline="\n")
    print(len(t), "bases,", sum(x["mots"] for x in t), "mots ; restes différents :", len({(x["reste"], x["racine"]) for x in t}))


if __name__ == "__main__":
    main()

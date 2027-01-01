"""The other riwayat as a check on the results (SPEC §2.9, status « robuste »; QUESTIONS.md, Q47).

The differences between the base text and the 7 other riwayat (table `variants`, letters
only) are of two natures, which the letters alone do not tell apart:

    lecture        another word is read (يُغَشِّيكُمُ / يَغْشَاكُمُ)
    prononciation  the same word, pronounced otherwise and so written otherwise
                   (أَرَءَيْتُمْ / أَرَٰٓيْتُمْ, the hamza lightened)

The author classes each *type* of difference (the same change of letters on the same word,
wherever and in whichever riwaya it occurs) when he meets it. His choices go to
data/classement_variantes.yaml, his file. A type not classed yet counts as a reading, out
of prudence. Pronunciation types are kept apart and do not count.

A result is robust (ثابت في كل الروايات) when it is established by the statistics and no
counted difference touches the words it rests on, in any of the riwayat compared.
"""

from __future__ import annotations

import hashlib
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

from .sources import PROJECT_ROOT

LECTURE, PRONONCIATION = "lecture", "prononciation"
CHOICES = (LECTURE, PRONONCIATION)
CLASSES_PATH = PROJECT_ROOT / "data" / "classement_variantes.yaml"
ANALYSED = ("lettres", "mots", "mot_en_plus", "mot_en_moins")


@dataclass(frozen=True)
class Occurrence:
    riwaya: str
    ref: str  # sura:aya:pos of the first base word concerned
    base_text: str
    variant_text: str
    first_word_id: int
    last_word_id: int
    kind: str

    @property
    def replaced(self) -> range:
        """Base words it changes or removes; an added word changes none."""
        return range(0) if self.kind == "mot_en_plus" else range(self.first_word_id, self.last_word_id + 1)


@dataclass(frozen=True)
class VariantType:
    id: str  # V001… by decreasing number of occurrences
    base_skeleton: str
    variant_skeleton: str
    occurrences: tuple[Occurrence, ...]

    @property
    def key(self) -> tuple[str, str]:
        return self.base_skeleton, self.variant_skeleton

    @property
    def label(self) -> str:
        sample = self.occurrences[0]
        return f"{sample.base_text or '∅'} → {sample.variant_text or '∅'}"

    @property
    def riwayat(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(o.riwaya for o in self.occurrences))

    @property
    def refs(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(o.ref for o in self.occurrences))


def is_built(connection: sqlite3.Connection) -> bool:
    return connection.execute("SELECT 1 FROM sqlite_master WHERE name = 'variants'").fetchone() is not None


def riwayat(connection: sqlite3.Connection) -> list[str]:
    """The riwayat compared with the base text (the calibration file left out)."""
    if not is_built(connection):
        return []
    return [r for (r,) in connection.execute("SELECT id FROM riwayat WHERE role = 'reading' ORDER BY rowid")]


_TYPES: dict[str, list[VariantType]] = {}


def types(connection: sqlite3.Connection) -> list[VariantType]:
    """Every type of difference, the most frequent first. Read once per database."""
    (path,) = [row[2] for row in connection.execute("PRAGMA database_list") if row[1] == "main"]
    if path in _TYPES:
        return _TYPES[path]
    if not is_built(connection):
        return []
    grouped: dict[tuple[str, str], list[Occurrence]] = defaultdict(list)
    rows = connection.execute(
        f"""SELECT v.base_skeleton, v.variant_skeleton, v.riwaya, w.ref, v.base_text, v.variant_text,
                   v.first_word_id, v.last_word_id, v.kind
            FROM variants v JOIN riwayat r ON r.id = v.riwaya JOIN words w ON w.id = v.first_word_id
            WHERE r.role = 'reading' AND v.kind IN ({",".join("?" * len(ANALYSED))})
            ORDER BY v.first_word_id, r.rowid""",
        ANALYSED,
    )
    for base, variant, *rest in rows:
        grouped[(base, variant)].append(Occurrence(*rest))
    ordered = sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0]))
    found = [VariantType(f"V{n:03d}", base, variant, tuple(occ)) for n, ((base, variant), occ) in enumerate(ordered, start=1)]
    if path:  # an in-memory database is not cached
        _TYPES[path] = found
    return found


def find(connection: sqlite3.Connection, name: str) -> VariantType | None:
    return next((v for v in types(connection) if v.id == name.strip().upper()), None)


def word_ids(connection: sqlite3.Connection, word_refs) -> set[int]:
    refs = list(dict.fromkeys(word_refs))
    found: set[int] = set()
    for start in range(0, len(refs), 500):
        chunk = refs[start : start + 500]
        found |= {i for (i,) in connection.execute(f"SELECT id FROM words WHERE ref IN ({','.join('?' * len(chunk))})", chunk)}
    return found


def types_touching(connection: sqlite3.Connection, words: set[int]) -> list[VariantType]:
    """Types of which at least one occurrence changes one of these words (or is added among them)."""
    return [
        v for v in types(connection)
        if any(words.intersection(o.replaced) or (o.kind == "mot_en_plus" and o.first_word_id in words) for o in v.occurrences)
    ]  # fmt: skip


# --- The author's classes -----------------------------------------------------------


def load_classes(path: Path | None = None) -> dict[tuple[str, str], dict]:
    path = path or CLASSES_PATH
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8") as f:
        entries = (yaml.safe_load(f) or {}).get("classement", [])
    return {(e["squelette_hafs"], e["squelette_riwaya"]): e for e in entries}


def save_class(
    variant: VariantType,
    choice: str,
    author: str,
    justification: str = "",
    reference: str = "",
    path: Path | None = None,
    today: date | None = None,
) -> dict:
    """Write the author's class of a type of difference; a later choice on the same type replaces it."""
    if choice not in CHOICES:
        raise ValueError(f"classe inconnue : {choice!r} (attendu : {', '.join(CHOICES)})")
    if not author.strip():
        raise ValueError("un classement a besoin d'un auteur")
    path = path or CLASSES_PATH
    entry = {
        "ecart": variant.label,
        "squelette_hafs": variant.base_skeleton,
        "squelette_riwaya": variant.variant_skeleton,
        "riwayat": list(variant.riwayat),
        "occurrences": len(variant.occurrences),
        "classe": choice,
        "auteur": author.strip(),
        "date": (today or date.today()).isoformat(),
        "justification": justification.strip(),
        "reference": reference.strip(),
    }
    entries = {**load_classes(path), variant.key: entry}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            "# Classement des écarts entre riwāyāt (QUESTIONS.md, Q47). Fichier de l'auteur.\n"
            "# classe : lecture (un autre mot est lu ; compte pour la robustesse) | prononciation (mis à part).\n"
        )
        yaml.safe_dump({"classement": list(entries.values())}, f, allow_unicode=True, sort_keys=False)
    return entry


def digest(path: Path | None = None) -> str:
    """Fingerprint of the classes, so that a study says which classes it was computed with."""
    path = path or CLASSES_PATH
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10] if path.is_file() else "aucun"


def counts(variant: VariantType, classes: dict[tuple[str, str], dict]) -> bool:
    """Does this type count against robustness? Yes unless the author classed it as pronunciation."""
    entry = classes.get(variant.key)
    return entry is None or entry["classe"] == LECTURE


# --- Robustness -----------------------------------------------------------------------


def touched_by(connection: sqlite3.Connection, words: set[int], classes: dict | None = None) -> tuple[str, ...]:
    """Riwayat in which a counted difference changes one of these words."""
    classes = load_classes() if classes is None else classes
    touched = {
        o.riwaya
        for v in types(connection)
        if counts(v, classes)
        for o in v.occurrences
        if words.intersection(o.replaced)
    }
    return tuple(r for r in riwayat(connection) if r in touched)


# --- What the author sees -------------------------------------------------------------


def class_label(variant: VariantType, classes: dict) -> str:
    from .labels import t

    entry = classes.get(variant.key)
    if entry is None:
        return t("rv_unclassed")
    return t("rv_classed", choice=t("rv_" + entry["classe"]), author=entry["auteur"], date=entry["date"])


def section(connection: sqlite3.Connection, words: set[int], detail: bool = False) -> list[str]:
    """Markdown lines: the differences of the riwayat in the segments studied, with their class."""
    from .labels import t

    names = riwayat(connection)
    if not names:
        return []
    found = types_touching(connection, words)
    classes = load_classes()
    lines = [f"### {t('rv_title')}", "", t("rv_scope", n=len(names), names="، ".join(names)), ""]
    if not found:
        return lines + [t("rv_none", n=len(names)), ""]
    counted = [v for v in found if counts(v, classes)]
    lines += [t("rv_count", n=len(found), m=len(counted)), ""]
    lines += [f"| {t('rv_type')} | {t('rv_change')} | {t('rv_riwayat')} | {t('rv_places')} | {t('rv_class')} |", "|---|---|---|---|---|"]
    shown = found if detail else found[:12]
    for v in shown:
        refs = "، ".join(v.refs[:4]) + ("…" if len(v.refs) > 4 else "")
        lines.append(f"| {v.id} | {v.label} | {'، '.join(v.riwayat)} | {refs} | {class_label(v, classes)} |")
    if len(found) > len(shown):
        lines.append(f"| … {len(found) - len(shown)} | | | | |")
    lines += ["", t("rv_hint", id=found[0].id), ""]
    return lines


def summaries(connection: sqlite3.Connection, words: set[int]) -> list[dict]:
    """The types touching these words, as the page shows them."""
    classes = load_classes()
    found = []
    for v in types_touching(connection, words):
        entry = classes.get(v.key)
        found.append({
            "id": v.id,
            "label": v.label,
            "riwayat": list(v.riwayat),
            "refs": list(v.refs),
            "class": entry["classe"] if entry else None,
            "author": entry["auteur"] if entry else None,
            "date": entry["date"] if entry else None,
        })
    return found

"""Roots on which the two annotations disagree, and the author's decisions (QUESTIONS.md, Q46).

The original corpus (QAC) and its corrected fork give another root to 757 words, in a
few dozen *cases* (one pair "root of the corpus → root of the fork" per case): for
instance ٱلنَّاس, filed under نوس by the corpus and under أنس by the fork.

The author decides each case when he meets it: keep the root of the corpus, or take
the root of the fork. Decisions are written in data/arbitrages_racines.yaml, the
author's file, and applied everywhere through the table `stem_roots`: the root of
every stem as the analysis sees it. A case not decided keeps the root of the corpus
(`roots.default` in config.yaml). Nothing here decides for the author.

Witnesses: for each candidate root, the article of لسان العرب under that root is
searched for the word; the passage is shown when found, and its absence said.
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

from .alt_roots import fold_hamza
from .normalize import LETTERS
from .sources import PROJECT_ROOT

ORIGINE, CORRIGEE = "origine", "corrigee"
CHOICES = (ORIGINE, CORRIGEE)
ARBITRATIONS_PATH = PROJECT_ROOT / "data" / "arbitrages_racines.yaml"
LISAN_PATH = PROJECT_ROOT / "data" / "raw" / "openiti" / "0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown"
NO_ROOT = "∅"

SCHEMA = """
DROP TABLE IF EXISTS stem_roots;
-- The root of each stem as the analysis sees it: the corpus, except where the author
-- decided for the corrected fork (data/arbitrages_racines.yaml).
CREATE TABLE stem_roots (
    word_id  INTEGER NOT NULL REFERENCES words (id),
    seg_no   INTEGER NOT NULL,
    root     TEXT NOT NULL,
    source   TEXT NOT NULL,          -- origine | corrigee
    PRIMARY KEY (word_id, seg_no)
);
CREATE INDEX stem_roots_by_root ON stem_roots (root);
"""


@dataclass(frozen=True)
class Case:
    id: str  # C01, C02… by decreasing number of words
    kind: str  # added | removed | changed
    qac_roots: str  # space-separated, as in the corpus ("" when it gives none)
    alt_roots: str  # space-separated, as in the fork
    word_ids: tuple[int, ...]
    forms: tuple[tuple[str, int], ...]  # forms of its words, most frequent first
    refs: tuple[str, ...]  # references of its words, in text order

    @property
    def key(self) -> tuple[str, str]:
        return self.qac_roots, self.alt_roots

    @property
    def label(self) -> str:
        return f"{self.qac_roots or NO_ROOT} → {self.alt_roots or NO_ROOT}"

    def roots(self, choice: str) -> list[str]:
        """Roots its words carry under a choice, written as the corpus writes roots."""
        chosen = self.qac_roots if choice == ORIGINE else self.alt_roots
        return [fold_hamza(root) for root in chosen.split()]


# --- Cases --------------------------------------------------------------------


def cases(connection: sqlite3.Connection) -> list[Case]:
    """Every case of disagreement, the largest first. Empty when the index was not built."""
    if not connection.execute("SELECT 1 FROM sqlite_master WHERE name = 'root_differences'").fetchone():
        return []
    words: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for word_id, kind, qac_roots, alt_roots in connection.execute(
        "SELECT word_id, kind, qac_roots, alt_roots FROM root_differences ORDER BY word_id"
    ):
        words[(kind, qac_roots, alt_roots)].append(word_id)
    ordered = sorted(words.items(), key=lambda item: (-len(item[1]), item[0][1], item[0][2]))
    found = []
    for number, ((kind, qac_roots, alt_roots), word_ids) in enumerate(ordered, start=1):
        marks = ",".join("?" * len(word_ids))
        rows = connection.execute(
            f"SELECT u.form, w.ref FROM units u JOIN words w ON w.id = u.word_id WHERE u.word_id IN ({marks}) "
            "AND u.part != 1 ORDER BY u.id",
            word_ids,
        ).fetchall()
        forms = Counter(form for form, _ in rows)
        found.append(
            Case(f"C{number:02d}", kind, qac_roots, alt_roots, tuple(word_ids), tuple(forms.most_common()), tuple(ref for _, ref in rows))
        )
    return found


def find(connection: sqlite3.Connection, name: str) -> Case | None:
    """A case by its identifier (C01) or by its label (نوس → أنس)."""
    name = name.strip()
    return next((c for c in cases(connection) if c.id == name.upper() or c.label == name), None)


def cases_for_root(connection: sqlite3.Connection, root: str) -> list[Case]:
    """Cases whose words this root may hold under one choice or the other."""
    root = fold_hamza(root)
    return [c for c in cases(connection) if root in c.roots(ORIGINE) or root in c.roots(CORRIGEE)]


def cases_for_form(connection: sqlite3.Connection, form: str) -> list[Case]:
    """Cases holding at least one cell of this form."""
    return [c for c in cases(connection) if any(f == form for f, _ in c.forms)]


# --- The author's decisions ---------------------------------------------------


def load_arbitrations(path: Path | None = None) -> dict[tuple[str, str], dict]:
    path = path or ARBITRATIONS_PATH
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8") as f:
        entries = (yaml.safe_load(f) or {}).get("arbitrages", [])
    return {(e["racine_origine"], e["racine_corrigee"]): e for e in entries}


def save_arbitration(
    case: Case,
    choice: str,
    author: str,
    justification: str = "",
    reference: str = "",
    path: Path | None = None,
    today: date | None = None,
) -> dict:
    """Write the author's decision on a case; a later decision on the same case replaces it."""
    if choice not in CHOICES:
        raise ValueError(f"choix inconnu : {choice!r} (attendu : {', '.join(CHOICES)})")
    if not author.strip():
        raise ValueError("une décision a besoin d'un auteur")
    path = path or ARBITRATIONS_PATH
    entry = {
        "cas": case.label,
        "racine_origine": case.qac_roots,
        "racine_corrigee": case.alt_roots,
        "mots": len(case.word_ids),
        "choix": choice,
        "auteur": author.strip(),
        "date": (today or date.today()).isoformat(),
        "justification": justification.strip(),
        "reference": reference.strip(),
    }
    entries = {**load_arbitrations(path), case.key: entry}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            "# Arbitrages de racines (QUESTIONS.md, Q46). Fichier de l'auteur : chaque entrée est une\n"
            "# décision prise en étudiant un cas. choix : origine (corpus QAC) | corrigee (version corrigée).\n"
        )
        yaml.safe_dump({"arbitrages": list(entries.values())}, f, allow_unicode=True, sort_keys=False)
    return entry


def choice_of(case: Case, arbitrations: dict[tuple[str, str], dict], default: str = ORIGINE) -> str:
    entry = arbitrations.get(case.key)
    return entry["choix"] if entry else default


def digest(path: Path | None = None) -> str:
    """Fingerprint of the decisions, so that a result says which decisions it was computed with."""
    path = path or ARBITRATIONS_PATH
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10] if path.is_file() else "aucun"


# --- Applying them ------------------------------------------------------------


def apply(connection: sqlite3.Connection, default: str = ORIGINE, path: Path | None = None) -> dict[str, int]:
    """Fill `stem_roots`: the corpus roots, then the corrected ones for the cases decided so."""
    arbitrations = load_arbitrations(path)
    connection.executescript(SCHEMA)
    connection.execute(
        "INSERT INTO stem_roots SELECT word_id, seg_no, root, 'origine' FROM word_segments "
        "WHERE kind = 'stem' AND root IS NOT NULL"
    )
    changed_words = 0
    for case in cases(connection):
        if choice_of(case, arbitrations, default) != CORRIGEE:
            continue
        roots = case.roots(CORRIGEE)
        for word_id in case.word_ids:
            stems = [n for (n,) in connection.execute(
                "SELECT seg_no FROM word_segments WHERE word_id = ? AND kind = 'stem' ORDER BY seg_no", (word_id,)
            )]
            connection.execute("DELETE FROM stem_roots WHERE word_id = ?", (word_id,))
            connection.executemany(
                "INSERT INTO stem_roots VALUES (?, ?, ?, 'corrigee')", [(word_id, n, r) for n, r in zip(stems, roots)]
            )
            changed_words += 1
    decided = sum(1 for c in cases(connection) if c.key in arbitrations)
    connection.execute(
        "INSERT OR REPLACE INTO meta VALUES ('root_arbitrations', ?)",
        (f"{decided} cas tranchés, empreinte {digest(path)}",),
    )
    connection.commit()
    return {"cas de racines divergentes": len(cases(connection)), "cas tranchés": decided, "mots rangés sous la racine corrigée": changed_words}


# --- Both possibilities side by side --------------------------------------------


def forms_under(connection: sqlite3.Connection, root: str, case: Case) -> list[tuple[str, int, int]]:
    """Forms of a root with the case decided each way: (form, occurrences origine, occurrences corrigée).

    The other cases stay as they are now; only the words of this case move.
    """
    root = fold_hamza(root)
    in_case = set(case.word_ids)
    rows = connection.execute(
        """SELECT u.word_id, u.form FROM units u JOIN stem_roots r ON r.word_id = u.word_id
           WHERE r.root = ? AND u.part != 1 AND u.aya > 0 GROUP BY u.id""",
        (root,),
    ).fetchall()
    common = Counter(form for word_id, form in rows if word_id not in in_case)
    marks = ",".join("?" * len(case.word_ids))
    case_forms = Counter(
        form for (form,) in connection.execute(
            f"SELECT u.form FROM units u WHERE u.word_id IN ({marks}) AND u.part != 1 AND u.aya > 0", case.word_ids
        )
    )
    counts = {choice: common + (case_forms if root in case.roots(choice) else Counter()) for choice in CHOICES}
    forms = sorted(set(counts[ORIGINE]) | set(counts[CORRIGEE]), key=lambda f: (-max(counts[ORIGINE][f], counts[CORRIGEE][f]), f))
    return [(form, counts[ORIGINE][form], counts[CORRIGEE][form]) for form in forms]


# --- Witnesses in لسان العرب ----------------------------------------------------

_HEADING = re.compile(r"^### \$ ([^:]+):")
_MARKS = re.compile("[ً-ٰٟـ]")


def _bare(text: str) -> str:
    return _MARKS.sub("", text).replace("ٱ", "ا")


@lru_cache(maxsize=1)
def _lisan_articles(path: Path = LISAN_PATH) -> dict[str, list[tuple[int, str]]]:
    """Articles of لسان العرب by root heading: list of (line number, text) for each line."""
    articles: dict[str, list[tuple[int, str]]] = {}
    current: list[tuple[int, str]] | None = None
    if not path.is_file():
        return articles
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            heading = _HEADING.match(line)
            if heading:
                current = articles.setdefault(_bare(heading.group(1)).strip(), [])
            if current is not None:
                current.append((number, line.lstrip("#~$ ").rstrip()))
    return articles


@dataclass(frozen=True)
class Witness:
    root: str  # heading looked for
    found_article: bool
    line: int | None  # line of the passage in the dictionary file
    passage: str  # around the first mention of the word in the article; empty if none


def _spellings(root: str) -> list[str]:
    """The heading as لسان العرب may write it: as given, and with a hamza for an alef of the corpus notation."""
    found = [root]
    if "ا" in root:
        found += [root.replace("ا", "أ", 1), root.replace("ا", "ء")]
    return list(dict.fromkeys(found))


def witnesses(case: Case, path: Path | None = None) -> list[Witness]:
    """For each candidate root, the passage of its article in لسان العرب that names the word of the case."""
    articles = _lisan_articles(path or LISAN_PATH)
    form = _bare(case.forms[0][0]) if case.forms else ""
    stem = form[2:] if form.startswith("ال") else form
    word = re.compile(rf"(?<![{''.join(sorted(LETTERS))}])(?:[وفبلك]?(?:ال)?){re.escape(stem)}(?![{''.join(sorted(LETTERS))}])")
    found = []
    for root in dict.fromkeys(case.qac_roots.split() + case.alt_roots.split()):
        heading = next((s for s in _spellings(root) if s in articles), None)
        if heading is None:
            found.append(Witness(root, False, None, ""))
            continue
        for number, text in articles[heading]:
            match = word.search(_bare(text)) if stem else None
            if match:
                bare = _bare(text)
                start = max(0, match.start() - 90)
                found.append(Witness(root, True, number, bare[start : match.end() + 140].strip()))
                break
        else:
            found.append(Witness(root, True, None, ""))
    return found


# --- What the author sees ---------------------------------------------------------


def _choice_label(case: Case, choice: str) -> str:
    from .labels import t

    root = case.qac_roots if choice == ORIGINE else case.alt_roots
    return t("rc_choice_" + choice, root=root or NO_ROOT)


def notice(connection: sqlite3.Connection, root: str | None = None, form: str | None = None) -> list[str]:
    """Markdown lines put at the top of a result when it touches a case (empty otherwise)."""
    from .labels import t

    found = cases_for_root(connection, root) if root else cases_for_form(connection, form) if form else []
    if not found:
        return []
    arbitrations = load_arbitrations()
    lines = [f"> **{t('rc_notice', n=len(found))}**", ">"]
    for case in found:
        entry = arbitrations.get(case.key)
        state = t("rc_decided", choice=_choice_label(case, entry["choix"]), author=entry["auteur"], date=entry["date"]) if entry else t("rc_undecided")
        lines.append(
            f"> - {case.id} : {case.label} — {len(case.word_ids)} {t('rc_words')} ({'، '.join(f for f, _ in case.forms[:3])}) — {state}"
        )
    lines += [">", f"> {t('rc_open_hint', case=found[0].id)}", ""]
    return lines


def render(connection: sqlite3.Connection, case: Case, meta: dict[str, str], root: str | None = None, commands: bool = True) -> str:
    """A case in full: the two roots, the forms each choice gives, the witnesses; with `commands`, how to decide it."""
    from .labels import meta_line, t

    entry = load_arbitrations().get(case.key)
    lines = [
        f"# {t('rc_title')} — {case.id}",
        "",
        meta_line(meta),
        "",
        f"| {t('rc_origin')} | {t('rc_corrected')} | {t('rc_words')} | {t('forms')} |",
        "|---|---|---|---|",
        f"| {case.qac_roots or NO_ROOT} | {case.alt_roots or NO_ROOT} | {len(case.word_ids)} | "
        + "، ".join(f"{f} ({n})" for f, n in case.forms[:6]) + " |",
        "",
        f"**{t('rc_state')}** : "
        + (t("rc_decided", choice=_choice_label(case, entry["choix"]), author=entry["auteur"], date=entry["date"]) if entry else t("rc_undecided")),
    ]
    if entry and entry.get("justification"):
        lines.append(f"{t('rc_justification')} : {entry['justification']}")
    if entry and entry.get("reference"):
        lines.append(f"{t('rc_reference')} : {entry['reference']}")

    roots = [root] if root else list(dict.fromkeys(case.roots(ORIGINE) + case.roots(CORRIGEE)))
    for studied in roots:
        rows = forms_under(connection, studied, case)
        changed = [row for row in rows if row[1] != row[2]]
        total = (sum(r[1] for r in rows), sum(r[2] for r in rows))
        lines += ["", f"## {t('rc_forms_title', root=studied)}", "",
                  f"| {t('form')} | {_choice_label(case, ORIGINE)} | {_choice_label(case, CORRIGEE)} |", "|---|---|---|"]
        lines += [f"| {form} | {a} | {b} |" for form, a, b in changed]
        lines += [f"| {t('rc_unchanged', n=len(rows) - len(changed))} | | |", f"| **{t('rc_total')}** | **{total[0]}** | **{total[1]}** |"]

    lines += ["", f"## {t('rc_witness_title')}", ""]
    for w in witnesses(case):
        if not w.found_article:
            lines.append(f"- {t('rc_witness_no_article', root=w.root)}")
        elif w.line is None:
            lines.append(f"- {t('rc_witness_no_word', root=w.root)}")
        else:
            lines.append(f"- {t('rc_witness_found', root=w.root, line=w.line)} : « {w.passage} »")
    lines += ["", t("rc_witness_note"), ""]
    if commands:
        lines += [f"## {t('rc_decide_title')}", "",
                  f"`python -m quran_harness arbitrer {case.id} origine --auteur …`  ({_choice_label(case, ORIGINE)})", "",
                  f"`python -m quran_harness arbitrer {case.id} corrigee --auteur …`  ({_choice_label(case, CORRIGEE)})", ""]
    return "\n".join(lines)


def render_list(connection: sqlite3.Connection, meta: dict[str, str], root: str | None = None) -> str:
    from .labels import meta_line, t

    found = cases_for_root(connection, root) if root else cases(connection)
    arbitrations = load_arbitrations()
    lines = [f"# {t('rc_list_title')}", "", meta_line(meta), "",
             f"| {t('rc_case')} | {t('rc_origin')} | {t('rc_corrected')} | {t('rc_words')} | {t('forms')} | {t('rc_state')} |",
             "|---|---|---|---|---|---|"]
    for case in found:
        entry = arbitrations.get(case.key)
        state = _choice_label(case, entry["choix"]) if entry else t("rc_undecided_short")
        lines.append(f"| {case.id} | {case.qac_roots or NO_ROOT} | {case.alt_roots or NO_ROOT} | {len(case.word_ids)} | "
                     f"{'، '.join(f for f, _ in case.forms[:3])} | {state} |")
    if not found:
        lines.append(f"| {t('rc_none')} | | | | | |")
    return "\n".join(lines) + "\n"

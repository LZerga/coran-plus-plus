"""Roots on which the two annotations disagree, decided by the author when he meets them (Q46).

The tests work on a copy of the test database and on a temporary decisions file: the
author's file data/arbitrages_racines.yaml is never read nor written here.
"""

import shutil
import sqlite3
from datetime import date

import pytest
from fastapi.testclient import TestClient

from quran_harness import __main__ as cli
from quran_harness import ingest, root_cases, root_identity, study
from quran_harness.buckwalter import to_arabic
from quran_harness.config import load_config
from quran_harness.root_cases import CORRIGEE, ORIGINE
from quran_harness.units import forms_of_root
from quran_harness.web import create_app

NAS = to_arabic("{ln~aAs")  # ٱلنَّاس, its form in the cells (no final vowel)
NWS, ANS = to_arabic("nws"), to_arabic("Ans")  # roots as the corpus writes them


@pytest.fixture(autouse=True)
def fresh_decisions(tmp_path, monkeypatch):
    """Each test starts with no decision at all."""
    monkeypatch.setattr(root_cases, "ARBITRATIONS_PATH", tmp_path / "decisions" / "arbitrages_racines.yaml")


@pytest.fixture
def copy(built_db, tmp_path):
    """A copy of the test database that a test may change."""
    path = tmp_path / "quran.db"
    shutil.copy(built_db, path)
    connection = sqlite3.connect(path)
    yield path, connection
    connection.close()


def counts(connection, root: str) -> dict[str, int]:
    return {f.form: f.occurrences for f in forms_of_root(connection, root)}


# --- Cases --------------------------------------------------------------------


def test_cases_of_disagreement(db):
    cases = root_cases.cases(db)
    assert len(cases) == 29
    assert sum(len(c.word_ids) for c in cases) == 757
    assert [c.id for c in cases] == [f"C{n:02d}" for n in range(1, 30)]
    assert [len(c.word_ids) for c in cases] == sorted((len(c.word_ids) for c in cases), reverse=True)
    first = cases[0]
    assert (first.label, first.kind, len(first.word_ids)) == (f"{NWS} → {to_arabic('>ns')}", "changed", 241)
    assert first.forms[0] == (NAS, 187)
    assert root_cases.find(db, "c01") == first and root_cases.find(db, first.label) == first
    assert root_cases.find(db, "C99") is None


def test_a_case_is_found_from_either_root_and_from_its_forms(db):
    assert [c.id for c in root_cases.cases_for_root(db, to_arabic(">ns"))] == ["C01"]
    assert [c.id for c in root_cases.cases_for_root(db, NWS)] == ["C01"]
    assert [c.id for c in root_cases.cases_for_form(db, NAS)] == ["C01"]
    assert root_cases.cases_for_root(db, to_arabic("qdr")) == []


# --- By default the corpus root holds -----------------------------------------


def test_undecided_case_keeps_the_root_of_the_corpus(db):
    assert counts(db, NWS)[NAS] == 187
    assert NAS not in counts(db, ANS)
    sources = dict(db.execute("SELECT source, count(*) FROM stem_roots GROUP BY source"))
    assert sources == {ORIGINE: sources[ORIGINE]}  # nothing taken from the fork


def test_both_possibilities_side_by_side(db):
    case = root_cases.find(db, "C01")
    rows = {form: (a, b) for form, a, b in root_cases.forms_under(db, ANS, case)}
    assert rows[NAS] == (0, 187)
    assert all(a == b for form, (a, b) in rows.items() if form not in dict(case.forms))  # only the case moves
    assert {form: (a, b) for form, a, b in root_cases.forms_under(db, NWS, case)}[NAS] == (187, 0)


# --- Decisions ------------------------------------------------------------------


def test_a_decision_is_written_and_a_later_one_replaces_it(db, tmp_path):
    path = tmp_path / "arbitrages.yaml"
    case = root_cases.find(db, "C01")
    root_cases.save_arbitration(case, ORIGINE, "L. Z.", path=path, today=date(2026, 10, 27))
    root_cases.save_arbitration(case, CORRIGEE, "L. Z.", "origine أناس", "الصحاح، مادة نوس", path=path, today=date(2026, 10, 28))
    (entry,) = root_cases.load_arbitrations(path).values()
    assert (entry["choix"], entry["date"], entry["mots"], entry["reference"]) == (CORRIGEE, "2026-10-28", 241, "الصحاح، مادة نوس")
    assert root_cases.choice_of(case, root_cases.load_arbitrations(path)) == CORRIGEE
    assert root_cases.choice_of(root_cases.find(db, "C02"), root_cases.load_arbitrations(path)) == ORIGINE
    with pytest.raises(ValueError):
        root_cases.save_arbitration(case, "autre", "L. Z.", path=path)
    with pytest.raises(ValueError):
        root_cases.save_arbitration(case, ORIGINE, "  ", path=path)


def test_deciding_for_the_fork_moves_the_words_everywhere(copy, tmp_path):
    _, connection = copy
    path = tmp_path / "arbitrages.yaml"
    case = root_cases.find(connection, "C01")
    root_cases.save_arbitration(case, CORRIGEE, "L. Z.", path=path)
    report = root_cases.apply(connection, path=path)
    assert (report["cas tranchés"], report["mots rangés sous la racine corrigée"]) == (1, 241)
    assert counts(connection, ANS)[NAS] == 187 and NAS not in counts(connection, NWS)
    identity = root_identity.identity(connection, to_arabic(">ns"))
    assert NAS in root_identity.render(identity, dict(connection.execute("SELECT key, value FROM meta")))
    meta = dict(connection.execute("SELECT key, value FROM meta"))
    assert meta["root_arbitrations"].startswith("1 cas tranchés, empreinte ")
    # deciding back restores the corpus
    root_cases.save_arbitration(case, ORIGINE, "L. Z.", path=path)
    root_cases.apply(connection, path=path)
    assert counts(connection, NWS)[NAS] == 187 and NAS not in counts(connection, ANS)


def test_a_root_removed_or_added_by_the_fork(copy, tmp_path):
    _, connection = copy
    path = tmp_path / "arbitrages.yaml"
    removed = next(c for c in root_cases.cases(connection) if c.kind == "removed")
    added = next(c for c in root_cases.cases(connection) if c.kind == "added" and c.alt_roots == to_arabic("ywm"))
    for case in (removed, added):
        root_cases.save_arbitration(case, CORRIGEE, "L. Z.", path=path)
    root_cases.apply(connection, path=path)
    marks = ",".join("?" * len(removed.word_ids))
    assert connection.execute(f"SELECT count(*) FROM stem_roots WHERE word_id IN ({marks})", removed.word_ids).fetchone()[0] == 0
    yawm = counts(connection, to_arabic("ywm"))
    assert sum(yawm.get(form, 0) for form, _ in added.forms) == len(added.word_ids)


def test_a_study_made_after_a_decision_gets_another_fingerprint(tmp_path, monkeypatch):
    config = load_config()
    before = study.settings_hash(config)
    monkeypatch.setattr(root_cases, "ARBITRATIONS_PATH", tmp_path / "arbitrages.yaml")
    (tmp_path / "arbitrages.yaml").write_text("arbitrages: []\n", encoding="utf-8")
    assert study.settings_hash(config) != before


# --- What the author sees ---------------------------------------------------------


def test_witness_of_lisan_al_arab(db):
    witnesses = {w.root: w for w in root_cases.witnesses(root_cases.find(db, "C01"))}
    assert set(witnesses) == {NWS, to_arabic(">ns")}
    nws = witnesses[NWS]
    assert nws.found_article and nws.line == 121219 and "وأصله أناس" in nws.passage


def test_notice_and_case_view(db):
    meta = dict(db.execute("SELECT key, value FROM meta"))
    lines = root_cases.notice(db, root=to_arabic(">ns"))
    assert lines and "C01" in "\n".join(lines) and "لم يُحسم" in "\n".join(lines)
    assert root_cases.notice(db, root=to_arabic("qdr")) == []
    text = root_cases.render(db, root_cases.find(db, "C01"), meta, ANS)
    assert "| **المجموع** |" in text and "121219" in text and "arbitrer C01 corrigee" in text
    listing = root_cases.render_list(db, meta)
    assert listing.count("\n| C") == 29


# --- Command line and page ----------------------------------------------------------


def test_command_line(copy, monkeypatch, capsys):
    path, _ = copy
    monkeypatch.setattr(ingest, "DB_PATH", path)
    assert cli.main(["racines-divergentes", "--racine", to_arabic(">ns")]) == 0
    assert "C01" in capsys.readouterr().out
    assert cli.main(["cas-racine", "C01"]) == 0
    assert "ما في لسان العرب" in capsys.readouterr().out
    assert cli.main(["identite", to_arabic(">ns")]) == 0
    assert "تنبيه" in capsys.readouterr().out
    assert cli.main(["arbitrer", "C01", "corrigee", "--auteur", "L. Z.", "--reference", "الصحاح، مادة نوس"]) == 0
    assert "حُفظ الحكم" in capsys.readouterr().out
    assert root_cases.load_arbitrations()[(NWS, to_arabic(">ns"))]["choix"] == CORRIGEE
    with sqlite3.connect(path) as connection:
        assert counts(connection, ANS)[NAS] == 187
    assert cli.main(["cas-racine", "C99"]) == 1


def test_page(copy):
    path, _ = copy
    client = TestClient(create_app(path))
    body = client.get("/api/racine", params={"q": to_arabic(">ns")}).json()
    assert [c["id"] for c in body["cases"]] == ["C01"] and body["cases"][0]["choice"] is None
    case = client.get("/api/cas", params={"id": "C01", "racine": to_arabic(">ns")}).json()
    assert case["case"]["words"] == 241 and "<table>" in case["html"]
    assert client.get("/api/racine", params={"q": to_arabic("qdr")}).json()["cases"] == []
    saved = client.post("/api/arbitrage", json={"cas": "C01", "choix": "corrigee", "auteur": "L. Z."})
    assert saved.status_code == 200 and saved.json()["report"]["cas tranchés"] == 1
    after = client.get("/api/racine", params={"q": to_arabic(">ns")}).json()
    assert after["cases"][0]["choice"] == CORRIGEE
    assert NAS in [f["form"] for f in after["forms"]]
    assert client.post("/api/arbitrage", json={"cas": "C01", "choix": "corrigee", "auteur": ""}).status_code == 400
    assert client.post("/api/arbitrage", json={"cas": "C99", "choix": "origine", "auteur": "x"}).status_code == 404
    assert client.get("/api/cas", params={"id": "C99"}).status_code == 404


def test_the_author_file_is_left_alone():
    real = root_cases.PROJECT_ROOT / "data" / "arbitrages_racines.yaml"
    assert root_cases.ARBITRATIONS_PATH != real  # the tests write elsewhere


def test_a_saved_study_of_a_touched_root_shows_the_case(copy, tmp_path):
    """The studies tab is the one the page opens on: its reports carry the notice too."""
    path, _ = copy
    studies = tmp_path / "sorties"
    (studies / to_arabic(">ns") / "etude").mkdir(parents=True)
    (studies / to_arabic(">ns") / "etude" / "00_التقرير.md").write_text("# تقرير", encoding="utf-8")
    (studies / to_arabic("qdr") / "etude").mkdir(parents=True)
    (studies / to_arabic("qdr") / "etude" / "00_التقرير.md").write_text("# تقرير", encoding="utf-8")
    client = TestClient(create_app(path, studies))
    touched = client.get("/api/etude", params={"chemin": f"{to_arabic('>ns')}/etude/00_التقرير.md"}).json()
    assert (touched["root"], [c["id"] for c in touched["cases"]]) == (to_arabic(">ns"), ["C01"])
    untouched = client.get("/api/etude", params={"chemin": f"{to_arabic('qdr')}/etude/00_التقرير.md"}).json()
    assert untouched["cases"] == []

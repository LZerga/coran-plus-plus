"""The other riwayat as a check on the results: types of differences, the author's classes,
the status « robust » (SPEC §2.9, Q47).

The tests write to a temporary classes file: the author's file data/classement_variantes.yaml
is never read nor written here.
"""

from dataclasses import replace
from datetime import date

import pytest
from fastapi.testclient import TestClient

from quran_harness import __main__ as cli
from quran_harness import ingest, reading_checks, study
from quran_harness.config import load_config
from quran_harness.buckwalter import to_arabic
from quran_harness.reading_checks import LECTURE, PRONONCIATION
from quran_harness.validation import ESTABLISHED, Finding
from quran_harness.web import create_app

YUGHASHSHIKUM = to_arabic("yg$ykm")  # 8:11:2, read يَغْشَاكُمُ in four riwayat


@pytest.fixture(autouse=True)
def fresh_classes(tmp_path, monkeypatch):
    """Each test starts with no class at all."""
    monkeypatch.setattr(reading_checks, "CLASSES_PATH", tmp_path / "classes" / "classement_variantes.yaml")


def word(connection, ref: str) -> int:
    return connection.execute("SELECT id FROM words WHERE ref = ?", (ref,)).fetchone()[0]


# --- Types of differences -------------------------------------------------------


def test_types_of_differences(db):
    types = reading_checks.types(db)
    assert len(types) == 311 and sum(len(v.occurrences) for v in types) == 1435
    assert [v.id for v in types[:3]] == ["V001", "V002", "V003"]
    assert [len(v.occurrences) for v in types] == sorted((len(v.occurrences) for v in types), reverse=True)
    first = types[0]
    assert first.label == f"{first.occurrences[0].base_text} → {first.occurrences[0].variant_text}"
    assert len(first.riwayat) == 7 and len(first.refs) == 12
    assert reading_checks.find(db, "v001") == first and reading_checks.find(db, "V999") is None
    assert reading_checks.riwayat(db) == ["shouba", "warsh", "qaloon", "doori", "soosi", "bazzi", "qumbul"]


def test_the_types_touching_a_word(db):
    (found,) = reading_checks.types_touching(db, {word(db, "8:11:2")})
    assert (found.riwayat, found.refs) == (("doori", "soosi", "bazzi", "qumbul"), ("8:11:2",))
    assert reading_checks.types_touching(db, {word(db, "1:1:1")}) == []


# --- The author's classes ---------------------------------------------------------


def test_a_class_is_written_and_a_later_one_replaces_it(db, tmp_path):
    path = tmp_path / "classes.yaml"
    (variant,) = reading_checks.types_touching(db, {word(db, "8:11:2")})
    reading_checks.save_class(variant, PRONONCIATION, "L. Z.", path=path, today=date(2026, 10, 27))
    reading_checks.save_class(variant, LECTURE, "L. Z.", "فعل آخر", "النشر في القراءات العشر", path=path, today=date(2026, 10, 28))
    (entry,) = reading_checks.load_classes(path).values()
    assert (entry["classe"], entry["date"], entry["occurrences"], entry["reference"]) == (LECTURE, "2026-10-28", 4, "النشر في القراءات العشر")
    with pytest.raises(ValueError):
        reading_checks.save_class(variant, "autre", "L. Z.", path=path)
    with pytest.raises(ValueError):
        reading_checks.save_class(variant, LECTURE, " ", path=path)


def test_an_unclassed_type_counts_and_a_pronunciation_does_not(db):
    words = {word(db, "8:11:2")}
    (variant,) = reading_checks.types_touching(db, words)
    assert reading_checks.counts(variant, {})
    assert reading_checks.touched_by(db, words) == ("doori", "soosi", "bazzi", "qumbul")
    reading_checks.save_class(variant, PRONONCIATION, "L. Z.")
    assert not reading_checks.counts(variant, reading_checks.load_classes())
    assert reading_checks.touched_by(db, words) == ()
    reading_checks.save_class(variant, LECTURE, "L. Z.")
    assert reading_checks.touched_by(db, words) == ("doori", "soosi", "bazzi", "qumbul")


def test_robust_means_established_and_untouched():
    found = Finding("association", "x", "", 10, 2.0, 0.001, 0.001, ESTABLISHED)
    assert not found.robust  # not checked against the riwayat
    assert replace(found, touched=()).robust
    assert not replace(found, touched=("warsh",)).robust
    assert not replace(found, touched=(), status="observed").robust


# --- What the author sees -----------------------------------------------------------


def test_section_of_a_sheet(db):
    text = "\n".join(reading_checks.section(db, {word(db, "8:11:2")}))
    assert "V174" in text and "لم يُصنف" in text and "classer V174" in text
    assert "لا فرق في الحروف" in "\n".join(reading_checks.section(db, {word(db, "1:1:1")}))


def test_command_line(built_db, monkeypatch, capsys):
    monkeypatch.setattr(ingest, "DB_PATH", built_db)
    assert cli.main(["ecarts", "--forme", YUGHASHSHIKUM]) == 0
    assert "V174" in capsys.readouterr().out
    assert cli.main(["classer", "V174", "prononciation", "--auteur", "L. Z."]) == 0
    assert "حُفظ" in capsys.readouterr().out
    assert list(reading_checks.load_classes().values())[0]["classe"] == PRONONCIATION
    assert cli.main(["classer", "V999", "lecture", "--auteur", "L. Z."]) == 1


def test_page(built_db):
    client = TestClient(create_app(built_db))
    body = client.get("/api/fiche", params={"q": YUGHASHSHIKUM}).json()
    assert [(v["id"], v["class"]) for v in body["variants"]] == [("V174", None)]
    assert "V174" in body["html"]
    saved = client.post("/api/classement", json={"type": "V174", "classe": "prononciation", "auteur": "L. Z."})
    assert saved.status_code == 200 and saved.json()["entry"]["classe"] == PRONONCIATION
    after = client.get("/api/fiche", params={"q": YUGHASHSHIKUM}).json()
    assert after["variants"][0]["class"] == PRONONCIATION
    assert client.post("/api/classement", json={"type": "V174", "classe": "lecture", "auteur": ""}).status_code == 400
    assert client.post("/api/classement", json={"type": "V999", "classe": "lecture", "auteur": "x"}).status_code == 404


def test_a_study_made_after_a_class_gets_another_fingerprint(db):
    before = study.settings_hash(load_config())
    (variant,) = reading_checks.types_touching(db, {word(db, "8:11:2")})
    reading_checks.save_class(variant, LECTURE, "L. Z.")
    assert study.settings_hash(load_config()) != before


def test_the_author_file_is_left_alone():
    assert reading_checks.CLASSES_PATH != reading_checks.PROJECT_ROOT / "data" / "classement_variantes.yaml"

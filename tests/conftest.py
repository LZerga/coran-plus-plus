import sqlite3

import pytest

from quran_harness import index, ingest, reading_checks, readings, root_cases, segmentation, units


@pytest.fixture(scope="session", autouse=True)
def no_author_decisions(tmp_path_factory):
    """The tests never read nor write the author's decisions on roots (data/arbitrages_racines.yaml)."""
    real = root_cases.ARBITRATIONS_PATH
    root_cases.ARBITRATIONS_PATH = tmp_path_factory.mktemp("decisions") / "arbitrages_racines.yaml"
    yield
    root_cases.ARBITRATIONS_PATH = real


@pytest.fixture(scope="session", autouse=True)
def no_author_classes(tmp_path_factory):
    """Nor the author's classes of the differences between riwayat (data/classement_variantes.yaml)."""
    real = reading_checks.CLASSES_PATH
    reading_checks.CLASSES_PATH = tmp_path_factory.mktemp("classes") / "classement_variantes.yaml"
    yield
    reading_checks.CLASSES_PATH = real


@pytest.fixture(scope="session")
def built_db(tmp_path_factory):
    """The whole database (steps 2 to 7), built once from the raw files."""
    path = tmp_path_factory.mktemp("db") / "quran.db"
    ingest.build(path)
    index.build(path)
    units.build(path)
    segmentation.build(path)
    readings.build(path)
    return path


@pytest.fixture(scope="module")
def db(built_db):
    connection = sqlite3.connect(built_db)
    yield connection
    connection.close()

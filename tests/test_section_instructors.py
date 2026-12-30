import psycopg
import pytest
from test_loader_db import API_COURSE, API_SECTION

from zotquery.loader import (
    replace_section_instructors,
    upsert_courses,
    upsert_sections,
)


def load(db, instructors):
    section = {**API_SECTION, "instructors": instructors}
    upsert_courses(db, [API_COURSE])
    upsert_sections(db, [section])
    replace_section_instructors(db, [section])


def names(db):
    rows = db.execute("SELECT short_name FROM section_instructors ORDER BY short_name")
    return [row[0] for row in rows]


def test_cotaught_section_has_one_row_per_instructor(db):
    load(db, ["LEE, A.", "KIM, B."])
    assert names(db) == ["KIM, B.", "LEE, A."]


def test_loading_twice_adds_nothing(db):
    load(db, ["LEE, A."])
    load(db, ["LEE, A."])
    assert names(db) == ["LEE, A."]


def test_instructor_removed_from_the_api_is_removed_here(db):
    load(db, ["LEE, A.", "KIM, B."])
    load(db, ["LEE, A."])
    assert names(db) == ["LEE, A."]


def test_same_pair_twice_is_refused(db):
    load(db, ["LEE, A."])
    with pytest.raises(psycopg.errors.UniqueViolation):
        db.execute("INSERT INTO section_instructors SELECT * FROM section_instructors")


def test_unknown_section_is_refused(db):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        db.execute("INSERT INTO section_instructors VALUES (999, 'LEE, A.')")

from test_loader_db import API_COURSE, API_SECTION

from zotquery.loader import save_sections, upsert_courses

KNOWN = {**API_SECTION, "instructors": ["LEE, A.", "KIM, B."]}
UNKNOWN = {**KNOWN, "sectionCode": "00999", "courseNumber": "999"}


def counts(db):
    return db.execute(
        "SELECT (SELECT count(*) FROM sections),"
        " (SELECT count(*) FROM section_instructors)"
    ).fetchone()


def test_unknown_course_is_skipped_and_the_rest_is_saved(db):
    upsert_courses(db, [API_COURSE])

    assert save_sections(db, [KNOWN, UNKNOWN]) == {"saved": 1, "skipped": 1}
    assert counts(db) == (1, 2)


def test_saving_twice_changes_no_row_counts(db):
    upsert_courses(db, [API_COURSE])
    save_sections(db, [KNOWN, UNKNOWN])
    before = counts(db)
    save_sections(db, [KNOWN, UNKNOWN])

    assert counts(db) == before

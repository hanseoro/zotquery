from decimal import Decimal

from zotquery.loader import missing_courses, upsert_courses, upsert_sections

API_COURSE = {
    "id": "STATS7",
    "department": "STATS",
    "courseNumber": "7",
    "courseNumeric": 7,
    "title": "Basic Statistics",
    "description": "",
    "minUnits": 4,
    "maxUnits": 4,
    "prerequisiteTree": {},
    "prerequisiteText": "",
}
API_SECTION = {
    "year": "2025",
    "quarter": "Spring",
    "sectionCode": "00123",
    "department": "STATS",
    "courseNumber": "7",
    "averageGPA": 2.5,
    **{f"grade{g}Count": 1 for g in ("A", "B", "C", "D", "F", "P", "NP", "W")},
}


def test_loading_a_course_twice_keeps_one_updated_row(db):
    upsert_courses(db, [API_COURSE])
    upsert_courses(db, [{**API_COURSE, "title": "New Title"}])

    rows = db.execute("SELECT id, title FROM courses").fetchall()
    assert rows == [("STATS7", "New Title")]


def test_loading_a_section_twice_keeps_one_updated_row(db):
    upsert_courses(db, [API_COURSE])
    upsert_sections(db, [API_SECTION])
    upsert_sections(db, [{**API_SECTION, "averageGPA": 3.5}])

    rows = db.execute("SELECT section_code, average_gpa FROM sections").fetchall()
    assert rows == [("00123", Decimal("3.5"))]


def test_same_code_in_two_terms_is_two_rows(db):
    upsert_courses(db, [API_COURSE])
    upsert_sections(db, [API_SECTION])
    upsert_sections(db, [{**API_SECTION, "year": 2020}])

    rows = db.execute(
        "SELECT section_code, year FROM sections ORDER BY year"
    ).fetchall()
    assert rows == [("00123", 2020), ("00123", 2025)]


def test_letter_count_leaves_out_pass_and_withdrawn(db):
    upsert_courses(db, [API_COURSE])
    upsert_sections(db, [API_SECTION])

    assert db.execute("SELECT letter_count FROM sections_v").fetchone()[0] == 5


def test_missing_courses_counts_sections_without_a_course(db):
    upsert_courses(db, [API_COURSE])
    known = API_SECTION
    unknown = {**API_SECTION, "department": "I&C SCI", "courseNumber": "999"}

    assert missing_courses(db, [known, unknown, unknown]) == {"I&CSCI999": 2}
    assert missing_courses(db, [known]) == {}

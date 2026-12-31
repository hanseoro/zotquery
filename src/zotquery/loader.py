"""Save Anteater API data in Postgres."""

import psycopg
from psycopg.types.json import Jsonb

UPSERT_COURSE = """
INSERT INTO courses (
    id, department, course_number, course_numeric, title, description,
    min_units, max_units, prerequisite_tree, prerequisite_text
)
VALUES (
    %(id)s, %(department)s, %(course_number)s, %(course_numeric)s, %(title)s,
    %(description)s, %(min_units)s, %(max_units)s, %(prerequisite_tree)s,
    %(prerequisite_text)s
)
ON CONFLICT (id) DO UPDATE SET
    department = EXCLUDED.department,
    course_number = EXCLUDED.course_number,
    course_numeric = EXCLUDED.course_numeric,
    title = EXCLUDED.title,
    description = EXCLUDED.description,
    min_units = EXCLUDED.min_units,
    max_units = EXCLUDED.max_units,
    prerequisite_tree = EXCLUDED.prerequisite_tree,
    prerequisite_text = EXCLUDED.prerequisite_text
"""


def course_row(course: dict) -> dict:
    """Rename one API course's fields to match our columns."""
    return {
        "id": course["id"],
        "department": course["department"],
        "course_number": course["courseNumber"],
        "course_numeric": course["courseNumeric"],
        "title": course["title"].strip(),
        "description": course["description"],
        "min_units": course["minUnits"],
        "max_units": course["maxUnits"],
        "prerequisite_tree": Jsonb(course["prerequisiteTree"]),
        "prerequisite_text": course["prerequisiteText"],
    }


def upsert_courses(conn: psycopg.Connection, courses: list[dict]) -> None:
    with conn.cursor() as cur:
        cur.executemany(UPSERT_COURSE, [course_row(c) for c in courses])


UPSERT_SECTION = """
INSERT INTO sections (
    course_id, year, quarter, section_code, grade_a, grade_b, grade_c, grade_d,
    grade_f, grade_p, grade_np, grade_w, average_gpa
)
VALUES (
    %(course_id)s, %(year)s, %(quarter)s, %(section_code)s, %(grade_a)s,
    %(grade_b)s, %(grade_c)s, %(grade_d)s, %(grade_f)s, %(grade_p)s,
    %(grade_np)s, %(grade_w)s, %(average_gpa)s
)
ON CONFLICT (year, quarter, section_code) DO UPDATE SET
    course_id = EXCLUDED.course_id,
    grade_a = EXCLUDED.grade_a,
    grade_b = EXCLUDED.grade_b,
    grade_c = EXCLUDED.grade_c,
    grade_d = EXCLUDED.grade_d,
    grade_f = EXCLUDED.grade_f,
    grade_p = EXCLUDED.grade_p,
    grade_np = EXCLUDED.grade_np,
    grade_w = EXCLUDED.grade_w,
    average_gpa = EXCLUDED.average_gpa
"""


def section_row(section: dict) -> dict:
    """Rename one API section's fields to match columns."""
    result = {}
    course_id = "".join((section["department"] + section["courseNumber"]).split())
    result["course_id"] = course_id
    result["year"] = int(section["year"])
    result["quarter"] = section["quarter"]
    result["section_code"] = section["sectionCode"]
    result["grade_a"] = section["gradeACount"]
    result["grade_b"] = section["gradeBCount"]
    result["grade_c"] = section["gradeCCount"]
    result["grade_d"] = section["gradeDCount"]
    result["grade_f"] = section["gradeFCount"]
    result["grade_p"] = section["gradePCount"]
    result["grade_np"] = section["gradeNPCount"]
    result["grade_w"] = section["gradeWCount"]
    result["average_gpa"] = section["averageGPA"]

    return result


def upsert_sections(conn: psycopg.Connection, sections: list[dict]) -> None:
    with conn.cursor() as cur:
        cur.executemany(UPSERT_SECTION, [section_row(s) for s in sections])


DELETE_SECTION_INSTRUCTORS = """
DELETE FROM section_instructors si
USING sections s
WHERE si.section_id = s.id
    AND s.year = %(year)s
    AND s.quarter = %(quarter)s
    AND s.section_code = %(section_code)s
"""

INSERT_SECTION_INSTRUCTOR = """
INSERT INTO section_instructors (section_id, short_name)
SELECT id, %(short_name)s
FROM sections
WHERE year = %(year)s AND quarter = %(quarter)s AND section_code = %(section_code)s
ON CONFLICT DO NOTHING
"""


def replace_section_instructors(conn: psycopg.Connection, sections: list[dict]) -> None:
    """Make each section's instructors match the API, removing old names."""
    keys = [
        {
            "year": int(s["year"]),
            "quarter": s["quarter"],
            "section_code": s["sectionCode"],
        }
        for s in sections
    ]
    pairs = [
        {**key, "short_name": name}
        for key, s in zip(keys, sections, strict=True)
        for name in s["instructors"]
    ]
    with conn.cursor() as cur:
        cur.executemany(DELETE_SECTION_INSTRUCTORS, keys)
        cur.executemany(INSERT_SECTION_INSTRUCTOR, pairs)


def missing_courses(conn: psycopg.Connection, sections: list[dict]) -> dict[str, int]:
    """Map each course ID we don't have to its number of sections."""

    all_ids = {row[0] for row in conn.execute("SELECT id FROM courses")}

    result = {}

    for section in sections:
        course_id = section_row(section)["course_id"]

        if course_id not in all_ids:
            result[course_id] = result.get(course_id, 0) + 1

    return result


def save_sections(conn: psycopg.Connection, sections: list[dict]) -> dict[str, int]:
    """Save sections and their instructors, skipping any with an unknown course."""
    invalids = missing_courses(conn, sections)
    result = {"saved": 0, "skipped": 0}

    valid_courses = []
    for section in sections:
        if section_row(section)["course_id"] not in invalids:
            valid_courses.append(section)
            result["saved"] += 1
        else:
            result["skipped"] += 1

    upsert_sections(conn, valid_courses)
    replace_section_instructors(conn, valid_courses)

    return result

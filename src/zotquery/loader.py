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

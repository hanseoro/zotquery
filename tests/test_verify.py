from decimal import Decimal

import pytest

from zotquery.verify import differences

API = {
    "department": "I&C SCI",
    "courseNumber": "45C",
    "instructors": ["LEE, A.", "KIM, B."],
    "gradeACount": 1,
    "gradeBCount": 2,
    "gradeCCount": 3,
    "gradeDCount": 4,
    "gradeFCount": 5,
    "gradePCount": 6,
    "gradeNPCount": 7,
    "gradeWCount": 8,
    "averageGPA": 3.21,
}
SAVED = {
    "department": "I&C SCI",
    "course_number": "45C",
    "instructors": ["KIM, B.", "LEE, A."],
    "grade_a": 1,
    "grade_b": 2,
    "grade_c": 3,
    "grade_d": 4,
    "grade_f": 5,
    "grade_p": 6,
    "grade_np": 7,
    "grade_w": 8,
    "average_gpa": Decimal("3.21"),
}


def test_same_section_has_no_differences():
    assert differences(SAVED, API) == []


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("grade_c", 4),
        ("grade_np", 0),
        ("course_number", "45J"),
        ("average_gpa", Decimal("3.2")),
        ("average_gpa", None),
        ("instructors", ["LEE, A."]),
    ],
)
def test_each_wrong_column_is_named(column, value):
    assert differences({**SAVED, column: value}, API) == [column]


def test_missing_gpa_on_both_sides_matches():
    saved = {**SAVED, "average_gpa": None}
    assert differences(saved, {**API, "averageGPA": None}) == []

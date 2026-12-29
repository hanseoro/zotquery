from zotquery.loader import section_row

API_SECTION = {
    "year": "2025",
    "quarter": "Spring",
    "sectionCode": "00123",
    "department": "I&C SCI",
    "courseNumber": "45C",
    "instructors": ["LEE, A."],
    "gradeACount": 1,
    "gradeBCount": 2,
    "gradeCCount": 3,
    "gradeDCount": 4,
    "gradeFCount": 5,
    "gradePCount": 6,
    "gradeNPCount": 7,
    "gradeWCount": 8,
    "averageGPA": 2.5,
}


def test_section_row_matches_our_columns():
    assert section_row(API_SECTION) == {
        "course_id": "I&CSCI45C",
        "year": 2025,
        "quarter": "Spring",
        "section_code": "00123",
        "grade_a": 1,
        "grade_b": 2,
        "grade_c": 3,
        "grade_d": 4,
        "grade_f": 5,
        "grade_p": 6,
        "grade_np": 7,
        "grade_w": 8,
        "average_gpa": 2.5,
    }


def test_missing_gpa_stays_none():
    assert section_row({**API_SECTION, "averageGPA": None})["average_gpa"] is None

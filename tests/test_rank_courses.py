import pytest

from zotquery.gpa import rank_courses


def section(number, a=0, c=0, avg=None, department="STATS", instructors=("LEE, A.",)):
    return {
        "department": department,
        "courseNumber": number,
        "instructors": list(instructors),
        "gradeACount": a,
        "gradeBCount": 0,
        "gradeCCount": c,
        "gradeDCount": 0,
        "gradeFCount": 0,
        "averageGPA": avg,
    }


def test_combines_sections_and_sorts_highest_first():
    rows = rank_courses(
        [
            section("110", a=30, avg=4.0),
            section("110", c=10, avg=2.0),
            section("112", a=40, avg=3.9),
        ],
        min_letter_grades=30,
    )
    assert [row["course"] for row in rows] == ["STATS 112", "STATS 110"]
    assert rows[1]["gpa"] == pytest.approx(3.5)


def test_minimum_applies_to_the_course_not_each_section():
    sections = [section("110", a=20, avg=4.0), section("110", a=20, avg=4.0)]
    assert len(rank_courses(sections, min_letter_grades=30)) == 1
    assert rank_courses(sections, min_letter_grades=41) == []


def test_cotaught_section_is_counted_once():
    sections = [section("170A", a=50, avg=4.0, instructors=("LEE, A.", "KIM, B."))]
    assert rank_courses(sections, min_letter_grades=30)[0]["letter_grades"] == 50


def test_same_number_in_two_departments_stays_separate():
    sections = [
        section("110", a=40, avg=4.0),
        section("110", a=40, avg=3.0, department="MATH"),
    ]
    rows = rank_courses(sections, min_letter_grades=30)
    assert [row["course"] for row in rows] == ["STATS 110", "MATH 110"]

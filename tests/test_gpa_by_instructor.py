import pytest

from zotquery.gpa import gpa_by_instructor


def section(instructors, a=0, c=0, p=0, avg=None):
    return {
        "instructors": instructors,
        "gradeACount": a,
        "gradeBCount": 0,
        "gradeCCount": c,
        "gradeDCount": 0,
        "gradeFCount": 0,
        "gradePCount": p,
        "averageGPA": avg,
    }


def test_combines_sections_by_weight():
    result = gpa_by_instructor(
        [section(["LEE, A."], a=30, avg=4.0), section(["LEE, A."], c=10, avg=2.0)]
    )
    assert result["LEE, A."]["gpa"] == pytest.approx(3.5)
    assert result["LEE, A."]["letter_grades"] == 40


def test_keeps_instructors_separate():
    result = gpa_by_instructor(
        [section(["LEE, A."], a=30, avg=4.0), section(["KIM, B."], c=10, avg=2.0)]
    )
    assert result["LEE, A."]["gpa"] == pytest.approx(4.0)
    assert result["KIM, B."]["gpa"] == pytest.approx(2.0)


def test_cotaught_section_counts_for_each_instructor():
    result = gpa_by_instructor([section(["LEE, A.", "KIM, B."], a=20, avg=4.0)])
    assert result["LEE, A."]["letter_grades"] == 20
    assert result["KIM, B."]["letter_grades"] == 20


def test_pass_only_instructor_has_no_gpa():
    result = gpa_by_instructor([section(["LEE, A."], p=50, avg=None)])
    assert result["LEE, A."] == {"gpa": None, "letter_grades": 0}


def test_section_without_gpa_adds_no_letter_grades():
    result = gpa_by_instructor(
        [section(["LEE, A."], a=5, avg=None), section(["LEE, A."], c=10, avg=2.0)]
    )
    assert result["LEE, A."] == {"gpa": pytest.approx(2.0), "letter_grades": 10}

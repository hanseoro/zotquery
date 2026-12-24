import pytest

from zotquery.gpa import weighted_gpa


def section(a=0, b=0, c=0, d=0, f=0, p=0, avg=None):
    return {
        "gradeACount": a,
        "gradeBCount": b,
        "gradeCCount": c,
        "gradeDCount": d,
        "gradeFCount": f,
        "gradePCount": p,
        "averageGPA": avg,
    }


def test_large_section_counts_more_than_small_one():
    sections = [section(a=300, avg=4.0), section(c=100, avg=2.0)]
    assert weighted_gpa(sections) == pytest.approx(3.5)


def test_pass_only_section_is_ignored_not_zero():
    sections = [section(b=20, avg=3.0), section(p=50, avg=None)]
    assert weighted_gpa(sections) == pytest.approx(3.0)


def test_pass_grades_do_not_add_weight():
    sections = [section(a=10, p=90, avg=4.0), section(c=10, avg=2.0)]
    assert weighted_gpa(sections) == pytest.approx(3.0)


def test_no_letter_grades_returns_none():
    assert weighted_gpa([]) is None
    assert weighted_gpa([section(p=50, avg=None)]) is None


def test_all_f_section_counts_as_zero():
    sections = [section(a=10, avg=4.0), section(f=10, avg=0.0)]
    assert weighted_gpa(sections) == pytest.approx(2.0)


def test_only_f_grades_returns_zero_not_none():
    assert weighted_gpa([section(f=10, avg=0.0)]) == 0.0


def test_d_and_f_grades_add_weight():
    sections = [section(a=20, avg=4.0), section(d=10, f=10, avg=0.5)]
    assert weighted_gpa(sections) == pytest.approx(2.25)


def test_result_is_not_rounded():
    sections = [section(a=1, avg=4.0), section(b=2, avg=3.0)]
    assert weighted_gpa(sections) == pytest.approx(10 / 3)


def test_all_f_section_counts_as_zero():
    sections = [section(a=10, avg=4.0), section(f=10, avg=0.0)]
    assert weighted_gpa(sections) == pytest.approx(2.0)


def test_only_f_grades_returns_zero_not_none():
    assert weighted_gpa([section(f=10, avg=0.0)]) == 0.0


def test_d_and_f_grades_add_weight():
    sections = [section(a=20, avg=4.0), section(d=10, f=10, avg=0.5)]
    assert weighted_gpa(sections) == pytest.approx(2.25)


def test_result_is_not_rounded():
    sections = [section(a=1, avg=4.0), section(b=2, avg=3.0)]
    assert weighted_gpa(sections) == pytest.approx(10 / 3)


def test_gpa_without_letter_counts_returns_none():
    assert weighted_gpa([section(avg=3.0)]) is None

from zotquery.gpa import rank_instructors


def section(instructor, year, quarter, a=10, avg=4.0):
    return {
        "instructors": [instructor],
        "year": year,
        "quarter": quarter,
        "gradeACount": a,
        "gradeBCount": 0,
        "gradeCCount": 0,
        "gradeDCount": 0,
        "gradeFCount": 0,
        "averageGPA": avg,
    }


def names(rows):
    return [row["instructor"] for row in rows]


def test_sorts_highest_gpa_first():
    sections = [
        section("LOW, A.", "2024", "Fall", avg=3.0),
        section("LOW, A.", "2025", "Fall", avg=3.0),
        section("HIGH, B.", "2024", "Fall", avg=3.9),
        section("HIGH, B.", "2025", "Fall", avg=3.9),
    ]
    assert names(rank_instructors(sections, min_terms=2)) == ["HIGH, B.", "LOW, A."]


def test_two_sections_in_one_term_count_as_one_term():
    sections = [
        section("LEE, A.", "2024", "Spring"),
        section("LEE, A.", "2024", "Spring"),
    ]
    assert rank_instructors(sections, min_terms=2) == []
    assert rank_instructors(sections, min_terms=1)[0]["terms"] == 1


def test_same_quarter_in_different_years_is_two_terms():
    sections = [
        section("LEE, A.", "2024", "Fall"),
        section("LEE, A.", "2025", "Fall"),
    ]
    assert rank_instructors(sections, min_terms=2)[0]["terms"] == 2


def test_instructor_without_gpa_is_left_out():
    sections = [
        section("LEE, A.", "2024", "Fall", a=0, avg=None),
        section("LEE, A.", "2025", "Fall", a=0, avg=None),
    ]
    assert rank_instructors(sections, min_terms=2) == []

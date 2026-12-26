def letter_count(section: dict) -> int:
    """Number of A-F grades in one section."""
    return (
        section["gradeACount"]
        + section["gradeBCount"]
        + section["gradeCCount"]
        + section["gradeDCount"]
        + section["gradeFCount"]
    )


def weighted_gpa(sections: list[dict]) -> float | None:
    """Combine section GPAs, weighted by A-F counts. None if no letter grades."""

    if not sections:
        return None

    total_students = 0
    weighted_sum = 0
    for section in sections:
        section_avg_gpa = section["averageGPA"]
        section_num_students = letter_count(section)

        if section_avg_gpa is None:
            continue

        weighted_sum += section_avg_gpa * section_num_students
        total_students += section_num_students

    return None if total_students == 0 else weighted_sum / total_students


def gpa_by_instructor(sections: list[dict]) -> dict[str, dict]:
    """Map each instructor to {"gpa": ..., "letter_grades": ...}."""

    sections_by_instructor: dict[str, list] = {}

    for section in sections:
        for instructor in section["instructors"]:
            sections_by_instructor.setdefault(instructor, []).append(section)

    instructor_to_gpa = {}
    for instructor, instructor_sections in sections_by_instructor.items():
        total_letter_grades = 0
        for instructor_section in instructor_sections:
            if instructor_section["averageGPA"] is None:
                continue
            total_letter_grades += letter_count(instructor_section)

        instructor_to_gpa[instructor] = {
            "gpa": weighted_gpa(instructor_sections),
            "letter_grades": total_letter_grades,
        }

    return instructor_to_gpa


def rank_instructors(sections: list[dict], min_terms: int) -> list[dict]:
    """Instructors with enough terms, highest GPA first.

    Each row: {"instructor", "gpa", "letter_grades", "terms"}.
    """
    terms_by_instructor: dict[str, set] = {}
    for section in sections:
        for instructor in section["instructors"]:
            terms_by_instructor.setdefault(instructor, set()).add(
                (section["year"], section["quarter"])
            )

    rows = []
    for instructor, stats in gpa_by_instructor(sections).items():
        terms = len(terms_by_instructor[instructor])
        if stats["gpa"] is None or terms < min_terms:
            continue
        rows.append({"instructor": instructor, **stats, "terms": terms})

    rows.sort(key=lambda row: row["gpa"], reverse=True)
    return rows


def rank_courses(sections: list[dict], min_letter_grades: int) -> list[dict]:
    """Courses with enough letter grades, highest GPA first.

    Each row: {"course", "gpa", "letter_grades"}, with course like "STATS 110".
    """
    sections_by_course: dict[str, list] = {}
    for section in sections:
        course = f"{section['department']} {section['courseNumber']}"
        sections_by_course.setdefault(course, []).append(section)

    rows = []
    for course, course_sections in sections_by_course.items():
        gpa = weighted_gpa(course_sections)
        letter_grades = sum(
            letter_count(section)
            for section in course_sections
            if section["averageGPA"] is not None
        )
        if gpa is None or letter_grades < min_letter_grades:
            continue
        rows.append({"course": course, "gpa": gpa, "letter_grades": letter_grades})

    rows.sort(key=lambda row: row["gpa"], reverse=True)
    return rows


def taught_by(sections: list[dict], instructor: str) -> list[dict]:
    """Sections that list this instructor, including co-taught ones."""
    result = []
    for section in sections:
        if instructor in section["instructors"]:
            result.append(section)
    return result

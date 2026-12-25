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

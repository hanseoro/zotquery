def weighted_gpa(sections: list[dict]) -> float | None:
    """Combine section GPAs, weighted by A-F counts. None if no letter grades."""

    if not sections:
        return None

    total_students = 0
    weighted_sum = 0
    for section in sections:
        section_avg_gpa = section["averageGPA"]
        section_num_students = (
            section["gradeACount"]
            + section["gradeBCount"]
            + section["gradeCCount"]
            + section["gradeDCount"]
            + section["gradeFCount"]
        )

        if section_avg_gpa is None:
            continue

        weighted_sum += section_avg_gpa * section_num_students
        total_students += section_num_students

    return None if total_students == 0 else weighted_sum / total_students

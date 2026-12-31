"""Compare saved rows with the API, without using the loader's own code."""

from decimal import Decimal

API_NAMES = {
    "grade_a": "gradeACount",
    "grade_b": "gradeBCount",
    "grade_c": "gradeCCount",
    "grade_d": "gradeDCount",
    "grade_f": "gradeFCount",
    "grade_p": "gradePCount",
    "grade_np": "gradeNPCount",
    "grade_w": "gradeWCount",
    "department": "department",
    "course_number": "courseNumber",
}


def differences(saved: dict, api: dict) -> list[str]:
    """Names of the columns where our row and the API disagree."""
    wrong = [column for column, name in API_NAMES.items() if saved[column] != api[name]]

    gpa = api["averageGPA"]
    if saved["average_gpa"] != (None if gpa is None else Decimal(str(gpa))):
        wrong.append("average_gpa")

    if set(saved["instructors"]) != set(api["instructors"]):
        wrong.append("instructors")

    return wrong

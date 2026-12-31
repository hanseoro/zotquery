"""Small client for the Anteater API (https://anteaterapi.com)."""

import os
import time
from urllib.parse import quote

import httpx2

BASE_URL = "https://anteaterapi.com/v2/rest"
DIVISIONS = ("LowerDiv", "UpperDiv", "Graduate")
QUARTERS = ("Winter", "Spring", "Summer1", "Summer10wk", "Summer2", "Fall")


def _get(path: str, params: dict[str, str] | None = None) -> list | dict:
    response = httpx2.get(
        f"{BASE_URL}{path}",
        params=params,
        headers={"Authorization": f"Bearer {os.environ['ANTEATER_API_KEY']}"},
        timeout=30,
    )
    if response.is_error:
        raise RuntimeError(f"Anteater API {response.status_code}: {response.text}")
    return response.json()["data"]


def _get_grades(params: dict[str, str]) -> list[dict]:
    return _get("/grades/raw", params)


def fetch_course(course: str) -> dict:
    """Return one course's catalog entry. Accepts "EECS 31" or "EECS31"."""
    course_id = quote(course.replace(" ", ""), safe="")
    return _get(f"/courses/{course_id}")


def fetch_grades(department: str, course_number: str, year: int) -> list[dict]:
    """Return one dict per graded section of a course in one calendar year."""
    return _get_grades(
        {"department": department, "courseNumber": course_number, "year": str(year)}
    )


def fetch_department_grades(department: str, year: int, division: str) -> list[dict]:
    """Return graded sections for "LowerDiv", "UpperDiv" or "Graduate" courses."""
    return _get_grades(
        {"department": department, "year": str(year), "division": division}
    )


def fetch_department_year(department: str, year: int) -> list[dict]:
    """Return every graded section of a department in one calendar year."""
    sections = []
    for division in DIVISIONS:
        sections += fetch_department_grades(department, year, division)
        time.sleep(0.5)  # avoid sending requests in a burst
    return sections


def fetch_courses(department: str | None = None) -> list[dict]:
    """Return catalog courses, 100 at a time. Without a department, return all."""
    courses = []
    params = {"take": "100"}
    if department is not None:
        params["department"] = department

    while True:
        page = _get("/coursesCursor", params)
        courses += page["items"]
        if page["nextCursor"] is None:
            return courses
        params["cursor"] = page["nextCursor"]
        time.sleep(0.5)  # avoid sending requests in a burst


def fetch_year(year: int) -> list[dict]:
    """Return every graded section in the university for one calendar year."""
    sections = []
    for quarter in QUARTERS:
        for division in DIVISIONS:
            sections += _get_grades(
                {"year": str(year), "quarter": quarter, "division": division}
            )
            time.sleep(0.5)  # avoid sending requests in a burst
    return sections


def fetch_section(year: int, quarter: str, section_code: str) -> list[dict]:
    """Return the graded sections with this exact term and code (normally one)."""
    return _get_grades(
        {"year": str(year), "quarter": quarter, "sectionCode": section_code}
    )

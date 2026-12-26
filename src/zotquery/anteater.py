"""Small client for the Anteater API (https://anteaterapi.com)."""

import os

import httpx2

BASE_URL = "https://anteaterapi.com/v2/rest"


def _get_grades(params: dict[str, str]) -> list[dict]:
    response = httpx2.get(
        f"{BASE_URL}/grades/raw",
        params=params,
        headers={"Authorization": f"Bearer {os.environ['ANTEATER_API_KEY']}"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["data"]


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

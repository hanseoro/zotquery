"""Small client for the Anteater API (https://anteaterapi.com)."""

import os

import httpx2

BASE_URL = "https://anteaterapi.com/v2/rest"


def fetch_grades(department: str, course_number: str, year: int) -> list[dict]:
    """Return one dict per graded section of a course in one calendar year."""
    response = httpx2.get(
        f"{BASE_URL}/grades/raw",
        params={
            "department": department,
            "courseNumber": course_number,
            "year": str(year),
        },
        headers={"Authorization": f"Bearer {os.environ['ANTEATER_API_KEY']}"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["data"]

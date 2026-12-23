"""Fetch one course's section grades to see what the Anteater API returns."""

import os

import httpx2

BASE_URL = "https://anteaterapi.com/v2/rest"


def main() -> None:
    response = httpx2.get(
        f"{BASE_URL}/grades/raw",
        params={"department": "COMPSCI", "courseNumber": "161", "year": "2024"},
        headers={"Authorization": f"Bearer {os.environ['ANTEATER_API_KEY']}"},
        timeout=30,
    )
    response.raise_for_status()

    for s in response.json()["data"]:
        print(
            s["year"],
            s["quarter"],
            s["sectionCode"],
            s["instructors"],
            f"A={s['gradeACount']} B={s['gradeBCount']} C={s['gradeCCount']}",
            f"D={s['gradeDCount']} F={s['gradeFCount']}",
            f"P={s['gradePCount']} NP={s['gradeNPCount']} W={s['gradeWCount']}",
            f"avg={s['averageGPA']}",
        )


if __name__ == "__main__":
    main()

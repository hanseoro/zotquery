"""Check to see if (year, quarter, section code) constitutes uniqueness."""

from collections import Counter

from zotquery.anteater import fetch_department_year

DEPARTMENTS = ("COMPSCI", "I&C SCI", "MATH", "STATS", "EECS", "HISTORY")


def key(section: dict) -> tuple:
    return (section["year"], section["quarter"], section["sectionCode"])


sections = []
for department in DEPARTMENTS:
    sections += fetch_department_year(department, 2025)

counts = Counter(key(s) for s in sections)
repeated = [s for s in sections if counts[key(s)] > 1]

print(f"{len(sections)} sections, {len(counts)} different keys")
for s in repeated:
    print(*key(s), s["department"], s["courseNumber"], s["instructors"])

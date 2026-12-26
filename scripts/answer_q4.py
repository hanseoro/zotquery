"""Q4: Top 5 upper-division STATS courses by GPA in 2025, 30+ letter grades."""

from zotquery.anteater import fetch_department_grades
from zotquery.gpa import rank_courses

sections = fetch_department_grades("STATS", 2025, "UpperDiv")
print(f"{len(sections)} sections fetched")

for row in rank_courses(sections, min_letter_grades=30)[:5]:
    print(
        f"{row['course']:12} gpa={row['gpa']:.3f} letter_grades={row['letter_grades']}"
    )

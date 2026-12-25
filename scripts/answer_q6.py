"""Q6: Rank HISTORY 40A instructors by GPA, at least two terms, 2020-2026."""

from zotquery.anteater import fetch_grades
from zotquery.gpa import rank_instructors

sections = []
for year in range(2020, 2027):
    sections += fetch_grades("HISTORY", "40A", year)

print(f"{len(sections)} sections fetched")

for row in rank_instructors(sections, min_terms=2):
    print(
        f"{row['instructor']:16} gpa={row['gpa']:.3f}",
        f"letter_grades={row['letter_grades']} terms={row['terms']}",
    )

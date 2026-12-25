"""Q7: Did Armstrong or Dogucu have a higher average GPA in STATS 67, 2025-2026?"""

from zotquery.anteater import fetch_grades
from zotquery.gpa import gpa_by_instructor

sections = []
for year in (2025, 2026):
    sections += fetch_grades("STATS", "67", year)

print(f"{len(sections)} sections fetched")

results = gpa_by_instructor(sections)
for name in ("ARMSTRONG, D.", "DOGUCU, M."):
    row = results[name]
    print(f"{name:15} gpa={row['gpa']:.3f} letter_grades={row['letter_grades']}")

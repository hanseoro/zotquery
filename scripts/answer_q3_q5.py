"""
Q3: Which MATH courses taught by Connor Mooney have published grades from 2020 to 2026?
Q5: Which 4 courses taught by Michael Shindler had the highest average GPA from 2023 to 2025, with at least 100 letter grades per course across all terms?
"""

from zotquery.anteater import fetch_department_year
from zotquery.gpa import rank_courses, taught_by

q3_sections = []
for year in range(2020, 2026 + 1):
    q3_sections += fetch_department_year("MATH", year)

q5_sections = []
for year in range(2023, 2025 + 1):
    for department in ("COMPSCI", "I&C SCI"):
        q5_sections += fetch_department_year(department, year)

q3_mooney = taught_by(q3_sections, "MOONEY, C.")
q5_shindler = taught_by(q5_sections, "SHINDLER, M.")

print(f"{len(q3_sections)} MATH sections fetched, {len(q3_mooney)} taught by Mooney")
print(
    f"{len(q5_sections)} COMPSCI and I&C SCI sections fetched,",
    f"{len(q5_shindler)} taught by Shindler",
)

q3_result = list(
    dict.fromkeys(
        f"MATH {s['courseNumber']} ({s['quarter']} {s['year']})" for s in q3_mooney
    )
)
print(f"Q3: Mooney taught {', '.join(q3_result)}")

print("Q5: Shindler's top 4 courses by GPA, 2023-2025, 100+ letter grades")
for row in rank_courses(q5_shindler, min_letter_grades=100)[:4]:
    print(
        f"{row['course']:12} gpa={row['gpa']:.3f} letter_grades={row['letter_grades']}"
    )

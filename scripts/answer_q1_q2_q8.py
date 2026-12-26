"""
Q1: What was the average GPA in MATH 140B in Fall 2025?
Q2: How many letter grades were given in HISTORY 40A in Spring 2025, across all sections?
Q8: Did HISTORY 40A or 40B have a higher average GPA from 2020 to 2026?
"""

from zotquery.anteater import fetch_grades
from zotquery.gpa import letter_count, weighted_gpa

q1_sections = [s for s in fetch_grades("MATH", "140B", 2025) if s["quarter"] == "Fall"]
q2_sections = [
    s for s in fetch_grades("HISTORY", "40A", 2025) if s["quarter"] == "Spring"
]
q8_40a_sections, q8_40b_sections = [], []
for year in range(2020, 2026 + 1):
    q8_40a_sections += fetch_grades("HISTORY", "40A", year)
    q8_40b_sections += fetch_grades("HISTORY", "40B", year)

print(f"{len(q1_sections)} sections fetched for question 1")
print(f"{len(q2_sections)} sections fetched for question 2")
print(f"{len(q8_40a_sections)} sections fetched for question 8 HISTORY 40A")
print(f"{len(q8_40b_sections)} sections fetched for question 8 HISTORY 40B")

q1_results = weighted_gpa(q1_sections)
print(f"Q1: MATH140B has average GPA {q1_results:.3f} in Fall 2025")

q2_results = sum([letter_count(section) for section in q2_sections])
print(
    f"Q2: HISTORY 40A has {q2_results} letter grades in Spring 2025 across all sections"
)

average_40a = weighted_gpa(q8_40a_sections)
average_40b = weighted_gpa(q8_40b_sections)
count_40a = sum(letter_count(s) for s in q8_40a_sections)
count_40b = sum(letter_count(s) for s in q8_40b_sections)
print(f"Q8: HISTORY 40A gpa={average_40a:.3f} letter_grades={count_40a}")
print(f"Q8: HISTORY 40B gpa={average_40b:.3f} letter_grades={count_40b}")

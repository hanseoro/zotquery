"""Do any graded sections belong to a course that isn't in the catalog?"""

from zotquery.anteater import fetch_year
from zotquery.db import connect
from zotquery.loader import missing_courses

sections = fetch_year(2025)

with connect() as conn:
    missing = missing_courses(conn, sections)

print(f"{len(sections)} sections fetched")
print(f"{len(missing)} courses missing, {sum(missing.values())} sections affected")
for course_id, count in sorted(missing.items()):
    print(f"  {course_id}: {count}")

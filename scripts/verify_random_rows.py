"""Compare 20 random saved sections with the live API."""

import time

from psycopg.rows import dict_row

from zotquery.anteater import fetch_section
from zotquery.db import connect
from zotquery.verify import differences

RANDOM_SECTIONS = """
SELECT s.*, c.department, c.course_number,
       array(SELECT short_name FROM section_instructors WHERE section_id = s.id)
           AS instructors
FROM sections s
JOIN courses c ON c.id = s.course_id
ORDER BY random()
LIMIT 20
"""

with connect() as conn:
    rows = conn.cursor(row_factory=dict_row).execute(RANDOM_SECTIONS).fetchall()

matches = 0
for row in rows:
    found = fetch_section(row["year"], row["quarter"], row["section_code"])
    time.sleep(0.5)  # avoid sending requests in a burst
    if len(found) == 1:
        wrong = differences(row, found[0])
    else:
        wrong = [f"API returned {len(found)} sections"]
    matches += not wrong
    label = f"{row['department']} {row['course_number']}"
    print(
        f"{'ok ' if not wrong else 'BAD'} {row['year']} {row['quarter']:10}"
        f" {row['section_code']} {label:16} {', '.join(wrong)}"
    )

print(f"{matches} of {len(rows)} rows match")

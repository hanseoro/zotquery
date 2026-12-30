"""Does fetching a whole year at once find the same STATS sections we saved?"""

from zotquery.anteater import fetch_year
from zotquery.db import connect

sections = fetch_year(2025)
keys = {(int(s["year"]), s["quarter"], s["sectionCode"]) for s in sections}
stats = {
    (int(s["year"]), s["quarter"], s["sectionCode"])
    for s in sections
    if s["department"] == "STATS"
}

with connect() as conn:
    saved = set(
        conn.execute(
            """
            SELECT s.year, s.quarter, s.section_code
            FROM sections s
            JOIN courses c ON c.id = s.course_id
            WHERE c.department = 'STATS' AND s.year = 2025
            """
        ).fetchall()
    )

print(f"{len(sections)} sections, {len(keys)} different keys")
print(f"{len({s['department'] for s in sections})} departments")
print(f"STATS: {len(stats)} fetched, {len(saved)} saved, same: {stats == saved}")

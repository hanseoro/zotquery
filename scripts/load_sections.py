"""Load one department's sections for one year. Safe to run more than once."""

from zotquery.anteater import fetch_department_year
from zotquery.db import connect
from zotquery.loader import replace_section_instructors, upsert_sections

sections = fetch_department_year("STATS", 2025)

with connect() as conn:
    upsert_sections(conn, sections)
    replace_section_instructors(conn, sections)
    saved = conn.execute("SELECT count(*) FROM sections").fetchone()[0]
    pairs = conn.execute("SELECT count(*) FROM section_instructors").fetchone()[0]

print(f"{len(sections)} sections fetched, {saved} rows in the table")
print(f"{pairs} section-instructor pairs")

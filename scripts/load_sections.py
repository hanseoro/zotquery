"""Load one department's sections for one year. Safe to run more than once."""

from zotquery.anteater import fetch_department_year
from zotquery.db import connect
from zotquery.loader import upsert_sections

sections = fetch_department_year("STATS", 2025)

with connect() as conn:
    upsert_sections(conn, sections)
    saved = conn.execute("SELECT count(*) FROM sections").fetchone()[0]

print(f"{len(sections)} sections fetched, {saved} rows in the table")

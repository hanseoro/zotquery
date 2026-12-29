"""Load one department's courses. Safe to run more than once."""

from zotquery.anteater import fetch_courses
from zotquery.db import connect
from zotquery.loader import upsert_courses

courses = fetch_courses("STATS")

with connect() as conn:
    upsert_courses(conn, courses)
    saved = conn.execute("SELECT count(*) FROM courses").fetchone()[0]

print(f"{len(courses)} courses fetched, {saved} rows in the table")

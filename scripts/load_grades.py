"""Load grades for a range of years, one transaction per year.

Usage: load_grades.py 2025 2026
"""

import sys

from zotquery.anteater import fetch_year
from zotquery.db import connect
from zotquery.loader import save_sections

first, last = int(sys.argv[1]), int(sys.argv[2])

for year in range(first, last + 1):
    with connect() as conn:
        run_id = conn.execute(
            "INSERT INTO load_runs (year) VALUES (%s) RETURNING id", (year,)
        ).fetchone()[0]

    try:
        sections = fetch_year(year)
        with connect() as conn:
            result = save_sections(conn, sections)
            conn.execute(
                """
                UPDATE load_runs
                SET status = 'done', finished_at = now(),
                    sections_saved = %(saved)s, sections_skipped = %(skipped)s
                WHERE id = %(run_id)s
                """,
                {**result, "run_id": run_id},
            )
    except Exception:
        with connect() as conn:
            conn.execute(
                "UPDATE load_runs SET status = 'failed', finished_at = now() "
                "WHERE id = %s",
                (run_id,),
            )
        raise

    print(f"{year}: {result['saved']} saved, {result['skipped']} skipped", flush=True)

with connect() as conn:
    total = conn.execute("SELECT count(*) FROM sections").fetchone()[0]
    pairs = conn.execute("SELECT count(*) FROM section_instructors").fetchone()[0]
print(f"{total} sections and {pairs} section-instructor pairs in the database")

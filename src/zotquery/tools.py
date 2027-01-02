"""The tools our agent can use."""

import psycopg

from zotquery.sql_guard import UnsafeSQL, check_sql

MAX_ROWS = 200


def run_sql(conn: psycopg.Connection, sql: str) -> dict:
    """Run one checked query. Returns columns and rows, or a readable error."""
    result = {}
    try:
        check_sql(sql)

        with conn.transaction(), conn.cursor(name="agent_query") as cur:
            cur.execute(sql)
            result["columns"] = [col.name for col in cur.description]

            rows = cur.fetchmany(MAX_ROWS + 1)
            result["rows"] = rows[:MAX_ROWS]

            result["truncated"] = len(rows) > MAX_ROWS

    except (UnsafeSQL, psycopg.Error) as error:
        result = {"error": str(error)}

    return result

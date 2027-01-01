"""Refuse any SQL that isn't one plain SELECT on approved tables."""

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

ALLOWED_TABLES = {"courses", "sections_v", "section_instructors"}
FORBIDDEN_PARTS = (exp.DML, exp.DDL, exp.Command, exp.Into, exp.Lock)


class UnsafeSQL(Exception):
    """The query was refused. The message says why, so the model can fix it."""


def check_sql(sql: str) -> None:
    """Raise UnsafeSQL if the query breaks a rule. Otherwise do nothing."""
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except SqlglotError as error:
        raise UnsafeSQL(f"Could not parse the SQL: {error}") from error

    statements = [e for e in statements if e is not None]

    if len(statements) != 1:
        raise UnsafeSQL("Send exactly one statement.")

    query = statements[0]

    if not isinstance(query, exp.Query) or query.find(*FORBIDDEN_PARTS):
        raise UnsafeSQL("SELECT queries only.")

    forbidden_attempts = []
    cte_names = {cte.alias.lower() for cte in query.find_all(exp.CTE)}
    for name in cte_names:
        if name.startswith("pg_"):
            forbidden_attempts.append(name)
    for table in query.find_all(exp.Table):
        if table.db or table.name.lower() not in ALLOWED_TABLES | cte_names:
            forbidden_attempts.append(table.name)

    if forbidden_attempts:
        raise UnsafeSQL(f"Forbidden access to {forbidden_attempts}")

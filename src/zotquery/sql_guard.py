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
        raise UnsafeSQL(f"Forbidden access to tables {forbidden_attempts}")

    forbidden_funcs = []
    for func in query.find_all(exp.Func):
        if not isinstance(func, ALLOWED_FUNCTIONS):
            forbidden_funcs.append(function_name(func))

    if forbidden_funcs:
        raise UnsafeSQL(f"Forbidden access to functions {forbidden_funcs}")


ALLOWED_FUNCTIONS = (
    exp.Abs,
    exp.And,
    exp.Avg,
    exp.Case,
    exp.Cast,
    exp.Coalesce,
    exp.Concat,
    exp.Count,
    exp.DenseRank,
    exp.Exists,
    exp.Greatest,
    exp.GroupConcat,
    exp.If,
    exp.Least,
    exp.Lower,
    exp.Max,
    exp.Min,
    exp.Nullif,
    exp.Or,
    exp.PercentileCont,
    exp.Rank,
    exp.Round,
    exp.RowNumber,
    exp.Stddev,
    exp.Sum,
    exp.Trim,
    exp.Upper,
)


def function_name(function: exp.Func) -> str:
    """Gets the function's name"""
    if isinstance(function, exp.Anonymous):
        return function.name.lower()
    return function.sql_name().lower()

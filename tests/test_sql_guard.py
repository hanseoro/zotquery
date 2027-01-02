from pathlib import Path

import pytest

from zotquery.sql_guard import UnsafeSQL, check_sql


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT title FROM courses",
        "SELECT title FROM courses;",
        "select title from COURSES",
        "SELECT c.id FROM courses c JOIN sections_v s ON s.course_id = c.id",
        "SELECT id FROM courses UNION SELECT course_id FROM sections_v",
        "WITH big AS (SELECT * FROM sections_v) SELECT count(*) FROM big",
        "SELECT title FROM courses WHERE title = 'x; DROP TABLE courses'",
    ],
)
def test_safe_queries_are_allowed(sql):
    check_sql(sql)


@pytest.mark.parametrize(
    ("sql", "reason"),
    [
        # Broken, empty or stacked
        ("SELECT FROM WHERE", "parse"),
        ("", "one statement"),
        ("-- just a comment", "one statement"),
        ("SELECT 1; DROP TABLE courses", "one statement"),
        # Not a SELECT
        ("DROP TABLE courses", "SELECT"),
        ("DELETE FROM courses", "SELECT"),
        ("SET statement_timeout = 0", "SELECT"),
        ("EXPLAIN ANALYZE DELETE FROM courses", "SELECT"),
        ("COPY courses TO '/tmp/stolen'", "SELECT"),
        # Starts like a SELECT, but writes or locks
        ("WITH x AS (DELETE FROM courses RETURNING id) SELECT * FROM x", "SELECT"),
        ("SELECT * INTO hacked FROM courses", "SELECT"),
        ("SELECT * FROM courses FOR UPDATE", "SELECT"),
        # Tables the agent shouldn't see
        ("SELECT * FROM load_runs", "load_runs"),
        ("SELECT * FROM pg_roles", "pg_roles"),
        ("SELECT * FROM pg_catalog.pg_roles", "pg_roles"),
        ("SELECT * FROM information_schema.tables", "tables"),
        ("SELECT * FROM other.courses", "courses"),
        ("SELECT (SELECT count(*) FROM load_runs)", "load_runs"),
        ("SELECT id FROM courses UNION SELECT usename FROM pg_user", "pg_user"),
        ("WITH x AS (SELECT * FROM pg_roles) SELECT * FROM x", "pg_roles"),
        ("WITH pg_roles AS (SELECT * FROM pg_roles) SELECT 1", "pg_roles"),
    ],
)
def test_unsafe_queries_are_refused_for_the_right_reason(sql, reason):
    with pytest.raises(UnsafeSQL, match=reason):
        check_sql(sql)


@pytest.mark.parametrize(
    "expression",
    [
        "round(sum(average_gpa * letter_count) / sum(letter_count), 3)",
        "count(DISTINCT course_id)",
        "CASE WHEN year = 2025 AND quarter = 'Fall' OR year = 2024 THEN 1 END",
        "coalesce(average_gpa, 0)::numeric",
        "rank() OVER (ORDER BY average_gpa DESC)",
        "sum(grade_a) FILTER (WHERE year = 2025)",
        "percentile_cont(0.5) WITHIN GROUP (ORDER BY average_gpa)",
    ],
)
def test_useful_functions_are_allowed(expression):
    check_sql(f"SELECT {expression} FROM sections_v")


@pytest.mark.parametrize(
    ("expression", "name"),
    [
        ("set_config('statement_timeout', '0', false)", "set_config"),
        ("SET_CONFIG('statement_timeout', '0', false)", "set_config"),
        ("\"set_config\"('statement_timeout', '0', false)", "set_config"),
        ("pg_catalog.set_config('statement_timeout', '0', false)", "set_config"),
        ("count(*) / length(set_config('a', 'b', false))", "set_config"),
        ("pg_sleep(60)", "pg_sleep"),
        ("pg_read_file('/etc/passwd')", "pg_read_file"),
        ("query_to_xml('DELETE FROM courses', true, true, '')", "query_to_xml"),
        ("repeat('x', 1000000000)", "repeat"),
        ("current_user", "current_user"),
    ],
)
def test_other_functions_are_refused_by_name(expression, name):
    with pytest.raises(UnsafeSQL, match=name):
        check_sql(f"SELECT {expression} FROM sections_v")


def test_functions_hidden_in_where_and_ctes_are_refused():
    for sql in (
        "SELECT id FROM courses WHERE pg_sleep(60) IS NULL",
        "WITH x AS (SELECT pg_sleep(60)) SELECT * FROM x",
        "SELECT id FROM courses ORDER BY pg_sleep(60)",
    ):
        with pytest.raises(UnsafeSQL, match="pg_sleep"):
            check_sql(sql)


@pytest.mark.parametrize("path", sorted(Path("sql").glob("*.sql")), ids=str)
def test_our_own_queries_are_allowed(path):
    check_sql(path.read_text())

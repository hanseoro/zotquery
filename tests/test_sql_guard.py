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

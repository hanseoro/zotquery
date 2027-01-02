from zotquery.tools import MAX_ROWS, run_sql

# Joins one row to itself to make 2, 4, 8 ... rows without extra test data.
DOUBLE = "(SELECT 1 AS n FROM courses UNION ALL SELECT 2 FROM courses)"


def many_rows(doublings):
    return "SELECT 1 AS n FROM " + ", ".join(
        f"{DOUBLE} AS t{i}" for i in range(doublings)
    )


def test_returns_columns_and_rows(reader):
    assert run_sql(reader, "SELECT id, course_numeric FROM courses;") == {
        "columns": ["id", "course_numeric"],
        "rows": [("STATS7", 7)],
        "truncated": False,
    }


def test_no_matching_rows_is_not_an_error(reader):
    result = run_sql(reader, "SELECT id FROM courses WHERE id = 'NOPE'")
    assert result == {"columns": ["id"], "rows": [], "truncated": False}


def test_refused_query_returns_the_reason(reader):
    assert "pg_sleep" in run_sql(reader, "SELECT pg_sleep(60)")["error"]


def test_database_error_returns_the_reason(reader):
    assert "titel" in run_sql(reader, "SELECT titel FROM courses")["error"]


def test_connection_still_works_after_an_error(reader):
    run_sql(reader, "SELECT titel FROM courses")
    assert run_sql(reader, "SELECT id FROM courses")["rows"] == [("STATS7",)]


def test_long_results_are_cut_and_say_so(reader):
    result = run_sql(reader, many_rows(8))  # 256 rows
    assert len(result["rows"]) == MAX_ROWS
    assert result["truncated"] is True


def test_role_stops_what_the_guard_misses(reader):
    sql = "SELECT (WITH load_runs AS (SELECT 1) SELECT 1) FROM load_runs"
    assert "permission denied" in run_sql(reader, sql)["error"]

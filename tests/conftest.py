import os
from pathlib import Path

import pytest

from zotquery.db import connect
from zotquery.loader import save_sections, upsert_courses

MIGRATIONS = sorted(Path("migrations").glob("*.sql"))


@pytest.fixture
def db():
    """Empty copies of tables. Nothing a test does here is ever saved."""
    if "POSTGRES_PASSWORD" not in os.environ:
        pytest.skip("needs Postgres: run with uv run --env-file .env pytest")
    conn = connect()
    try:
        conn.execute("CREATE SCHEMA test_only")
        conn.execute("SET search_path TO test_only")
        for path in MIGRATIONS:
            conn.execute(path.read_text())
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def reader(db):
    """The test database, seen through the agent's read-only role."""
    from test_loader_db import API_COURSE, API_SECTION

    upsert_courses(db, [API_COURSE])
    save_sections(db, [{**API_SECTION, "instructors": ["LEE, A."]}])
    db.execute("GRANT USAGE ON SCHEMA test_only TO zotquery_reader")
    db.execute("SET ROLE zotquery_reader")
    return db

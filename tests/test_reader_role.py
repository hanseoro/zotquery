import psycopg
import pytest
from test_loader_db import API_COURSE, API_SECTION

from zotquery.loader import save_sections, upsert_courses


@pytest.fixture
def reader(db):
    """The test database, seen through the agent's read-only role."""
    upsert_courses(db, [API_COURSE])
    save_sections(db, [{**API_SECTION, "instructors": ["LEE, A."]}])
    db.execute("GRANT USAGE ON SCHEMA test_only TO zotquery_reader")
    db.execute("SET ROLE zotquery_reader")
    return db


@pytest.mark.parametrize("table", ["courses", "sections_v", "section_instructors"])
def test_reader_can_read_approved_tables(reader, table):
    assert reader.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 1


@pytest.mark.parametrize(
    "attack",
    [
        "INSERT INTO section_instructors VALUES (1, 'FAKE, F.')",
        "UPDATE courses SET title = 'hacked'",
        "DELETE FROM section_instructors",
        "TRUNCATE section_instructors",
        "DROP TABLE courses CASCADE",
        "ALTER TABLE courses ADD COLUMN hacked text",
        "CREATE TABLE hacked (id integer)",
        "CREATE TEMPORARY TABLE hacked (id integer)",
        "ALTER ROLE zotquery_reader SUPERUSER",
        "SELECT * FROM load_runs",
        "SELECT * FROM sections",
        "SELECT pg_read_file('/etc/passwd')",
    ],
)
def test_reader_is_refused(reader, attack):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        reader.execute(attack)

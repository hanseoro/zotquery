import os
from pathlib import Path

import pytest

from zotquery.db import connect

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

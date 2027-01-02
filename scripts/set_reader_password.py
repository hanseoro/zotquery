"""Give the read-only role the password from POSTGRES_READER_PASSWORD."""

import os

from psycopg import sql

from zotquery.db import connect, connect_reader

with connect() as conn:
    conn.execute(
        sql.SQL("ALTER ROLE zotquery_reader PASSWORD {}").format(
            sql.Literal(os.environ["POSTGRES_READER_PASSWORD"])
        )
    )

with connect_reader() as conn:
    print("Connected as", conn.execute("SELECT current_user").fetchone()[0])

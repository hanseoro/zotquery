"""Connect to Postgres."""

import os

import psycopg


def connect() -> psycopg.Connection:
    return psycopg.connect(
        host="localhost",
        dbname="zotquery",
        user="zotquery",
        password=os.environ["POSTGRES_PASSWORD"],
    )


def connect_reader() -> psycopg.Connection:
    """Connect with the agent's read-only role."""
    return psycopg.connect(
        host="localhost",
        dbname="zotquery",
        user="zotquery_reader",
        password=os.environ["POSTGRES_READER_PASSWORD"],
    )

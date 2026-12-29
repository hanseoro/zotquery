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

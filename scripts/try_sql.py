"""Run one query the way the agent will. Usage: try_sql.py "SELECT ..." """

import sys

from zotquery.db import connect_reader
from zotquery.tools import run_sql

with connect_reader() as conn:
    result = run_sql(conn, sys.argv[1])

for key, value in result.items():
    print(f"{key}: {value}")

from pathlib import Path
import sqlite3
import pandas as pd

project_folder = Path(__file__).parent
database_path = project_folder / "kepler.db"

# Avoid accidentally creating an empty database if the path is wrong.
if not database_path.exists():
    raise FileNotFoundError(f"Database not found: {database_path}")

connection = sqlite3.connect(database_path)

try:
    sql_text = (project_folder / "queries.sql").read_text()

    # These queries are separated by semicolons.
    queries = [
        query.strip()
        for query in sql_text.split(";")
        if query.strip()
    ]

    for number, query in enumerate(queries, start=1):
        result = pd.read_sql_query(query, connection)

        print(f"\nQuery {number}")
        print(result.head(10).to_string(index=False))
        print("Total result rows:", len(result))

finally:
    connection.close()
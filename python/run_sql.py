"""
Run the SQL analysis.

What this script does:
  1. Reads the clean CSV file (data/migration_by_country_of_birth.csv).
  2. Loads it into a SQLite database (data/migration.db), table "migration".
  3. Runs every question in sql/migration_analysis.sql and prints the answer.

How to run (from the main folder of the project):
    python python/run_sql.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

# Folder paths, worked out from where this file lives
PROJECT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT / "data" / "migration_by_country_of_birth.csv"
DB_FILE = PROJECT / "data" / "migration.db"
SQL_FILE = PROJECT / "sql" / "migration_analysis.sql"


def load_database():
    """Create (or replace) the SQLite database from the CSV file."""
    data = pd.read_csv(CSV_FILE)
    connection = sqlite3.connect(DB_FILE)
    data.to_sql("migration", connection, if_exists="replace", index=False)
    print(f"Loaded {len(data):,} rows into {DB_FILE.name}\n")
    return connection


def split_questions(sql_text):
    """Split the .sql file into (question, query) pairs.

    Every query starts with a comment line like "-- Q1: ...".
    """
    questions = []
    for block in sql_text.split("\n-- Q")[1:]:
        lines = block.strip().splitlines()
        title = "Q" + lines[0].strip()
        # Keep extra comment lines as part of the title, the rest is the query
        query_lines = []
        for line in lines[1:]:
            if line.startswith("--") and not query_lines:
                title += " " + line.lstrip("- ").strip()
            else:
                query_lines.append(line)
        questions.append((title, "\n".join(query_lines)))
    return questions


def main():
    connection = load_database()
    sql_text = SQL_FILE.read_text(encoding="utf-8")

    pd.set_option("display.width", 120)
    for title, query in split_questions(sql_text):
        print("=" * 80)
        print(title)
        print("=" * 80)
        answer = pd.read_sql_query(query, connection)
        print(answer.to_string(index=False))
        print()

    connection.close()


if __name__ == "__main__":
    main()

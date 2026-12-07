from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

DB_COLUMNS = [
    "sid", "name", "dept", "mid", "fin", "absent", "hw", "att", "total", "rank", "grade"
]


def initialize_database(path: str | Path = "stat2030.db") -> None:
    database = Path(path)
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                sid TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                dept TEXT NOT NULL,
                mid REAL NOT NULL,
                fin REAL NOT NULL,
                absent INTEGER NOT NULL,
                hw REAL NOT NULL,
                att INTEGER NOT NULL,
                total REAL NOT NULL,
                rank INTEGER NOT NULL,
                grade TEXT NOT NULL CHECK (grade IN ('A', 'B', 'C', 'F'))
            )
            """
        )


def save_students(students: pd.DataFrame, path: str | Path = "stat2030.db") -> None:
    initialize_database(path)
    records = [tuple(row) for row in students.loc[:, DB_COLUMNS].itertuples(index=False, name=None)]
    with sqlite3.connect(path) as connection:
        connection.execute("DELETE FROM students")
        connection.executemany(
            """
            INSERT INTO students (sid, name, dept, mid, fin, absent, hw, att, total, rank, grade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records,
        )


def get_students(path: str | Path = "stat2030.db") -> pd.DataFrame:
    initialize_database(path)
    with sqlite3.connect(path) as connection:
        return pd.read_sql_query(
            "SELECT sid, name, dept, mid, fin, absent, hw, att, total, rank, grade "
            "FROM students ORDER BY rank, sid",
            connection,
        )


def get_student(sid: str, name: str, path: str | Path = "stat2030.db") -> dict | None:
    initialize_database(path)
    with sqlite3.connect(path) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT sid, name, dept, mid, fin, absent, hw, att, total, rank, grade "
            "FROM students WHERE sid = ? AND name = ?",
            (sid.strip(), name.strip()),
        ).fetchone()
    return dict(row) if row is not None else None


def find_students(
    sid: str = "", name: str = "", path: str | Path = "stat2030.db"
) -> pd.DataFrame:
    """Find by either field; return all matches so duplicate names are distinct."""
    sid = sid.strip()
    name = name.strip()
    if not sid and not name:
        return pd.DataFrame(columns=DB_COLUMNS)

    filters = []
    parameters = []
    if sid:
        filters.append("sid = ?")
        parameters.append(sid)
    if name:
        filters.append("name = ?")
        parameters.append(name)

    initialize_database(path)
    with sqlite3.connect(path) as connection:
        return pd.read_sql_query(
            "SELECT sid, name, dept, mid, fin, absent, hw, att, total, rank, grade "
            f"FROM students WHERE {' AND '.join(filters)} ORDER BY rank, sid",
            connection,
            params=parameters,
        )

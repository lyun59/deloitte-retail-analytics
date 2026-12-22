"""Load schema.sql into an in-memory SQLite database and check that it behaves as intended.

Run from anywhere: python exercises/sql_schema/check_schema.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA.read_text())
    return con


def rejects(con: sqlite3.Connection, sql: str, params: tuple = ()) -> bool:
    try:
        con.execute(sql, params)
    except sqlite3.IntegrityError:
        return True
    return False


def run_checks() -> dict[str, bool]:
    con = connect()
    con.execute("INSERT INTO Locations VALUES ('90001', 'Los Angeles', 'California')")
    con.execute("INSERT INTO Customers (CustomerID, ZipCode) VALUES (1, '90001')")
    con.execute("INSERT INTO Customers (CustomerID, ZipCode, Churn, ChurnReason) VALUES (2, '90001', TRUE, 'Competitor offer')")
    con.execute("INSERT INTO Services VALUES (1, 'Fiber optic', 'Month-to-month', 70.35, FALSE)")
    con.execute("INSERT INTO Status VALUES (1, 3, 4)")
    return {
        "two customers can share a zip code": con.execute("SELECT COUNT(*) FROM Customers WHERE ZipCode = '90001'").fetchone()[0] == 2,
        "a customer needs a known zip code": rejects(con, "INSERT INTO Customers (CustomerID, ZipCode) VALUES (3, '99999')"),
        "services need a known customer": rejects(con, "INSERT INTO Services VALUES (9, 'DSL', 'One year', 20.0, TRUE)"),
        "status needs a known customer": rejects(con, "INSERT INTO Status VALUES (9, 5, 5)"),
        "one services row per customer": rejects(con, "INSERT INTO Services VALUES (1, 'DSL', 'One year', 20.0, TRUE)"),
        "no churn reason without churn": rejects(con, "INSERT INTO Customers (CustomerID, ZipCode, ChurnReason) VALUES (4, '90001', 'Moved')"),
        "no negative charges": rejects(con, "INSERT INTO Services VALUES (2, 'DSL', 'One year', -5.0, TRUE)"),
    }


if __name__ == "__main__":
    results = run_checks()
    for name, ok in results.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    raise SystemExit(0 if all(results.values()) else 1)

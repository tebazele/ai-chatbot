"""SQLite helpers for the Hammer & Hearth demo."""
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "hammer_hearth.db"
SEED_PATH = Path(__file__).parent / "seed.sql"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create and seed the database if it doesn't already exist."""
    if DB_PATH.exists():
        return
    sql = SEED_PATH.read_text()
    with _connect() as conn:
        conn.executescript(sql)


def run_query(sql: str, params: tuple = ()) -> list[dict]:
    """Execute a read-only query and return rows as a list of dicts."""
    with _connect() as conn:
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]


# ---------- Tool-use helpers ----------

def get_jobs_by_status(status: str) -> list[dict]:
    return run_query(
        "SELECT j.id, c.name AS customer, j.job_type, j.description, "
        "j.quoted_amount, j.final_amount, j.status, j.start_date, j.completion_date "
        "FROM jobs j JOIN customers c ON c.id = j.customer_id "
        "WHERE j.status = ? ORDER BY j.id",
        (status,),
    )


def get_jobs_by_customer(customer_name: str) -> list[dict]:
    return run_query(
        "SELECT j.id, c.name AS customer, j.job_type, j.description, "
        "j.quoted_amount, j.final_amount, j.status, j.start_date, j.completion_date "
        "FROM jobs j JOIN customers c ON c.id = j.customer_id "
        "WHERE c.name LIKE ? ORDER BY j.id",
        (f"%{customer_name}%",),
    )


def get_revenue_by_period(start_date: str, end_date: str, job_type: str | None = None) -> list[dict]:
    """Sum final_amount for completed jobs whose completion_date is in [start, end]."""
    sql = (
        "SELECT COALESCE(j.job_type, 'all') AS job_type, "
        "COUNT(*) AS job_count, "
        "ROUND(SUM(j.final_amount), 2) AS total_revenue, "
        "ROUND(AVG(j.final_amount), 2) AS avg_revenue "
        "FROM jobs j "
        "WHERE j.status = 'completed' "
        "AND j.completion_date BETWEEN ? AND ? "
    )
    params: tuple = (start_date, end_date)
    if job_type:
        sql += "AND j.job_type = ? "
        params = (start_date, end_date, job_type)
    sql += "GROUP BY j.job_type ORDER BY total_revenue DESC"
    return run_query(sql, params)


def get_customer_list() -> list[dict]:
    return run_query(
        "SELECT c.id, c.name, c.email, c.city, c.state, c.created_date, "
        "COUNT(j.id) AS job_count, "
        "ROUND(COALESCE(SUM(j.final_amount), 0), 2) AS lifetime_spend "
        "FROM customers c LEFT JOIN jobs j ON j.customer_id = c.id AND j.status = 'completed' "
        "GROUP BY c.id ORDER BY lifetime_spend DESC"
    )


SCHEMA_DDL = """\
CREATE TABLE customers (
    id           INTEGER PRIMARY KEY,
    name         TEXT,
    email        TEXT,
    city         TEXT,
    state        TEXT,
    created_date TEXT      -- ISO date 'YYYY-MM-DD'
);

CREATE TABLE jobs (
    id              INTEGER PRIMARY KEY,
    customer_id     INTEGER REFERENCES customers(id),
    job_type        TEXT,    -- one of: 'kitchen remodel', 'bathroom remodel', 'deck', 'flooring', 'roofing', 'siding'
    description     TEXT,
    quoted_amount   REAL,
    final_amount    REAL,    -- NULL if not yet completed
    status          TEXT,    -- one of: 'completed', 'in_progress', 'quoted', 'cancelled'
    start_date      TEXT,    -- ISO date, NULL if not started
    completion_date TEXT     -- ISO date, NULL if not completed
);
"""

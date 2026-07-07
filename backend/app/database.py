import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config import DATABASE_PATH


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_all(conn, query, params=None):
    cur = conn.execute(query, params or ())
    return cur.fetchall()


def fetch_one(conn, query, params=None):
    cur = conn.execute(query, params or ())
    return cur.fetchone()

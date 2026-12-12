"""SQLite schema and connection helpers."""
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL, venue TEXT NOT NULL, category TEXT NOT NULL, starts_at TEXT NOT NULL,
  price REAL NOT NULL CHECK(price >= 0), seats INTEGER NOT NULL CHECK(seats >= 0));
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id), event_id INTEGER NOT NULL REFERENCES events(id),
  tickets INTEGER NOT NULL, total_price REAL NOT NULL, booked_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'confirmed');
"""

def connect(path):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db(path):
    with closing(connect(path)) as conn:
        conn.executescript(SCHEMA)

def make_admin(path, email):
    with closing(connect(path)) as conn, conn:
        conn.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))

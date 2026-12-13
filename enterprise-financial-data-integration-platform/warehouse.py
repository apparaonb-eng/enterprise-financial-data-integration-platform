"""Central warehouse (SQLite here; swap for Postgres / Snowflake / BigQuery)."""
import sqlite3

from config import WAREHOUSE_DB


def connect():
    c = sqlite3.connect(WAREHOUSE_DB)
    c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS transactions(
        fingerprint TEXT PRIMARY KEY, source TEXT, txn_id TEXT, date TEXT, amount REAL,
        currency TEXT, amount_base REAL, description TEXT, account TEXT);
    CREATE TABLE IF NOT EXISTS rejects(source TEXT, raw TEXT, reason TEXT);
    CREATE TABLE IF NOT EXISTS runs(ts TEXT DEFAULT CURRENT_TIMESTAMP, source TEXT,
        read INT, loaded INT, duplicates INT, rejected INT);
    """)
    return c


def load(c, fp, r):
    """Idempotent insert. Returns True if new, False if duplicate."""
    cur = c.execute("INSERT OR IGNORE INTO transactions VALUES(?,?,?,?,?,?,?,?,?)",
                    (fp, r["source"], r["txn_id"], r["date"], r["amount"], r["currency"],
                     r["amount_base"], r["description"], r["account"]))
    return cur.rowcount == 1

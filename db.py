import sqlite3
from pathlib import Path
from typing import Dict, Any

# Always use the same DB in project root
DB_PATH = Path(__file__).resolve().parent / "app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT,
    subject TEXT,
    body TEXT,
    sent_date TEXT,
    sentiment TEXT,
    priority TEXT,
    queue_score REAL,
    extracted_json TEXT,
    reply_draft TEXT,
    status TEXT DEFAULT 'pending'
);
"""

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

def init_db():
    conn = get_conn()
    with conn:
        conn.executescript(SCHEMA)
    conn.close()

def upsert_email(rec: Dict[str, Any]):
    conn = get_conn()
    with conn:
        conn.execute("""
            INSERT INTO emails (sender, subject, body, sent_date, sentiment, priority, queue_score, extracted_json, reply_draft, status)
            VALUES (:sender, :subject, :body, :sent_date, :sentiment, :priority, :queue_score, :extracted_json, :reply_draft, :status)
        """, rec)
    conn.close()

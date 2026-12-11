import sqlite3

from .config import DB_PATH


def conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS documents(
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, path TEXT,
            pages INTEGER NOT NULL, chunk_count INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'indexed',
            summary TEXT, questions TEXT,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS chunks(
            id INTEGER PRIMARY KEY, doc_id INTEGER NOT NULL,
            page INTEGER NOT NULL, text TEXT NOT NOT NULL,
            FOREIGN KEY(doc_id) REFERENCES documents(id) ON DELETE CASCADE);
        """)
        columns = {row["name"] for row in c.execute("PRAGMA table_info(documents)")}
        for name, definition in (
            ("path", "TEXT"),
            ("chunk_count", "INTEGER NOT NULL DEFAULT 0"),
            ("status", "TEXT NOT NULL DEFAULT 'indexed'"),
        ):
            if name not in columns:
                c.execute(f"ALTER TABLE documents ADD COLUMN {name} {definition}")
        c.execute("CREATE INDEX IF NOT EXISTS idx_chunks_doc_id ON chunks(doc_id)")

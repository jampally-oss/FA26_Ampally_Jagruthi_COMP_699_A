import sqlite3
from pathlib import Path

def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def initialize_database(path):
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connect(path) as db:
        db.executescript(schema)

        for table in ('processes', 'scenarios'):
            columns = {r['name'] for r in db.execute(f'PRAGMA table_info({table})')}
            if 'created_by_user_id' not in columns:
                db.execute(f'ALTER TABLE {table} ADD COLUMN created_by_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL')
        columns = {r['name'] for r in db.execute('PRAGMA table_info(users)')}
        if 'session_version' not in columns:
            db.execute('ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 0')

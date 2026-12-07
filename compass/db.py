"""Database layer: schema + connection.

WHY SQLite: one local file, no server, nothing exposed to the network.
WHY separate tables for grades and mistakes: school records (assignments/grade_events) must never be
mixed with interpretations (mistakes.origin = 'user' or 'ai_inference').
"""
import sqlite3

SCHEMA = """
-- One row per class. source_id is the school's own ID so re-imports update instead of duplicating.
CREATE TABLE IF NOT EXISTS courses(
 id INTEGER PRIMARY KEY, source_id TEXT UNIQUE NOT NULL, name TEXT NOT NULL, term TEXT);

-- Current state of each assignment (OFFICIAL RECORD data, copied from the school export).
CREATE TABLE IF NOT EXISTS assignments(
 id INTEGER PRIMARY KEY, source_id TEXT UNIQUE NOT NULL, course_id INTEGER NOT NULL REFERENCES courses(id),
 title TEXT NOT NULL, category TEXT, due_date TEXT, points_possible REAL, points_earned REAL,
 status TEXT NOT NULL CHECK(status IN ('graded','missing','submitted','upcoming','excused')),
 feedback TEXT, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

-- Append-only history: a row is added only when a grade or status actually changes.
CREATE TABLE IF NOT EXISTS grade_events(
 id INTEGER PRIMARY KEY, assignment_id INTEGER NOT NULL REFERENCES assignments(id),
 points_earned REAL, status TEXT, recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

-- Interpretations. The CHECK forces every note to declare who produced it.
CREATE TABLE IF NOT EXISTS mistakes(
 id INTEGER PRIMARY KEY, assignment_id INTEGER REFERENCES assignments(id), tag TEXT NOT NULL, note TEXT,
 origin TEXT NOT NULL CHECK(origin IN ('user','ai_inference')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

-- Reserved for tracking study strategies (not yet used by any command).
CREATE TABLE IF NOT EXISTS study_log(
 id INTEGER PRIMARY KEY, course_id INTEGER REFERENCES courses(id), topic TEXT, strategy TEXT, minutes INTEGER,
 outcome TEXT, logged_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

-- Audit trail of imports (what file, how many rows, what changed).
CREATE TABLE IF NOT EXISTS import_log(
 id INTEGER PRIMARY KEY, file TEXT, rows INTEGER, added INTEGER, changed INTEGER, at TEXT DEFAULT CURRENT_TIMESTAMP);
"""

def connect(path="compass.db", key=None):
    """Open (and create if needed) the database.

    Plain SQLite by default. If `key` is given we REQUIRE SQLCipher (pip install sqlcipher3) and
    refuse to fall back silently, so you never think data is encrypted when it is not.
    Alternative that needs no extra package: keep the file on a BitLocker-encrypted drive.
    """
    if key:
        try:
            import sqlcipher3 as sq
        except ImportError:
            raise RuntimeError("Encryption requested but sqlcipher3 is not installed")
        # Alphanumeric only: the key is placed in a PRAGMA statement, so we avoid quoting problems.
        if not key.isalnum():
            raise ValueError("Starter accepts alphanumeric keys only; load from a secret store")
        db = sq.connect(path)
        db.execute(f"PRAGMA key = '{key}'")
    else:
        db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys=ON")  # enforce relationships between tables
    db.executescript(SCHEMA)
    return db

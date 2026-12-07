"""Import a gradebook CSV export into the database.

This is the ONLY way data enters the app today. It reads a file the student already has; it never
contacts a school system, never logs in, and never writes anything back.
"""
import csv, json
from datetime import date

# Which CSV column feeds which field. Override with a JSON file (--map) to match your school's export.
DEFAULT_MAP = {"course_id":"course_id","course":"course","assignment_id":"assignment_id","title":"title",
 "due":"due","possible":"possible","earned":"earned","status":"status","category":"category","feedback":"feedback"}

# Known status words -> our fixed set. None means "work it out from the other columns".
STATUS = {"graded":"graded","grade":"graded","scored":"graded","missing":"missing","late":"missing","submitted":"submitted",
 "turned in":"submitted","upcoming":"upcoming","excused":"excused","exempt":"excused","":None}

def _num(v):
    """Parse a number; blanks and placeholders like '--' or 'N/A' become None (no grade yet)."""
    v = (v or "").strip().replace("%","")
    return None if v in ("","-","--","N/A","n/a") else float(v)

def _status(raw, earned, due):
    """Normalize a status. Unknown words raise an error on purpose: guessing could hide bad data."""
    s = STATUS.get((raw or "").strip().lower(), "?")
    if s == "?": raise ValueError(f"Unknown status {raw!r}; extend STATUS or fix the export")
    if s: return s
    if earned is not None: return "graded"                               # has a score -> graded
    return "missing" if due and due < date.today().isoformat() else "upcoming"  # no score: overdue or not yet due

def import_csv(db, path, mapping=None, dry_run=False):
    """Upsert every row. Re-running the same file changes nothing (idempotent).

    dry_run=True does all the work, then rolls back, so you can preview the result safely.
    Returns counts: rows read, assignments added, assignments whose grade/status changed.
    """
    m = {**DEFAULT_MAP, **(mapping or {})}
    added = changed = rows = 0
    with open(path, newline="", encoding="utf-8-sig") as fh:   # utf-8-sig handles Excel's hidden BOM
        data = list(csv.DictReader(fh))
    for r in data:
        g = lambda k: (r.get(m[k]) or "").strip()               # read a mapped column safely
        rows += 1
        earned, due = _num(g("earned")), g("due") or None
        status = _status(g("status"), earned, due)
        # Course: insert, or just refresh its name if the school ID already exists.
        db.execute("INSERT INTO courses(source_id,name) VALUES(?,?) ON CONFLICT(source_id) DO UPDATE SET name=excluded.name",
                   (g("course_id"), g("course")))
        cid = db.execute("SELECT id FROM courses WHERE source_id=?", (g("course_id"),)).fetchone()[0]
        old = db.execute("SELECT id,points_earned,status FROM assignments WHERE source_id=?", (g("assignment_id"),)).fetchone()
        vals = (g("title"), g("category") or None, due, _num(g("possible")), earned, status, g("feedback") or None)
        if old is None:   # new assignment: insert it and record its first history event
            cur = db.execute("INSERT INTO assignments(source_id,course_id,title,category,due_date,points_possible,points_earned,status,feedback) VALUES(?,?,?,?,?,?,?,?,?)",
                             (g("assignment_id"), cid, *vals))
            db.execute("INSERT INTO grade_events(assignment_id,points_earned,status) VALUES(?,?,?)", (cur.lastrowid, earned, status)); added += 1
        else:             # existing assignment: update in place (no duplicate), log history only if grade/status moved
            db.execute("UPDATE assignments SET title=?,category=?,due_date=?,points_possible=?,points_earned=?,status=?,feedback=?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (*vals, old[0]))
            if (old[1], old[2]) != (earned, status):
                db.execute("INSERT INTO grade_events(assignment_id,points_earned,status) VALUES(?,?,?)", (old[0], earned, status)); changed += 1
    if dry_run: db.rollback()
    else:
        db.execute("INSERT INTO import_log(file,rows,added,changed) VALUES(?,?,?,?)", (str(path), rows, added, changed)); db.commit()
    return {"rows": rows, "added": added, "changed": changed, "dry_run": dry_run}

def load_mapping(path):
    """Read a JSON column-mapping file, e.g. {"earned": "Score", "title": "Assignment Name"}."""
    with open(path) as f: return json.load(f)

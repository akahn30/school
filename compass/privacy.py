"""Data-rights features: export everything, delete everything."""
import json, os

def export_json(db, path):
    """Dump every table to a JSON file so the student can inspect or move their own data."""
    out = {}
    for t in ("courses","assignments","grade_events","mistakes","study_log"):   # fixed list, not user input
        cur = db.execute(f"SELECT * FROM {t}")
        cols = [d[0] for d in cur.description]
        out[t] = [dict(zip(cols, r)) for r in cur.fetchall()]
    with open(path, "w") as f: json.dump(out, f, indent=2)
    return path

def delete_all(db, path="compass.db", confirm=False):
    """Permanently remove the database file. Requires confirm=True so it can't happen by accident.
    NOTE: deleting a file does not securely wipe disk blocks; use full-disk encryption for that."""
    if not confirm: raise ValueError("Pass confirm=True to permanently delete all data")
    db.close()
    if os.path.exists(path): os.remove(path)

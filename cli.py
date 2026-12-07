"""Command-line entry point for Mustang Compass. Run `python cli.py -h` for help."""
import argparse
from compass import db as D, importer, report, privacy, APP_NAME, TAGLINE, __version__

p = argparse.ArgumentParser(prog="compass", description=f"{APP_NAME} v{__version__} - {TAGLINE}")
s = p.add_subparsers(dest="cmd", required=True)
i = s.add_parser("import", help="import a gradebook CSV"); i.add_argument("csv"); i.add_argument("--map", help="JSON column mapping"); i.add_argument("--dry-run", action="store_true", help="preview, save nothing")
s.add_parser("report", help="print the weekly report")
e = s.add_parser("export", help="export all data to JSON"); e.add_argument("out")
t = s.add_parser("tag", help="log a mistake pattern on an assignment"); t.add_argument("assignment_source_id"); t.add_argument("tag"); t.add_argument("--note")
d = s.add_parser("delete", help="delete ALL data"); d.add_argument("--yes", action="store_true", help="required confirmation")
a = s.add_parser("ask", help="ask Gemini (optional, needs approval + API key)"); a.add_argument("question")
x = p.parse_args(); db = D.connect()

if x.cmd=="import": print(importer.import_csv(db, x.csv, importer.load_mapping(x.map) if x.map else None, x.dry_run))
elif x.cmd=="report": print(report.weekly_report(db))
elif x.cmd=="export": print(privacy.export_json(db, x.out))
elif x.cmd=="tag":
    r = db.execute("SELECT id FROM assignments WHERE source_id=?", (x.assignment_source_id,)).fetchone()
    if r is None: raise SystemExit("Unknown assignment id")
    # Tags typed by the student are stored as origin='user' (a human observation, not an AI guess).
    db.execute("INSERT INTO mistakes(assignment_id,tag,note,origin) VALUES(?,?,?,'user')", (r[0], x.tag, x.note)); db.commit()
elif x.cmd=="delete": privacy.delete_all(db, confirm=x.yes)
elif x.cmd=="ask":
    from compass import gemini_client; print(gemini_client.ask(db, x.question))

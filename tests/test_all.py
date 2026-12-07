"""Automated tests (13). Run: python tests/test_all.py  - uses made-up sample data only."""
import os, sys, tempfile, unittest, json
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from compass import db as D, importer, analysis as A, tools, privacy, report
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sample_export.csv")
T = date(2026,12,7)   # fixed "today" so date-based tests are repeatable
def rd(p):
    with open(p) as f: return f.read()
def wr(p,s):
    with open(p,"w") as f: f.write(s)
class T1(unittest.TestCase):
    def setUp(self):   # fresh temporary database for every test
        self.d = tempfile.mkdtemp(); self.db = D.connect(os.path.join(self.d,"t.db")); importer.import_csv(self.db, CSV)
    def tearDown(self):
        try: self.db.close()
        except Exception: pass
    def test_idempotent(self):                 # importing twice must not duplicate anything
        r = importer.import_csv(self.db, CSV); self.assertEqual((r["added"],r["changed"]),(0,0))
        self.assertEqual(self.db.execute("select count(*) from assignments").fetchone()[0],6)
    def test_grade_change_logged_not_duplicated(self):   # a corrected grade updates the row and adds one history event
        p = os.path.join(self.d,"c.csv"); wr(p, rd(CSV).replace("Quiz 1,2026-10-20,20,12","Quiz 1,2026-10-20,20,15"))
        self.assertEqual(importer.import_csv(self.db,p)["changed"],1)
        self.assertEqual(self.db.execute("select count(*) from grade_events where assignment_id=(select id from assignments where source_id='A1')").fetchone()[0],2)
        self.assertEqual(self.db.execute("select count(*) from assignments").fetchone()[0],6)
    def test_status_inference(self):           # blank status + past due + no score = missing
        self.assertEqual({a["title"] for a in A.missing(self.db)},{"HW 5"})
    def test_grades(self):                     # Algebra (12+17)/40 = 72.5; English (35+44)/100 = 79
        g = {x["course"]:x["percent"] for x in A.course_grades(self.db)}; self.assertEqual(g["Algebra"],72.5); self.assertEqual(g["English"],79.0)
    def test_trend(self):                      # Algebra: 60% a month before, 85% recently -> +25
        t = {x["course"]:x for x in A.trend(self.db,30,T)}; self.assertEqual(t["Algebra"]["change"],25.0)
    def test_unknown_status_rejected(self):    # bad data must fail loudly
        p = os.path.join(self.d,"b.csv"); wr(p, rd(CSV).replace(",graded,quiz,Sign",",weird,quiz,Sign"))
        with self.assertRaises(ValueError): importer.import_csv(self.db,p)
    def test_dry_run_changes_nothing(self):
        db2 = D.connect(os.path.join(self.d,"n.db")); importer.import_csv(db2, CSV, dry_run=True)
        self.assertEqual(db2.execute("select count(*) from assignments").fetchone()[0],0); db2.close()
    def test_mistakes_and_origin_check(self):  # repeated tag = pattern; invalid origin is refused by the database
        for _ in range(2): self.db.execute("insert into mistakes(assignment_id,tag,origin) values(1,'sign errors','user')")
        self.assertEqual(A.mistake_patterns(self.db)[0]["count"],2)
        with self.assertRaises(Exception): self.db.execute("insert into mistakes(tag,origin) values('x','bogus')")
    def test_tools_whitelist(self):            # unknown tools rejected; unexpected arguments dropped
        self.assertEqual(tools.dispatch(self.db,"get_missing_assignments")[0]["title"],"HW 5")
        with self.assertRaises(ValueError): tools.dispatch(self.db,"drop_table")
        tools.dispatch(self.db,"get_upcoming",{"days":3,"evil":"x"})
    def test_no_write_tools(self):             # structural guarantee: every model-facing tool is a getter
        self.assertTrue(all(k.startswith("get_") for k in tools.REGISTRY))
    def test_export_delete(self):
        p = privacy.export_json(self.db, os.path.join(self.d,"e.json")); self.assertEqual(len(json.loads(rd(p))["assignments"]),6)
        with self.assertRaises(ValueError): privacy.delete_all(self.db, confirm=False)
        path = os.path.join(self.d,"t.db"); privacy.delete_all(self.db, path, True); self.assertFalse(os.path.exists(path))
    def test_report(self):
        self.assertIn("Weekly report", report.weekly_report(self.db))
    def test_encryption_refuses_silent_fallback(self):
        try:
            import sqlcipher3; self.skipTest("sqlcipher installed")
        except ImportError:
            with self.assertRaises(RuntimeError): D.connect(os.path.join(self.d,"k.db"), key="x")
if __name__=="__main__": unittest.main()

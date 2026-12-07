"""Analysis: plain, auditable calculations. No AI here, so results are reproducible and explainable."""
from datetime import date, timedelta

def course_grades(db):
    """Weighted-by-points percentage per course, using only graded work. Lowest grade first."""
    q = """SELECT c.name, SUM(a.points_earned), SUM(a.points_possible), COUNT(*) FROM assignments a JOIN courses c ON c.id=a.course_id
           WHERE a.status='graded' AND a.points_possible>0 GROUP BY c.id ORDER BY 2*1.0/3"""
    return [{"course":n,"percent":round(100*e/p,1),"graded_count":k} for n,e,p,k in db.execute(q)]
    # NOTE: this is a points-based estimate, NOT the school's official grade (schools may weight categories).

def missing(db):
    """Everything currently flagged missing, oldest due date first."""
    return [{"course":c,"title":t,"due":d} for c,t,d in db.execute(
        "SELECT c.name,a.title,a.due_date FROM assignments a JOIN courses c ON c.id=a.course_id WHERE a.status='missing' ORDER BY a.due_date")]

def upcoming(db, days=7, today=None):
    """Work due within `days` days (includes overdue-missing items in that window)."""
    t = today or date.today(); end = (t+timedelta(days=days)).isoformat()
    return [{"course":c,"title":ti,"due":d} for c,ti,d in db.execute(
        "SELECT c.name,a.title,a.due_date FROM assignments a JOIN courses c ON c.id=a.course_id WHERE a.status IN ('upcoming','missing') AND a.due_date BETWEEN ? AND ? ORDER BY a.due_date",(t.isoformat(),end))]

def _avg(db, cid, start, end):
    """Points-based average for one course over [start, end) by due date; None if nothing graded."""
    r = db.execute("SELECT SUM(points_earned),SUM(points_possible) FROM assignments WHERE course_id=? AND status='graded' AND points_possible>0 AND due_date>=? AND due_date<?",(cid,start,end)).fetchone()
    return round(100*r[0]/r[1],1) if r[1] else None

def trend(db, days=30, today=None):
    """Compare the most recent `days` with the `days` before that. Positive change = improvement."""
    t = today or date.today(); a, b, c = (t-timedelta(days=2*days)).isoformat(), (t-timedelta(days=days)).isoformat(), (t+timedelta(days=1)).isoformat()
    out = []
    for cid, name in db.execute("SELECT id,name FROM courses").fetchall():
        prev, cur = _avg(db,cid,a,b), _avg(db,cid,b,c)
        out.append({"course":name,"previous":prev,"recent":cur,"change":None if prev is None or cur is None else round(cur-prev,1)})
    return out

def mistake_patterns(db, min_count=2):
    """Tags that occur at least `min_count` times: a single mistake is noise, a repeat is a pattern."""
    return [{"tag":t,"count":n,"courses":cs} for t,n,cs in db.execute(
        """SELECT m.tag,COUNT(*),GROUP_CONCAT(DISTINCT c.name) FROM mistakes m JOIN assignments a ON a.id=m.assignment_id
           JOIN courses c ON c.id=a.course_id GROUP BY m.tag HAVING COUNT(*)>=? ORDER BY 2 DESC""",(min_count,))]

def priorities(db, today=None):
    """Rule-based priority score per course (higher = look at it first).

    +10 per missing assignment, +5 per item due within 7 days, +(90 - grade) when below 90%.
    Deliberately simple so you can see exactly why a course ranks where it does.
    """
    grades = {g["course"]:g["percent"] for g in course_grades(db)}
    score = {}
    for m in missing(db): score[m["course"]] = score.get(m["course"],0)+10
    for u in upcoming(db, 7, today): score[u["course"]] = score.get(u["course"],0)+5
    for c,p in grades.items(): score[c] = score.get(c,0)+max(0,90-p)
    return sorted(({"course":c,"score":round(s,1),"grade":grades.get(c)} for c,s in score.items()), key=lambda x:-x["score"])

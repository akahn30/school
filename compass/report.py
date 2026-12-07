"""Weekly report in Markdown. Uses only analysis.py, so it needs no AI and sends nothing anywhere."""
from . import analysis as A
from . import APP_NAME, TAGLINE

def weekly_report(db):
    L = [f"# {APP_NAME} - Weekly report", f"_{TAGLINE}_", "",
         "_Estimates from imported data; the school's gradebook is the official record._", "",
         "## Grades (school records)"]
    L += [f"- {g['course']}: {g['percent']}% ({g['graded_count']} graded)" for g in A.course_grades(db)] or ["- none"]
    L += ["", "## Missing"] + ([f"- {m['course']}: {m['title']} (due {m['due']})" for m in A.missing(db)] or ["- none"])
    L += ["", "## Due in 7 days"] + ([f"- {u['course']}: {u['title']} ({u['due']})" for u in A.upcoming(db)] or ["- none"])
    L += ["", "## 30-day change"] + [f"- {t['course']}: {t['change']:+}" for t in A.trend(db) if t["change"] is not None]
    L += ["", "## Recurring mistakes"] + ([f"- {m['tag']} x{m['count']} ({m['courses']})" for m in A.mistake_patterns(db)] or ["- none logged"])
    L += ["", "## Priority order (rule-based)"] + [f"{i}. {p['course']} (score {p['score']})" for i,p in enumerate(A.priorities(db),1)]
    return "\n".join(L)

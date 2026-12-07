"""The ONLY surface an AI model can touch. Every function here is read-only (names start with get_).

Data minimization: results contain course names, titles, dates and scores - never the student's name,
school ID, or teacher names. Any model (Gemini, ChatGPT, a local model) can use the same functions.
"""
from . import analysis as A

def get_overview(db): return {"grades":A.course_grades(db),"priorities":A.priorities(db)}
def get_missing_assignments(db): return A.missing(db)
def get_upcoming(db, days=7): return A.upcoming(db, days)
def get_trends(db, days=30): return A.trend(db, days)
def get_mistake_patterns(db): return A.mistake_patterns(db)

# Whitelist: a model can only call names listed here. Anything else is rejected.
REGISTRY = {"get_overview":get_overview,"get_missing_assignments":get_missing_assignments,"get_upcoming":get_upcoming,
            "get_trends":get_trends,"get_mistake_patterns":get_mistake_patterns}

# Descriptions shown to the model (JSON-schema style used by Gemini function calling).
DECLARATIONS = [
 {"name":"get_overview","description":"Current course percentages and a ranked list of courses needing attention.","parameters":{"type":"object","properties":{}}},
 {"name":"get_missing_assignments","description":"Assignments currently marked missing.","parameters":{"type":"object","properties":{}}},
 {"name":"get_upcoming","description":"Work due soon.","parameters":{"type":"object","properties":{"days":{"type":"integer"}}}},
 {"name":"get_trends","description":"Course average change, recent period vs the one before.","parameters":{"type":"object","properties":{"days":{"type":"integer"}}}},
 {"name":"get_mistake_patterns","description":"Recurring mistake tags (user-logged or AI-inferred) with counts.","parameters":{"type":"object","properties":{}}}]

# Which arguments each tool accepts; anything else the model sends is silently dropped.
ALLOWED_ARGS = {"get_upcoming":{"days"},"get_trends":{"days"}}

def dispatch(db, name, args=None):
    """Run a tool the model asked for, after validating the name and filtering the arguments."""
    if name not in REGISTRY: raise ValueError(f"Unknown tool {name}")
    args = {k:v for k,v in (args or {}).items() if k in ALLOWED_ARGS.get(name,set())}
    return REGISTRY[name](db, **args)

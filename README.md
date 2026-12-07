# Mustang Compass
*Know where you stand. Choose where you go.*

A student-owned, read-only academic tracker: import your own grades, see trends, missing work and priorities, keep everything on your own computer.

> **Independent student project. Not affiliated with, endorsed by, or operated by any school or vendor.** No school logos or trademarks are used.

**Status (honest):** tested on made-up sample data only (13 automated tests). Not connected to any school system, Blackboard, or Gemini. The Gemini module is untested.

## Quick start
    python tests/test_all.py
    python cli.py import sample_export.csv --dry-run
    python cli.py import sample_export.csv
    python cli.py report
    python cli.py tag A1 "sign errors"
    python cli.py export my_data.json
    python cli.py delete --yes

## Principles
Read-only | Local storage | Minimal data to AI | School records separate from AI notes | Export and delete anytime.
See SECURITY.md and IT_BRIEF.md. Gemini (`ask`) is off unless you run it with an API key, and should only be used after school and parent approval.

## Known limits
Encryption needs `sqlcipher3` (or BitLocker). Grades are point-based estimates, not official. CSV columns must match your export (`--map`). Mistake tagging is manual.

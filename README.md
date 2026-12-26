# Mustang Compass

**A local academic tracker for reviewing grade trends and missing work.** Import a CSV, review the resulting standings and keep study notes alongside your own records.

[Try the sample](#quick-start) · [Command reference](#common-cli-commands) · [Limitations](#status--limitations)

> Independent student project. It is not affiliated with, endorsed by or operated by a school or third-party vendor.

## A first session

1. Preview the included sample CSV with the dry-run command.
2. Import it locally when you are ready.
3. Run the report to inspect standings, trends and missing assignments.

The summaries are local point-based estimates. Check official records for authoritative grades.

## Quick Start

```bash
git clone https://github.com/akahn30/school.git
cd school
python tests/test_all.py
python cli.py import sample_export.csv --dry-run
python cli.py import sample_export.csv
python cli.py report
```

## Common CLI Commands

| Command | What It Does |
| --- | --- |
| `python cli.py import sample_export.csv --dry-run` | Preview CSV import without writing changes |
| `python cli.py import sample_export.csv` | Import grade export data locally |
| `python cli.py report` | View current standings, trends, and missing assignments |
| `python cli.py tag A1 "sign errors"` | Add a study tag to track recurring mistakes |
| `python cli.py export my_data.json` | Export local academic data to JSON |
| `python cli.py delete --yes` | Remove local tracked data |

## Status & Limitations

- Automated test suite (`python tests/test_all.py`) currently covers sample fixtures; the optional Gemini module is untested.
- Point-based grade summaries are local estimates, not official school transcripts.
- CSV exports may require `--map` depending on column headers, and full database encryption requires `sqlcipher3` or OS-level disk encryption.

See [SECURITY.md](SECURITY.md) and [IT_BRIEF.md](IT_BRIEF.md) for privacy and security details.

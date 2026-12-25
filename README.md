# Mustang Compass

<p align="center">
  <img src="docs/branding/hero-dark.svg#gh-dark-mode-only" alt="Mustang Compass — A local view of academic progress." width="100%">
  <img src="docs/branding/hero-light.svg#gh-light-mode-only" alt="Mustang Compass — A local view of academic progress." width="100%">
</p>

**Know where you stand. Choose where you go.**

A student-owned, local-first academic tracker in `akahn30/school` for importing grades, checking trends and missing work, and keeping data on your own machine.

> **Independent Student Project:** Not affiliated with, endorsed by, or operated by any school or third-party vendor. No school logos or trademarks are used.

---

[Quick start](#quick-start) · [Commands](#common-cli-commands) · [Limitations](#status--limitations) · [Artwork](docs/branding/README.md)

## Key Principles

- **Local & Read-Only:** Keeps academic records on your computer without writing back to school portals.
- **Separate Notes:** Keeps school grade data separate from study notes and mistake tags.
- **Portable & Deletable:** Supports JSON export and local deletion (`delete --yes`) anytime.
- **Optional AI:** Gemini (`ask`) stays disabled unless explicitly configured with an API key under appropriate school and parent approval.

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


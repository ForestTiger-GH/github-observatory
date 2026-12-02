# github-observatory

A compact evidence collector for the quantitative evolution of software, documents, research, knowledge, and data in an automatically discovered GitHub repository portfolio.

## Routes

- [Repository profiles](profiles/) guides exploration of the observed portfolio.
- `observations/daily/YYYY/YYYY-MM-DD.csv` holds one self-contained portfolio record per observed closed UTC day.
- [SCHEMA.md](SCHEMA.md) defines record keys, quantities, coverage, and valid aggregation.

## Operation

The public Observatory workflow schedules collection at `02:00 UTC`. At startup, the collector selects the latest closed UTC day. Actual source acquisition times are recorded with observations. Manual daily dispatch follows the same selection rule.

Run `python scripts/collect.py --help` for local collection with `OBSERVATORY_TOKEN` and `OBSERVATORY_OWNER`. Run `python scripts/backfill.py --start YYYY-MM-DD --end YYYY-MM-DD` for bounded reconstruction over up to 366 inclusive closed UTC dates. `--max-days` limits material replay dates per repository. Backfill preserves original after-close observations. Use a disposable checkout or separate data root for local verification. Hosted acquisition uses the source token, while the publisher uses the Observatory repository’s scoped workflow token.

Collection exit codes are `0` complete, `1` degraded, `3` source unavailable, and `2` fatal. The publisher admits validated candidates for the first three outcomes. The workflow publishes an admitted degraded or source-unavailable result before reporting failure. `python scripts/publish.py --validate-all` validates the complete daily archive locally.

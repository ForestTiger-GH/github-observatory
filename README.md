# github-observatory

A compact evidence collector for the quantitative evolution of software, documents, research, knowledge, and data in an automatically discovered GitHub repository portfolio.

## Read the evidence

- [Repository profiles](profiles/) guides exploration of the observed portfolio.
- `observations/daily/YYYY/YYYY-MM-DD.csv` holds one metric partition per observed closed UTC day.
- `metadata/repositories.csv` holds the latest admitted descriptive states.
- [SCHEMA.md](SCHEMA.md) defines metric scope, coverage, time and valid aggregation.

## Operate collection

The public Observatory workflow schedules collection at 02:00 UTC. At startup, scheduled and manually dispatched collection both select the latest closed UTC day. Manual backfill accepts inclusive closed UTC bounds and repairs supported historical Git and Traffic evidence.

Run `python scripts/collect.py --help` or `python scripts/backfill.py --help` for local collection with `OBSERVATORY_TOKEN` and `OBSERVATORY_OWNER`. Use a disposable checkout or separate data root for local verification. Hosted collection uses the source credential. The publication step uses a separate token scoped to the Observatory repository.

Collection returns 0 for complete, 1 for degraded, 3 for source unavailable, and 2 for fatal. The publisher admits validated candidates for the first three outcomes. It publishes admitted degraded evidence before the workflow reports failure. Keep the candidate checkout and its protected attempt state together when retrying publication.

Run `python scripts/publish.py --validate-all` to validate the full local corpus. Run `python -m unittest discover -s tests` for local verification.

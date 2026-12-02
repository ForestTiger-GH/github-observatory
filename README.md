# github-observatory

A compact evidence collector for the quantitative evolution of software, documents, research, knowledge and data in an automatically discovered GitHub repository portfolio.

## Routes

- `profiles/` — entry point for inspecting the observed repository landscape.
- `observations/repositories.csv` — stable repository identities and last-known discovery metadata.
- `observations/daily/` — one portfolio-wide CSV per closed UTC day, partitioned by year.
- `observations/_collection/` — monthly collection-attempt and source coverage evidence.
- [SCHEMA.md](SCHEMA.md) — field semantics, valid aggregation, provenance and recovery limits.
- `scripts/` — collection, reconstruction, migration and safe publication.

## Operation

Run `python scripts/collect.py` with `OBSERVATORY_TOKEN` and the desired `OBSERVATORY_OWNER`. Normal collection targets the latest closed UTC day; the scheduled public workflow runs at 02:00 UTC. Source state and canonical history are pinned internally, while branch names and source content remain outside the observation product.

Historical reconstruction is manual. Use `python scripts/backfill.py --help` for bounded date and acquisition options. Migration uses `python scripts/migrate.py --source <legacy-root> --output observations`; conversion preserves supportable old facts and leaves unmeasured historical fields empty.

The collector retains classified quantities and coverage. Charts, rankings, productivity judgments and other derived conclusions belong to consumers of the daily evidence.

# github-observatory

A compact evidence collector for the quantitative evolution of software, documents, research, knowledge, and data in an automatically discovered GitHub repository portfolio.

## Read the evidence

- [Repository profiles](profiles/) guides exploration of the observed portfolio.
- `metadata/repositories.csv` maps current repository names to stable IDs and holds the latest admitted descriptions.
- `observations/YYYY/YYYY-MM-DD.csv` records the evidence admitted for one closed UTC day, including references to snapshot blocks.
- `observations/repositories/<repository_id>/YYYY-MM-DD.csv` shows the dated history of stored tree and Linguist blocks for one repository.
- [SCHEMA.md](SCHEMA.md) defines metric scope, coverage, time and valid aggregation.

## Operate collection

The public Observatory workflow schedules collection at 02:17 UTC. At startup, scheduled and manually dispatched collection both select the latest closed UTC day. Manual backfill accepts inclusive closed UTC bounds and repairs supported historical Git and Traffic evidence.

Run `python scripts/collect.py --help` or `python scripts/backfill.py --help` for local collection with `OBSERVATORY_TOKEN` and `OBSERVATORY_OWNER`. Use a disposable checkout or separate data root for local verification. Hosted collection uses the source credential. The publication step uses a separate token scoped to the Observatory repository.

Collection returns 0 for complete, 1 for degraded required coverage, 2 for fatal, 3 for source unavailable and 4 for complete with recorded limits. Valid candidates from outcomes 0, 1, 3 and 4 can publish. The workflow reports publication and collection quality independently. Keep the candidate checkout and protected attempt state together when retrying publication.

The optional protected checkpoint takes a private HTTPS object endpoint and its dedicated bearer credential in `OBSERVATORY_CHECKPOINT_URL` and `OBSERVATORY_CHECKPOINT_TOKEN`. Use a separate `OBSERVATORY_MEMBERSHIP_KEY` for fingerprints. Use one private object encrypted at rest with a credential scoped to that object. The endpoint must support conditional writes with an ETag. A cold run remains available when the protected object is unconfigured.

Run `python scripts/publish.py --validate-all` to validate the full local corpus. Run `python -m unittest discover -s tests` for local verification.

Save the snapshot correction request outside the checkout. Preview it with `python scripts/correct_state.py /path/to/correction.json` from a clean checkout of the exact declared base. Add `--apply` to create one local correction commit. [SCHEMA.md](SCHEMA.md#reading-and-publication) defines the request.

# github-observatory

A compact evidence collector for the quantitative evolution of software, documents, research, knowledge, and data in an automatically discovered GitHub repository portfolio.

## Read the evidence

- [Repository profiles](profiles/) guides exploration of the observed portfolio.
- `metadata/repositories.csv` maps current repository names to stable IDs and holds the latest admitted descriptions. Dated descriptive changes live under `metadata/history/`.
- `observations/YYYY/YYYY-MM-DD.csv` records Git activity, Traffic, discovery and state confirmations for one closed UTC day.
- `observations/repositories/<repository_id>/YYYY/YYYY-MM-DD.csv` records dated tree, reachable commit and GitHub state by family and source.
- [SCHEMA.md](SCHEMA.md) defines metric scope, coverage, time and valid aggregation.

## Operate collection

The public Observatory workflow schedules collection at 02:17 UTC. At startup, scheduled and manually dispatched collection both select the latest closed UTC day. Daily Traffic admits the first complete result for that day. Earlier buckets and gaps are preserved.

Run `python scripts/collect.py --help` for local collection with `OBSERVATORY_TOKEN` and `OBSERVATORY_OWNER`. Use a disposable checkout or separate data root for local verification. Hosted collection uses the source credential. The publication step uses a separate token scoped to the Observatory repository.

Collection returns 0 for complete, 1 for degraded required coverage, 2 for fatal, 3 for source unavailable and 4 for complete with recorded limits. Valid candidates from outcomes 0, 1, 3 and 4 can publish. The workflow reports publication and collection quality independently. Keep the candidate checkout and protected attempt state together when retrying publication.

The optional protected checkpoint takes a private HTTPS object endpoint and its dedicated bearer credential in `OBSERVATORY_CHECKPOINT_URL` and `OBSERVATORY_CHECKPOINT_TOKEN`. Use a separate `OBSERVATORY_MEMBERSHIP_KEY` for fingerprints. Use one private object encrypted at rest with a credential scoped to that object. The endpoint must support conditional writes with an ETag. A cold run remains available when the protected object is unconfigured.

Run `python scripts/publish.py --validate-all` to validate the full local corpus. Run `python -m unittest discover -s tests` for local verification.

## Reconstruct historical evidence

Run the local commands with inclusive closed UTC dates and a fresh output directory. Review the validated candidate before incorporating it into the canonical archive. Use `--data-root` to continue from a prior candidate's `observations` directory.

```bash
python scripts/reconstruct.py --all --start 2021-01-01 --end 2026-12-05 --output /path/to/git-candidate
python scripts/metadata_archive.py --start 2021-01-01 --end 2026-12-05 --data-root /path/to/git-candidate/observations --output /path/to/combined-candidate
```

Git reconstruction uses `OBSERVATORY_TOKEN` and supports repeated `--repository` and `--family` selectors. Keep `OBSERVATORY_MEMBERSHIP_KEY` stable across reruns so their tree proofs are comparable across source token rotations. Status 1 delivers a candidate with documented coverage limits. Status 2 indicates a failed run. Archive recovery reads the full Observatory Git checkout and accepts repeated `--repository-id` selectors. Both commands preserve the existing Traffic observations and write local candidates for review.

# Operation and historical reconstruction

The operating interfaces collect, reconstruct, recover, validate and publish evidence. Statistical interpretation belongs to [SCHEMA.md](../SCHEMA.md); read-only analysis is described in the [query guide](../profiles/README.md).

Run the commands from the repository root with Python and Git available. The hosted collector uses Python 3.13; the implementation uses the Python standard library and native Git for applicable measurements. Use a disposable checkout or a separate candidate archive for local collection and reconstruction. Keep any credentials, protected checkpoints and temporary source objects outside the published archive.

## Regular collection

[collect.py](collect.py) observes the latest fully closed UTC reporting day at actual startup. The [public workflow](../.github/workflows/collect.yml) is scheduled at 02:17 UTC and also supports manual dispatch on `main`.

Provide `OBSERVATORY_TOKEN` through the environment and, if needed, `OBSERVATORY_OWNER` (defaults to the configured portfolio owner). The authenticated source account must match the configured owner and have access to the relevant repositories and source statistics.

```bash
python scripts/collect.py --help
python scripts/collect.py
```

The second command writes admitted local evidence. It does not publish on its own. Use `--data-root` for an existing separate observations archive with its sibling `metadata/`. The workflow and CLI define the budgets for requests, execution time, material replay and native Git. Text measurement is enabled by default; LFS pointer inspection is optional.

Collection discovers repositories, admits the target day's provider and Traffic observations, verifies the reachable Git graph and measures applicable stock and file changes. It reconciles earlier activity and records verified idle spans as compact ranges.

The daily views request also fills explicit `bucket_omitted` gaps when GitHub returns the exact date within the last 14 closed UTC days. The startup cutoff stays fixed. Confirmed values, including zeros, are final. Other historical Traffic requires preserved source observations. Rolling popular lists are collected independently, with private navigation excluded.

When historical state coverage is missing, `stock_recovery_plan` reports the repository ID and a bounded closed date range. Apply the range with `reconstruct.py --repository <id> --family stock --start ... --end ...` and verify the resulting candidate before publishing it.

### README dashboard

The final step of daily collection renders the dashboard from published observations and commits the generated README section and PNGs together. Each chart in the README links directly to its PNG on `main`. A local preview reads the checkout and writes a separate tree:

```bash
python -m pip install -r scripts/readme-requirements.txt
python scripts/render_readme.py --output /tmp/observatory-readme
```

Omit `--output` to refresh the dashboard in the checkout. The renderer requires no source access credentials.

## Historical reconstruction

Open **Actions → Reconstruct Historical Observations → Run workflow**, select
`main`, and start the run. The [historical workflow](../.github/workflows/reconstruct.yml)
uses the source credential already configured for collection. It discovers
accessible repositories and processes intervals of up to 30 closed UTC days.
Each interval passes independent Git verification before its evidence is
published to `main`. The two workflows share a write queue. A resource-limited
interval can be split down to a single day. A remaining gap is reported as
pending. An intrinsic encoding limit can be admitted with explicit coverage.

Dispatch the workflow again to continue from published coverage after an
interruption or a run budget is reached. The run log reports structured JSON events (stage start/end, measured progress,
warnings and errors) and an aggregate Actions step summary, including on handled
failure. Error records contain the stage, bounded reason code, action, elapsed
time where available, and applicable dates, family, repository ordinal and
already published repository ID or archive partition. The innermost Observatory
Python module and line identify otherwise unclassified failures. Warnings count
attempts or affected scopes, not necessarily distinct gaps. Published interval
counts advance when the remote admits the package, even if local synchronization
subsequently fails. Source Git objects, raw exceptions, private paths, source
pins and detailed verification stay in the runner's protected temporary workspace. Git reconstruction covers history, flow, and stock.
Provider and Traffic observations can be recovered from preserved records as
described under [Archive recovery](#archive-recovery).

Scheduled reconstruction is opt-in. Setting the repository Actions variable
`OBSERVATORY_ENABLE_SCHEDULED_BACKFILL` to `true` enables runs at 08:17, 14:17,
and 20:17 UTC.

### Local engineering

[reconstruct.py](reconstruct.py) measures reachable Git history and dated Git-derived state in a protected workspace outside the checkout. Plan the full portfolio, then start the same scope without `--plan`.

```bash
python scripts/reconstruct.py --all --full-history --plan
python scripts/reconstruct.py --all --full-history --max-workers 2 --max-disk-gib 50
python scripts/reconstruct.py --status
```

- Use `--all` for the repositories accessible to the owner credential, or repeat `--repository` with exact names, qualified names or stable IDs. `--public-only` explicitly limits discovery and Git access to public sources.
- Use `--start` and `--end` for an inclusive closed UTC interval. `--workspace` selects the local directory used for Git objects, progress, candidates and reports. `--output` selects an explicit candidate directory.
- Repeat `--family` to select `history`, `flow` or `stock`; the default includes all three. Flow reconstruction also reconciles its census.
- For owner-scoped discovery provide `OBSERVATORY_TOKEN`. Set `OBSERVATORY_MEMBERSHIP_KEY` to preserve population identities across token rotation. In its absence the source token derives the membership key, so a token change requires existing identities to be reconciled. Rerun the same scope to resume against its pinned sources. `--remeasure` starts a new measurement of the selected scope. Budget options are available through `--help`.

Events are attributed by UTC committer date within the verified reachable graph. Reconstructed state follows the selected first-parent history. Existing observed state, provider statistics and Traffic retain independent provenance.

The command seeds a separate archive from admitted evidence. Inspect reported coverage and retry budget-limited scopes before publication. Source objects, pins and measurement progress stay in the local workspace. Use an account-restricted directory, especially on Windows.

Run the independent verification against the same workspace before admitting a Git reconstruction.

```bash
python scripts/verify.py --all --full-history --level full
python scripts/publish.py --reconstruction <candidate-directory>
```

The candidate path is printed by reconstruction and `--status`. Pass the same `--workspace` to verification if it was set explicitly. Use `--level standard` for a sampled check, or `--level full` for the receipt required by the publisher. `--report` writes the measured coverage and any mismatches to a local JSON file.

## Archive recovery

[metadata_archive.py](metadata_archive.py) recovers available historical provider and descriptive evidence from the preserved Observatory Git archive. The local checkout must contain the archive commit identified by the script; a shallow checkout may not suffice. This operation does not require the source-repository credential.

```bash
python scripts/metadata_archive.py --start 2026-09-01 --end 2026-11-30 --output ../observatory-archive-candidate
```

Repeat `--repository-id` to limit recovery. Provider and audience evidence retains its original source clock and scope. Existing admitted Traffic takes precedence over archived duplicates. To admit recovered observations against current `main`, use the same date range with `python scripts/publish.py --archive`.

Both historical commands produce local candidates. Historical publication incorporates evidence against current `main` and rejects incompatible changes to the same evidence.

## Validation and publication

```bash
python scripts/publish.py --check-contract
python scripts/publish.py --validate-all
python -m unittest discover -s tests
```

The first command checks the active contract against the latest calendar partition. The second validates the entire archive and metadata. Use `--data-root <candidate>/observations` to validate a candidate with its sibling metadata. Run development tests locally.

Collection outcomes:

| Exit | Meaning |
| --- | --- |
| 0 | Complete |
| 1 | Degraded required coverage |
| 2 | Fatal failure |
| 3 | Source unavailable |
| 4 | Complete with recorded limits |

The [publisher](publish.py) admits validated normal-collection candidates from exits 0, 1, 3 and 4, checks the protected publication manifest and remote base, and advances the branch in a single fast-forward. Hosted publication uses a separate write credential scoped to Observatory, not the source token. Collection quality and publication success are reported independently. Keep the candidate checkout and its protected attempt state together when retrying publication.

## Protected runtime state

The optional checkpoint supports reuse of verified Git populations and incomplete measurement progress between runs. Its absence permits cold collection. It is not a second statistics archive.

Use distinct protected directories for pending publication state and accepted checkpoints, outside the checkout. The hosted workflow prepares them automatically. The local CLI exposes `--state-root` and `--checkpoint-root`; checkpoint reuse requires publication state.

For persistent hosted checkpoints, configure `OBSERVATORY_CHECKPOINT_URL` and `OBSERVATORY_CHECKPOINT_TOKEN` for a dedicated private HTTPS object encrypted at rest, with conditional ETag writes. Use the separate stable `OBSERVATORY_MEMBERSHIP_KEY` for keyed identities. The checkpoint is restored before collection and advances only after confirmed publication. The workflow reports the restore, admission and save outcomes; operational reasons and diagnostics remain outside canonical repository-state files.

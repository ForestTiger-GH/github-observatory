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

Collection discovers repositories, admits the target day's provider and Traffic observations, verifies the reachable Git graph and measures applicable stock and file changes. Git evidence may reconcile earlier dates. The first valid target-day Traffic bucket is retained; older buckets in the returned window are ignored, including missed dates. Rolling popular lists are collected independently, with private navigation excluded.

## Historical reconstruction

[reconstruct.py](reconstruct.py) reconstructs the accessible Git history and dated Git-derived state. Select an explicit inclusive closed UTC date range and a fresh output directory.

```bash
python scripts/reconstruct.py --repository Tabularium --start 2026-09-01 --end 2026-11-30 --output ../observatory-git-candidate
```

- Use `--all` for every accessible repository owned by the account, not just public repositories, or repeat `--repository` with exact names, qualified names or stable IDs.
- Repeat `--family` to select `history`, `flow` or `stock`; the default includes all three. Flow reconstruction also reconciles its census.
- The script requires the source credential. Keep `OBSERVATORY_MEMBERSHIP_KEY` stable across reruns so keyed tree identities remain comparable independently of source-token rotation. Budget options are available through `--help`.

Events are attributed by UTC committer date within the verified reachable graph. Reconstructed state follows the selected first-parent history. It cannot establish the actual historical default head or recover Git objects no longer accessible. Existing observed state, provider statistics and Traffic retain independent provenance.

The command seeds a separate archive from existing evidence and validates the result before installing it at the output path. Exit 0 indicates completion under the measured contract; exit 1 can deliver a validated candidate with limits; exit 2 indicates a failed run. Inspect coverage rather than assuming every requested quantity was recovered.

## Archive recovery

[metadata_archive.py](metadata_archive.py) recovers available historical provider and descriptive evidence from the preserved Observatory Git archive. The local checkout must contain the archive commit identified by the script; a shallow checkout may not suffice. This operation does not require the source-repository credential.

```bash
python scripts/metadata_archive.py --start 2026-09-01 --end 2026-11-30 --data-root ../observatory-git-candidate/observations --output ../observatory-combined-candidate
```

The example continues from a reconstruction candidate; omit `--data-root` to use the current archive. Repeat `--repository-id` to limit the recovery. Available descriptions, provider states, last-push instants and Linguist observations can be recovered; the command preserves existing Traffic rather than deriving new historical audience figures.

Both historical commands produce local candidates, not automatic publications. Review the changed evidence, preserve independent families and reconcile with the current `main` before incorporating the candidate. A candidate is not a replacement for changes admitted after its base archive was copied.

## Validation and publication

```bash
python scripts/publish.py --check-contract
python scripts/publish.py --validate-all
python -m unittest discover -s tests
```

The first command checks the active contract against the latest calendar partition. The second validates the entire archive and metadata; use `--data-root <candidate>/observations` to validate a candidate with its sibling metadata. Run tests locally, not through hosted Actions.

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

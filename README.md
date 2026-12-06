# GitHub Observatory

GitHub Observatory collects, preserves, reconstructs and exposes quantitative evidence about the evolution of a GitHub repository portfolio: software development, documentation, research, knowledge production, data collections and audience activity.

Repository discovery is automatic and covers repositories owned by the configured account and accessible to the source credential. Stable GitHub repository IDs connect observations across renames. Observatory is an evidence archive with coverage-aware statistical reads; charts, rankings and other analytical products are derived from that evidence rather than stored by the collector.

<!-- readme-dashboard:start -->

## Portfolio activity and material stock

**Reporting day: 5 December 2026 UTC** · **36 repositories** in the reporting portfolio. Historical charts follow the repositories discovered on the reporting day.

### Monthly

**1 Jan–5 Dec 2026 UTC · latest month to date.** Commits cover each calendar month. Files and volume show the closing Git tree.

| Commits | Tracked files | Tracked file volume |
| :---: | :---: | :---: |
| <a href="assets/readme/monthly-commits.svg"><img src="assets/readme/monthly-commits.svg" width="224" alt="Monthly commits by sector"></a> | <a href="assets/readme/monthly-files.svg"><img src="assets/readme/monthly-files.svg" width="224" alt="Monthly tracked files by sector"></a> | <a href="assets/readme/monthly-volume.svg"><img src="assets/readme/monthly-volume.svg" width="224" alt="Monthly tracked file volume by sector"></a> |
| **≥ 857** · 352/360 scopes complete | **≥ 8,971** · 18/36 scopes complete | **≥ 1,038.0 MiB** · 18/36 scopes complete |

### Weekly

**1 Jan–5 Dec 2026 UTC · latest week to date.** Weeks run Monday to Sunday. The first and last weeks follow the displayed date bounds.

| Commits | Tracked files | Tracked file volume |
| :---: | :---: | :---: |
| <a href="assets/readme/weekly-commits.svg"><img src="assets/readme/weekly-commits.svg" width="224" alt="Weekly commits by sector"></a> | <a href="assets/readme/weekly-files.svg"><img src="assets/readme/weekly-files.svg" width="224" alt="Weekly tracked files by sector"></a> | <a href="assets/readme/weekly-volume.svg"><img src="assets/readme/weekly-volume.svg" width="224" alt="Weekly tracked file volume by sector"></a> |
| **≥ 902** · 422/432 scopes complete | **≥ 8,971** · 18/36 scopes complete | **≥ 1,038.0 MiB** · 18/36 scopes complete |

### Daily

**6 Jun–5 Dec 2026 UTC.** Six calendar months of UTC days, with the same sector breakdown as the rows above.

| Commits | Tracked files | Tracked file volume |
| :---: | :---: | :---: |
| <a href="assets/readme/daily-commits.svg"><img src="assets/readme/daily-commits.svg" width="224" alt="Daily commits by sector"></a> | <a href="assets/readme/daily-files.svg"><img src="assets/readme/daily-files.svg" width="224" alt="Daily tracked files by sector"></a> | <a href="assets/readme/daily-volume.svg"><img src="assets/readme/daily-volume.svg" width="224" alt="Daily tracked file volume by sector"></a> |
| **61** | **≥ 8,971** · 18/36 scopes complete | **≥ 1,038.0 MiB** · 18/36 scopes complete |

The figures below each row describe its last period. Commit coverage counts repository-day and commit-class scopes. Stock coverage counts applicable repositories at the period close. The file and volume charts use reconstructed Git trees. Volume counts stored blob bytes per tracked path. Open markers indicate known subtotals. Gaps indicate missing evidence.

## Tabularium audience

**6 Jun–5 Dec 2026 UTC.** Daily unique viewers from admitted GitHub Traffic observations. **89 days observed** in the window. Latest day: **2**.

<a href="assets/readme/tabularium-viewers.svg"><img src="assets/readme/tabularium-viewers.svg" width="100%" alt="Tabularium daily unique viewers from archived GitHub Traffic"></a>

## Material work by role

**1 Jan–5 Dec 2026 UTC · latest month to date.** Monthly file operations in ordinary commits, grouped by material purpose. Documentation and research, implementation, and data are shown separately.

<a href="assets/readme/material-roles.svg"><img src="assets/readme/material-roles.svg" width="100%" alt="Monthly ordinary-commit file operations by material role"></a>

## Implementation languages

**5 December 2026 UTC.** Tracked implementation files by classified language in the observed stock on that date. Implementation files: **3,924**.

<a href="assets/readme/implementation-languages.svg"><img src="assets/readme/implementation-languages.svg" width="100%" alt="Implementation file count by classified language"></a>

<!-- readme-dashboard:end -->

## Observed metrics

| Subject | Evidence |
| --- | --- |
| Repository state | Reachable commits, tracked files, directories, exact blob sizes, text lines and Unicode characters, and supported LFS measurements. |
| Material composition | Joint file type, functional role and content/object kind; language and format groups derived at read time. |
| Development activity | Dated commits, file operations, changed paths, inserted and removed lines, characters and text bytes, and before/after blob sizes. Ordinary and merge-first-parent changes remain separate. |
| GitHub state | Provider repository size, stars, forks, subscribers, last reported push and the independent GitHub Linguist byte distribution. |
| Audience | Daily views, clones and their unique counts; admitted public popular-page and referrer lists. |
| Descriptive metadata | Repository names, descriptions, creation time, visibility, archive and fork flags, including available descriptive history. |

The [metric catalog](scripts/metrics.py) defines individual measures. [SCHEMA.md](SCHEMA.md) defines their units, populations, time, coverage and valid reductions.

## Evidence organization

State is organized by repository; events are organized by reporting date.

| Location | Responsibility |
| --- | --- |
| [observations/](observations/) — `YYYY/YYYY-MM-DD.csv` | Calendar evidence: Git activity, Traffic, discovery, state confirmations and historical coverage ranges. |
| [observations/repositories/](observations/repositories/) — `<repository_id>/YYYY/YYYY-MM-DD.csv` | Dated changes in absolute repository-state vectors, independently by source and family. |
| [metadata/](metadata/) | Latest descriptions and dated descriptive changes. |
| [classification/](classification/README.md) | Measurement rules and read-time classifications, independent of discovery. |

Unchanged state vectors are reused. Confirmed zero quantities and empty periods can be encoded compactly. Missing or partial evidence is distinct from a measured zero. Observed states and Git-reconstructed states retain separate provenance.

## Read the evidence

Start with [Repository statistics and profiles](profiles/README.md) for identity lookup, state and event queries, material breakdowns, audience statistics and examples of the Python read interface. Use the observation contract to interpret coverage and distinguish exact results, known subtotals and last-known states.

## Acquisition and reconstruction

| Process | Responsibility |
| --- | --- |
| Regular collection | Observe the latest closed UTC reporting day and reconcile recoverable Git gaps within operational budgets. |
| Git reconstruction | Resume recovery of dated activity and reconstructed stock from a pinned, reachable Git graph. |
| Archive recovery | Recover historical source evidence from preserved Observatory observations. |
| Verification and publication | Compare rebuilt facts with the pinned Git objects and admit the checked candidate against current `main`. |

The scheduled [public collection workflow](.github/workflows/collect.yml) runs at 02:17 UTC; scheduled and manual dispatches choose the latest fully closed UTC day at startup. Daily Traffic admits the first valid result for that day; earlier buckets and missed days are preserved rather than replayed. Rolling top lists describe the current acquisition window.

Run the [public historical workflow](.github/workflows/reconstruct.yml) on `main` to fill closed-day Git coverage. It verifies and publishes bounded intervals and resumes from admitted evidence. Local reconstruction and archive recovery also support protected candidates. Historical Traffic and official Linguist snapshots require preserved source observations, and the historical GitHub default head requires direct evidence.

## Operation and validation

See the [operating guide](scripts/README.md) for credentials, local collection, reconstruction, archive recovery, protected checkpoints and publication. Run these checks from the repository root:

```bash
python scripts/publish.py --validate-all
python -m unittest discover -s tests
```

The archive records admitted evidence and coverage, not raw source contents, individual visitor identities or derived rankings. Private navigation details are excluded.

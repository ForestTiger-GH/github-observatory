# GitHub Observatory

GitHub Observatory collects, preserves, reconstructs and exposes quantitative evidence about the evolution of a GitHub repository portfolio: software development, documentation, research, knowledge production, data collections and audience activity.

Repository discovery is automatic and covers repositories owned by the configured account and accessible to the source credential. Stable GitHub repository IDs connect observations across renames. Observatory is an evidence archive with coverage-aware statistical reads; charts, rankings and other analytical products are derived from that evidence rather than stored by the collector.

<!-- readme-dashboard:start -->

## Portfolio activity and material stock

**Reporting day: 15 December 2026 UTC** · **37 repositories** in the reporting portfolio.

### Portfolio totals

Each chart tracks the six largest eligible repositories by that metric at the latest complete checkpoint. Each keeps a fixed shade of its sector color. The “Other repositories” layer combines repositories matching [configured prefixes](classification/repository_groups.json) with the rest of the portfolio.

Commits accumulate from 1 January 2026. File counts and volume use month-end trees and the latest reporting day. Diamonds mark complete observed snapshots used when Git reconstruction is incomplete. Volume sums Git blob sizes per tracked path.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/portfolio-total-commits.png"><img src="assets/readme/portfolio-total-commits.png" width="100%" alt="Cumulative commits"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/portfolio-total-files.png"><img src="assets/readme/portfolio-total-files.png" width="100%" alt="Tracked files"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/portfolio-total-volume.png"><img src="assets/readme/portfolio-total-volume.png" width="100%" alt="Tracked file volume"></a>

### Monthly

Calendar months from January 2026. The current month can be partial. File activity uses ordinary commits. Path-days sum the number of distinct paths for each repository and day. Volume sums full Git blob sizes before and after each operation.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/monthly-commits.png"><img src="assets/readme/monthly-commits.png" width="100%" alt="Monthly commits by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/monthly-files.png"><img src="assets/readme/monthly-files.png" width="100%" alt="Monthly changed path-days by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/monthly-volume.png"><img src="assets/readme/monthly-volume.png" width="100%" alt="Monthly changed file endpoint volume by sector"></a>

### Weekly

Monday-to-Sunday weeks from the start of the reporting year. The first and last weeks can be partial. File activity uses the same path-day and blob-volume measures as Monthly.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/weekly-commits.png"><img src="assets/readme/weekly-commits.png" width="100%" alt="Weekly commits by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/weekly-files.png"><img src="assets/readme/weekly-files.png" width="100%" alt="Weekly changed path-days by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/weekly-volume.png"><img src="assets/readme/weekly-volume.png" width="100%" alt="Weekly changed file endpoint volume by sector"></a>

### Daily

Daily measurements for the last six calendar months. File charts cover ordinary commits. Paths are distinct within each repository and day. Volume sums full Git blob sizes before and after each operation.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/daily-commits.png"><img src="assets/readme/daily-commits.png" width="100%" alt="Daily commits by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/daily-files.png"><img src="assets/readme/daily-files.png" width="100%" alt="Daily changed paths by sector"></a>

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/daily-volume.png"><img src="assets/readme/daily-volume.png" width="100%" alt="Daily changed file endpoint volume by sector"></a>

## Repository file volume

Weekly changed file volume in ordinary commits, using the same before-and-after blob sizes as the Weekly charts. The [Area](classification/repository_groups.json) legend explains the symbols beside repository names. A repository can belong to several areas. Each row uses a logarithmic scale relative to its own maximum weekly volume. The right-hand column shows current observed file volume in MiB, rounded to one decimal place.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/repository-volume.png"><img src="assets/readme/repository-volume.png" width="100%" alt="Weekly changed file volume by repository"></a>

## Tabularium audience

Daily unique viewers from GitHub Traffic over the last six calendar months. **99 days observed**. The latest measurement was **1 unique viewer on 15 December 2026**.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/tabularium-viewers.png"><img src="assets/readme/tabularium-viewers.png" width="100%" alt="Tabularium · Daily unique viewers"></a>

## Material work by role

Monthly file operations in ordinary commits, grouped by material purpose.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/material-roles.png"><img src="assets/readme/material-roles.png" width="100%" alt="Monthly file operations by material role"></a>

## Implementation languages

Tracked implementation files by classified language in the observed stock.

<a href="https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main/assets/readme/implementation-languages.png"><img src="assets/readme/implementation-languages.png" width="100%" alt="Implementation files by language"></a>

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

The [public collection workflow](.github/workflows/collect.yml) is scheduled for 02:17 UTC. Scheduled and manual runs use the latest fully closed UTC day at startup. Daily Traffic retains the first confirmed result. A later GitHub response can fill explicit gaps in daily views for the last 14 closed UTC days. Rolling top lists describe the current acquisition window.

Run the [public historical workflow](.github/workflows/reconstruct.yml) on `main` to fill closed-day Git coverage. It verifies and publishes bounded intervals and resumes from admitted evidence. Local reconstruction and archive recovery also support protected candidates. Historical Traffic and official Linguist snapshots require preserved source observations, and the historical GitHub default head requires direct evidence.

## Operation and validation

See the [operating guide](scripts/README.md) for credentials, local collection, reconstruction, archive recovery, protected checkpoints and publication. Run these checks from the repository root:

```bash
python scripts/publish.py --validate-all
python -m unittest discover -s tests
```

The archive records admitted evidence and coverage, not raw source contents, individual visitor identities or derived rankings. Private navigation details are excluded.

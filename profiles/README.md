# Repository statistics and profiles

Use this route to explore the observed portfolio and obtain statistics for a repository, a group of repositories or a selected historical period. Profiles are derived from the archive; this directory does not maintain separate repository snapshots.

## Find the evidence

Resolve the stable decimal `repository_id` through [metadata/repositories.csv](../metadata/repositories.csv). The [descriptive history](../metadata/history/) preserves available changes to repository names and other descriptive properties. Join by ID, not by name.

| Question | Evidence route |
| --- | --- |
| What is the project, and is it archived? | Latest or dated descriptive metadata. |
| How large is it, and how has its composition changed? | Dated vectors in [observations/repositories/](../observations/repositories/), selected by date, family and source. |
| What work took place over a period? | Git activity in the calendar partitions under [observations/](../observations/). |
| What audience activity was recorded? | Daily Traffic and independently acquired rolling lists in those calendar partitions. |

See [SCHEMA.md](../SCHEMA.md) for the observation contract and [classification/](../classification/README.md) for grouping rules.

## Choose a population, date and source

A complete discovery observation defines the repositories visible to the source credential for that day. Earlier reconstructed evidence can exist without a recorded discovery population. For historical comparisons independent of discovery, supply explicit repository IDs; do not silently treat today's portfolio as the historical one.

| State selection | Interpretation |
| --- | --- |
| `snapshot_source="observed"` (default) | Acquired repository state. |
| `snapshot_source="reconstructed"` | Git-derived tree or reachable-commit state, not a claim about the actual historical default head. |
| `snapshot="partition"` (default) | Confirmed state on the requested reporting date, including applicable unchanged-state or reconstruction evidence. |
| `snapshot="as_of"` | On a single date, allow the last measured state when current evidence is absent or wholly failed; inspect whether it was carried. |
| `snapshot="first_per_repository"` or `"latest_per_repository"` | Select a confirmed state within a date interval independently for each repository. |

Do not merge observed and reconstructed values or sum repeated stock observations over time. Git events use UTC committer dates and the verified reachable population. Select `channel="non_merge"` or `"merge_first_parent"` for material-change measures; a commit-count query can include both channels.

## Query statistics

The Python read interface in [analytics.py](../scripts/analytics.py) handles compact state vectors, inferred zeros, reconstruction ranges and evidence coverage. It reads the archive without contacting GitHub. From the repository root, an example session is:

```python
import sys
sys.path.insert(0, "scripts")
from analytics import query, read_items

# Example: Tabularium, identified by its stable ID.
repo = "1375017353"
root = "observations"
date = "2026-11-30"

stock = query(root, "files_present", date,
              repository_ids=[repo], snapshot_source="reconstructed")
activity = query(root, "lines_added", "2026-11-01", date,
                 repository_ids=[repo], channel="non_merge",
                 dimensions={"language": "Python"})
audience = query(root, "unique_views", date, repository_ids=[repo])
paths = read_items(root, "path_views", date, repo)

for result in (stock, activity, audience):
    print(result.status, result.exact, result.subtotal,
          result.measured_scopes, result.expected_scopes)
print(paths.status, paths.items)
```

A query can filter material measurements by `file_type`, `role`, `kind`, `language`, `format_group` or `role_group`, as applicable. Language and format mappings are derived from the stored file type. For example, `role_group="Data"` includes both `data` and `collected_data`. Official `github_language_bytes` instead uses the provider language label in `dimensions={"item": ...}`. The [portfolio rules](../classification/repository_groups.json) supply sector and cohort IDs for the `sectors` and `cohorts` selectors; groups apply at read time.

## Interpret the result

- `exact` is available only when the requested population and measurements support a complete result; `subtotal` is the known amount otherwise.
- `status`, `measured_scopes` and `expected_scopes` distinguish measured zeros, partial results, unavailable observations and last-known values. An unknown denominator is not a zero denominator.
- Each entry in `scopes` exposes its date, repository, channel, status, acquisition/verification clocks, available coverage denominator and, for state, `state_day`, `provenance` and `state_carried`. A file-count coverage ratio does not measure coverage by lines or bytes.

Views and clones can be summed across comparable, nonoverlapping daily scopes. Unique counts describe one repository and source day; summing them does not establish distinct people over a period. Rolling top lists overlap in time and must be read as separate source observations. A missing Traffic bucket or rolling item is unknown, not zero.

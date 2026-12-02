# Daily observation contract

The canonical statistical owner is `observations/daily/YYYY/YYYY-MM-DD.csv`. Each file contains one closed UTC day across the applicable repository population. The registry is `observations/repositories.csv`; collection attempts are partitioned under `observations/_collection/YYYY/MM/`.

## Identity, serialization, and grain

Repository GitHub ID is an exact decimal string and owns continuity across renames. Names are observation labels. Discovery is automatic within the credential-visible owner universe. Missing on a completed scan does not establish deletion; a failed scan cannot establish absence.

All tables use UTF-8 CSV with a fixed header, deterministic row ordering, ISO UTC timestamps, and unrounded decimal integers. Empty quantities mean unknown or inapplicable according to the accompanying status. Zero always requires evidence. `scripts/daily.py` owns the exact ordered `DAILY_FIELDS`, allowed enums, row keys, applicability rules, and validation; unknown fields are rejected.

| Record type | Unique daily grain | Quantities |
| --- | --- | --- |
| `repository` | Repository ID | Commit controls, observed metadata/stock, daily audience counts, source provenance and coverage. |
| `material_flow` | Repository ID × history kind × material tuple | Operation occurrences, daily distinct primary paths, directional lines and endpoint sizes. |
| `material_stock` | Repository ID × material tuple at the admitted stock observation | Tracked blob files and bytes, plus explicitly measured optional text/LFS quantities. |
| `github_language` | Repository ID × source language | GitHub/Linguist language bytes. |
| `traffic_referrer` | Repository ID × public referrer | Rolling top-referrer counts. |
| `traffic_path` | Repository ID × public Traffic path | Rolling popular-path counts and source title. |

The material tuple is `(file_extension, file_format, language, material_type, material_origin, git_entry_kind, content_kind)`. It preserves intersections. Independent marginal tables are derived, rather than maintained as separate canonical stores. A repository control and its detail rows are two grains: summing both doubles observations.

## Time and canonical Git history

`date_utc` must match the filename and year directory. `data_cutoff_utc` is the next midnight, exclusive. Daily activity uses Git committer timestamps; the open UTC day is excluded. The normal schedule targets 02:00 UTC, but actual source times govern observation freshness.

History is the distinct commit graph reachable from one internally resolved and pinned canonical head. Branch names and raw source OIDs are not public dimensions. Merges or rewrites can revise old event dates. Pushed time, integration time, and first-observed time are not substituted for committer time. Future-dated commits become eligible only when their UTC dates close, including when the head remains unchanged.

`canonical_commits_observed` is a stock quantity owned by the pinned stock observation and its `stock_` provenance. It may include open/future-dated commits. Reconstructing event history does not replace that original stock value or its observation time. `commits` counts all eligible reachable commits for the day. `non_merge_commits` includes root and single-parent commits; `merge_commits` counts multi-parent commits. Ordinary/root file metrics use `history_kind=non_merge`, with a root compared against the empty tree. `merge_first_parent` compares a merge with its first parent and remains a separate series. Adding merge integration to ordinary changes never produces unique work or productivity.

Observed stock is the pinned head/tree actually obtained after close. The partition date does not assert an exact historical midnight stock. Metadata, stock, languages, and Traffic retain independent acquisition times and source bases. The repository row's common time identifies assembly; its family-prefixed provenance identifies each actual acquisition. Source intervals remain distinct from execution start/end.

## Provenance and completeness

Common provenance includes `schema_version`, `metric_profile`, classifier edition/fingerprint, `run_id`, opaque `source_revision`, observation interval, basis, and event cutoff. A source revision is an opaque token, not a private Git OID. The stateless execution profile can derive a deterministic repository-day membership token using HMAC with the existing GitHub credential as key. The token incorporates the complete eligible day membership and measurement/classification method; the raw OIDs and per-commit record set remain transient. This permits safe day reuse without a durable commit ledger or a new secret. Credential rotation changes tokens and causes safe replay rather than changing numerical meaning. Material rows own single-family provenance. Repository rows separately preserve provenance prefixes for discovery, metadata, history, flow, stock, GitHub languages, views, clones, referrers, and paths.

| Status | Meaning |
| --- | --- |
| `complete` | The declared quantity/population is fully measured under this method. |
| `partial` | A known subtotal or incomplete population remains. |
| `unavailable` | The source or required measurement could not be obtained. |
| `not_observed` | Measurement was not performed. |
| `not_applicable` | This quantity or source capability is outside the declared population. |

Availability is family-specific. Complete operation counts can coexist with unavailable lines or missing endpoint sizes. Operations, distinct paths, line statistics, endpoint bytes, content applicability, stock counts/bytes, optional stock text, LFS, and classification have separate quality fields. Expected populations remain unknown when the source cannot establish them. Classification unknown retains its measured file/byte volume; it does not omit materials.

`flow_currency` is `current`, `stale`, or `unknown`. A complete measurement of an old graph remains old-basis evidence after a rewrite. A new incomplete observation cannot make it current. Dirty dates not yet replayed expose attempted-basis metadata and stale/unknown currency. A missing detail tuple means zero only when its enclosing current population and quantity are complete.

Known subtotals may remain numeric with `partial`; unavailable amounts remain empty. Binary text statistics are inapplicable, while omitted patches alone do not prove binary content. A confirmed zero-flow repository still has its repository row. Sparse migrated activity or absent source days remain unknown.

## File operations, classification, and volume

A file operation is one occurrence in one selected commit diff: add, modify, delete, rename, copy, type change, or unknown. Rename/copy detection belongs to the method profile. Unsupported detection is not proof of no copying. A primary path is the destination for A/M/R/C/T and the source for D. It is counted once per bucket/day; repository distinct paths are computed independently. Bucket distincts can overlap after a path changes category.

Operation counts belong to the destination classification except deletion uses the source. Deleted lines and old endpoint bytes belong to the source tuple; added lines and new endpoint bytes belong to the destination. Consequently a directional-only bucket can have nonzero removed volume and zero primary operations. Classification changes or pure renames do not manufacture content additions.

Material roles are implementation, tests, documentation, specification, research, knowledge, data, configuration, automation, build, assets, other, and unknown. Rules are deterministic and versioned. Origin is an exclusive operational partition with precedence `generated > vendored > imported > explicitly first_party > unknown`; it does not identify human/AI authorship. Format and role remain independent. GitHub languages are separately reported Linguist observations, not the complete material classifier.

`files_present` counts tracked blob entries, including symlink blobs; `symlinks_present` is a subset. Material-stock rows include files/symlinks only. Gitlinks are separately counted repository references; their embedded repositories are not traversed. Directory counts exclude the root. Duplicate blob OIDs at different paths contribute once per path.

`file_bytes_present` is the sum of tracked blob sizes. Symlink bytes are stored link text, and LFS tree bytes are pointer bytes. Validated declared payload sizes, if measured, have separate fields. GitHub-reported repository storage remains `github_repository_size_kb` and need not equal current blob volume.

Canonical sizes are integer bytes. Readers derive decimal kB = bytes/1000 or binary KiB = bytes/1024. `file_bytes_before` and `file_bytes_after` sum complete endpoint file sizes over change occurrences; they are neither changed-content bytes nor network traffic. Exact text-byte/character churn requires complete explicitly decoded changes; unsupported/unmeasured quantities remain empty.

## Valid aggregation

| Quantity | Supported operation |
| --- | --- |
| Commit counts and supported operation/line quantities | Sum comparable current event-day observations with coverage. |
| Endpoint bytes | Sum as repeated affected-file endpoint volume, not stock growth. |
| Daily unique paths | Sum only as explicitly named path-days; exact period uniques require replay. |
| File count/bytes and other stocks | Select a valid first/last/as-of snapshot; do not time-sum. |
| Daily views and clones | Sum source daily counts. |
| Audience uniques | Do not call a sum unique people across days/repositories. |
| Rolling top lists | Select observations; do not sum overlapping windows or infer daily deltas. |

Method and classifier changes are comparison boundaries. Shares, churn, net deltas, rankings, and other conclusions are downstream calculations. File count and byte sum support average size; medians, percentiles, per-file listings and arbitrary historical reclassification require replay or a separately specified extension.

## Audience windows and publication boundary

Views/clones retain returned closed UTC source buckets and refresh while available. No missing bucket becomes zero merely because the endpoint responded. Rolling paths/referrers retain actual observation time, returned count, top-N limit and source-window basis. Exact window endpoints are empty unless established by source evidence. Top-list absence is not zero, and separate referrer/path marginals do not establish a join.

Private navigation and referral detail is suppressed. Public Traffic paths are an explicitly permitted audience surface, distinct from Git source-file inventories. Source bodies, changed paths, directory trees, patches, author identities, messages and raw private OIDs never enter tracked outputs, service logs or workflow artifacts.

## Corrections, migration, and recovery

A correction replaces the affected repository/family inside the same canonical day file. Flow replay preserves original metadata, stock, languages, and expired Traffic. Whole repository-days are rebuilt after graph membership changes so that daily distinct paths stay exact. Small protected checkpoints contain planning head, method, cutoff, publication acknowledgment, and pending ranges; no durable file/commit ledger exists.

Daily files are staged, validated and atomically replaced. Multi-day publication is one Git commit. Publication acknowledgment advances protected state only after a successful push. A degraded run may publish sound evidence plus coverage before returning a nonzero result. Public monthly run/source tables retain safe recoverable attempt evidence, while quantitative day files retain the admitted family versions.

Migrated observations use declared legacy profiles and `legacy_observation` basis. Original recorded timestamps remain legacy run-start timestamps, not newly verified query instants. Existing all-reachable changed-file sums use `legacy_changed_file_occurrences` and `legacy_commits_with_unknown_changed_files`; they never populate the new ordinary-channel file metrics. Merge breakdowns, material distributions, bytes and other absent historical measurements remain empty. Legacy source statuses retain their original text in monthly service rows and do not become modern completeness claims.

Backfill replays currently available canonical Git facts under a declared method. It cannot fabricate historical stars, descriptions, exact wall-clock default heads, asynchronous language snapshots, expired Traffic, or lost Git objects. Historical tree measurements require explicit source states and remain distinct from original-time observations.

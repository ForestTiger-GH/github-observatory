# Daily observation contract

`observations/daily/YYYY/YYYY-MM-DD.csv` contains the admitted observations, coverage, and essential collection outcomes for one closed UTC day across the observable repository portfolio. Each date stands on its own. A reader uses the schema and the records inside that date for identity, provenance, coverage, and attempt evidence.

## Identity and record types

`repository_id` is the canonical decimal GitHub repository ID. It survives a rename, while `repository_name` and `repository_full_name` record the labels known to the corresponding observation. A metadata snapshot can record a name from a different acquisition than discovery. A reconstructed historical fact can have an identity binding with unknown membership. Repository creation, discovery, and the earliest reachable commit are independent.

Discovery enumerates the authenticated, owner-matched repository scope. A completed scan can establish which repositories it saw, including an empty scope. An observed absence applies to that scan and credential. A failed or partial scan cannot establish absence or a complete denominator. A present file can contain only a recorded failure. An absent file means there is no recorded partition.

| Record type | Key within the date, after `record_type` | Meaning |
| --- | --- | --- |
| `day` | Singleton | Discovery outcome and known cohort size. A retrospective partition may have unknown contemporaneous membership. |
| `repository` | `repository_id` | Subject identity and any dated evidence of presence or absence in the credential-visible scan. |
| `metadata` | `repository_id` | One admitted GitHub metadata snapshot, including source storage size and the reported stars, forks, and subscriber counts. |
| `history` | `repository_id` | Current admitted canonical census of commits in the UTC event bucket, with root/ordinary and merge counts. |
| `flow_total` | `repository_id`, `history_kind` | Operations, distinct primary paths, line counts, endpoint bytes, and available text measurements for the channel. |
| `material_flow` | `repository_id`, `history_kind`, material tuple | Jointly classified operation and directional measurements under `flow_total`. |
| `stock_total` | `repository_id` | Admitted pinned tree quantities, including tracked files, bytes, directories, symlink blobs, Gitlinks, and optional measurements. A measured reachable-head count also belongs to this snapshot. |
| `material_stock` | `repository_id`, material tuple | Jointly classified tree quantities under `stock_total`. |
| `github_languages` | `repository_id` | GitHub Languages snapshot control, including acquisition, status, and admitted list size. |
| `github_language` | `repository_id`, `language` | GitHub Linguist bytes for one source language. |
| `traffic_daily` | `repository_id`, `family` | One UTC daily source bucket, independently for `views` or `clones`. |
| `traffic_top` | `repository_id`, `family` | Rolling `referrers` or `paths` list control with its window basis, coverage, and admitted list size. |
| `traffic_referrer` | `repository_id`, `referrer` | One admitted public-domain referral item. |
| `traffic_path` | `repository_id`, `traffic_path` | One admitted public repository navigation item and any admitted source title. |
| `coverage` | `repository_id`, `family`, `history_kind` where applicable, `coverage_kind`, optional material tuple | Independent measurement coverage for a family, channel, or material population. |
| `collection_run` | `run_id` | Essential terminal result of a collection attempt scoped to its target or a repair date. |
| `collection_issue` | `run_id`, optional `repository_id`, `family`, optional `history_kind`, `limitation_code` | A scoped issue that the admitted family rows alone do not express. |
| `legacy_activity` | `repository_id` | Dated legacy commit and all-reachable changed-file evidence. A modern `history` row can coexist with it. |

The joint material tuple is `(file_extension, file_format, language, material_type, material_origin, git_entry_kind, content_kind)`. It preserves intersections. For an applicable and fully observed quantity, sum either the comparable material details or the enclosing controls. Repeated distinct paths require the separate rules below.

## Time, provenance, and completeness

A file's `date_utc` must match its filename and year directory. Git event days use the half-open UTC interval from that midnight to the next midnight. `observed_at` and any `observed_from`/`observed_to` retain the actual source acquisition evidence, with original time proxies explicitly labeled for migrated records. `window_start_utc` and `window_end_utc` describe observed source window boundaries where established. Collection start and finish are recorded separately on the attempt. A metadata, pinned tree, language, or rolling audience snapshot associated with a day reflects its actual after-close acquisition.

The `daily-v2` CSV uses UTF-8, LF record termination, a fixed header, standard CSV quoting, `YYYY-MM-DD` dates, UTC instants with `Z`, lowercase booleans, and exact decimal integers. `scripts/daily.py` owns ordered fields, applicability, identities, validation, and deterministic row order. The file has exactly one `day` row. Repository-scoped facts bind to a `repository` row and detail rows bind to their same-date controls. A detail can inherit coverage and provenance from its parent where the query and measurement rule allow it.

`observation_basis` identifies the fact's temporal/source meaning. `metric_profile` identifies the procedure, and material observations can identify their effective classifier. `source_revision` is an opaque comparison token for the source population. On `history` it identifies the day census, and on `flow_total` it identifies the channel membership. `flow_total.basis_revision` binds the channel to the admitted `history.source_revision`. An unchanged channel can retain its measurement when another channel changes. Git branches and raw object IDs are internal. Credential rotation can invalidate token comparison while leaving previously measured numerical facts intact.

| Status | Meaning |
| --- | --- |
| `complete` | The declared measure and population were observed under the method. |
| `partial` | Coverage is incomplete. A numeric value represents a known subtotal. |
| `unavailable` | The applicable source or measurement could not be obtained. |
| `not_observed` | The measurement was not performed. |
| `not_applicable` | The source or measure falls outside the declared population. |

Empty numeric cells carry no value. A zero is an evidenced value, including a confirmed empty list or cohort where the source establishes its scope. Absence of a bucket or record cannot establish a zero. Coverage may be independent for graph enumeration, file occurrences, distinct paths, line statistics, endpoint bytes, classification, tree counts, and optional measurements. The `expected`, `attempted`, `measured`, and `unknown` counts are optional when their values are unestablished. `coverage_kind` declares their population. Combined `flow_lines`, `flow_endpoint_bytes`, and `flow_text` coverage applies to both directions when only a joint population is established. Directional kinds can express independently measured populations. A failed attempt can coexist with earlier admitted evidence under that evidence's original time and scope.

## History and material measures

Canonical activity counts distinct commits reachable from one internally resolved and pinned default Git head. UTC attribution uses the committer timestamp. Merges and rewrites can revise earlier dates. An ongoing UTC day is excluded. Future-dated commits enter their own bucket after it closes, even at an unchanged head. An observed head's reachable commit count can include those commits and has its own acquisition basis.

`history_kind=non_merge` covers root and single-parent commits. A root compares with the empty tree. `history_kind=merge_first_parent` compares a merge with its first parent and has independent volumes. The sum of both change channels cannot establish unique work. A complete census updates the commit counts independently of diff budgets. A verified change to a channel's membership retracts superseded current quantities. A deferred replacement carries `status=not_observed`, `currency=current`, and `limitation_code=pending_replay`. A partial replacement may retain evidenced subtotals on the new basis. A failed census leaves earlier acquisitions intact and reports the failed refresh. `currency=current` applies to the latest completed reconciliation in the stated scope. `currency=unknown` means the relation to that reconciliation is unverified. Read a material child with its enclosing channel before using it as current evidence.

A file operation is one add, modify, delete, rename, copy, type change, or unknown occurrence in one selected diff. The measurement profile declares detection capabilities. The primary path is the destination, except for deletion, which uses the source. It contributes once to the population's distinct primary paths. A path can occur in more than one material bucket in a day. Deleted lines and old endpoint bytes belong to the source tuple, while added lines and new endpoint bytes belong to the destination tuple. A detail row may own directional volume and zero primary operations. `file_bytes_before` and `file_bytes_after` sum full endpoint sizes over occurrences. Text-change bytes and characters require measured decoded content. Binary text metrics are inapplicable. A missing patch leaves eligibility or values unknown.

Classification applies a versioned joint vocabulary. Material roles include implementation, tests, documentation, specification, research, knowledge, data, configuration, automation, build, assets, other, and unknown. Origin is an exclusive operational partition ordered `generated > vendored > imported > explicitly first_party > unknown`. It carries no authorship provenance. Classifier outputs for private sources use the bounded public vocabulary. GitHub Linguist bytes are an independent source snapshot.

`files_present` counts tracked blob paths, including symlinks. `symlinks_present` is a subset. Gitlinks are separately counted repository references. Directory count excludes the root. Duplicate blob objects contribute once per tracked path. `file_bytes_present` sums exact blob sizes, including stored symlink targets and LFS pointer bytes. Optional declared LFS payload sizes have a separate quantity. GitHub-reported repository storage uses `github_repository_size_kb` as reported. Canonical collector sizes are integer bytes, from which a reader can derive decimal kB and binary KiB.

## Audience evidence and disclosure

Views and clones keep independent closed UTC source buckets within GitHub’s available 14-day traffic window. The newest valid acquisition for a returned bucket can revise its older observation. An omitted or expired bucket contributes no new evidence and leaves any previously admitted value intact. Provider response-window totals are outside the daily bucket contract. A nonnegative count and its corresponding uniques describe the same bucket or item.

`traffic_top` owns rolling-window basis, admitted count, and any evidenced exact source window. Detail rows hold counts, uniques, and source rank where recorded. A complete empty list is represented by its control and zero admitted details. An incomplete list remains incomplete even if all admitted detail values are exact. Paths and referrers are independent source lists. Public visibility must be established at collection to admit list details. Private navigation and referral detail are suppressed. Private aggregate views and clones can be recorded when authorized.

Public files contain approved repository identity and high-level metadata, bounded classification, aggregate measures, permitted public navigation, and safe collection evidence. Source content, raw Git paths, object IDs, author details, and raw diagnostics stay in protected processing and are excluded from the canonical figures and workflow summaries.

## Reading and aggregation

| Quantity | Supported operation |
| --- | --- |
| Commit counts and supported operations, lines, and endpoint volume | Sum comparable current event-day observations with their stated coverage. Endpoint volume is repeated affected-file size. |
| Daily distinct primary paths | Sum as path-days. Exact period uniques require replay of available evidence. |
| Tree, metadata, GitHub languages and other stocks | Select a valid whole first, last, or as-of observation before selecting its details. |
| Daily views and clones | Sum defined, nonoverlapping daily source buckets and report coverage. |
| Audience uniques | Retain their day/item grain. A cross-day sum counts unique-per-day appearances. |
| Rolling top lists | Select observations and compare their published coverage and window basis. Overlapping windows have no additive interpretation. |
| Legacy activity | Use its own recorded method and coverage. A modern census for that date is a separate measurement. |

A comparison carries the applicable method, classification, and coverage. A missing category can be interpreted as zero only under complete coverage of the enclosing comparable population. Rankings, visualizations, and inferred conclusions derive from the collected evidence.

## Corrections and recovery

The scheduled collector freezes the latest closed UTC day at startup. It keeps first complete after-close snapshots and can replace weaker observations from the same normal target with complete ones. Historical work is bound to the selected date range. It can replace complete event census facts and the affected material scopes, populate available dated Traffic, and record its actual later acquisition. Unrelated families preserve their original observations. Historical replay supplies no contemporaneous metadata, observed stock, or rolling audience snapshots for a missed acquisition.

`collection_run.outcome` records `complete`, `degraded`, or `source_unavailable`, with `legacy_observed` for the coarser historical outcome. `attempt_role` identifies a target or repair date. The actual start, finish, and requested range carry their recorded scope. `collection_issue` adds safe evidence where a family record alone cannot explain a significant failure or deferred correction. A new complete census and its necessary material retractions can share one publication with independently admitted source data. The publisher validates changed paths and commits the admitted batch against the current remote base. Failed or interrupted publications leave the previous remote product, and optional checkpoints only advance after remote confirmation.

Historical conversion preserves original stable IDs, recorded evidence times, and source values under their established profiles. A legacy run-start time records the original timestamp proxy. `legacy_activity` retains the historical commit count, `legacy_changed_file_occurrences`, and `legacy_commits_with_unknown_changed_files`. Historical tree counts and dated traffic retain their observed quantities. A legacy empty Languages response established by the original shape check has a measured list cardinality. A successfully stored empty legacy rolling list establishes its stored cardinality under the legacy profile. Its provider payload shape remains unverified. Unmeasured merge, material, and byte quantities remain empty. Earlier admitted revisions remain recoverable from Git history.

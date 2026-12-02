# GitHub Observatory — Collection Technical Architecture

**Date:** 2026-12-02  
**Status:** Research proposal; implementation and stored contracts require a separate bounded change  
**Technical evaluation scope:** Collector and repository organization at `main@624e0cadc94bb3481bb41550a44cf2c4503a0a03`  
**Responsibility:** Acquisition, temporary processing, quantitative evidence, canonical daily partitions, completeness, recovery and publication  
**Companion:** [Collection Functional Model](GitHub_Observatory_Collection_Functional_Model_2026-12-02.md)

The proposed collection system preserves one statistical file for each closed UTC day across the entire automatically discovered repository portfolio. Rich commit, tree and file evidence exists only during processing. Durable observations retain jointly classified quantitative facts, their applicability and completeness; a small protected checkpoint supports efficient reconstruction without becoming a file or commit database.

This document specifies the realization of that model: record keys, fields, acquisition profiles, algorithms, file responsibilities, publication order and acceptance checks. It is a target proposal, not a declaration that these mechanisms already operate. The companion owns purposes, interpretation, analytical limits and the rationale for the model; this document owns executable contracts and implementation detail.

## Contents

1. Architecture decisions and completion boundary — the chosen owners, invariants and finite implementation scope.
2. Physical layout and dependency direction — permanent observations, protected service state and disposable work.
3. The daily CSV as a typed statistical dataset — six row grains, unique keys and serialization.
4. Field contracts and applicability — identities, timing, quantities, classification and coverage.
5. Pinned Git evidence and acquisition profiles — graph, tree, commit files and documented limits.
6. Deterministic material classification — rule order, dimension values and historical consistency.
7. Complete collection and incremental reconstruction — dirty-day planning, retries and graph rewrites.
8. File operations, lines and byte measurements — numerical accounting at source and destination.
9. Safe partition replacement and publication — family preservation, transactions and checkpoint order.
10. Historical reconstruction and canonical cutover — backfill boundaries and legacy migration.
11. Budgets, rate limits and operating outcomes — bounded work, telemetry and terminal behavior.
12. File-by-file implementation contract — bounded modifications, new modules and dependencies.
13. Local verification and acceptance gates — meaningful fixtures and stopping criteria.
14. External technical sources — claim-specific official references.

## 1. Architecture decisions and completion boundary

### 1.1. Concrete decisions

| Code | Decision | Technical consequence |
| --- | --- | --- |
| TA01 | One closed day, one portfolio CSV | `observations/daily/YYYY/YYYY-MM-DD.csv` is the canonical statistical owner after cutover. |
| TA02 | Stable repository identity | Repository GitHub ID, represented as an exact decimal string, is part of every row key. Names are mutable labels. |
| TA03 | No durable file or commit evidence | Changed paths, source content, patches, author identity and per-commit records never enter canonical outputs or checkpoints. |
| TA04 | One pinned graph for each repository acquisition | Resolve the default ref internally once; all graph, tree and diff operations use immutable OIDs. |
| TA05 | Separate event and observed-state time | UTC commit days define flow. Tree and metadata snapshots retain actual acquisition time even when physically stored with the preceding closed day. |
| TA06 | Joint material dimensions | A material row carries format, language, purpose, origin and technical entry characteristics together. |
| TA07 | Separate merge channel | Ordinary and root changes use `non_merge`; first-parent merge changes use `merge_first_parent`. |
| TA08 | API-first bounded collection | REST and GraphQL remain the default sources. Limits produce explicit incomplete evidence. Native Git is an explicit acquisition-policy decision. |
| TA09 | Exact canonical integers | File counts, bytes, lines and operation occurrences are unrounded integers where applicable. KB/KiB are display conversions. |
| TA10 | Exactness is a field contract | Known subtotals, missing populations, binary inapplicability and measured zero remain distinguishable. |
| TA11 | Replace dirty repository-days | Incremental collection chooses days to rebuild; it does not append new contributions to old daily unique counts. |
| TA12 | Publish observations before checkpoint advancement | A crash causes repeat work, rather than a checkpoint claiming unpublished evidence. |

### 1.2. Finite scope

The collection completion boundary comprises automatic discovery, repository state, classified material stock, canonical commit activity, classified file changes, file sizes, source language observations, current Traffic and dependable coverage/recovery. Content-derived stock line counts and text character/churn-byte metrics are optional capabilities with explicit applicability. Actions, Issues, Pull Requests, Releases, deployment metrics and AI-use estimates remain separate future families. Their present existence does not justify adding empty fields or provider abstractions now.

The design needs no database server, per-file identity registry, permanent Git mirrors, durable patch cache, event bus or new orchestration framework. Operational state has one narrow purpose: avoid redoing sound work and recover safely when history changes.

### 1.3. Current execution points that determine the change

The existing entry scripts delegate to `scripts/observatory.py`. Discovery, registry updates, canonical head resolution, activity reconstruction, metadata, languages and Traffic already have individual functions. The new implementation extends these concrete paths rather than creating a parallel collector. In particular, `iter_canonical_history()` must stop resolving a mutable default ref on every page, `aggregate_commits()` needs explicit OIDs and parent information, and direct `write_csv()` replacement must become validated atomic publication. These are bounded realization changes; current Product owners remain authoritative until cutover is commissioned.

## 2. Physical layout and dependency direction

### 2.1. Canonical and operational paths

| Code | Path | Contents and growth policy |
| --- | --- | --- |
| PL01 | `observations/daily/YYYY/YYYY-MM-DD.csv` | All admitted observation rows for one closed UTC day, across the portfolio. At most one canonical file per day. |
| PL02 | `observations/repositories.csv` | Compact registry of ever-discovered repository IDs and last-known discovery metadata. One row per ID; not a history of source paths. |
| PL03 | `observations/_collection/YYYY/MM/runs.csv` | Attempt-level operational facts, partitioned by run start month. |
| PL04 | `observations/_collection/YYYY/MM/sources.csv` | Per-attempt, repository and source-family availability, budgets and safe error codes. |
| PL05 | `classification/rules.json` | Public generic classification rules and vocabulary version, if a data file is preferable to Python constants. |
| PL06 | A protected runtime state directory | Checkpoints, pending date ranges and policy fingerprints. Outside the tracked public output and excluded from publication. |
| PL07 | A disposable runtime work directory | Source responses, transient graph sets, tree entries, file changes and staging CSVs. Removed after processing. |
| PL08 | Existing research route | The two research documents. Research artifacts do not become runtime schema owners. |

Only PL01 is the primary quantitative time-series database. PL02 records the discoverable population and PL03–PL04 describe collection attempts. They do not replicate material metrics. A month partition for operational logs is sufficient at this scale; there is no need to make an individual service file for every source call.

The exact protected-state location is supplied through one runtime setting, for example `OBSERVATORY_STATE_ROOT`. A local persistent volume is the simplest concrete deployment. An ephemeral runner requires an explicitly selected protected durable store or starts without a checkpoint and reconstructs source facts. Its cache must never be treated as evidence that cannot be rebuilt. No private workflow execution is required by this design.

### 2.2. Dependency direction

```mermaid
flowchart TD
    E["collect.py / backfill.py"] --> O["observatory.py"]
    O --> H["history.py"]
    O --> M["materials.py"]
    O --> D["daily.py"]
    O --> S["state.py"]
    H --> A["github_api.py"]
    M --> A
    M --> C["classification.py"]
```

`daily.py` handles observation serialization and validation; it does not call GitHub. `classification.py` is a pure deterministic transformation. `state.py` persists only small service checkpoints and does not calculate metrics. The orchestration file chooses source work and publication order. These responsibilities have different reasons to change and require no inheritance hierarchy.

### 2.3. Temporary processing boundary

Paths and content may be examined transiently for classification and precise accounting. Temporary filenames must not derive from private repository paths, and logs must contain safe error codes rather than raw response bodies. A source acquisition can retain an in-memory OID-to-size map during one repository pass, because equal blobs often recur. That optimization ends with the pass; it creates no permanent file inventory.

### 2.4. Minimal runtime settings and invocation

| Setting | Contract |
| --- | --- |
| `OBSERVATORY_TOKEN` | Required GitHub credential with authorized source access; never logged or written into observations. |
| `OBSERVATORY_OWNER` | Existing owner setting; default `ForestTiger-GH`. Normal discovery remains automatic under this owner. |
| `OBSERVATORY_DATA_ROOT` | Existing output-root setting; target default `observations` after the canonical cutover. It owns daily, registry and public service paths. |
| `OBSERVATORY_STATE_ROOT` | One protected persistent state directory. If unavailable, explicitly use stateless reconstruction and record that operating condition rather than assuming old checkpoints. |
| Disposable work | Standard operating-system temporary directory via `tempfile.TemporaryDirectory`; a new configuration hierarchy is unnecessary. |

The normal entry remains `python scripts/collect.py`. The proposed backfill interface is `python scripts/backfill.py --start 2026-01-01 --end 2026-01-31`, using inclusive UTC dates. These are target contracts; bounded date arguments are not claimed to exist in the present wrapper. The normal acquisition profile is `api-v1`; native Git becomes an optional dependency only after its explicit policy fork is accepted. No private repository workflow execution is required, and no hosted Actions launch is part of development verification.

## 3. The daily CSV as a typed statistical dataset

### 3.1. Exactly six record types

A fixed tagged union retains one physical table while representing actual statistical grains. A single generic `metric_name,value,dimension_json` mechanism would hide type rules and make validation substantially harder.

| Code | `record_type` | Grain | Intended owner |
| --- | --- | --- | --- |
| RT01 | `repository` | One repository and closed day | Population, common coverage, commit controls, delayed snapshots, daily views and clones. |
| RT02 | `material_flow` | Repository, day, history channel and joint material tuple | File operation occurrences, daily unique-path evidence, directional lines and size observations. |
| RT03 | `material_stock` | Repository, day and joint material tuple at the day's admitted snapshot | Pinned-tree entry counts, bytes and optional text stock. |
| RT04 | `github_language` | Repository, day and source language label | GitHub/Linguist byte snapshot, separately observed. |
| RT05 | `traffic_referrer` | Repository, day and safe public referrer label | Rolling-window top-referrer snapshot. |
| RT06 | `traffic_path` | Repository, day and public Traffic path | Rolling-window popular-path snapshot, retaining its source semantics. |

RT01 and RT02 form the two-level statistical core. RT03–RT06 represent stock or source families whose grains cannot be safely squeezed into either level. The public Traffic path in RT06 is a previously authorized audience observation for public repositories; it does not authorize persisting changed Git file paths or private navigation details.

### 3.2. Row keys

Define the material tuple `T` in this exact order:

`(file_extension, file_format, language, material_type, material_origin, git_entry_kind, content_kind)`.

| Record type | Primary key, with the file's date implicit |
| --- | --- |
| `repository` | `(record_type, repository_id)` |
| `material_flow` | `(record_type, repository_id, history_kind, T)` |
| `material_stock` | `(record_type, repository_id, T)` |
| `github_language` | `(record_type, repository_id, language)` |
| `traffic_referrer` | `(record_type, repository_id, traffic_referrer)` |
| `traffic_path` | `(record_type, repository_id, traffic_path)` |

The table stores `date_utc` explicitly and requires it to match both filename and year directory. Each row has only one admissible key interpretation. Empty dimension values cannot create accidental collisions: material dimensions use explicit vocabulary values, including `none`, `unknown` and `not_applicable` where defined. Fields belonging to other record types are empty.

### 3.3. Serialization

CSV uses UTF-8 without a BOM, RFC-compatible double quoting, one fixed header order per schema version, and one chosen newline policy. Integers use ASCII decimal notation without grouping separators. UTC instants use ISO 8601 with `Z`; dates use `YYYY-MM-DD`. Empty numeric cells mean unknown or inapplicable as determined by their associated coverage/status fields, never zero.

Rows sort deterministically by repository ID, record type order and type-specific key. Serialization rejects unknown column names, missing key cells, duplicate keys and invalid enum values. It never silently drops extra dictionary fields. Canonical CSV contains no explanatory prose rows, mixed localized number formats or ad hoc nested JSON values.

The header is a union of type-specific fields. This produces blank cells, but keeps typing and reading simple. At the present scale, a wider CSV is an acceptable price for one day file and explicit independent grains.

## 4. Field contracts and applicability

### 4.1. Common identity, version and provenance

| Field | Type | Contract |
| --- | --- | --- |
| `schema_version` | String | Exact structural contract, initially `daily-v1`. |
| `metric_profile` | String | For a single-family row, the diff/line/binary/rename/source policy fingerprint. Empty on the multi-family repository row, whose prefixed fields own their profiles. |
| `classifier_version` | String | Classification vocabulary/rule edition on material rows. Empty for source-only and repository control rows; the latter use family-prefixed metadata. |
| `classifier_fingerprint` | String | Exact effective-rule fingerprint on material rows, including protected overrides; family-prefixed on repository controls. |
| `date_utc` | Date | Closed-day partition label. |
| `record_type` | Enum | One of RT01–RT06. |
| `repository_id` | Decimal string | Stable GitHub repository identity. |
| `repository_name`, `repository_full_name` | String | Names observed for this evidence, never identity keys. |
| `run_id` | Opaque string | Attempt responsible for this single-family row. On a repository row it identifies assembly only; family-prefixed run IDs identify the actual acquisitions. |
| `source_revision` | Opaque string | Public input revision token for a single-family row; contains no raw OID/ref. Empty on repository controls, which use family-prefixed tokens. |
| `observed_at` | UTC instant | Completion time of this row's source acquisition or reconstruction. |
| `observed_from`, `observed_to` | UTC instants | Bounds where acquisition spans pages or multiple requests. |
| `data_cutoff_utc` | UTC instant | Exclusive upper event boundary, normally next midnight after `date_utc`. |
| `observation_basis` | Enum | `commit_time`, `observed_after_close`, `rolling_snapshot` or `legacy_observation` on single-family rows; `mixed_families` on repository controls. |

`source_revision` is an opaque generated source-basis token, such as a random UUID, retained in the protected head checkpoint and reused when that same pinned input is safely reused. A new basis receives a new token. After checkpoint loss a newly generated token is valid and source facts are reconstructed; token stability is not an exactness requirement. No raw OID, private path hash or new fingerprint secret infrastructure is needed. A keyed fingerprint is only an optional choice for a deployment that already owns that facility. Source-only rows have their own acquisition tokens and must not pretend that a Git token identifies GitHub's asynchronous language calculation or Traffic window.

The repository control row combines independent acquisitions. For each family prefix `discovery`, `metadata`, `history`, `flow`, `stock`, `github_languages`, `views`, `clones`, `referrers` and `paths`, expand the exact suffix sequence `run_id,source_revision,metric_profile,classifier_version,classifier_fingerprint,observed_from,observed_to,observed_at,status,basis`. For example, `flow_metric_profile` and `stock_metric_profile` are different columns. Family classifier fields are empty when classification is inapplicable. These prefixes cannot be reused as dimension or quantity names.

A flow repair updates only the `flow_`/`history_` acquisitions actually replaced. Original stock, metadata, language and Traffic fields retain their original family run IDs, source tokens, profiles, classifiers and times. Common `observed_at` and `run_id` describe repository-row assembly only; they confer no new acquisition date or method on preserved families. `data_cutoff_utc` remains the partition's event boundary; observed stock uses `stock_basis=observed_head`.

### 4.2. Repository control and snapshot fields

| Field group | Fields | Meaning |
| --- | --- | --- |
| Discovery | `discovery_status`, `discovery_observed_at`, `present_on_scan` | Authorized population scan outcome and membership evidence. |
| Repository attributes | `description`, `visibility`, `archived`, `fork`, `created_at`, `updated_at`, `pushed_at` | Metadata actually exposed at the observation time. Description absence is distinct from failure to collect metadata through `metadata_status`. |
| Source repository size | `github_repository_size_kb` | GitHub's reported repository `size`, retained with source units and separate from tracked content bytes. |
| Repository audience stock | `stars`, `forks`, `subscribers` | Observed counts; no historical fabrication. |
| Canonical graph | `canonical_commits_observed`, `commits`, `non_merge_commits`, `merge_commits` | First is observed reachable graph total, including any open/future commit dates. Other fields count eligible commits assigned to this closed UTC day. |
| Flow controls | `file_change_occurrences`, `lines_added`, `lines_deleted`, `unique_changed_paths` | Ordinary/root-channel repository totals, exact only with their stated coverage. Merge-channel controls use separate `merge_` prefixed fields. |
| Legacy source-only activity | `legacy_changed_file_occurrences`, `legacy_commits_with_unknown_changed_files` | Preserved all-reachable GraphQL known sums and their original missing-commit counter, under `flow_metric_profile=legacy_graphql_all_reachable_known_sum`. They never populate the new ordinary-channel file metrics or imply a material breakdown. |
| Tree stock controls | `files_present`, `file_bytes_present`, `directories_present`, `gitlinks_present`, `symlinks_present` | Complete pinned-tree logical stock. Ordinary blobs and symlinks are explicitly scoped; gitlinks are counted, without descending into other repositories. |
| Snapshot provenance | `stock_observed_at`, `stock_status`, `stock_basis` and the complete `stock_` provenance expansion | Actual delayed observed state. `stock_basis=observed_head`, never inferred historical end-of-day. |
| Daily Traffic | `views_count`, `views_uniques`, `views_status`, `views_observed_at`; analogous `clones_` fields | Source daily counts for the partition date, refreshed while available. |
| Source-family status | `metadata_status`, `history_status`, `flow_status`, `stock_status`, `github_languages_status`, `referrers_status`, `paths_status` | No single global success flag substitutes for these facts. |

The same numerical fact may occur as a repository control and as material detail. They are deliberately two levels of a control relationship. Readers select one grain before summing. The repository-level commit count is never distributed across materials, because one commit can touch several categories.

For tree reconciliation, `files_present` means all blob entries, including explicitly identified symlink blobs; `symlinks_present` is a subset. Material-stock rows divide only blobs by `git_entry_kind`, so their admissible kinds are `file` and `symlink`. `gitlinks_present` is a separate repository control population with no blob size; `gitlink` remains a valid flow kind. `directories_present` counts tree entries in the selected traversal policy and is not inferred by subtracting blob entries from an API response length.

Repository flow controls use the same seven operation-count fields, directional quantity fields and coverage counters as material rows for the ordinary channel; the entire control set is repeated once with `merge_` prefixes for the merge channel. These are control aggregates, not new independent observations. One repository-day uses one flow acquisition profile across both channels. The family `flow_status` conservatively summarizes them; individual quantity statuses remain authoritative. Legacy source-only fields are populated only where new replay has not replaced that day's flow; after successful replay they are empty, with the old source evidence retained in Git history.

### 4.3. Material flow and stock fields

| Scope | Field | Contract |
| --- | --- | --- |
| Flow | `history_kind` | `non_merge` or `merge_first_parent`. Root commits belong to `non_merge`. |
| Flow | `files_added`, `files_modified`, `files_deleted`, `files_renamed`, `files_copied`, `files_type_changed`, `files_unknown` | Operation occurrences supported by the selected acquisition profile. A single occurrence owns exactly one operation bucket. |
| Flow | `file_change_occurrences` | Sum of disjoint supported operation counts, including unknown operation where population is known. |
| Flow | `unique_changed_paths` | Cardinality of operation-primary paths for this bucket and channel: destination for A/M/R/C/T, source for D. Nonadditive across buckets and days. |
| Flow | `binary_file_changes`, `text_file_changes`, `unknown_content_file_changes` | Operation counts partitioned by content evidence when available. |
| Flow | `lines_added`, `lines_deleted` | Known eligible directional line totals; additions classify on destination and removals on source. |
| Flow | `file_bytes_before`, `file_bytes_after` | Sums of old/new blob sizes for occurrences, classified on their respective sides. They measure involved object sizes, not content churn bytes. |
| Flow | `text_bytes_added`, `text_bytes_deleted`, `characters_added`, `characters_deleted` | Optional reliable full-diff measurements under an explicit profile. Otherwise unknown/inapplicable. |
| Stock | `files_present`, `file_bytes_present` | Count and sum by full material tuple in the pinned observed tree. Same blob at two paths contributes twice. |
| Stock | `text_lines_present`, `text_characters_present` | Optional content-derived stock, with separate measured/eligible denominators. |
| Stock | `lfs_pointer_files_present`, `lfs_pointer_bytes_present`, `lfs_declared_payload_bytes_present` | Optional separately detected LFS facts. Ordinary tree bytes remain pointer bytes. |

The implementation may derive `churn`, `net_lines`, `file_bytes_delta`, percentages and averages in readers. These are not additional independently collected facts. In particular, `file_bytes_after-file_bytes_before` is an involved-blob size difference under a specific graph channel, not a guarantee of net observed stock change.

### 4.4. Coverage fields and status values

Coverage survives aggregation per quantity family. Every material row has `operations_status`, `unique_paths_status`, `line_stats_status`, `endpoint_bytes_status`, `classification_status` and `content_status`; stock rows instead or additionally have `stock_count_status`, `stock_bytes_status`, `stock_text_status` and `lfs_status`. Allowed values are `complete`, `partial`, `unavailable`, `not_observed` and `not_applicable`. A coarse `metric_status` is only a conservative row summary; it never replaces these fields. Exact operations can coexist with unavailable lines or missing endpoint sizes.

| Fields | Exact cardinality domain and validation |
| --- | --- |
| `commits_expected`, `commits_processed` | Eligible distinct reachable commit OIDs in one repository-day; expected is empty if the graph population is incomplete. |
| `file_changes_expected`, `file_changes_processed` | Operation occurrences for the repository-day/channel or material bucket. Expected requires a compatible complete source, never an incomparable provider count. |
| `unique_paths_occurrences_processed` | Operation occurrences whose primary path was available for deduplication. Exact unique count requires all expected operation-primary paths. |
| `line_stats_eligible`, `line_stats_measured`, `line_stats_unknown` | Existing text directional sides: an addition side is the destination blob and a deletion side the source blob. A changed text file can contribute two units; absent empty-tree sides and binary sides contribute none. Measured plus unknown equals eligible when population/content applicability is known. |
| `size_sides_expected`, `size_sides_measured`, `size_sides_unknown` | Existing blob sides requiring sizes; a modified blob normally contributes two units. Null empty-tree sides are known zero and not expected units; gitlinks have no blob-size applicability. |
| `tree_entries_processed`, `tree_complete` | Actual path-expanded Git entries visited and traversal completion; repeated OIDs at different paths remain different entries. |
| `stock_files_expected`, `stock_files_processed`, `stock_size_files_measured`, `stock_size_files_unknown` | Blob-entry population in the stock scope. Expected is empty until complete traversal establishes the population; measured plus unknown sizes equals processed blob entries. |
| `stock_text_files_eligible`, `stock_text_files_measured`, `stock_text_files_unknown` | Text blob entries eligible under the declared content profile, counted once per path. Optional text measurements never use all tree entries as their denominator. |
| `operation_classification_units_known`, `operation_classification_units_unknown` | Operation-primary tuples, once per processed operation; a tuple is known when format, language, purpose and origin are resolved or explicitly inapplicable. |
| `side_classification_units_known`, `side_classification_units_unknown` | Existing before/after-side tuples used for directional quantities; independently counted so a zero-operation directional row can carry these units. |
| `stock_classification_units_known`, `stock_classification_units_unknown` | Stock entry tuples, once per measured path; unknown classification retains the entry rather than excluding it. |
| `content_occurrences_measured`, `content_occurrences_unknown` | Operation-primary content-kind assignments. Their sum equals processed operation occurrences where the operation population is known. |
| `limitation_code` | Safe bounded enum such as `commit_file_cap`, `tree_incomplete`, `patch_unavailable`, `permission_denied`, `budget_exhausted`; supplementary detail stays in per-family service rows. |

Counters are nonnegative nullable integers. A counter is zero only when its denominator and applicability are established; an unknown expected population remains empty. A known subtotal may be stored with `partial`, while an unavailable quantity remains empty. Inapplicable quantities remain empty with `not_applicable`, not fabricated zeros. A mixed unknown-content population also prevents an exact text-eligibility denominator.

`no_activity` is a repository flow condition after complete enumeration; it is orthogonal to metadata/Traffic availability. Unsupported source capabilities use `not_applicable` plus a precise capability/limitation code. A missing file response may hide entire material categories: retain known buckets as partial, without inventing allocation of missing files. An absent detail row denotes zero only when the enclosing repository, channel and quantity family is complete and current. Otherwise absence is unknown. A repository created after the partition date is outside that historical lifetime, not a confirmed zero-activity observation.

Currency is separate from measurement completeness. The repository control adds `flow_currency` (`current`, `stale`, `unknown`), `flow_attempted_run_id`, `flow_attempted_source_revision`, `flow_attempted_metric_profile`, `flow_attempted_classifier_fingerprint`, `flow_attempted_at` and `flow_attempted_status`. Retained complete old facts can be `stale` against a newly pinned graph or method. A reader requiring the current canonical graph must check currency as well as `operations_status` or `line_stats_status`.

### 4.5. Exact source-family fields and fixed header expansion

| Record/scope | Exact quantity and source fields | Nullable and interpretation contract |
| --- | --- | --- |
| `github_language` | `language`, `github_language_bytes` | Language is the source label/key. Byte count is a source Linguist observation; no material classifier is implied. Its single-family common provenance binds the actual acquisition. |
| `traffic_referrer` | `traffic_referrer`, `traffic_count`, `traffic_uniques` | Source public referrer key and rolling counts. Counts/uniques apply to the supplied window, not the partition's calendar day. |
| `traffic_path` | `traffic_path`, `traffic_title`, `traffic_count`, `traffic_uniques` | Public Traffic navigation fields and rolling counts. Missing title can be an actual empty source title; source availability is carried separately. |
| Both rolling detail types | `traffic_window_start_utc`, `traffic_window_end_utc`, `traffic_window_basis`, `traffic_top_n_limit`, `traffic_returned_count` | Bounds are populated only when the source establishes exact bounds. If the endpoint exposes only a documented rolling duration, leave exact bounds empty and use `traffic_window_basis=source_rolling_window`. `top_n_limit` is the documented/requested source cap; returned count is actual rows in that endpoint snapshot, never the number of all referrers/paths. |
| Repository daily views/clones | `views_count`, `views_uniques`, `clones_count`, `clones_uniques` | Daily date is `date_utc`; source absence is unknown unless endpoint semantics and complete returned coverage prove a zero. Views and clones have independent complete provenance prefixes. |
| Repository rolling controls | `referrers_window_start_utc`, `referrers_window_end_utc`, `referrers_window_basis`, `referrers_top_n_limit`, `referrers_returned_count`; identical `paths_` expansion | These describe admitted endpoint snapshots, including a complete empty top table. They do not assert that a top table exhausts the underlying audience population. |

A valid empty source-language or rolling table has a repository family status/provenance record and zero returned rows; no placeholder material or fake language is introduced. Private repositories never populate public-only referrer/path detail; their explicit policy status remains in the repository controls. Repaired daily Traffic can update only its own family fields. `traffic_count`/`traffic_uniques` do not mean period-distinct people after summing windows or dates.

The `daily-v1` header is generated once from fixed ordered field groups, not from encountered response keys: (H01) common fields in §4.1 order; (H02) repository family-prefix expansion in its stated prefix/suffix order; (H03) currency fields in §4.4 order; (H04) repository scalar fields in §4.2 table order; (H05) `history_kind` then the seven material dimensions in §3.2 order; (H06) flow and stock quantity fields in §4.3 table order; (H07) material status fields in the exact order `operations_status,unique_paths_status,line_stats_status,endpoint_bytes_status,classification_status,content_status,stock_count_status,stock_bytes_status,stock_text_status,lfs_status,metric_status`, then quality counters and `limitation_code` in §4.4 table order; (H08) source quantities/window fields in this section's order. Repeated already-owned names are referenced rather than reintroduced; expansion rejects any conflicting definition. The implementation commits the fully expanded `DAILY_FIELDS` tuple and an applicability map per record type. Any added field or changed meaning requires an explicit schema revision. Empty cells are accepted only where the applicability map and associated source/metric status explain them. No source-specific ad hoc columns are admitted during a run.

## 5. Pinned Git evidence and acquisition profiles

### 5.1. Pinned graph traversal

Resolve default ref to an OID internally, confirm repository identity, and issue all subsequent history queries against that Commit object. Request at least `oid`, `committedDate`, parent count/identifiers, `changedFilesIfAvailable`, `additions` and `deletions`. Parent IDs are temporary source evidence. GraphQL exposes these commit characteristics, but field availability does not establish a universal file-diff methodology. [S01]

Cursor progression is validated: `hasNextPage=true` requires a new nonempty cursor; repeated cursors, duplicate OIDs with conflicting data or unexpected null objects stop exact enumeration. Deduplicate OIDs in temporary graph sets. A complete day requires complete eligible graph enumeration, not a time-filtered list assumed to have monotonic timestamps.

A null repository is unavailable. An unresolved default ref requires explicit verified-empty handling; it cannot automatically become `(head=None, commits=0)`. Empty repositories produce complete zero flows and empty stock only after the source condition is established.

### 5.2. Complete tree traversal

The existing recursive tree call provides paths, modes, object types, OIDs and blob sizes. Sum sizes per blob entry. A complete response supports exact count and bytes without reading file contents. When `truncated=true`, discard any claim of exact totals and traverse nonrecursive subtrees with a bounded work queue. The API documents a recursive response limit of 100,000 entries or 7 MB. [S02]

Temporary tree visitation can reuse a subtree response by OID, but must expand it in every logical parent occurrence for path-based classification and file counts. Caching a repeated tree or blob does not mean deduplicating logical files. Unexpected missing sizes trigger per-object size lookup or an unknown-size denominator; they never become zero.

Modes distinguish ordinary/executable blob files, symlinks and gitlinks. Submodule content remains owned by its separate repository. The collector does not follow symlink targets, expand archives or download LFS payloads as part of size collection.

### 5.3. Commit file evidence and source caps

REST Get commit returns file-level status and line counts and can paginate large lists; its list is limited to 3,000 files for one commit. A dedicated paginator handles the object response's `files` array and repeats commit metadata consistently. It cannot reuse the existing top-level-list paginator unchanged. Exhausting Link pages does not prove completeness after an endpoint hard cap. [S03]

GitHub's Compare endpoint limits changed files for the comparison, so it is not a universal exact replacement for commit-file enumeration or full tree comparison. Its commit comparison can help a bounded graph optimization only when all relevant pagination and population checks succeed. [S04]

Every provider claim is validated against the declared profile. REST file statuses are retained only where they fit defined operations. A content-mode change not represented distinctly must not be relabeled as an exact `type_changed` count by guesswork. Copy detection absent from the source is unsupported, not a measured zero. Binary line-stat zero requires independent applicability evidence; an omitted patch does not prove binary content.

### 5.4. API and Git profile boundary

Use a named `api-v1` profile with fixed supported semantics, explicit caps and unknowns. Before admitting exact merge-first-parent measurements, qualify that the chosen API evidence is parent-consistent; a source aggregate that cannot prove that relationship is not an exact substitute. GraphQL aggregate line fields remain control evidence where compatible, rather than a silent replacement for classified detail.

If a production source cap blocks the required exactness for a real repository-day, there are two explicit choices: admit partial API evidence and a repairable limitation, or use an authorized bounded native-Git profile. The Git profile applies to the whole affected repository-day population across both channels, with a distinct `metric_profile`; do not fill a handful of API records from Git and assume the result has one identical rename/diff meaning.

The optional Git profile uses a declared Git version, `--diff-algorithm=myers`, `--no-indent-heuristic`, `--no-ext-diff`, `--no-textconv`, `--ignore-submodules=none` and NUL-delimited `-z` output. Clear inherited `GIT_EXTERNAL_DIFF`, disable global/system configuration and isolate attribute sources; apply the versioned profile's explicit attribute policy. Rename detection is `-M50%`, with an explicit rename-limit budget (for example `-l0` only within the repository-day work budget); copy detection is disabled by omitting `-C` and `--find-copies-harder` and setting `diff.renames` explicitly. With copy detection disabled, copied content is an addition under this profile rather than an observed zero for a separate exact-copy detector.

For every already enumerated eligible commit, run two explicit-pair comparisons with identical settings: `git diff-tree --no-commit-id -r -z --raw ... BEFORE AFTER` for modes/OIDs/status and `git diff-tree --no-commit-id -r -z --numstat ... BEFORE AFTER` for line counts. Replace `BEFORE` by an explicitly created empty tree for a root, its sole parent for ordinary commits, or parent index zero for a merge. Parse raw/numstat rename records as NUL-delimited byte sequences, never split paths on whitespace/newlines; reconcile records by full source/destination pair. Numstat `-` for a binary side is inapplicable line evidence. Membership enumeration still traverses **all** reachable commits: no `--first-parent` history flag is allowed. First-parent applies only to the merge's explicit comparison pair. The standard diff-tree interface supports these controls; exact profile arguments and environment are tested rather than inherited from runner defaults. [S05]

A bounded temporary object acquisition is deleted after processing. Persistent mirrors, network transport implementation and credentials are separate deployment choices if this fork is accepted. API-first operation remains useful and honest while that decision is pending.

## 6. Deterministic material classification

### 6.1. Independent dimensions

| Dimension | Examples and rules |
| --- | --- |
| `file_extension` | Lowercase normalized final suffix; known compound suffix such as `tar.gz` preserved by fixed rules; `none` for no suffix. |
| `file_format` | Specific normalized formats such as `python`, `markdown`, `json`, `csv`, `xlsx`, `docx`, `png`, `tar.gz`, `sqlite`, `pe`, `other` and `unknown`. Format never infers material function. |
| `language` | `Python`, `Markdown`, `JSON`, `SQL`, `Bash`, `none`, `unknown`; source language and material language remain separate contracts. |
| `material_type` | `implementation`, `tests`, `documentation`, `specification`, `research`, `knowledge`, `data`, `configuration`, `automation`, `build`, `assets`, `other`, `unknown`. |
| `material_origin` | `first_party`, `generated`, `vendored`, `imported`, `unknown`. A repository location alone does not prove first-party authorship. |
| `git_entry_kind` | `file`, `symlink`, `gitlink`; directory counts are repository stock controls. |
| `content_kind` | `text`, `binary`, `unknown`, `not_applicable`; not inferred solely from missing patch. |

A versioned format dictionary maps specific `file_format` values to broader `format_family` labels such as source text, structured text, office documents, images and archives. The family is a derivable dictionary attribute, not another stored dimension or joint-key coordinate. Thus `xlsx` and `docx` remain distinguishable while readers can group both into office documents.

Known extensionless filenames include Dockerfile, Makefile, LICENSE and appropriate dotfiles. `Dockerfile` can have a known format and automation/build role without a suffix. `.env.example` needs an explicit rule rather than being classified as an unknown `example` language. Ambiguous extensions can remain uncertain unless a declared deterministic rule or bounded content inspection resolves them.

### 6.2. Rule priority and ambiguity

Rules execute in a documented order: protected explicit repository-ID overrides, explicit known names/paths, generic functional directory rules, format/language mapping, then unknown. More specific functional rules take priority over broad document rules, so a research document under an explicitly recognized research area remains research. Each dimension resolves independently; matching a Markdown format does not automatically make its role documentation.

A rule has stable ID, priority, dimension assignment and bounded matcher. Conflicting same-priority assignments cause validation failure or explicit unknown, never nondeterministic first-match behavior. Rule versions and effective fingerprints travel with classified rows. Public rules cannot publish private source paths; repository-specific sensitive rules remain protected, with only their fingerprint admitted.

Classifier changes do not silently relabel old daily rows in a reader. Either a requested historical interval is rebuilt under the new version, or readers explicitly retain a version boundary. Classification `unknown` is useful evidence and does not mean the file was omitted.

### 6.3. Origin and automation limits

Origin is an exclusive operational partition with deterministic precedence: `generated > vendored > imported > explicitly first_party > unknown`. Thus a generated file inside a vendored area is classified as generated. A protected explicit override may establish origin evidence, but matching flags still resolve through this fixed precedence. The partition intentionally discards secondary origin tags; that information cannot be reconstructed from daily aggregates and is outside this finite model. The precedence is a reporting convention rather than a universal provenance claim.

Generated or imported material can still have substantive data value. Origin is an independent axis, not an exclusion switch. The default profile measures all tracked material and permits analytical filtering later. It does not label a file AI-generated, bot-authored or human-authored from its name or extension. Those claims require evidence outside this contract.

The observatory's own generated daily CSVs participate in its source history when its repository is observed. Classification marks that material as generated data, making feedback visible without inventing a special exclusion of the whole repository.

## 7. Complete collection and incremental reconstruction

### 7.1. One normal run

1. Create a unique attempt ID and operational start record. Freeze the target closed date and exclusive UTC cutoff.
2. Load the repository registry and protected checkpoints. Discover repositories through the entire authorized owner scan.
3. Validate discovery completion before marking old IDs absent. A scope-limited scan does not prove deletion.
4. For each repository, resolve identity and a canonical head, then pin source work.
5. Collect metadata, source language and current Traffic with endpoint-specific acquisition times.
6. Determine dirty closed days from graph change, newly elapsed dates, missing coverage and version changes.
7. Rebuild dirty flow groups completely and collect the admitted observed material stock for this run's target day.
8. Merge candidate family results into existing day partitions while preserving sound observations from other families and repositories.
9. Validate all changed partitions and stage the corresponding service facts.
10. Publish one coherent Git commit, push it successfully, then advance protected checkpoints to admitted coverage.
11. Persist terminal attempt outcome and remove disposable source evidence.

Repository work may fail independently. That isolation does not authorize publishing internally inconsistent rows or telling readers a partial population is complete.

### 7.2. Checkpoint contents

| Field | Purpose |
| --- | --- |
| `repository_id` | Stable checkpoint key. |
| `planning_head_oid` | Last fully enumerated pinned graph used to plan a published correction/invalidation set. Protected; it is not a claim that every affected date was repaired. |
| `source_revision` | Opaque public source-basis token paired with the protected planning input; reuse does not expose its OID. |
| `planned_cutoff_utc` | Last cutoff evaluated for graph membership/newly elapsed dates. This is a planning horizon, not completeness. |
| `flow_complete_through_utc` | Last contiguous closed-date boundary whose current-basis flow is complete; gaps remain explicit pending ranges. |
| `metric_profile`, `classifier_fingerprint`, `schema_version` | Compatibility of reusable facts. |
| `pending_ranges` | Compact incomplete/retry intervals; no per-file work ledger. |
| `published_commit` | Observatory commit confirming admitted data. This is the collector repository's publication revision, not a source repository OID list. |
| `last_success_at` | Operational recovery time. |

A checkpoint is small per repository. If lost, the collector reconstructs source facts; no quantitative observation becomes unrecoverable merely because service state disappeared. A large pending interval remains a range rather than thousands of individual work files. Advancing `planning_head_oid` requires complete graph-change planning and successful publication of every affected date's repaired facts or explicit invalidation. It never advances the completeness watermark across a pending gap. If graph enumeration itself is incomplete, retain the previous planning head, conservatively invalidate the affected candidate date scope and retry.

### 7.3. Dirty-day selection

For old and new pinned heads, define reachable OID sets `R_old` and `R_new`. Candidate changed graph membership is their symmetric difference. Each added or removed commit contributes its UTC committed date to the dirty-day set. Old-dated side histories introduced by merge therefore repair historical partitions rather than being attributed to the merge day.

The planner also adds newly closed dates, previously partial/missing days and requested method/classifier reprocessing ranges. It must handle unchanged head with a later cutoff: a reachable future-dated commit can become eligible without any graph movement. Neither unchanged head nor absence of today's push implies no collection work.

Graph timestamps are not assumed monotonic. Stopping at the first old head, at the first old date or after an arbitrary recent-day window does not prove that newly reachable side history has been fully found. A fast-forward optimization is valid only when it proves the relevant reachable-set difference under pinned inputs.

If the old OID is unavailable or the checkpoint is incompatible, enumerate the complete current graph and reconcile the union of current eligible dates and existing stored repository-day keys. Old-only activity groups are replaced with complete zero when source enumeration proves disappearance. If reconstruction of an invalidated day remains partial, retained old facts keep their old provenance but the repository row's `flow_currency=stale` and attempted-current fields identify the new target. Inability to establish the scope of graph change sets currency unknown over the conservative candidate interval. Public per-day currency is necessary; protected pending state alone is insufficient for readers.

### 7.4. Rebuild rather than add

For each dirty repository-day, enumerate all eligible current-reachable commits for that day, acquire their file evidence, classify transiently, form operation and directional quantity accumulators, and compute daily unique path sets. Replace that repository's flow rows and flow controls together.

A new contribution cannot simply be added to yesterday's stored aggregate: the same path may already have participated, a category may have changed, a prior commit may have vanished, or a rename may connect two existing paths. Exact deduplication needs the temporary full daily population. This is the explicit recomputation cost of avoiding a permanent per-file/per-commit database.

## 8. File operations, lines and byte measurements

### 8.1. Parent and event ownership

| Change population | Before state | After state | Channel |
| --- | --- | --- | --- |
| Root commit | Empty tree | Root tree | `non_merge` |
| Ordinary commit | Sole parent tree | Commit tree | `non_merge` |
| Merge commit | Explicit first-parent tree | Merge tree | `merge_first_parent` |

Every operation is counted once: destination tuple for added/modified/renamed/copied/type-changed, source tuple for deleted. A profile unable to determine the operation uses the unknown operation category with appropriate coverage.

A pure rename counts one rename, not an add plus delete. Copy counts are exact only under a declared copy-detection method. A rename across function or format boundaries can change stock composition without introducing content; that movement must not create spurious changed lines.

### 8.2. Directional quantities and bucket reconciliation

Additions belong to the destination classification. Removals belong to the source classification. The before blob size belongs to the source tuple and the after size to the destination tuple. Therefore a material-flow bucket may have zero operation occurrences but nonzero directional quantities. That is a valid statistical contribution, not a reason to create a second operation.

For example, a research Markdown file moved into an imported data area owns one rename in the destination bucket. If the rename also removes 20 old lines and adds 5 new lines, the removals contribute to the research bucket and the additions to the data bucket. Whole-repository totals reconcile; per-bucket net lines describe directional evidence rather than a forced destination-only allocation.

Daily uniqueness uses the operation-primary path only: destination for added, modified, renamed, copied and type-changed operations; source for deleted. A rename/copy never contributes its old and new endpoints as two participating paths. Each bucket forms a set of these primary paths for its own operation occurrences; directional-only quantities do not add primary paths or operations. Repository uniqueness is calculated independently over the union of operation-primary paths for the channel. The same primary path can occupy different classifications during a day, so bucket unique counts and daily counts remain nonadditive. Unknown operations use their one available primary path if its source semantics establish ownership; otherwise unique-path coverage is incomplete.

### 8.3. Size in bytes, KB and KiB

P0 size collection needs no rounded persistent KB field. Store exact byte sums and counts. Readers display decimal KB as `bytes / 1000` and binary KiB as `bytes / 1024`, with the unit label always visible. GitHub's reported repository size stays a separate source quantity.

Exact stock count and byte sum support a mean file size when both cover the same complete population. The aggregate does not retain per-file size listings, medians, percentiles or exact period-wide file identities; readers cannot reconstruct those quantities from count and sum. Min/max extensions are outside the current field contract.

A complete tree measures logical tracked file bytes: identical content at two paths contributes its size twice. This is appropriate for accumulated material volume, rather than object-store disk consumption. A symlink's blob contains the link target representation; its size is not the size of the linked object. An LFS-tracked file contributes pointer bytes unless a separate declared payload-size observation is available. The LFS pointer specification distinguishes its stored pointer content and declared payload size. [S06]

Before/after file-size sums are not text bytes added/deleted. Replacing a 100 KB binary with a different 100 KB binary has zero net size and substantial content change. Optional text churn bytes require full reliable diff content under declared encoding and newline rules. Optional character counts count Unicode code points under a specified decoder, not grapheme clusters, tokens or bytes.

### 8.4. Text stock and line-policy limits

If stock line counts are enabled, the profile states decoding, newline handling, final unterminated-line treatment, binary detection, maximum object size and unsupported encodings. Measuring all tree entries is necessary for an exact tree-wide line total; sampling a subset yields a measured subtotal with denominators. Mixed-content notebooks, office containers, PDFs and archives are not flattened into lines under the ordinary text-file profile. Their file bytes still count.

Neither all-commit churn nor the difference of two observed inventories is a productivity measure. A state delta requires two compatible pinned trees and separate comparison semantics. It is not created by subtracting unrelated delayed snapshots while ignoring their observation times and classification versions.

## 9. Safe partition replacement and publication

### 9.1. Family-owned replacements

A partition update targets `(repository_id, family)` rather than blindly rewriting the entire repository day's row set. Correcting historical flow must preserve the admitted stock, metadata, source-language and Traffic observations originally acquired for that partition. Backfill cannot replace them with today's state.

A new complete flow result replaces prior flow details and controls. A failed or partial retry against the **same proven graph-equivalent basis and metric/classifier profile** does not downgrade existing complete evidence; retain its acquisition and record the fresh failure. This preservation rule cannot make old graph facts current after a force-push, newly reachable history or methodology change. For each invalidated date that is not repaired, retain last-good amounts only as prior-revision evidence and publish `flow_currency=stale` with attempted source/profile/classifier/status/time. When equivalence is unprovable, use unknown currency. Complete old evidence is not complete current canonical evidence.

Dirty-day planning publishes a correction set containing every affected date: a date is either rebuilt, marked stale/unknown, or proven unaffected under the graph/method change. A subset may be repaired in one bounded run, but unresolved dirty dates must receive their visible per-day currency updates in the same commit before the planning checkpoint advances. Pending ranges also remain protected for resumption. No additional public index/framework is needed. Unaffected days preserve their original acquisition times and tokens; graph equivalence is proven transiently rather than relabeling historical observations with a new run.

The repository control row is assembled field by field from admitted families. Its provenance must not falsely refresh stock time, classifier or metric profile when only flow was repaired. Complete family-prefixed provenance is mandatory for this reason. A coherent publication can contain observed stock under its original basis and flow reconstructed under a later graph/profile; coherence means each family is honestly typed and currentness-qualified, not that every family shares one OID, acquisition time or classifier. Cross-family comparisons require compatible profiles and explicitly aligned snapshot bases.

### 9.2. Atomic local files and coherent Git publication

Write each candidate CSV to a temporary file in the same filesystem, flush/close it, validate its parsed contents, then use an atomic replacement operation. A crash before replacement leaves the prior canonical file intact. Strict schema validation happens before publication.

A multi-day correction is one logical publication: stage every changed day and its service evidence in one Git commit. Git gives consumers a coherent committed view even if several local files were staged. A crash before commit/push leaves the previous remote revision authoritative. Runtime work directories and protected state are never staged.

Before push, refresh the remote base. If another writer changed observations, recompute the bounded partition merges against that base and validate again; do not resolve CSV conflicts through blind text concatenation. Concurrency policy permits one publishing writer while bounded acquisition may remain sequential initially.

### 9.3. Checkpoint ordering

The required order is source acquisition, candidate calculation including all dirty-date invalidations, validation, coherent commit, successful push, then checkpoint advancement. If push succeeds and checkpoint write fails, the next run may repeat work. If checkpoint advances before push, the next run may skip data that users never received; that ordering is prohibited.

For degraded but valid output, publication still occurs before a nonzero terminal exit. Workflow control must allow the publication step to run after the collector signals degraded work, then fail or mark the job according to the final outcome. Throwing immediately on the first partial source would lose useful sound observations and their coverage facts.

### 9.4. Attempt journals avoid publication self-reference

Create an attempt-start record in the protected runtime journal before source work, and close it after publication succeeds or fails. When protected durable state is unavailable, explicitly acknowledge that abrupt-run recovery relies on the execution platform's records; public data cannot prove every abandoned attempt existed. A subsequent run can publish sanitized interrupted-attempt facts recovered from the journal.

The public monthly run table stores an opaque `publication_id` generated before staging, plus the attempted collection outcome, mode, start/end acquisition times and source coverage. Its admission in the remote Git commit proves that the staged publication became visible. It does not contain its own future Git commit SHA. The protected checkpoint records the actual published commit after push. Later operational evidence may reference that SHA; computing a commit that embeds its own final hash is neither required nor possible. Failed-push outcomes remain journaled and can be published by a later successful run, without mislabeling the failed candidate as current observations.

## 10. Historical reconstruction and canonical cutover

### 10.1. What backfill can admit

Backfill accepts explicit inclusive start and end dates, repository selection for an exceptional repair, and bounded work budgets. Normal discovery remains automatic. Reconstruction uses the current pinned canonical graph and the current declared classification/method profile. It does not claim that a historical observer saw the same graph at the time.

Reachable commit operations, lines and sizes can be reconstructed when source objects remain available. A tree at an explicit historical commit can be measured, but a commit timestamp alone does not prove it was the default-head state at a historical midnight. Such reconstructions must not be inserted as observed end-of-day stock. Historical stars, subscribers, descriptions, asynchronous source language bytes and expired Traffic cannot be invented from current values.

Backfill divides work into bounded date ranges and publishes complete progress. Re-running a range replaces the same repository-day family keys; it never creates a second same-day file or appends competing versions. Incomplete ranges remain in protected pending state and operational coverage.

### 10.2. Legacy data disposition

The final target has one canonical statistical owner. Existing `repository.csv`, `activity.csv`, `languages.csv` and Traffic observations are migrated where their exact recorded semantics are supportable. Their new fields remain unknown. A stored historical file count or language snapshot keeps its actual legacy observation time/basis; it is not upgraded to the new method by renaming columns.

Migration maps stable repository IDs first. Name-based paths are historical locators, not identity. Existing known changed-file sums retain their unknown-commit qualifier and legacy method profile; they are not relabeled as exact new file-operation totals. Historical partial traffic and rolling-window records retain their original windows and availability.

After validation and consumer-route cutover, the prior canonical tables are retired from active consumption in the same bounded migration. Git history retains their former versions. A permanent dual-write compatibility route is unnecessary. The precise migration is a later authorized implementation step; these research documents do not perform it.

## 11. Budgets, rate limits and operating outcomes

### 11.1. Bounded API economics

Measure work by pages, eligible commits, changed file records, tree entries and optional blob bytes. Use response rate headers and GraphQL cost/remaining/reset information; the commonly documented limit is not a universal constant for every token or installation. Primary and secondary rate limits have different signals. Retry-After and reset timing must be respected within the job's remaining budget. [S07][S08]

Retries are bounded and apply to transport failures and retryable server/backpressure conditions. Permission denial is not a generic retry case. A 403 must be interpreted using status, headers and safe error classification; it may represent authorization or throttling. Expired budgets leave repairable coverage and pending ranges, not a fabricated complete partition.

The first optimization is reusing proven unchanged facts and rebuilding only dirty days. The second is bounded in-run reuse of sizes/tree responses. Optional content metrics run after P0 evidence and stop when their own byte/time budget is exhausted. Request concurrency is introduced only after measuring the sequential workload; a fixed small cap is preferable to unconstrained parallel calls.

### 11.2. Observable outcomes

| Outcome | Meaning | Publication and exit behavior |
| --- | --- | --- |
| `complete` | Required available populations measured; optional omissions explicit | Publish validated changes and exit success. |
| `degraded` | Sound admitted evidence exists, but required families or coverage remain incomplete | Publish valid evidence and source statuses, then signal nonzero terminal result. |
| `failed` | Population discovery, core validation or publication cannot safely complete | Retain previous canonical publication; record failure where possible; exit nonzero. |
| `interrupted` | Attempt started without a terminal admission | Recover from publication/checkpoint comparison; do not assume completion. |

Expected platform/policy unavailability can be classified as an explicit optional limitation without turning every run into failure. Readiness is evaluated against the current required-family policy, not by checking whether arbitrary status strings begin with `error_`.

Service telemetry records run ID, mode, start/end, opaque publication ID, repository counts, request counts, safe limitation codes and family coverage. Actual publication commit references are retained through the ordering in §9.4. It excludes private URLs, paths, response bodies, content and credentials. Service partitioning keeps repeated recoverable attempt evidence, while quantitative day files retain the latest admitted canonical family facts.

## 12. File-by-file implementation contract

### 12.1. Existing implementation files

| File | Exact change responsibility |
| --- | --- |
| `scripts/collect.py` | Remain a thin entry point; propagate structured terminal outcome/exit code. |
| `scripts/backfill.py` | Add bounded date-range and repair argument parsing, then reuse the same acquisition and publication functions. |
| `scripts/observatory.py` | Keep owner discovery and existing family orchestration; add pinned input envelopes, per-family actual times, daily planner and typed result assembly; remove superseded direct canonical table writers at cutover. |
| `scripts/github_api.py` | Add response timestamps, header-aware bounded retry, strict payload checking, dedicated object-file pagination and pinned GraphQL querying. Preserve standard-library transport unless a concrete source requirement proves insufficient. |
| `.github/workflows/collect.yml` | Keep normal scheduled/public execution; stage `observations/` only, make state availability explicit, publish validated degraded output before terminal failure. Do not start workflows for development verification. |
| `.github/workflows/backfill.yml` | Expose bounded date inputs and resumption policy; apply the same safe publication logic. |
| `SCHEMA.md` | Become the concise authoritative contract for admitted daily types, field meanings, coverage and temporal basis. |
| `README.md`, `profiles/README.md` | Update consumer routes after cutover; keep metric prose in SCHEMA rather than duplicating it. |

### 12.2. New bounded source modules

| File | Functions/data responsibilities | Explicit boundary |
| --- | --- | --- |
| `scripts/history.py` | `resolve_pinned_history`, `iter_pinned_commits`, `find_dirty_days`, `group_eligible_commits`; transient OID/parent/date records | No CSV writes and no permanent commit ledger. |
| `scripts/materials.py` | `read_complete_tree`, `iter_commit_file_changes`, `accumulate_material_stock`, `accumulate_material_flow`; size lookups and coverage | No discovery, service-state ownership or analytical scores. |
| `scripts/classification.py` | `load_rules`, `classify_side`, `effective_fingerprint`; fixed independent vocabularies | Pure deterministic classification; no API calls. |
| `scripts/daily.py` | Field definitions, row validation, keys, `load_day`, `replace_family`, `validate_day`, `write_staged_day`, date-to-path selection | Canonical observation storage only; no source acquisition. |
| `scripts/state.py` | Protected checkpoint read/validate/write, pending ranges, publication/checkpoint comparison | Small service facts only; no per-path/per-commit cache or secondary metrics store. |
| `classification/rules.json` | Versioned public generic rules if externalization is useful | Private repository-specific patterns remain protected. |

These functions are module-level operations over simple records. Generic provider registries, plugin systems, multiple resolvers and manager classes add no demonstrated value. If initial code is small enough, related helpers may remain together; the responsibilities above, rather than file count itself, define the boundary.

### 12.3. Implementation sequence

| Stage | Concrete deliverable | Exit gate |
| --- | --- | --- |
| I01 | Daily row schema, field applicability and local validator | Hand-built complete/partial/empty fixtures validate and reject contradictions. |
| I02 | Pinned graph/time/status correction in existing client path | Changing-head, verified-empty and failed-source fixtures pass. |
| I03 | Complete tree count/bytes and joint classifier | Per-path bytes reconcile; ambiguous classification stays unknown. |
| I04 | Per-commit file profile and directional flow accumulation | Root, ordinary, merge, rename, binary and cap fixtures pass. |
| I05 | Dirty-day planning and protected checkpoints | Old-dated merge, rewrite and unchanged-head cutoff tests pass. |
| I06 | Atomic partition publication and endpoint-isolated Traffic | Retry and interrupted-publish fixtures preserve sound data. |
| I07 | Bounded historical reconstruction and legacy cutover | Exact migrated facts and unknown new fields reconcile; only one active canonical owner remains. |

Stages are realization boundaries, not seven parallel architectural subsystems. Each stage modifies only the files needed for its admitted contract. New analytics or presentation work waits for collection acceptance.

## 13. Local verification and acceptance gates

### 13.1. Meaningful fixture suites

| Suite | Cases and assertions |
| --- | --- |
| `tests/test_history.py` | Pinned head despite moving ref; cursor stall; duplicate OID consistency; empty versus null source; root and multiple-parent graph; old-dated merged side history; force-push removal; future-dated commit becomes eligible with unchanged head. |
| `tests/test_materials.py` | Multi-page commit files; cap and missing page; complete/truncated trees; duplicate blobs at several paths; symlink/gitlink; binary unknown patch; old/new size coverage; rename across material dimensions; unsupported copy/type semantics. |
| `tests/test_classification.py` | Extensionless/compound/dotfile names; Markdown research versus data; rule conflicts and priority; explicit unknown; stable effective fingerprint. |
| `tests/test_daily.py` | Unique row keys; type-specific required fields; zero versus missing; control/detail reconciliation; no time-summing stock or deduplicating path-days; cross-year selection; strict headers; interruption before atomic replace. |
| `tests/test_publication.py` | Multi-day staged correction; preservation of historical observed stock during flow repair; complete evidence survives failed retry; checkpoint never advances ahead of successful push; degraded valid evidence published before terminal failure. |
| `tests/test_github_api.py` | Retry-After/reset handling; permission denial; timeout; bad payload; dedicated object-file paginator; actual request times and bounded request budget. |

Small mocked source fixtures verify semantics locally; Git fixtures can use temporary local repositories without running hosted Actions. These suites test domain behavior, rather than duplicating implementation statements. No live scan of all private contents is necessary for initial correctness checks.

### 13.2. Required acceptance invariants

| Code | Invariant |
| --- | --- |
| AC01 | Every admitted date has one canonical whole-portfolio CSV, with no duplicate typed keys. |
| AC02 | Every observed repository has a control row; measured zero is supported by complete enumeration. |
| AC03 | Flow uses current pinned canonical reachability and UTC committed date; open-day activity is excluded. |
| AC04 | Source snapshots carry their actual observation times and are never asserted to be exact previous-midnight state. |
| AC05 | File bytes are exact per tracked blob path when tree coverage is complete; KB is a derived display. |
| AC06 | Operation occurrences are owned once; directional removals/additions use source/destination classifications. |
| AC07 | Material populations reconcile to repository controls for compatible metrics; unique counts retain nonadditive status. |
| AC08 | Merge-first-parent evidence remains separate from ordinary/root evidence. |
| AC09 | Missing source populations, binary inapplicability and unsupported capabilities never become fabricated zeros. |
| AC10 | Dirty-day rebuilding handles merges, history rewrites, elapsed cutoffs and method changes. |
| AC11 | Backfill repairs flow without fabricating historical metadata, stock, languages or expired Traffic. |
| AC12 | Source paths, contents, patches and raw source OIDs never enter tracked outputs or service logs. |
| AC13 | Complete same-basis evidence survives failed retries; invalidated prior-basis facts are visibly stale/unknown, with attempted revision and pending repair scope. |
| AC14 | Canonical publication is coherent and checkpoint advancement follows successful push. |
| AC15 | Legacy cutover leaves one active canonical statistical owner and no dual-write compatibility system. |

Completion means these invariants hold for the admitted source profiles and the known repository/material variation. Unavailable source capabilities remain explicit limitations with a bounded repair or policy decision. They do not justify inventing exact facts or starting an unrelated infrastructure expansion.

## 14. External technical sources

- **S01 — GitHub GraphQL Commit.** The Commit object exposes immutable OID, committed date, parent connection, additions, deletions and optional changed-file counts used in pinned graph acquisition: <https://docs.github.com/en/graphql/reference/commits#commit>.
- **S02 — GitHub REST Get a tree.** Tree entries carry object metadata, and recursive responses can be truncated at the documented entry/size limits; this supports per-path byte collection and explicit complete traversal: <https://docs.github.com/en/rest/git/trees#get-a-tree>.
- **S03 — GitHub REST Get a commit.** File pagination and the documented 3,000-file limit require a dedicated paginator and a completeness test beyond apparent final-page success: <https://docs.github.com/en/rest/commits/commits#get-a-commit>.
- **S04 — GitHub REST Compare two commits.** Comparison pagination and changed-file limits prevent treating one compare response as an unrestricted exact file ledger: <https://docs.github.com/en/rest/commits/commits#compare-two-commits>.
- **S05 — Git diff-tree.** Explicit parents, root handling, rename/copy behavior, numstat and machine-oriented output permit a qualified deterministic native-Git profile: <https://git-scm.com/docs/git-diff-tree>.
- **S06 — Git LFS pointer specification.** Pointer contents and declared object size are distinct from downloading or measuring the payload: <https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md>.
- **S07 — GitHub REST rate limits.** Primary and secondary limits and response signals require token-specific bounded request handling: <https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api>.
- **S08 — GitHub REST best practices.** Retry guidance supports honoring Retry-After/rate-reset responses and bounded backoff rather than retrying all permission failures: <https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api>.

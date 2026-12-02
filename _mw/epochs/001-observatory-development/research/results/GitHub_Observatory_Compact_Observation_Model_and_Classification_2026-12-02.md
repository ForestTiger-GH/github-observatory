# GitHub Observatory — Compact Observation Model and Functional Classification

**Date** 2026-12-02 · **Evaluated ref** `2900d6ed` · **Subject** Daily quantitative observations, material measurement, portfolio classification and collection architecture · **Status** Research and proposed target

The recommended unit of storage is a value identified by a UTC partition date, a stable GitHub repository ID, a named metric and the dimensions applicable to that metric. Each observed day should have one canonical CSV. A small number of scope controls make empty, incomplete and unavailable populations interpretable. Descriptive repository metadata and the owner's portfolio taxonomy have independent lifecycles.

The research verifies the current archive, tests the proposed shape against sparse history and denser workloads, and recovers the owner's portfolio groupings. The target uses one active format and one set of measurement definitions. Implementation and historical conversion require a subsequent change. The existing archive contains enough evidence to qualify migration of historical totals and Traffic. It contains no production samples of the new detailed material stock or flow.

## Contents

1. **Target decisions and evidence** — boundaries, current corpus and conflicting proposals.
2. **Identity, time and the daily contract** — observation grain, CSV fields, metadata and source clocks.
3. **Primary metrics and measurement** — state, file stocks, Git events, text and audience.
4. **Coverage and valid aggregation** — zeros, partial results, revisions and example queries.
5. **Material rules and portfolio taxonomy** — ownership, precedence, membership and analytical views.
6. **Collector and publication design** — code responsibilities, recovery, bounded work and validation.
7. **Storage experiment and historical conversion** — physical costs, fact preservation and cutover.
8. **Implementation sequence and acceptance** — required evidence and stopping conditions.
9. **External sources** — source behavior and platform limits.

## 1. Target decisions and evidence

| Decision | Recommended target | Reason |
| --- | --- | --- |
| D1 | One long-form daily statistics CSV spanning the observed portfolio | Metric names and joint coordinates express the measurement directly. New quantities ordinarily extend the metric catalog. |
| D2 | Retain a short, explicit measure catalog and independently scoped coverage | A metric has a unit, eligible population, event or snapshot basis, allowed axes and legal aggregations. A reader can compute a strict answer with no knowledge of collector internals. |
| D3 | Store exhaustive joint material buckets and independent scalar facts | Repository totals usually derive from exhaustive, disjoint buckets. Distinct paths, commit membership, independent provider counts and legacy totals with missing detail have their own justified scalar grain. |
| D4 | Keep repository descriptions and curated portfolio membership outside the daily measurement file | A changed description or owner-assigned sector has a different lifecycle from Git and Traffic evidence. Discovery remains automatic. |
| D5 | Preserve source semantics and remove public protocol versioning | A single current schema, rule set and measurement contract replace the old format in one cutover. Factual distinctions such as merge attribution, clock quality and missing coverage remain visible. |
| D6 | Restore reliable measurement before building analytical products | Establish a small semantic read contract for testing and later reuse. Rankings, figures and report layouts follow once collection and migration meet their acceptance criteria. |

### 1.1 What the archive establishes

The December 2 cutover state on `main` contains **355 daily files, 31,994 data rows and 7,707,327 bytes**. The first and last partitions are 2021-03-05 and 2026-11-30. Of the 355 day controls, 71 record complete discovery and 284 have no contemporaneous discovery observation. This range therefore represents available partitions derived from multiple acquisition routes. A retrospective partition supports only the measures it actually contains.

| Evidence | Count | Interpretation |
| --- | ---: | --- |
| E1 · Headers | 103 columns in every file | 9.63% of data cells are populated across the archive. |
| E2 · Source stock evidence | 2,200 stock totals and 2,200 metadata rows | Observed file-count and head-count quantities exist. Exact material bytes and joint histories remain unmeasured in these partitions. |
| E3 · Legacy activity | 709 rows | Distinct legacy measures with partial coverage or unverified agreement with the current canonical census. |
| E4 · Detailed current-method measurements | 0 rows of `history`, `flow_total`, `material_flow` or `material_stock` | Implementation is present and the archive lacks a production trace of those outputs at this state. |
| E5 · Coverage rows | 6,600 | Three kinds in the archive, each with 2,200 rows. File count and reachable count were measured. Stock byte coverage was not observed. |
| E6 · Dated Traffic | 5,286 view or clone bucket pairs | 4,407 explicitly contain zero for both count and uniques. Omitted buckets have a different meaning. |
| E7 · Local validation | 91 unit tests and whole-archive schema validation passed | Establishes behavior covered by local checks. Production measurement and post-cutover publication still require evidence. |

The November 30 file has 449 data rows, 102,626 bytes and 4,522 populated cells. Its recorded run began on December 1 at 18:18:40 UTC. The December 1 caption of the old publication used its execution date. The acquisition explicitly targeted November 30. A December 1 statistical partition is absent in the evaluated ref. Public execution evidence showed the December 1 scheduled run arriving well after the configured hour. It does not establish a cause for the December 1 partition gap. Treat the gap according to recoverable source evidence.

### 1.2 Proposals that survive changes in physical layout

| Topic | Retain | Retire or revise |
| --- | --- | --- |
| Identity | Stable GitHub ID, automatic discovery, independent meaning of repository creation and first reachable commit | Manually maintained observation roster and labels used as join keys |
| Daily product | Single portfolio partition, event dates and acquisition clocks, family-owned replacement | Wide union of physical record types, repeated compatibility fields and operational attempt records |
| History | Pinned default-head graph, two change channels, whole-scope replacement and retraction on verified change | Treating a count or branch name as history identity, merging history methods under one time series |
| Materials | Joint tuples and directional endpoint attribution | Independent marginal tables, blanket role or origin inference from filename or repository sector |
| Portfolio | Owner-confirmed seven sectors, distinct overlapping cohorts, qualified material views | Earlier visualization inventory's six-sector grouping and its broad Others assignments |
| Readers | Missingness-aware query contracts, derived calculations | Layout-specific `record_type` queries serving as the analytics API |

Several prior December design choices were appropriate to the then-active wide format. In particular, exact six-type and later multi-type layouts, profile fields, run rows and duplicated controls can be retired while their evidence requirements remain. Earlier filesystem routes and collector descriptions mostly characterize their period. The owner's October semantic portfolio decisions retain their force. One practical consequence is that Compass stays in Trading, the current Lepilot stays in Platforms, and LEPILOT_old stays in Trading. Treating them all according to name similarity would materially change the reported portfolio.

## 2. Identity, time and the daily contract

### 2.1 Coordinate and authority model

The logical key is `(partition_date, repository_id, metric, applicable_dimensions)`. `partition_date` is implicit in `observations/daily/YYYY/YYYY-MM-DD.csv` and becomes an explicit UTC date when files are read together. A positive decimal GitHub repository ID identifies the subject across renames. A repository label is a human-readable snapshot. Discovery controls can represent the whole authenticated owner scope and have a blank repository ID. The fixed collector configuration identifies the owner. A successful discovery establishes the credential-visible cohort within that scope. A failed or partial discovery does not establish its complement.

| Time code | Meaning | Admission rule |
| --- | --- | --- |
| T1 · Event day | UTC committer date within the pinned reachable graph | Use the half-open UTC day interval. Repository creation is a separate GitHub fact, and imported Git can contain earlier event dates. |
| T2 · Git stock | Default head or verified empty state selected during the run | Clock the selected head or empty result. Read the pinned tree and related counts against that selection. |
| T3 · Provider stock | Repository metadata counters and GitHub Linguist snapshot | Clock the validated source response. Different independent sources may have different acquisition times. |
| T4 · Dated Traffic | UTC day on GitHub view or clone bucket | Partition by returned bucket date. Record the later time at which it was observed. |
| T5 · Top Traffic | Source-reported rolling list received during that run | Partition by normal run target. Use actual response time and record exact source window boundaries only if evidenced. |
| T6 · Discovery | Owner scan associated with a normal target | Clock successful enumeration. Denominator follows complete enumeration. |
| T7 · Historical proxy | Time of the documented legacy run start | Preserve a known proxy with its label. An unestablished acquisition time stays blank. |

At startup, scheduled and manual daily collection freeze the latest fully closed UTC date. A January 5 run can place a Git snapshot acquired on January 5 into the January 4 partition. That value describes the observed head on January 5. A backfill on January 10 can restate January 4 event-day quantities and still-retained Traffic buckets. It cannot supply a missing snapshot of the head, account, languages or rolling list as observed on January 5. In particular, a later head coupled with a committer-date cutoff cannot reconstruct the historical default head reliably.

### 2.2 Recommended CSV header

The attachment proposed 15 fields. The target has **19 columns**. Independent generation is needed to distinguish first-party generated material from vendored or imported generated material. Two optional source window boundaries and a time-quality field keep known temporal evidence interpretable. Event-day bounds follow automatically from the partition. Most fields are inapplicable to most metrics and stay empty.

```csv
repository_id,repository,metric,language,extension,format,material_type,origin,generation,git_kind,content_kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis
```

| Field or group | Rule |
| --- | --- |
| `repository_id`, `repository` | Stable ID plus qualified observed label. Use the same daily label across rows for an ID when one is known. Display fallback joins by ID. The label is outside the key. It may be sparse on detail rows if the materialized CSV profile proves a benefit and label resolution remains deterministic. |
| `metric` | Stable descriptive token. Its definition owns the unit, grain, coverage, time semantics and legal reducers. Reserve `coverage.*` for the small set of statistical controls. |
| `language`, `extension`, `format`, `material_type`, `origin`, `generation`, `git_kind`, `content_kind` | Joint dimensions for file-level quantities. An applicable dimension always carries a bounded value, including explicit `none`, `other` or `unknown` when their definitions apply. GitHub Linguist dimensions use the provider's language label under its own metric. |
| `channel` | `non_merge` or `merge_first_parent` for change metrics. For commit census use the same channel labels for counts of the respective parent-count class, with merge meaning only the census class. |
| `item` | Source-specific, validated referrer or public repository path for item metrics. Exactly one type is defined by the metric. |
| `value`, `status` | Exact decimal integer when supported. Blank expresses missing evidence. Status is required for a control. Material and item detail may inherit status and clocks from exactly one declared enclosing control when they are identical. A standalone scalar carries its own status and, when established, its own clock. |
| `observed_at`, `time_basis` | UTC source observation instant or labeled legacy proxy. Define `source_observation` and `run_start_proxy` as clock categories. A blank time has no inferred replacement. |
| `window_start_utc`, `window_end_utc` | Both blank or both evidenced, ordered source bounds. Repeat only on independent controls as required. A rolling 14-day basis is part of the metric definition even if actual endpoints remain unverified. |

Use UTF-8, LF record termination, standard CSV quoting and stable sort order. Enforce unique logical keys, semantic field applicability and exact integer parsing. The reader understands a row with no material coordinates by its metric contract. A joint tuple with an unknown component remains a detail row. The schema must reject a partially populated tuple. Derived aggregation and future exports add their own dates explicitly. A missing day file conveys no evidence by itself.

For example, one repo's day could establish an exhaustive three-file tree but measure text for only two files. The following omits irrelevant columns and shows hypothetical facts. Both assigned Python buckets contribute to repository count. Code and tests remain independently queryable across time.

| Metric | Language | Material role | Value | Status |
| --- | --- | --- | ---: | --- |
| `coverage.stock_files_detail` | | | 3 | complete |
| `files_present` | Python | implementation | 1 | complete |
| `files_present` | Python | tests | 1 | complete |
| `files_present` | Markdown | research | 1 | complete |
| `coverage.stock_text` | | | 2 | partial |
| `text_lines_present` | Python | implementation | 16 | complete |
| `text_lines_present` | Python | tests | 12 | complete |

The total file count is exactly 3. Text in the two measured buckets contributes 28 known lines. The exact repository-wide line count is missing. The common partial text control prevents a sum of measured rows from being interpreted as complete coverage.

Historical fallback is an intentional exception for **an existing measured fact with no historical detail**, such as `files_present` on November 30. The same metric can have a scalar measurement on this grain. A separate detail coverage contract must mark the vector unobserved, with no overlapping scalar and full vector in a normal acquisition. The reader selects one source grain per query. A normal complete vector supplies its additive total by reduction. If an independently measured exact total accompanies a partial vector, use the scalar for the total, the partial vector for the material query and their respective coverage. This is a finite source case. Flat compaction is insufficient if it erases the difference.

### 2.3 Descriptive metadata

Keep one small `metadata/repositories.csv` keyed by ID for latest observed repository and owner labels, description, creation time, visibility, archive and fork flags, and descriptive observation time. Acquire mutable metadata from validated source payloads independently of chart configuration. Only admitted source fields may update the file. Refresh it for substantive changes and new IDs. Here the recorded time is the time of the retained descriptive state, so an unchanged refresh can preserve the bytes. A failed discovery never deletes a prior description. Discovery visibility and current portfolio presence must come from the appropriate scan.

The baseline has 2,200 daily metadata rows across 35 IDs. Selecting the described fields yields 35 initial states and 11 observed substantive changes. The compact target keeps the last independently observed state per ID. Earlier descriptive observations remain recoverable in the preserved Git tree. New histories requiring date-specific descriptive state would need an expressly defined as-observed metadata history. Latest visibility cannot substitute for historic visibility or license past disclosure. The existing path and referrer admission evidence is assessed at its observation.

## 3. Primary metrics and measurement

### 3.1 Metric catalog

| Codes or names | Unit and grain | Source and reducer |
| --- | --- | --- |
| `repository_present` | Boolean encoded as 0 or 1, repo × admitted owner scan | Pure discovery. Sum present memberships only within the fixed complete cohort. Explicit absence requires a comparable scan. |
| `github_repository_size_kb`, `stars`, `forks`, `subscribers` | GitHub reported storage in kB and integer stock counts, repo snapshot | Select a whole source payload at one acquisition. Use the provider’s subscriber count for watchers. GitHub’s historical `watchers_count` field denotes stars. [S1] |
| `reachable_commits` | Distinct reachable commits at the pinned head, repo snapshot | Stock. A head can already include open-day or future-stamped commits whose event buckets are not closed. |
| `files_present`, `file_bytes_present` | Tracked blob path count and exact stored blob bytes, joint material tuple | Aggregate disjoint tuples at one pinned tree. Identical blobs at separate paths contribute for each tracked path. |
| `directories_present` | Count of tracked trees excluding the root, repo snapshot | Scalar. A directory can contain several material roles and has no implicit single role. |
| `symlinks_present`, `gitlinks_present` | Logical link blobs and submodule references | A symlink blob contributes to the file count. A gitlink is a separate reference and contributes no nested stock or blob bytes. Derive symlink count from complete file tuples where possible. |
| `text_lines_present`, `text_characters_present` | LF logical lines and decoded Unicode code points, joint material tuple | Measure eligible observed text at the selected tree. Empty text is zero; text eligibility can be unknown. |
| `lfs_declared_payload_bytes_present` | Sum of declared payload byte sizes at tracked LFS pointer paths | Optional bounded stock. Stored file bytes still contain the pointer's actual blob length. A declaration gives no evidence that the remote payload is available. [S5] |
| `github_language_bytes` | Provider bytes by reported language, repo snapshot | Linguist source series. It filters several material classes, honors overrides and can lag the pinned head. It is an independent measure of provider-selected content. [S1, S2] |
| `commits` | Distinct reachable Git object count, repo × event day × channel | Compare selected parent count. Sum the two disjoint classes for a total of canonical commits, or use an independently measured scalar if its scope warrants it. |
| `files_added`, `files_modified`, `files_deleted`, `files_renamed`, `files_copied`, `files_type_changed`, `files_unknown`, `file_change_occurrences` | File operation occurrences, repo × event day × channel × joint tuple | One primary operation per occurrence. Occurrence total is derived from complete disjoint operation counts, or retained independently when the terminal operation class is unresolved. |
| `unique_changed_paths` | Distinct primary paths, repo × event day × channel | Scalar exact at the declared grain. A period sum is path-days. An exact cross-channel or period union requires separate evidence or transient replay. |
| `file_bytes_before`, `file_bytes_after` | Gross endpoint blob bytes over occurrences, joint tuple by side | Assign old/new endpoints independently and sum each direction. The same blob can contribute across repeated occurrences. |
| `lines_added`, `lines_deleted`, `characters_added`, `characters_deleted`, `text_bytes_added`, `text_bytes_deleted` | Changed LF lines, Unicode code points and UTF-8 bytes in changed line segments | Text flow by side, day and channel. Use the same edit plan for all three units in the canonical text metric family. |
| `views`, `unique_views`, `clones`, `unique_clones` | GitHub count and unique count, repo × returned closed UTC bucket | Sum raw counts over comparable disjoint buckets. Unique measures keep their original grain. [S3, S4] |
| `referrer_views`, `referrer_unique_views`, `path_views`, `path_unique_views`, optionally `referrer_rank` and `path_rank` when observed | Count, unique count, optional source position, repo × rolling observation × item | One validated public list per kind. Keep items and associated counts together. Absence from the returned top list has indeterminate underlying count. [S3, S4] |

The contract uses text statistics as quantitative descriptions of material changes. It supports later analysis of research, implementation, data and their development. Gross textual volume is insufficient to evaluate effort or impact. A reformatting, file move or generated table may change a volume strongly. Format, role, origin, generation and change operation give downstream analysts ways to interpret that variation.

Do not turn every plausible future slice into a collected metric. Commit touches by language or role are genuine nonadditive measures. If commissioned, count distinct commit IDs per requested cell during replay and mark the metric as a touch cardinality. A commit can reach both Python tests and Markdown documentation. Marginal sums can exceed the exact commit census. Size distributions need explicit bins and a use case. Releases, Actions, issues and PRs have independent entities, time semantics and acquisition costs, so they remain later studies or separately admitted scope.

### 3.2 Pin and measure Git history

The repository's observed default head determines the reachable union at acquisition. Enumerate and deduplicate its complete ancestor graph and classify commits using parent count. The normal channel compares a root to the empty tree and a one-parent commit to that parent. The merge channel compares a multi-parent commit against its first parent. A merge's introduction of previously counted branch changes is a valid integration measure. Adding both channels as if they were disjoint units of material production yields inflated change volume. Merge channel values need their own label in reads and figures. A source statistic that excludes merges answers another question. [S6, S7, S8]

Use pinned REST or GraphQL evidence for identity, graph and economical tree access. Validate response identity and expected counts when available. REST recursive trees are subject to entry and payload limits. Expand truncated trees through subtree traversal or a bounded exact Git read. Treat capped or incomplete enumeration as partial even when the last response is successful. GitHub's JSON single-commit listing can cap at 3,000 files, and Compare exposes a shorter changed-file list. Neither cap establishes the complete changed set. Native Git fallback should be bounded, read-only and use temporary object access under controlled diff settings. [S9, S10]

| Case | Canonical treatment |
| --- | --- |
| G1 · Add or delete | Classify the available endpoint. Charge operation and corresponding direction once. Model the missing endpoint as absent. |
| G2 · Modify and mode change | Attribute the operation to the destination and file bytes or edited text by direction. Executable-bit or other mode-only changes carry zero relevant text movement when proven. |
| G3 · Rename | Detect using a declared threshold and resource bound. Allocate the operation to the destination, old volumes to the source tuple and new volumes to the destination tuple. Identical content moves with zero text edits. |
| G4 · Copy | Detect under one declared policy if adopted. A recognized identical copy adds a tracked path; edit-plan measurement compares its selected source and destination, while stock reflects the new path. When the source route cannot distinguish copy from addition, qualify operation evidence or use the canonical detector. |
| G5 · Type change | Count one operation where the pinned comparison establishes it. Evaluate side-specific eligibility and units. Do not fetch a symlink target or traverse a submodule in order to measure the containing repository. |
| G6 · Unrecognized operation | Keep the unknown occurrence or mark operation coverage partial, depending on whether the operation itself was established. |
| G7 · Distinct paths | Primary path is the destination except on deletion. Count it once at repo/day/channel grain. An optional labeled distinct-path measure, if later adopted, is nonadditive across labels. |

Use one approved operation detection policy in the final collector. Compare exact API and native fixture results before admitting either as equivalent evidence. Existing native copy handling and provider status labels differ in expressiveness. Selecting a source backend must never silently change the metric. Set caps for rename/copy detection and carry the affected coverage when capped. Git exposes NUL-terminated paths and old/new endpoints for robust machine parsing. Do not normalize distinct Git paths into the same key. [S7]

### 3.3 Define text precisely

Adopt strict UTF-8 text with a stated binary and special-entry policy as the first finishable measurement scope. Store exact raw blob bytes separately. Use LF-delimited logical segments including the delimiter where present. Establish expected handling of CRLF, missing final newline, UTF-8 BOM, invalid UTF-8, files containing a NUL and LFS pointers in conformance fixtures. A simple initial policy is to preserve byte and code point content literally for valid UTF-8, including CR and BOM, and to label excluded or unreadable cases explicitly. For example, an empty text has zero LF lines; a nonempty file without a final newline still has a final logical line. A CRLF-to-LF change is observable under this policy. The project can later add an explicitly defined normalized product if warranted.

Compute a deterministic line edit plan from paired eligible endpoints. Count removed/inserted segments, then sum their Unicode code points and UTF-8 bytes. For a single line without final newline, `café` to `cafés` at this grain contributes one deleted and one added line, 4 deleted and 5 added code points, and 5 deleted and 6 added bytes. These are volumes of changed line segments. They do not measure keystrokes or a minimal character edit distance. A native Git patch or a provider line count can replace this evidence only if the implementation proves it follows the adopted definition for that input. Bound production CPU per blob and pair, total bytes and wall time. Oversized pairs or missing endpoints leave the affected measurements partial or unobserved. Keep independently available operation and exact endpoint bytes.

Content kind records operational evidence about the endpoint. A content detector can recognize binary as inapplicable for UTF-8 text metrics. Unreadable content leaves eligibility unknown. A filename hint or Git diff display choice is insufficient to claim verified endpoint text. A confirmed text-to-binary type transition may still allow the old eligible side to be measured with its own coverage. Validate the text-family implementation before making default collection promises.

### 3.4 Traffic and public disclosure

Daily views and clones are independently available in a bounded GitHub window. Parse and validate the entire returned list before admitting rows from it. Check distinct aligned dates, numeric values and `uniques <= count`. An explicit zero remains zero. Omission, window expiry and forbidden access do not erase an independently admitted earlier value. A newer valid dated response may revise the bucket as a unit. Retain the newest valid admitted evidence within the recoverable range. Exclude open-day daily buckets. GitHub documents 14-day daily/weekly queries and separate top-ten lists, with update cadence varying by family. [S3, S4]

Each public rolling list is one source snapshot. Take and replace it atomically, retaining exact boundaries when known. A response labeled as a last-14-days list does not establish midnight endpoints or exclusion of the current open day. Empty proved lists and empty unverified legacy responses remain distinct. A whole list may be complete for the endpoint while deliberately omitting everything below its top-ten selection. Admit only valid repository-owned navigation paths from the public observation and approved public referrer labels. Check visibility at collection and again before admission if required by the source race. Private navigation and private referral items remain suppressed. Aggregate private views and clones follow the existing publication boundary. Path titles are descriptive provider material. Their historical copies can be left in Git unless a later presentation needs them.

## 4. Coverage and valid aggregation

### 4.1 Value truth and scope closure

`complete` means the declared value and its measurement population are established. `partial` permits a sum of measured observations under a defined scope, with the missing part disclosed. `unavailable` means an attempted applicable observation could not be obtained. `not_observed` includes work that was never attempted or was deliberately deferred. `not_applicable` marks a scope outside the measure's population. The last three statuses have blank numeric cells on facts. A partial fact can have an exact known subtotal, including a zero measured subset when its scope is disclosed. A guessed zero is invalid.

Coverage is associated with the smallest **reused population** whose missingness could change a quantitative answer. It is an evidence control in the same CSV and uses the same key machinery. Each control token has a declared unit or a status-only definition. Such controls are finite and may be consolidated where several metrics have exactly the same scope. Independent dimensions such as channel and, when needed, old versus new eligibility still require independent coverage.

| Control scope | Enclosing question | When independent |
| --- | --- | --- |
| `coverage.discovery` | Did the run establish the owner-visible denominator? | One owner-level scope. Retain the observed cohort size when established. |
| `coverage.stock_tree`, `coverage.stock_files_detail` | Is the tracked tree enumerated? Are file counts supported jointly? | A historical scalar can be exact with no joint detail. |
| `coverage.stock_bytes`, `coverage.stock_text` | Were size and eligible text measurements supported? | A failed decode leaves exact file bytes intact. |
| `coverage.history`, `coverage.flow_operations`, `coverage.flow_paths` | Is the census, operation population or distinct path set verified? | Channel coverage does not follow from knowledge of commit count. |
| `coverage.flow_before`, `coverage.flow_after`, `coverage.flow_text_removed`, `coverage.flow_text_inserted` | Is side-specific endpoint or text coverage established? | A missing old blob can leave the destination evidence intact. Shared controls are valid only when both sides support the same status and eligible population. |
| `coverage.github_languages`, `coverage.traffic_views`, `coverage.traffic_clones`, `coverage.traffic_paths`, `coverage.traffic_referrers` | Was the declared provider response or bucket actually admitted? | A complete empty list is distinguishable from unavailable, unverified or suppressed coverage. Count/unique rows can carry their own common status for scalar buckets if no separate control is needed. |

Use shared controls for the ordinary homogeneous case and attach exceptions only where they change valid reads. Prefer one cardinality useful for interpretation, such as admitted list size or measured eligible items, per control. If a surviving documented partial needs both measured and expected counts, use named companion controls in that scope. Unknown denominators remain blank. Avoid copying `attempted`, duration, request counts and issue details into observations. An exact completed aggregate can coexist with less complete eligible classifications. For example, 3 tracked files, 1 classified as Python and 2 as unknown support an exact total of 3 and an exact count of 1 **assigned** to Python. The underlying Python count remains uncertain. A query must distinguish the assigned category count from a claim of exhaustive semantic classification.

For absence to become zero, the requested population must be applicable and closed under a measured exhaustive partition. File buckets with no assigned Rust can therefore be zero for assigned Rust under an exhaustive partition. A GitHub top list missing a referrer cannot prove zero views from it. A known complete zero-commit channel can produce zero file operations under the canonical policy. Failed tree or calendar coverage cannot.

### 4.2 Read the expected population before its facts

The current strict reader in `scripts/daily.py` iterates rows that exist. A local fixture with two present days for one repository, seven complete commits on day one and no history control on day two, returns 7 in strict mode. It is a known subtotal. The same issue means one unavailable source can disappear from a cross-repository calculation. For snapshots, choosing a date after filtering detail can also select an older observation simply because a language was absent from the valid latest partition.

| Rule | Required behavior |
| --- | --- |
| A1 · Select universe | Expand the requested days and repository scope from the query and relevant admitted discovery. Explicit repo queries can be meaningful even where owner-wide cohort membership is unobserved. Keep dates with zero fact rows in the expected population. |
| A2 · Check applicability and coverage | Join the relevant supported measures and controls before reducing. If an applicable item is missing, strict mode reports an incomplete answer. Subtotal mode reports measured value and known covered scope. A wholly unmeasured result has no numeric subtotal. |
| A3 · Choose a coherent stock | For a synchronized comparison select the same partition and a whole applicable source snapshot per repo before detail filtering. Offer an explicitly named latest-per-repo view only when the question permits mixed acquisition ages. |
| A4 · Apply legal reducer | Sum additive values across disjoint scopes. For stocks select first, last or as-of at the appropriate time and coverage; for distinct paths allow path-days; for uniques or top lists keep original grain. |
| A5 · Join classification | Join repository groups by stable ID after identifying observations and relevant scope. An unmatched ID is pending. An overlapping cohort comparison has an explicitly set-valued denominator. |
| A6 · Surface condition | Carry sufficient date, coverage and scope information to interpret the number. Ordinary output types need only exact value, known subtotal, or missing, with enough expected/measured scope to explain the result. |

Examples:

- Two repositories in a report group have complete `lines_added = 8` and no flow control, respectively. Return no exact group result. The known subtotal is 8 over one of two expected repositories.
- Two view buckets have `views/unique_views` of 7/4 and 5/3. They support 12 views and per-day unique values of 4 and 3. Seven would be a sum of daily unique appearances. Period-unique people remain unknown.
- A primary path is touched in three non-merge commits, with two distinct material labels over the day. There are three occurrences and one daily distinct primary path. Adding per-label distinct counts, if they were collected, would not reproduce that one.
- A December 5 merge makes two commits stamped December 2 reachable. Update the two canonical December 2 non-merge contributions, and count the December 5 merge in its own bucket. A subsequent verified rewrite may retract both dated contributions. If their replacements are deferred, leave current material coverage pending and keep previous evidence in Git.
- A clean rename from `research/plan.md` to `docs/plan.md` can move a file between stock roles, represent one rename attributed to the destination and show zero text churn. Stock change, occurrence count and work volume answer different questions.

## 5. Material rules and portfolio taxonomy

### 5.1 Rule files and their authority

There are two distinct classification subjects. **Material rules** classify pinned Git file endpoints during measurement. **Portfolio rules** express the owner's reporting groupings of repositories, independent of collection. Use explicit filenames and consumers instead of loading every JSON file from a directory.

| File | Authority and contents | Consumer |
| --- | --- | --- |
| `classification/formats.json` | Known names, longest known compound extensions, detected format, language and internal format family. Exact conventions such as Makefile and Dockerfile take explicit precedence. | Material classifier |
| `classification/material_types.json` | Functional role rules such as implementation, tests, documentation, specification, research, knowledge, data, configuration, automation, build and assets. | Material classifier |
| `classification/origins.json` | Two independent rule results for lineage and generation. Keep the two small rulesets in one topical file with separate sections. | Material classifier |
| `classification/repository_groups.json` | Owner-assigned primary sectors, explicit overlapping cohort memberships, and optional declared material-view definitions when their predicate evidence is available. Exact source data for the proposed initial content are listed below. | Analytical readers only |
| Protected overrides, if provisioned | Restricted repo-ID and path rules that cannot be published without exposing source layout. May emit only allowed public labels. | Material classifier |

Repository ID can qualify a file rule, as with generated daily observations inside Observatory. Its assigned sector or cohort never supplies a material classification rule or the list of repositories to collect. A taxonomy-only edit therefore produces **byte-identical candidate observations** on identical acquired input. Material rule edits affect joint measurement and require an explicit replay or applicability decision.

The current rules mix 104 extension entries, 17 special names and 15 purpose/origin rules in one file. Current `fnmatch` behavior makes the existing flat selectors permissive across path separators. The classifier's single pass may reject a lower-priority tie before reaching the actual winner. Local reproduction includes `docs/research/a.schema.json`, where two priority-90 rules raise before a priority-105 documentation rule wins. Separating files alone would preserve the bug.

Define match semantics directly: all different selector fields in a clause must apply, alternatives inside one field are disjunctive, and explicit separate clauses express disjunction across types of selector. Match Git path segments with a declared boundary policy and preserve raw path identity internally. Migrate existing match cases explicitly. Determine the set of top-priority candidates first, then resolve at the winning tier per axis. Conflicting winning assignments from an otherwise valid configuration yield a sanitized ambiguity or an explicit higher-priority rule. An invalid document, duplicate key, unknown vocabulary or impossible selector fails local validation before source requests. Cover ambiguities involving `docs/`, research fixtures and schemas with explicit cases. Production output carries no raw transient source path.

Format and language describe physical encoding or content conventions at an endpoint. Role describes functional purpose. Python under a test scope can be Python and tests. Markdown in a research tree can be Markdown and research. A JSON schema under a justified schema selector can be specification. Its syntax is still JSON. A generated CSV can be structured tabular data and data. A document embedded in `src/` requires a role decision even if the owner writes executable code there. Executable text in a Markdown example does not transform the Markdown into a Python implementation file.

Split the old dominant `origin` class into `origin = first_party | vendored | imported | unknown` and `generation = generated | not_generated | unknown`. `not_generated` needs independently defined sufficient evidence. Default weak signals to unknown. A known Observatory-generated CSV can be first-party and generated. A vendor artifact can be vendored and generated. Use precedence within each axis, and decide explicit overlaps with validated examples. These classifications are operational labels. Any claim about factual authorship or licensing requires separate evidence. Historical aggregate entries with only the old dominant class could carry that limited fact in Git or be reclassified from source. They cannot establish both new axes. No such detailed entries are populated in the evaluated archive.

### 5.2 Primary sectors and exact repository IDs

The owner-confirmed seven-sector grouping is an exclusive reporting partition for assigned repositories. Stable positive decimal IDs are keys. Names below are reference labels. Repository visibility, archive state and ownership at a date remain independent facts. The reference grouping is defined in [Stable Portfolio Segmentation, sections 3–4](GitHub_Observatory_Stable_Portfolio_Segmentation_and_File_Work_Research_2026-10-18.md#3-exhaustive-32-repository-reference-mapping).

| Sector code | Label | Confirmed repositories and GitHub IDs |
| --- | --- | --- |
| S-PLT | Platforms | AppDock `1252551768`, Lepilot `1169689333`, stratbox-windows `1279514466` |
| S-IAI | Intelligent Architecture & Infrastructure | PROTOS `1370061357`, CMemory `1419934225` |
| S-CGE | Cognitive Engineering | MADAR `1341646865`, MADARAII `1353779596`, MADAR-supplements `1400540520`, CYBERSECLEX `1414868554`, madaraii-pilot `1364938978`, madaraii-pilot-2 `1365000063`, madaraii-pilot-3 `1365033294`, madaraii-pilot-4 `1374262898`, mandat-analytics `1368735394`, mandat-communication `1382410031`, mandat-evaluation-challenge `1391332301`, mandat-forecast `1380517906`, mandat-programming `1384350423`, mandat-strategy-decision `1391331793` |
| S-DAT | Data | LIN-Core `1124795931`, Tabularium `1375017353`, Newsflow `1382422717`, lincore-dock-private `1169024420` |
| S-BUS | Business | stratbox `1144531837`, fin-business `1016958961`, COTRA `344921764`, Finance-Board `347684425` |
| S-TRD | Trading | Compass `1169689579`, Navigator `1423739485`, LEPILOT_old `990158962` |
| S-OTH | Others | github-observatory `1381835317`, analytics `1371796532` |

There are 32 assignments, with sector sizes 3, 2, 14, 4, 4, 3 and 2. The latest complete archived scan includes all 32 and three additional identities with no confirmed assignment in the research: Meray `1457151892`, ForestTiger-GH `1460005411` and Tablinum `1463067557`. Retain these as pending classification through the unmatched-ID result. Others is an explicit sector. DEAEX has no observed ID here and is a conditional future candidate, including for ARMADA. Neither pending nor future status restricts discovery, collection or inclusion in the whole observed portfolio.

### 5.3 Overlapping groups and material predicates

| Group code | Definition | How to query |
| --- | --- | --- |
| `armada` | LIN-Core, Navigator, Compass, Lepilot and LEPILOT_old | Explicit five-member set spanning Data, Trading and Platforms. Dependency relations do not add AppDock or Tabularium. |
| `methodology` | MADAR, MADARAII, CYBERSECLEX and Navigator | Explicit four-member set. Navigator remains in Trading as a primary sector. |
| `methodology_extended` | Methodology plus MADAR-supplements, the four named pilots and the six named mandat repositories | Explicit set union of 15 unique IDs. Treat the broadened definition as a distinct reporting group. |
| `cognitive_knowledge_bases` | Qualifying knowledge material from Methodology owners and qualifying subsets in AppDock, Compass, LIN-Core and stratbox | Repo membership defines candidate scope. Where the required qualification is unavailable, the exact qualified material or commit total is unknown. |
| `documentation_knowledge_production` | Qualifying documentation and knowledge-related changes across repositories | Material predicates over the observed roles and admissible evidence. |
| `programming` | Implementation and qualifying executable material across repositories | Material predicates. Distinguish tests, automation and build roles with their own executable evidence when the question calls for them. |

One analytical rules file can declare `sectors` and `cohorts` with explicit member IDs, plus material-view candidate scopes where justified. Material predicates can remain simple named queries in the reader until there is an actual need for editable predicates. Resolve stable IDs by direct set operations. Validate each identifier and reject duplicate primary assignments and duplicate IDs within a single cohort. A report definition can use direct set union to compose the named groups. Archived members keep their owner-approved assignment. A rename keeps its group. A repo recreated under the same name receives a new ID and starts pending. When an ID belongs to multiple cohorts, totals for individual cohorts can be presented side by side. An aggregate across cohorts uses the deduplicated union and then applies metric-specific aggregation.

Use the current selected taxonomy when applying it across the observed history. For reproducible reports identify the Git revision of the taxonomy and data consumed. Introduce dated portfolio assignment intervals only if a concrete question requires the grouping as it was defined during a past period. Repository-level joins work with existing aggregate history where the metric's basis permits. New material-view definitions can operate on stored joint tuples only when those tuples preserve the required coordinates. Cognitive verification of a knowledge product needs stronger evidence than Markdown, a general `knowledge` role or the repository name. This limit is visible in the report result. Implement no view that substitutes all commits of candidate repositories for qualified document production.

## 6. Collector and publication design

### 6.1 Functional implementation boundaries

```mermaid
flowchart TD
    G["Git and GitHub evidence"] --> M["Pin, validate and measure"]
    R["Material rules"] --> M
    M --> C["Reconcile dated scopes"]
    M --> D["Repository metadata"]
    C --> P["Validate and publish"]
    D --> P
    P --> O["Daily observations"]
    O --> A["Analytical queries"]
    Q["Owner portfolio rules"] --> A
```

| Responsibility | Proposed owner | Change |
| --- | --- | --- |
| Entry points | `scripts/collect.py`, `scripts/backfill.py` | Keep thin mode entry points. Freeze normal date at startup and validate explicit inclusive closed backfill bounds. |
| Use case | `scripts/observatory.py` | Orchestrate independent acquisition phases, dirty scopes, candidate updates and terminal result. Move transport-specific parsing and quantitative reduction into their direct owners. |
| API source | `scripts/github_api.py` and a small source module only when useful | Keep HTTP/GraphQL transport, rate/deadline limits and response evidence reusable. Keep discovery, repo state and Traffic validation close to the source shapes. |
| Git history | `scripts/history.py` | Resolve stable identity and default head, enumerate the graph and plan UTC day/channel changes. Retain already implemented GraphQL identity checks. |
| Material measurement | `scripts/materials.py`, `scripts/classification.py` | Classify each participating old/new endpoint once where possible. Measure tree and file changes from direct typed objects; remove wide `record_type` assumptions. |
| Statistic contract | `scripts/metrics.py`, `scripts/daily.py` | One finite Python metric catalog and one codec for key, validation, row order and complete-scope replacement. Plain descriptors of unit, grain, axes, source, applicable coverage and legal reducers suffice. |
| Reader | Small `scripts/analytics.py` or equivalent read-side module | Open explicit dates, bind expected scope, project measures with completeness and join portfolio rules when requested. Support tests and future presentation without a general query engine. |
| Publication | `scripts/publish.py` | Validate the staged observation/metadata candidate and commit exactly its admitted paths in a single remote update from the validated base. |
| Protected state | `scripts/state.py` where measurable | Keep staged candidate, temporary evidence, and optional verified checkpoints. Maintain a distinct lifecycle from the canonical observations. |

Implement first with the existing standard library and transports. Avoid a metric plugin framework, separate codecs per family, or a rules engine that calls arbitrary project code. Most term changes should alter the metric catalog and tests rather than the physical layout. Functional subsystems can remain small modules where the existing files already provide a clear owner.

### 6.2 Normal collection, replays and time budgets

1. Freeze the target date and establish the source and Git publication scopes. Enumerate repositories automatically. Validate stable identity even where an endpoint is addressed by slug and the payload lacks an ID. A reused slug, rename or transfer requires rebinding evidence or leaving it unadmitted.
2. Recover recent GitHub daily Traffic while the source retains it. Read cheap descriptive and provider snapshots, pin Git heads, and reserve capacity for the census, material work and candidate validation. A large repository's deep read should leave independent other repositories and source families serviceable.
3. Reconcile complete graphs before interpreting changes. Atomically update census scopes and retract verified superseded flow under the affected day/channel. Material work can finish later within its bounded budget. Prior stock, GitHub language and independent Traffic observations remain in their own scopes.
4. Prioritize material work for the target day, then recoverable recent and pending work. Prevent repeated failure of one repo/day from starving the remaining portfolio. Capture work done, rate-limit outcomes and age of pending work in protected operational summaries.
5. Produce and validate the scoped candidate. Explicitly report complete, degraded, unavailable or fatal. When a coherent partial candidate is admissible, publish its evidence and let the job outcome communicate the degraded run.

The current workflows use the public Observatory repository's `main`, configured at 02:00 UTC, with shared writer concurrency and manually bounded backfill. This is a declared schedule. GitHub allows delays and dropped scheduled jobs, and a pending queue does not provide a date guarantee. Target date calculation and recovery must work even when execution starts late or misses a day. Retain the configured schedule for this refactor. Use later observed schedules to determine whether an operational change merits its own decision. No private-repository workflow is needed to read repositories through authorized APIs. Development and migration qualification run locally. [S11, S12]

API costs are driven by pagination of reachable commits, changed commits, tree enumeration and blob content. Approximate repeated full 100-entry graph pagination by the sum of per-repository page counts, plus the reference/identity requests. Per-commit detail can dominate for active repos. Cache tree maps and unique blob reads within an admitted run; current code rebuilds path dictionaries in a repeated diff path. Measure unique blob bytes, largest eligible pairs, unavailable reasons, request/byte budgets and per-phase elapsed time. The existing per-repo fair-share helper apportions the remaining global allowance within a phase and does not reserve for later phases. Use minimum phase budgets and clear budget transfer rules. Honor GitHub's documented primary and secondary rate constraints and retry signals. [S13]

### 6.3 History reconciliation after removing public technical revisions

The proof of equal membership is still necessary when reusing measured flow. A force-push can replace one commit by another and keep both the census count and date histogram constant. A changed classifier can invalidate joint tuples while membership is identical. The existing HMAC comparison is useful inside the old design. It does not carry an obligation to publish protocol tokens in the new observation CSV.

- **Correctness path.** On demand, enumerate the canonical pinned graph and measure the selected closed scope. Publish only verified current evidence. If an admitted scope was verified to have changed but the replacement exceeds the budget, publish missing current coverage and remove its superseded facts from the current product. Earlier observations remain recoverable in Git.
- **Reuse path.** Reuse a result only when previous admitted membership, classification rules and measurement semantics were proved equivalent for the exact topic. A protected checkpoint can store per-day/per-channel comparison data, the effective material rules, and the confirmed publication reference. Cache data are tied to the same owner, repository ID and source authorization scope. A changed taxonomy is irrelevant to this comparison. Advance the checkpoint only after remote confirmation.
- **Lost or unproven basis.** Reverify the bounded scope, or mark that affected evidence as unverified for a current query and schedule replay. Do not equate loss of comparator keys with a confirmed change. Facts from older scope outside a bounded validation interval remain dated evidence at their observed basis. Distinguish that view from a query promising the latest reconciled canonical graph over all requested dates.
- **Qualification gate.** Try the simplest bounded replay with realistic repositories first. If it cannot meet the daily service and repair obligations, a durable protected checkpoint is a prerequisite for production cutover. Current Actions create fresh scratch state and the checkpoint staging/loading helpers lack production callers. Do not assume a working durable store. A protected checkpoint is not a second statistics corpus or a separate workflow in a monitored private repository.

An unchanged Git basis plus changed material rules may justify preserving repo-wide independently measured values. Apply changes to joint series through a coherent replay. Fully aggregated historical buckets cannot generally be split into new roles. If authoritative source evidence is unreachable, keep unequivocally compatible totals and mark unsupported new slices unobserved. There is only one exposed schema and one current definition per admitted metric. Git records past changes to definitions, with no reader branches by protocol version.

### 6.4 Local candidate and remote admission

Preserve the current protected candidate manifest, explicit path and digest checks, staged-blob validation, remote-base check, separate write credential and one remote commit. Two local defects establish additional requirements. A repeat with the same attempt ID before publication can replace a valid seven-file manifest with an empty manifest while leaving dirty local files. A manifest for a single-day backfill can admit an observation path outside its date interval. The replacement design must support publisher retry against a verified candidate or deterministic recomputation from a clean admitted base. A staged local attempt never counts as a published one. Explicitly validate mode-specific scope, including the distinction between bounded backfill and normal rolling recovery. Use a disposable staging directory or a recoverable staged candidate when preparation is interrupted.

Admit exactly sanctioned daily files, plus the exact `metadata/repositories.csv` path if descriptive evidence changes. Validate this latter file by its own small contract. The production collector does not stage classification rules or analytical output. Restricted source content, paths, authors, commit objects, full diffs and error payloads remain transient. Keep run IDs, attempt counters and diagnostic details in job summaries or protected state. Replace both workflow preflight literals for `daily-v2` with validation against the sole active contract. Transient manifest framing can evolve independently of public storage.

Snapshot replacement is a whole source-acquisition decision. Keep an admitted complete normal snapshot on rerun. Enrich an admitted partial result only when the same pinned source can be proved, or deliberately replace its entire scope with an eligible newer acquisition and its own clock. Avoid combining tree parts from different heads. A Traffic bucket may be updated from a newer valid response. A rolling list can only be replaced whole. Repairing Git commits leaves independent source snapshots unaffected.

## 7. Storage experiment and historical conversion

### 7.1 Sparse archive and dense material scenarios

A local standard-library probe read all 355 tracked partitions, projected their supportable quantitative values and selected list/discovery controls to the 19-column envelope, and wrote UTF-8 CSV in memory. It retained observed labels, explicit zeros, three distinct historical activity figures, available Traffic item ranks and labeled clocks. It excluded descriptive text, provider path titles, operational attempts and most coverage counts. Thus the results measure a candidate representation, not a fully validated migration. Raw bytes use LF. Gzip sizes use one independent file per day with a fixed timestamp and are added across days for the archive. They do not measure Git pack growth.

| Scenario | Wide rows | Metric rows | Wide bytes | Metric bytes | Wide gzip bytes | Metric gzip bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H1 · Nov 30 measured historical sample | 449 | 587 | 102,626 | 71,947 | 7,290 | 4,179 |
| H2 · All 355 historical partitions | 31,994 | 42,805 | 7,707,327 | 5,256,344 | 731,892 | 385,737 |
| D1 · Nov 30 base plus 20 stock tuples × 35 repositories, 15 flow tuples × 8 repositories | 1,269 | 4,827 | 275,253 | 645,483 | 19,756 | 28,909 |
| D2 · Nov 30 base plus 80 stock tuples × 35 repositories, 40 flow tuples × 20 repositories | 4,049 | 21,387 | 876,066 | 2,909,107 | 70,426 | 127,742 |

H2 is about 32% smaller uncompressed under the stated projection, with more rows. D1 and D2 deliberately populate four stock and twelve flow values for every synthetic tuple. The wide model writes them on each single tuple row and the metric model repeats coordinates for each value. Dense raw cases are about 2.35 and 3.32 times the corresponding wide files. Dense gzip cases are about 1.46 and 1.81 times. These stress cases isolate the cost of vertical storage. Data, values, occupancy and scope controls are simplified, so they do not forecast the fully observed portfolio.

The published current tree of Observatory provides a separate narrow reality check. A read of 414 tracked files and 8,808,986 raw blob bytes grouped them into nine current-classifier tuples. Four candidate stock measures would yield 36 rows before eligibility pruning or added controls. This one-tree probe excludes change flow, provider evidence and the full eligible portfolio. It supports the choice to measure actual tuple cardinality instead of extrapolating from repository count.

The attachment's 15-column, roughly 40,200-character trial projected only selected populated quantities. Its smaller output and this probe address different degrees of information preservation. Both confirm structural headroom on sparse inputs. The dense test confirms that field count alone is an unreliable physical design criterion.

Choose the long metric form for its stable semantic interface. Before physical cutover, run complete acquisition samples covering a code repository such as AppDock, document-heavy CYBERSECLEX, data-heavy Tabularium and typical small or inactive repositories. Require at least one active high-volume day with both channels represented, and a quiet day. Compare direct metric CSV, metric CSV with sparse shared labels/time cells, and the wide baseline by file bytes, packed repository growth over consecutive days, load/reduce time, and human diff size. Count joint tuple occupancy and repeated axes. Measure acquisition separately with API request counts, CPU, peak memory, blob bytes and pending scope age. If dense growth materially exceeds the agreed daily and repo budgets, first remove redundant display values and absent sparse facts with proven coverage. Keep the logical metric contract independent of that optimization. A more complex physical encoding needs measured justification and its own decision.

### 7.2 Migration disposition

Read the exact pre-cutover archive once from a verified Git revision and produce deterministic staged output. The new collector and reader have one active CSV contract. A one-shot converter understands the source only to validate and perform the cutover. It does not become an operational alternate route. Reconcile historical facts by stable ID, date, old meaning and target key. Classify them as exactly transformed, safely recoverable by source replay, or preserved historically with no target canonical value. The pass should support repeat verification with byte-identical result on the same input.

| Disposition | Treatment |
| --- | --- |
| M1 · Scope and identity | Map admitted presence and complete scope evidence. Preserve identity-only historic facts without marking presence or inventing a contemporaneous cohort. An absent partition or repository row is not a negative discovery. |
| M2 · Exact observed stock | Map GitHub repo counters and source file counts to the matching grains. Map the old head count to `reachable_commits` only after confirming equivalent pinned target semantics. Inspect the old normalization that defaults an absent count to zero and distinguish any source-empty case from missing or malformed evidence. Mark incompatible values separately or keep them in the archived source. |
| M3 · Historical detail | All 2,200 old file totals lack new detail, and old stock byte coverage is unmeasured. Keep exact scalar totals with explicit detail gaps. Do not assign zeros for text, byte sums, role/format/language tuples or merge classes. |
| M4 · Current canonical Git flows | Build through pinned graph replay and canonical diff rules where available. Prior `legacy_activity` changed-file occurrences lack the exact new operation, direction and channel hypotheses. Keep `legacy_observed_commits`, `legacy_changed_file_occurrences` and the known unknown-detail count as descriptive historical metrics only where their meaning and coverage are demonstrable. They are never substituted in the canonical commit or flow series. If a reader has no such use, Git preserves the old observations. |
| M5 · GitHub Languages | Preserve the provider language and value, bind it to a whole observed response and carry an evidenced complete empty list separately from missing. |
| M6 · Dated Traffic | Preserve all admitted counts, uniques, explicit zero buckets and clock quality. Make no additional daily values from aggregate period totals or missing buckets. |
| M7 · Rolling Traffic | Carry item counts, uniques, available source rank and observed coverage. The archive has 743 complete lists, 967 partial legacy stored empty lists and 2,690 not-applicable controls. The 967 do not establish complete empty provider responses. Window endpoints in the archive are blank and stay blank. |
| M8 · Description and time | Project the latest descriptive metadata into its catalog, keep historical source evidence in Git, and label run-start proxy timestamps. Earlier description transitions cannot be reconstructed by joining to one current catalog entry. |
| M9 · Operations and provenance | Preserve old tracked attempts and protocol metadata in the prior Git tree. New daily values keep actual measurement meaning, status and source clock. Verification facts used to guard new Git repair move to protected execution state if needed. |

Qualification requires both systematic and targeted comparisons. Verify exact source-value preservation by metric and applicability by file, zeros count, date/ID pairs and coverage transitions before and after conversion. Validate unknown, observed empty and current-versus-legacy test cases. Reconcile current metadata and prepare a concise migration result with reason categories for facts that cannot be mapped. Defer reconstructive backfill until the conversion is staged and verified, so it remains clear which facts were preserved and which were newly obtained. Replay event flows from reachable source, and Traffic only inside the available source horizon. Lost historical stocks and rolling snapshots remain missing.

## 8. Implementation sequence and acceptance

| Stage | Change | Completion evidence |
| --- | --- | --- |
| P1 · Contract | Finalize metric catalog, clocks, zero/coverage rules and joint dimensions. | Explicit legal reducers and scope denominators for each metric. Fixtures show empty, partial, unavailable and unobserved values. |
| P2 · Rules | Split material rule files, implement deterministic classification, and codify the 32 confirmed sector assignments and cohorts. | Validate fixtures for conflicts, mixed role/origin/generation, compound extensions, raw names, flags and bounded labels. Verify taxonomy-only edits leave collection output identical for fixed source inputs. |
| P3 · Collection | Preserve stable source routing, define canonical operation and text treatment, and implement whole-scope replay. | Accurate stock, ordinary/root and merge processing on pinned Git fixtures. Same-count rewrite, old/new side attribution, empty tree, API caps, partial budgets and pending recovery each have coverage. |
| P4 · Candidate | Implement thin workflows and validated metadata/observation admission. | Local bare-remote tests for idempotent retry, bounded paths, concurrent ref advance, uncertain push verification, and state acknowledgment only after confirmation. |
| P5 · Corpus | Run deterministic conversion and the representative material/physical benchmark. | All 355 partitions handled with counted disposition and no false zeros. Document density costs and verified equivalence or gaps among acquisition routes. |
| P6 · Cutover | Publish code, schema, rules, migrated data and entry point changes as a coherent transaction. | No parallel writer or alternate format. Existing production routes read the active contract. Evidence of ordinary public scheduled operation and bounded repair as part of real operation, with no hosted Actions development exercise. |
| P7 · Measure and stabilize | Run bounded history/Traffic restoration once the new production evidence is visible. | Amend affected scopes without overwriting independent snapshots. Qualification shows real detailed material coverage and recovery progress. Downstream visualization work can proceed after this gate. |

Focus the next change on five acceptance cases that currently expose incorrect interpretations or operations:

1. **Strict query scope.** The two-day 7-plus-missing example yields a missing exact total. A complete empty language list and an unavailable one return distinguishable results.
2. **Classifier precedence and invalidation.** Resolve the higher-priority winner and remeasure affected tuples after a material rule change on the same Git graph. Repeated explicit text work no longer keys off an obsolete profile suffix.
3. **History correction.** From an equal count and changed Git membership, retract stale facts and publish a complete replacement or explicit pending coverage. A failed discovery never introduces absence.
4. **Closed-day source evidence.** A scan starts late and observes a later stock. It still uses the frozen target date and stock acquisition time. Only available dated buckets and canonical Git events can recover previously missed partitions.
5. **Atomic admission.** A retry cannot discard or silently accept a staged candidate. A bounded backfill cannot update an out-of-range day. Technical state never advances beyond confirmation.

The refactor is ready when a reader can explain any reported number by its metric, grain, temporal basis and coverage, and reproduce it from the one active observation contract. Operational decisions about runtime, replay state and physical compression earn their complexity only through measured collection or query limits. Past observations become available at the strongest scope supported by their evidence. Source omissions remain observable gaps.

## 9. External sources

| Reference | Substantive claim checked |
| --- | --- |
| S1 · GitHub REST repository and watching endpoints | Repository Languages reports code bytes by provider language. GitHub distinguishes repository subscribers from stargazers despite historical field names. [Repository Languages](https://docs.github.com/en/rest/repos/repos#list-repository-languages) · [Watching versus starring](https://docs.github.com/en/rest/activity/watching#watching-versus-starring) |
| S2 · GitHub Linguist documentation | Language classification can omit vendored, generated, documentation and other selected content and runs as an asynchronous default-branch job on GitHub.com. [How Linguist works](https://github.com/github-linguist/linguist/blob/main/docs/how-linguist-works.md) |
| S3 · GitHub Traffic REST endpoints | Daily buckets are aligned to UTC, the view/clone query covers 14 days, and rolling path/referrer contents are limited to a top list. [Repository Traffic REST API](https://docs.github.com/en/rest/metrics/traffic) |
| S4 · GitHub Traffic graph documentation | Full clones and visitor information update hourly while top referring sites and popular content update on a daily cadence. Traffic uses UTC. [Viewing traffic](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository) |
| S5 · Git LFS pointer specification | The repository pointer includes a size declaration for its external object. [Pointer specification](https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md) |
| S6 · Git history documentation | Reachable commit selection follows parent links from the given head. [git rev-list](https://git-scm.com/docs/git-rev-list) |
| S7 · Git tree-diff documentation | Machine-readable raw or numstat output can carry NUL-terminated paths and distinct preimage/postimage filenames for moves/copies. [git diff-tree](https://git-scm.com/docs/git-diff-tree) |
| S8 · GitHub repository statistics documentation | GitHub's aggregate statistics omit merge commits and are cached by default-branch SHA, which constrains reuse for the canonical census. [Repository statistics](https://docs.github.com/en/rest/metrics/statistics) |
| S9 · GitHub Git tree REST documentation | Recursive retrieval is capped at 100,000 entries or 7 MB. Truncation requires additional traversal for exact tree scope. [Get a tree](https://docs.github.com/en/rest/git/trees#get-a-tree) |
| S10 · GitHub commit REST documentation | JSON single-commit listings paginate up to 3,000 files. Compare puts the changed paths in the first page with a smaller bound. [Get a commit](https://docs.github.com/en/rest/commits/commits#get-a-commit) · [Compare two commits](https://docs.github.com/en/rest/commits/commits#compare-two-commits) |
| S11 · GitHub Actions scheduled events | Scheduled execution uses the default branch and is subject to platform delays and dropped occurrences. [Schedule event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) |
| S12 · GitHub Actions concurrency | `queue: max` controls bounded pending writer admission. Full queues can still cancel additional runs. [Workflow and job concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) |
| S13 · GitHub REST API operating practices | Rate-limit signals and retry guidance apply to authenticated collection and should shape its retry and work budget. [Best practices for using the REST API](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api) |

# Daily observation contract

`observations/YYYY/YYYY-MM-DD.csv` is the canonical quantitative partition for one closed UTC day across the observed portfolio. The partition date comes from its path. New measurements extend the metric catalog in `scripts/metrics.py`.

## Identity and fields

```csv
repository_id,repository,metric,file_type,role,kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis,basis,scope_start_utc,scope_end_utc,reason,expected
```

Files use UTF-8, standard CSV quoting, LF record termination and stable order. Numeric values are nonnegative decimal integers. The key is stable GitHub repository ID, metric and applicable coordinates. The portfolio discovery control has an empty ID. The optional qualified repository label is outside the key. In a daily CSV, `=` in `repository`, `observed_at` or `time_basis` repeats the preceding nonblank value in that field for the same repository ID and day. A blank cell remains blank. An absent partition carries no observation.

| Fields | Meaning |
| --- | --- |
| `repository_id`, `repository` | Stable ID across renames and an observed display label. Do not join by name. |
| `metric` | Quantitative fact or coverage control. The catalog defines its unit, grain, temporal meaning and legal reduction. |
| `file_type`, `role`, `kind` | One joint material tuple for a participating Git endpoint. All three are present on a material detail, and all three are blank when the tuple is inapplicable. |
| `channel` | `non_merge` or `merge_first_parent` for activity. The commit census uses the same labels for the disjoint parent-count classes. |
| `item` | A GitHub Linguist label, admitted source referrer, public repository-owned Traffic path, or dated snapshot reference, as defined by the metric. |
| `value`, `status` | Exact integer when available and evidence status. Eligible detail may inherit status from its declared control. |
| `observed_at`, `time_basis` | UTC instant, with `source_observation` for a source clock or `run_start_proxy` for a historical acquisition proxy. Eligible detail may inherit the control clock. |
| `window_start_utc`, `window_end_utc` | Optional ascertained source bounds for a rolling observation. Both are blank when unknown. |
| `basis` | Opaque membership identity of one repository, UTC day and Git activity channel. Its meaning is scoped to the census and flow controls for that channel. |
| `scope_start_utc`, `scope_end_utc` | Inclusive closed UTC date range of a history refresh control. |
| `reason` | Admitted limitation code, such as a deferred replay, an incomplete source or an exhausted measurement budget. On a compact empty-flow marker, `text_disabled` applies only to its two text controls. |
| `expected` | Known denominator for a counted coverage scope. A measured subtotal can be smaller than its denominator under partial coverage. |

Each persisted partition includes `coverage.discovery`. A complete owner scan defines the credential-visible cohort and its denominator. Historical facts can be admitted independently of contemporaneous discovery. Incomplete scans do not establish owner-wide absence. `repository_present` is 1 or 0 only for an evidenced presence or absence in the defined scope.

`metadata/repositories.csv` is a separate latest descriptive view keyed by repository ID. It contains the qualified label, description, creation time, visibility, archive and fork flags, observation time and clock basis. The timestamp identifies the retained descriptive state. The file cannot establish historic visibility, historic cohort membership, or the time of a past Traffic response.

## Dated snapshot blocks

A daily `snapshot.stock_tree` or `snapshot.languages` row carries the repository ID, display label and acquisition clock. Its `item` is `YYYY-MM-DD@<sha256>` with a real ISO date and 64 lowercase hexadecimal digits. The date and positive decimal repository ID identify `observations/repositories/<repository_id>/YYYY-MM-DD.csv`. The ID has no leading zeros. The metric identifies the family. The digest verifies the current block for that family. One partition can admit one reference per repository and family.

The address date is the closed UTC reporting date of the anchor observation. It is at or before every referring partition date. The daily row supplies the historical label and its own acquisition clock, which can fall after that partition date. The state file alone establishes neither the repository state at midnight nor the active evidence for a later day.

State files use UTF-8, LF record termination and standard CSV quoting. The exact header follows.

```csv
family,payload_sha256,metric,file_type,role,kind,item,value,status,reason,expected
```

Every file has at least one block and at most one block per family. The first two fields are filled only on the first row of each block. Each record contains one body row. Blocks are ordered by family and body rows by the daily metric key within each block. Repeated keys and partial block headers are invalid.

The digest covers the UTF-8 encoding of `observatory-state`, `snapshot.<family>` and repository ID, each terminated by a NUL byte, followed by the canonical UTF-8 body CSV including its own header. Body rows contain the metric, coordinates, value, status and coverage qualifiers. `stock_tree` represents tree and material measurements, including available text and LFS coverage. `languages` represents a separate GitHub Linguist response, including a complete empty result. Reachable-commit counts, provider state scalars and evidence that cannot round-trip through a block stay inline.

For a new compact observation, collection compares its digest with the latest preceding admitted daily reference for that repository and family. Equal content reuses that reference's anchor date. A changed vector opens a new block at the current reporting date, even if its digest occurred in an earlier episode. Days with no compact reference supply no candidate for reuse. Every referring day has independent evidence and coverage. Readers resolve the exact reference, verify the block's digest and expand its rows. An unresolved reference is an integrity error.

### Empty flow channels

A `flow.empty` row compacts the recorded zero quantities of an empty channel. The day must contain a complete census with a zero channel count. When the marker carries a basis, it must match the channel census basis. An archived marker without a basis keeps its original coverage and clocks without attesting to membership equivalence. The marker expands to zero distinct paths and applicable zero flow controls. With `text_disabled`, both text controls expand to unmeasured coverage. A zero operation count in a nonempty channel retains its ordinary flow controls.

## Time and source populations

| Population | Partition and observation clock |
| --- | --- |
| Owner scan and provider stock | Normal collection targets the latest closed UTC day at startup. The clock describes observed acquisition and can fall after that day. |
| Material stock and reachable commits | Selected default head or observed empty state. A running or future-committer-date commit can already belong to the head stock. |
| Git activity | UTC committer date within the selected default-head reachable graph. The fact clock records acquisition or measurement. A range refresh records a subsequent verification separately. Later merges and rewrites can amend earlier dates. |
| Daily Traffic | Date of the UTC bucket returned by GitHub. Each views or clones pair has one acquisition clock and its own control. The bucket date can precede that clock. |
| Rolling audience | One admitted GitHub top list associated with the normal collection day. Source windows overlap. A nominal 14-day basis does not establish exact endpoints. |

Backfill targets explicit inclusive closed UTC dates. It can restate canonical Git events and recover available dated Traffic. It preserves independent prior snapshots and creates no retrospective acquisition of repository state, tree stock, Linguist or rolling audience.

## Metric populations and reducers

| Population | Metric semantics |
| --- | --- |
| GitHub state | `github_repository_size_kb` in the provider's reported unit, plus `stars`, `forks`, `subscribers`. Select one source snapshot. |
| Git head and tree | `reachable_commits` is the count at the selected head. `files_present` counts tracked blob paths, including symlink blobs. `file_bytes_present` sums exact stored blob bytes per path. `directories_present` excludes the root. `gitlinks_present` is a separate count of submodule references. `symlinks_present` can be derived from complete file tuples. |
| Stock text and LFS | `text_lines_present` counts LF logical segments, including a final nonempty segment without newline. `text_characters_present` counts Unicode code points in eligible UTF-8 content. `lfs_declared_payload_bytes_present` sums valid pointer declarations when enabled. Stored blob bytes and declared payload bytes have distinct units of observation. |
| Linguist | `github_language_bytes` records GitHub's filtered, potentially lagged byte snapshot. It is independent of pinned Observatory material quantities. |
| Git census | `commits` counts reachable distinct commits on a closed UTC event date. The ordinary channel includes root and one-parent commits. The two disjoint parent-count classes can be summed for canonical commit count. |
| File operations | File changes use the empty tree for root commits, the sole parent for ordinary commits and the first parent for merges. Operations are counted per commit and attributed to a primary endpoint. A deleted path uses the source. Other operations use the destination. The native Git policy detects exact-content moves and copies. An edited move can appear as an addition and a deletion. Integration volume and ordinary change volume remain separate. `unique_changed_paths` is a distinct primary path count for one repository, day and channel. A period sum is called path-days. |
| Flow bytes and text | `file_bytes_before` and `file_bytes_after` sum full endpoint blob bytes across occurrences. Deleted text is attributed to the old tuple and inserted text to the new tuple. The current text edit plan uses the Git Myers algorithm with zero context to count changed LF segments and their UTF-8 bytes and code points. Binary content, symlink payloads and submodule references fall outside eligible text. Unreadable eligible content keeps missing coverage. |
| Daily audience | `views` and `clones` count activity per returned UTC bucket. `unique_views` and `unique_clones` keep their source day and repo grain. Sum count buckets only across nonoverlapping comparable scopes. |
| Rolling audience | `path_*` and `referrer_*` keep admitted views, unique counts and source rank where recorded. Each independent family is selected whole. An omitted item is unknown. A complete empty returned list remains an observation. |
| Historical evidence | `legacy_observed_commits`, `legacy_changed_file_occurrences` and `legacy_commits_with_unknown_changed_files` retain the stated prior population. These metrics do not enter the current census or channel series. |

Select a whole stock snapshot before filtering its vector. Repeated blob paths and file change occurrences are additive across disjoint tuples of their declared scope. Repo scalar fallbacks cover historical quantities whose detail could not be acquired, or independent totals when detail is partial. Use one admissible grain for a query. An exact fallback scalar supplies no category-specific value.

### Material coordinates

| Coordinate | Meaning |
| --- | --- |
| `file_type` | A bounded extension or special filename type from `classification/file_types.json`. `unknown` covers an undetermined type. `other` covers a suffix outside the public vocabulary. |
| `role` | Functional context from `classification/material_roles.json`, with `unknown` where the evidence is insufficient. Observatory's collected CSV archive uses `collected_data`. |
| `kind` | `text`, `binary`, `unknown`, `symlink`, or `gitlink`. An unmeasured ordinary file can have unknown kind. Gitlinks are separate from blob stock. |

A complete measurement can include material assigned to `unknown`. Its total and the counts of assigned categories can be exact while the true category of some material is unresolved. Classification processes Git paths transiently and publishes bounded coordinates.

The collection fingerprint includes the file-type rules and material-role rules, including authorized protected role overrides. Protected overrides use the `roles` section and can constrain rules by `file_types`. Analytical mapping files are read at query time and have no effect on measurements or checkpoints.

## Evidence coverage

| Status | Meaning |
| --- | --- |
| `complete` | The declared measure and population were observed. |
| `partial` | Evidence covers a subset or an unresolved part of the population. Any numeric fact is a known subtotal. |
| `unavailable` | An attempted applicable observation could not be obtained. |
| `not_observed` | Measurement or verification has not been performed in the declared scope. This includes deferred replay. |
| `not_applicable` | The source or measure falls outside the declared population. |

Coverage controls carry a reusable scope status and, where established, its defined count. Tree enumeration, byte measurement, text and LFS have separate coverage. The side-specific flow controls distinguish operations, distinct paths, before/after bytes and removed/inserted text. An allowed material-bucket control can express a narrower exception. The descriptor connects a fact to its scope.

A zero must be measured or derivable from complete applicable exhaustive coverage. Missing, suppressed and expired buckets carry no numeric value. A returned list that omits an eligible bucket gives `bucket_omitted`. A historical repair beyond the retention window gives `bucket_expired`. Latest valid daily Traffic may replace the same admitted bucket. Omission, access failure and window expiry leave previously admitted evidence intact. Rolling paths and referrers require verified public visibility and disclose only admitted navigation labels. Private aggregate views and clones may be recorded when authorized.

Each complete Git census reports both channels. A matching `basis` between the channel census and flow establishes membership equivalence. Equal counts and equal clocks are insufficient to establish equivalence. Equivalent measurements retain their acquisition clock. A verified membership change replaces the census and withdraws superseded flow quantities. A deferred replacement carries explicit pending coverage. Archived flow without a basis retains its measured amounts, clocks and coverage. It can contribute to ordinary queries and has no verification time for a query with a reconciliation watermark.

In normal collection, `coverage.history_refresh` records a subsequent verification in its `observed_at` field. The inclusive range attests to already admitted census areas and newly identified events reconciled in the same candidate, including pending replacements. It cannot supply observations for missing days. Set `history_after` to require sufficient acquisition or verification evidence. A failed graph acquisition leaves prior evidence and verification time intact. Manual backfill records new evidence inside its declared dates.

## Reading and publication

`scripts/analytics.py` opens explicit dates and applicable repository scopes before reducing values. A query returns an exact result where coverage warrants it and exposes known subtotals with coverage information. For material metrics, `language` and `format_group` selectors map the stored file type through `classification/languages.json` and `classification/format_groups.json`. The `role_group` value `Data` combines the `data` and `collected_data` roles. For `github_language_bytes`, select the provider label by `item`. The active portfolio rules in `classification/repository_groups.json` apply by stable ID to every queried date. Unassigned repositories land in Others with an explicit unassigned indicator. Overlapping cohorts use set union for a combined denominator. A rolling source list is exposed separately from additive event queries.

```bash
PYTHONPATH=scripts python -c "from analytics import query; print(query('observations', 'files_present', '2026-11-30').exact)"
```

The publisher validates the candidate against the protected manifest and remote base. Each updated partition and its exact referenced blocks must resolve together. Each added or replaced block requires a matching reference in its changed anchor partition. Normal collection may add blocks for its target day or refine a block anchored there if no later partition still refers to the previous contents. It may also update descriptive metadata. Reconciliation of earlier days preserves their snapshot evidence and references. Backfill is restricted to partitions inside its requested dates, preserves their snapshot evidence and references, and leaves state files intact. Git publication advances the branch in one fast-forward.

An explicit historical correction identifies the base commit, repository, family, affected days, expected old evidence and correction basis. A corrected compact vector anchors at the earliest corrected day that supports it. If replacing a block would break other dates that still admit its former contents, the command anchors those contents at the earliest remaining day that needs them and rewrites their references. Their logical rows are preserved. The correction updates the affected state files and references together in one commit. A stale base or mismatched prior evidence invalidates the correction. Git retains prior archive contents.

The local correction command accepts a JSON request with these fields.

| Field | Value |
| --- | --- |
| `base_commit` | Full Git commit ID of the clean checkout to correct. |
| `repository_id` | Stable decimal ID as a string. |
| `family` | `stock_tree` or `languages`. |
| `evidence` | One-line reason or evidence reference suitable for the public commit history. |
| `days` | Object keyed by ISO date. Each entry contains `expected`, the old dated reference or an array of exact decoded inline rows, and `rows`, an array of corrected logical rows. Supply all daily fields on each row as strings. |

The reporting dates and acquisition clocks describe the corrected evidence. The commit records when the correction was applied.

Operational state and raw source material stay out of public data. The optional protected checkpoint records its confirmed publication commit and observation tree. Reuse requires the same observation tree and authorization scope. Analytical rule edits leave that tree intact. The checkpoint retains only permitted aggregate progress, private fingerprints and the minimal pinned Git references needed for renewal. The per-channel public basis and the private membership fingerprint have separate uses. A cold collection rebuilds the required Git evidence when the checkpoint is missing, damaged or incompatible with the active structure. A checkpoint advances after remote confirmation, with a conditional write against the observed object ETag or confirmed absence.

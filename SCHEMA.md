# Daily observation contract

`observations/daily/YYYY/YYYY-MM-DD.csv` is the canonical quantitative partition for one closed UTC day across the observed portfolio. The partition date comes from its path. New measurements extend the metric catalog in `scripts/metrics.py`.

## Identity and fields

```csv
repository_id,repository,metric,language,extension,format,material_type,origin,generation,git_kind,content_kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis,basis,measurement_profile,scope_start_utc,scope_end_utc,reason,expected
```

Files use UTF-8, standard CSV quoting, LF record termination and stable order. Numeric values are nonnegative decimal integers. The key is stable GitHub repository ID, metric and applicable coordinates. The portfolio discovery control has an empty ID. The optional qualified repository label is outside the key. In a daily CSV, `=` in `repository`, `observed_at` or `time_basis` repeats the preceding nonblank value in that field for the same repository ID and day. A blank cell remains blank. An absent partition carries no observation.

| Fields | Meaning |
| --- | --- |
| `repository_id`, `repository` | Stable ID across renames and an observed display label. Do not join by name. |
| `metric` | Quantitative fact or coverage control. The catalog defines its unit, grain, temporal meaning and legal reduction. |
| `language`, `extension`, `format`, `material_type`, `origin`, `generation`, `git_kind`, `content_kind` | One joint material tuple for a participating Git endpoint. The provider Linguist metric uses its own reported language. A blank axis is inapplicable. The bounded material vocabulary includes explicit unknowns. |
| `channel` | `non_merge` or `merge_first_parent` for activity. The commit census uses the same labels for the disjoint parent-count classes. |
| `item` | Admitted source referrer, public repository-owned Traffic path, or a snapshot body digest, as defined by the metric. |
| `value`, `status` | Exact integer when available and evidence status. Eligible detail may inherit status from its declared control. |
| `observed_at`, `time_basis` | UTC instant, with `source_observation` for a source clock or `run_start_proxy` for a historical acquisition proxy. Eligible detail may inherit the control clock. |
| `window_start_utc`, `window_end_utc` | Optional ascertained source bounds for a rolling observation. Both are blank when unknown. |
| `basis` | Opaque membership identity of one repository, UTC day and Git activity channel. Its meaning is scoped to the census and flow controls for that channel. |
| `measurement_profile` | Rule set under which a scope was measured. Text profiles distinguish the historical and current edit algorithms. |
| `scope_start_utc`, `scope_end_utc` | Inclusive closed UTC date range of a history refresh control. |
| `reason` | Admitted limitation code for a coverage control, such as a deferred replay, an incomplete source or an exhausted measurement budget. |
| `expected` | Known denominator for a counted coverage scope. A measured subtotal can be smaller than its denominator under partial coverage. |

Each persisted partition includes `coverage.discovery`. A complete owner scan defines the credential-visible cohort and its denominator. Historical facts can be admitted independently of contemporaneous discovery. Incomplete scans do not establish owner-wide absence. `repository_present` is 1 or 0 only for an evidenced presence or absence in the defined scope.

`metadata/repositories.csv` is a separate latest descriptive view keyed by repository ID. It contains the qualified label, description, creation time, visibility, archive and fork flags, observation time and clock basis. The timestamp identifies the retained descriptive state. The file cannot establish historic visibility, historic cohort membership, or the time of a past Traffic response.

## Snapshot bodies and empty channels

A daily `snapshot.stock_tree` or `snapshot.languages` row carries the display label, acquisition clock and an immutable body reference. The body lives at `observations/state/<family>/<first-two-hex>/<digest>.csv`. Its identifier is SHA-256 over an unambiguous encoding of the format, repository ID, family, measurement profile and canonical UTF-8 body. Body rows consist of metric, material coordinates, value, status and applicable coverage qualifiers. Tree bodies represent tree and material quantities. The reachable-commit count remains inline because distinct heads can share a tree. Linguist bodies belong to a separate GitHub response and may represent a complete empty list.

Only the reference or inline evidence is admitted for a given snapshot scope. Independent scalar and clock evidence stays inline when it cannot share the same body. A reader verifies the digest and scope and expands the referenced facts. A missing reference is an error. Reuse across dates preserves each day's acquisition clock and never supplies a snapshot for an unobserved day.

A `flow.empty` row represents a completely measured empty channel. The matching channel census proves zero reachable commits. The marker expands to applicable zero flow controls and zero distinct paths. An operation count of zero in a nonempty channel retains its ordinary flow controls. A transferred historical empty channel retains its original clocks and carries no evidence of a current graph refresh.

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

A complete tree with material assigned to `unknown` can support exact total counts and exact counts of assigned categories. An underlying category count may still be unresolved. File origin and generation are independent labels about what the rules could establish. Portfolio groups are owner-maintained analytical selections. They do not establish material roles or collection membership.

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

Each complete Git census reports both channels. A matching `basis` between the channel census and flow establishes membership equivalence. Equal counts and equal clocks are insufficient to establish equivalence. Equivalent measurements retain their acquisition clock. A verified membership change replaces the census and withdraws superseded flow quantities. A deferred replacement carries explicit pending coverage. Transferred historical flow keeps its recorded method and coverage until a qualified measure can replace it.

In normal collection, `coverage.history_refresh` records a subsequent verification in its `observed_at` field. The inclusive range attests to already admitted census areas and newly identified events reconciled in the same candidate, including pending replacements. It cannot supply observations for missing days. Set `history_after` to require sufficient acquisition or verification evidence. A failed graph acquisition leaves prior evidence and verification time intact. Manual backfill records new evidence inside its declared dates.

## Reading and publication

`scripts/analytics.py` opens explicit dates and applicable repository scopes before reducing values. A query returns an exact result where coverage warrants it and exposes known subtotals with coverage information. The owner taxonomy is optionally joined by stable ID from `classification/repository_groups.json`. Unassigned repositories land in Others with an explicit unassigned indicator. The taxonomy version identifies the ordered sectors and analytical selections used at read time. Overlapping cohorts use set union for a combined denominator. A rolling source list is exposed separately from additive event queries.

```bash
PYTHONPATH=scripts python -c "from analytics import query; print(query('observations', 'files_present', '2026-11-30').exact)"
```

The publisher validates the candidate against the protected manifest and remote base. Each updated partition and its referenced bodies must resolve together. New bodies must be referenced by an admitted partition in the candidate. A normal candidate may also update the descriptive metadata path. Backfill is restricted to partitions inside the requested dates and their new bodies. Git publication advances the branch in one fast-forward.

Operational state and raw source material stay out of public data. The optional protected checkpoint is admitted against its confirmed publication and source scope. It retains only permitted aggregate progress, private fingerprints and the minimal pinned Git references needed for renewal. The per-channel public basis and the private membership fingerprint have separate uses. A checkpoint advances after remote confirmation. A cold collection rebuilds the required Git evidence when an applicable checkpoint is unavailable.

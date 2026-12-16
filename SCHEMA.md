# Observation contract

`observations/YYYY/YYYY-MM-DD.csv` holds calendar evidence for one closed UTC day across the portfolio. `observations/repositories/<repository_id>/YYYY/YYYY-MM-DD.csv` holds quantitative repository state. Both dates come from their paths. `scripts/metrics.py` defines the metric catalog.

## Identity and fields

```csv
repository_id,repository,metric,file_type,role,kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis,basis,scope_start_utc,scope_end_utc,reason,expected
```

Files use UTF-8, standard CSV quoting, LF record termination and stable order. Counts and sizes are nonnegative decimal integers. The provider push instant uses UTC Z notation. The key is stable GitHub repository ID, metric and applicable coordinates. Portfolio discovery and portfolio state confirmations have an empty ID. The optional qualified repository label is outside the key. In a daily CSV, `=` in `repository`, `observed_at` or `time_basis` repeats the preceding nonblank value in that field for the same repository ID and day. A blank cell remains blank. An absent partition can fall within an explicitly recorded reconstruction range.

| Fields | Meaning |
| --- | --- |
| `repository_id`, `repository` | Stable ID across renames and an observed display label. Do not join by name. |
| `metric` | Quantitative fact or coverage control. The catalog defines its unit, grain, temporal meaning and legal reduction. |
| `file_type`, `role`, `kind` | One joint material tuple for a participating Git endpoint. All three are present on a material detail, and all three are blank when the tuple is inapplicable. |
| `channel` | `non_merge` or `merge_first_parent` for activity. The commit census uses the same labels for the disjoint parent-count classes. |
| `item` | A GitHub Linguist label, admitted source referrer, public repository-owned Traffic path, or state confirmation family, as defined by the metric. |
| `value`, `status` | Admitted observation value and evidence status. Eligible detail may inherit status from its declared control. |
| `observed_at`, `time_basis` | UTC instant, with `source_observation` for a source clock `run_start_proxy` for a collection start used as an acquisition proxy, or `git_reconstruction` for the time of reconstructing Git evidence. Eligible detail may inherit the control clock. |
| `window_start_utc`, `window_end_utc` | Optional ascertained source bounds for a rolling observation. Both are blank when unknown. |
| `basis` | Opaque membership identity on a Git activity channel, or opaque tree identity on a `stock_tree` reconstruction range. On `coverage.state_cohort`, it lists the excluded repository IDs in ascending numeric order, separated by commas. |
| `scope_start_utc`, `scope_end_utc` | Inclusive closed UTC date range of a history refresh or reconstruction control. |
| `reason` | Admitted limitation code, such as a deferred replay, an incomplete source or an exhausted measurement budget. On a compact empty-channel marker, `text_disabled` applies only to its two text controls. |
| `expected` | Known denominator for a counted coverage scope. A measured subtotal can be smaller than its denominator under partial coverage. |

A complete `coverage.discovery` owner scan defines the credential-visible cohort and its denominator. Historical facts can be admitted independently of contemporaneous discovery. Incomplete scans do not establish owner-wide absence. `repository_present` is 1 or 0 only for an evidenced presence or absence in the defined scope.

`metadata/repositories.csv` is a separate latest descriptive view keyed by repository ID. It contains the qualified label, description, creation time, visibility, archive and fork flags, observation time and clock basis. The timestamp identifies the retained descriptive state. `metadata/history/<repository_id>/YYYY.csv` records dated changes in the descriptive vector. The `date_utc` and `observed_at` record the reporting day and its acquisition clock. Archived observations also carry the source Git commit. Description history records observed values. Calendar discovery still defines the credential-visible cohort.

## Dated repository state

State files contain complete submitted vectors by family and evidence source. A vector records absolute values and their coverage, which can include partial, unobserved, or unavailable measurements. The repository ID and date come from the file path. Family is determined by the metric.

```csv
source,metric,file_type,role,kind,item,value,status,observed_at,time_basis,expected
```

| Family | Scope |
| --- | --- |
| `stock_tree` | Tree topology, file types and roles, tracked bytes, text, and LFS coverage. |
| `stock_reachable` | Commits reachable from the selected head. |
| `metadata` | GitHub repository size, stars, forks, and subscribers. |
| `github_push` | GitHub's last reported push instant, `github_pushed_at`. |
| `languages` | Official GitHub Linguist snapshot. |
| `legacy_reachable` | Retained reachability with its original population, when available. |

The `observed` source contains actual acquisitions. The `reconstructed` source contains Git-derived stock. The two sources coexist independently on the same date. Each contiguous source and family block starts with an explicit `source`. Blank source cells continue that block. `=` in `observed_at` or `time_basis` repeats the preceding nonblank value in the same block. A blank clock field remains blank. Use the repository ID to join the latest or dated descriptive metadata when a name is needed.

State coverage keeps the measurement status and any admitted `expected` denominator. A denominator counts the population covered by the corresponding control. For example, text coverage counts eligible files and does not establish coverage by lines or bytes. A `stock_tree` reconstruction range with a keyed tree basis can carry `reason=unsupported_encoding` when all other tree measurements are settled and the only remaining text limitation is an unsupported encoding. The reason is projected onto its incomplete Stock text control. The range still confirms the applicable state on its inclusive dates. Retryable operational reasons remain in run output and protected diagnostics.

Within a source and family the writer stores a changed vector as a new dated block. A `coverage.state` row confirms a preceding observed vector on one date, including its coverage. `coverage.state_cohort` confirms one family for the positive members of complete same-day discovery, minus the IDs in `basis`. It shares a time basis and uses the earliest acquisition clock among its members as a conservative bound. Standalone confirmations identify the repositories that have individual evidence outside that group. The state file supplies the evidence for its own date.

As-of selection resolves each family and source on its own timeline. A date without a direct block, confirmation or applicable reconstruction range leaves the preceding vector as last known. A historical correction that would affect a later confirmation materializes that confirmation's original vector at the later date, preserving its acquisition clock and evidence.

### Empty flow channels

`history.empty` combines the census channel proof and empty flow when they share the same clock, label and basis. `flow.empty` encodes empty flow whose channel proof is separate or absent. Both require a complete census with a zero channel count. When the marker carries a basis, it must match the channel census basis. An archived marker without a basis keeps its original coverage and clocks without attesting to membership equivalence. The marker expands to zero distinct paths and applicable zero flow controls. With `text_disabled`, both text controls expand to unmeasured coverage. A zero operation count in a nonempty channel retains its ordinary flow controls.

## Time and source populations

| Population | Partition and observation clock |
| --- | --- |
| Owner scan and provider stock | Normal collection targets the latest closed UTC day at startup. The clock describes observed acquisition and can fall after that day. |
| Material stock and reachable commits | Selected default head or observed empty state. A running or future-committer-date commit can already belong to the head stock. |
| Git activity | UTC committer date within the selected default-head reachable graph. The fact clock records acquisition or measurement. A range refresh records a subsequent verification separately. Later merges and rewrites can amend earlier dates. |
| Daily Traffic | Date of the UTC bucket returned by GitHub. The latest fully closed UTC day at startup sets the upper bound for the whole run. Each views or clones pair has one acquisition clock and its own control. |
| Rolling audience | One admitted GitHub top list associated with the normal collection day. Source windows overlap. A nominal 14-day basis does not establish exact endpoints. |

Git reconstruction uses inclusive closed UTC dates and one verified default head per repository and plan. Full history begins at the earlier of the first reachable commit date and the repository's GitHub creation date for census and flow. Dated stock starts on or after creation and requires a selected state. It follows the first-parent chain and selects the nearest-to-tip commit whose UTC committer date is on or before the reporting day. The resulting tree describes that selected commit. The historical GitHub default head, commits lost to rewrites, official Linguist bytes, provider statistics and Traffic require independent source observations. Archive recovery can use preserved provider and audience evidence with its original provenance and admission rules.

## Metric populations and reducers

| Population | Metric semantics |
| --- | --- |
| GitHub state | `github_repository_size_kb` in the provider's reported unit, plus `stars`, `forks`, `subscribers`, and the separately clocked `github_pushed_at`. Select each source family independently. |
| Git head and tree | `reachable_commits` is the count at the selected head. `files_present` counts tracked blob paths, including symlink blobs. `file_bytes_present` sums exact stored blob bytes per path. `directories_present` excludes the root. `gitlinks_present` is a separate count of submodule references. `symlinks_present` can be derived from complete file tuples. |
| Stock text and LFS | `text_lines_present` counts decoded LF segments, including a final nonempty segment without newline. `text_characters_present` counts Unicode code points, including a leading BOM. The decoder accepts strict UTF-8, BOM-identified UTF-16 and UTF-32, and encodings justified by `classification/text_encodings.json`. `lfs_declared_payload_bytes_present` sums valid pointer declarations when enabled. Stored blob bytes and declared payload bytes have distinct units of observation. |
| Linguist | `github_language_bytes` records GitHub's filtered, potentially lagged byte snapshot. It is independent of pinned Observatory material quantities. |
| Git census | `commits` counts reachable distinct commits on a closed UTC event date. The ordinary channel includes root and one-parent commits. The two disjoint parent-count classes can be summed for canonical commit count. |
| File operations | File changes use the empty tree for root commits, the sole parent for ordinary commits and the first parent for merges. Operations are counted per commit and attributed to a primary endpoint. A deleted path uses the source. Other operations use the destination. The native Git policy detects exact-content moves and copies. An edited move can appear as an addition and a deletion. Integration volume and ordinary change volume remain separate. `unique_changed_paths` is a distinct primary path count for one repository, day and channel. A period sum is called path-days. |
| Flow bytes and text | `file_bytes_before` and `file_bytes_after` sum full endpoint blob bytes across occurrences. Deleted text is attributed to the old tuple and inserted text to the new tuple. Git Myers with zero context compares decoded LF segments and counts their Unicode code points and bytes in each endpoint's original encoding. A recoding that preserves the decoded text changes only the physical byte measurements. Binary content, symlink payloads and submodule references fall outside eligible text. Unreadable eligible content keeps missing coverage. |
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

The measurement fingerprint includes file-type rules, material-role rules and path-specific encoding rules. Protected role overrides use the `roles` section and can constrain rules by `file_types`. Analytical mapping files are read at query time and have no effect on measurements or checkpoints.

## Evidence coverage

| Status | Meaning |
| --- | --- |
| `complete` | The declared measure and population were observed. |
| `partial` | Evidence covers a subset or an unresolved part of the population. Any numeric fact is a known subtotal. |
| `unavailable` | An attempted applicable observation could not be obtained. |
| `not_observed` | Measurement or verification has not been performed in the declared scope. This includes deferred replay. |
| `not_applicable` | The source or measure falls outside the declared population. |

Coverage controls carry a reusable scope status and, where established, its defined count. Tree enumeration, byte measurement, text and LFS have separate coverage. The side-specific flow controls distinguish operations, distinct paths, before/after bytes and removed/inserted text. An allowed material-bucket control can express a narrower exception. The descriptor connects a fact to its scope.

A zero must be measured or derivable from complete applicable exhaustive coverage. The complete control restores omitted scalar zeros for provider metadata, tree topology, head reachability and commit counts. Complete daily Traffic restores a zero pair when both physical quantities are absent. Positive quantities, independent evidence and known subtotals under incomplete coverage retain their rows. Material vectors remain sparse within the applicable material control. A missing rolling item or an unavailable scope provides no numeric value.

The collector admits the first valid views and clones observation for the selected closed UTC date. A missing target bucket gives `bucket_omitted`. A repeat run may complete an unresolved family while that date is still the target. The UTC day in progress at startup stays excluded even if the run crosses midnight.

A later verified daily views response may complete an earlier `coverage.traffic_views` control only when its status is `not_observed` and its reason is `bucket_omitted`. The exact UTC day must fall within the 14 closed days preceding acquisition. The returned `views` and `unique_views` pair retains its original calendar date and shares the new acquisition clock with that repository's target-day views control. Confirmed pairs including zeros, dates without a recorded omission, failed requests and historical clones remain unchanged.

The rolling paths and referrers are the independently returned top lists for the selected date. They require verified public visibility and disclose only admitted navigation labels. Private aggregate views and clones may be recorded when authorized.

Each complete Git census reports both channels. A matching `basis` between the channel census and flow establishes membership equivalence. Equal counts and equal clocks are insufficient to establish equivalence. Equivalent measurements retain their acquisition clock. A verified membership change replaces the census and withdraws superseded flow quantities. A deferred replacement carries explicit pending coverage. Archived flow without a basis retains its measured amounts, clocks and coverage. It can contribute to ordinary queries and has no verification time for a query with a reconciliation watermark.

In normal collection, `coverage.history_refresh` records a subsequent verification in its `observed_at` field. The inclusive range attests to admitted census evidence, compact empty spans and reconciled events, including pending flow replacements. Dates without independent census evidence or an applicable empty span remain unknown. Set `history_after` to require sufficient acquisition or verification evidence. A failed graph acquisition leaves prior evidence and verification time intact. A `coverage.reconstructed_range` control belongs to the range end and covers inclusive dates. Its `history` scope confirms an empty census. Its `flow` scope confirms an empty census and file flow. Explicit daily evidence takes precedence. The stock scopes `stock_tree` and `stock_reachable` confirm the applicable reconstructed state across dates with the same vector and retain its measurement limitations. These ranges establish Git evidence independently of portfolio discovery. Select explicit repository IDs for historical aggregate queries whose discovery coverage is absent.

A reconstructed `stock_tree` range can carry a keyed proof scoped to the repository. The first 16 hexadecimal characters identify its key namespace, and the remaining 48 identify the selected tree within that namespace. Within a namespace, a different proof establishes a different tree. A missing proof or a different namespace leaves tree identity unresolved. A weaker repeat measurement retains the stronger vector when the tree is the same. A verified change of tree admits the new vector with its own coverage. When identity is unresolved and coverage regresses, the prior acquisition and its clock remain in the archive and the rerun supplies no new confirmation. Ranges outside the requested replacement keep their original evidence.

## Reading and publication

`scripts/analytics.py` opens explicit dates and applicable repository scopes before reducing values. A query returns an exact result where coverage warrants it and exposes known subtotals with coverage information. For material metrics, `language` and `format_group` selectors map the stored file type through `classification/languages.json` and `classification/format_groups.json`. The `role_group` value `Data` combines the `data` and `collected_data` roles. For `github_language_bytes`, select the provider label by `item`. The active portfolio rules in `classification/repository_groups.json` apply by stable ID to every queried date. Unassigned repositories land in Others with an explicit unassigned indicator. Overlapping cohorts use set union for a combined denominator. A rolling source list is exposed separately from additive event queries.

```bash
PYTHONPATH=scripts python -c "from analytics import query; print(query('observations', 'files_present', '2026-11-30').exact)"
```

For state, `snapshot="partition"` requires a confirmed block for the requested date. `snapshot="as_of"` can return a `last_known` result for previously measured state and exposes the chosen date and source. `snapshot_source="reconstructed"` selects the Git-derived stock timeline. The default source is `observed`.

The publisher validates state blocks, calendar confirmations and the remote base. Normal collection stages its admitted changes. Historical publication binds a validated candidate to its base and verification report and reconciles the changed evidence with current `main`. Independent Traffic, observed stock and descriptive observations keep their original provenance. A conflicting change to the same evidence stops publication. Git publication advances the branch in one fast-forward.

Operational state and raw source material stay out of public data. The optional protected checkpoint records its confirmed publication commit and observation tree. Reuse requires the same observation tree and authorization scope. Analytical rule edits leave that tree intact. The checkpoint retains only permitted aggregate progress, private fingerprints and the minimal pinned Git references needed for renewal. The per-channel public basis and the private membership fingerprint have separate uses. A cold collection rebuilds the required Git evidence when the checkpoint is missing, damaged or incompatible with the active structure. A checkpoint advances after remote confirmation, with a conditional write against the observed object ETag or confirmed absence.

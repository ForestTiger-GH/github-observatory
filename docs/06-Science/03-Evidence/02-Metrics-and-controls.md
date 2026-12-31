# Field register for measurements and their controls

The 31 December 2026 catalog has 48 statistical names, 25 controls and three compact forms. Start with a name in either of the first two columns. Read the control's population before using the statistical value. A dash means no name in that role. A common control identifies a relationship. It does not imply that every admissible observation has that row or that every member inherits the same status.

1. Choose the population and provider observation.
2. Select a Git census or stock.
3. Identify the channel, endpoint and unit of a change.
4. Distinguish daily audience from returned lists.
5. Interpret confirmations and compact records.

## 1. Discovery and provider observations

**1.1.** Each entry is local to one reporting day in one archive revision. Unless a row has group scope, select the stable repository ID. The [coverage rules](01-Amounts-and-coverage.md) distinguish a missing amount from zero. For discovery, count positive IDs once per traversal. Summing over dates counts presences on dates. A distinct repository count requires a union of stable IDs.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.discovery` | `repository_present` | One observer's owner traversal counts repositories. A recorded ID has evidenced presence 1 or absence 0. Only a complete traversal can support absence from that set. |
| `coverage.metadata` | `github_repository_size_kb`, `stars`, `forks`, `subscribers` | Status of one counter snapshot. Select provider kB and counts of stars, forks and subscribers separately. |
| — | `github_pushed_at` | Independently clocked push instant for one explicit ID and day. Select one instant, preserving the last-known qualification if carried. |
| `coverage.github_languages` | `github_language_bytes` | Number of language items versus reported bytes per language label. Select the whole map, then one label or the sum over disjoint labels. |

**1.2.** Select one confirmed state per source, repository and family, or disclose the explicit use of prior state. Only then add comparable counts or sizes across disjoint subjects. Adding fork counts measures reported fork counts across the selected subjects. It does not establish a distinct population of authors. A repeated snapshot does not measure new activity. The [provider definitions](../01-Observation/02-Provider-state-and-description.md) explain why size, reported language bytes and local measurements can disagree.

## 2. Git history, preserved counts and selected state

**2.1.** Event dates use UTC committer time on the [selected graph](../02-Git-measurement/01-Commit-graphs-and-dated-state.md). The two channels are `non_merge` for zero or one parent and `merge_first_parent` for multiple parents. A count of commits defaults to both. The two classes are disjoint on a common census. A verification cutoff can disqualify an older otherwise usable measurement.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.history` | `commits` | Repository census in commits across both channels. Add one count per chosen channel on disjoint dates. Across repositories the same object can contribute once per repository. |
| `coverage.history_channel` | — | Channel proof and clock status within that census. Compare membership before attaching file evidence. |
| `coverage.history_refresh` | — | Later verification status for the repository over inclusive dates. It supplies no missing count or file measurement. |
| — | `legacy_observed_commits`, `legacy_commits_with_unknown_changed_files` | Earlier event-day counts of observed commits and of the subset lacking file detail. Add each only within its own earlier scope. |
| — | `legacy_changed_file_occurrences` | Earlier known file occurrences by event day. The missing-detail commit count limits interpretation. It cannot tell how many files are missing. |
| — | `legacy_reachable_commits` | Earlier selected stock in commits. No implication about current head membership. |

**2.2.** Never add an earlier series to the corresponding modern one without a justified partition. Equal counts cannot prove equal members. A [recheck of history](../02-Git-measurement/02-History-replacement-and-verification.md) can withdraw file evidence while leaving a count unchanged.

**2.3.** For stock choose one head state per ID and source. Reachability and tree are separate families. Observed head stock can contain commits whose event days are still open. Reconstructed stock uses the selected first-parent state. A material entry specifies the joint file type, role and kind. Sum disjoint tuples of the same selected vector or use one supported overall scalar.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.stock_reachable` | `reachable_commits` | Status of the selected head or proved empty state. Count reachable commits once within that repository graph. |
| `coverage.stock_tree` | `directories_present`, `symlinks_present`, `gitlinks_present` | Enumerated tree entries versus nonroot directories, symlink files and submodule references. Symlinks also count as blob paths. |
| `coverage.stock_files_detail` | `files_present` | File population versus tracked blob paths by material. Repeated content at two paths counts twice. |
| `coverage.stock_bytes` | `file_bytes_present` | Files with measured sizes versus total stored blob bytes over those paths. |
| `coverage.stock_text` | `text_lines_present`, `text_characters_present` | Eligible files covered versus decoded LF segments and Unicode code points. |
| `coverage.stock_lfs` | `lfs_declared_payload_bytes_present` | Files covered by pointer inspection versus declared external payload bytes. This establishes neither retrieval nor existence of the payload. |

**2.4.** A complete enumeration cannot by itself establish the sizes or decoding of every entry. A complete file split can establish the number of symlinks by selecting that kind. A previous total of all files alone cannot. A declared payload of 91 bytes provides no measurement of the pointer's own size.

## 3. File activity

**3.1.** Select one explicit channel for all file activity in a question. Count occurrences per commit. Add over nonoverlapping compatible repository-days and disjoint material tuples except for the distinct-path measure. The [change rules](../02-Git-measurement/03-File-stocks-and-change-operations.md) explain how the comparison parent and primary endpoint determine attribution.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.flow_operations` | `files_added`, `files_modified`, `files_deleted`, `files_renamed`, `files_copied`, `files_type_changed`, `files_unknown`, `file_change_occurrences` | Occurrences at the primary material tuple. The first seven are disjoint classes. The last is their total when the split is complete. Use one representation of the total. |
| `coverage.flow_paths` | `unique_changed_paths` | Distinct primary paths within one repository, day and channel. No file filter. Combining counts requires the explicit path-days reduction. |
| `coverage.flow_before` | `file_bytes_before` | Measured source blob endpoints versus full old bytes by source tuple. |
| `coverage.flow_after` | `file_bytes_after` | Measured destination blob endpoints versus full new bytes by destination tuple. |
| `coverage.flow_text_removed` | `lines_deleted`, `characters_deleted`, `text_bytes_deleted` | Eligible source endpoints covered versus removed LF segments, code points and bytes in that side's encoding. |
| `coverage.flow_text_inserted` | `lines_added`, `characters_added`, `text_bytes_added` | Eligible destination endpoints covered versus inserted LF segments, code points and bytes in that side's encoding. |

**3.2.** A deletion has only a source, an addition only a destination. An operation with both can cross categories. For a copy both blobs can have equal size while an extra file appears in stock. A recoding can change endpoint sizes without any changed decoded segments. Use [text and encoding](../02-Git-measurement/04-Text-segments-and-encoded-bytes.md) to decide whether both sides were eligible and measured. Confirm [classification](../02-Git-measurement/05-Material-roles-and-aggregation.md) before treating an assigned category as actual purpose.

## 4. Audience

**4.1.** A day belongs to the provider bucket for daily traffic. For a rolling observation it identifies the associated acquisition with its own source window. A unique count is confined to one explicit repository, one date and, where applicable, one item. No distinct union follows across any of those keys.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.traffic_views` | `views`, `unique_views` | Status of one dated views pair. Add visits across comparable disjoint buckets. Keep source unique viewers within the bucket. |
| `coverage.traffic_clones` | `clones`, `unique_clones` | Status of one dated clone pair. Add comparable clone counts. Keep source uniques within this separate bucket. |
| `coverage.traffic_referrers` | `referrer_views`, `referrer_unique_views`, `referrer_rank` | List coverage in items. Select views, unique visitors or recorded position for a particular admitted referrer. |
| `coverage.traffic_paths` | `path_views`, `path_unique_views`, `path_rank` | Independently returned list in items. Select views, unique visitors or recorded position for one admitted repository path. |

**4.2.** Each list admits at most ten items. A recorded position runs from 1 to 10 and cannot recur in that list. A missing position cannot be deduced from storage order. Do not sum positions, overlapping windows or the two lists. A [late views correction](../01-Observation/04-Daily-traffic-and-late-views.md) gives no corresponding clone or [rolling item](../01-Observation/05-Rolling-paths-and-referrers.md) evidence.

## 5. Confirmations, intervals and compact forms

**5.1.** These names describe how to resolve the preceding evidence. A confirmation can date a partial vector without completing its inner measurements. A marker expands according to its type before any reduction.

| Control or form | Statistical value | Population, unit and use |
| --- | --- | --- |
| `coverage.state` | — | Status confirming one observed family for one ID on one day. Follow it to that family's vector. |
| `coverage.state_reconstructed` | — | Corresponding confirmation for reconstructed Git reachability or tree only. |
| `coverage.state_cohort` | — | Compact observed confirmation for one family shared by positive members of complete discovery less stated exclusions. Its clock is a group bound. |
| `coverage.reconstructed_range` | — | Status covering inclusive dates for one ID and named scope. History alone, history with empty flow, selected reachability and selected tree support different answers. |
| `flow.empty` | — | Compact zero-channel flow record with separate or absent channel proof. Check the census and text qualification. |
| `history.empty` | — | Compact channel proof combined with matching empty flow. The census remains necessary. |

**5.2.** The catalog describes possible evidence. The archive through 30 December contained 67 names in physical files and 67 after local expansion. The three compact names disappeared. Individual observed confirmations, symlink counts and gitlink counts appeared. Six other names appeared in neither set. They correspond to individual reconstructed confirmations, explicit operation totals, type changes, unknown operations, legacy reachability and declared large-file payload bytes. An unused name alone proves neither zero activity nor lack of a usable derived answer.

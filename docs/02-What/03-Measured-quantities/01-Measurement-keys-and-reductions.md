# Measurement keys, units and permitted reductions

A claim about 200 lines and a control reporting four measured files answer different questions. Resolve each name in the tables below. Follow the direct control at the specified grain, then test whether the population, source and dates support the intended reduction.

This candidate inherits the December 2026 descriptor set. Its rules here are FIXED. Each table row defines a separately addressable member of the rule above it. Use the rule key followed by `#` and the exact name with any dot replaced by an underscore. For example, `W-SCAN-FIELDS#coverage_discovery` describes the count behind a traversal.

1. Locate a value and its direct support.
2. Select an observer, counter or provider map.
3. Distinguish event census, archive evidence and Git stock.
4. Choose the correct endpoint of a file change.
5. Keep dated and rolling audience measures separate.
6. Identify confirmations, intervals and compact forms.

## 1. How to read a name

**1.1.** `W-MEASUREMENT-KEY` **Inherited.** Resolve one archive edition and one UTC reporting day. Within that boundary the key comprises the stable [repository ID](../02-Repository-population/01-Repository-identity-and-discovery.md), metric and all applicable coordinates. Select the state source separately for a snapshot. All inapplicable coordinates are blank. Use the following meanings for the grain column.

| Grain | Additional conditions beyond name and date |
| --- | --- |
| portfolio | One owner traversal, no repository ID |
| repository | One ID |
| channel | One ID and either `non_merge` or `merge_first_parent` |
| material | One ID and the joint file_type, role and kind for detail |
| material_channel | Material with one explicit channel |
| language | One ID and a provider language in item |
| item | One ID and the admitted path or referrer in item |
| state_family | One ID and a state family in item |
| state_cohort | One confirmed observed family in item, shared across eligible IDs, no ID on the form |
| reconstructed_range | One ID and one reconstruction scope in item, on the inclusive end date |

A material control can govern the common population without a tuple or a narrower exception with the full tuple. A legitimate independent total can also have no tuple. No one- or two-axis detail qualifies. A label, clock, measurement basis, exclusion list or row number never supplies a second key.

**Check.** For one ID, date and metric, an observed tree and a reconstructed tree have separate state. Two different labels on the same calendar key do not produce two measurements. A partial tuple such as role alone cannot identify stored detail, even though a reader can select by role.

**1.2.** `W-REDUCTION` **Inherited.** A dash in Direct control means no direct descriptor reference. A fact still requires its own admission grounds. Use the named control's grain, preserving ID and channel only where that control takes them. Check the common scope and any applicable joint exception. A direct reference authorizes neither a sum nor a zero by itself.

| Use | Permitted operation |
| --- | --- |
| identity | Select a Boolean, count positive subjects once in scope, use set union for distinct IDs |
| additive | Add homogeneous occurrences or quantities once across compatible disjoint contributions |
| selection | Choose the observation first. Only comparable extensive amounts can then be added over disjoint parts or subjects. Never sum instants or ranks. |
| unique | Keep the count in one returned scope. No distinct union by addition. |
| path_days | Keep distinct paths within a repository, date and channel. Require an explicit path-days interpretation to combine counts. |
| control | Read the status and any count in its own unit. Never add it to observations. A status unit has no numerical amount. |
| form | Interpret the marker before reduction. It has no statistical amount of its own. |

**Check.** For two dates with the same three paths in one channel, six path-days coexist with three distinct paths in this example. The two counts alone cannot determine that union. A single ID with seven stars on each date has two observations of seven. It has no implied fourteen-star stock.

## 2. Discovery and provider state

**2.1.** `W-SCAN-FIELDS` **Inherited.** Discovery identifies the credential-visible owned set. A traversal count qualifies membership through an observer and date. The presence value itself is by ID.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.discovery` | discovery | portfolio | discovery | control | repositories | — |
| `repository_present` | discovery | repository | discovery | identity | presence | `coverage.discovery` |

**Check.** With two completed traversal members 11 and 12, the control counts two and the two values are each one. The count cannot stand in for the two IDs. On a partial traversal the absence of 12 proves no negative.

**2.2.** `W-PROVIDER-FIELDS` **Inherited.** Select independently observed state for counters, push and languages. The family label metadata here concerns four quantities. The descriptive catalog is separate. A language control counts admitted labels. Provider kilobytes retain the reported unit.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.metadata` | metadata | repository | snapshot | control | status | — |
| `github_repository_size_kb` | metadata | repository | snapshot | selection | github_kb | `coverage.metadata` |
| `stars` | metadata | repository | snapshot | selection | stars | `coverage.metadata` |
| `forks` | metadata | repository | snapshot | selection | forks | `coverage.metadata` |
| `subscribers` | metadata | repository | snapshot | selection | subscribers | `coverage.metadata` |
| `github_pushed_at` | github_push | repository | snapshot | selection | instant | — |
| `coverage.github_languages` | languages | repository | snapshot | control | items | — |
| `github_language_bytes` | languages | language | snapshot | selection | bytes | `coverage.github_languages` |

**Check.** Size 8, stars 7, forks 2 and subscribers 3 satisfy four distinct positions. Their complete control does not confirm a push or language observation. Two labels containing 600 and 400 bytes yield two items and 1,000 reported bytes. Neither quantity replaces the 8 provider kB. A returned push is one UTC instant, even with no admitted map.

## 3. Git event and stock fields

**3.1.** `W-CENSUS-FIELDS` **Inherited.** For Git events use the UTC committer day in one selected reachable graph. The common census counts both disjoint parent-count classes. The channel control supports membership. A refresh records a subsequent verification over inclusive dates in its own scope.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.history` | history | repository | event | control | commits | — |
| `coverage.history_channel` | history | channel | event | control | status | — |
| `commits` | history | channel | event | additive | commits | `coverage.history` |
| `coverage.history_refresh` | history_refresh | repository | event | control | status | — |

**Check.** Seven root or one-parent events and two merges give nine for that ID and day. The two channel proofs and later verification do not add events. Substituting another set of seven does not prove that the old file measurements apply.

**3.2.** `W-EARLIER-FIELDS` **Inherited.** Preserve earlier observed event counts only in their original population. Keep the separately retained reachability stock under the observed state family `legacy_reachable`. No direct control from a new graph applies to any of these names.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `legacy_observed_commits` | legacy | repository | event | additive | commits | — |
| `legacy_commits_with_unknown_changed_files` | legacy | repository | event | additive | commits | — |
| `legacy_changed_file_occurrences` | legacy | repository | event | additive | occurrences | — |
| `legacy_reachable_commits` | legacy | repository | snapshot | selection | commits | — |

**Check.** An earlier record with five commits, two lacking file evidence and twelve known changes establishes neither seven commits nor a complete change total. A reachable count of 50 is a stock. It cannot fill an event gap or supplement a current graph count.

**3.3.** `W-STOCK-FIELDS` **Inherited.** Select the observed or reconstructed source. Within the stock family, choose state for `stock_reachable` and `stock_tree` separately. The former counts reachable commits. The latter covers tree entries, tracked paths and distinct size, text and optional pointer populations. A repeated blob at two paths contributes twice. The tree root is excluded.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.stock_reachable` | stock | repository | snapshot | control | status | — |
| `reachable_commits` | stock | repository | snapshot | selection | commits | `coverage.stock_reachable` |
| `coverage.stock_tree` | stock | repository | snapshot | control | tree_entries | — |
| `directories_present` | stock | repository | snapshot | selection | directories | `coverage.stock_tree` |
| `symlinks_present` | stock | repository | snapshot | selection | files | `coverage.stock_tree` |
| `gitlinks_present` | stock | repository | snapshot | selection | gitlinks | `coverage.stock_tree` |
| `coverage.stock_files_detail` | stock | material | snapshot | control | files | — |
| `files_present` | stock | material | snapshot | selection | files | `coverage.stock_files_detail` |
| `coverage.stock_bytes` | stock | material | snapshot | control | files | — |
| `file_bytes_present` | stock | material | snapshot | selection | bytes | `coverage.stock_bytes` |
| `coverage.stock_text` | stock | material | snapshot | control | files | — |
| `text_lines_present` | stock | material | snapshot | selection | lines | `coverage.stock_text` |
| `text_characters_present` | stock | material | snapshot | selection | codepoints | `coverage.stock_text` |
| `coverage.stock_lfs` | stock | material | snapshot | control | files | — |
| `lfs_declared_payload_bytes_present` | stock | material | snapshot | selection | bytes | `coverage.stock_lfs` |

**Check.** A selected state with 40 reachable commits, one nonroot directory, two symlink blobs, three regular files and one submodule reference has seven tree entries and five blob paths. Suppose one regular file is text with two lines and nine code points, one is binary and the last is unreadable and unsized. With both inspections enabled and the other four sizes known, expect coverage of 5/5 for file count, 4/5 for bytes, 1/2 for text and 2/3 for pointer inspection. No declared payload among the two inspected gives a subtotal of zero. It does not settle the third file or the total stored bytes.

## 4. File activity

**4.1.** `W-OPERATION-FIELDS` **Inherited.** Each change occurrence is relative to the designated parent and has one primary endpoint. Select one channel. The seven disjoint classes and their total describe the same population. Distinct paths use the primary path within the ID, day and channel, without a material coordinate.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.flow_operations` | flow | material_channel | event | control | occurrences | — |
| `files_added` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_modified` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_deleted` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_renamed` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_copied` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_type_changed` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `files_unknown` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `file_change_occurrences` | flow | material_channel | event | additive | occurrences | `coverage.flow_operations` |
| `coverage.flow_paths` | flow | channel | event | control | paths | — |
| `unique_changed_paths` | flow | channel | event | path_days | paths | `coverage.flow_paths` |

**Check.** Counts of 1, 2, 3, 4, 5, 6 and 7 respectively in the displayed class order give 28 occurrences. If two modifications repeat one primary path and every other primary path is different, expect 27 distinct paths. A total of 28 by itself cannot assign any of the seven class counts. A zero for every class would contradict the total.

**4.2.** `W-ENDPOINT-FIELDS` **Inherited.** Before and removed use the old endpoint's tuple. After and inserted use the new endpoint's tuple. The first two byte measures use full blobs. The other byte measures use changed decoded segments in the respective source encoding. Counts of endpoint occurrences govern the coverage of all four populations.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.flow_before` | flow | material_channel | event | control | endpoints | — |
| `file_bytes_before` | flow | material_channel | event | additive | bytes | `coverage.flow_before` |
| `coverage.flow_after` | flow | material_channel | event | control | endpoints | — |
| `file_bytes_after` | flow | material_channel | event | additive | bytes | `coverage.flow_after` |
| `coverage.flow_text_removed` | flow | material_channel | event | control | endpoints | — |
| `lines_deleted` | flow | material_channel | event | additive | lines | `coverage.flow_text_removed` |
| `characters_deleted` | flow | material_channel | event | additive | codepoints | `coverage.flow_text_removed` |
| `text_bytes_deleted` | flow | material_channel | event | additive | bytes | `coverage.flow_text_removed` |
| `coverage.flow_text_inserted` | flow | material_channel | event | control | endpoints | — |
| `lines_added` | flow | material_channel | event | additive | lines | `coverage.flow_text_inserted` |
| `characters_added` | flow | material_channel | event | additive | codepoints | `coverage.flow_text_inserted` |
| `text_bytes_added` | flow | material_channel | event | additive | bytes | `coverage.flow_text_inserted` |

**Check.** Delete two text and two binary blobs. Add one text and two binary blobs on different paths with unrelated content. With every endpoint measured the four controls in table order count 4, 3, 2 and 1. In a separate modification replace a UTF-8 line containing é and LF with one containing two ASCII letters and LF. The deleted triple is one line, two code points and three bytes. The inserted triple is one line, three code points and three bytes. An unchanged second line increases both full sizes without affecting these triples.

## 5. Audience

**5.1.** `W-DAILY-FIELDS` **Inherited.** A count and its unique quantity share one exact returned UTC bucket. The unit labels views and clones identify their source families. The unique row in each records the provider's corresponding distinct count for that one repository-day.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.traffic_views` | views | repository | event | control | status | — |
| `views` | views | repository | event | additive | views | `coverage.traffic_views` |
| `unique_views` | views | repository | event | unique | views | `coverage.traffic_views` |
| `coverage.traffic_clones` | clones | repository | event | control | status | — |
| `clones` | clones | repository | event | additive | clones | `coverage.traffic_clones` |
| `unique_clones` | clones | repository | event | unique | clones | `coverage.traffic_clones` |

**Check.** Two complete view pairs of 5 and 3, then 4 and 3, give nine views. Six distinct viewers for the period do not follow. One complete clone pair of 2 and 1 beside a missing second clone bucket gives two known clones. Neither views control can complete that series.

**5.2.** `W-LIST-FIELDS` **Inherited.** Select one independently admitted list at one acquisition for one repository. Its control counts items. An item's rank is its returned position when known. A referrer and a repository path can describe the same visit.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.traffic_referrers` | referrers | repository | rolling | control | items | — |
| `referrer_views` | referrers | item | rolling | selection | views | `coverage.traffic_referrers` |
| `referrer_unique_views` | referrers | item | rolling | unique | visitors | `coverage.traffic_referrers` |
| `referrer_rank` | referrers | item | rolling | selection | position | `coverage.traffic_referrers` |
| `coverage.traffic_paths` | paths | repository | rolling | control | items | — |
| `path_views` | paths | item | rolling | selection | views | `coverage.traffic_paths` |
| `path_unique_views` | paths | item | rolling | unique | visitors | `coverage.traffic_paths` |
| `path_rank` | paths | item | rolling | selection | position | `coverage.traffic_paths` |

**Check.** A referrer at rank two with 5 views and 4 visitors and a path at rank one with 5 views and 3 visitors have separate positions, audiences and list sizes. No claim of ten visits, seven visitors or a common rank follows. An absent third item does not have a measured zero.

## 6. Supporting evidence

**6.1.** `W-SUPPORT-FIELDS` **Inherited.** A confirmation concerns a particular family, including its limitations. The observed vocabulary is stock_tree, stock_reachable, metadata, github_push, languages and legacy_reachable. Only the two Git stock families can have reconstructed state. The event designation for a range identifies a dated control. Its item determines whether it supports an empty history, an empty history with flow, or reconstructed state for stock_tree or stock_reachable. A compact form carries no new count.

| Name | Family | Grain | Time | Use | Unit | Direct control |
| --- | --- | --- | --- | --- | --- | --- |
| `coverage.state` | state_check | state_family | snapshot | control | status | — |
| `coverage.state_reconstructed` | state_check | state_family | snapshot | control | status | — |
| `coverage.state_cohort` | state_check | state_cohort | snapshot | form | marker | — |
| `coverage.reconstructed_range` | reconstructed_range | reconstructed_range | event | control | status | — |
| `history.empty` | history | channel | event | form | marker | — |
| `flow.empty` | flow | channel | event | form | marker | — |

**Check.** A shared observed confirmation over 11, 12 and 13 excluding 12 covers only 11 and 13. An individual reconstructed tree confirmation for 12 cannot supply the missing observed confirmation. An individual observed tree confirmation can. A history-only range supports no file amount. An empty flow marker requires a matching zero census. Only the combined history marker also carries the channel proof. An earlier unkeyed marker cannot certify membership equivalence. Neither can settle text explicitly left unmeasured.

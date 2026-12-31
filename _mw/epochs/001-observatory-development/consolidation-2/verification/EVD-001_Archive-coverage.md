# Archive structure and coverage at H

H is the Observatory commit in coverage/SRC-001. Observation tree `0d604bb279ce916169293b3c08dd8b7061d55a09` and descriptive tree `da3927f059a3bc88d7c38475cc77dbe58810101a` delimit this read. The question is whether each physical family has a usable interpretation path and what would be missed by counting files or decoding only present rows.

## Physical census

Enumerate both trees recursively and require equality to the local file sets. Parse CSV with strict UTF-8 quoting, preserve embedded newlines and use the path date. Count data records excluding headers. Use Python 3.12.16 and Git 2.56.1 locally. All 1,517 current files entered the checks below.

| UTC year | Calendar files | Calendar records | State files | State records |
| --- | ---: | ---: | ---: | ---: |
| 2021 | 84 | 1,251 | 43 | 907 |
| 2022 | 26 | 53 | 1 | 24 |
| 2023 | 25 | 25 | 0 | 0 |
| 2024 | 24 | 24 | 0 | 0 |
| 2025 | 88 | 1,260 | 44 | 676 |
| 2026 | 334 | 82,936 | 808 | 48,490 |
| Total | 581 | 85,549 | 896 | 50,097 |

Both layouts span 2021-03-05 to 2026-12-30. These endpoints do not imply continuous physical or logical coverage. There are also 39 latest descriptive rows in one table and 50 changes across 39 history partitions from 2026-09-22 to 2026-12-30. Of those changes 46 use a run-start proxy and four a source observation. The current calendar, state, latest metadata and history have the same union of 39 IDs. Latest descriptive vectors match the last dated vectors on all six descriptive fields for each ID. This test excludes clocks and cannot establish past discovery.

## Decoding and proof

Run the read-only `publish.validate_observations(Path("observations"))` function from scripts on the full tree. It returned 896 state files after decoding, checking explicit confirmations against prior anchors, checking reconstructed stock at range start and reading metadata. Also round-trip every calendar with decode_day and encode_day and every state with decode_state and encode_state. All bytes matched. These checks share daily.py. A separate raw pass using csv.DictReader checked calendar key uniqueness, daily count/unique pairing and inequalities, and complete-discovery positive counts against the control. This is complementary author evidence. No check obtained provider ground truth or detected arbitrary errors common to the codecs.

Of 76 descriptors in 15 metric families, 25 are controls, three compact forms, 22 additive, 20 selections, four unique, one presence and one path-day reduction. Physical presence covers 67 descriptor names. After per-file expansion there are 187,780 rows and also 67 names, but the sets differ.

- The three physical forms are 483 state cohorts, 3,460 flow-only empty markers and 24 fused history markers. All empty markers carry a basis here. Cohorts expand to 14,206 individual observed confirmations. Symlink and gitlink quantities appear after expansion. These three logical names replace the three physical names in the count.
- Absent from both sets are `coverage.state_reconstructed`, `file_change_occurrences`, `files_type_changed`, `files_unknown`, `legacy_reachable_commits` and `lfs_declared_payload_bytes_present`. Check their supported variants with fixtures. The operation total may be derived, a range may confirm reconstructed state and a suppressed amount may be unknown.
- Calendar repetitions occur 40,887 times for repository, 16,405 for observed_at and 34,694 for time_basis. Blank source continues a state block on 46,733 rows. Expansion here excludes as-of carry, generation of per-date range answers and reconstruction of absent material combinations.

## Calendar evidence

Count expanded records and distinct physical partition dates per descriptor family. Cumulative totals and coverage percentages cannot be read from these counts.

| Family | Rows | Dates | First to last UTC partition |
| --- | ---: | ---: | --- |
| discovery | 3,673 | 387 | 2021-03-05 to 2026-12-30 |
| history | 10,985 | 384 | 2021-03-05 to 2026-12-30 |
| flow | 63,177 | 384 | 2021-03-05 to 2026-12-30 |
| legacy | 2,127 | 354 | 2021-03-05 to 2026-11-30 |
| history_refresh | 958 | 26 | 2026-12-05 to 2026-12-30 |
| reconstructed_range | 2,096 | 480 | 2021-03-06 to 2026-12-07 |
| state_check | 14,206 | 98 | 2026-09-23 to 2026-12-30 |
| views | 11,238 | 122 | 2026-08-31 to 2026-12-30 |
| clones | 10,734 | 122 | 2026-08-31 to 2026-12-30 |
| paths | 10,470 | 99 | 2026-09-22 to 2026-12-30 |
| referrers | 4,842 | 99 | 2026-09-22 to 2026-12-30 |

Group reconstruction controls by ID and item. Order inclusive ranges by start, test adjacent ends against next starts and require a compatible reconstructed anchor on or before every stock start. No overlaps or missing starting anchors were found. There are 305 flow ranges over 33 IDs covering 7,545 ID-days, 807 reachable ranges over 36 IDs and 984 tree ranges over 36 IDs, each stock family spanning 8,866 ID-days. All tree ranges carry a basis. Do not add across families or infer identical membership from equal totals. Test daily precedence and within-range changes separately.

There are 100 complete discovery dates, 287 marked unobserved and 194 partitions without a discovery control. Across the complete dates, each daily Traffic family differs from the set of positive membership IDs on 49 dates. Of 3,286 positive ID-days, 30 lack the family control. Another 103 controls are outside the corresponding positive sets. Count set differences separately per date and family. The presence of 3,746 controls per family across all dates cannot certify complete portfolio observations.

For 2026-12-02 discovery is unobserved. Querying views with implicit membership gives zero measured scopes, unknown denominator and no amount. Explicitly selecting the 35 IDs with a views control yields 35 complete scopes for that selected set. For 2026-12-11 implicit membership gives 36 of 37 and a subtotal. The omitted ID's recorded creation date follows the target. Restricting to 36 evidenced IDs changes the question. These two examples were queried locally. Neither estimates missing portfolio activity.

## State and limits

Count blocks by source and physical family independently. 305 state files contain both sources.

| Source | Family | Blocks | Distinct dates | First to last UTC partition |
| --- | --- | ---: | ---: | --- |
| Observed | github_push | 434 | 96 | 2026-09-22 to 2026-12-30 |
| Observed | languages | 184 | 78 | 2026-09-22 to 2026-12-30 |
| Observed | metadata | 475 | 99 | 2026-09-22 to 2026-12-30 |
| Observed | stock_reachable | 476 | 99 | 2026-09-22 to 2026-12-30 |
| Observed | stock_tree | 435 | 93 | 2026-09-22 to 2026-12-30 |
| Reconstructed | stock_reachable | 678 | 346 | 2021-03-05 to 2026-12-07 |
| Reconstructed | stock_tree | 682 | 345 | 2021-03-05 to 2026-12-07 |

Count non-complete control rows after expansion, including narrow material exceptions. One state block need not equal one control. Stock files detail and bytes each have 224 unobserved controls. Stock text has 35 partial controls, 14 carrying expected counts. LFS has 161 inapplicable and 50 unobserved. Inserted and removed text have respectively 14 and 12 partial controls with run-budget reasons and denominators, plus two and 122 inapplicable. These numbers measure neither missing bytes nor unique affected files.

Daily views have 496 positive and 3,250 compact zero pairs. Clones have 1,333 positive, 2,161 compact zeros and 252 explicit omissions. For paths and referrers respectively, there are 511 and 494 complete nonempty lists, 246 complete empty lists each, 475 and 492 partial zero-size controls and 2,031 inapplicable controls each. No rolling control specifies exact window bounds. A partial empty representation is insufficient to infer a complete empty response.

## Preserved archive

Read all paths in the `observations/daily` tree `80882773f1e7e5080b1dea2d0336c1819cbcb1ee` at the commit pinned by metadata_archive.py, `2900d6ed9f8500c7e3d9a0d4eca3628419c411bd`. Compare path years and row dates, schema and widths, then pass the bytes to the in-memory evidence parser with Traffic enabled. No recovery or candidate creation. The 355 daily-v2 files have one 103-column layout and 31,994 data rows. Year counts are 42 in 2021, one in 2022, 42 in 2025 and 270 in 2026.

- Raw types outside that parser's output include 355 day records, 71 run records, 6,600 coverage records, 709 legacy activity and 2,200 stock totals. The 3,054 repository records also supply labels. Source availability here does not authorize full replay of every old meaning.
- Parsed groups include 2,200 each for descriptions, provider metadata, push, languages, paths and referrers. There are 2,110 language items, 2,306 path items and 503 referrer items. Group counts include limited or suppressed lists.
- Compare each of 2,643 daily pairs **per family** to H by reporting date, ID and family after restoring sparse zeros. All match numerically. For each family 2,202 match the proxy and instant as well. Another 441 differ on the clock tuple. Neither equality nor difference in a clock tuple establishes an independent second source. Archive recovery skips settled daily groups and confirmed observed state families. See metadata_archive.py lines 225–286.

Reopen each affected count or interpretation on a changed data tree, codec, descriptor, range or source rule. Use this evidence to select counterexamples and scope the mechanism studies. The measured properties stop at structural and stated comparison checks.

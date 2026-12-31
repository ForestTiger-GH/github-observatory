# Population denominators and identity tests

Bound to H and the two trees in EVD-001. Earlier product S and individual representations resolve through SRC-001. The test asks whether the date, ID, visibility, group and retained label can substitute for one another. Only aggregate findings and synthetic labels appear here.

## Complete traversal

For each of 581 physical calendar files, decode identity fields with daily.read_physical. Collect positive and negative repository_present rows separately. For completed discovery reconcile the positive count to the control, compare the ID sets with the preceding **complete** set, and compare each acquisition stamp and clock basis with the control. Use the UTC date of creation in latest metadata as a comparison, never as the scan predicate.

- 100 complete dates from 2026-09-21 through 2026-12-30 contain 3,286 positive ID-days. There are 71 proxy dates and 29 source dates. All positives match their control clock tuple. No explicit negatives or membership rows outside completed scans occur. Dec 2 has no confirmed cohort. Comparisons across that gap say nothing about intermediate membership.
- In order, the new complete sizes at changes in 2026 are Sep 21, 22, 23 and 27 with 23, 25, 26 and 28. Oct 1, 11, 14 and 17 have 29, 30, 31 and 32. Nov 13, 16 and 18 have 33, 34 and 35. Dec 5, 11 and 30 have 36, 37 and 39. There are no losses on consecutive available complete sets. The last includes one archived repository. No fork example occurs there.
- The last set equals the latest catalog IDs and the keys of the active repository rules. Holding it fixed adds 614 ID-days on 99 complete dates and removes none (39 × 100 − 3,286). This is a population change before any existence or applicability test. Three first positive reporting dates precede recorded creation by date. They are compatible with later acquisition.
- Compare each positive label to the latest history change on or before its reporting date. For 23 early positives no such label exists. All other comparisons agree. One ID changes name at the Nov 26 reporting date with eight earlier positives under the first label and 34 from the change under the second. The 50 historical records use 40 case-folded qualified names. No name is recorded for two IDs. Of the transitions after the 39 initial vectors, ten change description and one changes label. No flag, visibility or creation change appears. A last membership date is later than the final change date for 37 IDs.
- Inspect every version-changing commit returned by Git history of metadata through H. Five commits touch the tree. Four have both latest and dated descriptions, beginning at b1b11942 and followed by d417b067, 32eb72cc and 728932dd. Read the CSVs directly from Git at each cut. Latest versus final dated vectors agree on all six descriptive fields for respectively 35, 36, 37 and 39 shared IDs. At each cut 35 acquisition timestamps differ. At H these are later proxy stamps in latest, while the four source-observation pairs agree. The earlier latest-only representation cannot answer this comparison. Agreement does not exclude transient or unrecorded conflicts.

## Denominator replay

Hold H unchanged. Query views and clones separately on each UTC day from Sep 21 through Dec 30 twice, first with IDs omitted, then with the 39 final IDs. Retain the expected count even where no value is returned. Compare only shared dates with confirmed discovery. The 101st date is the Dec 2 exception examined in EVD-001.

| Implicit result → fixed result | Views dates | Clones dates |
| --- | ---: | ---: |
| complete → partial | 83 | 68 |
| partial → partial | 16 | 28 |
| not_observed → not_observed | 0 | 3 |
| complete → complete | 1 | 1 |

For each family 103 of the 614 additional cells have measured amounts, all zero. The other 511 add no measurement. The numerical sum of available components never differs on the 100 dates. This arithmetic check leaves the three no-answer cases without a reported amount. Treating the 614 as collection failures or treating all 614 as measured zeros would both be wrong.

On Oct 17 the implicit view count is 23 with 32/32 measured. The fixed series returns a subtotal of 23 with 32/39. On Dec 30 both give 275 with 39/39. At both dates repeat queries using the seven individual sector selectors. Totals of expected and measured counts, known components and the size of the disjoint ID partition reproduce the implicit set. Duplicating the explicit ID list has no effect. Intersecting two selected sectors with the union of two cohorts equals direct set intersection.

The six-member capital-management and four-member methodology selections intersect once. Their individual view counts are 2 and 20 on Oct 17. The combined nine-member query gives 20. On Dec 30 the two counts are 6 and 6 with combined count 6. Summing the separate answers double counts a real contribution on both dates. No claim follows about unique viewers.

## Assignment vintages

Parse the 32 ID rows in GROUP section 3 and compare membership with the positive registry set at 7149adf2 and the complete Oct 17 calendar at H. Both symmetric differences are empty. All 32 remain in H's latest set. Match by ID and normalize the display name for the continuing Platforms category. Use the order in GROUP section 2.

| Population and mapping | Platforms | Infrastructure | Cognitive | Data | Business | Trading | Others | Unassigned separately |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 32 under GROUP | 3 | 2 | 14 | 4 | 4 | 3 | 2 | 0 |
| Same 32 under H | 4 | 2 | 14 | 3 | 1 | 5 | 3 | 0 |
| Remaining seven under H | 2 | 0 | 1 | 0 | 2 | 0 | 0 | 2 |
| All under H before fallback | 6 | 2 | 15 | 3 | 3 | 5 | 3 | 2 |

Two moves from Business to Trading, one from Business to Platforms and one from Data to Others explain the entire first-to-second row difference. Under the read fallback, Others contains five in the last row. Compare classification/repository_groups.json to each commit's parent. The earlier five-member armada cohort at 84c171d8^ is a strict subset of the six-member selection at H. 84c171d8 changes the assignment representation. 7ed21297 changes 33 shades and one sector, bb568588 one project list, fcf5d0e9 sixteen shades and two new rows. None changes observations or metadata. Priorities and intentions cannot be inferred from those diffs alone.

## Controlled challenges

Python as in EVD-001. Use an injected response iterator only, temporary roots for neutral records and read-only H queries. No collection entry point. The 50 assertions comprise 16 page and identity cases, 18 local metadata, coverage and selection checks, and eight checks per real comparison date above. Twenty-two existing classification tests passed separately with unittest. All checks are by the author. The examples below specify the discriminators for replay.

1. Supply actor 91 and a case variant of its login. Receive ID 12 named a followed via next link by ID 11 named b. Both arrive in numeric ID order. A previous 11 named a remains 11. Two distinct IDs with one qualified name can also pass a single scan. A foreign login drops out, the same login with another owner ID fails. An archived fork remains eligible. An account mismatch, private public-only row, wrong metadata ID or stale metadata slug fails.
2. Repeat one ID across pages, deny the second page, loop its next link, send an empty continued page or a non-list page. Each raises instead of returning a prefix. A page lacking a next link succeeds with just its items even with another fixture page available. This last result establishes the detection boundary only.
3. For reporting date Dec 1 use a temporary DailyCandidate and the local snapshot admission helper. Feed ID 11, valid creation time, flags and visibility, with label a at Dec 2 00:10:00 UTC and b at that same stamp. Apply metadata.record_history after each input. Catalog b and history a diverge. Repeat b one second later. History advances to b while the already matching catalog retains its earlier stamp. Replay a at the first stamp and the catalog can return to a while history stays b. A separate ID 12 reusing a has its own history. Reconfirming an unchanged vector leaves its catalog stamp fixed. A later visibility change can revise a live entry. These are isolated transition checks. No remote publication was attempted or implied.
4. Start from complete discovery of one positive. A failed retry leaves the prior control. A later label for that ID retains the original day label. An explicit membership query for another ID gives not_observed with one expected scope. Implicit membership returns one. An explicit empty selection for views gives exact zero over zero expected scopes. An implicit query on a missing day has an unknown denominator. Separately validate a partial count of one with the first positive. Replace the count by complete one and add a different sole returned ID using the same scope replacement operations as H. Day validation rejects the resulting two positives. No partial discovery with this shape occurs at H.

The unmatched labels in the tie test and the unexpected stale replay prompted a second pass over the timestamp guard and all saved metadata revisions. The stronger conjecture that a strictly later repeat guarantees future convergence fails. These counterexamples establish neither actual corruption nor a measured failure probability. Recheck on changes to pagination, clocks, discovery controls, descriptive admission, taxonomy, eligibility or query reduction.

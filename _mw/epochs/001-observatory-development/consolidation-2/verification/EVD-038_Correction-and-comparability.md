# Which prior answers survive a correction?

Author checks under 17 of [E04–E07 in WHAT](../coverage/SRC-015_Evidence-preservation.md) using the census at 94f08760, Science bc4f2a72 and H. Check effective evidence even outside the named dates. Experiments here are local comparisons, not a reconstruction, an archive recovery, a publication or an independent review. Synthetic records are separate from the Observatory.

## 1. Evidence time in a group

Use complete discovery on 1 January for IDs 1, 2, 11, 12 with distinct synthetic qualified labels. For each assign no language confirmation or a confirmation at 01:00, 02:00 or 03:00 UTC next day. Isolate calendar compaction without same-day state blocks. Compare individual rows, H compact_state_confirmations and the proposal in E04.3.2. Where several equally large groups are possible take the earliest eligible time. Require byte savings at the whole calendar file. Compare the effective ID-to-clock map after expansion with the input map, and repeat the candidate check after encoding and decoding.

| Across 256 assignments | Individual rows | H | Proposed sharing |
| --- | ---: | ---: | ---: |
| Assignments using a group | 0 | 243 | 183 |
| Assignments losing an individual time | 0 | 210 | 0 |
| Bytes including each full header and discovery | 222,848 | 188,261 | 209,591 |

H preserves all 768 member inclusions and never supplies a later time. Its common lower bound is earlier than the individual clock on 372 inclusions. For each inclusion test all three thresholds as inclusive lower bounds. Of 2,304 comparisons, 520 qualifying individual readings cannot be certified from the common bound. This is the intended conservative loss in that form. The proposed restriction trades a further 21,330 bytes over H for the individual times in these fixtures. No forecast of actual archive growth or permission to expose additional timing follows. The calendar exercise assumes valid underlying confirmations. It cannot certify their anchors.

Repeat [EVD-008](EVD-008_State-and-control-challenges.md) on the December–January transition, including the group with exclusions 3 and 4 and the mismatched same-day clock. The retained January value for ID 2 after changing December is 256 with the earlier group time. The calendar bytes remain identical. Also repeat the H scan for observed unchanged confirmations followed by two unsupported days through 30 December. All 30 cases concern push on 30 November. On the second gap the actual reader returns an earlier clock for the same value. E04.4.1 keeps the last confirmation available without calling it a direct observation on either gap.

## 2. Single and interacting corrections

Repeated [EVD-023 §4](EVD-023_Evidence-reading.md) for all 324 single edits in each lookup mode. In each mode 84 require a second state path, including 16 of 108 edits to a gap. The original confirmed results outside the edit survive. The next identical application preserves bytes.

For a separate five-date model give each position no evidence or one of two amounts. The first value and each change start a block. Other acquisitions confirm the preceding block. Give each observation a distinct ordinal clock. For every choice of two dates in the 243 sequences replace the earlier with three and the later with four, each with a separate replacement clock. Keep all other dated observations and gaps as the independent expected vector. Compare the following.

- Simply substitute two blocks leaving all other records in place. In 930 of the 2,430 cases at least one other confirmed result changes.
- For each edit restore the former underlying value at the first later confirmation if there is no intervening block. Keep that confirmation's clock. In all 2,430 cases both edit orders yield the same records, expansion agrees on all five dates and replay leaves the records unchanged.

This is a proof by enumeration over one symbolic family, with no simultaneous publication and no conflicting writers. It distinguishes a logically dependent later change from an independent new decision about that later day.

## 3. Population and interval strength

For four eligible endpoints vary both measured subsets independently. Of 256 ordered pairs, 16 are equal, 65 strict extensions, 65 strict losses and 110 incomparable. Comparing cardinality alone would permit 82 losses, 54 on equal counts and 28 where the new count is larger. Compare set inclusion with bit inclusion separately. For nonempty partial-to-partial work 146 cases fail the inclusion requirement. This tests membership alone. Agreement of methods, old contributions, denominators and evidence rights is independently required.

Repeat [EVD-013](EVD-013_Measurement-lineage-and-restart.md). All nine observed transitions on the isolated same-basis flow admission reduce to the incoming partial count, including 3/4 to 1/4. The 40 tree-strength probes distinguish an identity change, known equality, namespace change and missing proof. They reproduce the weaker unknown-denominator and deliberate encoding cases. E05.4–5 require grounds for loss and a separate method decision. No frequency in live data follows.

Repeat the 65,536 seven-date stock clipping tests across leap day and the sixteen checks of empty intervals, direct counts, missing coverage and pre-horizon dates. The single-day test can fail to detect a newly covered preceding date. Compare effective domains independently. For a further model, take every ordered pair of nonempty inclusive intervals over five dates with different ends. Give each one of two clocks and either the same or different tree identities in a single namespace, without authority to supersede the other. Resolve overlap in both orders. Of 1,360 cases exactly 400 have a disputed intersection, 200 at equal times. Mark precisely that intersection unresolved. Compatible overlaps have one answer and the latest qualifying check. This tests proposed selection separately from H's order-sensitive helper at equal times.

## 4. Basis and minimum verification

Replayed the three membership cases in [EVD-005](EVD-005_Graph-and-snapshot-challenges.md). Under equal membership, proved change and lost comparison context respectively, an ordinary addition reads as one, absent and one. At the recheck threshold only equal membership can still certify one. The new commit count at that threshold is one in the first two cases and unavailable at the requested freshness in the third. The zero audience pair survives all three.

Separately use 29 December with ordinary count one and merge count zero. Supply no ordinary proof, a plain proof or a keyed proof. Cross missing file work, a dated unkeyed addition and a keyed addition, permitting the last only with a keyed proof. Give the common census, any proof, any file evidence and an optional later covering refresh successive dates at 02:05 UTC. The ordinary count uses the proof's time if one exists. Compare H to an explicit entitlement test for no threshold, each of the four instants and one second past the last. Of 84 count requests 44 qualify. Of 84 file requests 14 qualify. In particular a later file acquisition cannot by itself renew membership. The direct full-vector writer required the explicit zero merge amount before compaction.

For each of 128 seven-day unresolved-date masks derive the final verified suffix both by the last unresolved date and by requiring each date and all later dates to be settled. One whole, 63 shorter and 64 empty suffixes. Against each possible incumbent suffix ending on the last day, 769 of 896 cases have a wider prior domain. This protects the reach of a still-valid check. A displaced membership still requires independent exclusion of an obsolete clock.

## 5. Historical evidence

The H archived source binding is `2900d6ed9f8500c7e3d9a0d4eca3628419c411bd` in this repository. Read the 355 dated source CSV blobs directly from Git, 31,994 data rows. Check date and profile, daily-v2 and legacy_run_start on metadata, language, daily and top-list controls. All selected clocks follow the reporting date. Each of the 2,690 inapplicable list controls carries private suppression and no item count. The other list controls include 743 complete and 967 partial. There are 2,200 metadata controls and 2,200 language controls. Item joins and the prior missing-clock counterexample are in [EVD-010](EVD-010_Cutover-reconciliation.md).

Match every preserved daily pair against H by ID, family and UTC day. Both amounts agree for 2,643 views pairs and 2,643 clone pairs. For each family 2,202 match the earlier time and keep proxy basis. Another 441 carry a different time with direct source basis. Transferred values are dependent evidence. Restoring proxy timing over the direct witness would lose information.

For the narrow priority decision vary absence or one of five current statuses, four possible recovery classes (missing, daily, list, suppressed), and four Boolean premises (authority, identity, valid family record, public eligibility). Require public eligibility additionally for a returned list. Test priority first and a separate eligibility filter followed by incumbent protection. Both give 192 retained settled controls, 177 holds and 15 eligible additions in 384 combinations. This isolates priority. It gives no independent grant or approval for any real archived item, and assumes individually admissible control shapes.

At this checkpoint the candidate has 22 articles with 188 keys, 106 inherited and 82 proposed. All 940 individual registration edits failed the comparison. Two source locators now use the actual EVD-005 subsection names. E1–E6 have dispositions. The initial links into C3 and Q2 require their other outcomes in their own partitions. No complete WHAT verdict. Reopen on changes to date resolution, authority, group precision, membership comparison, remeasurement or archive profile.

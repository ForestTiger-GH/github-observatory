# Which omissions preserve an observation?

Author check of [E01–E03 in the WHAT candidate](../coverage/SRC-015_Evidence-preservation.md) under 17. Use the census at 94f08760, H and the admitted Science edition bc4f2a72. Separate the physical scan, logical interpretation, narrow behavior of H helpers and proposed restrictions. This is a read of Observatory itself with synthetic cases outside the archive.

## 1. Four forms

Parse the four header examples to ordered tuples and compare with H daily.DAILY_FIELDS, daily._STATE_FIELDS, metadata.FIELDS and metadata.HISTORY_FIELDS. The four keys with exact column suffixes supply 50 distinct member addresses. Reject deletion, duplication and change to an unknown name at every position and every exchange of two positions within a header. All 467 edits detected, including 317 exchanges. Compare the stated reason vocabulary with H daily._LIMIT_REASONS. All eighteen codes are present.

Exhaust H observations and metadata CSVs by strict UTF-8 and standard CSV decoding. Check exact width, order and uniqueness on the physical keys within each form. Resolve state family by H daily.state_family. Re-encode those same cells in memory with LF, minimal quoting for quantitative files and all fields quoted for descriptive files. All bytes match.

| Population | Files | Data records | Blank observed_at | Repeated observed_at |
| --- | ---: | ---: | ---: | ---: |
| Calendar | 581 | 85,549 | 41,492 | 16,405 |
| Repository state | 896 | 50,097 | 40,907 | 5,826 |
| Latest descriptions | 1 | 39 | Outside this count | Outside this count |
| Description history | 39 | 50 | Outside this count | Outside this count |

Repeated [EVD-023 §3](EVD-023_Evidence-reading.md) against all 135,646 physical quantitative records and all 4,096 four-row assignments with two IDs and blank, repeat or two literal choices. Agreement includes errors for missing predecessors. Physical parsing and re-encoding alone cannot establish that an amount reached the right date.

## 2. Partial and independent evidence

The physical scan found 709 explicit zeros with partial status on legacy_commits_with_unknown_changed_files and 967 on rolling controls, 492 for referrers and 475 for paths. These counts describe the stored forms, not daily audience zeros. The former retains a reported quantity in an earlier population. The latter is a count associated with incomplete item evidence. Neither supplies a missing item. There were no other physical partial-status zeros in the two quantitative layouts.

For four eligible endpoints vary each inserted line amount from zero through three and choose every subset to measure. For each of the 4,096 cases enumerate all complete assignments consistent with the measured values. Exactly 256 cases uniquely settle the total. Another 256 have no measured endpoint, 368 have a known subtotal of zero and 3,216 have a positive subtotal. In each nonempty subset the subtotal equals the minimum feasible total, but only full coverage fixes the maximum at that value. This finite cap is a fixture bound. No upper bound of three is assumed for real data.

Repeat the 512 ordered three-ID readings of EVD-023 §1. Among the 64 with three numeric suppliers, 56 are still partial. For independent scalar coexistence test a separate one-ID case. Cross complete or partial common byte coverage, explicit scalar amounts 0 through 4, scalar status complete, partial or absent and one tuple amount absent or 0 through 4. H validate_day agrees on 25 eligible and 155 rejected forms. The comparison tests grain restrictions only. It does not certify the underlying blob measurements.

## 3. Zeros at the wrong grain

The six rows of E03.1.1 match H metrics.SPARSE_SCALARS in control name and ordered member lists, thirteen amount names. Exercise the missing, zero and one alternatives independently at each eligible position, splitting commits by channel, for all five control statuses. On these 690 inputs daily._expand_scalar_zeros adds 146 complete zero rows with the expected clocks, never inferring one side of a half-present pair. Deliberately invalid combinations test that isolated expansion step only. On the separate positive symlink fixture no zero appears in that block. Combining a different ID's complete topology control with the first ID's positive symlink detail in the same helper input suppresses the other zero. The normal state boundary supplies one ID, family and source at a time. This is a counterexample to moving that helper across the boundary, with no finding of an affected archived block.

For a total of t file occurrences enumerate all vectors of seven nonnegative integers summing to t and check their count against the number of placements of six separators among t + 6 positions. For totals 0 through 7 there are respectively 1, 7, 28, 84, 210, 462, 924 and 1,716 vectors. Every single class can take every value from zero through t. This refutes the total-only interpretation in [the earlier accepted-shape example](EVD-008_State-and-control-challenges.md). E03.2.2 protects component queries at a positive total while still permitting a zero conclusion for every class at an exact zero. Repeat verification on any change to the authorized split or partial status.

At this checkpoint 18 articles have 151 provisions, 89 inherited and 62 proposed. All 755 single registration changes rejected. Coverage reaches 22 input groups, including the marker portion of E4. Correction, equivalence and legacy questions remain open for further assembly. No admission of a new storage format, live correction or complete WHAT verdict.

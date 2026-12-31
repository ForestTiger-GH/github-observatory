# Counting paths, changes and classification uncertainty

Author checks for RSL-007 at H in SRC-001. Git 2.56.1, Python 3.12.16. Use the H scripts, classification and observations, including when repeating from a later work commit. No live source, protected configuration, chart, collection cycle or restoration. Only temporary local Git fixtures and reads of the existing Observatory archive. The archive checks share the application decoder. Arithmetic and fixture expectations were specified separately. The tests do not supply independent assurance.

## Revision and path correction

Count NUL-terminated leaf records in `git ls-tree -r -z` at each exact revision. H has **1,643**. The first work commit 2cd857fa has 1,645, with two new service files. RSL-001 previously attributed the second number to H. Correct the earlier owner and retain H for all evidence denominators. A diff from H through 9e154b7b is confined to this program. Its 14 extra paths leave the 1,517 observation and metadata files unchanged.

Apply the H public classifier to each path at H using the Observatory selector in the first public role rule. Supply no protected override and no content. The path-only projection yields 1,478 collected data, 47 unknown, 38 research, 23 automation, 20 documentation, 19 tests, 16 assets and 2 configuration. Repeat at 9e154b7b with the same rules. Research becomes 52 and the other counts stay fixed. All 1,477 observation paths and the latest catalog match the collected-data rule. The 39 descriptive history paths fall into unknown. This is a match test against known repository structure. It cannot date a classifier change or identify the rule in force for a past occurrence.

## Calendar census

Expand each of the 581 H calendar partitions with daily.read_day. Retain the flow family. Within each day, group by repository ID and history channel. Select the overall controls with no material coordinates. Sum values by operation over the assigned tuples, counting a missing sparse component as zero only under complete coverage. Compare their sum with the operation control and compare the distinct-path scalar with its control. Use the seven operation metrics in metrics.OPERATIONS. Do not add a direct occurrence total to that sum. Exclude range-only days. All 4,394 scopes on the 2,197 direct ID-days have complete overall operation and path controls and pass both equalities and paths ≤ operations.

| Channel | Positive operation scopes | Operations | Path-days | Scopes with more operations than paths |
| --- | ---: | ---: | ---: | ---: |
| Ordinary including roots | 858 | 214,254 | 142,982 | 498 |
| First-parent merge | 49 | 12,432 | 11,171 | 15 |

The commit comparison in EVD-005 has 52 positive merge scopes. Three have commits and no file operations. In order of addition, modification, deletion, rename, copy, type change and unknown operation, ordinary counts are 65,112, 98,080, 30,089, 18,210, 2,763, 0 and 0. Merge counts are 4,495, 5,954, 1,345, 526, 112, 0 and 0. Zero occurrence here gives no grounds to drop either final operation type.

| Operation labels | Ordinary | First-parent merge |
| --- | ---: | ---: |
| Unknown role only, kind known | 106,981 | 1,437 |
| Unknown kind only, role known | 2,766 | 0 |
| Both unknown | 47 | 0 |
| Neither unknown | 104,460 | 10,995 |

Across the two sets of classification decisions, 108,465 of 226,686 have unknown role, 8,051 carry collected data. This denominator audits labels. Combining channels into a labor or original-work measure would include integration again. These statistics weight occurrences rather than CSV rows, bytes or subjects.

Within positive operation scopes compare total before bytes with deleted text bytes only where both corresponding controls are complete. Full bytes exceed changed bytes in 767 scopes and equal them in 6. The corresponding after versus inserted comparison yields 770 greater and 121 equal. No reversal in either subset. The subsets differ because applicability and completeness belong to a side and measure.

**Reader witness.** Visit dates in order and rows in decoder order. For an ordinary positive addition with unknown role query file_change_occurrences for its single ID and day. Take the first with a positive exact implementation-role count that loses exactness on requiring resolved roles. On 2026-01-12 all operations yield 119, assigned implementation 52, assigned unknown 21. Requiring resolved implementation returns no exact answer and subtotal 52. This one case establishes the distinction. It gives no distribution of actual purposes within the 21.

## Controlled Git comparisons

Use fresh local stores with no remotes in each object format. Build fixed-date trees and commits, pass only the indicated nodes to materials with their parents, and compare the resulting fields and sorted tuple amounts after removing the live observation stamp. Check that returned detail excludes paths, hashes, patches and contents. Compare endpoint net effects independently via verify._net_change where indicated.

1. Begin with a regular file containing `header\na\nfooter\n` in UTF-8. Replace the middle letter twice on Monday, then once on Tuesday. Excluding the root, Monday has two modifications, one path, 32 bytes on each endpoint side, two changed lines and four characters and bytes in each direction. Net file and byte changes are zero. Tuesday has one modification and one path. Two path-days describe one path.
2. In separate children of the original root, copy exactly, move exactly, move and append a single exclamation point, convert to a link containing the nine bytes of `elsewhere`, or change only the executable bit. Exact copy yields one copy, 16 bytes each side, zero changed lines and a net increase of one file and 16 bytes. Stock is now two files, 32 bytes and six lines from one 16-byte object read. Exact move yields one rename and one primary path. Edited move yields deletion and addition, two paths, three lines out and four in. The link yields a type change with three lines removed and no applicable inserted text. Mode alone yields modification with zero text change.
3. Disable text, then separately set a ten-byte content limit on the first edit. The disabled case preserves 16 after bytes with unobserved text. The limited case reports partial inserted coverage without a line amount. A zero native operation budget produces unavailable flow without a modification count. A two-parent join with one extra five-byte file relative to the first parent records one addition. Recode a leading BOM followed by `hi\n` from UTF-16LE to UTF-32BE. Endpoint sizes are 8 and 16 with zero edited text bytes on each side.
4. The preceding paired format run made 65 checks including equality of the normalized results. Another 94 checks covered eight marked strings across five encodings against direct LF, code-point and byte counts and the second classifier path, seven empty, malformed, control-density, magic and NUL cases, and seven LFS cases. Include a second mark, CR without LF, combining marks, an astral symbol, exactly one control in 20 versus 19 points, a size with a leading zero, missing final LF, CRLF, 2⁶³ and 1,023 versus 1,024 pointer bytes.
5. A separate loss test in each Git format builds five distinct regular files containing `x=i\n` for digits i from 0 to 4. Use docs/0.md through docs/2.md and src/0.py through src/1.py for the last two. Add the first three in the root, the last two in its child. Repeat with indices 0, 1 and 3 first, then 2 and 4. Both commits fall on the same UTC day. Inspect per-commit role sets and combine the pairs separately. One graph has two single-role commits, the other two mixed commits. Both yield identical normalized material fields and tuple rows with five operations. Commit identities and membership proofs differ. Neither proof encodes the missing split for readers.

The offline test selection `python -B -m unittest discover -s tests -p 'test*materials.py'` passed 30 tests. These add shared subtrees, unavailable sizes, partial acquisition, mixed encodings, large comparisons, deadlines, reopened caches, a resumed stock prefix and disjoint flow progress. Existing tests share assumptions with the implementation. The controlled choices above do not establish exhaustive Git rename pairing, cross-version tie behavior, effective runtime resource ceilings, private overrides, or the absence of other faults.

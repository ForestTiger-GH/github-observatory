# Which changes preserve a Git measurement?

Author exercises for [M5–M9](../coverage/SRC-014_Measured-quantities.md) in this edition under 17, against the 94f08760 census and H, with Science bc4f2a72. Keep a proposed selection distinct from a measured property of H. The test is whether two observers can agree on the amount by accident while differing on the identity, scope, classification or loss it represents.

## 1. Graph and selection

Repeated [EVD-022 §1](EVD-022_Git-reading.md) on the 93 four-node ordered topologies with a common reachable tip, including 60 with three parents at the tip. On the 30,132 dated cuts the event filtering and first-parent lookup agreed with the separately constructed sets and selected ancestry sizes. In 192 cases the counts coincide while the members differ. In 1,622 cases events exist without a selected state. Taking the latest eligible date on the spine would change 4,507 selections. Birth eligibility is a separate restriction. The graph exercise cannot establish the date of creation.

Repeated the 5,198 controlled comparisons of EVD-005, including actual temporary native objects in both Git formats. The source-shaped response with a missing second parent can carry enough information for a merge count. It cannot prove the identity of that parent or its closure. M05.2.1 requires the stronger evidence before certifying new full membership. A partial response is not proof that the missing parent is another root. An old scalar with a narrower historical basis is a separate question.

## 2. Which occurrence is the copy?

Use three distinct raw names, ASCII a, ASCII a2 and the single byte FF. For each choose absence, a regular file with object X, the executable variant of X or a regular file with object Y. Cross all 64 initial trees with all 64 final trees. Apply M07.3.2 and compare with a search which fixes same-path changes, then enumerates every possible exact copy source and unused vanished rename source for each born path. Require addition where no source exists and deletion for every unpaired vanished path. Among assignments maximize the number of moves, minimize the sorted list of old-new move pairs, then minimize the sorted list of new-old copy pairs, using unsigned byte order.

There are 5,008 possible assignments over 4,096 pairs, including 669 pairs with more than one assignment. Both methods selected the same 8,790 occurrences, also after reversing both input orders. Each comparison has distinct primary paths. The change in entry count equals additions plus copies less deletions. This small exhaustive domain omits directories, symlinks, gitlinks and unknown kinds. The occurrence test is local to one comparison, with no deduction of distinct paths across commits.

For a separate native comparison use two temporary bare stores with SHA-1 and SHA-256. Make each listed file ordinary with content plain followed by LF. Compare the trees with Git 2.56.1 diff-tree, recursive NUL-delimited name-status, exact rename and copy detection, unchanged sources included, no external diff or text conversion. The following results hold in both formats.

| Before → after | Native | Proposed |
| --- | --- | --- |
| a,b → c,d,e | Copy a to c, move a to e and b to d | Move a to c and b to d, copy a to e |
| a → a2,FF | Copy a to a2, move a to FF | Move a to a2, copy a to FF |
| a,b → b,c | Move a to c | Same |
| a,b → a,b,c | Copy a to c | Same |

An equal total and even equal class counts do not prove compatible attribution. The stronger tie contract makes this a measurement change. Historical aggregates lacking the pairing cannot establish the new breakdown. The example says nothing about which tie a hosted environment used.

## 3. Content and edits

Repeated EVD-006's 159 local comparisons and the two-channel checks on 4,394 archived scopes. Check independently the eleven signature strings by comparing their decoded byte multiset with H classification.BINARY_MAGIC. An ordered equality check fails for their presentation order. The test for any matching positive prefix has no dependence on that order. This does not apply to the choice of a shorter or longer byte-order mark.

To separate alignment from segment count, exchange two LF-terminated ASCII lines containing a and long. Use temporary files and Git 2.56.1 diff with no index, forced text, Myers, no indentation heuristic, zero context and inter-hunk context, no renames, external diff, text conversion or color. One deletion and insertion of the two-byte segment. Preserving that segment instead would require the same number of line edits, with five bytes each way. The comparison reference in M08.3.2 protects the amount on a tie. Neither this exercise nor the controlled probes prove availability or stability on other Git releases.

## 4. Public policy

Extract the public lists and clauses from M09. Compare the 104 suffixes, nine names, two prefixes, 37 implementation types, 17 clauses in 15 role-priority groups and vocabulary against H. Instantiate the self-repository predicate using a synthetic ID. With the metadata history addition the clauses match the H configuration extended by that single pattern. Probe all name categories and uppercase suffixes. For every high byte from 128 through 255 put it alone between the src directory separator and .PY. All 128 paths remain distinct with type py and role implementation under the local UTF-8 lossless interpretation and Unicode 15.0 lowercase rules. For two research winners and one tests winner at equal priority, run six permutations including repeats, with and without a synthetic protected rule. All three distinct orders give unknown on conflict and automation on the protected match. A different ID or nonmatching file type retains the documentation assignment.

Apply both public policies to the 1,643 paths in the H Observatory tree. File types and kinds agree. Exactly 39 changes from unknown to collected_data, all in the descriptive history. Collected-data matches rise from 1,478 to 1,517. For another synthetic ID no result changes. This compares classification over that fixed path set, without obtaining content, storing path lists, loading any protected rules or relabeling historical amounts.

At this checkpoint 15 articles have 123 keys, 70 inherited and 53 proposed. The 125 key-input pairs reach nineteen of 44 concern groups. All 615 single registration changes rejected. This is author evidence for continued assembly. Reopen on changes to ancestry evidence, eligibility, object formats, comparison, role policy, encoding or public exposure. No whole-definition verdict or product decision.

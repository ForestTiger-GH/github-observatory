# Author tests of graph selection

## 1. Four nodes, two populations

Use H and the input cut in SRC-003. The criterion for G01 is equality of selected identities before equality of amounts. Enumerate nodes 0 through 3 in topological order. For node i take every ordered list without repetition from 0 through i−1, including the empty list. Retain only cases in which all four nodes are reachable from 3. Count labeled ordered graphs, without quotienting by isomorphism. There are 93, including 60 with three parents at the tip.

Assign each node independently to midnight UTC on Dec 31 2026, Jan 1 or Jan 2 2027. Also test Dec 30 as a cutoff. Each topology has 3⁴ assignments and four cutoff dates. Precompute each node's ancestry by union of its singleton with the already derived parent sets. For each cutoff filter all nodes by date, then split by parent count. Independently visit first parents from 3 and take the first eligible identity, looking up the size of its precomputed set. Compare these answers to history.group_commits, history.channel_members and the last applicable entry of reconstruct.first_parent_states on reversed node input.

All 30,132 comparisons agreed. In 1,622 cases events exist without a selected state. Among cases with a state, 6,942 have more members in its ancestry and 1,696 have more eligible events. Equal counts with **different members** occur 192 times. In 4,507 cases another eligible node on the first-parent chain has a later date than the selected node. The counts measure consequences of this enumeration without frequency estimates. Creation eligibility was held outside the graph calculation.

## 2. Concrete challenge

In the G01 example let 0, 1, 2 and 3 be A, B, C and M. Both B and C descend from A. At the early cutoff the eligible set is {1,2}, while the lookup from 3 yields 1 with ancestry {1,0}. Reordering the parents yields 2 with {2,0}. At the merge cutoff, the set {1,2,3} has three members, the selected ancestry has four. The order of the three date levels is equivalent to an assignment above. The separate December side variant and stock transition at the same pin follow by direct selection.

Replayed EVD-005's 5,198 controlled comparisons, including both native formats using temporary local objects and the three recheck outcomes. All agreed. These local comparisons share code and Git, use no measured repositories and provide no independent validation of a remote provider or deployment.

## 3. File and label checks

For G03–05, the EVD-006 comparisons were repeated on H code. Both formats, the 159 controlled comparisons, mixed-commit loss example, 119-operation filter challenge, 4,394 operation and distinct-path control checks and 30 local materials tests agreed. Independently construct each of the eight strings in G04 §2 with the specified encoding and any explicit mark. Compare the three integers in each row to materials._inspect_blob and require text. All eight agree. Use the precomposed code point U+00E9 and the two points U+0065 U+0301 separately.

Reapply only the public classification to H's 1,643 paths. The 1,478 collected-data matches and 39 descriptive history paths with unknown roles agree. The two maps have 43 and 17 distinct target labels. The 52 + 21 + 46 example separates a classified count from a claim conditional on unresolved roles. A pair of independently configured mixed histories gives identical normalized amounts in both Git formats. This tests that those aggregates cannot decide the missing split. No execution of a monitored repository or inference about undisclosed classifier inputs.

# Assigning commit days and selecting a stock

A complete event series and a complete stock can disagree at the same cutoff. Event selection filters individual committer instants. Stock selection first chooses a commit, then takes every ancestor of that commit, including those dated later.

The December 2026 candidate uses one proved Git population for both questions within an acquisition. A new pin opens a comparison with earlier work. It does not silently rewrite that work.

1. Choose eligible dates, including imports.
2. Count commits in two disjoint channels.
3. Resolve the first qualifying state without a time-order assumption.
4. Tell reconciliation which dates may have changed.

## 1. Determine the horizon

**1.1.** `H-GIT-DOMAIN` **FIXED.** Realize [W-GIT-HORIZON](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#3-closed-day-membership) and [W-GIT-UNKNOWN-BIRTH](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#3-closed-day-membership) on the result of [H-RESOLVE-PIN](01-Git-pin-and-ancestry-verification.md#2-acquire-one-pin) and [H-ANCESTRY](01-Git-pin-and-ancestry-verification.md#3-prove-closure). Apply [H-TIME-ROUTE](../01-Run-control/03-Attempt-time-and-receipt-order.md#4-route-time-by-meaning). For a normal invocation take D as the last event date. For history use the actual closed bounds of the authorized plan. Compute the UTC creation day from reliable creation evidence, and the earliest committer day across all reachable members. Keep formerly supported dates available for comparison even if they precede the new frontier.

| Input | Census and flow | Historical stock |
| --- | --- | --- |
| Known creation and nonempty ancestry | Full interval begins at the earlier of creation and the earliest event | Require at least creation and a selected state |
| Known creation and proved empty repository | Full interval begins at creation | No selected historical state |
| Unknown creation | Use proved bounded membership. Do not claim the full creation-based interval. | Hold any answer requiring the missing bound. |

For a requested bounded interval evaluate each requested day, including gaps and endpoints. Do not convert a date before an applicable lower bound into an observed zero just because an iteration can visit it. A full start later than the closed end yields no eligible dates. Do not infer the creation bound from the first observed event.

**Check.** Creation on 4 January and imported events on 1 January allow a 1 January census. They do not establish stock for 1–3 January. Starting at creation would reduce work at the cost of dropping verified imports. That choice would answer a different question about post-creation events.

## 2. Establish two sets per closed day

**2.1.** `H-EVENT-SETS` **FIXED.** Realize [W-GIT-DAY](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#3-closed-day-membership), [W-GIT-CHANNEL](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#3-closed-day-membership) and [W-CENSUS-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) within [H-GIT-DOMAIN](02-Commit-days-and-stock-selection.md#1-determine-the-horizon). For each distinct reached commit normalize its committer instant to UTC, take the half-open civil day and test membership in the selected closed interval. A timestamp with offset +03:00 at 00:15 on 2 January belongs to 1 January UTC. Do not prune exploration by date, author, first reachability or equality of trees. A member can enter one event set per repository in this graph.

For every eligible day provide the following evidence even when a channel has no events.

| Subject | Result for that ID and date |
| --- | --- |
| non_merge | Roots and commits with one parent |
| merge_first_parent | Commits with at least two recorded parents, counted once each |
| coverage.history | Combined count in commits. Verify it equals the sum of the two cardinalities. |
| coverage.history_channel and commits | Per-channel membership status, protected comparison evidence and the corresponding count. The proof itself adds no amount. |
| coverage.history_refresh | Separate subsequent verification over eligible dates only. Initial measurement does not authorize an arbitrary later verification. |

Send the exact identities, ordered edges, proof context and times to the authorized comparison process. Keep private identities out of public dimensions. An empty set in one channel can coexist with a nonempty other channel. A complete event count alone cannot certify the measurement of changes.

**Check.** Seven ordinary commits and two merges give nine. A three-parent merge whose tree matches the first parent's contributes one integration event and can have zero file operations. A first-parent-only walk for the census would miss side commits. Use it only to choose the retrospective state or the integration comparison.

## 3. Choose the root of a stock

**3.1.** `H-STOCK-FRONTIER` **FIXED.** Realize [W-GIT-STATE](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#4-two-stock-populations) for [W-STOCK-FIELDS#coverage_stock_reachable](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) and [W-STOCK-FIELDS#reachable_commits](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields). For observed stock use the selected tip and its entire [H-ANCESTRY](01-Git-pin-and-ancestry-verification.md#3-prove-closure) result, irrespective of event cutoff. Carry the acquisition and associate the stock with D. For historical stock first require the eligible domain from [H-GIT-DOMAIN](02-Commit-days-and-stock-selection.md#1-determine-the-horizon). Start at the pinned tip. Stop at the first commit in first-parent order whose UTC day is at most the requested day. If too late, advance to its actual first parent. A complete walk exhausting the chain has no state. A missing edge leaves the selection unresolved.

Use the selected commit's tree as the tree input. Count the selected commit and every distinct ancestor through **all** parents for reachability. Preserve observed and reconstructed sources separately. The selected tree and reachability each require their own verification. Neither identifies which head a user actually saw then. For consecutive dates the same selected commit can be reused on proof that the selection still holds. Do not assume that parent dates decrease.

**Check.** Let A be dated 5 January, B and C be children of A dated 1 January, and M a 3 January merge with parents B then C. Creation precedes January. For day 1 the events are B and C. The retrospective choice is B with two reachable commits including A. Observed M has four. On day 3 choose M, with all four. Reversing the parent order in a different merge selects C for day 1 at the same count. Sorting by date would require an arbitrary tie and can choose a side branch. Prefer it only for an explicitly different state definition.

## 4. Build the comparison domain

**4.1.** `H-REVISIT-DAYS` **FIXED.** Realize [W-GIT-DIFFERENCE](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#5-changed-membership) and guard [W-CHANNEL-BASIS](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#1-membership-proof) for a repeat of [H-EVENT-SETS](02-Commit-days-and-stock-selection.md#2-establish-two-sets-per-closed-day). Within the authorized scope take the union of newly eligible dates, previously covered dates potentially displaced, outstanding obligations and any other dates affected by changed members or checks. Compare at the exact ID, day and channel. For a new empty day retain the day in the comparison. If a necessary withdrawal would fall outside the authority, suspend the dependent change and identify the additional scope needed.

Pass each whole proposed day with both channel sets, the previous basis where available, worker limitations and any affected old file results. Do not call two positive populations equal from their counts or from a common tree. Keep new census evidence independent of replay completion. A changed graph can also move a first-parent choice without changing the displayed number. Revisit affected stock separately with [H-STOCK-FRONTIER](02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock). Never renew a verification merely from a later file receipt.

**Check.** Replace ordinary members a,b by b,c at a count of two. Work must cover b,c and account for withdrawal of a. A day containing only a may become empty under another rewrite. In the example of M, A becomes an eligible event on 5 January even without another push. Appending only new tip differences is attractive for stable histories but is sufficient only with proof covering removals, delayed dates, the whole old domain and all deferred work.

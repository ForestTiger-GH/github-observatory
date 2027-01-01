# Reachable events and dated stock

Three questions about the same commit produce distinct results. Which day contains the event, which tree represents a past day, and how much history is reachable from that tree’s commit?

Candidate design · GHO / A01 · L130 · [L130 dependencies](06-Dependencies-for-L120-to-L150.md#2-l130) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000130 Reachable events and dated stock

**1.1.** `#R01` **FIXED.** For the selected ID obtain the proved date domain from the request, creation evidence, earliest reachable committer day and prior claims due for comparison. An unknown birth cannot prove a creation-based start. Within the authorized interval visit each distinct reachable commit once and bucket by UTC committer date. Keep roots and single-parent members in ordinary, all others in merge. Supply both exact sets and their separate counts for every eligible day, including empty sets on proved closure. Verify the total equals their sum.

For an observed state take the pinned tip. For eligible historical stock walk its first-parent chain until the first member dated no later than the requested day. An exhausted complete chain has no state. A missing required edge leaves a gap. Compute selected reachability separately through all parents, including later-dated ancestors. Do not remove a member during traversal on date alone.

Compare each channel at all newly relevant, previously supported, outstanding or potentially displaced dates. Include a vanished population as a proposed empty set only on supporting evidence. Send the pair of sets with proof for joint reconciliation. For new direct membership bind the qualified selection receipt. Carry proof completion and any later measurement separately. Missing timing bars the dependent new observation. Revisit affected stock independently. Stop a dependent replacement if required withdrawals exceed scope.

`#V01` **Check.** Root A is dated day 5. Children B and C are dated day 1. Tip M on day 3 has parents B then C. With earlier creation, day 1 has two ordinary events, chooses B and reaches B and A. Observed M reaches four. Swapping the parents selects C for day 1 at the same count. Reject reuse justified by the count alone.

## 2. Exchanges and failure

**2.1.** `#P01` **Population and dates.** Return the exact event sets, selection witnesses and unresolved scope. A separately proved tree can support a narrower answer. A census supplies no proof of completed file comparisons.

**2.2.** `#P02` **Local graph check.** Reconstruct from the supplied authorized proof alone. Require the exact ordered edges and selection context. An absent parent produces a limitation, never a new fetch.

## 3. Invariant and alternative

**3.1.** `#I01` The graph owner enforces distinct membership per channel and day under one selected graph. The selected predecessor and its reachability have independent proof obligations.

**3.2.** Sorting by timestamp gives inexpensive historical lookup but can select a side branch and fail on reversed dates. An index is suitable only when it reproduces the first qualifying position and its complete supporting chain for each request.

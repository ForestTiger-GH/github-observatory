# Git census replacement, pending flow and verification time

Replacing one commit by another can preserve every daily count and invalidate the only recorded file addition. Losing the evidence needed to compare two sets creates a different problem. It can leave the earlier addition usable for a historical question but unverified against the new graph.

This candidate inherits the December 2026 census and flow distinction. Rules for unresolved membership and the evidence required for a fresh result are FIXED for the candidate.

1. Establish the membership relation.
2. Preserve, replace or withhold the dependent quantities.
3. Distinguish unresolved identity from a verified change.
4. Establish the date through which each result was checked.

## 1. Membership proof

**1.1.** `W-CHANNEL-BASIS` **Inherited.** Compare within one ID, UTC committer day and [Git channel](../03-Measured-quantities/05-Git-graph-and-dated-populations.md#3-closed-day-membership). A complete census establishes both channel counts. Its total, if supplied, equals their sum. The public basis on a channel proof and a matching basis on a common flow control bind those results to the same membership. A private comparison witness serves renewal. Neither the acquisition clock, tree equality nor the total replaces that witness. Do not expose the private identity.

**Check.** Two roots dated the same day can have identical file trees and different identities. One reachable root per graph gives one event each. A stored flow basis different from the corresponding census proof fails attribution even for an ordinary read.

**1.2.** `W-MEMBERSHIP-RELATION` **Proposed.** Require verified complete member sets or an equivalent comparison in a compatible protected context. The same members in another enumeration order count as the same set. Different counts for the same complete population definition or a demonstrated member substitution establish change. Two verified zero counts establish identical empty membership. Without comparable evidence, equal nonzero counts leave identity unresolved. A new basis spelling after a key change alone establishes neither equality nor substitution. Use opaque 64-digit lowercase hexadecimal values for new public membership and reconstructed tree proofs, in their separate domains.

**Check.** A lost comparison key and a genuine rewrite can both produce unequal new tokens with one event on each side. Treating every such case as a rewrite would withdraw valid measurements unnecessarily. An independently preserved comparison of the original sets could remove the ambiguity.

## 2. A verified population

**2.1.** `W-CENSUS-INDEPENDENCE` **Inherited.** Reconcile a verified census independently of completion of material replay. Preserve admitted membership and measurements when equivalent, including their original observation clocks. For a proved membership change replace the affected census and withdraw obsolete file amounts, breakdowns, distinct counts, controls and obsolete empty proofs. Retain every unaffected channel and unrelated family. For an unresolved sibling use the whole-day decision below. Pending replay supplies explicit coverage. Do not reuse a flow result across an unproved basis or count the old and new quantities together.

**Check.** Replace {a,b} by {b,c} in the ordinary channel. The ordinary count remains two and the merge count can be unchanged. An older addition due to a cannot survive as a measurement on the new set. A daily views pair of zeros survives exactly. If both events disappear, a newly proved zero census still needs its own [empty flow authority](03-Sparse-amounts-and-empty-channels.md#3-empty-channels).

**2.2.** `W-FLOW-REPLACEMENT` **Proposed.** On a changed membership take independently verified new work under the new basis. For each of the six common file controls without a settled measurement preserve the actual limitation. Use not_observed with pending_replay for outstanding work, differentiating explicitly disabled text. Keep a proved inapplicable side distinct. Include the channel proof, status and evidence clock. A channel can have exact commits with unknown file work. A request to change only the census must also permit required invalidation. If the authorized scope excludes that effect, hold the conflicting change and identify the necessary broader scope.

For proved identical membership and compatible settings apply [coverage extension](05-Reconstruction-ranges-and-tree-evidence.md#4-a-common-comparison-for-repeated-git-measurements) independently to each common control and its dependent detail. Require agreement across the retained and new populations, channel and endpoints. Hold any change that would combine incompatible results. Preserve an independent valid sibling. Reopening an incompatible method requires the separate measurement decision.

**Check.** A changed day has four established additions but no new size work. Operations can be four, bytes pending and text deliberately disabled. On the same basis a later 1/4 sample cannot evict an admitted 3/4 sample because both are partial. Replacing the whole channel together simplifies consistency checks. It is necessary when the controls cannot be independently attributed.

**2.3.** `W-DAY-CUTOVER` **Proposed.** Require one verified graph for both counts of an ID and day. A proved change in either channel requires the new complete census for both together. Carry old file evidence forward only on proved equal membership. For a sibling with unresolved membership use new independently established measurements or explicit pending coverage under W-FLOW-REPLACEMENT. Apply the same coverage rule to the first admission of a new population without a prior reading. Preserve its older readings in the prior edition only. Admit no claim that its old members changed or remained equal. The new graph establishes its own counts at its own check time. If either the whole census or the necessary withdrawals fall outside the grant, hold this day's change together. Other dates and families retain their own tests.

**Check.** The old day has two ordinary events with one file addition and no merge. The new graph has two ordinary events without a comparable witness and one proved new merge. With authorization and no replay, the new total is three on the new graph, with no ordinary file amount. The old addition remains historical. Delaying the entire day would preserve the previously displayed amount but leave a known replacement unapplied. Independent generations could work only with distinct dated censuses and explicit refusal of mixed totals.

## 3. Lost comparison evidence

**3.1.** `W-UNPROVED-RENEWAL` **Proposed.** If the new graph is incomplete, do not renew or withdraw prior measurements on its authority. When neither channel has proved change, keep both prior counts and their dependent flow together if any unresolved equal positive population has earlier measured flow and lacks a sufficient replacement. Do not mix generations. A proved change in the other channel instead activates W-DAY-CUTOVER. Report the unresolved comparison and give neither retained result the new verification time. If no such hold applies, a complete new census can supply a first basis and explicit pending measurements where none existed. Proved equal channels retain their earlier acquisition clocks. A replacement judged sufficient on only one of two held channels cannot release the day.

In the absence of a proved change on that day, require a replacement of an unproved positive population with prior measured flow to establish its own whole census and complete operations, distinct paths, before bytes and after bytes. Require all previously measured optional scopes to be settled under compatible settings with their own proof of completeness or genuine inapplicability. Otherwise leave the proposed replacement pending outside the prior evidence. Never claim comparable membership from the admissibility of a replacement. Preserve the earlier edition for its own question.

**Check.** One event and one addition were observed on 4 January for 3 January. The 5 January count is one, with no common witness and replay deferred. The old count and addition remain readable. Neither receives a new check time. If substitution were proved, the count could be reverified immediately and the old addition would be withdrawn. Discarding all old work on loss of private state avoids keeping uncertain attribution, but destroys established historical readings. Prefer explicit withdrawal when reliable evidence invalidates them.

**3.2.** `W-HISTORICAL-FLOW` **Inherited.** Retained file evidence lacking a basis can contribute under its original conditions to an ordinary query with adequate dated census and its own acquisition and coverage. It supplies no membership verification time for a freshness requirement. A supplied conflicting basis is an inconsistency and cannot use this exception.

**Check.** A retained unkeyed empty marker can establish zero additions for an ordinary question while failing a freshness test at its own clock. Deleting the basis on a conflicting new result cannot turn it into admitted historical evidence.

## 4. Verification threshold

**4.1.** `W-HISTORY-THRESHOLD` **Inherited.** For the applicable channel, history_after is an inclusive minimum instant of acquisition or subsequent verification. Require the complete dated census or a valid applicable empty range. For direct census use the channel evidence clock when available, otherwise the common census clock. For direct flow require the matching membership proof. A channel lacking a comparable basis can qualify its count by direct acquisition alone. For a channel with a basis, or a supported empty interval, credit only later checks applicable to the same evidence. For an empty interval use its own establishing instant and applicable subsequent checks. A history-only interval supplies no file result. Missing renewal cannot erase the original clock.

**Check.** Acquisition on 7 December, valid verification on 31 December at 02:05 UTC. The requirement for that very instant passes. One second later fails in the absence of another qualifying verification. Even a qualifying time cannot complete a partial byte amount, supply an unmeasured one or date the events to December if their committer day is in November.

**4.2.** `W-REFRESH-DOMAIN` **Proposed.** A new normal coverage.history_refresh states a verified inclusive interval for one ID through the target, with complete status and source_observation at the check. Cover only a contiguous suffix actually reconciled across both channels. Exclude through the last date with unproved membership or absent required evidence. An empty suffix supplies no new refresh. Newly settled membership with pending file work can be verified. No refresh creates an absent observation. Preserve prior verification where still applicable. Never use a check of displaced membership to verify its successor.

Use the latest applicable qualifying clock for a threshold, with proof that the check concerned the selected evidence. Where one refresh slot cannot preserve a wider prior scope and a newer shorter one, keep the wider still-valid prior scope and report the narrower improvement separately without claiming a new stored verification. On equal domains keep the later valid check. Reject a proxy as new verification.

**Check.** A recheck over days 1–5 leaves day 3 unresolved. Only 4–5 qualify for a new suffix. If day 5 is unresolved no suffix qualifies. A prior 1–5 check in the same slot can still establish the old time for unchanged memberships. Presenting the new time for all five days would overstate the result. Multiple intervals per slot could preserve more freshness but would require a distinct public identity and overlap policy.

**4.3.** `W-FLOW-WATERMARK` **Proposed.** Apply the channel membership time to every directly supported file measure on that basis. A later acquisition of the files alone supplies no membership check. Keep its actual clock visible for the measurement. Conversely a later verification of the same members can qualify an older measurement without making that measurement newer. Use the qualifying flow interval's check for an inferred empty channel. A direct census displaces that interval.

**Check.** A channel proved on 2 January, files measured on 8 January and no intervening verification fail a 5 January history threshold. A matching 6 January membership check qualifies the same result. Taking the latest of all clocks would accept work on a stale pin. Use the file clock as membership time only when it also records an independent qualifying graph check.

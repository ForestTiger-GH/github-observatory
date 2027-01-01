# Acquiring popular paths and referrers without crossing the visibility boundary

Every item belongs to a returned selection. A verified empty selection proves something about that response. It gives no count for a label that is absent. A response that fails the visibility test supplies no public selection at all.

These candidate mechanisms apply to the December 2026 rolling audience families. They keep each receipt, rank and window distinct from daily Traffic and from any later permission to display the items.

1. Decide whether this list can be acquired.
2. Test the original label and its interpretation.
3. Accept or reject the returned selection as a unit.
4. Distinguish an empty selection, a suppressed result and a missing rank.

## 1. Select the list and close its identity

**1.1.** `H-LIST-REQUEST` **FIXED.** Realize [W-NAVIGATION](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#1-access-changes-during-or-after-observation), [W-LIST-RIGHTS](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#2-exposure-and-item-eligibility) and [W-ROLLING-UNIT](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#1-list-identity-and-time) for one eligible ID and D from [H-SCAN-HANDOFF](02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan). Check [W-LIST-REPEAT](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#4-a-repeat-is-a-new-exposure-decision) before dispatch. Preserve a complete list including an empty one. Do not fetch a replacement for a partial selection containing items whose receipt would be displaced. For a still-unsettled selection use the repository's popular paths or popular referrers request with a separate authorized source grant. Apply [H-DISPATCH](../01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance) and [H-IDENTITY-INTERVAL](01-Observer-and-repository-resolution.md#4-check-a-name-addressed-observation) to each. Require verified public visibility and matching identity at opening and closing. A prior public scan cannot cover a failed closing check. A daily aggregate can remain eligible under a different grant.

If visibility is established as restricted, suppress new navigation. Where the source is known outside scope report inapplicability without revealing protected detail. Unverified identity or visibility supplies neither an exclusion nor an empty list. A failed shared check prevents new dependent work until re-established. For paths also require compatibility with the actual retained calendar name on D. Keep the two list families separate on every outcome.

Date a qualifying list by [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock) on its own response. Keep both source bounds in UTC only with established start strictly before end. Otherwise leave both unknown and flag contradictory supplied evidence for review. Never derive bounds by subtracting fourteen days. If the discrepancy makes the selection itself ambiguous, withhold it.

**Check.** Acquire paths while public and lose visibility before the closing check. No path is eligible even when its spelling is impeccable. A later permitted public referrer acquisition has its own receipt. A single shared check at discovery would save calls but would miss the intervening restriction. Replace the two checks only with source evidence establishing the same binding and rights over each acquisition.

## 2. Qualify an original label

**2.1.** `H-NAVIGATION-LABEL` **FIXED.** Realize [W-LIST-LABEL](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#2-exposure-and-item-eligibility) for an item passing [H-LIST-REQUEST](05-Rolling-lists-and-navigation-eligibility.md#1-select-the-list-and-close-its-identity). Treat labels as data. For a referrer require 1–253 ASCII characters, first an ASCII letter or digit and remaining characters only letters, digits, ordinary spaces, dots or hyphens. Preserve spelling. Do not follow a link or infer an origin identity.

For a path keep the original string of at most 2,048 Unicode code points. Apply these tests before retaining the literal.

1. Require exactly one leading slash. Split on literal slashes. The first two complete segments must match the selected owner and repository without regard to ASCII letter case. Accept the exact root, a trailing slash or further segments. Preserve the case of subsequent segments.
2. Reject C0, DEL or C1 controls, backslashes, dot or double-dot segments, query and fragment delimiters. Reject malformed percent escapes and encoded separators. Decode percent octets exactly once as strict UTF-8. A plus stays a plus.
3. Require the same permitted boundary and segment tests on the decoded form. Refuse any surviving percent followed by two hexadecimal digits or any interpretation that could leave the repository. Never decode repeatedly until a spelling fits. Do not retain the decoded substitute, title or query.

**Check.** For the invented label `sample/demo`, `/Sample/Demo/Page` passes the name test. Reject `/sample/demo2/Page`, `/sample/demo/%2e%2e/a`, `/sample/demo/a%2Fb` and `/sample/demo/a%253Fb`. In a referrer even a literal slash fails. Trimming to a prefix would merge valid and invalid subjects. Extend the grammar only with unambiguous source interpretation and renewed exposure review.

## 3. Establish the whole observation

**3.1.** `H-LIST-ASSEMBLY` **FIXED.** Realize [W-LIST-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#5-audience), [W-LIST-PAIR](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#1-list-identity-and-time), [W-LIST-ADMISSION](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#2-exposure-and-item-eligibility) and [W-LIST-POSITION](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#3-what-an-item-lookup-can-prove) for a successful whole array. Retain at most ten distinct original labels passing [H-NAVIGATION-LABEL](05-Rolling-lists-and-navigation-eligibility.md#2-qualify-an-original-label). Require each item's nonnegative integer count and an integer unique count from zero through count inclusive. Reject Booleans and numeric text. Give each new item the one-based position in source order. Keep the common ID, D, family, source receipt, window and exact label for its three values. A tie in counts does not change order.

| Parent counting items | Item amount | Same-item unique visitors | Source position |
| --- | --- | --- | --- |
| coverage.traffic_paths | path_views | path_unique_views | path_rank |
| coverage.traffic_referrers | referrer_views | referrer_unique_views | referrer_rank |

Reject the whole new selection for an invalid pair, unsafe label, duplicate, eleventh item, incomplete response, missing required check or inconsistent count. Emit a complete parent with the number of admitted labels only after all checks. A retained historical position must be distinct within its list and in 1–10. Preserve absent historical rank as unknown even when a file order exists. A separately labeled filtered presentation could rescue part of a permitted result. It cannot certify the returned selection.

**Check.** Two different labels each with 5 views and 3 unique visitors receive ranks 1 and 2. Reversing the source order changes both ranks. Replacing the second label by the first invalidates the response. A retained selection with two missing ranks remains unranked, while two explicit ranks of 2 conflict.

## 4. Pass the status through to the reader

**4.1.** `H-LIST-EVIDENCE` **FIXED.** Realize [W-LIST-COVERAGE](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#3-what-an-item-lookup-can-prove) for each family from [H-LIST-ASSEMBLY](05-Rolling-lists-and-navigation-eligibility.md#3-establish-the-whole-observation). Carry a status even when a permitted caller receives no items. Use complete with item count zero for a verified empty selection. Preserve an earlier incomplete selection as partial, including a zero-item partial. Use unavailable for an applicable failed attempt, not_observed for missing work and not_applicable for a proved exclusion. Only a measured item in the qualified selection can support its own quantity. A partial selection supports a known subtotal for a measured item. An absent item never supplies a zero. Apply [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) again before new distribution. Suppressing delivery does not revise the acquisition.

**Check.** A partial list containing a zero pair for one label supports that subtotal. A complete empty list supplies no amount for it. A change from 20 to 22 in adjacent rolling reports could mean two arrivals or nine arrivals and seven departures. Two origins and two destinations with five views each may describe just ten visits altogether. Adding the lists or assigning origins to destinations would require disjoint or linked evidence outside these selections.

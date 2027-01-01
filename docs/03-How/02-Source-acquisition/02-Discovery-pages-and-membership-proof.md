# Following discovery pages to a defensible denominator

One failed continuation can leave hundreds of plausible names and no usable portfolio count. The decisive evidence consists of the completed traversal, its exact members and the scope in which those members were visible.

These candidate mechanisms govern the December 2026 normal and public discovery paths. A complete traversal describes what the observer received. A snapshot of simultaneous ownership would require a stronger source guarantee.

1. Establish the initial list request.
2. Follow every required continuation within the original scope.
3. Produce the count and its exact membership evidence.
4. Distinguish a changed roster from an incomplete attempt.

## 1. Start a traversal

**1.1.** `H-SCAN-REQUEST` **FIXED.** Realize [W-TRAVERSAL](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) under [W-OWNER-SCOPE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) for a new selection. Start with [H-OBSERVER](01-Observer-and-repository-resolution.md#1-establish-the-observer). Bind the approved GitHub API origin, source contract version, owner, observer and permission scope, endpoint, query, sort and page size. Keep that identity throughout. In the authenticated path request the user's repositories with affiliation owner and visibility all. In public historical mode request the identified user's public owner list. Use ascending full name and a requested size of 100. Start an empty set of returned owned IDs and a set of visited page identities for this traversal alone.

Each read uses [H-DISPATCH](../01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance) and [H-REPLY](../01-Run-control/04-Request-accounting-and-retry.md#2-response-classification). A logical retry of the same request retains its place. Consume a successful page once. Keep the limits from replies that failed. Do not mix pages from earlier traversals, change the filter after a denial or infer the missing end from the catalog. Resuming at a saved position would save calls but a removed item can shift the remainder. Require a still-valid, source-bound common snapshot before such a resume.

**Check.** The observer receives a and b from the ordered list a, b, c, d. Removal of a before a positional request beginning at position three can leave just d. Even a technically complete result a, b, d proves neither absence of c throughout the run nor deletion of a.

## 2. Consume one page

**2.1.** `H-CONTINUATION` **FIXED.** Guard [W-TRAVERSAL](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) and [W-SIGHTING](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) at each step of [H-SCAN-REQUEST](02-Discovery-pages-and-membership-proof.md#1-start-a-traversal). Require an unambiguous successful array. Interpret each returned entry through [H-SIGHTING](01-Observer-and-repository-resolution.md#2-accept-an-owned-entry) and reject any repeated owned ID across or within pages. A short page does not itself terminate the walk.

1. Interpret the continuation indication of the selected source contract. For a link header parse relation tokens and delimited targets, preserving commas inside a target or quoted parameter. Distinguish an authoritative absence of next from missing or malformed continuation evidence. Reject competing next destinations. For a cursor require an unambiguous continuation flag and a usable successor when true.
2. Before another send, resolve the destination under the same approved HTTPS API origin, account, endpoint, filters, order and grant. Allow the applicable page or cursor to advance. Refuse credentials in a destination, ambiguous or changed scope and unproved redirection. Preserve opaque cursor identity. Check the normalized request and next position against the visited set. A cycle, stalled cursor or empty successor defeats completion. A retry of the same attempted read is not a new successor.
3. Follow a valid next even with fewer than 100 items. Require a nonempty first page if continuation is indicated. Accept an empty first array with established end as an empty result. A full-size page with established end needs no extra empty page. If the end is uncertain, keep the prefix protected for diagnosis and close without a denominator.

**Check.** A first page containing only 11 and pointing to a page containing 12 and a proved end yields two, including when a cursor contains a comma. Replace the second page by a repeated 11, an empty array, a next pointing to itself or an error. All four fail. Counting rows or guessing the end from page size alone would be sound only for an interface guaranteeing complete, fixed pagination with the corresponding termination rule.

## 3. Issue a discovery result

**3.1.** `H-SCAN-PROOF` **FIXED.** Realize [W-SCAN-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state), [W-PRESENCE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) and [W-MEMBERSHIP-SCOPE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#4-a-question-may-select-another-set) for a completed [H-CONTINUATION](02-Discovery-pages-and-membership-proof.md#2-consume-one-page) sequence. Use [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock) on the final successful receipt. Deliver the scope, traversal outcome, acquisition, exact set of ID and label pairs and any independent limitations to the receiving operation. Preserve the member list as the evidence for the count. An empty set carries a known count zero. An unproved end has no such count.

For eligible normal discovery on D, propose one complete `coverage.discovery` control in repositories and `repository_present` equal to 1 once per returned owned ID. Verify distinct ID count against that control. A zero presence value needs explicit evidence of absence in that complete scope. Do not generate negative rows for everyone missing from a prior catalog. An explicit lookup of an absent row yields no stored measurement. A historical selection identifies its plan participants. It supplies no normal discovery for old dates. Never add a project assignment, a commit, a description or a measurable Traffic endpoint as a membership criterion.

**Check.** With 11 and 12 returned, two positives for 11 and none for 12 fail even at count two. A project containing 11 twice still refers to one member. A verified empty scan and an unavailable first page both supply no new positive rows. Only the former has a complete denominator. Storing only the count would be smaller but would lose the test against the actual members.

## 4. Continue after a partial or changed scan

**4.1.** `H-SCAN-HANDOFF` **FIXED.** Guard [W-PARTIAL-ROSTER](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) and [W-REPEAT-ROSTER](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) when releasing work from [H-SCAN-PROOF](02-Discovery-pages-and-membership-proof.md#3-issue-a-discovery-result). Supply both the incoming set and any prior control, membership, scope and dated labels for D to reconciliation. Apply [H-ROSTER-REPEAT](../04-Evidence-reconciliation/01-Discovery-repeats-and-catalog-revisions.md#1-fix-the-days-population) before per-ID normal measurement. Wait for the permitted work set even when the new traversal is complete. With a failed traversal record the limitation. Authorize no new work from that prefix. An incompatible observer requires a fresh authorized selection. An earlier complete membership retains its own evidence.

With a prior valid complete roster use only its intersection with a fresh compatible complete traversal. Keep changes visible to the operator. With only prior positive evidence require every such ID in an otherwise admissible complete traversal. Hold a conflicting replacement. If no further traversal completes, report the unsettled day without using a historical plan to fill it. An explicit reading of an independently proved member can remain valid.

**Check.** A complete 11,12 followed by 12,13 permits work on 12 only. An earlier partial 11 followed by 12,13 cannot support a complete count beside 11. A new complete traversal including 11 could settle that case. Taking the union would maximize coverage but would invent a population never returned under the admitted scan.

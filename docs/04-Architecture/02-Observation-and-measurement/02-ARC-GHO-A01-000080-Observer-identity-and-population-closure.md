# Observer identity and population closure

An endpoint can return a well-formed result for the repository that now holds a name. The identity coordinator keeps that fact separate from the repository selected by the request.

Candidate allocation · GHO / A01 · A80 · same Git edition for all references. Scope covers authorized owner discovery, local public history, explicit selection and per-repository readings. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000080 Observer identity and population closure

**1.1.** `#R01` **FIXED.** Decides and enforces [H-OBSERVER](../../03-How/02-Source-acquisition/01-Observer-and-repository-resolution.md#1-establish-the-observer), [H-SIGHTING](../../03-How/02-Source-acquisition/01-Observer-and-repository-resolution.md#2-accept-an-owned-entry), [H-SELECTOR](../../03-How/02-Source-acquisition/01-Observer-and-repository-resolution.md#3-resolve-a-request), [H-IDENTITY-INTERVAL](../../03-How/02-Source-acquisition/01-Observer-and-repository-resolution.md#4-check-a-name-addressed-observation). Bind the observer, account identity and permitted scope for the traversal. Authorize use of each sighting or selector binding for that scope alone. Own the opening and closing checks around a named acquisition. Associate each with its exact dependent replies and retain qualified proof through comparison. An ID or visibility conflict withdraws only the results dependent on that check. A new selection cannot repair the old interval.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-SCAN-REQUEST](../../03-How/02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#1-start-a-traversal), [H-CONTINUATION](../../03-How/02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#2-consume-one-page), [H-SCAN-PROOF](../../03-How/02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#3-issue-a-discovery-result), [H-SCAN-HANDOFF](../../03-How/02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan). Own the page chain, visited positions, distinct member set, typed labels and completion evidence for one scan. Deliver both the traversal and earlier population evidence for reconciliation. Release normal work only on return of the matching repeat decision for that traversal, prior edition and D. No roster or measurement from a failed prefix. Historical selection has its own scope and cannot complete a normal scan.

## 2. Interfaces and authority

**2.1.** `#P01` **Identity.** Accept the authorized observer and owner, intended operation, selector or observed record, matching index and any known prior ID. Return a verified binding with its observed spelling, limits and evidence or an unresolved or conflicting result. For a live lookup use the approved access path. A check against supplied records alone cannot renew visibility. Apply #R01.

**2.2.** `#P02` **Traversal.** Take one fixed selection contract. Return the ordered page evidence and exact accepted set with scope, final receipt and status, or a limitation. Each continuation consumes a separate dispatch. A duplicate cannot stand in for a missing ID. A complete return describes the observed traversal, without proof of a simultaneous census. Apply #R01, #R02.

**2.3.** `#P03` **Normal work set.** Take the traversal and bound reconciliation answer. Cross-check both set identities, compatibility and permitted subset before releasing IDs. On disagreement hold new work and preserve the prior control. Return the difference for protected reporting. Apply #R02.

**2.4.** `#P04` **Identity interval.** Open a scoped request group against an authorized name and ID. On close require matching evidence for every dependent observation, including both visibility checks where applicable. Return qualified identities and failures. Preserve each data response's own clock. Matching endpoints cannot prove continuous identity. Apply #R01.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #R02 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires access decision | each live look-up or protected use |
| #R01, #R02 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires controlled request | live account, repository or page lookup |
| #R02 | [A30#P02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires scan time | last successful receipt |
| #R01, #R02 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected record | retained identity or traversal proof |
| #R01, #R02 | [A70#P01](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits direct service access | all selections |
| #R01 | [A320#R01](../06-System-composition/01-ARC-GHO-A01-000320-Invocation-routing-and-composition-of-effects.md#1-arc-gho-a01-000320-invocation-routing-and-composition-of-effects) | requires commissioned observer context | selecting the account |
| #R02 | [A160#R01](../03-Evidence-and-verification/03-ARC-GHO-A01-000160-Roster-and-observation-replacement.md#1-arc-gho-a01-000160-roster-and-observation-replacement) | requires repeat decision | releasing normal work after traversal |

## 4. Invariants and challenges

**4.1.** `#I01` Rebinding a label, losing a page or changing credentials cannot join evidence to a different subject or erase the older population.

**4.2.** `#V01` Test #R01 with ID 11 at opening and 12 under the same name at close. Withhold the dependent result even if the body is valid. Test #R02 with prior complete {11,12} and fresh compatible complete {12,13}. Only 12 can pass the work gate. An incomplete second traversal releases none.

**Boundary choice.** An endpoint-specific identity cache reduces calls. It can miss a transfer during an unrelated request. Reuse an opening witness only for the same continuing operation under the required scope and interval. A true common source snapshot could subsume repeated checks.

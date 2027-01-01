# Protected progress and conditional storage

A private progress record can save work only when its originating evidence and the proposed reuse still agree. Neither a familiar object address nor a successful local write proves that relationship.

Candidate allocation · GHO / A01 · A240 · same Git edition for all references. Scope covers protected local progress where enabled and the optional hosted private object, independently of historical job staging. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000240 Protected progress and conditional storage

**1.1.** `#R01` **FIXED.** Decides and enforces [H-PENDING-RECORD](../../03-How/06-Publication-and-recovery/05-Checkpoint-acceptance-and-class-specific-reuse.md#1-stage-the-minimum-record), [H-CREDIT-ORIGIN](../../03-How/06-Publication-and-recovery/05-Checkpoint-acceptance-and-class-specific-reuse.md#2-establish-the-origin), [H-CREDIT-COMMIT](../../03-How/06-Publication-and-recovery/05-Checkpoint-acceptance-and-class-specific-reuse.md#3-replace-one-accepted-record), [H-CREDIT-CONTEXT](../../03-How/06-Publication-and-recovery/05-Checkpoint-acceptance-and-class-specific-reuse.md#4-authorize-the-requested-use), [H-CREDIT-CLASS](../../03-How/06-Publication-and-recovery/05-Checkpoint-acceptance-and-class-specific-reuse.md#4-authorize-the-requested-use). Own pending records and per-ID accepted progress. For acceptance and reuse authenticate the exact invocation, publication and observation tree. For a pending entry require the reserved publication identity and supporting work without asserting publication. Recheck the proof immediately before replacement under exclusion. Verify the old record or qualified absence, preserve independent credit and make only a complete validated successor visible. Keep failed IDs pending. Recheck present scope, membership, method and contribution identity separately for every class on reuse.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-STORE-BINDING](../../03-How/06-Publication-and-recovery/06-Hosted-checkpoint-restore-and-conditional-save.md#1-bind-the-object), [H-RESTORE-BUNDLE](../../03-How/06-Publication-and-recovery/06-Hosted-checkpoint-restore-and-conditional-save.md#2-establish-what-can-be-used), [H-CONDITIONAL-SAVE](../../03-How/06-Publication-and-recovery/06-Hosted-checkpoint-restore-and-conditional-save.md#3-replace-only-the-selected-representation), [H-STORE-OUTCOME](../../03-How/06-Publication-and-recovery/06-Hosted-checkpoint-restore-and-conditional-save.md#4-settle-the-attempt). Own binding, restore, map construction, request condition and outcome for the private object. An absent configuration permits independently authorized cold work. After actual durable local advancement reconcile every incumbent, validate the entire nonempty replacement and retain the exact representation and precondition before handoff. On loss inspect without silently substituting a new condition. Apply the same proof test for exclusion or harmless convergence to this object alone.

## 2. Interfaces and authority

**2.1.** `#P01` **Promotion.** Given a protected pending ID, its exact effect, observed publication and actual current premises, return advanced, unchanged, failed, uncertain or outstanding with the checked generation. A different writer's matching result alone earns no credit. A local interruption calls for reading the actual accepted record before any repeat. Apply #R01.

**2.2.** `#P02` **Reuse.** Take a protected record, independently bound job context and requested class. Return only eligible units, evidence and unresolved scope. A missing event key can invalidate event comparisons while a separately proven stock prefix survives. A reminder supplies no evidence of age. Apply #R01.

**2.3.** `#P03` **Restore or inspect.** Under the bound grant for the exact resource and representation, obtain the full response, its applicable condition and limits. Restore only validated work in a new protected generation. Keep absence, conflict, unavailable response and invalid body distinct. A later inspection can establish current bytes without proving former attribution. Apply #R02.

**2.4.** `#P04` **Save.** Require verified advancement, complete protected selection and a still-eligible condition. Return separately the attempt and any established effect. Retire a consumed condition. Stop on conflict. A later matching representation need not exclude an intervening update. No authority to change the evidence branch. Apply #R02.

**2.5.** `#P05` **Stage pending progress.** On an enabled normal attempt, including a cold start, take the reserved publication identity, owner, observer and permission scope, positive ID, effective settings, working pin and independently supported positions and remainders. Validate version, types, attribution, private comparison context and uniqueness. Stage at most one coherent record per ID and publication in the protected pending location under exclusion. Verify its binding before returning a protected handle. Withhold an ambiguous or unsupported record. No public commit, accepted generation, new credit or remote service is required or produced. Keep the candidate separate. On interruption inspect the actual record under its original lifetime and authority or leave the ID without usable progress. Apply #R01.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #R02 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires current authority | local use and each authorized external operation |
| #R01, #R02 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected binding | private state access |
| #R01, #R02 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires exclusive durable installation | accepted, restored or pending generation change |
| #P01, #P02 | [A220#P02](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#2-interfaces-and-authority) | requires authoritative origin check | confirming continued publication |
| #P01 | [A220#P03](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#2-interfaces-and-authority) | requires established outcome | before promotion |
| #R01 | [A170#P02](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#2-interfaces-and-authority) | requires membership comparison | graph or flow credit |
| #R01 | [A120#R02](../02-Observation-and-measurement/06-ARC-GHO-A01-000120-Historical-job-scope-and-progress.md#1-arc-gho-a01-000120-historical-job-scope-and-progress) | requires contribution mapping rule only | proving reuse of a measured prefix |
| #R01 | [A200#R01](01-ARC-GHO-A01-000200-Local-quality-and-prepared-evidence.md#1-arc-gho-a01-000200-local-quality-and-prepared-evidence) | requires opportunity history rule only | pending age credit |
| #R02 | [A20#P02](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires protected output check | transfer of accepted records |
| #R02 | [A30#P03](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires limiting end | each store operation |
| #R02 | [A220#R02](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#1-arc-gho-a01-000220-reference-transitions-and-effect-reconciliation) | requires exclusion or convergence rule only | possible prior object effect, no branch act |
| #P03 | [A250#P01](06-ARC-GHO-A01-000250-Private-object-service-and-write-conditions.md#2-interfaces-and-authority) | requires authorized read | restore or reconciliation |
| #P04 | [A250#P02](06-ARC-GHO-A01-000250-Private-object-service-and-write-conditions.md#2-interfaces-and-authority) | requires conditional replacement | one eligible save |
| #P03 | [A250#P02](06-ARC-GHO-A01-000250-Private-object-service-and-write-conditions.md#2-interfaces-and-authority) | prohibits replacement | inspection |
| #R01, #R02 | [A230#P02](04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | prohibits reference change | all progress operations |
| #R01 | [A40#R02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#1-arc-gho-a01-000040-workspace-isolation-and-disposal) | requires continuing protection | retaining pending work |
| #R01 | [A200#R02](01-ARC-GHO-A01-000200-Local-quality-and-prepared-evidence.md#1-arc-gho-a01-000200-local-quality-and-prepared-evidence) | requires original effect identity | recording pending work |
| #P05 | [A20#P02](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires restricted content clearance | before installing the pending representation |
| #P05 | [A220#P01](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#2-interfaces-and-authority), [A220#P02](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#2-interfaces-and-authority), [A220#P03](03-ARC-GHO-A01-000220-Reference-transitions-and-effect-reconciliation.md#2-interfaces-and-authority), [A250#P02](06-ARC-GHO-A01-000250-Private-object-service-and-write-conditions.md#2-interfaces-and-authority) | prohibits submission, live settlement and object save | pending preparation |

## 4. Invariants and challenges

**4.1.** `#I01` Acceptance is indivisible for one ID. A whole-object replacement protects every still-valid independent incumbent. No private comparison key, token or location enters the public tree or the outgoing progress map as a secret.

**4.2.** `#V01` Under #R01 stage 11 and 12 on a first local normal attempt. Stop before evidence submission. Neither record can supply an accepted unit or a new reader amount. After a qualifying publication let 11 advance and 12 fail locally. Recover the actual generation of 11 once and keep the prior valid 12. Under #R02 restore absence and observe a competing creation before save. The attempted creation must fail. Losing its reply instead leaves the external question open. Neither case reverses publication.

**Boundary choice.** A shared transaction with publication would reduce the number of receipts but lose independently useful evidence on a store outage. Combine effects only with a common trust boundary, compatible disclosure, one enforceable commitment and equivalent survival on failure.

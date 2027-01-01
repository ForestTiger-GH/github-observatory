# Reference transitions and effect reconciliation

The evidence writer and the report writer can compete for the same branch. One transition authority enforces the receiving condition, while each caller remains responsible for the meaning of its own effect.

Candidate allocation · GHO / A01 · A220 · same Git edition for all references. Scope covers both evidence and report updates, observations after loss, and local synchronization when requested. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000220 Reference transitions and effect reconciliation

**1.1.** `#R01` **FIXED.** Decides and enforces [H-TIP-GUARD](../../03-How/06-Publication-and-recovery/03-Expected-parent-and-publication-outcomes.md#2-require-the-exact-transition), [H-REAPPLICATION](../../03-How/06-Publication-and-recovery/03-Expected-parent-and-publication-outcomes.md#3-count-a-reapplication). Own the operation record, prepared child association, permission to hand off and one reapplication allowance per original package. Receive one verified proposal at a time under exclusion. Check exact destination, identity, parent, actual child, protection of rights through the effect and required movement guarantee. Record possible submission durably before any external attempt. No update for a proved empty change. Before a compatible reapplication consume the allowance durably and bind the actual new base. Require the caller's renewed proof before sending.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-PUBLICATION-RESULT](../../03-How/06-Publication-and-recovery/03-Expected-parent-and-publication-outcomes.md#4-record-the-outcome), [H-REMOTE-FACTS](../../03-How/06-Publication-and-recovery/04-Lost-replies-and-safe-continuation.md#1-separate-the-witnesses), [H-REPEAT-AFTER-LOSS](../../03-How/06-Publication-and-recovery/04-Lost-replies-and-safe-continuation.md#3-decide-whether-to-send-again). Own the evidence of reference movement and the classification of an effect. Keep observation, inclusion, attribution, current semantic satisfaction, package credit, outstanding delivery and local synchronization separate. Use the caller's independently established application verdict for the exact observed revision. On a gap suspend conflicting operations. Only conclusive settlement or proof of safe convergence across all remaining outcomes permits evaluating another submission. No reset of deadline or allowance.

## 2. Interfaces and authority

**2.1.** `#P01` **Guarded operation.** Accept the effect kind, bounded operation identity, full validated change, original and actual parent, active grant, deadlines, public clearance and domain proof. Verify the whole child against that parent. Require an effective expected-value and continuity guard at the receiver. Return a witnessed result, refusal before send, known rejection or pending operation with protected reference. A timeout after handoff is pending. No automatic replay. Apply #R01.

**2.2.** `#P02` **Observe.** Take the exact pending operation or destination binding. Return an attributable observation at a time with available history, parent coverage, transition evidence and unknowns. Bind the actual immutable revision, permitted tree and object evidence, path and absence witnesses and relevant intervening versions needed by the domain comparison. Explicitly identify any unavailable part. Keep the read isolated for that comparison. Keep absence of a witness distinct from proof of absence. No write. Apply #R02.

**2.3.** `#P03` **Settle.** Take the observed facts and domain comparison, prior journal and effect class. Return separate historical, current, outstanding and retry findings. A matching sibling can settle need without package credit. Count an established changed package once. Synchronize only on a separate authorized request against a compatible controlled checkout. Preserve the remote result on a local failure. Apply #R02.

**2.4.** `#P04` **Reapplication.** Given the original proposal, compatible movement evidence and prior submission status, refuse a live unresolved conflict or spent allowance. Record consumption before changing base. Return the one bound reapplication or the reason for stopping. A new process or regenerated asset keeps this history. Apply #R01.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority), [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires authority and exposure checks | before any externally visible transfer |
| #R01 | [A30#P03](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires continuing time | attempt and reapplication |
| #R01, #R02 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires exclusion | operation record access |
| #R01, #R02 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires durable record | before handoff or a change of settlement or allowance |
| #R01, #R02 | [A230#P01](04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | requires authoritative reference evidence | preflight and subsequent observations |
| #P01 | [A230#P02](04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | requires guarded advance | one authorized nonempty proposal |
| #R02 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires inspection permission | inspection and each further protected act |
| #R02 | [A30#P03](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires applicable end | bounded observation or synchronization |
| #P03 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires controlled update | authorized local synchronization |
| #P02, #P03, #P04 | [A230#P02](04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | prohibits submission | observation, settlement or consumption of allowance |
| #R01 | [A190#R02](../03-Evidence-and-verification/06-ARC-GHO-A01-000190-Candidate-correspondence-and-change-limits.md#1-arc-gho-a01-000190-candidate-correspondence-and-change-limits) | requires admissible whole effect | checking an evidence child |
| #R01 | [A210#R01](02-ARC-GHO-A01-000210-Evidence-publication-and-competing-edits.md#1-arc-gho-a01-000210-evidence-publication-and-competing-edits) | requires parent and group verdict | reapplying evidence |
| #R01 | [A210#R02](02-ARC-GHO-A01-000210-Evidence-publication-and-competing-edits.md#1-arc-gho-a01-000210-evidence-publication-and-competing-edits) | requires original publisher scope | reapplying evidence |
| #R02 | [A200#R02](01-ARC-GHO-A01-000200-Local-quality-and-prepared-evidence.md#1-arc-gho-a01-000200-local-quality-and-prepared-evidence) | requires surviving preparation proof | settling an evidence operation |
| #R02 | [A210#R02](02-ARC-GHO-A01-000210-Evidence-publication-and-competing-edits.md#1-arc-gho-a01-000210-evidence-publication-and-competing-edits) | requires exact correction witness | judging a further attempt after a possible correction |

## 4. Invariants and challenges

**4.1.** `#I01` Only #P01 can send. Acknowledgment can establish a transition but cannot supply indefinite currency. An observation can establish a present result but cannot identify its writer without independent evidence.

**4.2.** `#V01` Under #R01 retreat from B to its parent between observation and update. Refuse even a fast-forward to the prepared child. After departure and return require the separate continuity guarantee. Under #R02 find the child in a merge that selected the old contents. Inclusion holds. Require other witnesses for historical credit, attribution and any new attempt.

**Boundary choice.** Two private writers could each implement the guard. Either could overlook a change in receiver guarantees or reset a retry on regeneration. Retain one contract and distinct identities, allowing physically separate executors only with consistent protection of the shared destination and each operation history.

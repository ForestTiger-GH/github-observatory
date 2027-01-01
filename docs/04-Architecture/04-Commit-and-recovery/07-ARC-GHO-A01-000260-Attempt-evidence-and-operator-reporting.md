# Attempt evidence and operator reporting

An operator deciding what to retry needs the last reliable evidence on each affected operation, even when the process stopped before a summary could be written.

Candidate allocation · GHO / A01 · A260 · same Git edition for all references. Scope covers local and hosted attempt results, authorized diagnostics, historical events and remaining work. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000260 Attempt evidence and operator reporting

**1.1.** `#R01` **FIXED.** Decides and enforces [H-REPORT-FACTS](../../03-How/06-Publication-and-recovery/07-Operator-reports-and-disclosure-checks.md#1-assemble-the-report), [H-REPORT-COUNTS](../../03-How/06-Publication-and-recovery/07-Operator-reports-and-disclosure-checks.md#2-count-actual-units), [H-REPORT-PROJECTION](../../03-How/06-Publication-and-recovery/07-Operator-reports-and-disclosure-checks.md#3-deliver-only-justified-diagnostics). Own the assembly of stage facts and counting units. Correlate by attempt, job, package, subject and stage. Preserve actual time, evidence, uncertainty and outstanding action for each outcome. Never infer completion from an absent terminal event. Build a protected account before projecting only the permitted facts for each recipient.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-HOSTED-EVENTS](../../03-How/06-Publication-and-recovery/07-Operator-reports-and-disclosure-checks.md#3-deliver-only-justified-diagnostics), [H-NEXT-ACTION](../../03-How/06-Publication-and-recovery/07-Operator-reports-and-disclosure-checks.md#4-route-the-remaining-work). Own the two hosted historical reporting paths and the recommended recovery action. Use actual measured progress. Emit permitted events at their stage and attempt the separate summary even on handled failure. Record channel-specific delivery where possible. If no channel survives, leave the original duty with the designated operator. A recommendation has no execution power.

## 2. Interfaces and authority

**2.1.** `#P01` **Stage result.** Accept a verified participant outcome or explicit missing witness, unit, scope and correlation. Return the updated protected account with outstanding duties. A repeated report cannot create a second confirmed package. Preserve the difference between confirmed once and still effective. Apply #R01.

**2.2.** `#P02` **Output.** Take the authorized recipient, recorded facts and channel. Return a bounded local report, event or summary and its own delivery result. Failure to expose details leaves the protected status and relevant restrictions in force. A report-only request cannot retry an effect. Apply #R02.

**2.3.** `#P03` **Continuation.** Identify the unresolved operation and return the next safe inspection or a hold with its reason and required owner. On lost access preserve uncertainty. A recommendation to obtain evidence cannot issue a request with the operator's privileges. Apply #R02.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires authorized stage evidence | recovering an interrupted account |
| #R01 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected installation | retaining attempt state within the grant |
| #R01 | [A20#P02](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires projection check | building output |
| #R02 | [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires clearance | each new delivery |
| #P02 | [A50#P05](../01-Authority-and-execution/05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires channel delivery | each authorized hosted event or summary |
| #R02 | [A10#P02](../01-Authority-and-execution/01-ARC-GHO-A01-000010-Operator-mandate-and-custody-of-unresolved-work.md#2-interfaces-and-authority) | requires duty handoff | unsettled obligations or lost reporting |
| #R02 | [A230#P02](04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority), [A250#P02](06-ARC-GHO-A01-000250-Private-object-service-and-write-conditions.md#2-interfaces-and-authority) | prohibits corrective write | reporting or recommending |

## 4. Invariants and challenges

**4.1.** `#I01` Local quality, comparison, shared change, local synchronization, protected credit, object save, refresh and report issue each retain their own evidence. Reporting cannot raise their assurance.

**4.2.** `#V01` Under #R01 receive a local exit 1 and a confirmed change. Preserve both. Under #R02 lose the aggregate summary after an event. Report the known event if allowed. The missing summary neither cancels the effect nor settles a missing stage. If both channels fail, inspect protected records under renewed authority.

**Boundary choice.** One overall indicator would simplify alerts but leave a legitimate retry indistinguishable from a dangerous repeat. Derive a compact summary only while the separate outcomes and recovery route remain available.

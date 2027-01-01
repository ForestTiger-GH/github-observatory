# Historical job scope and progress

A historical job has its own identity and time horizon. A surviving cursor does not show which intervals remain settled on the current archive.

Candidate allocation · GHO / A01 · A120 · same Git edition for all references. Scope covers standalone historical status, plan, measurement, verification input and hosted history packages. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000120 Historical job scope and progress

**1.1.** `#R01` **FIXED.** Decides and enforces [H-HISTORY-MODE](../../03-How/05-Repair-and-verification/01-Historical-requests-and-frozen-plans.md#1-choose-the-operation), [H-HISTORY-ROSTER](../../03-How/05-Repair-and-verification/01-Historical-requests-and-frozen-plans.md#2-establish-the-plan), [H-HISTORY-BOUNDS](../../03-How/05-Repair-and-verification/01-Historical-requests-and-frozen-plans.md#2-establish-the-plan), [H-JOB-IDENTITY](../../03-How/05-Repair-and-verification/01-Historical-requests-and-frozen-plans.md#3-decide-whether-work-survives). Own job identity, roster, ordered requests, families, approved profiles, method and effective limits, selection bindings, frozen end and pin evidence. Explicit dates must be closed at acceptance. A missing end uses plan creation after discovery. A retry of that plan cannot move the end. Separate status and estimates from actual measurement. Require the original public restriction throughout a local public job.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-PROGRESS-LOAD](../../03-How/05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#1-recover-local-progress), [H-CREDIT-UNITS](../../03-How/05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#1-recover-local-progress), [H-OPEN-INTERVALS](../../03-How/05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#2-establish-the-hosted-remainder), [H-PACKAGE-SPLIT](../../03-How/05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#3-split-or-stop). Own protected generations of interim progress, ordered units and package boundaries. Verify the mapping from work to the retained plan before reuse. Recompute hosted holes on the actual admitted archive. Split a package only at an eligible resource limit under the shared enclosing charges. A completed child is a distinct proposed effect. Require its established outcome before proceeding across a dependent change.

## 2. Interfaces and authority

**2.1.** `#P01` **Plan.** Accept the operator's mode, workspace and applicable selection. Route a request for status alone to #P04. A new plan returns bound IDs and pins or explicit unresolved scopes, coverage domain, costs and unknowns. Planning cannot deliver measurements. Supply a verifier the actual saved request and bindings for independent checking. Apply #R01.

**2.2.** `#P02` **Package work.** Accept a verified plan, exclusive workspace, admitted base and remaining budget. Return ordered measured contributions, actual progress generation, withdrawals and unfinished scopes for one package, or an interruption with remaining needs. Close an earlier package before selecting a replacement. A separate caller submits a verified package and feeds back the outcome. Apply #R01, #R02.

**2.3.** `#P03` **Remainder.** Bind the original plan, newest qualified evidence and compatible progress. Return disjoint dated work and separately unexamined scope. Revalidate any claimed success against changed evidence. The result confers no write authority. Apply #R02.

**2.4.** `#P04` **Local status.** Accept the job workspace alone. Inspect the protected local record and its actual correspondence to any claimed output. Return a bounded status, discrepancy or no job. No selection, pin check or update. Apply #R01.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #R02 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires scoped right | protected access and each authorized operation |
| #R01, #R02 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires private workspace | status, plan and continued work |
| #P01, #R02 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires exclusive generation update | saving a plan or measured work |
| #P01 | [A80#P01](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#2-interfaces-and-authority) | requires owner and selector binding | new or revalidated selection |
| #P01 | [A80#P02](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#2-interfaces-and-authority) | requires complete traversal | all-repository request |
| #P01 | [A30#P02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires plan clock | plan creation or date validation |
| #P01 | [A110#P03](05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires method binding | measurement plan |
| #P01, #R02 | [A100#P01](04-ARC-GHO-A01-000100-Git-object-access-and-historical-populations.md#2-interfaces-and-authority), [A100#P02](04-ARC-GHO-A01-000100-Git-object-access-and-historical-populations.md#2-interfaces-and-authority) | requires pinned scope | planning and measurement where graph access is authorized |
| #R02 | [A30#P03](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority), [A60#P02](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires capacity decision | package admission and execution |
| #R02 | [A110#P01](05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires stock result | authorized tree work |
| #R02 | [A110#P02](05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires flow result | authorized material changes |
| #R02 | [A140#P01](../03-Evidence-and-verification/01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires admitted interpretation | recovering current coverage |
| #R02 | [A150#P03](../03-Evidence-and-verification/02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires interval resolution | possible compact coverage |
| #R02 | [A170#P01](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#2-interfaces-and-authority) | requires stock judgment | checking open tree dates |
| #R02 | [A170#P02](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#2-interfaces-and-authority) | requires coherent day | checking or displacing census and flow |
| #P04 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority), [A70#P02](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | prohibits source access and mutation | status only |
| #R01 | [A30#R03](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#1-arc-gho-a01-000030-attempt-clocks-and-time-limits) | requires remaining limits | binding the timed job |
| #R01 | [A60#R02](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#1-arc-gho-a01-000060-dispatch-and-shared-resource-accounting) | requires surviving debits and restrictions | resumption |
| #R01 | [A170#R01](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#1-arc-gho-a01-000170-git-evidence-renewal-and-replacement) | requires method compatibility | reusing measurements |
| #R01 | [A170#R02](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#1-arc-gho-a01-000170-git-evidence-renewal-and-replacement) | requires membership compatibility | reusing event work |
| #R01 | [A320#R01](../06-System-composition/01-ARC-GHO-A01-000320-Invocation-routing-and-composition-of-effects.md#1-arc-gho-a01-000320-invocation-routing-and-composition-of-effects) | requires authorized mode | history entry |
| #R02 | [A40#R02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#1-arc-gho-a01-000040-workspace-isolation-and-disposal) | requires protected generation lifetime | progress reuse |

## 4. Invariants and challenges

**4.1.** `#I01` A resumed plan keeps its original job, selectors, bounds, options and actual pins. Missing proof can leave open work. It cannot authorize a different request.

**4.2.** `#V01` Test #R01 with a public-only name reassigned to another ID. Stop continuation even if the displayed roster count matches. Under #R02 split five days into three and two. After the first three settle, lose the worker. On a matching base only the last two remain due. A lost acknowledgment instead requires settling the uncertainty first.

**Boundary choice.** A mutable plan following current heads would improve recency at the cost of indeterminate credit. Combine successive plans only when the entire affected domain, contributions and intent can be proved equivalent.

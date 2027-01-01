# Dispatch and shared resource accounting

Charging a request after it returns leaves the last slot available to two workers. Reserve before dispatch, and keep the obligation to account for a send even if its answer is lost.

Candidate allocation · GHO / A01 · A60 · same Git edition for all references. Scope covers normal and historical source use including verification reads, native work and competing workers within a shared resource. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000060 Dispatch and shared resource accounting

**1.1.** `#R01` **FIXED.** Decides and enforces [H-DISPATCH](../../03-How/01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance), [H-REPLY](../../03-How/01-Run-control/04-Request-accounting-and-retry.md#2-response-classification). One dispatcher owns each invocation's REST and GraphQL allowance. It serializes final eligibility and reservation across callers. It alone sends those requests. Hold a possible charge on interruption. Charge a new send even if a transport offers automatic continuation. Return the bounded classified reply or the exact reason for no data. Never forward a partial GraphQL answer as evidence.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-NEXT-READ](../../03-How/01-Run-control/04-Request-accounting-and-retry.md#3-earliest-repeat), [H-RESOURCE-RESUME](../../03-How/01-Run-control/04-Request-accounting-and-retry.md#4-lost-or-concurrent-state). The dispatcher also owns per-read retry state and the strongest still-applicable restriction for each shared resource. Record the attempt balance, reservations, sent and uncertain charges, wait bounds and deferrals under protection. Reconstruct the surviving restrictions across invocations. Serialize the users or suspend affected requests if a common balance cannot be established.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-MATERIAL-CHARGE](../../03-How/01-Run-control/05-Execution-bounds-and-replay-order.md#2-capacity-before-use). The material allocator owns scope-specific byte and object debits, outstanding simultaneous capacity, worker count and release evidence. It reserves across roots and volumes. The executing worker must enforce the grant through the actual operation including child processes. Retain an uncertain charge and occupied capacity until the respective uncertainty clears.

**1.4.** `#R04` **BOUNDED_OPEN.** Decides and enforces [H-MATERIAL-ORDER](../../03-How/01-Run-control/05-Execution-bounds-and-replay-order.md#3-which-work-goes-first), [H-ORDER-SELECTION](../../03-How/01-Run-control/05-Execution-bounds-and-replay-order.md#3-which-work-goes-first). The normal scheduler selects priority, reserves nonempty date attempts and protects replay time. Only rotation within a ready tie class is open. It fixes zero unless all members fit and equivalent coverage, time evidence and effects under the competing orders are established. Recheck after each contested admission. No lane receives an independent copy of the remaining budget.

## 2. Interfaces and authority

**2.1.** `#P01` **Source read.** Accept the logical question, exact endpoint, page, subject, grant context and applicable time and resource scope. Return the identified reply and receipt or a refusal, delay, failure or unknown charge. Apply retries internally. A distinct authorized page or closing check uses its own slot. Hold all affected users on an unresolved restriction. Apply #R01, #R02.

**2.2.** `#P02` **Material reservation.** Accept invocation, package or ID, family, exact object and intended access, earlier usage and concurrent claims. Supply a bounded reservation or refusal. On close accept measured use, evidence of non-start, termination and release separately. A verified reuse may save a read without erasing any path contribution. Apply #R03.

**2.3.** `#P03` **Ready work.** Take eligible units, evidence of urgency, elapsed and remaining budgets, requested rotation and its equivalence proof. Return the ordered allowed work, date reservations and deferrals. Recheck actual capacity before work. A reserved but failed date stays attempted. Apply #R04.

**2.4.** `#P04` **Accounting evidence.** Return the authorized snapshot of consumption, outstanding limits, suspensions, eligible resumption conditions and missing proof. It grants no capacity. Apply #R01, #R02, #R03, #R04.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A20#P01](02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires current permission | each actual send |
| #R01 | [A30#P03](03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires limiting end | dispatch and full receipt |
| #R01 | [A30#P02](03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires qualified receipt | dated response |
| #P01 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | requires source exchange | authorized REST or GraphQL dispatch |
| #R01 | [A70#P02](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits object transfer | source API dispatch |
| #R02 | [A30#P03](03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires remaining time | before and after waiting |
| #R02 | [A40#P01](04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected access | resuming shared accounting |
| #P04 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits dispatch | checking consumption |
| #P01, #P02, #P03 | [A40#P02](04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected update | when accounting must survive interruption |
| #R03 | [A30#P03](03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires time limit | all material work |
| #R03 | [A40#P01](04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires checked workspace | all material work |
| #R03 | [A50#P03](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires enforceable capacity | reservation and release |
| #R04 | [A30#P03](03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires remaining time | priority and replay |

## 4. Invariants and challenges

**4.1.** `#I01` At most one user can spend a unit of remaining capacity. A scheduling choice cannot extend an acquisition window, move a limit or erase a failed attempt.

**4.2.** `#V01` Exercise #R01 and #R02 with two workers, one remaining slot and a lost reply. No second send. Under #R03 two 700 MiB reservations cannot fit one free GiB. Exercise #R04 with two ready IDs and capacity for one. Require increasing ID and reject a nonzero rotation. For two independent, fully reserved preparations compare the complete output and clocks under both orders.

**Boundary choice.** Independent balances reduce coordination if resource use is physically disjoint. They multiply the last slot in a shared pool. Permit partitioned accounting only with proved disjoint capacity, common restrictions and conservation on failure.

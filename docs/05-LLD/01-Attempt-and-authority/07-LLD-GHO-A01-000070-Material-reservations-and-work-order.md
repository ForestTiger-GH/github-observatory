# Material reservations and work order

A content read spends a cumulative allowance. Workspace growth occupies simultaneous capacity. A failed date can spend a third, independent opportunity.

Candidate design · GHO / A01 · L70 · [L70 dependencies](09-Dependencies-for-L50-to-L70.md#3-l70) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000070 Material reservations and work order

**1.1.** `#R01` **FIXED.** The allocator keys consumption by invocation and ID for normal stock and flow together, by ID and separate family for local history, and by bounded package for hosted history. Use the profile's exact object, logical byte and worker ceilings. Under one exclusion reserve a worker and simultaneous growth across the relevant physical volumes, including outstanding reservations and child work. Check aggregate workspace cap and each free-space floor after additional growth. Subtract only unmaterialized reservations from observed free space. Block unbounded growth or an unenforceable operation limit.

Before each fresh read know its length, check the per-object ceiling and reserve that full amount plus one read within the correct scope. Charge once on starting, even on failure. Hold an uncertain start against availability. Verified reuse costs no fresh read. Reclaim simultaneous capacity only on proved release, without reversing cumulative consumption. Restore conservative balances across restart and stop affected growth on adverse changes.

`#V01` **Check.** With 1,024 MiB of headroom after reserves, two 700 MiB reservations cannot coexist. Releasing one admits the other. Two paths sharing 80 MiB contribute 160 MiB in a complete stock. Verified reuse charges 80 MiB and one read. A reread charges 160 and two. A zero-byte read still spends one object.

**1.2.** `#R02` **BOUNDED_OPEN.** The scheduler takes due units after population release. Apply the fixed urgency classes and reserve expiring reads and closing checks ahead of optional work. Separate independent resource suspensions. Within a ready class order by numeric ID, increasing date and ordinary before merge. Only the scheduler can rotate the ordered distinct ID sequence by an integer from zero through its length minus one. Record the offset once at class entry. Use zero unless all fit and every permitted order has proved equal evidence, clocks, coverage and effects including failures. Do nothing on an empty set.

Recheck capacity after each admission. For each ID reserve a new nonempty date at first start in either channel up to the configured count, normally 30. A failed date stays spent. If earlier flow is due at the start of optional work, freeze its latest stop at the start plus 17/20 of the remaining heavy time. Preserve earlier spare time for replay. An unmet stock needs its own dated proposal.

`#V02` **Check.** With IDs 9 and 11 competing for one slot, 9 goes first even if 11 wakes first. With two fully reserved offline units, compare both sequences including interruption before permitting rotation. With 1,000 seconds and older flow due stop optional work by 850. At one date a failed ordinary attempt permits merge on that same date only.

## 2. Exchanges and failure

**2.1.** `#P01` **Reservation.** Supply the exact scope, length, read or reuse evidence, resources and known outstanding work. Return a bounded allocation or the limiting refusal. Termination and release require separate witnesses.

**2.2.** `#P02` **Ready set.** Accept urgency, ties, attempt history and remaining caps. Return ordered eligible units and deferrals. Record a date at actual first start, never merely for appearing in the queue.

**2.3.** `#P03` **Accounting.** Return an authorized consistent snapshot of consumption, occupied resources, restrictions and uncertainty. Reading the snapshot cannot dispatch or increase any allowance.

## 3. Invariant and alternative

**3.1.** `#I01` The allocator commits all affected reservations together before use. The scheduler cannot override a cap, mint another date after a failure or spend replay time through retry.

**3.2.** Independent per-worker quotas simplify local decisions but can strand capacity and change which ID survives. Accept them only with equivalent admission order, shared bounds and release evidence. Equal time per ID would also need to preserve expiring work and replay opportunities.

# Charging a source request and deciding when to retry

The last allowed request can consume a slot, return no usable data and prevent another operation from using the same resource. Record these three effects separately. Keeping a retry counter on the immediate request alone loses the third.

This candidate applies to normal and historical Git source reads in the December 2026 operating model. It governs the local attempt budget and respects independently established provider restrictions. A local allowance promises no service capacity.

1. Account for each dispatch across workers.
2. Classify data, failure and restriction independently.
3. Compute a permitted next time.
4. Resume without losing an active restriction.

## 1. One invocation allowance

**1.1.** `H-DISPATCH` **FIXED.** Realize [W-REQUEST-BUDGET](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) at the point of sending a REST or GraphQL request. Apply [H-ACT-GRANT](02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use) to the resolved target. Start with one shared allowance of 5,000 attempts per normal or historical Git invocation. Accept a smaller positive whole number through local `--max-requests`. Preserve the remainder across all workers, IDs, families, pages, fallbacks and internal restarts. Keep separate usage for native Git, protected object storage and publication. Provider resource consumption can have a different unit.

The dispatcher identifies the logical read by purpose, scope and exact requested result. Include the page or cursor. Check the authorization, identity and remaining retries before every send. Honor pauses and retry times from [H-NEXT-READ](04-Request-accounting-and-retry.md#3-earliest-repeat) even on a different worker. Recover shared restrictions and charges under [H-RESOURCE-RESUME](04-Request-accounting-and-retry.md#4-lost-or-concurrent-state). Retest [H-DEADLINES](05-Execution-bounds-and-replay-order.md#1-time-that-survives-a-restart) at actual dispatch. A reserved slot cannot override a stop. Serialize the final eligibility test and slot assignment across workers. An unsent reservation prevents another worker from using that slot. Release it only on proof of no dispatch. Convert it to one charge at dispatch. On interruption with dispatch unresolved, quarantine the slot against further use and report the uncertainty. Count a sent attempt even if the body never arrives.

No transparent extra calls. Each approved continuation or closing check is another read. Charge every additional send, including a permitted redirect or fallback. Reauthorize the destination and preserve the same retry limit for another attempt to obtain the same logical answer. A new endpoint cannot reset it. Independent pools would simplify scheduling but could let two workers each spend the last slot. Partition capacity only with proved disjoint reservations whose sum stays within the common balance.

**Check.** One account check, one discovery page, six sends each for 28 IDs and four additional sends each for 12 public IDs cost 218. With a limit of 217, at least one must remain unsent. If two workers arrive with one slot left and the winner times out after sending, the loser still has no slot.

## 2. Response classification

**2.1.** `H-REPLY` **FIXED.** Realize [W-REQUEST-OUTCOME](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) for each charged read. Enforce [W-REQUEST-BUDGET](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) while receiving. Bound the wait for a read by the lesser of 60 seconds and remaining authorized time. Use [H-DEADLINES](05-Execution-bounds-and-replay-order.md#1-time-that-survives-a-restart) for the governing deadline across the complete operation even for a slow stream returning many chunks. Bound each response at 16 MiB (16,777,216 bytes). Limit both incoming body and expanded input before parsing. Stop on overflow. A length field cannot replace counting. Preserve any trustworthy restriction even after a timeout, invalid body or unusable result. Validate the actual receipt with [H-RECEIPT-ORDER](03-Attempt-time-and-receipt-order.md#3-admit-a-clock) before using a dated answer.

| Condition | Disposition of this read |
| --- | --- |
| Authorized complete success | Check representation and family rules. A GraphQL response with any errors cannot supply partial data. No closure on missing continuation. |
| 429, 403 with usable rate indication or explicit GraphQL rate error | No data credit. Consider a throttled retry. |
| Transport failure or HTTP 500, 502, 503 or 504 without a stricter restriction | No data credit. Consider an ordinary retry. |
| Other 401 or 403 | Hold for restored access. No automatic replay. |
| 404, malformed or oversized result, other unqualified reply | No measurement or deletion inference. Report the affected scope. No automatic retry on that ground. |

Combine indications conservatively. An independent denial blocks a repeat even alongside a transient error. A rate error can constrain an otherwise ordinary retry. Never interpret an uncertain write as an unsuccessful source read. Rejecting a response can sacrifice useful partial data. Admit separable contributions only at a boundary whose source and result contract both define that separation.

**Check.** HTTP 200 returning one repository and a GraphQL error cannot settle the denominator. A separate valid response can survive an independent endpoint failure. A successful response reporting zero remaining capacity can supply its data while blocking the next page.

## 3. Earliest repeat

**3.1.** `H-NEXT-READ` **FIXED.** Realize [W-RETRY-BOUND](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) after [H-REPLY](04-Request-accounting-and-retry.md#2-response-classification) and before [H-DISPATCH](04-Request-accounting-and-retry.md#1-one-invocation-allowance). Compute the earliest allowed instant for the logical read and for each affected resource. Preserve restrictions even if the request has no remaining retry. Distinguish core and GraphQL limits only when the evidence separates them. Apply a shared or uncertain restriction to all possibly affected users of that resource.

1. At receipt time t convert each valid delay or UTC retry date to an absolute lower bound no earlier than t. For exhausted capacity with a usable UTC reset r add a bound at max(t, r) plus one second. Missing required reset or an uninterpretable applicable restriction suspends use pending clarification. Do not ignore a longer restriction in favor of a shorter valid hint.
2. With no explicit bound for this retry use the retry ordinal 1, 2 or 3. Ordinary waits are 1, 2 and 4 seconds. Throttled waits are 60, 120 and 240 seconds. Enforce a throttle on the affected resource. An ordinary local delay applies to that logical read alone. An exhausted retry allowance cannot cancel a resource throttle. For a terminal throttling indication with no stated release time and no remaining fallback ordinal, suspend affected use until the restriction can be resolved. Combine the proposed time with every still-effective bound by taking the latest instant.
3. At the retry decision, defer if the needed wait exceeds 60 seconds, the allowed instant reaches or exceeds the effective deadline, or three retries are spent. Otherwise wait to that instant, then retest with actual time, current restrictions, grant, attempt balance and remaining deadline. Waking early gives no permission. Waking late may cancel eligibility. A recorded deferral cannot restart the retry sequence in the same invocation.

Using the last received hint would waste less time when a provider relaxes a limit. Shorten an existing restriction only with applicable evidence of supersession. Independent work can continue within its own limits.

**Check.** At t a two-second hint and exhausted capacity resetting 45 seconds later require 46 seconds. With 46 seconds left defer. With 47 left, timely wake and all other gates clear, the retry has at most one second. A second throttled retry without explicit timing calls for 120 seconds and must be deferred. The restriction still governs a different affected call.

## 4. Lost or concurrent state

**4.1.** `H-RESOURCE-RESUME` **FIXED.** Guard [W-REQUEST-BUDGET](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) and [W-RETRY-BOUND](../../02-What/05-Collection-outcomes/01-Collection-limits-and-deferral.md#2-source-attempts) on restart or overlapping source use. The operator binds all participating dispatchers to the same effective restriction scope. Maintain the invocation balance, reserved slots, charged attempts, logical retry ordinal and applicable release times under protection. Apply updates in one order before admitting a dependent dispatch. A late reply can extend the restriction. It cannot retroactively cancel an already sent read. Preserve the greatest still-applicable bound for a shared resource across job changes.

Recover from trusted accounting or conservative proved limits. A fresh invocation gets a fresh local ceiling, subject to all surviving external restrictions. An interrupted worker of the same invocation does not. If concurrent use cannot share or otherwise prove the applicable limits, serialize it under a single authorized dispatcher or suspend the affected calls. An in-memory balance suffices only inside an uninterrupted exclusive execution with no surviving external limit lost at exit. Keep uncertainty visible to authorized operators.

**Check.** Start another worker after a final failed GraphQL attempt reported exhaustion. Even with 200 local slots it cannot make a new affected request until the condition clears. A separately proved independent core resource remains usable. If the persisted attempt count is lost during restart, a worker cannot assume either 200 or 5,000 remaining.

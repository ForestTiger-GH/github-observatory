# Source dispatch and retry accounting

Every source send, including a retry or a new page, competes for the same invocation balance. A failed read can spend a slot and delay other workers.

Candidate design · GHO / A01 · L60 · [L60 dependencies](09-Dependencies-for-L50-to-L70.md#2-l60) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000060 Source dispatch and retry accounting

**1.1.** `#R01` **FIXED.** Use one invocation ledger under the dispatcher. Partition the authorized integer limit, normally 5,000, into free, reserved, sent and possible sends of unknown status. Reserve under exclusion after checking the exact logical question, page, actor, retry eligibility and release bounds. Associate a unique attempt ordinal and preserve the reservation before a send can escape. Recheck authority, pauses and deadline at actual send in the same order as competing admissions. Transfer the reservation to sent once, or hold it as possible after loss. Release an unsent slot only on proof. Never add a hidden fallback.

Limit each read wait to the smaller of 60 seconds and remaining time. Enforce the absolute end across chunks. Count incoming and expanded bytes independently, stopping before either exceeds 16,777,216. Classify the complete reply before granting data credit. Reject partial GraphQL errors even on HTTP success. Retain restriction evidence independently. A received, unusable reply is still charged.

`#V01` **Check.** With one slot left release two authorized readers. Interrupt the admitted sender between durable reservation and dispatch evidence. The other cannot send. Establish non-dispatch to release the slot, or confirm one charged send. A small compressed body expanding to 16,777,217 bytes supplies no data.

**1.2.** `#R02` **FIXED.** Key repeat state by the exact logical result, including page, across endpoints. Maintain restrictions by actual shared resource across invocations. On each reply merge all applicable lower bounds by maximum. For exhaustion add one second to the later of receipt and usable reset. Suspend on missing required release evidence. When explicit timing is absent use the prescribed ordinary or throttled delay for the next ordinal. A terminal throttle still governs other users.

Reject an independent denial. Otherwise defer beyond three repeats, for waits over 60 seconds or at or beyond the end. On timely wake recheck under the same ledger. A late reply can tighten the next admission. Persist deferral and surviving restrictions before another worker can rely on them. After loss reconstruct proved safe balances or suspend. A fresh invocation changes the local ceiling alone.

`#V02` **Check.** At receipt, a two-second hint and exhaustion resetting in 45 seconds yield 46. With 46 seconds left defer. With 47 and no other constraint a timely repeat gets at most one second. A second unqualified throttled wait is 120 seconds and bars the affected sibling as well.

**1.3.** `#R03` **FIXED.** The service decides actual access, page contents, continuation and restriction indications for each requested version and selector. The sender correlates only with the initiating request. Check the actual origin, status, available representation, errors, continuation and restrictions independently of earlier pages. A changed answer is new input. The consumer must establish any required common identity or closure.

`#V03` **Check.** A service returns a valid page and zero remaining with usable reset. Keep the eligible page, withhold the next send until eligible and refuse to claim traversal closure on the page alone.

## 2. Exchanges and failure

**2.1.** `#P01` **Logical read.** Accept scope, actor, selector, time and budget evidence. Return the qualified reply and receipt or the specific stop, restriction and possible charge. A new selector needs its own admission.

**2.2.** `#P02` **Service exchange.** Bind one dispatch to one actual source outcome or missing response. Authenticate only in the granted scope. No Git object transfer is included.

## 3. Invariant and alternative

**3.1.** `#I01` The dispatcher preserves the sum of the four disjoint balances at the effective ceiling, retaining each uncertain charge exactly once. No successful measurement can cancel a resource restriction.

**3.2.** Private worker counters reduce contention but duplicate the last unit. Partition only with disjoint proved allocations, common restrictions at dispatch and the same surviving charges after interruption. A last-reply policy is admissible only on proof of supersession.

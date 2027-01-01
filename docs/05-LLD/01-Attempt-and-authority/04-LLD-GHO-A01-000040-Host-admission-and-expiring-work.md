# Host admission and expiring work

A nominal timeout is useful only if work can actually be contained and the remaining time can be proved after a restart.

Candidate design · GHO / A01 · L40 · [L40 dependencies](08-Dependencies-for-L10-to-L40.md#4-l40) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000040 Host admission and expiring work

**1.1.** `#R01` **FIXED.** The host associates work admission, process limits, runtime identity, wall and monotonic witnesses and observed cancellation with the actual attempt. Before starting a bounded operation, require control over descendants and their effective resources. Bind hosted queue events to participating jobs. On cancellation stop new admissions, contain running work and return the actual termination evidence. If that evidence is lost, retain possible outstanding work and its charges.

`#V01` **Check.** Cancel the parent while a child still writes. Check the observed worker set. A parent exit alone cannot release capacity or justify reuse of the destination.

**1.2.** `#R02` **FIXED.** The controller uses exact seconds including fractions. For each active limit retain its original UTC end, elapsed allowance and the last established remaining bound with its sampling time. At each decision use the nonnegative minimum of wall time to end, allowance less elapsed time and previous remainder less subsequent elapsed time. Apply all parents. Round an enforceable duration down to host precision. Rebind on interruption only by deducting a proved upper bound on the missed elapsed time. An unknown bound suspends the dependent act.

At the sole hosted normal source origin with elapsed setup e, cap S at the smaller of 12,600 and the positive part of 13,200 minus e. Shorten for earlier ends with reserves. The heavy margin is the lesser of 900 and S divided by ten. Freeze these ends. Use the specified standalone duration and historical profile for those entries. For a historical package intersect source, working, job, ID and new child caps before applying its strict start threshold. Recheck at actual admission and during execution. At expiry stop or isolate, qualify surviving evidence and leave remote outcomes to inquiry.

`#V02` **Check.** At e = 12,600 the source has 600 seconds, heavy work 540. After another 500, a restart cannot restore more than 40 for heavy work even after a backward wall adjustment. At 30 seconds available for a new historical package refuse admission.

## 2. Exchanges and failure

**2.1.** `#P01` **Clock sample.** Return the attributed readings with precision and any lapse. Missing start evidence cannot be replaced by a checkout time.

**2.2.** `#P02` **Worker control.** Admit only the requested controlled runtime and limits. Return actual completion or interruption with any outstanding workers. Refuse an unenforceable cap.

**2.3.** `#P03` **Hosted events.** Serialize participating writers without cancelling an active job on arrival. Supply observed trigger, step and cancellation facts. An unobserved event stays unresolved.

**2.4.** `#P04` **Remaining time.** Return the effective end and safe duration for the specified operation at the current sample. A long wait requires a new sample. Zero cannot start work.

## 3. Invariant and alternative

**3.1.** `#I01` The host enforces the earliest stop returned by the controller. No parent limit grows when work moves, splits or resumes.

**3.2.** A new per-worker timer maximizes the chance of finishing a package. It spends the parent's protected reserve after a restart. Permit a fresh duration only for a newly entitled interval still constrained by all applicable parents.

# Attempt origin and observation clocks

An attempt has one start. Each observation, event and later check has its own time and meaning.

Candidate design · GHO / A01 · L30 · [L30 dependencies](08-Dependencies-for-L10-to-L40.md#3-l30) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000030 Attempt origin and observation clocks

**1.1.** `#R01` **FIXED.** On first entry the attempt clock binds the authenticated job and attempt, trigger revision and actual pre-checkout start, or the attributable standalone startup. Resolve all supplied authoritative instants as zoned civil times, normalize to UTC without rounding and reject ambiguity or disagreement. Associate a worker restart with the same immutable origin. A different job attempt opens a new binding even on the same run.

For normal execution compute D by taking the preceding UTC calendar date. Send the pair of attempt and D to each worker. Reject a mismatched return. A daily interval includes midnight at its start and excludes the next midnight. An observed stock can include later events. A historical plan has separately fixed bounds.

`#V01` **Check.** A delayed Monday opportunity starts Tuesday at 23:59 UTC and completes checkout Wednesday. The worker and its restart must select Monday. A new Wednesday attempt selects Tuesday. Neither the queue nor setup can relabel a stored day.

**1.2.** `#R02` **FIXED.** On a time-bearing input the qualifier identifies the event, family, subject, basis, attempt and response. Check start ≤ request start ≤ completion at available precision where those events apply. Bind the end of the actual data response or final page for discovery. Floor a valid receipt to its UTC second for storage and retest any claim requiring retained precision. Equal stored seconds remain tied. Reject an ordering that a mere bound cannot establish.

For direct Git membership the relevant response is the successful source reply or complete advertisement that fixes the mutable default to this exact commit for this acquisition, or positively establishes scoped emptiness. Use its actual receipt end for the new census or the normal check of an existing census. Require the complete identity and population proof before using that instant. An unproved selection supplies no clock. When a single response both selects the head and supplies objects, use the end of that response.

Retain completion of later pinned transfers and local verification separately. They can establish that the earlier selection qualifies, but cannot move its source instant. A restart on the retained pin keeps the original witness. A later direct renewal requires a new authorized selection with its own complete proof. Date an actual historical reconstruction by completion of its supported measurement in that scope. Reopening its result alone cannot renew it.

Route committer time to event day, receipt time to age eligibility and later verification to its own span. Retain the proper basis for observed, reconstructed or permitted proxy times. A delayed closing identity check can disqualify an answer but cannot redate it. Never assign a group bound as an individual instant.

`#V02` **Check.** A response starts at second 02.800 and ends at 02.100. Reject it before storage. Reverse these instants and supply push 02.500. Keep independently valid counters but withhold the push against retained second 02. No invented subsecond tie break. A head response completed at 10:00 UTC and pinned parent objects received at 10:05 do not meet a 10:03 membership threshold. A single selecting response ending at 10:05 can meet it on complete proof.

## 2. Exchanges and failure

**2.1.** `#P01` **Origin.** Take actual attempt evidence or a recovered binding. Return a unique start and applicable D, or refuse. An offline request for an edition acquires no live origin by inference.

**2.2.** `#P02` **Time evidence.** Take one tagged event and its order witnesses. Return a qualified instant, bound with precision or failure. Reject substituting a later successful check for a lost acquisition.

## 3. Invariant and alternative

**3.1.** `#I01` The attempt clock fixes the target once. The qualifier admits each dated claim separately, including when a receipt crosses a day while D stays fixed.

**3.2.** Binding all evidence to one snapshot time saves comparisons but admits a stale earlier bucket after midnight. Combine timestamps only on proof of the same event, precision and scope. Even then distinguish what each field measures.

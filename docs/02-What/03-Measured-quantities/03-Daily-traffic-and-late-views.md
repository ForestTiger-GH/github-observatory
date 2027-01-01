# Daily views, clones and the late views exception

A gap in a daily series can become an observed zero, a positive pair or a permanent gap. What can change depends on the family, the earlier evidence and the date of the new response. Repeating an attempt does not reopen a confirmed zero.

The candidate inherits the December 2026 first-admission and late views rules. Additional input and conflict decisions are FIXED for the candidate. Use [the daily field meanings](01-Measurement-keys-and-reductions.md#5-audience) with the following conditions.

1. Establish the eligible family and returned pair.
2. Distinguish an omission from another failure.
3. Test every condition for an earlier date.
4. Predict the visible result of a repeat at midnight.

## 1. One daily observation

**1.1.** `W-DAILY-UNIT` **Inherited.** Views and clones are independent families. Keep the provider's total and corresponding unique count together at one repository ID and exact UTC day. Both are nonnegative integers and the unique count cannot exceed the total. Count returned views or full clones within their respective definitions. A clone count cannot establish installations or fetch activity. Do not equate reported unique counts with identified people.

**Check.** Two days with 3 unique viewers each can involve the same three or two disjoint sets. With a stable definition the measured union could be any integer from 3 to 6. A third missing day leaves no upper bound from those two counts for the whole three-day population. No reader may call the sum of unique counts a measured union.

**1.2.** `W-DAILY-REQUEST` **Proposed.** Require the [normal work set](../02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) for target D, a grant for this family and no complete target observation of that family. If the known UTC creation date is after D, skip the daily source for that ID. Leave a missing control absent on that ground alone. A missing creation date alone establishes no exclusion. A skipped request leaves [the reader's population test](../06-Reader-results/03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage) intact. Require verified ID and qualified name before the request and after receipt. A failed shared check disqualifies all new observations relying on it. A failure confined to one endpoint leaves an independently checked sibling eligible.

**Check.** Complete target views and unresolved clones permit a clone request only. An older missing view count creates no separate normal request. A repository created on 2 January may be present for 1 January without a daily control. Asking for every family on every repeat could find more older buckets but increases cost and exposure and changes when earlier dates can be revised. Revisit only with authority for a distinct recovery operation.

**1.3.** `W-BUCKET-MATCH` **Proposed.** Require the requested family's daily array and a valid [receipt](../02-Repository-population/03-Reporting-days-and-evidence-time.md#3-acquisition-event-and-verification). Every candidate entry must be identifiable by an unambiguous zoned timestamp. Convert to UTC before selecting a day. That date must occur exactly once for a measurement, at its starting midnight. Reject a misaligned instant, duplicate match, absent quantity, Boolean, fractional or string count, negative count or unique count above total. The window total cannot supply either quantity.

**Check.** A timestamp of 01:00 at UTC+01 can represent the required midnight. A second entry for the same UTC date invalidates that day. A bad count on a different identifiable date does not invalidate this one. An unparseable timestamp may hide another match and invalidates selection from the array. Rejecting all days for every count defect would lose separable evidence. Isolate a defect only when its date is certain.

## 2. First admission and missing evidence

**2.1.** `W-FIRST-PAIR` **Inherited.** Admit the first valid pair for the selected date and family. Retain the complete pair, status and common acquisition clock on every normal repeat. An unresolved family may be completed while the same day is still the target. An accepted complete pair of zeros is final even when compact storage omits both amounts. Either quantity alone, or mismatched clocks, fails admission.

**Check.** A retained 0 and 0 survives a later 4 and 3, even at equal timestamps. A retained 4 and 0 stays distinct from 0 and 0. A missing unique row beside an explicit total cannot be repaired by assigning zero. The first valid observation can remain provisional at the provider. The series promises stability of that observation.

**2.2.** `W-BUCKET-OMISSION` **Inherited.** A valid response with no target bucket establishes `not_observed` with reason `bucket_omitted` for the newly evidenced omission. No measured amount follows. An absent control, a denied request, an invalid pair and an unverified identity establish no such omission. Keep a failure separate from a returned empty array.

**Check.** An empty daily array with a valid family and identity leaves a gap for D. A zero window total does not change it into a zero pair. A request failure with no earlier evidence cannot qualify D for later recovery.

**2.3.** `W-TARGET-REPEAT` **Proposed.** With no prior complete pair, a new eligible target pair settles the family. For unresolved target views a new verified omission may replace an unresolved control to bind this receipt to eligible earlier views. Require a later receipt than a retained direct omission, or identical evidence on an exact replay. Hold a stale or conflicting omission and any new older fills depending on it. For clones keep a prior unresolved control on another omission and report the latest attempt separately. Failures for either family preserve earlier controls, including qualifying omissions. With no prior control record the applicable limitation where a family was attempted.

**Check.** A retained verified omission followed by denial remains an omission with the earlier clock. A later fresh views omission can establish a new common clock. Updating every unresolved control to the last error would simplify diagnosis while destroying eligibility. That would be acceptable only with a separate durable record preserving the original grounds.

## 3. Correcting a past date

**3.1.** `W-LATE-VIEWS` **Inherited.** The only normal exception for older daily Traffic is a previously omitted views bucket. For an older date d and the UTC calendar date a of the new acquisition require all of the following.

- The earlier `coverage.traffic_views` for this ID and d is exactly `not_observed` with `bucket_omitted`. No earlier pair is established.
- The date is closed, d precedes D, D precedes a and d falls in the fourteen closed UTC dates immediately before a.
- A verified views response for D supplies the exact pair for d. The resulting control for D and the pair and control for d share that new acquisition clock. The D outcome can be a new pair or an explicit omission.
- Keep d as the measurement date. Preserve every other historical family. A historical clone omission cannot be filled this way. Recovering a preserved original observation has its own separate authority and provenance.

**Check.** A 1 January omission is eligible by age through 15 January UTC. It expires as 16 January starts, even within one attempt. A later clone response explicitly returning 99 clones on 1 January cannot replace an older 7 or fill an older clone gap.

**3.2.** `W-LATE-PROOF` **Proposed.** Require a direct `source_observation` omission with a strictly earlier clock than the new receipt. Preserve the earlier calendar label, including across a rename. Limit d to D minus 13 days through D minus one day and exclude dates before a known UTC creation date. Evaluate each candidate date independently within the same verified response once D has qualified. Require correspondence of the ID, family, exact date, both amounts and receipt to that response before admitting a change. Neither identical times nor an unchanged aggregate proves this correspondence.

**Check.** If the reply contains 4 and 3 for day 1 only, writing them on eligible day 2 is wrong even with the same sum and clock. Dropping both rows to encode a zero on day 1 is also wrong. An archived proxy or an equal prior clock cannot establish a strictly later observation. Accepting them would widen recovery while losing the ordering proof. Reconsider with independent evidence ordering these exact acquisitions.

## 4. A recovery test across two dates

**4.1.** `W-VIEWS-REPLAY` **Proposed.** An exact replay requires the same scoped response, including the returned dates and amounts. Equal clock readings alone do not prove replay. A repeated decision on identical admitted evidence and the same response must preserve the same logical readings and supporting clocks. Successful earlier fills may coexist with a missing target value. A pending or uncertain publication cannot be represented as a confirmed correction.

**Check.** Use ID 11, eligible since 1 January, direct omissions on 1 and 2 January acquired on 3 January and a target of 14 January. Both older dates have 7 clones and 2 unique clones. Assume all remaining checks pass. Each row starts from that state except for the stated change.

| Verified new views input | Unique viewers on 1 January | Unique viewers on 2 January | Target |
| --- | --- | --- | --- |
| 4 and 3 for day 1 only, receipt 15 January at 23:59:59 UTC | 3 | Gap | Omission |
| Same reply one second later | Gap | Gap | Omission |
| 4 and 3 for day 2 only, receipt 16 January at midnight UTC | Gap | 3 | Omission |
| First reply with a confirmed day 1 zero already retained | 0 | Gap | Omission |
| First reply except that closing identity differs | Gap | Gap | No new admitted result |

The older clones remain 7 and 2 throughout. The corresponding daily viewer point can show the new three only in a release using the corrected evidence. Refreshing all returned days instead would track provider revisions but remove the first-observation guarantee. A distinct revision series would require authority, preserved previous editions and an explicit correction policy.

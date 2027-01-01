# Selecting daily Traffic and a late views bucket

A reply for 14 January can repair 1 January while leaving 14 January missing. The evidence has to identify the right repository, family, returned day, two quantities and receipt. A correct total for the whole window cannot identify the day to change.

These candidate mechanisms use the December 2026 first-pair rule. Acquisition proposes dated observations. A checked change still requires reconciliation, verification and confirmation of its publication.

1. Select the due daily requests.
2. Qualify an exact UTC bucket or an omission.
3. Derive a bounded set of earlier candidates.
4. Distinguish replay, another acquisition and a lost acknowledgment.

## 1. Decide whether to send

**1.1.** `H-DAILY-DUE` **FIXED.** Realize [W-DAILY-REQUEST](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#1-one-daily-observation) and guard [W-TRAFFIC-DOMAIN](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage) for D from [H-NORMAL-DAY](../01-Run-control/03-Attempt-time-and-receipt-order.md#2-freeze-the-day). For each eligible ID from [H-SCAN-HANDOFF](02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan) examine the admitted daily controls separately for views and clones. Suppress the family if its target pair is complete, including a confirmed compact zero. Do not select any family on the strength of an earlier gap. If a valid known UTC creation date is later than D, skip both daily requests. Leave an absent control absent. This skip alone cannot remove the ID from an offline denominator. Missing creation evidence alone does not exclude it.

For each remaining family require its own read permission. Apply [H-IDENTITY-INTERVAL](01-Observer-and-repository-resolution.md#4-check-a-name-addressed-observation) to the selected ID and name before and after the eligible requests. Use the repository Traffic endpoint for that family with daily resolution. Apply [H-DISPATCH](../01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance) and [H-REPLY](../01-Run-control/04-Request-accounting-and-retry.md#2-response-classification) independently. A common opening and closing pair can cover both calls under one unchanged authorization. Preserve each reply's own end. Without a closing proof admit neither dependent observation, including any apparent omission. A failure confined to the clone endpoint cannot veto a separately supported views result.

**Check.** Complete target views and unresolved clones permit at most a clones request. Even if that response includes data from an earlier date, it cannot recover earlier clones. Always requesting both would sometimes discover more old views but would change the allowed correction opportunity. Reserve that behavior for a separately authorized revision policy.

## 2. Select by date inside one response

**2.1.** `H-BUCKET-INDEX` **FIXED.** Realize [W-DAILY-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#5-audience), [W-DAILY-UNIT](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#1-one-daily-observation) and [W-BUCKET-MATCH](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#1-one-daily-observation) for a response acquired under [H-DAILY-DUE](04-Daily-traffic-and-late-bucket-selection.md#1-decide-whether-to-send). Apply [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock). Keep the requested family's array separate from the window totals. Reject a missing or ambiguous array. Build a transient index mapping each UTC date to **all** its returned entries, before checking their quantities.

1. Require an identifiable zoned timestamp on every entry. Convert the actual instant to UTC, retaining fractional precision. Preserve any nonzero remainder before converting to a coarser clock type. For example, 00:00:00.0000001 UTC is after midnight even if the local timestamp type would discard its final digit. Withhold an ambiguous match if exact testing is unavailable. A missing or ambiguous timestamp could conceal a duplicate of any date and defeats selection from that array.
2. For any requested date first count its entries. Zero is absence in the verified response. Multiple entries defeat that day even if identical. A single entry must be at that day's exact UTC midnight. An off-midnight entry is a defect on its UTC date.
3. Require both `count` and `uniques` as nonnegative integers with uniques at most count. Reject null, missing, Boolean, fractional, negative and string operands. A bad count on another identifiable date remains local to that date. Keep the original day, family, ID and one source receipt for the pair and its complete control.

| Family | Status only | Total | Corresponding unique count |
| --- | --- | --- | --- |
| Views | coverage.traffic_views | views | unique_views |
| Full clones | coverage.traffic_clones | clones | unique_clones |

The unique count stays within one returned ID-day. Two threes can represent the same three or two disjoint sets. A clone is neither an installation nor evidence of fetch activity.

**Check.** An instant of 01:00 at UTC+01 identifies midnight UTC. A second entry at 00:01 UTC for that date defeats it. A negative count for another identified date does not. Rejecting the whole array for every bad count would be simpler but would lose separable days. Use that stronger rejection when date or envelope integrity fails.

**2.2.** `H-TARGET-RESULT` **FIXED.** Realize [W-BUCKET-OMISSION](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#2-first-admission-and-missing-evidence) under [W-EVIDENCE-STATUS](../../02-What/04-Evidence-preservation/02-Coverage-and-partial-amounts.md#1-amount-and-scope) and [W-LIMITATION-VOCABULARY](../../02-What/04-Evidence-preservation/01-Public-records-and-identity.md#2-calendar-evidence) for the result on D from [H-BUCKET-INDEX](04-Daily-traffic-and-late-bucket-selection.md#2-select-by-date-inside-one-response). Hand off a valid pair, or an explicit `not_observed` with `bucket_omitted` and the direct receipt for a verified absence. The latter is eligible evidence of a gap. It supplies no measured amount. Neither the window total nor a response from the other family settles D.

Distinguish a refused or unusable attempted observation from deferred work and an unrequested family. For an attempted failure propose an unavailable outcome with a supported cause such as `source_permission`, `source_rate_limited`, `source_invalid` or `source_unavailable` where admitted. A pre-dispatch time stop can leave work unobserved with `run_budget`. Do not invent a source clock for a missing response. Protect prior controls during reconciliation. Treat a still-owed target gap as a quality issue even if every transport succeeded.

**Check.** A verified empty daily array is an omission. A missing array, an invalid pair for D, a denial and a worker loss before the request are not. Treating every missing value as an omission would enlarge the repair set beyond the evidence. Change only with equivalent evidence that the source returned no bucket for that date.

## 3. Qualify earlier views

**3.1.** `H-LATE-BUCKETS` **FIXED.** Realize [W-LATE-VIEWS](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#3-correcting-a-past-date) and [W-LATE-PROOF](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#3-correcting-a-past-date) subject to [W-TARGET-REPEAT](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#2-first-admission-and-missing-evidence). Start only from a new verified views result for D under [H-TARGET-RESULT](04-Daily-traffic-and-late-bucket-selection.md#2-select-by-date-inside-one-response). A usable target pair or an explicit target omission can anchor earlier evidence. First test whether the anchor can actually be admitted on D. If a competing first pair, stale omission or conflicting tie prevents that, withhold every dependent new fill.

Let a be the UTC receipt date. Require D before a. Form the inclusive intersection of [D minus 13 days, D minus one day] and [a minus 14 days, a minus one day]. Raise its lower bound to the UTC creation date if known. An empty intersection has no older candidates. Test each date d independently.

1. Require the same stable ID and an existing direct `source_observation` views control with `not_observed` and `bucket_omitted`, no prior pair and a stored clock strictly earlier than the new receipt. An absent control, an archived start proxy and a confirmed zero fail.
2. Use [H-BUCKET-INDEX](04-Daily-traffic-and-late-bucket-selection.md#2-select-by-date-inside-one-response) on exactly d in that same reply. Require a single valid pair. Skip an absent pair. Isolate a defect confined to that older date, record the limitation and continue evaluating the other dates.
3. Propose only the two views amounts and their complete control for d. Use the new common receipt with the admitted D control. Keep the earlier calendar label through any rename. Protect every other date and family outside the explicit proposal, including clones. Preserve the correspondence needed to compare decoded output under [W-SOURCE-CORRESPONDENCE](../../02-What/05-Collection-outcomes/04-Collection-quality-and-candidate-admission.md#3-source-and-effect-correspondence) before transient material goes away.

This bounded intersection excludes a correction that became too old during the attempt. Checking age at startup would simplify planning but shift the acquisition boundary. Reconsider only with a different supported receipt policy.

**Check.** ID 11 has direct omissions on 1 and 2 January acquired on 3 January and clones 7 and 2 on both days. D is 14 January. A verified receipt at 23:59:59 UTC on 15 January with 4 views and 3 unique viewers for 1 January only produces that candidate for day 1 and a target omission. Day 2 remains missing. At midnight on the 16th the same day 1 result is too old. A reply then containing day 2 instead can still settle day 2. A prior 0 and 0 on day 1 remains final in every case.

## 4. Replay and uncertain effects

**4.1.** `H-RESPONSE-REPLAY` **FIXED.** Realize [W-VIEWS-REPLAY](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#4-a-recovery-test-across-two-dates) and guard [W-RECONCILED-CORRECTION](../../02-What/05-Collection-outcomes/05-Remote-publication-and-lost-replies.md#4-lost-replies) when reusing [H-LATE-BUCKETS](04-Daily-traffic-and-late-bucket-selection.md#3-qualify-earlier-views). During the permitted transient comparison bind the subject, scope, complete relevant response including returned dates and both counts, acquisition, eligibility checks and original evidence. An exact replay on identical admitted input must yield identical readings and clocks. A second acquisition with the same stored second is no proof of replay. If proof is unavailable, withhold a tied replacement and any new fill relying on it. Keep only the authorized comparison result tied to the exact candidate. Do not retain raw replies for convenience.

On an uncertain publication distinguish the original transition from current effective evidence. Recover the qualifying omission, exact admitted target result, candidate effect and preserved siblings at the attempted revision. Check the current day separately. A later successful acquisition may have settled D. Its newer control neither disproves nor authenticates the earlier fill. When evidence cannot settle the attempted transition, keep attribution open even if the current reading can be established. A new qualifying response has a new scope and clock.

**Check.** A second response at the same second changes the only returned older day from 1 to 2 while again omitting D. Reject the supposed replay even though totals agree. Also reject a decoded 0 and 0 on day 1 in place of the proposed 4 and 3. Comparing only the present curve would miss both errors. It suffices only for a question about the current drawing alone.

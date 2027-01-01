# Verifying earlier membership and applying a time threshold

A later file calculation can finish an old measurement without checking the graph again. This candidate keeps the time of the membership proof separate from the time of file acquisition, for both storage and reading.

1. Find the dates that a new check can certify.
2. Resolve a date against all applicable checks.
3. Apply an inclusive threshold to the requested fact.

## 1. Find a verified suffix

**1.1.** `H-REFRESH-SUFFIX` **FIXED.** Realize [W-REFRESH-DOMAIN](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#4-verification-threshold) and [W-CENSUS-FIELDS#coverage_history_refresh](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) on a successful normal comparison. For each ID use the new graph's actual direct verification instant under [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock). Bind the eligible dates through D including earlier affected support. Require [H-DAY-DECISION](09-Channel-membership-and-census-replacement.md#2-choose-one-supported-generation) and [H-FLOW-DECISION](09-Channel-membership-and-census-replacement.md#3-replace-file-evidence) for the applicable generation, including any compact emptiness from [H-RANGE-LOOKUP](07-Reconstruction-intervals-and-tree-proofs.md#1-find-the-supported-dates).

Start at D. Move backward by UTC day while **both** channel memberships on each date are completely reconciled to that graph and every necessary withdrawal or retention has been proved. A verified replacement with explicitly pending file work can pass. A missing census, incomplete graph, unresolved retained comparison, conflict, failed prerequisite or unproved membership ends the walk. Do not skip the date or include a prefix before it. If D fails, produce no new refresh. Otherwise propose a complete coverage.history_refresh for that ID on D, direct time basis, inclusive suffix ending D and no numeric amount. Never use an archive proxy.

Compare to the existing slot before writing. Retain the wider prior valid scope if the new one is shorter. Report the narrower improvement separately. For equal domains keep the later qualifying time. Accept a wider new scope when it protects still-valid verification and provides the stated check. With no representation preserving required independent evidence, hold the conflicting change and identify the unrecordable part. An old check applies only where it still matches the selected membership. A check can survive for an unaffected date without renewing a displaced neighbor.

**Check.** Across days 1–5, inability to settle 3 permits only 4–5. Inability to settle 5 permits none. A prior check on 1–5 at 10 can keep the slot against 4–5 at 12. Do not report 12 as a stored check on either date. Keeping only the later check would lose valid verification on the first two days. More than one interval per slot requires a different addressing and overlap contract.

## 2. Establish the best supported membership time

**2.1.** `H-VERIFICATION-TIME` **FIXED.** Realize [W-HISTORY-THRESHOLD](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#4-verification-threshold) and [W-FLOW-WATERMARK](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#4-verification-threshold) for an ID, event date and channel in one selected edition. Resolve direct and inferred evidence first. Refuse a missing or defective required census even without a threshold. Determine the establishing time before considering [H-REFRESH-SUFFIX](10-Membership-verification-and-freshness.md#1-find-a-verified-suffix).

| Selected evidence | Starting support | Later admissible support |
| --- | --- | --- |
| Direct count | Channel acquisition if present, otherwise the common census acquisition | Only a check demonstrably for this membership with a comparable basis |
| Direct file work | Same channel membership time with matching proof, separately retaining the file measurement's own acquisition | A later applicable check on those same members |
| [H-UNKEYED-FLOW](09-Channel-membership-and-census-replacement.md#4-read-earlier-file-evidence) | No qualifying verification instant | None on this unproved attribution |
| Empty history or flow interval | Its own establishing instant. Require flow support for file work. | A qualifying check of that same covered population |

Inspect all checks covering the event date, including those in later partitions available in this edition. Require the exact ID, membership, interval, evidence role, acquisition order and successful scoped verification. Preserve applicable earlier checks. Prove the relation from the admitted transition and surviving evidence. On a replacement, re-evaluate every covering check and prevent any displaced check from applying to the successor. Retain the original verification for surviving dates only. A check predating the selected membership cannot renew it. A same-second tie without evidence of order and correspondence cannot claim a later check.

Take the maximum among admissible instants, keeping acquisition and verification separately visible. No current graph query is needed. An inability to prove the relation for an additional check leaves the earlier supported instant unchanged. A valid direct count lacking a comparable basis can qualify by its acquisition alone. A later receipt for files has no effect unless it also carries a separate admissible membership check.

**Check.** Membership on 2 January, files on 8 January and no further check give membership time 2 January. A qualifying 6 January check advances that time to 6 January, leaving the 8 January file clock intact. A replacement proved only on 9 January cannot credit its predecessor's 6 January check. Using the newest clock in the file would confuse acquisition with assurance. A shared clock suffices only when both roles are independently established.

## 3. Decide eligibility

**3.1.** `H-HISTORY-FILTER` **FIXED.** Realize [W-READ-WATERMARK](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#4-freshness-of-git-events) and [W-VERIFICATION-DISCLOSURE](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#4-freshness-of-git-events) for canonical event and flow queries only. Parse history_after as a zoned instant. Compare in UTC preserving the exact threshold across offsets, fractional seconds and date changes. Reject a missing zone, a comparison that cannot be made exactly or an unsupported use such as a reachability stock. Always report the support resolved by [H-VERIFICATION-TIME](10-Membership-verification-and-freshness.md#2-establish-the-best-supported-membership-time), even without the filter. With a threshold require a qualifying instant greater than or equal to it. Otherwise withhold the amount, including zero, and retain the scope and reason for the failure.

When every possible support time is an integral microsecond, a reader can compare against the first microsecond at or above the threshold. Carry to the next second or day if needed. If the threshold exceeds the last possible support instant, none qualifies. Do not truncate a positive remainder. The shortcut ceases to be exact with finer support times.

Carry the requested instant, the actual membership support, comparison basis, source time, applicable later check or its absence, status and any separate coverage limits. A successful threshold test neither creates a number nor establishes that a reader could obtain it at the check instant. Keep the event on its original committer date. Repeat against the selected edition after any applicable correction.

**Check.** An ordinary count checked at 02:05 UTC on 31 December passes at that exact instant. Thresholds one nanosecond or one second later both disqualify that check. A threshold of 23:59:59.9999991 UTC requires at least midnight on a microsecond grid. The same membership can still have pending edited lines. Filtering after aggregation would be easier but could include a stale zero or omit an owed day without evidence. Only a group proved uniform in membership support and coverage can share the test.

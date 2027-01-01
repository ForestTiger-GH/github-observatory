# When daily publication requires a chart refresh

A release can be due when the evidence files have not changed. A later successful reading does not supply a missing result from the run's publication step. This candidate fixes the trigger independently of delivery.

1. Establish whether the daily step is due.
2. Start a bounded attempt or identify the unmet condition.

## 1. Determine the trigger

**1.1.** `H-REFRESH-DUE` **FIXED.** Realize [W-DASHBOARD-DELIVERY](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#4-a-separate-release) and [W-REFRESH-ELIGIBILITY](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#4-a-separate-release) at the final step of the hosted daily run. Use the actual trigger and run identity under [H-START-WITNESS](../01-Run-control/03-Attempt-time-and-receipt-order.md#1-identify-the-start). Include manual normal dispatches. Require an uncancelled run, finalized exit 0, 1, 3 or 4 under [H-LOCAL-EXIT](01-Collection-quality-and-prepared-effects.md#1-determine-the-local-result), and a successful publication step in that run with a confirmed effective changed, already satisfied or unchanged result under [H-PUBLICATION-RESULT](03-Expected-parent-and-publication-outcomes.md#4-record-the-outcome). Preserve the binding to the publication and the actual remote edition.

A failed, missing or uncertain step cannot establish this condition. A sibling's later publication or a diagnosis after the run cannot supply that step. A proved already satisfied outcome established within the successful step qualifies. A hosted historical package, preserved repair or standalone normal invocation has no such automatic trigger. Keep the actual local quality even on a required refresh. Neither the checkpoint save result nor summary availability participates in the predicate.

**Check.** A scheduled exit 3 with confirmed unchanged publication and a failed checkpoint save still qualifies. So does a manually dispatched hosted exit 1 with a confirmed change and no step summary. A clean local exit 0 and a later view of correct data after a lost response do not. Triggering only on changed files would miss a grouping revision. Reconsider only with proved equivalence of all display inputs.

## 2. Open the separate release attempt

**2.1.** `H-REFRESH-START` **FIXED.** Realize [W-REFRESH-ELIGIBILITY](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#4-a-separate-release) for a due step from [H-REFRESH-DUE](08-Daily-publication-and-refresh-eligibility.md#1-determine-the-trigger). Immediately before execution require a still-active run, positive remaining time under [H-DEADLINES](../01-Run-control/05-Execution-bounds-and-replay-order.md#1-time-that-survives-a-restart) and execution authority under [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use). Use a separate controlled workspace and limit this hosted attempt to the earlier of eight minutes from its actual start and the remaining authorized job end. Check those limits through input acquisition, generation, release and cleanup. An attempt can end before any picture is produced.

Select a fresh authorized published reading on main. Keep the triggering evidence revision distinct from the actual reading. Check permissions, intervening changes and input completeness for that reading. Do not fetch measured sources to fill gaps. Pass the exact reading and permitted release scope to dashboard generation. Require the complete generated section and all PNGs together, independent validation, [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) and release authority before any new delivery.

Record not due, due but withheld, started, interrupted, failed or completed attempt independently of the actual release outcome in [H-REPORT-FACTS](07-Operator-reports-and-disclosure-checks.md#1-assemble-the-report). Preserve the prior release on failure before submission. Resolve any uncertain release independently. The acquisition and evidence publication results stand. An explicit separate authorized release can answer a later need without relabeling this run.

**Check.** With exit 3, unchanged publication and an edited grouping, a new eligible reading can change the panel even on identical observations. Without release permission a valid rendering remains local. Without execution time the due attempt is withheld. With cancellation after start report interruption and reconcile any possible release. Giving delivery one transaction with acquisition could reduce display lag but would jeopardize expiring observations when rendering fails.

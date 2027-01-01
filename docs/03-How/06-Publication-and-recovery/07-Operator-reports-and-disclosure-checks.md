# Reporting outcomes without losing the recovery boundary

A report should tell the operator which effect can be relied on and what evidence is missing for the next action. This candidate keeps counts and reasons tied to the stage and the authorized recipient.

1. Assemble the established results.
2. Count the right units.
3. Produce an eligible event and summary.
4. Identify the next safe action.

## 1. Assemble the report

**1.1.** `H-REPORT-FACTS` **FIXED.** Realize [W-OPERATOR-RESULTS](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#1-independent-results) and [W-ATTEMPT-REPORT](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#1-independent-results) from the actual attempt records. Bind mode, attempt and job, permitted scope, target or end, trigger, starting checkout, validated parent, exact candidate, observed publication revision and later reading separately. For each stage report the subject, actual state, basis, observation time, limitations, missing witness and remaining action to the extent permitted. Distinguish not requested, not started, running, interrupted, refused, failed, uncertain and confirmed. A missing end record supplies no success.

Keep [H-LOCAL-EXIT](01-Collection-quality-and-prepared-effects.md#1-determine-the-local-result), validation, [H-PUBLICATION-RESULT](03-Expected-parent-and-publication-outcomes.md#4-record-the-outcome), synchronization, [H-RESTORE-BUNDLE](06-Hosted-checkpoint-restore-and-conditional-save.md#2-establish-what-can-be-used), [H-CREDIT-COMMIT](05-Checkpoint-acceptance-and-class-specific-reuse.md#3-replace-one-accepted-record), [H-STORE-OUTCOME](06-Hosted-checkpoint-restore-and-conditional-save.md#4-settle-the-attempt), refresh attempt and release separately visible. A normal summary may report a favorable collection and publication combination only when exit is 0 or 4 and this run has a confirmed effective changed, already satisfied or unchanged result on the verified scope. Preserve limits even then. An unavailable summary supplies no favorable claim. The auxiliary steps neither establish nor reverse the combination.

For historical work check every applicable requested unit at the actual current base against [H-OPEN-INTERVALS](../05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#2-establish-the-hosted-remainder) or the corresponding local request. Require the entire requested work proved settled before reporting completion. Identify verified intrinsic limits even on completion. Retain the completed package count separately from current applicability and from synchronization. A zero process return after a budget stop cannot close an unexamined remainder.

**Check.** Exit 1 followed by an admitted update preserves the update and the degraded result. Exit 0 followed by a missing reply preserves collection success alone. Exit 4 and confirmed unchanged publication can qualify with its limits even if a checkpoint save fails. A single overall status could trigger an alert but could not select the affected recovery.

## 2. Count actual units

**2.1.** `H-REPORT-COUNTS` **FIXED.** Realize [W-OPERATING-COUNTS](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#2-units-and-actions) on [H-REPORT-FACTS](07-Operator-reports-and-disclosure-checks.md#1-assemble-the-report). For each number name its time or horizon, selection, unit and deduplication boundary. Preserve unknown denominators. Count attempts separately from distinct supported effects. Retain private detail only under the applicable restrictions.

| Question | Count at this stage |
| --- | --- |
| Resources spent | Dispatch attempts by resource including retries under [H-DISPATCH](../01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance). Elapsed seconds by stage. Object reads and logical bytes under [H-MATERIAL-CHARGE](../01-Run-control/05-Execution-bounds-and-replay-order.md#2-capacity-before-use) against each relevant allowance. Do not add concurrent elapsed times as wall time. |
| Population | Distinct visible IDs in the traversal, known IDs at the selected edition, inspected IDs, complete graph IDs and unavailable IDs separately. An interrupted scan cannot certify the whole count. |
| Observation | IDs with missing target views, distinct earlier ID-dates rejected or restored, clone and list outcomes independently. Count affected controls by family and reason. A warning occurrence counts as an event. |
| Repair | Count pending ID-day-channel units. Give calendar age from first pending target to the stated reporting target in UTC days separately from later qualifying targets under [H-PENDING-TARGETS](../01-Run-control/05-Execution-bounds-and-replay-order.md#4-aging-an-unfinished-obligation). Identify oldest supported age and any unknown ages. Count proposed stock intervals, packages attempted, verified, admitted, unchanged and deferred separately. |
| Verification | Take the union of inclusive dates within each plan, ID, family and pin for the given outcome. Count the resulting scope-days. Take a separate union over dates for calendar coverage. Report detailed dates probed and mismatches at their actual grain. |
| Publication | Count changed files by calendar, state, catalog and dated history for the local proposal and actual admitted difference separately. Identify the distinct changed facts and confirmed interval identities. Deduplicate confirmations of the same effect. |

For a split use the actual package identities in attempt totals and union their supported days for coverage. A failed parent cannot receive credit for its children's admission. An already met effect adds no newly changed interval. Unknown origins cannot support an attributed count.

**Check.** Two three-day families give six scope-days across three calendar dates. Recheck two overlapping days in one of them and the number of visits grows by two. Neither supported count grows. Three warnings about one date can point to just one outstanding unit. Warning rates would answer an operating question only with a defined exposure and event population.

## 3. Deliver only justified diagnostics

**3.1.** `H-REPORT-PROJECTION` **FIXED.** Guard [W-DIAGNOSTIC](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#3-failure-information), [W-DIAGNOSTIC-SCOPE](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#3-failure-information) and [W-REPORT-FAILURE](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#3-report-safety) on each proposed report under [H-OUTPUT-FILTER](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs) and [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination). Build the record from the verified stage, actual affected subject, reason and allowed action. For each coordinate require type, permitted value, joint truth and current disclosure authority. A repository ordinal belongs to one enumeration. An exposed ID requires prior publication and ongoing permission. A partition must describe the actual failure, match its own year and ID where present and be compatible with the stated date and role. A dependency on a different partition needs its own explicit attribution. Do not treat caller-supplied extras, reason labels or summary keys as trusted.

Validate the combined fields against their common event, recipient limits and the information revealed in combination. Bound each serialized event and aggregate by the receiving channel's configured byte allowance. Measure the final encoded form before sending. Escape fields for their channel. Exclude arbitrary exception text, private paths, endpoints, source identifiers, pins, payloads, unapproved classifications and execution syntax. If necessary use a coarser established scope, then only a permitted stage and reason or a supported indication of incomplete reporting. Withhold where even that fails. An invalid addition cannot overwrite a checked field.

Use an independent protected reporting outcome when permitted. On failure of that path report no presumed delivery. A reporting problem may require diagnosis but cannot change the measured archive or authorize another publication. Truncating a raw error can retain a sensitive prefix. Prefer controlled fields even where that loses detail.

**Check.** A February event and a March path can each be real while the asserted association is false. Exclude that combination. An already public ID loses eligibility after an applicable restriction. If an aggregate itself identifies that restricted ID, withhold the aggregate. Never echo the failed message in a wider alert.

**3.2.** `H-HOSTED-EVENTS` **FIXED.** Realize [W-HISTORICAL-EVENTS](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#3-report-safety) for hosted reconstruction under [H-REPORT-PROJECTION](07-Operator-reports-and-disclosure-checks.md#3-deliver-only-justified-diagnostics). Emit one parseable JSON object per event to the run log. Use event, stage and permitted scope fields. Distinguish start, progress, warning, error and end. Associate start and end with the actual operation within the attempt. Include elapsed_seconds from the monotonic stage clock when available. Emit measured progress at an established position, such as a completed date. A timer alone cannot supply completion.

Use the actual stage from initialization, workspace, archive validation, discovery, history index, classification, resource check, source acquisition, planning, measurement, candidate validation, verification, publication, synchronization, cleanup and completion. For machine labels use lowercase words joined by underscores. On warning or failure add a controlled code, affected count and action, choosing abort, stop, skip_repository, split_interval, defer or admit_with_limit according to the actual decision. Include applicable family, start, end, date and authorized repository_index, repository_id or partition. For an otherwise unclassified internal failure use a bounded internal error category with the innermost verified Observatory module and positive line number where permitted. Never derive that module from an arbitrary path in exception text.

On handled failure emit the failure event and close the affected stage with its failed state. Include the outcome and controlled aggregates from [H-REPORT-COUNTS](07-Operator-reports-and-disclosure-checks.md#2-count-actual-units) in the hosted Actions step summary with elapsed seconds, process status and counts by stage, reason and action. Attempt both channels independently even when one fails. A hard interruption can leave a start without an end. Keep detailed comparison material in protected storage.

**Check.** A handled mismatch can supply a verification error, stop action, date and bounded reason plus an aggregate mismatch count in the step summary. If writing the summary fails, preserve the event and mark that reporting failure where possible. A text summary alone would lose the sequence required for diagnosis. A machine event alone would lose the operator's aggregate view.

## 4. Route the remaining work

**4.1.** `H-NEXT-ACTION` **FIXED.** Realize [W-RECOVERY-ACTION](../../02-What/05-Collection-outcomes/07-Operator-reports-and-delivery.md#2-units-and-actions) for each unsettled obligation in [H-REPORT-FACTS](07-Operator-reports-and-disclosure-checks.md#1-assemble-the-report). Bind the last reliable evidence and the missing condition. If several causes fit, choose an action safe under all of them or hold for a distinguishing observation.

| Condition | Next action and evidence needed |
| --- | --- |
| Denied or elapsed opportunity | Re-establish authority for an eligible read. An expired audience bucket requires [H-PRESERVED-REQUEST](../05-Repair-and-verification/04-Preserved-tables-and-evidence-recovery.md#1-select-the-source-and-result) and original evidence. |
| Resource stop | Use [H-PACKAGE-SPLIT](../05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#3-split-or-stop) when permitted or resume the exact pending work with adequate grants. A one-day stop leaves a gap. |
| Changed history or method | Recheck membership and affected replacements under [H-DAY-DECISION](../04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#2-choose-one-supported-generation) and [H-METHOD-CHANGE](../04-Evidence-reconciliation/08-Stock-coverage-and-method-replacement.md#3-bound-a-change-of-interpretation). Require an admissible new basis. |
| Intrinsic limit | Preserve qualified evidence. Reopen for changed interpretation or new applicable evidence. More time alone cannot settle it. |
| Disputed effect | Use [H-REPEAT-AFTER-LOSS](04-Lost-replies-and-safe-continuation.md#3-decide-whether-to-send-again) for the affected resource. Preserve other independently confirmed results. |
| Incomplete diagnostics | Recover from trusted stage records if available. Retain uncertainty where delivery or execution cannot be resolved. |

**Check.** A verified intrinsic decoding limit and an unread large file can both leave a missing character count. A larger material allowance can help the latter. It cannot change the former on identical bytes under the same decoder. Treating every warning as a new request could exhaust the next expiring opportunity.

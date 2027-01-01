# Operator reports, unresolved work and dashboard delivery

A failed job can leave a verified interval on the branch. A successful job can leave an older chart in view. The operator needs enough evidence to locate the remaining work without exposing a measured repository through an error message.

The candidate inherits the reporting boundaries. The distinctions between progress, publication and consumption are FIXED for the candidate.

1. Read the independent results of an attempt.
2. Count the affected units and determine the next action.
3. Limit what a report can expose.
4. Distinguish publication from a dashboard release.

## 1. Independent results

**1.1.** `W-OPERATOR-RESULTS` **Inherited.** Report [collection quality](04-Collection-quality-and-candidate-admission.md#1-normal-completion) and publication separately. Surface degraded and source-unavailable outcomes even after successful publication. Distinguish hosted historical progress, admission and local synchronization. Count an interval as published on confirmed remote admission, including when later synchronization fails. Report checkpoint restoration, acceptance and save separately. None of these outcomes can establish the delivery of a new chart.

**Check.** A verified interval reaches main and a local fast-forward then fails. Report the remote effect and synchronization failure. Counting zero intervals would conceal durable work. Starting the next interval from the uncorrected local state could lose that work.

**1.2.** `W-ATTEMPT-REPORT` **Proposed.** Identify the mode, attempt, scope, reporting cutoff, checked starting edition, qualified local result, actual submission status, [remote evidence](05-Remote-publication-and-lost-replies.md#4-lost-replies), reconciliation needs and outstanding work. Distinguish the triggering revision, checkout, candidate, confirmed evidence and later reading. Name the basis and observation time for an asserted state. Preserve not requested, not started, running, interrupted, refused, failed, uncertain and confirmed outcomes when they change the next action.

A favorable normal collection and publication summary requires 0 or 4 and a confirmed effective changed, already satisfied or unchanged result for the validated scope. Keep any recorded limits visible. An unavailable summary supplies no favorable claim. A distinct historical completion requires every applicable requested scope proved settled, with each intrinsic limit visible. An early budget stop can leave work pending even with a zero process exit.

**Check.** A 1 with a confirmed change and a 0 with lost acknowledgment both fail the joint normal criterion, for different reasons. A separate checkpoint failure does not invalidate either collection quality or a proved branch result. A single overall status would simplify alerts but leave recovery ambiguous.

## 2. Units and actions

**2.1.** `W-OPERATING-COUNTS` **Proposed.** Name the time and counting basis of each reported quantity. Identify local proposed files separately from remotely admitted changes. Distinguish the following where applicable.

| Subject | Count and scope |
| --- | --- |
| Source use | Dispatches including retries by resource, elapsed seconds, native objects and logical bytes read, each against its own budget |
| Population | Distinct visible IDs, known IDs at the specified edition, inspected IDs, complete graph IDs and unavailable IDs |
| Acquisition | Missing target views by ID, rejected or recovered earlier buckets by ID and date, applicable independent clone and list outcomes, affected controls by family and reason |
| Recovery | Pending date-channel units per ID, oldest calendar age, later qualifying targets, proposed stock intervals, packages attempted, verified, admitted, unchanged and deferred |
| Verification | Inclusive scope-days by ID, family and pin, distinct dates where required, number of detailed probes and mismatches |
| Publication | Changed calendar, state, catalog and descriptive history files, confirmed intervals and distinct evidence affected. A retry of the same confirmed effect adds no second admission. |

For a single plan count distinct scope-days once across overlapping packages within each ID, family and pin. Report attempt totals separately. Preserve unknown denominators and a lack of age evidence. Do not equate warning frequency with the number of gaps.

**Check.** Two families for one ID each cover three consecutive days. This is six family scope-days and three calendar dates. Three warnings about one day in one family can describe one gap. A split parent and its successful children cannot both receive credit for the same delivered dates.

**2.2.** `W-RECOVERY-ACTION` **Proposed.** Associate an unresolved scope with the next permitted action and the evidence it requires. A refused source request needs regained access or a permitted opportunity. An expired bucket needs eligible preserved evidence. A resource limit can admit smaller verified intervals. A history substitution requires [membership and replacement checks](../04-Evidence-preservation/06-Git-census-replacement-and-verification.md). A disputed write requires reconciliation before conflicting work. Identify intrinsic limitations and missing witnesses for which a repeat on the same inputs cannot improve the answer.

**Check.** A one-day resource stop leaves that day pending. A known unsupported encoding may leave that measurement limited even after a larger time grant. Treating every limitation as a retry request can waste the remaining opportunity. Reopen an intrinsic case on a relevant change to the permitted measurement definition.

## 3. Report safety

**3.1.** `W-HISTORICAL-EVENTS` **Inherited.** During hosted historical reconstruction give the operator structured JSON events in the run log for stage starts and ends, measured progress, warnings and failures. Supply an aggregate Actions step summary. Keep both channels on handled failure. Include stage, bounded reason and action, applicable family and dates, elapsed time when available and permitted repository ordinal, previously published ID or partition. For an otherwise unclassified internal failure, identify the innermost Observatory module and line where permitted. Keep raw errors and detailed verification in protected working storage. Apply the [diagnostic restrictions](../01-Observatory-boundary/02-Source-access-and-retention.md#3-failure-information).

**Check.** For a handled failure in a historical comparison, the operator can parse an event identifying verification and a bounded mismatch category and find the aggregate outcome in the step summary. A plain text table alone loses the event interface. A source path in the underlying exception cannot be substituted for an Observatory module name. A hard interruption can leave no end record.

**3.2.** `W-REPORT-FAILURE` **Proposed.** Validate the meaning, size, origin and permitted combination of all exposed fields, including count labels, caller additions, summary inputs and failures in reporting itself. Require coordinates to refer to the same actual event. A catalog entry alone does not establish current disclosure permission. Fall back to an authorized coarser explanation or withhold the message. Give authorized operators a separate indication of incomplete reporting where possible. If that path also fails, leave delivery unknown. Do not change data or repeat publication solely to regenerate a report.

**Check.** A permitted March partition and a valid February date can each pass a shape test while their asserted association is false. Exclude the conflict. A reporting error must not echo the failed message into a wider channel. Broad suppression is preferable when the safe combination cannot be determined.

## 4. A separate release

**4.1.** `W-DASHBOARD-DELIVERY` **Inherited.** The final step of each uncancelled hosted daily run after successful publication is an automatic attempt to refresh the README from published observations. This includes manually dispatched normal runs. Deliver the generated section and its PNGs together. The attempt does not guarantee delivery. A historical publication or local collection alone carries no such trigger.

**Check.** A collection exit of 1 in the hosted run can lead to successful hosted publication and a required attempt even when the overall job reports degradation. A manual-only refresh would miss that step. A failed refresh can leave older images visible without erasing any of the new archive.

**4.2.** `W-DELIVERY-EDITION` **Proposed.** Require the actual reading revision, observation and metadata editions, grouping and rendering rules, reference date, selected answers, complete release contents and [permission for the combined payload](../01-Observatory-boundary/03-Release-authority-and-disclosure.md#2-exposure-across-views). On intervening work revalidate or regenerate the affected release. Keep a confirmed archive change separate from an unchanged drawing, confirmed release, withheld refresh or unknown delivery. The earlier reading remains attributable only to its own release.

**Check.** A collection result can be unchanged while an intervening group edit changes the figure. Identical pixels also cannot identify the original revision. Coupling every archive change to a fresh rendering would reduce some display lag but could block independent data repair during a renderer outage. Reconsider if simultaneous delivery becomes an explicit requirement.

**4.3.** `W-REFRESH-ELIGIBILITY` **Proposed.** For the daily trigger count confirmed effective publication outcomes of changed, already satisfied and unchanged for admitted collection exits 0, 1, 3 or 4. Evaluate success for the publication step in that run. An unrelated later observation of the same value cannot turn a failed or uncertain step into a trigger. Checkpoint and summary failures alone do not cancel the obligation. Start the attempt when the trigger holds, the run is still active and time and execution authority remain. Stop the affected work if inputs cannot be read within that grant. Otherwise distinguish a withheld or interrupted step from one never due. Report the reason where safe. Require separate authority to release the result. A new interpretation or grouping can require a different picture on unchanged evidence.

**Check.** With exit 3, confirmed unchanged publication, an edited grouping and failed checkpoint save, attempt a fresh reading if permitted. If release permission is missing, withhold delivery even after a valid reading. On an unresolved publication response withhold this automatic attempt. A later authorized release may use independently confirmed data. Restricting the trigger to changed observations would save work but miss changes of interpretation. Revisit with a proven equivalence test over all display inputs.

**4.4.** `W-LOCAL-PREVIEW` **Inherited.** Support a local dashboard preview that reads the checkout and writes the generated section and images to a separate output tree. Leave the input checkout and remote untouched. Also support an explicit in-checkout refresh. Neither mode requires measured-source credentials or confers publication authority.

**Check.** A user with a permitted checkout and no provider access can compare a candidate grouping in a separate tree while the original README and PNGs stay byte-identical. An in-place refresh followed by manual restoration would expose an intermediate edit.

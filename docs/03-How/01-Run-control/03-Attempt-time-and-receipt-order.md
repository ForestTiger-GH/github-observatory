# Selecting the reporting day and testing a receipt

A normal attempt keeps its reporting day even when checkout or a retry crosses midnight. The same wait can close an opportunity to correct an earlier day. The two decisions use different clocks.

This candidate applies the December 2026 UTC rules to hosted jobs, local invocations, historical plans and preserved observations. Record uncertainty at the first missing boundary. A nominal time cannot repair missing evidence of execution.

1. Distinguish an opportunity, a restart and a fresh attempt.
2. Select one date for the normal attempt.
3. Validate acquisition order before reducing precision.
4. Route each time to the decision it governs.

## 1. Identify the start

**1.1.** `H-START-WITNESS` **FIXED.** Realize [W-SCHEDULE](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#1-opportunity-attempt-and-start) and [W-START](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#1-opportunity-attempt-and-start) for the selected mode in [H-ENTRY](01-Invocation-and-result-routing.md#1-select-the-work). A daily opportunity at 02:17 UTC and a manual normal dispatch on main both require an execution record. Keep the optional hosted historical opportunities at 08:17, 14:17 and 20:17 UTC separate. They require the scheduled reconstruction setting enabled. Manual reconstruction on main has its own entry. A missing run leaves its cause unresolved. Report the slot or dispatch, triggering revision, actual attempt identity and start separately.

For a hosted job take the attributable job start before checkout. Reuse it for a worker restart inside that attempt. For a new attempt bind the new job start even if the run identifier is unchanged. For standalone work take the collector startup instant. A controlled caller can supply a zoned instant representing that very start. Validate the calendar, time, known offset and association to the attempt. Resolve all authoritative start witnesses to UTC and require agreement. Stop affected work if the start is missing, conflicting or ambiguous. Never ask an operator to pick a convenient historical start.

**Check.** A scheduled opportunity created on Monday begins execution on Tuesday just before midnight UTC and finishes checkout on Wednesday. Monday is the normal reporting date even on a worker restart. A new job attempt on Wednesday selects Tuesday. Using checkout completion would avoid the host clock dependency but allow package installation time to choose the date. Change only with a different agreed start boundary.

## 2. Freeze the day

**2.1.** `H-NORMAL-DAY` **FIXED.** Realize [W-CLOSED-DAY](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection) at [H-NORMAL-INPUT](01-Invocation-and-result-routing.md#2-open-normal-collection). Convert the instant from [H-START-WITNESS](03-Attempt-time-and-receipt-order.md#1-identify-the-start) to its UTC civil date. Subtract one Gregorian day, allowing month, leap and year transitions, to obtain D. Issue D with the attempt identity to every worker and reject a result associated with a different target. Associate discovery and observed stocks with D. Limit daily buckets and event dates to midnight starting D through just before the next midnight for that day's amounts. Preserve earlier dates only with their own grounds. Apply [W-PLAN-CUTOFF](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection) separately at creation of a new historical plan after discovery. A genuine resume retains its original bounds.

**Check.** At 00:01 on 1 January 2027 with offset +03:00 the UTC date is 31 December and D is 30 December. Starting instead at midnight UTC gives 31 December. At midnight UTC on 1 March 2028 it gives 29 February. An elapsed 24-hour window ending at startup could include today's activity. Use it only to answer an explicitly different rolling question.

## 3. Admit a clock

**3.1.** `H-RECEIPT-ORDER` **FIXED.** Realize [W-RECEIPT](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#3-acquisition-event-and-verification) and [W-EVIDENCE-CLOCK](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#3-acquisition-event-and-verification) on an actual source acquisition. Bind attempt, request or scan, subject and family. Take the end of the relevant completed response. For completed discovery use the final successful receipt. A closing identity check qualifies the response but cannot move its clock. At available precision normalize each zoned instant to UTC, validate the ordering of attempt start, any acquisition start and receipt, then drop the fractional part of the receipt second for storage. Reject absent, unzoned, reversed or unrepresentable dependent observations. Compare stored receipt seconds as such. Never invent subsecond precedence to break a tie.

Retain `source_observation` for direct acquisition, `git_reconstruction` for the actual historical measurement and `run_start_proxy` only for an eligible preserved run whose source time was lost. Keep the earlier basis through conversion. Date a later check separately. Do not assign a group bound as an individually known receipt. Apply [W-PUSH-INSTANT](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#3-a-reported-instant) to the full input and again to the precision the evidence can support. Preserve an independently valid response field when the push alone fails.

**Check.** A start at second 02.800 and end at 02.100 fail before both could become 02. Independent valid receipts ending at those instants tie on storage. A push at 02.500 before a receipt at 02.800 cannot be certified against the retained 02. A second-only test would accept the reversed request. Higher precision would be preferable if every retained form and comparison preserved it.

## 4. Route time by meaning

**4.1.** `H-TIME-ROUTE` **FIXED.** Realize [W-TIME-SUBJECT](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#3-acquisition-event-and-verification) and guard [W-LATE-VIEWS](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#3-correcting-a-past-date) and [W-INFORMATION-CUTOFF](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#4-information-available-to-a-reader) when one attempt supplies several times. Use [H-NORMAL-DAY](03-Attempt-time-and-receipt-order.md#2-freeze-the-day) and [H-RECEIPT-ORDER](03-Attempt-time-and-receipt-order.md#3-admit-a-clock) to bind labels and proof separately. Tag the result with its subject before any join.

| Subject | Decision |
| --- | --- |
| Event | Assign by UTC committer day within the verified reachable population. Keep author, reachability and push times out of this selector. |
| Stock | Associate the observed tree with D even if it includes a later-dated commit. For reconstruction use the independently selected state at the requested date. Neither determines the other. |
| Provider | Keep a reported push as a value, distinct from acquisition, last confirmation and verification. |
| Daily Traffic | Select by exact UTC bucket. For an older views exception evaluate the fourteen closed dates preceding the new receipt's UTC date, intersected with D minus 13 through D minus one and the other eligibility tests. |
| Popular list | Associate with D. Describe the source window only with evidence for its limits. |
| Availability | Use the actual edition, publication or delivery evidence and audience at the requested instant. Keep the plotting interval separate. |

**Check.** Start on 15 January with D equal to 14 January. A verified receipt at 23:59:59 UTC can support a 1 January views correction. One second later the earliest date by age is 2 January. Neither response can supply normal 15 January Traffic. A report issued before the correction still requires its own edition. Deriving all clocks from D would shorten the record but could falsely backdate exposure. Share a timestamp only when the underlying events have the same proven boundary.

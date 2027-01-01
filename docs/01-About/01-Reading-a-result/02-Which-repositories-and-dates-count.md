# Which repositories and dates count?

The proposed Observatory can describe the repositories seen on each date or look back at a fixed group. Those questions can produce different totals even if every observation is right. In these examples a repository's number follows it through a rename.

1. Choose the population and follow one repository.
2. Tell the run date, source time and report date apart.
3. Distinguish a confirmed state from the last known state.

## 1. Six views after a rename

**1.1.** The **population** is the set the question covers. Normal [discovery](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) automatically looks for repositories owned by the configured account and accessible to the authorized observer. This can include the Observatory itself. A project list never limits that search. One complete scan establishes a roster in that scope. A missing page can leave [some members known and the total unknown](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects). Even a complete scan cannot explain a departure by itself. A transfer or access change is possible.

**1.2.** Suppose repository 11 has six views. It changes name and repository 12 takes its old name. The six stay with 11. For an earlier profile use the last supported description at or before that date and show any gap. Before the first dated witness the description is unknown. A later unchanged observation can update the latest catalog clock while the earlier [dated change](../../03-How/04-Evidence-reconciliation/01-Discovery-repeats-and-catalog-revisions.md#3-apply-a-live-decision) keeps its time. Today's archive flag alone cannot date a change of state.

**1.3.** If 11 is the sole member of each of two selected projects, their [union](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments) still gives six. Even after an incomplete scan an [explicit selection](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects) of 11 can give a complete six from its own evidence. The full population total remains open in the absence of independent proof. For the portfolio charts the design takes the [complete roster on the report date](../../03-How/09-Dashboard-delivery/01-Report-date-and-eligible-history.md#1-freeze-the-report-selection) and looks back at those IDs. A repository that left earlier can disappear from that retrospective comparison. The viewers chart has its own designated subject.

## 2. A January run that targets December

**2.1.** The normal slot is 02:17 UTC. Use the [actual start](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#1-opportunity-attempt-and-start) to find the most recent fully closed UTC day. Starting on 1 January 2027 gives **31 December 2026**. Finishing on 2 January leaves that target fixed. Delaying the start itself to 2 January gives **1 January**. A separate historical plan has its own closed bounds. Resuming it preserves them.

**2.2.** Keep the [different clocks](../../03-How/01-Run-control/03-Attempt-time-and-receipt-order.md#4-route-time-by-meaning) beside the result. A reply received in January can supply a December bucket. A Git event uses the commit's committer date converted to UTC. A 1 January event falls outside the December target. A later check dates the claim it verifies. None of these dates alone tells you when a reader could see a chart.

**2.3.** For the [report through date](../../03-How/09-Dashboard-delivery/01-Report-date-and-eligible-history.md#1-freeze-the-report-selection), begin at yesterday in UTC at reading time, capped by any earlier requested date. Look back to the latest proved complete discovery on or after 1 January 2026. A complete empty scan qualifies. An incomplete one does not. Hold the new report if an unresolved defect could change the choice. If the search finishes with no qualifying date, give [only an explanation of the missing report](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#1-which-repositories). Never present the previous charts as current. When a date qualifies, the [chart calendars](../../03-How/09-Dashboard-delivery/01-Report-date-and-eligible-history.md#2-establish-period-boundaries) use that date.

## 3. Five forks confirmed yesterday

**3.1.** **Observed state** records a measurement attributed to a reporting date. **Reconstructed state** uses separate evidence to rebuild a historical answer where supported. Choose the source before reading. The default [confirmed reading](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#2-one-date) needs support on the date in question. A stored group of values can be older when a later confirmation or applicable interval supports it.

**3.2.** Suppose five forks were stored on 30 December and the same group of counters was confirmed for 31 December. On the 31st, five is confirmed even though `state_day` is the 30th. On 1 January with a gap, the explicit [last-known option](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#2-one-date) can return five with its earlier support and `state_carried` set. That is no January measurement. A failed attempt can still appear in the explanation.

**3.3.** Change the example. For 1 January there is a measured zero for stars and no measurement of forks in the same group. The [reader selects the group first](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering). It must leave the fork count unknown. Importing five from December would suggest a combination the evidence never established.

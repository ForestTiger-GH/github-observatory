# How sensitive is the estimate to size and packaging?

The candidate analyst varies two assumptions on the same Git population. One reflects gross changed text. The other reflects the number of ordinary commits. Both are hypothetical workloads.

1. Compute a size sensitivity.
2. Price a request pattern per event.
3. Reconcile an edited or repriced scenario.

## 1. Select complete text pairs

**1.1.** `H-SIZE-ESTIMATE` **FIXED.** Realize [W-SIZE-SCENARIO](../../02-What/06-Reader-results/07-Git-work-and-conditional-estimates.md#3-two-workload-sensitivities) on [H-WORK-SET](05-Git-evidence-and-reference-requests.md#1-establish-the-work-population). Use [H-MATCHED-SET](02-Matched-rates-and-concentration.md#1-keep-common-support) for complete inserted and removed code points in non_merge with a complete positive commit count N on the same ID-day and basis. Keep both controls and the excluded ID-days. For each admitted pair multiply inserted and removed counts respectively by one half for A and D. Also allow a separately labeled one-quarter sensitivity. Retain fractional equivalents. Exact segment token counts would require separate evidence. A failed side cannot be reconstructed from full bytes or a file count.

Form assumed input 20A + 5D + 60,000N and output 8A + 20,000N. Select [H-PRICE-PROFILE](04-Request-prices-and-cache-classes.md#1-bind-the-comparison) and the long ordinary and output columns of [H-REQUEST-PRICE](04-Request-prices-and-cache-classes.md#2-establish-the-charge) as **flat workload rates** on these volumes. Divide the weighted sum by one million. The volumes are aggregates, with no request threshold test or second charge for files. At fixed S this gives (200A + 20D + 540,000N) / 1,000,000 USD. Add no reference charge.

**Check.** One event with both gross sides measured zero gives 0.54 USD at S. Replacing either side with unavailable or inapplicable removes it from the strict estimate. At half weighting 90,600 inserted and zero removed give 9.60 USD. Net growth would lose effort assumed for replacements and reversals. Revisit the weights on a separately supported workload convention.

## 2. Price the event sensitivity

**2.1.** `H-EVENT-ESTIMATE` **FIXED.** Realize [W-EVENT-SCENARIO](../../02-What/06-Reader-results/07-Git-work-and-conditional-estimates.md#3-two-workload-sensitivities). For each qualifying attributed ordinary event under [H-WORK-SET](05-Git-evidence-and-reference-requests.md#1-establish-the-work-population) assume four independent requests with 300,000 ordinary input and 80,000 output each, no cache and no tools. Apply [H-REQUEST-PRICE](04-Request-prices-and-cache-classes.md#2-establish-the-charge) independently. Compare with [H-SIZE-ESTIMATE](06-Workload-scenarios-and-revisions.md#1-select-complete-text-pairs) on the exact shared population. If text is missing an additional wider event-only scenario may use its own proved counts with explicit losses. Never substitute those amounts into an incomplete size total.

**Check.** At fixed S one request costs 2.40 USD and one event accounts for 1,520,000 hypothetical tokens and 9.60 USD. Five commits cost five times as much under this convention. On the common set size exceeds the event estimate precisely when A + D/10 exceeds 45,300N. An event proxy survives some text gaps at the cost of sensitivity to packaging. Neither comparison bounds actual usage.

## 3. Reconcile a revision

**3.1.** `H-SCENARIO-REVISION` **FIXED.** Realize [W-SCENARIO-REVISION](../../02-What/06-Reader-results/07-Git-work-and-conditional-estimates.md#4-reporting-and-revision). Bind each derived row to its eligible dated quantities, conventions, fixed or period prices, assignment, qualifications and measurement revision. Reconcile sector totals by stable ID including unassigned members. Use [H-TOKEN-ALLOCATION](05-Git-evidence-and-reference-requests.md#3-reconcile-composition) for a supported purpose split, preserving shared and unresolved terms separately. Require both margins to recover the same unrounded total. Do not manufacture a purpose split from a workload formula. Use [H-POOLED-RATE](02-Matched-rates-and-concentration.md#2-compute-the-pooled-rate) on matched support for per-unit comparisons. Carry incomplete coverage into cumulative figures.

After a graph correction recheck membership, measures and selection first. For an event scenario repeat [H-EVENT-ESTIMATE](06-Workload-scenarios-and-revisions.md#2-price-the-event-sensitivity) on the newly proved population. For a size scenario repeat [H-SIZE-ESTIMATE](06-Workload-scenarios-and-revisions.md#1-select-complete-text-pairs) only with its required text evidence. Recompute any comparison on the remaining common set. After a read-map edit recompute attribution and dependent exclusions. After a tariff edit use [H-REPRICE](04-Request-prices-and-cache-classes.md#3-decide-whether-one-price-follows) on unchanged requests or apply the revised flat columns under the size convention. After a changed representation recompute tokenization, partitions and dependent prices. Preserve the earlier reading with its own status. On disagreement hold the affected comparison until the rows reconcile. Unaffected individual evidence can stand.

**Check.** An equal-count rewrite can renew N yet withdraw character coverage. The event sensitivity may retain its amount on the new proof. Withhold the size estimate. A sector reassignment can move the same work with unchanged rates. Multiplying yesterday's entire total by today's price factor would also reprice unaffected dates.

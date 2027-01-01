# What supports a stack or an empty position?

The candidate dashboard counts applicable units separately from supplied and complete units. It keeps exact quantities until the last presentation step.

1. Derive a point with its support.
2. Form the nine sector panels.
3. Encode magnitude and uncertainty.

## 1. Count the contributing units

**1.1.** `H-PANEL-POINT` **FIXED.** Realize [W-DISPLAY-POINT](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#4-support-for-one-mark). For each position enumerate its subjects under [H-REPORT-DOMAIN](01-Report-date-and-eligible-history.md#3-bind-the-domain) and its panel's grain. Take the qualified scopes of [H-SCOPE-ANSWER](../07-Archive-queries/06-Coverage-counts-and-qualified-results.md#1-construct-the-support) without an additional event threshold. Apply [H-ANSWER-BOUNDARY](../07-Archive-queries/06-Coverage-counts-and-qualified-results.md#3-return-the-decision). Withhold a disputed result. Keep empty selection, outside the domain, all inapplicable and applicable but unmeasured distinct. An empty additive query contributes no measured mark.

Remove only proved exclusions, preserving reasons. Count expected applicable units E, units supplying an amount S and complete supplied units C separately. A measured zero supplies. A partial control without a number does not. Add compatible supplied quantities once. With S zero give no measured height. Otherwise mark complete only when the population is established and C = E. Mark the remaining supported sums as subtotals. Preserve the same distinctions for each category independently, with grounds for missing units. Reassess exposure before disclosing a subtotal.

**Check.** Complete zero plus missing gives E 2, S 1, C 1. Complete zero plus partial zero gives 2, 2, 1. Both give partial zero. Counting suppliers alone would falsely complete the second.

## 2. Use the right grain

**2.1.** `H-SECTOR-MATRIX` **FIXED.** Realize [W-SECTOR-PANELS](../../02-What/07-Dashboard-claims/02-Sector-activity-and-stack-coverage.md#1-nine-sector-panels), [W-SECTOR-MEASURES](../../02-What/07-Dashboard-claims/02-Sector-activity-and-stack-coverage.md#1-nine-sector-panels) and [W-SECTOR-DOMAINS](../../02-What/07-Dashboard-claims/02-Sector-activity-and-stack-coverage.md#2-scope-counts-by-measure). Construct each combination below on [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries). Use [H-PORTFOLIO-FILTER](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes) for the single primary sector including Others. Retain the unassigned indication. Use [H-OPERATOR](../07-Archive-queries/05-Statistical-operations-and-item-lookups.md#1-fix-the-operation) at the specified grain.

| Period | Commits | Paths | Volume |
| --- | --- | --- | --- |
| Monthly | monthly-commits | monthly-files | monthly-volume |
| Weekly | weekly-commits | weekly-files | weekly-volume |
| Daily | daily-commits | daily-files | daily-volume |

- For commits take Full with two units per ID-day, commits for non_merge including roots and commits for merge_first_parent.
- For paths take History with one non_merge unique_changed_paths per ID-day. Count the primary path once within that scope. Sum as path-days across dates.
- For volume take History with two units per ID-day, non_merge file_bytes_before and file_bytes_after. Use full blob sizes of operations including repeated changes. Add supplied sides with their own support. This question permits a subtotal even when a paired rate cannot be calculated.

Apply [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units) separately to sectors and their disjoint union. Reconcile amounts and counts before conversion. A project does not add another contribution. An omitted segment needs a reason. Do not add across calendars.

**Check.** With history starting Wednesday, four complete days can yield 8/14 supplied commit channels, 4/4 path counts and 8/8 endpoint amounts. Two changes to a path on Monday and one Tuesday in an eligible week give two path-days and, with one MiB on each side, six MiB of volume. A merge then changes only commits. One domain for all panels would conceal missing full-roster activity.

## 3. Encode the amount

**3.1.** `H-DISPLAY-NUMBER` **FIXED.** Realize [W-DISPLAY-PRECISION](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#4-support-for-one-mark). Preserve integers for addition, ranking, comparison and numerical lookup. For MiB divide bytes by 1,048,576. For a one-decimal label divide ten times the exact byte count by that divisor. Take the integer quotient, increment for a remainder above half or an exact half with odd quotient, and display in tenths. Mark any positive rounding to zero as positive below display precision. Mark rounded subtotals approximate and retain exact bytes for lower bounds. Never round components before addition.

**Check.** One byte differs from zero. A subtotal of 60,000 bytes rounds to about 0.1 MiB. Calling 0.1 a lower bound would exceed the evidence. At 262,144 and 786,432 bytes the labels are 0.2 and 0.8 respectively.

**3.2.** `H-STACK-MARKS` **FIXED.** Realize [W-STACK-STATUS](../../02-What/07-Dashboard-claims/02-Sector-activity-and-stack-coverage.md#3-reading-a-stack) for [H-SECTOR-MATRIX](02-Point-support-and-sector-stacks.md#2-use-the-right-grain) and any explicitly specified category stack. Plot supplied nonnegative quantities in declared order on a common zero baseline. Use the panel's stated linear unit and scale with [H-DISPLAY-NUMBER](02-Point-support-and-sector-stacks.md#3-encode-the-amount). Show a hollow marker at a partial total including zero and a distinct filled baseline mark for confirmed zero. Indicate gaps and out-of-domain positions separately. Retain category status independently. Identify tiny positives in the companion values or a separate presence mark without raising the stack. Preserve the included dates even at padded edges.

**Check.** A positive sector below half a pixel, an empty sector and a missing sector can look identical. Require distinct numerical and status entries for all three. Minimum bar heights would overstate small ratios. Use an extra identification channel instead.

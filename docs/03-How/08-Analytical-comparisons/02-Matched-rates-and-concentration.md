# Which observations share a denominator?

The candidate analysis starts with the keys on both sides of the calculation. Matching total scope counts alone can pair work in one repository with exposure in another.

1. Match the contributing units.
2. Pool a numerator and denominator.
3. Reconcile composition and concentration.

## 1. Keep common support

**1.1.** `H-MATCHED-SET` **FIXED.** Realize [W-MATCHED-VOLUME](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#3-shared-support) after [H-COMPARISON-INPUT](01-Period-comparison-and-activity-runs.md#1-bind-both-selections). Bind one measure unit, eligibility and revision. For directional change intersect complete applicable additions and removals by ID, UTC date and channel with the same measurement and membership basis. Require both observed or legitimately restored operands, including a proved empty channel. Exclude an inapplicable side. Preserve original and matched counts, missing keys and reasons on each side.

Sum added plus removed for gross volume, added less removed for net. When using commits or operations restrict all operands again to the jointly complete set and recalculate both sums. Preserve a larger one-sided subtotal separately. A study of just creation can use different support if named.

**Check.** Ten added lines, four removed and two commits qualify. Another scope with 90 added, unknown removals and eight commits does not. Gross lines per commit use 14/2. Using 104/10 would introduce an unmeasured removal of zero. The first scope's net six cannot establish a stock increase of six.

## 2. Compute the pooled rate

**2.1.** `H-POOLED-RATE` **FIXED.** Realize [W-POOLED-RATE](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#3-shared-support). Establish complete pairs on the same IDs and dates. For daily clones per view use both named daily families. For views per thousand edited lines first take the gross lines for one channel under [H-MATCHED-SET](02-Matched-rates-and-concentration.md#1-keep-common-support) and align one daily views count per ID-day. Preserve all exclusions. Never replicate the daily count for a second channel. Sum the exact numerators and denominators independently on this same set. Keep a supplied numerator even at measured zero exposure. Divide only by a positive sum and multiply by the selected scale, 1 or 1,000 here.

Report the two totals, matched set and unit. An individual-rate average needs an explicitly different estimand, weights and positive individual denominators. Missing exposure removes a pair from the matched rate. Missing pairing evidence prevents claims of conversion or causation.

**Check.** The pairs 1/1 and 0/99 give pooled 0.01 and equally weighted mean 0.5. Add 2/0 to obtain pooled 0.03 with no third individual rate. Replace that zero by unknown and the 0.01 applies to the two matched units only.

## 3. Preserve mass

**3.1.** `H-SHARE-BASIS` **FIXED.** Realize [W-COMPOSITION](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#4-shares-on-a-known-mass). Declare a full, returned-list or measured-only distribution. Combine overlapping selected groups by ID under [H-PORTFOLIO-FILTER](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). Use nonnegative disjoint contributions of one unit and selection. For language bytes use the identical selected maps and states for numerator and total. Reconcile named groups plus the residual and separately identified unresolved mass against that basis. State exclusions outside it. Subtract from a total only where the removed parts are included once and both quantities support the subtraction. With a positive known denominator divide each included amount by it. With zero, unmeasured mass inside the desired denominator or an irreconcilable split withhold the affected shares.

**Check.** Two projects both containing the same six views can each cover the entire six. Treating them as a partition gives a false twelve. Known A of six and an independent exhaustive total of ten can leave four unassigned. Without that total, normalizing A alone gives 100% only of represented amounts.

**3.2.** `H-CONCENTRATION` **FIXED.** Realize [W-CONCENTRATION](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#4-shares-on-a-known-mass) on a reconciled [H-SHARE-BASIS](02-Matched-rates-and-concentration.md#3-preserve-mass) by ID. Count positive shares as k. Compute the sum of their squares. For k greater than one also give minus the sum of p times the natural logarithm of p divided by the natural logarithm of k. Exclude zero shares from logarithms and k. Compute from unrounded amounts and state presentation precision. Keep incomplete coverage visible even if the represented shares sum to one.

For the largest n require a positive integer. Sort positive amounts descending with ascending numeric ID for a reproducible equal-value selection. Include at most n, disclose the entire boundary tie and retain the complement. State whether selection is repeated in each interval or the original IDs are fixed. In the latter case follow those IDs even when they cease to lead. Rebuild the distribution after pooling. Averaging the indices would answer a different question about interval indices.

**Check.** With 6, 6, 0 the concentration is 0.5 and normalized entropy 1. Taking one leader gives half and a tie. A sole positive has concentration 1 with no normalized entropy. With no positive the distribution itself is unavailable.
